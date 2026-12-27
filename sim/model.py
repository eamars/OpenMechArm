"""The arm as a MuJoCo model, built from arm/arm.toml, arm/joints.toml and arm/bought.toml.

    xml = build_xml()            # the model as MuJoCo's XML text
    model, data = load_model()   # the same, loaded
    load_model(fitted={"hotend"})    # with a tool or camera of arm/bought.toml fitted
    load_model(skin="off")           # the printed skin: "seen" (left out, that is it), "touched" as well, or "off"

What is in the model:
  - one turning joint per arm joint, with its limits, named J1..J6;
  - each part we make, as it is drawn: its shape, weight and balance are taken from the CAD's own file (CAD/meshes.py), so the
    model changes with the CAD by itself. What touches is tested on convex pieces cut from the same file, "upper arm, piece 3";
  - each EYOU joint: EYOU's own 3D model to look at, where its file is there, and cylinders of its outline to touch. Its body is on
    the link that holds it, its output stage on the link it turns;
  - the printed skin (CAD/skin), with its weight, as solid as it is drawn. Nothing touches it unless asked for;
  - every screw where it sits, and everything else that is bought, as plain shapes on the link that carries it, the same as in
    Fusion; wires are chains of round-ended rods;
  - the bench as a plane at z = 0, seen as large as its top is (arm/bought.toml), though nothing falls off its edge;
  - a body "tool" fixed on the tool face, in the tool face's own frame (x = up, z = out), with a
    site "tool_face" at its origin;
  - a position motor per joint: it takes a target angle, as the real joints will. Gravity is
    cancelled on the arm's links: this model is for kinematics and collisions, not yet for forces.

MuJoCo's groups: 0 is seen and touched, 2 is only seen, 3 is only touched and not shown.

An application adds its own things through build_xml's arguments, as MuJoCo XML:
    tool   = shapes that ride on the tool face (a gripper, a hotend), in the tool face's frame
    world  = things standing on the bench, and loose bodies
    extra  = top-level elements (options, the tool's own motors)
sim/shapes.py writes such XML from millimetres.

MuJoCo works in metres; the description is in millimetres.

Run this file to write the XML next to it:  python sim/model.py
"""

from __future__ import annotations

import json
import sys
import tomllib
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path += [str(REPO / "arm"), str(REPO / "CAD")]
import bought  # noqa: E402
import meshes  # noqa: E402
import placing  # noqa: E402

MM = 0.001

METAL, COVER, JOINT = "0.36 0.36 0.38 1", "0.88 0.87 0.84 1", "0.13 0.13 0.15 1"     # as in Fusion: dark grey, white, the maker's black
SKIN = {"white": COVER, "black": "0.1 0.1 0.11 1"}
SEEN, TOUCHED = 'group="2" contype="0" conaffinity="0"', 'group="3" mass="0"'


def _v(values, scale=MM):
    return " ".join(f"{float(x) * scale:.6g}" for x in values)


def _along(point, axis, distance):
    return [point[i] + axis[i] * distance for i in range(3)]


def thing(name):
    """What a shape belongs to: "upper arm, piece 3" to "upper arm"."""
    return name.split(", piece ")[0].split(", stretch ")[0]


def _parts():
    """Every drawn part: (the link it is on, its geoms, its meshes)."""
    for name, p in meshes.parts().items():
        slug, colour = name.replace(" ", "_"), COVER if p["material"] == "ABS" else METAL
        geoms = [f'<geom name="{name}" type="mesh" mesh="{slug}" mass="{p["mass"]:.6g}" rgba="{colour}" {SEEN}/>']
        assets = [f'<mesh name="{slug}" file="{meshes.KEPT / p["seen"]}" scale="{MM} {MM} {MM}" inertia="exact"/>']
        for i, corners in enumerate(p["pieces"], 1):
            geoms.append(f'<geom name="{name}, piece {i}" type="mesh" mesh="{slug}_{i}" rgba="{colour}" {TOUCHED}/>')
            assets.append(f'<mesh name="{slug}_{i}" vertex="{_v(np.ravel(corners))}" inertia="convex"/>')
        yield p["on"], geoms, assets


def _skin(touched):
    """The printed skin, piece by piece: (the link it is on, its geoms, its meshes)."""
    for name, p in meshes.skin().items():
        slug, colour = name.replace(" ", "_").replace(",", ""), SKIN[p["colour"]]
        geoms = [f'<geom name="{name}" type="mesh" mesh="{slug}" mass="{p["mass"]:.6g}" rgba="{colour}" {SEEN}/>']
        assets = [f'<mesh name="{slug}" file="{meshes.KEPT / p["seen"]}" scale="{MM} {MM} {MM}" inertia="exact"/>']
        for i, corners in enumerate(p["pieces"] if touched else (), 1):
            geoms.append(f'<geom name="{name}, piece {i}" type="mesh" mesh="{slug}_{i}" rgba="{colour}" {TOUCHED}/>')
            assets.append(f'<mesh name="{slug}_{i}" vertex="{_v(np.ravel(corners))}" inertia="convex"/>')
        yield p["on"], geoms, assets


def _joint(j, spec):
    """One EYOU joint: (its body's geoms, its output stage's, its meshes)."""
    back = [-a for a in j["axis"]]
    ring = _along(j["output_face"], back, spec["ring_to_output"])
    rear, front = _along(ring, back, spec["body_len"]), _along(ring, back, spec["ring_long"])
    mass, look, name = spec["mass_brake"] if j["brake"] else spec["mass_no_brake"], meshes.looks(j["model"]), j["name"]
    hidden = 'group="3"' if look else ""
    rod = lambda n, a, b, d, kg: f'<geom name="{n}" type="cylinder" fromto="{_v(a)} {_v(b)}" size="{d / 2 * MM:.6g}" mass="{kg:.4g}" rgba="{JOINT}" {hidden}/>'
    body = [rod(f"{name} body", ring, rear, spec["body_d"], mass * 0.8), rod(f"{name} body, ring", ring, front, spec["ring_d"], 0)]
    if spec.get("back_out"):
        body.append(rod(f"{name} body, back", rear, _along(rear, back, spec["back_out"]), spec["body_d"], 0))
    output, assets = [rod(f"{name} output", j["output_face"], ring, spec["out_d"], mass * 0.2)], []
    if look:
        x, y, _ = placing.stand(j)
        for half, geoms in (("body", body), ("output", output)):
            slug = f"{j['model']}_{half}"
            geoms.append(f'<geom name="{name} {half}, look" type="mesh" mesh="{slug}" pos="{_v(j["output_face"])}" xyaxes="{_v(x, 1)} {_v(y, 1)}" '
                         f'mass="0" rgba="{JOINT}" {SEEN}/>')
            assets.append(f'<mesh name="{slug}" file="{meshes.KEPT / look[half]}" scale="{MM} {MM} {MM}" inertia="shell"/>')
    return body, output, assets


def _tube(a, b, d, bore, sides=48):
    """A cylinder with a hole through it, for the eye: MuJoCo has none. As a mesh's corners and faces."""
    a, b = np.array(a, float), np.array(b, float)
    x, y, z = (np.array(v) for v in placing.frame(b - a))
    turn = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    ring = np.outer(np.cos(turn), y) + np.outer(np.sin(turn), z)
    corners = np.concatenate([a + ring * d / 2, b + ring * d / 2, a + ring * bore / 2, b + ring * bore / 2])
    faces = []
    for i in range(sides):
        k = (i + 1) % sides
        for p, q, r, s in ((i, k, sides + k, sides + i), (2 * sides + k, 2 * sides + i, 3 * sides + i, 3 * sides + k),
                           (k, i, 2 * sides + i, 2 * sides + k), (sides + i, sides + k, 3 * sides + k, 3 * sides + i)):
            faces += [p, q, r, p, r, s]
    return f'vertex="{_v(np.ravel(corners))}" face="{" ".join(map(str, faces))}"'


def _bought(s, assets):
    """One shape of arm/bought.toml as MuJoCo's XML: one geom, or a rod for each stretch of a wire."""
    colour = 'rgba="{:.3g} {:.3g} {:.3g} 1"'.format(*next(c for w, c in bought.COLOURS if w in s["name"]))
    if s.get("shown"):                          # one of our own: the board is seen, its room is what can be touched
        name, o, r = s["board"]
        assets.append(f'<mesh name="{name}" file="{meshes.KEPT / meshes.board(name)["seen"]}" scale="{MM} {MM} {MM}" inertia="shell"/>')
        yield f'<geom name="{s["name"]}, look" type="mesh" mesh="{name}" pos="{_v(o)}" xyaxes="{_v(r[:, 0], 1)} {_v(r[:, 1], 1)}" mass="0" {colour} {SEEN}/>'
    if s["kind"] in ("box", "strip"):
        yield (f'<geom name="{s["name"]}" mass="{s["mass"]:.6g}" {colour} {'group="3"' if "board" in s else ""} type="box" pos="{_v(s["at"])}" '
               f'xyaxes="{_v(s["axes"][:, 0], 1)} {_v(s["axes"][:, 1], 1)}" size="{_v(s["size"] / 2)}"/>')
    elif s["kind"] == "cylinder":
        a, b = s["ends"]
        yield (f'<geom name="{s["name"]}" mass="{s["mass"]:.6g}" {colour} type="cylinder" fromto="{_v(a)} {_v(b)}" '
               f'size="{s["d"] / 2 * MM:.6g}" {"group=" + chr(34) + "3" + chr(34) if s["bore"] or "board" in s else ""}/>')
        if s["bore"]:
            slug = s["name"].replace(" ", "_").replace(",", "")
            assets.append(f'<mesh name="{slug}" {_tube(a, b, s["d"], s["bore"])} inertia="shell"/>')
            yield f'<geom name="{s["name"]}, look" type="mesh" mesh="{slug}" mass="0" {colour} {SEEN}/>'
    elif s["kind"] == "wire":
        legs = list(zip(s["points"], s["points"][1:]))
        long = sum(np.linalg.norm(b - a) for a, b in legs)
        for i, (a, b) in enumerate(legs):
            name, mass = s["name"] + (f", stretch {i + 1}" if i else ""), s["mass"] * np.linalg.norm(b - a) / long
            yield (f'<geom name="{name}" mass="{mass:.6g}" {colour} type="capsule" fromto="{_v(a)} {_v(b)}" '
                   f'size="{s["d"] / 2 * MM:.6g}"/>')


def _screws(there):
    """Every screw that is on, by the names of the bought things that are there: (the link, its geoms)."""
    colour = 'rgba="{:.3g} {:.3g} {:.3g} 1"'.format(*next(c for w, c in bought.COLOURS if w in "screw"))
    for g in meshes.screws():
        if g["holds"] and g["holds"] not in there:
            continue
        volume = [np.linalg.norm(np.subtract(b, a)) * d ** 2 for a, b, d in g["rods"]]
        yield g["on"], [f'<geom name="{g["name"]}{f", piece {i}" if i else ""}" type="cylinder" fromto="{_v(a)} {_v(b)}" size="{d / 2 * MM:.6g}" '
                        f'mass="{g["mass"] * v / sum(volume):.4g}" {colour}/>' for i, ((a, b, d), v) in enumerate(zip(g["rods"], volume))]


def build_xml(tool: str = "", world: str = "", extra: str = "", fitted=(), skin="seen") -> str:
    if skin not in ("off", "seen", "touched"):
        raise ValueError(f"skin is off, seen or touched, not {skin}")
    arm = tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    catalogue = tomllib.loads((REPO / "arm" / "joints.toml").read_text(encoding="utf-8"))
    joints = arm["joint"]
    order = ["bench"] + [j["name"] for j in joints]     # link 0 is fixed; link i turns with joint i
    geoms = {name: [] for name in order}

    assets = []
    for on, made, seen in [*_parts(), *(_skin(skin == "touched") if skin != "off" else ())]:
        geoms[on] += made
        assets += seen
    for i, j in enumerate(joints):
        body, output, seen = _joint(j, catalogue[j["model"]])
        geoms[order[i]] += body
        geoms[order[i + 1]] += output
        assets += seen
    (rear, left), (front, right) = bought.bench(REPO / "arm")
    things = bought.shapes(fitted, REPO / "arm")
    for s in things:
        geoms[s["on"]] += _bought(s, assets)
    if set(bought.AS_DRAWN) <= set(fitted):         # and the cables as they are laid, where something can touch them from outside: Hardware/cables/draw.py writes them
        for i, w in enumerate(json.loads((REPO / "Hardware" / "cables" / "open.json").read_text(encoding="utf-8"))):
            geoms[w["on"]] += _bought(dict(kind="wire", name=f"wires, as laid: {w['name']} ({i})", points=np.array(w["points"], float), d=w["thick"], mass=0.0), assets)
    for on, made in _screws({s["name"] for s in things}):
        geoms[on] += made
    for c in bought.cameras(fitted, REPO / "arm"):
        geoms[c["on"]].append(f'<camera name="{c["name"]}" pos="{_v(c["at"])}" xyaxes="{_v(c["right"], 1)} {_v(c["up"], 1)}" fovy="{c["fovy"]:.3f}"/>')

    face = arm["tool_face"]
    out, up = np.array(face["out"], float), np.array(face["up"], float)
    tool_body = [
        f'<body name="tool" gravcomp="1" pos="{_v(face["centre"])}" xyaxes="{_v(up, 1)} {_v(np.cross(out, up), 1)}">',
        '  <site name="tool_face" size="0.004" rgba="0.85 0.2 0.15 1"/>',
        *("  " + line for line in tool.strip().splitlines()),
        "</body>",
    ]

    lines = [
        f'<mujoco model="{arm["arm"]["name"]}">',
        '  <compiler angle="radian" autolimits="true"/>',
        '  <option gravity="0 0 -9.81"/>',
        '  <visual><global offwidth="1600" offheight="1000"/><headlight ambient="0.45 0.45 0.45"/></visual>',
        '  <default><geom rgba="0.7 0.7 0.7 1"/></default>',
        '  <asset><texture type="skybox" builtin="gradient" rgb1="0.93 0.95 0.97" rgb2="0.80 0.84 0.88" width="256" height="256"/></asset>',
        "  <asset>", *("    " + a for a in dict.fromkeys(assets)), "  </asset>",
        '  <worldbody>',
        '    <light pos="0.4 -0.6 1.5" dir="-0.2 0.3 -1"/>',
        f'    <geom name="bench" type="plane" pos="{(rear + front) / 2000:g} {(left + right) / 2000:g} 0" size="{(front - rear) / 2000:g} {(right - left) / 2000:g} 0.01" rgba="0.86 0.82 0.74 1"/>',
    ]
    for g in geoms["bench"]:
        lines.append("    " + g)
    indent = "    "
    for i, j in enumerate(joints, start=1):
        lines.append(f'{indent}<body name="link{i}" gravcomp="1">')
        indent += "  "
        lo, hi = np.radians(j["limit"])
        lines.append(f'{indent}<joint name="{j["name"]}" type="hinge" pos="{_v(j["output_face"])}" '
                     f'axis="{_v(j["axis"], 1)}" range="{lo:.6f} {hi:.6f}" damping="2" armature="0.05"/>')
        for g in geoms[j["name"]]:
            lines.append(indent + g)
        if i == len(joints):
            lines += [indent + line for line in tool_body]
    for i in range(len(joints), 0, -1):
        indent = indent[:-2]
        lines.append(f"{indent}</body>")
    # After the arm, so that the arm's six joints stay first in MuJoCo's joint arrays.
    lines += ["    " + line for line in world.strip().splitlines()]
    lines.append("  </worldbody>")
    # A joint's output stage passes through the plate of the link that holds it, so neighbouring
    # links overlap there by design. MuJoCo already ignores contact between neighbours, except
    # between the fixed base and the first link: that pair is named here.
    lines.append('  <contact><exclude body1="world" body2="link1"/></contact>')
    lines.append("  <actuator>")
    for j in joints:
        lo, hi = np.radians(j["limit"])
        lines.append(f'    <position name="{j["name"]} target" joint="{j["name"]}" kp="3000" kv="100" '
                     f'ctrlrange="{lo:.6f} {hi:.6f}"/>')
    lines.append("  </actuator>")
    # After the arm's own motors, so that they stay first in MuJoCo's control array.
    lines += ["  " + line for line in extra.strip().splitlines()]
    lines.append("</mujoco>")
    return "\n".join(lines) + "\n"


def load_model(tool: str = "", world: str = "", extra: str = "", fitted=(), skin="seen"):
    model = mujoco.MjModel.from_xml_string(build_xml(tool, world, extra, fitted, skin))
    return model, mujoco.MjData(model)


if __name__ == "__main__":
    target = Path(__file__).with_name("arm.xml")
    target.write_text(build_xml(), encoding="utf-8")
    model, _ = load_model()
    print(f"wrote {target.name}: {model.njnt} joints, {model.ngeom} shapes, {model.nu} motors")
