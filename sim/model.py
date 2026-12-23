"""The arm as a MuJoCo model, built from arm/arm.toml, arm/joints.toml and arm/bought.toml.

    xml = build_xml()            # the model as MuJoCo's XML text
    model, data = load_model()   # the same, loaded
    load_model(fitted={"gripper"})   # with a tool, camera or slip ring of arm/bought.toml fitted

What is in the model:
  - one turning joint per arm joint, with its limits, named J1..J6;
  - each part we make, as its plain shape, on the link it moves with;
  - each EYOU joint as two cylinders: its body on the link that holds it, its output stage on the
    link it turns;
  - everything bought, as plain shapes on the link that carries it; wires are chains of round-ended rods;
  - the bench as a plane at z = 0;
  - a body "tool" fixed on the tool face, in the tool face's own frame (x = up, z = out), with a
    site "tool_face" at its origin;
  - a position motor per joint: it takes a target angle, as the real joints will. Gravity is
    cancelled on the arm's links: this model is for kinematics and collisions, not yet for forces.

An application adds its own things through build_xml's arguments, as MuJoCo XML:
    tool   = shapes that ride on the tool face (a gripper, a hotend), in the tool face's frame
    world  = things standing on the bench, and loose bodies
    extra  = top-level elements (options, the tool's own motors)
sim/shapes.py writes such XML from millimetres.

MuJoCo works in metres; the description is in millimetres.

Run this file to write the XML next to it:  python sim/model.py
"""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.append(str(REPO / "arm"))
import bought  # noqa: E402

MM = 0.001

LINK_COLOURS = ["0.55 0.55 0.55 1", "0.60 0.66 0.74 1", "0.74 0.66 0.52 1", "0.60 0.72 0.62 1",
                "0.72 0.60 0.60 1", "0.62 0.62 0.76 1", "0.76 0.72 0.55 1"]
JOINT_COLOUR = "0.35 0.62 0.35 1"
BOUGHT_COLOUR = "0.90 0.55 0.20 1"


def _v(values, scale=MM):
    return " ".join(f"{float(x) * scale:.6g}" for x in values)


def _along(point, axis, distance):
    return [point[i] + axis[i] * distance for i in range(3)]


def _coloured(geom, link):
    return geom if "rgba" in geom else geom.replace("<geom ", f'<geom rgba="{LINK_COLOURS[link]}" ', 1)


def _bought(s):
    """One shape of arm/bought.toml as MuJoCo's XML: one geom, or a rod for each stretch of a wire."""
    colour = f'rgba="{BOUGHT_COLOUR}"'
    if s["kind"] in ("box", "strip"):
        yield (f'<geom name="{s["name"]}" mass="{s["mass"]:.6g}" {colour} type="box" pos="{_v(s["at"])}" '
               f'xyaxes="{_v(s["axes"][:, 0], 1)} {_v(s["axes"][:, 1], 1)}" size="{_v(s["size"] / 2)}"/>')
    elif s["kind"] == "weight":
        yield (f'<geom name="{s["name"]}" mass="{s["mass"]:.6g}" {colour} type="sphere" pos="{_v(s["at"])}" size="0.002" '
               f'contype="0" conaffinity="0"/>')
    elif s["kind"] == "cylinder":
        a, b = s["ends"]
        yield (f'<geom name="{s["name"]}" mass="{s["mass"]:.6g}" {colour} type="cylinder" fromto="{_v(a)} {_v(b)}" '
               f'size="{s["d"] / 2 * MM:.6g}"/>')
    else:
        legs = list(zip(s["points"], s["points"][1:]))
        long = sum(np.linalg.norm(b - a) for a, b in legs)
        for i, (a, b) in enumerate(legs):
            name, mass = s["name"] + (f", stretch {i + 1}" if i else ""), s["mass"] * np.linalg.norm(b - a) / long
            yield (f'<geom name="{name}" mass="{mass:.6g}" {colour} type="capsule" fromto="{_v(a)} {_v(b)}" '
                   f'size="{s["d"] / 2 * MM:.6g}"/>')


def build_xml(tool: str = "", world: str = "", extra: str = "", fitted=()) -> str:
    arm = tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    catalogue = tomllib.loads((REPO / "arm" / "joints.toml").read_text(encoding="utf-8"))
    joints = arm["joint"]
    order = ["bench"] + [j["name"] for j in joints]     # link 0 is fixed; link i turns with joint i
    geoms = {name: [] for name in order}

    for p in arm["part"]:
        common = f'name="{p["name"]}" mass="{p["mass"]}"'
        if p["shape"] == "box":
            lo, hi = np.array(p["min"], float), np.array(p["max"], float)
            geoms[p["moves_with"]].append(
                f'<geom {common} type="box" pos="{_v((lo + hi) / 2)}" size="{_v((hi - lo) / 2)}"/>')
        elif p["shape"] == "cylinder":
            geoms[p["moves_with"]].append(
                f'<geom {common} type="cylinder" fromto="{_v(p["from"])} {_v(p["to"])}" '
                f'size="{p["diameter"] / 2 * MM:.6g}"/>')
        else:
            raise ValueError(f"part {p['name']!r}: unknown shape {p['shape']!r}")

    for i, j in enumerate(joints):
        spec = catalogue[j["model"]]
        back = [-a for a in j["axis"]]
        ring = _along(j["output_face"], back, spec["ring_to_output"])
        rear = _along(ring, back, spec["body_len"])
        mass = spec["mass_brake"] if j["brake"] else spec["mass_no_brake"]
        geoms[order[i]].append(
            f'<geom name="{j["name"]} body" type="cylinder" fromto="{_v(ring)} {_v(rear)}" '
            f'size="{spec["body_d"] / 2 * MM:.6g}" mass="{mass * 0.8:.4g}" rgba="{JOINT_COLOUR}"/>')
        geoms[order[i + 1]].append(
            f'<geom name="{j["name"]} output" type="cylinder" fromto="{_v(j["output_face"])} {_v(ring)}" '
            f'size="{spec["out_d"] / 2 * MM:.6g}" mass="{mass * 0.2:.4g}" rgba="{JOINT_COLOUR}"/>')

    for s in bought.shapes(fitted, REPO / "arm"):
        geoms[s["on"]] += _bought(s)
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
        '  <worldbody>',
        '    <light pos="0.4 -0.6 1.5" dir="-0.2 0.3 -1"/>',
        '    <geom name="bench" type="plane" size="1.2 1.2 0.01" rgba="0.86 0.82 0.74 1"/>',
    ]
    for g in geoms["bench"]:
        lines.append("    " + _coloured(g, 0))
    indent = "    "
    for i, j in enumerate(joints, start=1):
        lines.append(f'{indent}<body name="link{i}" gravcomp="1">')
        indent += "  "
        lo, hi = np.radians(j["limit"])
        lines.append(f'{indent}<joint name="{j["name"]}" type="hinge" pos="{_v(j["output_face"])}" '
                     f'axis="{_v(j["axis"], 1)}" range="{lo:.6f} {hi:.6f}" damping="2" armature="0.05"/>')
        for g in geoms[j["name"]]:
            lines.append(indent + _coloured(g, i))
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


def load_model(tool: str = "", world: str = "", extra: str = "", fitted=()):
    model = mujoco.MjModel.from_xml_string(build_xml(tool, world, extra, fitted))
    return model, mujoco.MjData(model)


if __name__ == "__main__":
    target = Path(__file__).with_name("arm.xml")
    target.write_text(build_xml(), encoding="utf-8")
    model, _ = load_model()
    print(f"wrote {target.name}: {model.njnt} joints, {model.ngeom} shapes, {model.nu} motors")
