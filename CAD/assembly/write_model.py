"""Our own metal and the printed skin as STEP files for the arm's model in Fusion, each part in its place on the arm in its zero pose.

Run:  python CAD/assembly/write_model.py        a few seconds. Writes out/model/, which git does not keep. Then CAD/bought/bought_fusion.py takes in what has changed

      python CAD/assembly/write_model.py behind      what the owner's model in Fusion lacks, told without Fusion, in ten seconds

One file for the metal of each section and one for its skin; the tool plate by itself, as it is on the arm only with a tool; the touch probe where it waits in its holder on the
base plate; and a tool's holder, which has a design of its own.
What the parts are and where they stand: arm/arm.toml, CAD/skin/pieces.toml, CAD/room.py. A file that came out as it was is left alone.
looks.json has each file's mark and how each part in it is painted.
"""
import hashlib
import json
import re
import sys
import tempfile
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ("bought", "skin", "trials")] + [str(HERE.parent)]
from OCP.Message import Message  # noqa: E402

import numpy as np  # noqa: E402
from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere  # noqa: E402

import outside  # noqa: E402
import write_steps  # noqa: E402
import room  # noqa: E402
import solids  # noqa: E402
import stamp  # noqa: E402
import tool_change  # noqa: E402

OUT = solids.REPO / "out" / "model"
METAL, SCREW = "milled aluminium", "black screw"        # CAD/looks_fusion.py
HOLDER = "tool holder"              # the design of its own
SECTIONS = {on: section for section, ons in write_steps.ALWAYS.items() for on in ons}


def touch_probe():
    """The touch probe on its tool plate, as it waits in its holder: [(part, its solid, how it is painted)]."""
    waits, home, drawn = tool_change.waiting(tool_change.TOOLS.index("touch probe")), np.eye(4), solids.tool_parts()
    home[:3, 3], home[:3, :3] = solids.bought_items.all_frames()["tool face"]
    itself, (middle, ball) = outside.of.probe()
    heads = [solids.cylinder(a, [a[0] - 3.0, *a[1:]], 5.5) for a in outside.of.shank_screws()]
    return [("touch probe, tool plate", solids.placed(drawn["tool plate"], waits @ np.linalg.inv(home)), METAL)] + [(f"touch probe{n}", solids.placed(s, waits), look) for n, s, look in (
        (", foot", drawn["probe foot"], METAL), ("", itself.shape(), "Black"), (", ball", BRepPrimAPI_MakeSphere(solids.pnt(middle), ball / 2).Shape(), METAL),
        *((f", screw {i}", h, SCREW) for i, h in enumerate(heads, 1)))]


def files():
    """file -> [(part, its solid, how it is painted)]."""
    out = {}
    rides = {p["name"]: p["moves_with"] for p in tomllib.loads((solids.REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))["part"]}
    for name, shape in solids.parts().items():
        out.setdefault(f"metal, {SECTIONS[rides[name]]}", []).append((name, shape, METAL))
    out[f"metal, {SECTIONS['bench']}"] += [(name, shape, SCREW if ", screw" in name else METAL) for name, shape in room.holders() if name.startswith("holder of the touch probe")]
    for p in tomllib.loads((solids.CAD / "skin" / "pieces.toml").read_text(encoding="utf-8"))["piece"]:
        out.setdefault(f"skin, {SECTIONS[p['on']]}", []).append((p["name"], solids.step(solids.CAD / f"{p['step']}.step"), p["colour"].capitalize()))
    out["tool, touch probe in its holder"] = touch_probe()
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


def written(out):
    """Writes the files into this folder: file -> its mark, and how each part in it is painted."""
    Message.DefaultMessenger_s().ChangePrinters().Clear()          # the writer tells a page about each file
    looks = {}
    for name, parts in files().items():
        path = out / f"{name}.step"
        write_steps.write(path, name, [(n, solids.pieces(s)) for n, s, _ in parts])
        looks[name] = {"mark": mark(path), "looks": {n: look for n, _, look in parts}}
    return looks


def behind():
    """What the owner's model in Fusion lacks: the names of its files that are new, have changed or are gone since it was last saved. From the parts as they are drawn now, not from out/model."""
    there = json.loads((HERE / "in-fusion.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as folder:
        now = {n: f["mark"] for n, f in written(Path(folder)).items() if n != HOLDER} | {n: m for n, (_, m) in stamp.in_the_model().items()}
    return [n for n, m in sorted(now.items()) if there.get(n) != m] + [f"{n}, which is no longer on the arm" for n in sorted(there.keys() - now.keys())]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["behind"]:
        lacks = behind()
        print("\n".join(lacks) or "The model in Fusion has everything.")
        return int(bool(lacks))
    OUT.mkdir(parents=True, exist_ok=True)
    looks = written(OUT)
    for name, f in looks.items():
        print(f"{name:50} {len(f['looks']):3} parts")
    for path in OUT.glob("*.step"):
        if path.stem not in looks:
            path.unlink()
    (OUT / "looks.json").write_text(json.dumps(looks, indent=1, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
