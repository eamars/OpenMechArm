"""The whole arm as one STEP file, to be opened in Fusion or any other CAD program for a look: no Fusion is needed to write it.

Run:  python CAD/assembly/whole_arm.py                          about a minute and a half. Writes out/whole-arm.step, which git does not keep, reads it back, and says what cuts into EYOU's joints
      python CAD/assembly/whole_arm.py without screws cables    leaves out groups, for a smaller file

It holds EYOU's joints, our own metal and skin, everything bought, every screw, our own boards and the cables as they lie, each in its place in the arm's zero pose and under its own name;
and the three tools, each in its holder with its own tool plate, so that the arm's flange is bare. The hot tool's printhead is its maker's own model (CAD/bought/models.toml). The tools' wires are not laid yet, and left out. The tree has groups (CAD/stamp.py, KINDS),
so that all skins or all cables are hidden with one click. Of what stands on the bench only the two tools' holders are in it.
"""
import re
import sys
import tempfile
import time
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ("bought", "skin", "trials", "gripper")] + [str(HERE.parent)]
import numpy as np  # noqa: E402
from OCP.Bnd import Bnd_Box  # noqa: E402
from OCP.BRepBndLib import BRepBndLib  # noqa: E402
from OCP.BRepExtrema import BRepExtrema_DistShapeShape  # noqa: E402
from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere  # noqa: E402
from OCP.IFSelect import IFSelect_RetDone  # noqa: E402
from OCP.Interface import Interface_Static  # noqa: E402
from OCP.Message import Message  # noqa: E402
from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB  # noqa: E402
from OCP.STEPCAFControl import STEPCAFControl_Reader, STEPCAFControl_Writer  # noqa: E402
from OCP.STEPControl import STEPControl_AsIs  # noqa: E402
from OCP.TCollection import TCollection_ExtendedString  # noqa: E402
from OCP.TDataStd import TDataStd_Name  # noqa: E402
from OCP.TDF import TDF_Label  # noqa: E402
from OCP.TDocStd import TDocStd_Document  # noqa: E402
from OCP.TopAbs import TopAbs_SHELL, TopAbs_SOLID  # noqa: E402
from OCP.TopExp import TopExp_Explorer  # noqa: E402
from OCP.TopLoc import TopLoc_Location  # noqa: E402
from OCP.XCAFDoc import XCAFDoc_ColorGen, XCAFDoc_ColorSurf, XCAFDoc_DocumentTool, XCAFDoc_ShapeTool  # noqa: E402
from OCP.collections import Sequence_TDF_Label  # noqa: E402

import outside  # noqa: E402  (before the gripper's script, which needs what it puts in Fusion's place)
import blower  # noqa: E402
import coil  # noqa: E402
import placing  # noqa: E402
import ready  # noqa: E402
import room  # noqa: E402
import solids  # noqa: E402
import stamp  # noqa: E402
import tool_change  # noqa: E402
import try_gripper  # noqa: E402
import write_steps  # noqa: E402

OUT = solids.REPO / "out" / "whole-arm.step"
VENDOR = solids.REPO / "Hardware" / "vendor" / "models"
MODELS = solids.CAD / "bought" / "models.toml"                       # makers' own models of other bought parts
JOINTS, TRIED = "joints", ("metal", "boards", "cameras")            # and what is held against them
ON_THE_ARM = tuple(o for o in stamp.FITTED if o != "tool plate")            # every tool plate is with its tool
SECTIONS = {on: section for section, ons in write_steps.ALWAYS.items() for on in ons}
METAL, SCREW, STEEL, PRINT = "milled aluminium", "black screw", "steel", "grey print"
SHADES = {METAL: (.78, .79, .81), SCREW: (.13, .13, .14), "White": (.94, .94, .93), "Black": (.10, .10, .11),
          STEEL: (.62, .63, .66), PRINT: (.32, .32, .35)}
GRIPPER = {"tool plate": METAL, "motor": "Black", "body": PRINT, "pinion": PRINT, "jaw": PRINT, "rubber": "Black", "rail": STEEL, "carriage": STEEL, "spring": STEEL}     # its parts' first words
BOXES = ("extruder", "nozzle", "hotend, heatsink fan", "hotend, heater", "hotend, cooling fan")     # of the hot tool: its printhead's model and the fan as it looks are shown in their place
NOT_LAID = ("filament path", "hotend, tube's cable tie", "cable tie, touch probe's cable", "cable tie, gripper motor's")           # with every tool's wires: the ways in arm/bought.toml are for the checks, and electronics lays the wires later


def _document():
    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    return doc, XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())


def _name(label):
    n = TDataStd_Name()
    return n.Get().ToExtString() if label.FindAttribute(TDataStd_Name.GetID_s(), n) else ""


def _named(label, name):
    TDataStd_Name.Set_s(label, TCollection_ExtendedString(name))
    return label


def _parts(label):
    """What an assembly is made of: [(its place in it, the thing itself)]."""
    those, out = Sequence_TDF_Label(), []
    XCAFDoc_ShapeTool.GetComponents_s(label, those)
    for place in those:
        what = TDF_Label()
        XCAFDoc_ShapeTool.GetReferredShape_s(place, what)
        out.append((place, what))
    return out


def _free(tool):
    out = Sequence_TDF_Label()
    tool.GetFreeShapes(out)
    return list(out)


def _read(doc, tool, path):
    """A file's design, taken into this document. The cables' files hold their wires side by side, with nothing over them: those get one."""
    before, reader = _free(tool), STEPCAFControl_Reader()
    if reader.ReadFile(str(path)) != IFSelect_RetDone or not reader.Transfer(doc):
        raise ValueError(f"cannot read {path}")
    new = [x for x in _free(tool) if not any(x.IsEqual(b) for b in before)]
    if len(new) == 1 and XCAFDoc_ShapeTool.IsAssembly_s(new[0]):
        return new[0]
    whole = tool.NewShape()
    for x in new:
        _named(tool.AddComponent(whole, x, TopLoc_Location()), _name(x))
    return whole


def _place(j):
    """Where a joint's model goes: its axis and output face onto the joint's, as arm/joints.toml says them."""
    theirs, ours = (np.column_stack(f) for f in (placing.frame(j["spec"]["model_axis"]), placing.stand(j)))
    turn = ours @ theirs.T
    return np.column_stack([turn, j["face"] - turn @ np.array(j["spec"]["model_output_face"])])


def touch_probe():
    """The touch probe on its tool plate, as it waits in its holder: [(part, its solid, how it is painted)]."""
    waits, home, drawn = tool_change.waiting(tool_change.TOOLS.index("touch probe")), np.eye(4), solids.tool_parts()
    home[:3, 3], home[:3, :3] = solids.bought_items.all_frames()["tool face"]
    itself, (middle, ball) = outside.of.probe()
    heads = [solids.cylinder(a, b, 5.5) for a, b in outside.of.heads()]
    return [("touch probe, tool plate", solids.placed(drawn["tool plate"], waits @ np.linalg.inv(home)), METAL)] + [(f"touch probe{n}", solids.placed(s, waits), look) for n, s, look in (
        (", foot", drawn["probe foot"], METAL), ("", itself.shape(), "Black"), (", ball", BRepPrimAPI_MakeSphere(solids.pnt(middle), ball / 2).Shape(), METAL),
        *((f", screw {i}", h, SCREW) for i, h in enumerate(heads, 1)))]


def models(tool, there):
    """The makers' models on a tool that was moved by `there` from the arm's zero pose: [(its name here, its file, its place, the parts to leave out)]."""
    for n, m in tomllib.loads(MODELS.read_text(encoding="utf-8")).items():
        if m["fitted"] == tool:
            (at, turn), its = solids.bought_items.all_frames()[m["frame"]], np.array(m["place"])
            yield n, solids.REPO / m["file"], (there @ np.vstack([np.column_stack([turn, at]), [0, 0, 0, 1]]) @ np.vstack([its, [0, 0, 0, 1]]))[:3], m["without"]


def ours():
    """Our own metal and the printed skin, each part in its place, one file for the metal of each section and one for its skin: file -> [(part, its solid, how it is painted)]."""
    out = {}
    rides = {p["name"]: p["moves_with"] for p in tomllib.loads((solids.REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))["part"]}
    for name, shape in solids.parts().items():
        out.setdefault(f"metal, {SECTIONS[rides[name]]}", []).append((name, shape, METAL))
    out[f"metal, {SECTIONS['bench']}"] += [(name, shape, SCREW if ", screw" in name else METAL) for name, shape in room.holders() if name.startswith("holder of the touch probe")]
    for p in tomllib.loads((solids.CAD / "skin" / "pieces.toml").read_text(encoding="utf-8"))["piece"]:
        out.setdefault(f"skin, {SECTIONS[p['on']]}", []).append((p["name"], solids.step(solids.CAD / f"{p['step']}.step"), p["colour"].capitalize()))
    return out


def tools():
    """The three tools as they wait, and the holders on the bench: file -> ([(part, its solids, how it is painted or None)], [one of our own boards or prints: (name, which, its place, its axes)],
    where the tool's plugs lie, how they are moved there from the arm's zero pose, and its makers' models, as models() gives them)."""
    frames, bare, out = solids.bought_items.all_frames(), {s["name"] for s, _ in solids.bought(("boards",))}, {}
    home, holders = np.eye(4), list(room.holders())
    home[:3, 3], home[:3, :3] = frames["tool face"]
    for tool in tool_change.TOOLS[1:]:
        waits = tool_change.waiting(tool_change.TOOLS.index(tool))
        there = waits @ np.linalg.inv(home)
        if tool == "touch probe":
            things = [(n, [s], look) for n, s, look in touch_probe()]
        else:                                               # the probe's holder is on the base plate, with the arm's metal
            things = [(n, [s], SCREW if ", screw" in n else METAL) for n, s in holders if n.startswith(f"holder of the {tool}, ")]
        if tool == "hotend":
            things.append(("hotend, tool plate", [solids.placed(solids.tool_parts()["tool plate"], there)], METAL))
            at, turn = frames["nozzle"]
            things += [(f"hotend, blower, {n}", [solids.placed(s, there @ np.vstack([np.column_stack([turn, at]), [0, 0, 0, 1]]))], "Black" if n == "housing" else PRINT) for n, s in blower.in_place()]
            at, turn = frames["mast bracket"]               # where its tube and its wires end, and its spool hangs
            things += [(n, [solids.placed(solids.step(solids.CAD / "carriers" / f"{n.replace(' ', '-')}.step"), np.column_stack([turn, at]))], PRINT) for n in ("mast bracket", "mast strap")]
        if tool == "gripper":
            itself = waits @ solids.bought_items.on_tool_face(tool)
            for n, s in try_gripper.pieces(0.0).items():
                if n not in ("board", "pad board", "supply"):           # those as drawn, below
                    look = SCREW if " screw " in n else next((shade for word, shade in GRIPPER.items() if n.startswith(word)), None)
                    both = {n: coil.grippers(try_gripper.g), f"{n}, rod": try_gripper.g.rod().shape()} if n.startswith("spring ") else {}
                    things += [(f"gripper, {m}", [solids.placed(try_gripper.moved(x, 0.0, n[-1] == "-"), itself)], look) for m, x in both.items()] or [(f"gripper, {n}", [solids.placed(s, itself)], look)]
        boards, plugs = [], stamp.CABLES / "tools" / f"{tool.replace(' ', '-')}-plugs.step"
        for s, pieces in solids.bought(("boards", tool)):
            n = s["name"]
            if n in bare or s["on"] != "J6" or solids.bought_items.is_room(n) or ready.kept_free(n) or n == "tool plate" or ", wires" in n or n.startswith(("tool plate, lobe", *BOXES, *NOT_LAID)):
                continue
            if "board" in s:
                if s.get("shown"):
                    which, at, axes = s["board"]
                    boards.append((s.get("printed", n), which, there[:3, :3] @ at + there[:3, 3], there[:3, :3] @ axes))
            elif tool == "hotend" or not n.startswith(tool):          # the probe and the gripper themselves are drawn
                things.append((n, [solids.placed(p, there) for p in pieces], None))
        out[f"tool, {tool} in its holder"] = things, boards, plugs, there[:3], list(models(tool, there))
    return out


def on_the_bench(held):
    """What does not belong on this arm of what its files hold, (file, thing): the plugs in the cameras on the bench, which the cables' files have with the others."""
    return {(f, n) for f, names in held.items() if re.match(r"cables, .* plugs\b", f) for n in names if n.startswith(write_steps.BENCH)}


def strip(tool, label, names):
    """Takes the parts of these names out of a model, however deep they are in it. Says how many it found."""
    found = 0
    for place, what in _parts(label):
        if _name(what) in names:
            tool.RemoveComponent(place)
            found += 1
        elif XCAFDoc_ShapeTool.IsAssembly_s(what):
            found += strip(tool, what, names)
    return found


def gather(doc, tool, without=()):
    """The arm in this document: what is in it, {group: {file or joint: the names in it}}."""
    colours, whole, groups, held = XCAFDoc_DocumentTool.ColorTool_s(doc.Main()), _named(tool.NewShape(), "OpenMechArm"), {}, {}

    def group(kind):
        if kind not in groups:
            groups[kind] = _named(tool.NewShape(), kind[-1])
            _named(tool.AddComponent(group(kind[:-1]) if kind[:-1] else whole, groups[kind], TopLoc_Location()), kind[-1])
        return groups[kind]

    def paint(label, shade):
        solids_ = Sequence_TDF_Label()              # its file may have given each solid in it a colour, which would hide this one
        XCAFDoc_ShapeTool.GetSubShapes_s(label, solids_)
        for x in (label, *solids_):
            for how in (XCAFDoc_ColorGen, XCAFDoc_ColorSurf):
                colours.SetColor(x, Quantity_Color(*shade, Quantity_TOC_sRGB), how)

    waiting = tools()
    things = {n: ([(part, solids.pieces(s), look) for part, s, look in parts], ()) for n, parts in ours().items()} | {n: t[:2] for n, t in waiting.items()} | {
        n: ([(part, pieces, None) for part, pieces in shapes], boards) for n, (shapes, boards) in write_steps.files().items()}
    cables = {f"cables, {p.stem.replace('-', ' ')}": p for p in stamp.CABLES.glob("*.step")}
    order, tops = [kind for _, kind in stamp.KINDS], {}
    with tempfile.TemporaryDirectory() as folder:
        for n in sorted(things.keys() | cables.keys(), key=lambda n: (order.index(stamp.kind(n)), n)):
            if stamp.kind(n)[0] in without:
                continue
            if n in things:
                write_steps.write(Path(folder) / f"{n}.step", n, [t[:2] for t in things[n][0]], things[n][1])
            tops[n] = _read(doc, tool, cables.get(n) or Path(folder) / f"{n}.step")
    looks = {(n, part): look for n, (parts, _) in things.items() for part, _, look in parts if look}
    names = {n: [_name(place) for place, _ in _parts(top)] for n, top in tops.items()}
    off, out = stamp.not_shown(names, ON_THE_ARM)
    out |= on_the_bench(names)
    for n, (_, _, plugs, there, theirs) in waiting.items():
        if n in tops and plugs.exists():
            _named(tool.AddComponent(tops[n], _named(_read(doc, tool, plugs), "plugs"), TopLoc_Location(solids.move(there))), "plugs")
        for called, file, place, left_out in theirs if n in tops else ():
            model = _named(_read(doc, tool, file), called)
            if strip(tool, model, left_out) != len(left_out):
                raise ValueError(f"{MODELS.relative_to(solids.REPO).as_posix()}: {file.name} does not hold each of {left_out} once")
            _named(tool.AddComponent(tops[n], model, TopLoc_Location(solids.move(place))), called)
    for n, top in tops.items():
        if n in off:
            continue
        for place, what in _parts(top):
            part = _name(place)
            if (n, part) in out:
                tool.RemoveComponent(place)
            elif (n, part) in looks:
                paint(what, SHADES[looks[n, part] if part not in stamp.BLACKENED else SCREW])
            elif part.startswith("screws, ") or "shoulder screw" in part:
                paint(what, SHADES[SCREW])
        kind = stamp.kind(n)
        _named(tool.AddComponent(group(kind), _named(top, n), TopLoc_Location()), n)
        held.setdefault(kind, {})[n] = sorted(_name(place) for place, _ in _parts(top))
    if JOINTS not in without:
        models = {}
        for j in solids.joints().values():
            sheet = j["spec"]
            if (file := sheet["vendor_file"]) not in models:
                models[file] = _named(_read(doc, tool, VENDOR / file), sheet["fusion_model"])
            one = _named(tool.NewShape(), j["name"])
            _named(tool.AddComponent(one, models[file], TopLoc_Location(solids.move(_place(j)))), sheet["fusion_model"])
            _named(tool.AddComponent(group((JOINTS,)), one, TopLoc_Location()), j["name"])
            held.setdefault((JOINTS,), {})[j["name"]] = [sheet["fusion_model"]]
    while rest := [x for x in _free(tool) if not x.IsEqual(whole)]:       # what an option not fitted brought: with an assembly gone, its parts stand free
        if not any([tool.RemoveShape(x) for x in rest]):
            raise ValueError(f"cannot take out {[_name(x) for x in rest]}")
    tool.UpdateAssemblies()
    return held


def meets(tool):
    """Where our metal, the boards and the camera at the wrist cut into EYOU's own joint models: CAD/room.py knows the joints only as plain cylinders. Their boards and sockets are only surfaces: for those, whether they meet at all."""
    groups = {_name(p): what for p, what in _parts(_free(tool)[0])}

    def shapes(label, place):
        if XCAFDoc_ShapeTool.IsAssembly_s(label):
            for p, what in _parts(label):
                yield from shapes(what, place.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(p)))
        else:
            yield XCAFDoc_ShapeTool.GetShape_s(label).Moved(place)

    def surfaces(shape):
        found = TopExp_Explorer(shape, TopAbs_SHELL, TopAbs_SOLID)
        while found.More():
            yield found.Current()
            found.Next()

    def box(shape):
        b = Bnd_Box()
        BRepBndLib.Add_s(shape, b)
        return np.array([b.CornerMin().Coord(), b.CornerMax().Coord()])

    def each(group, cut):
        for p, what in _parts(groups[group]):
            for p, what in [(p, what)] if group == JOINTS else _parts(what):
                yield _name(p), [(x, box(x)) for shape in shapes(what, XCAFDoc_ShapeTool.GetLocation_s(p)) for x in cut(shape)]

    whole, thin = dict(each(JOINTS, solids.pieces)), dict(each(JOINTS, surfaces))
    apart = lambda a, b: (a[0] > b[1]).any() or (b[0] > a[1]).any()
    for ours_, pieces in (t for g in TRIED for t in each(g, solids.pieces)):
        for joint in whole:
            both = sum(v for a, at in pieces for b, there in whole[joint] if not apart(at, there) and (v := solids.common(a, b)) > 10)            # less is one resting on the other
            if both:
                yield f"{ours_} meets {joint}, {both:.0f} mm³"
            if any(not apart(at, there) and BRepExtrema_DistShapeShape(a, b).Value() < 1e-5 for a, at in pieces for b, there in thin[joint]):
                yield f"{ours_} meets a board or socket of {joint}"


def tree(path):
    """What a file written by this script holds, as gather() says it."""
    doc, tool = _document()
    held, groups = {}, {kind for _, kind in stamp.KINDS} | {(JOINTS,)}

    def walk(label, kind):
        for place, what in _parts(label):
            n = _name(place)
            if any(k[:len(kind) + 1] == (*kind, n) for k in groups):
                walk(what, (*kind, n))
            else:
                held.setdefault(kind, {})[n] = sorted(_name(p) for p, _ in _parts(what))
    walk(_read(doc, tool, path), ())
    return held


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    known, without = sorted({kind[0] for _, kind in stamp.KINDS} | {JOINTS}), sys.argv[2:]
    if sys.argv[1:] and (sys.argv[1] != "without" or not without or set(without) - set(known)):
        print(f"python CAD/assembly/whole_arm.py [without <group> ...], of the groups {', '.join(known)}")
        return 2
    Message.DefaultMessenger_s().ChangePrinters().Clear()          # the reader and the writer tell a page about each file
    began = time.time()
    doc, tool = _document()
    held = gather(doc, tool, without)
    OUT.parent.mkdir(exist_ok=True)
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    Interface_Static.SetIVal_s("write.surfacecurve.mode", 0)       # a third smaller without curves that a reader works out again
    writer = STEPCAFControl_Writer()
    if not writer.Transfer(doc, STEPControl_AsIs) or writer.Write(str(OUT)) != IFSelect_RetDone:
        raise ValueError(f"cannot write {OUT}")
    for kind, files in held.items():
        print(f"{' / '.join(kind):32} {sum(map(len, files.values())):4} things in {len(files)}")
    print(f"{OUT.relative_to(solids.REPO).as_posix()}: {OUT.stat().st_size / 1e6:.0f} MB, {time.time() - began:.0f} s")
    wrong, back = [], tree(OUT)
    if not {JOINTS, *TRIED} & set(without):
        wrong = list(meets(tool))
        print("\n".join(wrong) or "Nothing cuts into EYOU's joints.")
    if back != held:
        for kind in held.keys() | back.keys():
            a, b = held.get(kind, {}), back.get(kind, {})
            print(f"{' / '.join(kind)}: not as put in: {[n for n in a.keys() | b.keys() if a.get(n) != b.get(n)]}")
        print("Verdict: fail, the file read back is not what was put in")
        return 1
    print("Verdict: " + ("fail, see above" if wrong else "pass, read back it has the same groups, parts and names"))
    return int(bool(wrong))


if __name__ == "__main__":
    raise SystemExit(main())
