"""The whole arm as one STEP file, to be opened in Fusion or any other CAD program for a look: no Fusion is needed to write it.

Run:  python CAD/assembly/whole_arm.py                          about a minute and a half. Writes out/whole-arm.step, which git does not keep, and reads it back
      python CAD/assembly/whole_arm.py without screws cables    leaves out groups, for a smaller file

It holds what the arm's model in Fusion holds: EYOU's joints, our own metal and skin, everything bought, every screw, our own boards and the cables as they lie, each in its place in the
arm's zero pose and under its own name. The tree has the model's groups (CAD/stamp.py, KINDS), so that all skins or all cables are hidden with one click. What an arm as designed does not
have on it, an option or what an option takes the place of, is left out. What stands beside the arm on the bench is not in it either.
"""
import sys
import tempfile
import time
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "bought"), str(HERE.parent)]
import write_model  # noqa: E402  (sets the path to the rest)

import numpy as np  # noqa: E402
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
from OCP.TopLoc import TopLoc_Location  # noqa: E402
from OCP.XCAFDoc import XCAFDoc_ColorGen, XCAFDoc_ColorSurf, XCAFDoc_DocumentTool, XCAFDoc_ShapeTool  # noqa: E402
from OCP.collections import Sequence_TDF_Label  # noqa: E402

import placing  # noqa: E402
import solids  # noqa: E402
import stamp  # noqa: E402

OUT = solids.REPO / "out" / "whole-arm.step"
VENDOR = solids.REPO / "Hardware" / "vendor" / "models"
JOINTS = "joints"
SHADES = {write_model.METAL: (.78, .79, .81), write_model.SCREW: (.13, .13, .14), "White": (.94, .94, .93), "Black": (.10, .10, .11)}      # how our own parts are painted (write_model.py)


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
    """Where a joint's model goes: its axis and output face onto the joint's, as assembly_fusion.py lays it."""
    theirs, ours = (np.column_stack(f) for f in (placing.frame(j["spec"]["model_axis"]), placing.stand(j)))
    turn = ours @ theirs.T
    return np.column_stack([turn, j["face"] - turn @ np.array(j["spec"]["model_output_face"])])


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

    with tempfile.TemporaryDirectory() as folder:
        ours = write_model.written(Path(folder))
        files = {n: p for n, (p, _) in stamp.in_the_model().items()} | {n: Path(folder) / f"{n}.step" for n in ours if n != write_model.HOLDER}
        order = [kind for _, kind in stamp.KINDS]
        files = {n: files[n] for n in sorted(files, key=lambda n: (order.index(stamp.kind(n)), n)) if stamp.kind(n)[0] not in without}
        tops = {n: _read(doc, tool, p) for n, p in files.items()}
    off, things = stamp.not_shown({n: [_name(place) for place, _ in _parts(top)] for n, top in tops.items()})
    for n, top in tops.items():
        if n in off:
            continue
        for place, what in _parts(top):
            part = _name(place)
            if (n, part) in things:
                tool.RemoveComponent(place)
            elif n in ours:
                paint(what, SHADES[ours[n]["looks"][part] if part not in stamp.BLACKENED else write_model.SCREW])
            elif part.startswith("screws, ") or "shoulder screw" in part:
                paint(what, SHADES[write_model.SCREW])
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
    for x in _free(tool):           # what an option not fitted brought
        if not x.IsEqual(whole):
            tool.RemoveShape(x)
    tool.UpdateAssemblies()
    return held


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
    back = tree(OUT)
    if back != held:
        for kind in held.keys() | back.keys():
            a, b = held.get(kind, {}), back.get(kind, {})
            print(f"{' / '.join(kind)}: not as put in: {[n for n in a.keys() | b.keys() if a.get(n) != b.get(n)]}")
        print("Verdict: fail, the file read back is not what was put in")
        return 1
    print("Verdict: pass, read back it has the same groups, parts and names")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
