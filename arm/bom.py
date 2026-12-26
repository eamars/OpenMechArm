"""Does BOM.csv, the only list of what the arm needs, still match the arm? And what is still open on it.

Run:  python arm/bom.py

One line of BOM.csv is one exact product under one SKU. Its last column, "drawn as", says which drawn part or which shapes of
the simulation it stands for: a name counts for all that start with it. This checks that everything drawn has its line,
every line's shapes exist, what is made or printed has a drawing or says that it has none, that the motors are those of arm/arm.toml, that the screws are as many as CAD/fasteners.py counts and each in one step's bag
with a quarter more to buy, and that the wires are as long as arm/wiring.py cuts them. Then it says what has no product yet.
"to buy" is the number to type in the shop: where the unit is "pack of 100", it counts packs.
"""

from __future__ import annotations

import csv
import math
import re
import sys
import tomllib
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "sim"), str(REPO / "CAD")]
HEADS = {"cap": "CAP", "low cap": "LOW", "sunk": "SUNK"}
SPARE = 1.25            # bought over what is on the arm: screws and wires
STATES = {"picked": "exact product picked, not in the cart yet", "in the cart": "in the cart, not ordered", "ordered": "ordered", "here": "here", "shop to pick": "product known, shop not picked", "to choose": "no product chosen",
          "drawing not released": "drawn, the drawing for the shop is not released", "drawn": "drawn, to be printed", "only an outline": "only its outline is drawn",
          "to design": "to design", "later": "not needed for the first arm"}


def lines():
    with (REPO / "BOM.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def comes(line):
    """Pieces or metres that come: what is ordered, times what is in one pack."""
    pack = re.search(r" of (\d+)", line["unit"])
    return float(line["to buy"]) * (int(pack[1]) if pack else 1)


def drawn_as(line):
    return [n.strip(" ") for n in line["drawn as"].split(";") if n.strip() not in ("", "-")]


def screws():
    """{(size, length, head): how many} and the strongest class any of its places asks for."""
    import fasteners
    count, grade = Counter(), {}
    for size, long, head, asked, n, _, _ in fasteners.listed():
        count[size, long, head] += n
        grade[size, long, head] = min(asked, grade.get((size, long, head), "any"), key=["12.9", "10.9", "any"].index)
    return count, grade


def metres():
    """Wire on the first arm by kind."""
    import bought
    import wiring
    text, items, out = wiring.load(), bought.shapes(()), defaultdict(float)
    for w in wiring.lines(text):
        if not w.get("on_board"):
            times = 6 if "each_joint" in w else 1
            out[w["kind"]] += times * w["count"] * sum(mm for *_, mm in wiring.pieces(w, text, items)) / 1000
    return out


def names():
    """Every shape of the simulation and of arm/bought.toml, whatever is fitted, without the numbers of its pieces."""
    import bought
    import model
    out = set()
    for fitted in bought.FITTINGS:
        m, _ = model.load_model(fitted=fitted, skin="off")
        out |= {m.geom(i).name for i in range(m.ngeom)} | {s["name"] for s in bought.shapes(fitted)}
    return {n for n in out if n and n != "bench"}


def check(bom):
    bad, by_sku = [], {}
    for r in bom:
        if r["sku"] in by_sku:
            bad.append(f"{r['sku']} is on two lines")
        by_sku[r["sku"]] = r
        if r["state"] not in STATES:
            bad.append(f"{r['sku']}: the state '{r['state']}' is none of: {', '.join(STATES)}")
        elif r["state"] not in ("later", "here") and comes(r) < float(r["on the arm"]):
            bad.append(f"{r['sku']}: {comes(r):g} to buy, {r['on the arm']} on the arm")
        if r["how"] not in ("buy", "own board") and r["state"] in ("drawn", "drawing not released", "ordered") and not any(n.endswith(".step") for n in drawn_as(r)):
            bad.append(f"{r['sku']} is made or printed and counts as drawn ('{r['state']}'), and has no STEP file")
        if r["state"] in ("picked", "in the cart", "ordered") and r["how"] == "buy" and not (r["listing or product"] and r["option to pick, in the shop's words"] and r["link"]):
            bad.append(f"{r['sku']} is {r['state']} without its listing, option and link")

    # the motors
    catalogue = tomllib.loads((REPO / "arm" / "joints.toml").read_text(encoding="utf-8"))
    motors = Counter(catalogue[j["model"]].get("sku", j["model"]) for j in tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))["joint"])
    listed = {r["sku"]: int(r["on the arm"]) for r in bom if r["what it is"].startswith("Joint motor")}
    if listed != dict(motors):
        bad.append(f"motors: the BOM has {listed}, arm/arm.toml has {dict(motors)}")

    # the screws
    import fasteners
    count, grade = screws()
    have = {}
    for r in bom:
        if r["sku"].startswith("SCR-"):
            size, head, strong = r["sku"][4:].split("-")
            thread, long = size.split("x")
            have[thread, int(long), head] = (r, strong)
    for (size, long, head), n in count.items():
        r, strong = have.pop((size, long, HEADS[head]), (None, ""))
        buy = math.ceil(n * SPARE / 10) * 10
        if r is None:
            bad.append(f"no line for the screw {size} x {long} {head}, {n} on the arm, {buy} to buy")
        elif int(r["on the arm"]) != n or not buy <= comes(r) < buy + comes(r) / int(r["to buy"]):
            bad.append(f"{r['sku']}: {n} on the arm and {buy} to buy, the BOM says {r['on the arm']} and {comes(r):g}")
        elif grade[size, long, head] != "any" and float(strong) < float(grade[size, long, head]):
            bad.append(f"{r['sku']}: class {grade[size, long, head]} is needed")
    bad += [f"{r['sku']} is on the BOM and nowhere on the arm" for r, _ in have.values()]
    bad += fasteners.kits()[1]             # each is in the bag of one step
    bad += [f"no screw that is sold is right for {w}" for w in fasteners.short()]

    # the wires
    need, wires = metres(), defaultdict(list)
    for r in bom:
        for n in drawn_as(r):
            if n.startswith("wire: "):
                wires[n[6:]].append(r)
    for kind, m in need.items():
        rows = wires.pop(kind, [])
        on, buy = sum(float(r["on the arm"]) for r in rows), sum(comes(r) for r in rows)
        if not m - .05 <= on <= m + .15 * max(len(rows), 1) or buy < SPARE * m:
            bad.append(f"wire {kind}: {m:.1f} m on the arm, the BOM says {on:.1f} and {buy:.1f} to buy")
    bad += [f"wire {k} is on the BOM and nowhere on the arm" for k in wires]

    # everything drawn has a line, and every line's shapes exist
    shapes, parts, heads = names(), set(), []
    for r in bom:
        for n in drawn_as(r):
            if n.endswith(".step"):
                parts.add(n)
                stem = Path(n).stem.replace("-", " ")
                heads.append(stem.rstrip(" 1234") if stem.startswith("base post") else stem)
                if not (REPO / "CAD" / n).exists():
                    bad.append(f"{r['sku']}: CAD/{n} does not exist")
            elif not n.startswith("wire: "):
                heads.append(n)
                if not any(s.startswith(n) for s in shapes):
                    bad.append(f"{r['sku']}: nothing is drawn as '{n}'")
    files = {p.relative_to(REPO / "CAD").as_posix() for p in (REPO / "CAD").rglob("*.step")}
    bad += [f"CAD/{f} is drawn and has no line" for f in sorted(files - parts) if not f.startswith(("bought/", "skin/"))]        # the skin is not settled yet
    bad += [f"'{s}' is drawn and has no line" for s in sorted(shapes) if not s.startswith((*heads, "wires, "))]
    return bad


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    bom = lines()
    bad = check(bom)
    price = sum(float(r["CNY each"]) * float(r["to buy"]) for r in bom if r["CNY each"])
    print(f"{len(bom)} lines. Known prices: ¥{price:,.0f}\n")
    for state, says in STATES.items():
        rows = [r["sku"] for r in bom if r["state"] == state]
        if rows:
            print(f"{says} ({len(rows)}):\n    {', '.join(rows)}")
    print()
    for b in bad:
        print("FAIL ", b)
    print("Verdict:", f"FAIL, {len(bad)} wrong" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
