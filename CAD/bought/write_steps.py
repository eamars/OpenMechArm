"""Writes the mock-ups of everything bought (arm/bought.toml) and every screw as STEP files, for Fusion to take in.

Run:  python CAD/bought/write_steps.py          (seconds). Then bought_fusion.py takes them into the arm's model in Fusion.

What is always on the arm goes into one file for each section it rides on, and the screws into another, so that Fusion takes each
in within the five minutes its connection waits (each of our own boards is one shape, with its parts' colours); then one for each tool, camera and our own boards. What would be longer than LONGEST goes on in further files, "... more", "... more 2". What stands beside the arm (BENCH) is not
in the CAD, only in the simulator. The arm's cables are not here: electronics lays them as they lie, one file for each section (Hardware/cables). All in the arm's own frame, zero pose. Each shape keeps its name; a wire is a chain of rods under one name.
"""

import re
import sys
import tomllib
from collections import Counter
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Builder
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.Interface import Interface_Static
from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB, Quantity_TOC_sRGB
from OCP.STEPCAFControl import STEPCAFControl_Reader, STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.TDocStd import TDocStd_Document
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS_Compound
from OCP.XCAFDoc import XCAFDoc_ColorGen, XCAFDoc_ColorSurf, XCAFDoc_ColorTool, XCAFDoc_DocumentTool, XCAFDoc_ShapeTool
from OCP.collections import Sequence_TDF_Label

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import fasteners  # noqa: E402
import solids  # noqa: E402
import stamp  # noqa: E402

# file -> what is fitted. What is there without it goes into one of ALWAYS. The hotend here is only an outline for the simulator
FILES = {"tool plate": {"tool plate"}, "wired camera": {"wired camera"},
         "boards": {"boards"}}
STAYING = "boards always on the arm"     # our own boards that no option brings, with what is named after them: apart, so that all boards are hidden at once
LAID = "wires, "       # the arm's own wires: here only the ways that Hardware/cables lays the cables along
BENCH = ("fixed camera", "front camera", "power box", "emergency stop", "hold-to-run", "controller")
ALWAYS = {"on the base": ("bench",), "on the shoulder": ("J1",), "on the upper arm": ("J2",), "on the forearm": ("J3",),
          "on wrist bracket 1": ("J4",), "on wrist bracket 2 and the flange": ("J5", "J6")}     # file -> what its things ride on
COLOURS = solids.bought_items.COLOURS
LONGEST = 17        # shapes in a file. Fusion takes 13 to 18 seconds for each and 50 for the file, so 13 is what is sure to come in within five minutes; one of our own boards counts for two, as it comes with its place


def compound(pieces):
    out, build = TopoDS_Compound(), BRep_Builder()
    build.MakeCompound(out)
    for p in pieces:
        build.Add(out, p)
    return out


def _content(path):
    """What a file holds: its shapes and names, and its colours in no order. The time of writing, the order in which colours are
    given to shapes, and a number that runs on from file to file change from one writing to the next."""
    text = re.sub(rb"FILE_NAME\(.*?\);", b"", path.read_bytes(), flags=re.S)
    text = re.sub(rb"\s", b"", re.sub(rb"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('\d+'", b"", text))
    return text.split(b"MECHANICAL_DESIGN_GEOMETRIC")[0], sorted(re.findall(rb"COLOUR_RGB\(.*?\)", text))


def _area(face):
    g = GProp_GProps()
    BRepGProp.SurfaceProperties_s(face, g)
    return g.Mass()


def _board(name):
    """One of our own boards as a single shape, its solids each with the colour most of its surface has: Fusion takes some 10 seconds for every part that has a name,
    and a board has up to 300. The names are in the board's own file. A printed part has no colour in its file."""
    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    reader = STEPCAFControl_Reader()
    if reader.ReadFile(str(stamp.board(name))) != IFSelect_RetDone or not reader.Transfer(doc):
        raise ValueError(f"cannot read {stamp.board(name)}")
    colours, out = XCAFDoc_DocumentTool.ColorTool_s(doc.Main()), []

    def colour(thing):
        c = Quantity_Color()
        return next((c for kind in (XCAFDoc_ColorSurf, XCAFDoc_ColorGen) if (XCAFDoc_ColorTool.GetColor_s if isinstance(thing, TDF_Label) else colours.GetColor)(thing, kind, c)), None)

    def walk(label, place, above):
        above = colour(label) or above
        if XCAFDoc_ShapeTool.IsAssembly_s(label):
            parts = Sequence_TDF_Label()
            XCAFDoc_ShapeTool.GetComponents_s(label, parts)
            for part in parts:
                what = TDF_Label()
                XCAFDoc_ShapeTool.GetReferredShape_s(part, what)
                walk(what, place.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(part)), above)
            return
        for solid in solids.pieces(XCAFDoc_ShapeTool.GetShape_s(label)):
            area = Counter()
            for face in solids.faces(solid):
                c = colour(face)
                if c:
                    area[c.Red(), c.Green(), c.Blue()] += _area(face)
            c = colour(solid) or (Quantity_Color(*area.most_common(1)[0][0], Quantity_TOC_RGB) if area else above)
            out.append((solid.Moved(place), c))

    tool, top = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()), Sequence_TDF_Label()
    tool.GetFreeShapes(top)
    if top.Length() != 1:
        raise ValueError(f"{stamp.board(name)} holds {top.Length()} things instead of one board")
    walk(top.Value(1), TopLoc_Location(), None)
    return out


def write(path, name, shapes, boards=()):
    """One STEP file: an assembly of the named shapes, and of our own boards: (name, which board, where). The file holds each board once, however often it is on the arm."""
    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    tool, colours = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()), XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    whole = tool.NewShape()
    TDataStd_Name.Set_s(whole, TCollection_ExtendedString(name))
    for n, pieces in shapes:
        label = tool.AddShape(pieces[0] if len(pieces) == 1 else compound(pieces), False)
        TDataStd_Name.Set_s(label, TCollection_ExtendedString(n))
        colours.SetColor(label, Quantity_Color(*next(c for w, c in COLOURS if w in n), Quantity_TOC_sRGB), XCAFDoc_ColorGen)
        TDataStd_Name.Set_s(tool.AddComponent(whole, label, TopLoc_Location()), TCollection_ExtendedString(n))
    kept = {}
    for n, board, origin, axes in boards:
        if board not in kept:
            made = _board(board)
            kept[board] = tool.AddShape(compound([s for s, _ in made]) if len(made) > 1 else made[0][0], False)
            if any(c for _, c in made):
                for s, c in made:
                    if c:
                        colours.SetColor(tool.AddSubShape(kept[board], s), c, XCAFDoc_ColorSurf)
            else:                       # a printed part
                colours.SetColor(kept[board], Quantity_Color(*next(c for w, c in COLOURS if w in n), Quantity_TOC_sRGB), XCAFDoc_ColorGen)
            TDataStd_Name.Set_s(kept[board], TCollection_ExtendedString(board))
        place = tool.NewShape()
        TDataStd_Name.Set_s(place, TCollection_ExtendedString(n))
        TDataStd_Name.Set_s(tool.AddComponent(place, kept[board], TopLoc_Location(solids.move(np.column_stack([axes, origin])))), TCollection_ExtendedString(board))
        TDataStd_Name.Set_s(tool.AddComponent(whole, place, TopLoc_Location()), TCollection_ExtendedString(n))
    tool.UpdateAssemblies()
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    Interface_Static.SetIVal_s("write.surfacecurve.mode", 0 if boards else 1)      # a board's file is half as large without curves that a reader works out again
    writer = STEPCAFControl_Writer()
    writer.Transfer(doc, STEPControl_AsIs)
    new = path.with_suffix(".new")
    writer.Write(str(new))
    if path.exists() and _content(path) == _content(new):
        new.unlink()                # nothing changed: Fusion need not take it in again
    else:
        new.replace(path)


def all_screws():
    """Every screw with its head, one name for each group: (name, its solids, what it rides on)."""
    rides = {p["name"]: p["moves_with"] for p in tomllib.loads((solids.REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))["part"]}
    for g in fasteners.rods():
        yield f"screws, {g['name']}", [solids.cylinder(a, b, d) for a, b, d in g["rods"]], rides[g["part"]]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    everything = [(s["name"], pieces, s["on"]) for s, pieces in solids.bought() if not s["name"].startswith(LAID) and not solids.bought_items.is_room(s["name"])]
    ours = [s for s, _ in solids.bought() if "board" in s and not s["name"].startswith(BENCH)]          # our own boards that are always on: as drawn, in the file of their link
    known, always, screws = {n for n, _, _ in everything}, [t for t in everything if not t[0].startswith(BENCH)], list(all_screws())
    out = {name: [(n, p) for n, p, on in always if on in ons and n not in {s["name"] for s in ours}] for name, ons in ALWAYS.items()}
    out |= {f"screws {name}": [(n, p) for n, p, on in screws if on in ons] for name, ons in ALWAYS.items()}
    if sum(len(v) for v in out.values()) + len(ours) != len(always) + len(screws):
        raise ValueError(f"things that ride on none of {sorted(o for ons in ALWAYS.values() for o in ons)}: {sorted({on for _, _, on in always + screws})}")
    boards = {name: [(s.get("printed", s["name"]), *s["board"]) for s in ours if s.get("shown") and "printed" in s and s["on"] in ons] for name, ons in ALWAYS.items()}
    boards[STAYING] = [(s["name"], *s["board"]) for s in ours if s.get("shown") and "printed" not in s]
    theirs = tuple(f"{n}, " for n, *_ in boards[STAYING])
    out[STAYING] = [t for name in ALWAYS for t in out[name] if t[0].startswith(theirs)]
    out |= {name: [t for t in out[name] if not t[0].startswith(theirs)] for name in ALWAYS}
    for name, ons in ALWAYS.items():            # what sits in the skin, a file for each link
        those = [(s, p) for s, p in solids.bought({"boards"}) if "seat" in s and not solids.bought_items.is_room(s["name"]) and s["on"] in ons]
        if those:
            boards[f"in the skin {name}"] = [(s["name"], *s["board"]) for s, _ in those if "board" in s]
            out[f"in the skin {name}"] = [(s["name"], p) for s, p in those if "board" not in s]
    known |= {s["name"] for s in solids.bought_items.shapes({"boards"}) if "seat" in s}
    for name, fitted in FILES.items():
        boards[name] = [(s.get("printed", s["name"]), *s["board"]) for s, _ in solids.bought(fitted) if s.get("shown") and s["name"] not in known]
        out[name] = [(s["name"], pieces) for s, pieces in solids.bought(fitted) if s["name"] not in known and not s["name"].startswith(LAID) and not solids.bought_items.is_room(s["name"]) and "board" not in s and s["name"] != "tool plate" and not s["name"].startswith("tool plate, lobe")]      # those are drawn
    for name in list(out):
        things, files, full = [(2, b) for b in boards.pop(name, ())] + [(1, s) for s in out.pop(name)], [[]], 0
        for counts, thing in things:
            if full + counts > LONGEST:
                files, full = [*files, []], 0
            files[-1].append((counts, thing))
            full += counts
        for k, part in enumerate(files):
            called = name + (f" more {k}" if k > 1 else " more" if k else "")
            boards[called], out[called] = [b for counts, b in part if counts == 2], [s for counts, s in part if counts == 1]
    for path in HERE.glob("*.step"):
        if path.stem.replace("-", " ") not in out:
            path.unlink()
            print(f"{path.name} is no longer written: removed")
    for name, shapes in out.items():
        write(HERE / f"{name.replace(' ', '-')}.step", name, shapes, boards.get(name, ()))
        print(f"{name:14} {len(shapes):4} shapes, {sum(len(p) for _, p in shapes):4} solids" + (f", {len(boards[name])} of our own boards as drawn" if boards.get(name) else ""))
    stamp.write([f"bought/{name.replace(' ', '-')}.step" for name in out])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
