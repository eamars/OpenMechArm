"""Makes the scene of a film for Fusion: the real models as a few rigid blocks, and where each block stands in every picture, as the simulator runs the job.

    python film/scene.py <path.npz> --machine=<the powder machine's STEP file> [--scale=<the scale's>] [--from=11.5 --to=16.5] [--out=out/software/film/scene] [--bare] [--strand]
    python film/scene.py <path.npz> --of=<a scene's folder> --out=<folder> [--after=<path.npz>;...] [--wide]       another motion with the same things: only its pictures
    python film/scene.py list --machine=<...>          every thing in the scene: the real model of it or a stand-in, and where it comes from

<path.npz> is what a job writes with --out=, today the powder job: python sim/apps/trickler.py 8 --out=out/software/film
The powder machine is the OpenTrickler project's "A&D FX Shield v3.step", which is not in this repository, and neither is the scale's own model, A&D's
"and_fx123i_scale.step" in the same project. Without that one the scale is a few boxes of its outer sizes.

--bare leaves the printed skin off, so that the cables are seen. --strand takes the pictures from outside and from close by the cables at elbow and wrist, instead of by the cameras.
--wide turns the eye outside to the tool holders, and sees more: for where the arm stands upright, reaches high or changes its tool. The cameras' pictures then stand one over the other at the
right, as the bench at the picture's foot is seen too.

Only what is ready to be shown is in it: arm/ready.toml says so. The cables are those that are laid, Hardware/cables, each section's in the block of the section that carries it: they
meet in the middle of the joints' bores, so that they stay whole to the eye while the joints turn.

Into the folder go one STEP file for each block, in the frame the simulator gives its body, and scene.json: the pictures with each block's place, the
kernels, and from where each picture is seen: from outside, and by each of the arm's cameras, where the simulator has it at that moment. With --of only
scene.json, which points to that scene's STEP files. --after says which motions came before: their powder lies where it ended, and the cup stands where the last
of them put it back. film/film_fusion.py takes it from there. At FPS pictures a second each picture is a row of the
simulator's, nothing made up between.
The makers' models stay out of git: the folder lies under out/.
"""

from __future__ import annotations

import json
import os
import re
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / p) for p in ("sim/apps", "sim", "CAD", "CAD/bought", "CAD/gripper", "CAD/trials", "arm", "Hardware/cables")]

from OCP.BRep import BRep_Builder  # noqa: E402
from OCP.BRepGProp import BRepGProp  # noqa: E402
from OCP.GProp import GProp_GProps  # noqa: E402
from OCP.Interface import Interface_Static  # noqa: E402
from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB  # noqa: E402
from OCP.STEPCAFControl import STEPCAFControl_Reader, STEPCAFControl_Writer  # noqa: E402
from OCP.STEPControl import STEPControl_AsIs  # noqa: E402
from OCP.TCollection import TCollection_ExtendedString  # noqa: E402
from OCP.TDataStd import TDataStd_Name  # noqa: E402
from OCP.TDF import TDF_Label  # noqa: E402
from OCP.TDocStd import TDocStd_Document  # noqa: E402
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID  # noqa: E402
from OCP.TopExp import TopExp_Explorer  # noqa: E402
from OCP.TopLoc import TopLoc_Location  # noqa: E402
from OCP.TopoDS import TopoDS, TopoDS_Compound, TopoDS_Shell  # noqa: E402
from OCP.XCAFDoc import XCAFDoc_ColorGen, XCAFDoc_ColorSurf, XCAFDoc_ColorTool, XCAFDoc_DocumentTool, XCAFDoc_ShapeTool  # noqa: E402
from OCP.collections import Sequence_TDF_Label  # noqa: E402

import bought  # noqa: E402
import dims  # noqa: E402
import draw as cables  # noqa: E402
import fasteners  # noqa: E402
import film as drawn_film  # noqa: E402
import meshes  # noqa: E402
import placing  # noqa: E402
import ready  # noqa: E402
import shell_tray  # noqa: E402
import solids  # noqa: E402
import tool_change  # noqa: E402
import trickler  # noqa: E402

FPS = 25
DECK = next(b for b in trickler.CFG["machine"] if b["name"] == "trickler, deck")["box"][1][2]
MACHINE_AT = np.array([[0, -1, 0, 66.0], [1, 0, 0, -80.0], [0, 0, 1, DECK], [0, 0, 0, 1.0]])          # its file's frame, and that of the scale's, in the machine's frame of trickler.toml
CUP_BEYOND = 200.0              # in that file the cup stands beside the machine, further out than this
# of the machine: what no eye reaches, and what is in the file twice, in the same place
UNSEEN = re.compile(r"Threaded Insert|Bearing|NSK|Rotary_?Tube|gt2_|front_body_led_mod|front_shutter_blank|RaspBerryPi|TMC2209", re.I)
OFF = re.compile(r"pan_cover_assembly")         # the shield's front cover with its lid: the arm takes the cup out through that window, so the job has it off
HOPPER, HOPPER_TOP = re.compile(r"/ hopper$"), 150.0     # the hopper it comes with and that one's cap, both of this name; its foot, of the same name, ends lower than this and stays
ELECTRONICS, SMALL = re.compile(r"pico_expansion_board_v2|Mini12864 V|fly-mini"), 10.0      # and of its circuit boards the parts smaller than this, mm
OUTSIDE = "outside"
ON = ["bench", *(f"J{k}" for k in range(1, 7))]                # what the arm's sections are called in arm/, in the order of the blocks they are in
# a maker's own model, where one was fetched (film/README.md says from where): its file, and its frame in the gripper's. Without the file the stand-in stays
MAKERS = REPO / "out" / "software" / "film" / "makers"
MOTOR = MAKERS / "motor" / "DM-J4310-2EC-3D-20261130.stp", np.array([[-1, 0, 0, 0], [0, 0, -1, 0], [0, -1, 0, 53.5]])         # its sockets to the plug, its output to the pinion
# the printhead, in the nozzle's frame: its four threads on the holes of our plate (CAD/carriers/Orbiter-plate.step). Of the v3.0; the v3.5 is 0.5 mm wider
HEAD = MAKERS / "orbiter" / "Smart Orbiter Mockup.step", np.array([[-1, 0, 0, 1.4], [0, 1, 0, 14.85], [0, 0, -1, -33.1]])
VIEW = ((285.0, 95.0, 90.0), 1400.0, 233.0, -20.0, 32.0)      # what the camera looks at, from how far, MuJoCo's azimuth and elevation, the angle from the picture's top to its bottom
WIDE = (225.0, -14.5, 34.0)       # the same eye with --wide
# close by the cables, riding with a section: its body, the eye and what it looks at in the frame of the arm's zero pose, and the angle from the picture's top to its bottom
STRAND = {"elbow, close": ("link2", (537.0, 551.0, 231.0), (287.0, 115.0, 189.0), 22.0), "wrist, close": ("link4", (404.0, -536.0, -97.0), (535.0, -70.0, 186.0), 24.0)}
METAL, SCREW, JOINT = (0.78, 0.79, 0.81), (0.06, 0.06, 0.065), (0.13, 0.13, 0.15)
LOOKS = (("metal", METAL), ("screws", SCREW))       # painted in Fusion as its assembly is (CAD/looks_fusion.py); every other shape keeps the colour given here


def shapes_in(shape, kind, avoid=None):
    out, e = [], TopExp_Explorer(shape, kind, avoid) if avoid is not None else TopExp_Explorer(shape, kind)
    while e.More():
        out.append(e.Current())
        e.Next()
    return out


def _area(face):
    g = GProp_GProps()
    BRepGProp.SurfaceProperties_s(face, g)
    return g.Mass()


def leaves(path):
    """Every single shape of a STEP file that has colours: (its name with those it is in, the shape in its place, a function face -> colour)."""
    doc, reader = TDocStd_Document(TCollection_ExtendedString("XmlOcaf")), STEPCAFControl_Reader()
    reader.SetNameMode(True)
    sys.audit("open", str(path), "r", 0)                 # for arm/noted.py: the library opens it past Python
    if int(reader.ReadFile(str(path))) != 1 or not reader.Transfer(doc):
        raise SystemExit(f"cannot read {path}")
    colours, out = XCAFDoc_DocumentTool.ColorTool_s(doc.Main()), []

    def colour(thing):
        c = Quantity_Color()
        for kind in (XCAFDoc_ColorSurf, XCAFDoc_ColorGen):
            if (XCAFDoc_ColorTool.GetColor_s if isinstance(thing, TDF_Label) else colours.GetColor)(thing, kind, c):
                return tuple(round(v, 3) for v in c.Values(Quantity_TOC_sRGB)) if hasattr(c, "Values") else (c.Red(), c.Green(), c.Blue())

    def name(label):
        a = TDataStd_Name()
        return a.Get().ToExtString() if label.FindAttribute(TDataStd_Name.GetID_s(), a) else ""

    def walk(label, place, above, names):
        above = colour(label) or above
        if XCAFDoc_ShapeTool.IsAssembly_s(label):
            parts = Sequence_TDF_Label()
            XCAFDoc_ShapeTool.GetComponents_s(label, parts)
            for part in parts:
                what = TDF_Label()
                XCAFDoc_ShapeTool.GetReferredShape_s(part, what)
                walk(what, place.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(part)), colour(part) or above, [*names, name(what)])
            return
        whole = XCAFDoc_ShapeTool.GetShape_s(label)
        for piece in [*shapes_in(whole, TopAbs_SOLID), *_loose(whole)]:
            own = colour(piece) or above
            out.append((" / ".join(names), piece.Moved(place, False), [(f.Moved(place, False), colour(f) or own) for f in shapes_in(piece, TopAbs_FACE)]))

    top = Sequence_TDF_Label()
    XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()).GetFreeShapes(top)
    for label in top:
        walk(label, TopLoc_Location(), None, [name(label)])
    return out


def _loose(shape):
    """The faces that belong to no solid, together as one."""
    faces = shapes_in(shape, TopAbs_FACE, TopAbs_SOLID)
    return [shell(faces)] if faces else []


def shell(faces):
    out, build = TopoDS_Shell(), BRep_Builder()
    build.MakeShell(out)
    for f in faces:
        build.Add(out, f)
    return out


def compound(shapes):
    out, build = TopoDS_Compound(), BRep_Builder()
    build.MakeCompound(out)
    for s in shapes:
        build.Add(out, s)
    return out


def main_colour(faces, else_):
    area = defaultdict(float)
    for f, c in faces:
        if c:
            area[c] += _area(f)
    return max(area, key=area.get) if area else else_


def look_of(name):
    """What a bought thing looks like in the simulator's films (sim/apps/film.py), so that both kinds of film show it alike."""
    _, colour, shine = next((k for k in drawn_film.LOOKS if any(w in name for w in k[0])), (None, None, None))
    return "metal" if shine == "metal" else colour[:3] if colour else next(c for w, c in bought.COLOURS if w in name)


def corners(shape):
    t = meshes.triangles(shape, 0.5, 0.6)
    return t.reshape(-1, 3)


# ---- the blocks: name of the simulator's body -> look or colour -> shapes

class Blocks:
    def __init__(self, bare=False):
        self.bare = bare                # without the printed skin
        self.of = defaultdict(lambda: defaultdict(list))
        self.told = []                  # (thing, "real", "stand-in" or "left out", where its model is or why)

    def shown(self, name):
        """Whether this thing is ready to be shown."""
        yes, why = ready.ready(name)
        if yes and self.bare and name.startswith("skin"):
            return False
        if not yes and "room for" not in name and not bought.is_wire(name):
            self.told.append((name, "left out", f"arm/ready.toml: {why}"))
        return yes

    def add(self, body, look, shapes, what=None, real=None, source=""):
        self.of[body][look] += shapes
        if what:
            self.told.append((what, "real" if real else "stand-in", source))


def joints(blocks, order):
    """EYOU's own models, all in the black the motors have: their files have a colour of their own each. One solid can hold what turns and what stands
    still, so the parting is made face by face, as in CAD/meshes.py."""
    arm = tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))["joint"]
    sheet, kept = tomllib.loads((REPO / "arm" / "joints.toml").read_text(encoding="utf-8")), {}
    for i, j in enumerate(arm):
        s = sheet[j["model"]]
        file = meshes.VENDOR / s["vendor_file"]
        if not file.exists():
            raise SystemExit(f"EYOU's model of {j['model']} is not in {meshes.VENDOR} (docs: Hardware/vendor/README.md)")
        if j["model"] not in kept:
            turn, zero = np.array(placing.frame(s["model_axis"])).T, np.array(s["model_output_face"])
            halves = {"body": defaultdict(list), "output": defaultdict(list)}
            for _, piece, faces in leaves(file):
                whole = defaultdict(list)
                for f, _ in faces:
                    t = meshes.triangles(f, 0.2, 0.5)
                    if not len(t):
                        continue
                    mid = ((t - zero) @ turn).mean(axis=1)
                    size = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
                    turns = (mid[:, 0] > -s["ring_to_output"] + .05) & (np.hypot(mid[:, 1], mid[:, 2]) < s["out_d"] / 2 + .3)
                    whole["output" if size[turns].sum() > size.sum() / 2 else "body"].append(f)
                for half, fs in whole.items():
                    halves[half][JOINT].append(piece if len(whole) == 1 and piece.ShapeType() == TopAbs_SOLID else shell(fs))
            back = np.eye(4)
            back[:3, :3], back[:3, 3] = turn.T, -turn.T @ zero
            kept[j["model"]] = halves, back
        halves, back = kept[j["model"]]
        x, y, z = placing.stand(j)
        place = np.eye(4)
        place[:3, :3], place[:3, 3] = np.column_stack([x, y, z]), j["output_face"]
        for half, body in (("body", order[i]), ("output", order[i + 1])):
            for c, shapes in halves[half].items():
                blocks.add(body, c, [solids.placed(p, (place @ back)[:3]) for p in shapes])
        blocks.told.append((f"joint {j['name']}, {j['model']}", "real", f"Hardware/vendor/models/{s['vendor_file']}"))


def arm(blocks, order):
    of = dict(zip(ON, order))
    described = {p["name"]: p for p in tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))["part"]}
    for name, shape in solids.parts().items():
        if not blocks.shown(name):
            continue
        body = "lock ring, turning" if name == "lock ring" else of[described[name]["moves_with"]]
        look = "screws" if name == "lock ring" else "metal"
        blocks.add(body, look, [shape], name, True, f"CAD/{described[name]['step']}.step" if name in described else "")
    skinned = skin(blocks, of)
    there = set()
    for s, pieces in solids.bought(set(bought.AS_DRAWN)):
        name = s["name"]
        if not blocks.shown(name) or name.startswith("light ") and s["on"] not in skinned:         # a light sits in the skin
            continue
        there.add(name)
        colour, body = look_of(name), of[s["on"]]
        if "board" in s:
            if s.get("shown"):
                board(blocks, body, s, colour)
            continue
        blocks.add(body, colour, pieces, name, True, "arm/bought.toml, in its real shape")
    for g in fasteners.rods():
        if g["holds"] is None or g["holds"] in there:
            blocks.add(of[described[g["part"]]["moves_with"]], "screws", [solids.cylinder(a, b, d) for a, b, d in g["rods"]])
    blocks.told.append(("all screws on the arm", "stand-in", "CAD/fasteners.py, plain rods and heads of the right size"))
    return skinned


def skin(blocks, of):
    """The printed pieces that are ready. Says on which sections every piece is."""
    shown, lacks = set(), set()
    for p in tomllib.loads((REPO / "CAD" / "skin" / "pieces.toml").read_text(encoding="utf-8"))["piece"]:
        if blocks.shown(p["name"]):
            blocks.add(of[p["on"]], look_of(p["name"]), solids.pieces(solids.step(REPO / "CAD" / f"{p['step']}.step")), p["name"], True, f"CAD/{p['step']}.step")
            shown.add(p["on"])
        else:
            lacks.add(p["on"])
    return shown - lacks


def laid(blocks, order, skinned):
    """The cables as they lie, in the colours the assembly manual has for them. Those in the printed skin only where it is shown.

    Only their STEP files are read. Whether those are of today's wires is asked by behind.py: asked here, every picture would hang on each word of what the cables are laid from."""
    files = {f.stem for f in cables.lay.HERE.glob("*.step") if "-plugs" not in f.stem}
    for (section, _), body, on in zip(cables.SECTIONS, order, ON):
        inside = {f for f in files if f.startswith(f"{section}-skin")}
        mine = {f for f in files if f == section or f.startswith(f"{section}-more")}
        files -= inside
        plugs = {f.stem for way in ("", "-skin")[:1 + (on in skinned)] for f in cables.lay.HERE.glob(f"{section}{way}-plugs*.step")}
        for f in sorted(mine | plugs | (inside if on in skinned else set())):
            for name, wire, faces in leaves(cables.lay.HERE / f"{f}.step"):
                if not name.startswith(("fixed camera", "front camera")):          # the plugs in the two cameras on the bench, which are left out
                    blocks.add(body, main_colour(faces, None), [wire])
        files -= mine
    if files:
        raise SystemExit(f"Hardware/cables: {', '.join(sorted(files))}: which section does it belong to?")
    blocks.told.append(("the cables on the arm that are laid, with their plugs", "real", "Hardware/cables. Those without a drawn way yet are left out"))


def plugs_of(blocks, tool, body, there=np.eye(4)):
    """The plugs on a tool's own wires. there = from where it is on the arm to where it is seen."""
    file = cables.lay.HERE / "tools" / f"{tool.replace(' ', '-')}-plugs.step"
    for _, plug, faces in leaves(file) if file.exists() else ():
        blocks.add(body, main_colour(faces, None), [solids.placed(plug, there[:3])])


_boards = {}


def board(blocks, body, s, colour, moved=np.eye(4)):
    """One of our own boards, or a printed part, as drawn, with its own colours. moved = from where it is on the arm to where it is seen."""
    import stamp
    name, at, axes = s["board"]
    file = stamp.board(name)
    if name not in _boards:
        _boards[name] = [(p, main_colour(fs, colour)) for _, p, fs in leaves(file)]
    for p, c in _boards[name]:
        blocks.add(body, c, [solids.placed(p, (moved @ np.vstack([np.column_stack([axes, at]), [0, 0, 0, 1]]))[:3])])
    blocks.told.append((s.get("printed", s["name"]), "real", str(file.relative_to(REPO)).replace("\\", "/")))


def gripper(blocks):
    """As it is drawn, closed on the cup's handle. In the simulator it is a set of boxes of the same outlines."""
    import try_gripper
    f, on = np.eye(4), bought.on_tool_face("gripper")
    f[:3, 3], f[:3, :3] = bought.all_frames()["tool face"]
    place = (f @ on)[:3]
    closed = trickler.CUP["handle_w"] / 2
    grey, dark, steel = (0.30, 0.30, 0.33), (0.10, 0.10, 0.11), (0.62, 0.63, 0.66)
    looks = {"tool plate": "metal", "motor": dark, "rail": steel, "carriage": steel, "spring": steel, "rubber": dark, "body": grey, "pinion": grey, "jaw": grey,
             "motor plug": (0.85, 0.65, 0.10)}
    drawn = {"body": "gripper-body", "pinion": "gripper-pinion", "jaw": "gripper-jaw"}
    for name, shape in try_gripper.pieces(closed).items():
        base = re.sub(r" [+-]$", "", name)
        if base in ("board", "pad board", "supply"):
            continue                                                        # below, as drawn
        moves = base in ("jaw", "carriage", "rubber") or base.startswith("jaw screw")
        body = f"gripper, finger {name[-1]}, itself" if moves else "gripper"
        if base == "motor" and MOTOR[0].exists():
            whole = place @ np.vstack([MOTOR[1], [0, 0, 0, 1]])
            blocks.add(body, dark, [solids.placed(p, whole) for _, p, _ in leaves(MOTOR[0])], f"gripper, {name}", True, f"its maker's {MOTOR[0].name}, fetched to {MOTOR[0].parent.relative_to(REPO).as_posix()}")
            continue
        blocks.add(body, "screws" if "screw" in base else looks[base], [solids.placed(shape, place)], None if "screw" in base else f"gripper, {name}",
                   base in drawn or base == "tool plate", f"CAD/gripper/{drawn[base]}.step" if base in drawn else "CAD/wrist/tool-plate.step" if base == "tool plate" else
                   "CAD/gripper/gripper_fusion.py, from its maker's sheet")
    known = {s["name"] for s in bought.shapes(())}
    for s, pieces in solids.bought({"gripper"}):
        if s["name"] in known or not s.get("shown") and not bought.is_wire(s["name"]) and "cable tie" not in s["name"] or not blocks.shown(s["name"]):
            continue
        colour = look_of(s["name"])
        if s.get("shown"):
            board(blocks, "gripper", s, colour)
        else:
            blocks.add("gripper", colour, pieces)
    plugs_of(blocks, "gripper", "gripper")


def hot_tool(blocks):
    """As it is drawn, with its maker's printhead where that was fetched. What stands in for its blower, its wires and the filament's tube is left out."""
    blocks.add("hotend", "metal", [solids.tool_parts()["tool plate"]], "the hot tool's tool plate", True, "CAD/wrist/tool-plate.step")
    known = {s["name"] for s in bought.shapes(())}
    for s, pieces in solids.bought({"hotend"}):
        name = s["name"]
        if name in known or s["on"] != "J6" or name == "tool plate" or name.startswith("tool plate, lobe") or "board" in s and not s.get("shown") or not blocks.shown(name):
            continue
        if "board" in s:
            board(blocks, "hotend", s, look_of(name))
        else:
            blocks.add("hotend", "screws" if "screw" in name else look_of(name), pieces)
    if HEAD[0].exists():
        at, turn = bought.all_frames()["nozzle"]
        place = (np.vstack([np.column_stack([turn, at]), [0, 0, 0, 1]]) @ np.vstack([HEAD[1], [0, 0, 0, 1]]))[:3]
        for name, piece, faces in leaves(HEAD[0]):
            if "Filament (1)" not in name:                 # a rod that stands for the filament, right through it
                blocks.add("hotend", main_colour(faces, (0.3, 0.3, 0.3)), [solids.placed(piece, place)])
        blocks.told.append(("printhead, Orbiter", "real", f"its maker's {HEAD[0].name}, of the v3.0, fetched to {HEAD[0].parent.relative_to(REPO).as_posix()}"))
    plugs_of(blocks, "hotend", "hotend")


def probe(blocks, body="world", there=np.eye(4)):
    """The touch probe. there = from where it is on the arm to where it is seen: in its holder, if it stays there."""
    import outside
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere
    home = np.eye(4)
    home[:3, 3], home[:3, :3] = bought.all_frames()["tool face"]
    face = there @ home                                                                                      # for what is drawn from the tool face on
    if not blocks.shown("touch probe") or not blocks.shown("probe foot"):
        return
    drawn = outside.of
    itself, (middle, ball) = drawn.probe()
    steel, dark = (0.62, 0.63, 0.66), (0.10, 0.10, 0.11)
    tools = solids.tool_parts()
    blocks.add(body, "metal", [solids.placed(tools["tool plate"], there[:3])], "the touch probe's tool plate", True, "CAD/wrist/tool-plate.step")
    blocks.add(body, "metal", [solids.placed(tools["probe foot"], face[:3])], "the touch probe's foot", True, "CAD/probe/probe-foot.step")
    blocks.add(body, dark, [solids.placed(itself.shape(), face[:3])], "touch probe", False, "CAD/probe/probe_fusion.py, an example of its kind: which product it will be is open")
    blocks.add(body, steel, [solids.placed(BRepPrimAPI_MakeSphere(solids.pnt(middle), ball / 2).Shape(), face[:3])])
    heads = [solids.cylinder(a, b, 5.5) for a, b in drawn.heads()]
    blocks.add(body, "screws", [solids.placed(s, face[:3]) for s in heads])
    for s, pieces in solids.bought({"touch probe"}):
        if "shoulder screw" in s["name"]:
            blocks.add(body, "screws", [solids.placed(p, there[:3]) for p in pieces])
        elif s["name"] == "pad board" and blocks.shown(s["name"]):
            board(blocks, body, s, look_of(s["name"]), there)
    plugs_of(blocks, "touch probe", body, there)


def bench(blocks, m, d, machine, scale=None):
    """What stands beside the arm. The powder machine and its cup are the owner's own model, the scale A&D's, where its file is given."""
    in_machine = np.eye(4)
    in_machine[:3, 0], in_machine[:3, 1], in_machine[:3, 3] = trickler.AWAY, trickler.LEFT, [*trickler.PAN["centre"], 0.0]
    place, cup = (in_machine @ MACHINE_AT)[:3], np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0.0]])
    left, off, high, inside = 0, 0, 0, []
    for name, piece, faces in leaves(machine):
        p = corners(piece)
        if not len(p):
            continue
        if OFF.search(name):
            off += 1
            continue
        if HOPPER.search(name) and p[:, 2].max() > HOPPER_TOP:
            high += 1
            continue
        colour = main_colour(faces, (0.6, 0.6, 0.6))
        if p[:, 1].min() > CUP_BEYOND:
            inside.append((name, piece, colour, p))
        elif UNSEEN.search(name) or ELECTRONICS.search(name) and np.ptp(p, axis=0).max() < SMALL:
            left += 1
        else:
            blocks.add("world", colour, [solids.placed(piece, place)])
    if not off:
        raise SystemExit(f"the front cover that has to be off is not found in {machine.name}: has it got another name?")
    if high != 2:
        raise SystemExit(f"the hopper and its cap, which the tall one takes the place of, are not found in {machine.name}: {high} shapes instead of 2")
    tube, foot = trickler.HOPPER, trickler.on_bench([trickler.HOPPER["behind"], 0.0, trickler.HOPPER["bottom_z"]])
    top = foot + [0.0, 0.0, tube["height"]]
    blocks.add("world", (0.80, 0.86, 0.92), [solids.cut(solids.cylinder(foot, top, tube["outer_d"]), solids.cylinder(foot - [0, 0, 1], top + [0, 0, 1], tube["inner_d"]))], "powder hopper, the 200 mm one, its cap off",
               True, "sim/apps/trickler.toml: a plain tube, by the sizes of the OpenTrickler project's hopper_body_200mm.stl")
    body = max(inside, key=lambda i: np.ptp(i[3][:, 1]))[3]
    middle = (body[:, 1].min() + body[:, 1].max()) / 2
    axis = body[:, 0].max() - np.ptp(body[:, 1]) / 2                          # a ring of the same width both ways; its handle's side may stand out
    cup[:, 3] = [-axis, -middle, trickler.CUP["height"] - body[:, 2].max()]          # by its rim: the simulator's cup is 3 lower in its foot
    for _, piece, colour, _ in inside:
        blocks.add("cup", colour, [solids.placed(piece, cup)])
    where = f"the OpenTrickler project, {machine.name}"
    blocks.told += [("powder machine on its shield, with controller and display", "real", f"{where}; its front cover, its own hopper and the hopper's cap are off, as in the job, and {left} parts inside it that nobody sees are left out"),
                    ("powder cup with handle", "real", f"{where}: 50 high. The job uses the one 3 lower, of which there is only a print file (cup_base_3mm_Shorter.3mf)")]
    if scale:
        for _, piece, faces in leaves(scale):
            blocks.add("world", main_colour(faces, (0.82, 0.82, 0.85)), [solids.placed(piece, place)])
        blocks.told.append(("scale, A&D FX-123i", "real", f"A&D's own model, {scale.name}"))
    else:
        boxes = [solids.placed(solids.box(*b["box"]), in_machine[:3]) for b in trickler.CFG["machine"] if b["name"].startswith("scale")]
        blocks.add("world", (0.82, 0.82, 0.85), boxes, "scale, A&D FX-123i", False, "sim/apps/trickler.toml: boxes, by the outer sizes of A&D's own model")
    o, x, y = shell_tray.frame()
    tray, stands = np.column_stack([[*x, 0], [*y, 0], [0, 0, 1], [*o, 0]]), shell_tray.TRAY["plate"]
    drawn = shell_tray.drawn()
    blocks.add("world", (0.30, 0.33, 0.38), [solids.placed(drawn["base"], tray)], "shells' block", True, "sim/apps/shell_tray.py, a proposal")
    blocks.add("world", "lid", [solids.placed(drawn["lid"], tray)], "ten funnels over it", True, "sim/apps/shell_tray.py, a proposal")
    shells = [solids.placed(drawn["shell"], tray @ np.vstack([np.column_stack([np.eye(3), [a, b, stands]]), [0, 0, 0, 1]])) for a, b in shell_tray.cells()]
    blocks.add("world", "brass", shells, "ten shells", True, "sim/apps/shell_tray.py, from the round's standard sizes")
    holders(blocks, ("touch probe", "gripper"))
    b = m.body("touch probe").id
    probe(blocks, there=np.vstack([np.column_stack([d.xmat[b].reshape(3, 3), d.xpos[b] * 1000]), [0, 0, 0, 1]]))


def holders(blocks, tools):
    """The bench top with these tools' holders."""
    low, high = bought.bench()
    blocks.add("world", (0.74, 0.74, 0.72), [solids.box([*low, -dims.BENCH_TOP], [*high, 0.0])], "bench top", True, "arm/bought.toml, as large as it is laid out; its frame is not chosen")
    drawn = {n: solids.step(REPO / "CAD" / "rack" / f"{n.replace(' ', '-')}.step") for n in ("holder plate", "holder post", "probe post", "holder foot")}
    for tool in tools:
        at = tool_change.holder_at(tool)
        made, posts, top = tool_change.holder_parts(tool)
        for _, part, by in made:
            blocks.add("world", "metal", [solids.placed(drawn[part], (at @ np.vstack([np.column_stack([np.eye(3), by]), [0, 0, 0, 1]]))[:3])])
        blocks.add("world", "screws", [solids.placed(solids.cylinder([*p, top], [*p, top + 8.0], 13.0), at[:3]) for p in posts])
    blocks.told.append(("the tools' holders", "real", "CAD/rack; their bench screws as plain heads"))


COMMON = {"brass": (0.86, 0.66, 0.27), "lid": (0.93, 0.55, 0.13), "metal": METAL, "screws": SCREW}


def write(path, name, groups):
    """One STEP file: an assembly with one shape for each look, which holds all solids that look like it."""
    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    tool, colours = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()), XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    whole = tool.NewShape()
    TDataStd_Name.Set_s(whole, TCollection_ExtendedString(name))
    for look, shapes in groups.items():
        said = look if isinstance(look, str) else "colour {:.2f} {:.2f} {:.2f}".format(*look)
        label = tool.AddShape(compound(shapes) if len(shapes) > 1 else shapes[0], False)
        rgb = Quantity_Color(*(COMMON[look] if isinstance(look, str) else look), Quantity_TOC_sRGB)
        TDataStd_Name.Set_s(label, TCollection_ExtendedString(f"{name}, {said}"))
        colours.SetColor(label, rgb, XCAFDoc_ColorGen)
        TDataStd_Name.Set_s(tool.AddComponent(whole, label, TopLoc_Location()), TCollection_ExtendedString(f"{name}, {said}"))
    tool.UpdateAssemblies()
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    Interface_Static.SetIVal_s("write.surfacecurve.mode", 0)
    writer = STEPCAFControl_Writer()
    writer.Transfer(doc, STEPControl_AsIs)
    path = Path(path)
    was = path.read_text(encoding="utf-8") if path.is_file() else ""
    writer.Write(str(path))
    now = path.read_text(encoding="utf-8")
    path.write_text(was if _same(was) == _same(now) else now, encoding="utf-8", newline="\n")


def _same(step):
    """What a STEP file says, without the time in its header and the order of its colours: the library writes both anew each time. A block that is the same keeps its file, and what was drawn from it stays good."""
    shape, first, colours = re.sub(r"FILE_NAME\([^;]*;", "", step, count=1).partition("MECHANICAL_DESIGN_GEOMETRIC")
    return shape, sorted(re.sub(r"#\d+|[\s=]", "", line) for line in (first + colours).split(";"))


def nearly(groups, step=0.06):
    """Colours that nobody can tell apart become one: fewer things for Fusion to take in."""
    out, seen = defaultdict(list), []
    for look, shapes in groups.items():
        if not isinstance(look, str):
            same = next((c for c in seen if max(abs(a - b) for a, b in zip(c, look)) <= step), None)
            if same is None:
                seen.append(look)
            look = same or look
        out[look] += shapes
    return out


def square(turn):
    """The nearest turn that is exactly square: Fusion refuses one that is off in the seventh digit."""
    u, _, v = np.linalg.svd(turn)
    return u @ v


def eye_outside():
    at, far, azimuth, elevation, _ = VIEW
    return np.array(at) - far * ahead(azimuth, elevation)


def ahead(azimuth, elevation):
    a, e = np.radians((azimuth, elevation))
    return np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])


def views(m, strand=False, wide=False):
    """From where the pictures are taken: the folder of each, the angle from the picture's top to its bottom, and its size."""
    out = {OUTSIDE: {"folder": OUTSIDE, "angle": float(np.radians(WIDE[2] if wide else VIEW[4])), "size": [1920, 1080]}}
    if strand:
        return out | {v: {"folder": v, "angle": float(np.radians(angle)), "size": [1280, 800]} for v, (*_, angle) in STRAND.items()}
    for c in bought.cameras(bought.AS_DRAWN):
        out[c["name"]] = {"folder": re.sub(r"\W+", "-", c["name"].replace("'", "")), "angle": float(np.radians(m.cam(c["name"]).fovy[0])), "size": list(c["pixels"])}
    return out


def seen_from(m, d, view, wide=False):
    """Where that view's eye is in this moment, what it looks at, and which way is up in its picture: mm."""
    if view == OUTSIDE:
        eye = eye_outside()
        return [eye.tolist(), (eye + VIEW[1] * ahead(*(WIDE if wide else VIEW[2:])[:2])).tolist(), [0.0, 0.0, 1.0]]
    if view in STRAND:
        body, eye, target, _ = STRAND[view]
        b, up = m.body(body).id, np.array([0.0, 0.0, 1.0])
        turn, at = d.xmat[b].reshape(3, 3), d.xpos[b] * 1000
        return [(turn @ eye + at).tolist(), (turn @ target + at).tolist(), up.tolist()]
    eye, turn = d.cam(view).xpos * 1000, d.cam(view).xmat.reshape(3, 3)       # MuJoCo's cameras look along their own -Z
    return [eye.tolist(), (eye - 300.0 * turn[:, 2]).tolist(), turn[:, 1].tolist()]


def made(m, d, machine, bare=False, scale=None):
    order = ["world", *(f"link{k}" for k in range(1, 7))]
    blocks = Blocks(bare)
    laid(blocks, order, arm(blocks, order))
    joints(blocks, order)
    gripper(blocks)
    bench(blocks, m, d, machine, scale)
    return blocks


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    words = [a for a in sys.argv[1:] if not a.startswith("--")]
    options = dict(a[2:].partition("=")[::2] for a in sys.argv[1:] if a.startswith("--"))
    if not words:
        print(__doc__)
        return 2
    m, d = trickler.scene("off")
    tool_change.place(m, d, tool_change.REST_DEG, 3, 0.0)
    out = Path(options.get("out", REPO / "out" / "software" / "film" / "scene"))
    if "of" in options:                 # the same blocks, other pictures
        of = Path(options["of"]).resolve()
        before = json.loads((of / "scene.json").read_text(encoding="utf-8"))
        out.mkdir(parents=True, exist_ok=True)
        files = {b: Path(os.path.relpath((of / f).resolve(), out.resolve())).as_posix() for b, f in before["blocks"].items()}
        write_frames(m, d, words[0], options | ({"bare": ""} if before["bare"] else {}), out, files)
        return 0
    machine = Path(options.get("machine", ""))
    if not machine.is_file():
        print(f"the powder machine's model is not there: '{machine}'. Say where it lies, --machine=<file>; the top of this file says which it is")
        return 2
    if "scale" in options and not Path(options["scale"]).is_file():
        print(f"the scale's model is not there: '{options['scale']}'")
        return 2
    blocks = made(m, d, machine, "bare" in options, Path(options["scale"]) if "scale" in options else None)
    if words[0] == "list":
        for what, kind, source in dict.fromkeys(blocks.told):
            print(f"{kind:9} {what}: {source}")
        return 0
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for body, groups in blocks.of.items():
        groups, files[body] = nearly(groups), body.replace(", ", "-").replace(" ", "-").replace("+", "plus") + ".step"
        write(out / files[body], body, groups)
        print(f"{body:28} {len(groups):3} looks, {sum(len(s) for s in groups.values()):5} shapes, {(out / files[body]).stat().st_size / 1e6:.1f} MB", flush=True)
    write_frames(m, d, words[0], options, out, files)
    return 0


def write_frames(m, d, motion, options, out, files):
    rows = np.load(motion)
    first, last = (float(options.get(k, v)) for k, v in (("from", 0), ("to", rows["t_s"][-1])))
    columns = {k: rows[k] for k in rows.files if rows[k].ndim and len(rows[k]) == len(rows["t_s"]) and k != "powder_mm"}
    from_where, frames = views(m, "strand" in options, "wide" in options), []
    lying, kernel = [], float(rows["kernel_mm"]) if "kernel_mm" in rows else None
    if "after" in options:
        for before in map(np.load, options["after"].split(";")):
            lying, kernel = lying + before["powder_mm"][-1].round(3).tolist(), float(before["kernel_mm"])
        columns.setdefault("cup", np.repeat(before["cup"][-1:], len(rows["t_s"]), axis=0))
    for t in np.arange(first, last - 1e-9, 1 / FPS):
        i = int(np.abs(rows["t_s"] - t).argmin())
        trickler.place(m, d, {k: v[i] for k, v in columns.items()})
        mujoco.mj_comPos(m, d)
        mujoco.mj_camlight(m, d)            # place() moves the bodies only, and the cameras hang on them
        places = {b: np.column_stack([square(d.xmat[m.body(b).id].reshape(3, 3)), d.xpos[m.body(b).id] * 1000]).tolist() for b in files if b != "world"}
        frames.append({"t": float(rows["t_s"][i]), "places": places, "eyes": {v: seen_from(m, d, v, "wide" in options) for v in from_where},
                       "powder": lying + (rows["powder_mm"][i].round(3).tolist() if "powder_mm" in rows else [])})
    told = {"fps": FPS, "motion": str(motion), "bare": "bare" in options, "upright": "wide" in options, "blocks": files,
            "kernel": kernel, "views": from_where, "frames": frames}
    (out / "scene.json").write_text(json.dumps(told), encoding="utf-8")
    print(f"{len(frames)} pictures, {frames[0]['t']:.2f} to {frames[-1]['t']:.2f} s of the job")


if __name__ == "__main__":
    raise SystemExit(main())
