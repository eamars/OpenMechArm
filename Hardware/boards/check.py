"""Every check of our own boards: the circuit, the copper, and whether each board fits its place in the arm.

Run:  python Hardware/boards/check.py                     every board, side by side; some seconds, more for a full one
      python Hardware/boards/check.py t-board             one of them
      python Hardware/boards/check.py t-board write       and keep its STEP file beside it, if all is well
      python Hardware/boards/check.py --in FOLDER ...     boards that lie in another folder, for trials

  circuit  KiCad's rule check of the schematic (ERC)
  copper   KiCad's rule check of the board (DRC) with the zones filled anew, nothing left unconnected, board and schematic the same
  links    each part on the board points at its own symbol. Where one does not, KiCad's "Update PCB from Schematic" takes the part off the
           board and lays a new one beside it
  step     the STEP file kept beside the board is the board as it is now
  room     every part of the board lies inside the room the arm keeps for it. The arm's own checks and the simulator use that room, so a
           board inside it meets nothing when the joints turn
  fit      the board cuts into nothing there: drawn parts, joints, screw heads, bought things
  holes    each mounting hole (H1, H2 ...) stands over a thread in the metal, by CAD/mounts.py. On a printed carrier: CAD/carriers/try_carriers.py
  simulated    every .py in the board's folder: what its circuit has to show, run in ngspice (spice.py). It ends in pass or FAIL by its exit code.
           These run before the board is drawn, too: its page, README.md, makes a folder a board's

A board is a folder with <board>.kicad_pro and .kicad_sch, checked as far as it goes. With its .kicad_pcb comes a place.toml that says where it goes:

    [[place]]                               one for each copy on the arm
    room = ["T board, base"]                the shapes in arm/bought.toml that keep its room; the board takes their place
    frame = "tool face"                     what the next three are measured in (a frame of bought.toml). Left out: the arm's own frame, zero pose
    origin = [40.0, 0.0, 17.0]              where the board's origin comes to lie: in KiCad the drill origin, on the board's underside
    x = [0.0, 1.0, 0.0]                     the way KiCad's x points
    z = [0.0, 0.0, 1.0]                     the way its top side looks
    reaches = ["... room for its plugs"]    rooms kept for its plugs that a socket stands out into. They stay in the arm, for the plug that goes on it
    meant = ["T board, base, standoff"]     what it may touch or go into: names in the arm's model, or how they begin
    carried = "T board carrier elbow"       the printed part its screws go into. Left out: they go into the metal

A part without a 3D model cannot be seen by `room` and `fit`: those are listed, and count as a failure unless the footprint says it is
not a part (KiCad: "exclude from position files").
Needs KiCad 10 and the repo's own Python packages.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OUT = REPO / "out" / "electronics" / "boards"
sys.path += [str(REPO / "CAD"), str(REPO / "arm")]
from workers import side_by_side  # noqa: E402

OVER = 0.05             # mm a part may stand out of its room: rounding in STEP files, not a tolerance
CUTS = 0.01             # mm³ shared: less is a touch
BESIDE = 0.1            # mm a mounting hole's middle may lie beside its thread's: both are drawn, so this is rounding
LOOKS = re.compile(r"#=\(?(STYLED_ITEM|PRESENTATION|SURFACE_STYLE|SURFACE_SIDE|FILL_AREA|COLOUR|CURVE_STYLE|DRAUGHTING|OVER_RIDING|MECHANICAL_DESIGN)")   # colours in a STEP file


def kicad_cli():
    found = shutil.which("kicad-cli") or r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
    if not Path(found).exists():
        raise SystemExit("kicad-cli not found: install KiCad 10")
    return found


def kicad(*words):
    done = subprocess.run([kicad_cli(), *map(str, words)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        raise RuntimeError(f"kicad-cli {' '.join(map(str, words[:3]))}: {(done.stderr or done.stdout).strip()[-600:]}")


def told(rows):
    """KiCad's findings as sentences, the same ones counted together: (errors, warnings)."""
    out = {"error": Counter(), "warning": Counter()}
    for r in rows:
        items = " / ".join(i["description"] for i in r["items"][:2])
        out["error" if r["severity"] == "error" or r["type"] == "lib_symbol_issues" else "warning"][f"{r['type']}: {r['description']}" + (f" ({items})" if items else "")] += 1
    return [[f"{n} x {t}" if n > 1 else t for t, n in out[k].items()] for k in ("error", "warning")]


def circuit(folder, name, out):
    path = out / "erc.json"
    kicad("sch", "erc", "--format", "json", "--severity-all", "-o", path, folder / f"{name}.kicad_sch")
    return told([v for sheet in json.loads(path.read_text(encoding="utf-8"))["sheets"] for v in sheet["violations"]])


def copper(folder, name, out):
    path = out / "drc.json"
    kicad("pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity", "--refill-zones", "-o", path, folder / f"{name}.kicad_pcb")
    report = json.loads(path.read_text(encoding="utf-8"))
    errors, warnings = told(report["violations"] + report.get("schematic_parity", []))
    loose, _ = told([dict(r, severity="error") for r in report["unconnected_items"]])
    return errors + loose, warnings


def symbols(folder, name, out):
    """{R1: the way to its symbol, over the box of its page}, as the schematic has it."""
    path = out / "parts.net"
    kicad("sch", "export", "netlist", "--format", "kicadsexpr", "-o", path, folder / f"{name}.kicad_sch")
    text = path.read_text(encoding="utf-8").split("(libparts", 1)[0]
    return {ref: page + own for ref, page, own in re.findall(r'\(comp\s+\(ref "([^"]+)"\).*?\(sheetpath\s.*?\(tstamps "([^"]*)"\).*?\(tstamps "([^"]+)"', text, re.S)}


def links(folder, name, out):
    want, wrong = symbols(folder, name, out), []
    for one in (folder / f"{name}.kicad_pcb").read_text(encoding="utf-8").split("\n\t(footprint ")[1:]:
        ref, way = re.search(r'\(property "Reference" "([^"]*)"', one)[1], re.search(r'\n\t\t\(path "([^"]*)"', one)
        if ref in want and (not way or way[1] != want[ref]):
            wrong.append(ref)
    return [f"point at no symbol: {', '.join(sorted(wrong))}"] if wrong else [], len(want)


def export(folder, name, out):
    path = out / f"{name}.step"
    kicad("pcb", "export", "step", "--force", "--drill-origin", "--subst-models", "--no-dnp", "-o", path, folder / f"{name}.kicad_pcb")
    return path


def same(a, b):
    """Whether two STEP files hold the same shapes. KiCad writes the time, the colours and the parts in another order each time, and rounds
    differently in the last digits: none of that counts."""
    def shapes(path):
        text = path.read_text(encoding="utf-8", errors="replace").split("DATA;", 1)[1]
        text = re.sub(r"(NEXT_ASSEMBLY_USAGE_OCCURRENCE\()'\d+'", r"\1''", re.sub(r"#\d+", "#", text))
        text = re.sub(r"-?\d+\.\d*(E[-+]?\d+)?", lambda n: f"{round(float(n[0]), 6) + 0.0:.6f}", text)
        lines = (re.sub(r"\s+", "", one) for one in text.split(";"))
        return Counter(one for one in lines if not LOOKS.match(one))
    return shapes(a) == shapes(b)


def parts(path):
    """The board and each part on it, by its reference: (what keeps the shapes alive, [(name, solid)])."""
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDataStd import TDataStd_Name
    from OCP.TDF import TDF_ChildIterator, TDF_Label
    from OCP.TDocStd import TDocStd_Document
    from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool

    doc, reader, out = TDocStd_Document(TCollection_ExtendedString("XmlOcaf")), STEPCAFControl_Reader(), []
    reader.SetNameMode(True)
    if reader.ReadFile(str(path)) != IFSelect_RetDone:
        raise RuntimeError(f"cannot read {path}")
    reader.Transfer(doc)

    def under(label):
        below = TDF_ChildIterator(label)
        while below.More():
            yield below.Value()
            below.Next()

    def called(label):
        text = TDataStd_Name()
        return text.Get().ToExtString() if label.FindAttribute(TDataStd_Name.GetID_s(), text) else "?"

    for top in under(XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()).Label()):
        if XCAFDoc_ShapeTool.IsFree_s(top):
            for one in filter(XCAFDoc_ShapeTool.IsComponent_s, under(top)):
                what = TDF_Label()
                XCAFDoc_ShapeTool.GetReferredShape_s(one, what)
                name = called(what) if called(what).endswith("_PCB") else called(one)
                out.append(("the board itself" if name.endswith("_PCB") else name, XCAFDoc_ShapeTool.GetShape_s(what).Moved(XCAFDoc_ShapeTool.GetLocation_s(one), False)))
    return doc, out


def unseen(folder, name, seen):
    """The references on the board that its STEP file does not have."""
    text, missing = (folder / f"{name}.kicad_pcb").read_text(encoding="utf-8"), []
    for block in re.split(r"\n\t\(footprint ", text)[1:]:
        ref = re.search(r'\(property "Reference" "([^"]*)"', block)
        no_part = re.search(r"\n\t\t\(attr [^)]*exclude_from_pos_files", block) or re.search(r"\n\t\t\(attr [^)]*dnp", block)
        if ref and not no_part and ref.group(1) not in seen:
            missing.append(ref.group(1))
    return sorted(missing)


def places(folder):
    text = tomllib.loads((folder / "place.toml").read_text(encoding="utf-8"))
    return text["place"]


def put(place, frames):
    """Where a point of the board comes to lie in the arm: origin, and the board's x, y, z as columns."""
    import bought
    o, r = frames[place.get("frame")]
    return o + r @ np.array(place["origin"], float), r @ bought._axes(place["x"], place["z"])


def beside(folder, name):
    """For each place whose screws go into metal: (its room's name, how many holes it has, those that miss their thread)."""
    import bought
    import mounts
    text, frames = (folder / f"{name}.kicad_pcb").read_text(encoding="utf-8"), bought.all_frames()
    zero = np.array([float(v) for v in re.search(r"\(aux_axis_origin (\S+) (\S+)\)", text).groups()])
    holes = {}
    for block in re.split(r"\n\t\(footprint ", text)[1:]:
        if ref := re.search(r'\(property "Reference" "(H\d+)"', block):
            holes[ref[1]] = np.array([float(v) for v in re.search(r"\n\t\t\(at (\S+) ([^\s)]+)", block).groups()]) - zero
    threads = [(part, np.array(at, float)) for part, _, _, _, _, _, spots in mounts.MOUNTS for at in spots]
    for place in places(folder):
        if not holes or "carried" in place:
            continue
        (origin, axes), wrong = put(place, frames), []
        for ref, (x, y) in sorted(holes.items()):
            here = origin + axes @ np.array([x, -y, 0.0])
            off, part = min((np.linalg.norm(np.cross(at - here, axes[:, 2])), part) for part, at in threads)
            if off > BESIDE:
                wrong.append(f"{ref} lies {off:.1f} mm beside the nearest thread, in the {part}")
        yield " and ".join(place["room"][:1]), len(holes), wrong


def move(shape, origin, axes):
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCP.gp import gp_Trsf
    t = gp_Trsf()
    t.SetValues(*(float(v) for row in np.column_stack([axes, origin]) for v in row))
    return BRepBuilderAPI_Transform(shape, t, True).Shape()


def fits(folder, name, path):
    """For each place: (its room's name, what stands out of the room, what it cuts into)."""
    import bought
    import room
    import solids

    _, own = parts(path)
    frames, arm = bought.all_frames(), None
    for place in places(folder):
        origin, axes = put(place, frames)
        moved = [(n, move(s, origin, axes)) for n, s in own]
        stands_out, hits = [], []
        fittings = [f for f in bought.FITTINGS if "boards" in f] or [("boards",)]
        wanted = [*place["room"], *place.get("reaches", [])]
        rooms = {s["name"]: pieces for f in fittings for s, pieces in solids.bought(f) if s["name"] in wanted}
        if set(wanted) - set(rooms):
            raise RuntimeError(f"arm/bought.toml has no {', '.join(sorted(set(wanted) - set(rooms)))}")
        fittings = [f for f in fittings if set(place["room"]) <= {s["name"] for s, _ in solids.bought(f)}]      # a tool's board never meets another tool
        for n, s in moved:
            left = list(solids.pieces(s))                       # solid by solid: where a part's own solids overlap, a cut of them all goes wrong
            for pieces in rooms.values():
                left = [solids.cut(one, pieces[0]) for one in left]
            left = [one for x in left for one in solids.pieces(x)]
            over = sum(solids.volume(one) for one in left)
            if over > CUTS:
                far = max(min(reach(one, pieces[0]) for pieces in rooms.values()) for one in left)              # each piece from the room nearest to it
                if far > OVER:
                    stands_out.append(f"{n}: {over:.0f} mm³ of it, {far:.1f} mm out")
        arm = arm or room.fixed()
        meant = tuple(place.get("meant", [])) + tuple(wanted)
        round_it = [(n, o, b) for n, o, b in arm if not n.startswith(meant)]
        seen = set()
        for f in fittings:
            for s, pieces in solids.bought(f):
                if s["name"] not in seen and not s["name"].startswith(meant):
                    seen.add(s["name"])
                    round_it += [(s["name"], o, room.bound(o)) for o in pieces]
        for n, s in moved:
            hit = room.cuts(s, round_it, CUTS)
            if hit:
                hits.append(f"{n} cuts into {hit}")
        yield " and ".join(place["room"]), stands_out, hits


def reach(shape, box):
    """The farthest any corner or curve point of a shape lies outside a box-shaped solid, mm."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    from OCP.BRep import BRep_Tool
    from OCP.TopAbs import TopAbs_VERTEX
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS
    e, far, done = TopExp_Explorer(shape, TopAbs_VERTEX), 0.0, set()
    while e.More():
        p = BRep_Tool.Pnt_s(TopoDS.Vertex(e.Current()))
        e.Next()
        key = (round(p.X(), 2), round(p.Y(), 2), round(p.Z(), 2))
        if key not in done:
            done.add(key)
            far = max(far, BRepExtrema_DistShapeShape(BRepBuilderAPI_MakeVertex(p).Vertex(), box).Value())
    return far


def say(what, wrong, notes=(), good="all clear"):
    print(f"  {'FAIL' if wrong else 'pass'}  {what:<9}" + ("" if wrong else good))
    for w in wrong:
        print(f"        FAIL  {w}")
    for n in notes:
        print(f"        note  {n}")
    return len(wrong)


def check(folder, write=False):
    name, bad = folder.name, 0
    print(name)
    drawn = (folder / f"{name}.kicad_pcb").exists()
    missing = [f for f in (f"{name}.kicad_sch",) if not (folder / f).exists()]
    if missing:
        return say("files", [f"there is no {m}" for m in missing])
    out = OUT / name
    out.mkdir(parents=True, exist_ok=True)
    bad += say("circuit", *circuit(folder, name, out))
    if not drawn:
        print("        the board itself is not drawn yet")
        return bad
    bad += say("copper", *copper(folder, name, out))
    strange, count = links(folder, name, out)
    bad += say("links", strange, good=f"{count} parts, each to its own symbol")
    fresh, kept = export(folder, name, out), folder / f"{name}.step"
    seen = {n for n, _ in parts(fresh)[1]}
    bad += say("models", [f"{r} has no 3D model, so its fit is not known" for r in unseen(folder, name, seen)], good=f"{len(seen)} solids, no part without one")
    agreed = (folder / "place.toml").exists()
    if not agreed:
        print("        its place on the arm is not agreed yet: there is no place.toml, so room and fit are not checked")
    for where, stands_out, hits in fits(folder, name, fresh) if agreed else ():
        bad += say("room", stands_out, good=f"inside {where}")
        bad += say("fit", hits, good=f"cuts into nothing at {where}")
    for where, count, wrong in beside(folder, name) if agreed else ():
        bad += say("holes", wrong, good=f"{count} over their threads at {where}")
    if write and not bad:
        shutil.copyfile(fresh, kept)
    bad += say("step", [] if kept.exists() and same(fresh, kept) else [f"{kept.name} is not the board as it is now: run with `write` once the rest passes"], good="kept file is the board as it is")
    return bad


def quietly(folder, write):
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        bad = check(folder, write)
    return bad, text.getvalue()


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    words, base = sys.argv[1:], HERE
    if "--in" in words:
        base = Path(words.pop(words.index("--in") + 1)).resolve()
        words.remove("--in")
    write = "write" in words
    given = [w for w in words if w != "write"]
    if unknown := [n for n in given if not (base / n).is_dir()]:
        print(f"no board {', '.join(unknown)} in {base}")
        return 1
    wrong = 0
    boards = {p.parent for what in ("README.md", "*.kicad_pro") for p in base.glob(f"*/{what}")}
    for p in (p for p in sorted(base.glob("*/*.py")) if p.parent in boards and (not given or p.parent.name in given)):
        ran = subprocess.run([sys.executable, str(p)], capture_output=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=300)
        wrong += ran.returncode != 0
        print(f"  {'pass' if ran.returncode == 0 else 'FAIL'}  {p.parent.name}, simulated: {p.name}")
    names = sorted(p.parent.name for p in base.glob("*/*.kicad_pro") if not given or p.parent.name in given)
    if not names:
        print("No board is drawn yet." if not given else f"{', '.join(given)}: not drawn yet.")
        print("Verdict:", f"FAIL, {wrong}" if wrong else "pass")
        return int(wrong > 0)
    with side_by_side(min(len(names), 6)) as pool:           # side by side; each one's lines come out together
        done = list(pool.map(quietly, [base / n for n in names], [write] * len(names)))
    print("".join(text for _, text in done), end="")
    bad = wrong + sum(n for n, _ in done)
    print("Verdict:", f"FAIL, {bad}" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
