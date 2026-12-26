"""Our own metal and the printed skin as STEP files for the arm's model in Fusion, each part in its place on the arm in its zero pose.

Run:  python CAD/assembly/write_model.py        a few seconds. Writes out/model/, which git does not keep. Then CAD/bought/bought_fusion.py takes in what has changed

One file for the metal of each section and one for its skin; the tool plate by itself, as it is on the arm only with a tool; and a tool's holder, which has a design of its own.
What the parts are and where they stand: arm/arm.toml, CAD/skin/pieces.toml, CAD/room.py. A file that came out as it was is left alone.
looks.json has each file's mark and how each part in it is painted.
"""
import hashlib
import json
import re
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ("bought", "skin")] + [str(HERE.parent)]
import write_steps  # noqa: E402
import room  # noqa: E402
import solids  # noqa: E402
import tool_change  # noqa: E402

OUT = solids.REPO / "out" / "model"
METAL, SCREW = "milled aluminium", "black screw"        # CAD/looks_fusion.py
HOLDER = "tool holder"              # the design of its own
SECTIONS = {on: section for section, ons in write_steps.ALWAYS.items() for on in ons}


def files():
    """file -> [(part, its solid, how it is painted)]."""
    out = {}
    rides = {p["name"]: p["moves_with"] for p in tomllib.loads((solids.REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))["part"]}
    for name, shape in solids.parts().items():
        out.setdefault(f"metal, {SECTIONS[rides[name]]}", []).append((name, shape, METAL))
    out[f"metal, {SECTIONS['bench']}"] += [(name, shape, SCREW if ", screw" in name else METAL) for name, shape in room.holders() if name.startswith("holder of the touch probe")]
    for p in tomllib.loads((solids.CAD / "skin" / "pieces.toml").read_text(encoding="utf-8"))["piece"]:
        out.setdefault(f"skin, {SECTIONS[p['on']]}", []).append((p["name"], solids.step(solids.CAD / f"{p['step']}.step"), p["colour"].capitalize()))
    drawn = solids.tool_parts()
    out["metal, tool plate"] = [("tool plate", drawn["tool plate"], METAL)]
    made, posts, top = tool_change.holder_parts(next(iter(tool_change.HOLDERS["at"])))
    out[HOLDER] = [(what, solids.moved(drawn[part], by), METAL) for what, part, by in made]
    out[HOLDER] += [(f"screw {i}", solids.cylinder([x, y, top], [x, y, top + room.HEAD_HIGH[13.0]], 13.0), SCREW) for i, (x, y) in enumerate(posts, 1)]
    return out


def mark(path):
    """The same for the same shapes: the writer numbers its lines and the pieces of a file, and orders its colours, anew each time."""
    lines = re.sub(r"\s+|#\d+|(?<=OCCURRENCE\()\s*'\d+'", "", path.read_text(encoding="utf-8")).split(";")
    return hashlib.sha256("\n".join(sorted(x for x in lines if not x.startswith("FILE_NAME"))).encode("utf-8")).hexdigest()[:16]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    looks = {}
    for name, parts in files().items():
        path = OUT / f"{name}.step"
        write_steps.write(path, name, [(n, solids.pieces(s)) for n, s, _ in parts])
        looks[name] = {"mark": mark(path), "looks": {n: look for n, _, look in parts}}
        print(f"{name:50} {len(parts):3} parts")
    for path in OUT.glob("*.step"):
        if path.stem not in looks:
            path.unlink()
    (OUT / "looks.json").write_text(json.dumps(looks, indent=1, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
