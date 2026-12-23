"""Writes the mock-ups of everything bought (arm/bought.toml) and every screw as STEP files, for Fusion to take in.

Run:  python CAD/bought/write_steps.py          (seconds). Then bought_fusion.py puts them into the arm's assembly.

What is always on the arm goes into four files, by where it rides, so that Fusion takes each in within a few minutes; then one
file for the screws, one for each tool, camera, the slip ring and our own boards, one for the bench. All in the arm's own frame, zero pose. Each shape keeps its name; a wire is a chain of rods under one name.
"""

import re
import sys
from pathlib import Path

from OCP.BRep import BRep_Builder
from OCP.Interface import Interface_Static
from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS_Compound
from OCP.XCAFDoc import XCAFDoc_ColorGen, XCAFDoc_DocumentTool

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import fasteners  # noqa: E402
import fit  # noqa: E402
import screws  # noqa: E402
import solids  # noqa: E402
import stamp  # noqa: E402

# file -> what is fitted. What is there without it goes into "bench" or one of ALWAYS
FILES = {"gripper": {"gripper"}, "hotend": {"hotend"}, "camera": {"camera"}, "wired camera": {"wired camera"}, "slip ring": {"slip ring"},
         "boards": {"boards"}}
BENCH = ("fixed camera", "48 V supply", "power box", "emergency stop", "hold-to-run", "controller")
ALWAYS = {"on the base": ("bench",), "on the shoulder": ("J1",), "on the upper arm and forearm": ("J2", "J3"), "on the wrist": ("J4", "J5", "J6")}     # file -> what its things ride on
# first word that fits gives the colour
COLOURS = [("cap over", (.75, .75, .78)), ("camera", (.2, .45, .9)), ("sensor", (.3, .8, .3)), ("plug, cap", (.95, .85, .2)), ("plug", (.95, .55, .1)),
           ("earth", (.3, .8, .3)), ("clamp", (.95, .85, .2)), ("strap", (.95, .85, .2)), ("saddle", (.95, .85, .2)), ("wire clip", (.95, .85, .2)), ("cradle", (.95, .85, .2)), ("trunk", (.95, .85, .2)), ("lead", (.85, .1, .1)), ("wires", (.85, .1, .1)),
           ("stop ring", (.9, .4, .1)), ("heater", (.9, .3, .1)), ("nozzle", (.85, .65, .2)), ("board", (.1, .55, .3)), ("converter", (.1, .55, .3)),
           ("screw", (.6, .62, .66)), ("pin", (.6, .62, .66)), ("", (.35, .36, .4))]


def compound(pieces):
    out, build = TopoDS_Compound(), BRep_Builder()
    build.MakeCompound(out)
    for p in pieces:
        build.Add(out, p)
    return out


def _content(path):
    """What a file holds: its shapes and names, and its colours in no order. The time of writing and the order in which colours are
    given to shapes change from one writing to the next."""
    text = re.sub(rb"FILE_NAME\(.*?\);", b"", path.read_bytes(), flags=re.S)
    return text.split(b"MECHANICAL_DESIGN_GEOMETRIC")[0], sorted(re.findall(rb"COLOUR_RGB\(.*?\)", text))


def write(path, name, shapes):
    """One STEP file: an assembly of the named shapes."""
    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    tool, colours = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()), XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    whole = tool.NewShape()
    TDataStd_Name.Set_s(whole, TCollection_ExtendedString(name))
    for n, pieces in shapes:
        label = tool.AddShape(pieces[0] if len(pieces) == 1 else compound(pieces), False)
        TDataStd_Name.Set_s(label, TCollection_ExtendedString(n))
        colours.SetColor(label, Quantity_Color(*next(c for w, c in COLOURS if w in n), Quantity_TOC_sRGB), XCAFDoc_ColorGen)
        TDataStd_Name.Set_s(tool.AddComponent(whole, label, TopLoc_Location()), TCollection_ExtendedString(n))
    tool.UpdateAssemblies()
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    writer = STEPCAFControl_Writer()
    writer.Transfer(doc, STEPControl_AsIs)
    new = path.with_suffix(".new")
    writer.Write(str(new))
    if path.exists() and _content(path) == _content(new):
        new.unlink()                # nothing changed: Fusion need not take it in again
    else:
        new.replace(path)


def all_screws():
    """Every screw with its head, one name for each group."""
    drawn, joints = solids.parts(), solids.joints()
    for line in screws.SCREWS:
        name, size, long, head = line[:4]
        at, into = fit.screw_places(line, drawn, joints)
        yield f"screws, {name}", [s for p in at for s in (solids.cylinder(p, p + long * into, float(size[1:])),
                                                          solids.cylinder(p, p - screws.HEAD_HIGH[head] * into, head))]
    small = {}                  # the screws of mounts.py, under the name of what each holds
    for thing, _, size, long, _, at, into, *_ in fasteners.mount_screws():
        d = float(size[1:])
        small.setdefault(f"screws, {thing}", []).extend([solids.cylinder(at, at + long * into, d), solids.cylinder(at, at - d * into, 1.8 * d)])
    yield from small.items()


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    always = [(s["name"], pieces, "the bench" if s["name"].startswith(BENCH) else s["on"]) for s, pieces in solids.bought()]
    known = {n for n, _, _ in always}
    out = {name: [(n, p) for n, p, on in always if on in ons] for name, ons in (ALWAYS | {"bench": ("the bench",)}).items()}
    if sum(len(v) for v in out.values()) != len(always):
        raise ValueError(f"things that ride on none of {sorted(o for ons in ALWAYS.values() for o in ons)}: {sorted({on for _, _, on in always})}")
    out["screws"] = list(all_screws())
    for name, fitted in FILES.items():
        out[name] = [(s["name"], pieces) for s, pieces in solids.bought(fitted) if s["name"] not in known]
    for name, shapes in out.items():
        write(HERE / f"{name.replace(' ', '-')}.step", name, shapes)
        print(f"{name:14} {len(shapes):4} shapes, {sum(len(p) for _, p in shapes):4} solids")
    stamp.write([f"bought/{name.replace(' ', '-')}.step" for name in out])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
