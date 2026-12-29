"""Makes the laid cables solids: a STEP file for each section of the arm, two where it has many wires, in the arm's place at zero, each wire in the colour the manual has for it and with its cable's name. Writes only the
files whose wires have changed; files.json says which wires each was made of. And the plugs on the wires' ends (ends.py) into files of their own, those of the tools into the folder tools.
"""
from __future__ import annotations
import hashlib, json, math, re, sys
import numpy as np
import lay

MADE = lay.HERE / "files.json"
# the sections, each up to the middle of the next joint's bore: its file, and what it stands on in arm/bought.toml
SECTIONS = [("base", "bench"), ("shoulder-bracket", "J1"), ("upper-arm", "J2"), ("forearm", "J3"), ("wrist-bracket-1", "J4"), ("wrist-bracket-2", "J5"), ("tool-flange", "J6")]
BORES = [((j["face"] + j["rear"]) / 2, j["axis"]) for j in lay.solids.joints().values()]     # where a wire leaves its section: the middle of the bore, and the bore's direction


MOST = 24                               # wires in one file: Fusion takes about 11 s for each, and no call to it may take more than five minutes
IN_SKIN = ("lights, ", "fan, ")      # cables that lie in the printed skin: files of their own, as they come off with it and come into the model with it
OPEN = lay.HERE / "open.json"            # the wires that something can touch from outside, for the simulator: [{name, on, thick, points}], in the arm's place at zero
SEEN, STEPS, OFF = .2, 4.0, 1.0         # from which share of all directions a place on a wire can be seen, past skin and metal; mm from one place to the next; mm that a straight stretch may be beside the wire
EVERY = (25.0, 15.0)                    # one circle of a wire after so many degrees of bend, or so many mm


def cut(line):
    """A wire's line in pieces, by section: [(section, its points)]."""
    out, here, start = [], None, 0; at = []
    for k, (p, e) in enumerate(BORES):
        d = (line - p) @ e; near = np.linalg.norm(line - p - d[:, None] * e, axis=1) < 12
        at += [(i, k, d[i] < 0) for i in np.flatnonzero((d[:-1] < 0) != (d[1:] < 0)) if near[i]]
    for i, k, on in sorted(at):
        here = k if on else k + 1; out.append((here, line[start:i + 1])); start = i; here = k + 1 if on else k
    return out + [(here, line[start:])]


def begins(on):
    """The section of a cable that passes no joint."""
    return next(k for k, s in enumerate(SECTIONS) if s[1] == on)


def solid(points, thick):
    """A round wire along these points: one smooth face of circles, close together where it bends, and its two ends. (The kernel's own sweep, OCP 7.9, crashes on some of these lines.)"""
    from scipy.interpolate import CubicSpline, make_interp_spline
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeSolid, BRepBuilderAPI_MakeWire, BRepBuilderAPI_Sewing
    from OCP.collections import Array1_double, Array1_int, Array2_double, Array2_gp_Pnt
    from OCP.Geom import Geom_BSplineSurface
    from OCP.gp import gp_Ax2, gp_Circ, gp_Dir, gp_Pnt
    from OCP.TopoDS import TopoDS
    points = np.asarray(points, float); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    line = CubicSpline(far, points); fine = np.linspace(0, far[-1], max(20, int(far[-1] * 2))); e = line(fine, 1)
    e /= np.linalg.norm(e, axis=1)[:, None]
    # circles for each mm
    turn = np.arccos(np.clip((e[1:] * e[:-1]).sum(1), -1, 1)) / np.diff(fine)
    dense = gaussian_filter1d(maximum_filter1d(turn, 9), 8, mode="nearest") / math.radians(EVERY[0]) + 1 / EVERY[1]
    count = np.r_[0, np.cumsum(dense * np.diff(fine))]; n = max(5, int(math.ceil(count[-1])) + 1)
    at = np.interp(np.linspace(0, count[-1], n), count, fine)
    p, e = line(at), line(at, 1); e /= np.linalg.norm(e, axis=1)[:, None]
    u = lay.unit(np.cross(e[0], np.eye(3)[np.abs(e[0]).argmin()])); rows = []
    for q, w in zip(p, e):                  # each circle is turned as little as can be against the one before
        u = lay.unit(u - (u @ w) * w); v = np.cross(w, u)
        rows.append([q + thick / 2 * (math.cos(a) * u + math.sin(a) * v) * (1 if i % 2 == 0 else math.sqrt(2)) for i, a in enumerate(np.arange(9) * math.pi / 4)])
    k = 3; net = make_interp_spline(at, np.array(rows).reshape(n, -1), k=k); knots, net = net.t, net.c.reshape(n, 9, 3)
    P, W = Array2_gp_Pnt(1, n, 1, 9), Array2_double(1, n, 1, 9)
    for i in range(n):
        for j in range(9): P.SetValue(i + 1, j + 1, gp_Pnt(*map(float, net[i, j]))); W.SetValue(i + 1, j + 1, 1.0 if j % 2 == 0 else math.sqrt(.5))
    def filled(kind, values):
        out = kind(1, len(values)); [out.SetValue(i + 1, x) for i, x in enumerate(values)]; return out
    ks, times = np.unique(knots, return_counts=True)
    around = Geom_BSplineSurface(P, W, filled(Array1_double, [float(x) for x in ks]), filled(Array1_double, [0.0, .25, .5, .75, 1.0]), filled(Array1_int, [int(x) for x in times]), filled(Array1_int, [3, 2, 2, 2, 3]), k, 2, False, False)
    sew = BRepBuilderAPI_Sewing(.01); side = BRepBuilderAPI_MakeFace(around, 1e-6); sew.Add(side.Face()); keep = []
    for q, w in ((p[0], -e[0]), (p[-1], e[-1])):
        edge = BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(gp_Pnt(*map(float, q)), gp_Dir(*map(float, w))), thick / 2))
        wire = BRepBuilderAPI_MakeWire(edge.Edge()); end = BRepBuilderAPI_MakeFace(wire.Wire()); sew.Add(end.Face())
        keep += [edge, wire, end]
    sew.Perform(); made = BRepBuilderAPI_MakeSolid(TopoDS.Shell(sew.SewedShape())); out = made.Solid()
    out = out if volume(out) > 0 else TopoDS.Solid(out.Reversed())
    want = math.pi * thick ** 2 / 4 * np.linalg.norm(np.diff(line(fine), axis=0), axis=1).sum()
    if abs(volume(out) / want - 1) > .01: raise SystemExit(f"the wire of {thick} mm from {points[0].round()} to {points[-1].round()} holds {want:.1f} mm3, its solid {volume(out):.1f}")
    return out


def volume(shape):
    """mm3; less than nothing where a solid is inside out."""
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(shape, g, 1e-5); return g.Mass()


def write(name, solids):
    """[(name, colour, solid, [(a face of it, its own colour)])] as one STEP file; a wire has one colour."""
    from OCP.Interface import Interface_Static
    from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB
    from OCP.STEPCAFControl import STEPCAFControl_Writer
    from OCP.STEPControl import STEPControl_AsIs
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDataStd import TDataStd_Name
    from OCP.TDocStd import TDocStd_Document
    from OCP.XCAFDoc import XCAFDoc_ColorSurf, XCAFDoc_DocumentTool
    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    shapes, colours = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()), XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    for title, colour, s, *faces in solids:
        label = shapes.AddShape(s, False); TDataStd_Name.Set_s(label, TCollection_ExtendedString(title))
        colours.SetColor(label, Quantity_Color(*(c / 255 for c in colour), Quantity_TOC_sRGB), XCAFDoc_ColorSurf)
        for f, own in faces[0] if faces else (): colours.SetColor(shapes.AddSubShape(label, f), Quantity_Color(*(c / 255 for c in own), Quantity_TOC_sRGB), XCAFDoc_ColorSurf)
    to = lay.HERE / f"{name}.step"; w = STEPCAFControl_Writer(); w.SetColorMode(True); w.SetNameMode(True)
    w.Transfer(doc, STEPControl_AsIs); w.Write(str(to))
    # no date, and whose wires
    text = to.read_bytes().decode("utf-8", "replace")
    text = re.sub(r"FILE_NAME\([^;]*;", f"FILE_NAME('{name}','',(''),(''),'','','');", text, count=1)
    to.write_bytes(text.encode("utf-8"))


def files():
    """What each file holds: {its name: [(cable, thickness, the wire's points in this section)]}, no cable in two files of one section."""
    laid, by = json.loads((lay.HERE / "laid.json").read_text(encoding="utf-8")), {k: {} for k in range(len(SECTIONS))}; first = {s["cable"]: s["way"][0][1] for s in lay.ropes()}
    for n, c in laid.items():
        for w in c["wires"]:
            for k, line in cut(lay.curve(w["way"])[0][::2]): by[begins(first[n]) if k is None else k].setdefault(n, []).append((n, w["thick"], line))
    out = {}
    in_skin = lambda n: n.startswith(IN_SKIN); sorts = [(name, {n: w for n, w in by[k].items() if not in_skin(n)}) for k, (name, _) in enumerate(SECTIONS)] + [(f"{name}-skin", {n: w for n, w in by[k].items() if in_skin(n)}) for k, (name, _) in enumerate(SECTIONS)]
    for name, cables in sorts:
        if not cables: continue
        every = sum(map(len, cables.values())); each = every / math.ceil(every / MOST); before = 0
        for mine in cables.values():
            part = int((before + len(mine) / 2) // each); out.setdefault(name + "-more" * bool(part) + f"-{part}" * (part > 1), []).extend(mine); before += len(mine)
    return out


def _straight(x):
    """The fewest of these points between which the line runs straight, to OFF."""
    a, b = x[0], x[-1]; e = lay.unit(b - a); v = x - a; d = np.linalg.norm(v - np.clip(v @ e, 0, np.linalg.norm(b - a))[:, None] * e, axis=1); k = int(d.argmax())
    return [a, b] if d[k] <= OFF else _straight(x[:k + 1])[:-1] + _straight(x[k:])


def in_the_open():
    """Every stretch of a laid wire that something can touch from outside. The simulator keeps the arm off these; what lies inside is reached only through skin or metal."""
    if (skin := str(lay.REPO / "CAD" / "skin")) not in sys.path: sys.path.append(skin)
    from try_skin import open_at
    out = []
    for name, wires in files().items():
        on = next(place for section, place in reversed(SECTIONS) if name == section or name.startswith(section + "-"))
        for n, thick, line in wires:
            u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; at = np.linspace(0, u[-1], max(2, int(u[-1] / STEPS) + 1)); x = np.column_stack([np.interp(at, u, q) for q in line.T])
            free = np.array(open_at(x)) > SEEN; free = free | np.r_[free[1:], False] | np.r_[False, free[:-1]]; edge = np.flatnonzero(np.diff(np.r_[0, free, 0]))
            out += [dict(name=n, on=on, thick=thick, points=np.round(_straight(x[a:b]), 1).tolist()) for a, b in edge.reshape(-1, 2)]
    return out


def _open(): return "[\n" + ",\n".join(json.dumps(w, ensure_ascii=False) for w in in_the_open()) + "\n]\n"


def _wanted():
    """Every file and what it is made of: wires, and the plugs on their ends."""
    import ends
    return {**{n: [(c, thick, lay.H.SHADE[lay.H.harness()[c]["drawn"]], np.round(line, 2).tolist()) for c, thick, line in wires] for n, wires in files().items()}, **{n: ends.said(row) for n, row in ends.files().items()}}


def _there():
    """The STEP files of this folder and of tools/, by their names in files.json."""
    return {f.relative_to(lay.HERE).with_suffix("").as_posix(): f for f in sorted([*lay.HERE.glob("*.step"), *lay.HERE.glob("tools/*.step")])}


def _sums(name, of):
    """What a file was made of, and the file as it was written."""
    said = json.dumps(of); f = lay.HERE / f"{name}.step"
    return [hashlib.sha256(b).hexdigest()[:16] for b in (said.encode(), f.read_bytes().replace(b"\r\n", b"\n") if f.exists() else b"")]


def stale():
    """What is not as it was drawn: in words."""
    known, wanted = json.loads(MADE.read_text(encoding="utf-8")) if MADE.exists() else {}, _wanted()
    return [f"{n}.step is not of the {'plugs as they sit in their sockets today' if n.partition('-plugs')[1] else 'wires in laid.json, cut in the middle of the bores'}: run Hardware/cables/draw.py" for n, of in wanted.items() if known.get(n) != _sums(n, of)] + [
        f"{n}.step belongs to no section any more: run Hardware/cables/draw.py" for n in _there() if n not in wanted] + (
        ["open.json does not hold the wires that lie in the open today: run Hardware/cables/draw.py"] if not OPEN.exists() or OPEN.read_text(encoding="utf-8") != _open() else [])


def main():
    import ends
    known, wanted, wires, plugs = json.loads(MADE.read_text(encoding="utf-8")) if MADE.exists() else {}, _wanted(), files(), ends.files()
    for n, f in _there().items():
        if n not in wanted: f.unlink(); print(f"{n}.step: gone")
    for name, of in wanted.items():
        new = known.get(name) != _sums(name, of); (lay.HERE / f"{name}.step").parent.mkdir(exist_ok=True)
        if new: write(name, [(n, lay.H.SHADE[lay.H.harness()[n]["drawn"]], solid(line, thick)) for n, thick, line in wires[name]] if name in wires else [(p["name"], colour, s, other) for p in plugs[name] for s, colour, other in [ends.solid(p)]])
        print(f"{name}.step: {len(of)} {'wires' if name in wires else 'plugs'}, {(lay.HERE / f'{name}.step').stat().st_size / 1e6:.1f} MB{'' if new else ', as it was'}")
    MADE.write_text(json.dumps({n: _sums(n, of) for n, of in wanted.items()}, indent=0) + "\n", encoding="utf-8", newline="\n"); OPEN.write_text(text := _open(), encoding="utf-8", newline="\n")
    print(f"open.json: {len(rows := json.loads(text))} stretches of wire that can be touched from outside, {sum(len(w['points']) - 1 for w in rows)} straight pieces")


if __name__ == "__main__":
    main()
