"""Shapes for a scene or a tool, written as MuJoCo XML from millimetres.

Each function returns XML text for sim/model.py's build_xml (its `tool` or `world` argument).
Positions are in the frame the text will be placed in: the bench's for `world`, the tool face's own
(x = up, z = out) for `tool`.
"""

from __future__ import annotations

import math

import numpy as np

MM = 0.001


def _v(values, scale=MM):
    return " ".join(f"{float(x) * scale:.6g}" for x in values)


def _attrs(name, rgba, mass, more=""):
    text = f'name="{name}"' + (f" {more}" if more else "")
    if rgba:
        text += f' rgba="{rgba}"'
    if mass is not None:
        text += f' mass="{mass}"'
    return text


def box(name, lo, hi, rgba="", mass=None, more=""):
    lo, hi = np.array(lo, float), np.array(hi, float)
    return f'<geom {_attrs(name, rgba, mass, more)} type="box" pos="{_v((lo + hi) / 2)}" size="{_v((hi - lo) / 2)}"/>\n'


def cylinder(name, start, end, diameter, rgba="", mass=None):
    return (f'<geom {_attrs(name, rgba, mass)} type="cylinder" fromto="{_v(start)} {_v(end)}" '
            f'size="{diameter / 2 * MM:.6g}"/>\n')


def wall(name, base, axis, height, inner_d_base, inner_d_top, thickness=2.0, sides=20, rgba=""):
    """A round wall: a tube, or a cone when the two diameters differ. It is hollow, so things can
    be poured into it. `base` is the centre of its lower end, `axis` points from there to its
    other end. Built from flat plates, since MuJoCo has no hollow shapes."""
    base, a = np.array(base, float), np.array(axis, float)
    a /= np.linalg.norm(a)
    helper = np.array([1.0, 0.0, 0.0]) if abs(a[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    e1 = np.cross(a, helper)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(a, e1)
    r0, r1 = inner_d_base / 2, inner_d_top / 2
    slope = math.hypot(height, r1 - r0)
    half_width = (max(r0, r1) + thickness) * math.tan(math.pi / sides)
    text = ""
    for i in range(sides):
        phi = 2 * math.pi * i / sides
        radial = math.cos(phi) * e1 + math.sin(phi) * e2
        tangent = -math.sin(phi) * e1 + math.cos(phi) * e2
        along = (height * a + (r1 - r0) * radial) / slope          # up the wall
        normal = np.cross(tangent, along)                           # out of the wall
        centre = base + height / 2 * a + ((r0 + r1) / 2) * radial + thickness / 2 * normal
        text += (f'<geom {_attrs(f"{name} {i}", rgba, None)} type="box" pos="{_v(centre)}" '
                 f'xyaxes="{_v(tangent, 1)} {_v(along, 1)}" '
                 f'size="{half_width * MM:.6g} {slope / 2 * MM:.6g} {thickness / 2 * MM:.6g}"/>\n')
    return text


def loose_balls(name, centres, diameter, density=1600.0, rgba="0.15 0.15 0.15 1", friction=0.5):
    """Loose balls, each its own free body, at the given centres."""
    text = ""
    for i, c in enumerate(centres):
        text += (f'<body name="{name} {i}" pos="{_v(c)}"><freejoint/>'
                 f'<geom type="sphere" size="{diameter / 2 * MM:.6g}" density="{density}" rgba="{rgba}" '
                 f'friction="{friction} 0.005 0.0001" condim="3"/></body>\n')
    return text
