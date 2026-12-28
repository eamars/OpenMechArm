"""Draws our boards' schematics for reading, and proves that a drawing changed no circuit.

python Hardware/boards/drawing/draw.py                 every board into out/electronics/pages/<board>/new, compared with the one in its folder
python Hardware/boards/drawing/draw.py BOARD ...       these boards
python Hardware/boards/drawing/draw.py BOARD write     and puts the drawn pages in place of the ones in its folder
python Hardware/boards/drawing/draw.py BOARD list      its chips with each pin's place, name and net, its small parts and its nets: what a new page is drawn from

The KiCad files are the source. A page takes its parts from them, with value, order number and link to the board; only place, wires and words are the script's. So a part that
was added in KiCad is named here as "not drawn" until it stands in the board's script. For a new board: put its parts on one sheet in KiCad in any order, joined by names;
then draw the page, with the circuits that several boards share from circuits.py.
"""
import shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import same
from sch import kids, parse
from wired import Kept
BOARDS, OUT, KICAD = HERE.parent, HERE.parents[2] / "out/electronics/pages", "C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"
OWN = {"t-board": "tboard_pages.py", "forearm-board": "forearm_pages.py", "control": "control_pages.py", "clamp": "clamp_pages.py", "hotend-board": "hotend_pages.py"}       # the others are one page each, in small_pages.py


def kicad(*words): return subprocess.run([KICAD, *map(str, words)], capture_output=True, text=True, encoding="utf-8")


def nets(sheet, to): kicad("sch", "export", "netlist", "-o", to, sheet); return to


def draw(name):
    """Whether the board, drawn anew into out/, is the one in its folder."""
    was, new = OUT / name / "was", OUT / name / "new"; shutil.rmtree(OUT / name, ignore_errors=True); shutil.copytree(BOARDS / "lib", OUT / "lib", dirs_exist_ok=True)
    for to in (was, new): to.mkdir(parents=True); [shutil.copy(f, to) for f in (BOARDS / name).iterdir() if f.suffix in (".kicad_pro", ".kicad_dru") or f.name.endswith("lib-table")]
    for f in (BOARDS / name).glob("*.kicad_sch"): shutil.copy(f, was)
    r = subprocess.run([sys.executable, HERE / OWN.get(name, "small_pages.py"), was / f"{name}.kicad_sch", new], capture_output=True, text=True, encoding="utf-8")
    if r.returncode: print(f"  FAIL  {name}: {r.stderr.strip().splitlines()[-1]}"); return False
    for f in new.glob("*.kicad_sch"): kicad("sch", "upgrade", "--force", f)          # the form KiCad itself writes
    says = same.differs(nets(was / f"{name}.kicad_sch", OUT / name / "was.net"), nets(new / f"{name}.kicad_sch", OUT / name / "new.net"))
    for line in r.stdout.splitlines():
        if "not drawn: none" not in line and "hard to read: 0" not in line: print("       ", line)
    print(f"  {'FAIL' if says else 'pass'}  {name}: {'; '.join(says[:6]) or 'the circuit is the same, with every name'}"); return not says


def listing(name):
    old = Kept(*sorted((BOARDS / name).glob("*.kicad_sch"), key=lambda f: f.stem != name)); (OUT / name).mkdir(parents=True, exist_ok=True)
    t = parse(nets(BOARDS / name / f"{name}.kicad_sch", OUT / name / "list.net").read_text(encoding="utf-8")); one = lambda k, n: str(kids(k, n)[0][1]); net, ends = {}, {}
    for n in kids(kids(t, "nets")[0], "net"):
        for q in kids(n, "node"): net[one(q, "ref"), one(q, "pin")] = one(n, "name").lstrip("/"); ends.setdefault(one(n, "name").lstrip("/"), []).append(f"{one(q, 'ref')}.{one(q, 'pin')}")
    small = []
    for ref in sorted(old.parts, key=lambda r: (r.rstrip("0123456789"), int(r[len(r.rstrip("0123456789")):] or 0))):
        k = old.parts[ref]; lib = one(k, "lib_id"); value = next(str(p[2]) for p in kids(k, "property") if p[1] == "Value"); pins = old.pins(lib); head = f"{ref} {value} [{lib.split(':')[-1]}]"
        if len(pins) < 3: small.append(head + "".join(f" {p}={net.get((ref, p), '-')}" for p in sorted(pins))); continue
        names = {one(p, "number"): one(p, "name") for sub in kids(old.symbols[lib], "symbol") for p in kids(sub, "pin")}; print(head)
        for p, (x, y) in sorted(pins.items(), key=lambda q: (q[1][0], -q[1][1])): print(f"    {p} {names[p]} at {x / 2.54:g}, {-y / 2.54:g}: {net.get((ref, p), '-')}")
    print("", *small, "", *(f"{n}: {' '.join(v)}" for n, v in sorted(ends.items()) if len(v) > 1), sep="\n")


def main(words):
    sys.stdout.reconfigure(encoding="utf-8"); every = sorted(p.parent.name for p in BOARDS.glob("*/*.kicad_pro")); names = [w for w in words if w in every] or every
    if odd := [w for w in words if w not in every and w not in ("write", "list")]: raise SystemExit(f"no board called {', '.join(odd)}; there are {', '.join(every)}")
    if "list" in words: [listing(n) for n in names]; return 0
    good = [draw(n) for n in names]
    if "write" in words:
        if not all(good): print("Nothing written: a circuit would change"); return 1
        for n in names: [shutil.copy(f, BOARDS / n) for f in (OUT / n / "new").glob("*.kicad_sch")]
        print(f"Written. Now: python Hardware/boards/check.py {' '.join(names)}; where it says that a part is linked to another symbol, KiCad's \"update board from schematic\" sets the links")
    print("Verdict:", "pass" if all(good) else "FAIL"); return not all(good)


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
