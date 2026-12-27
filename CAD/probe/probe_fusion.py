"""The touch probe as a tool: a bought probe with a round shank, and the milled foot that holds it on a tool plate.

Drawn by python CAD/trials/trials.py draw, which needs no Fusion and writes the foot's STEP file beside its script. CAD/bought/bought_fusion.py takes the files into the
arm's model in Fusion.

Frame, in mm: the tool face is z = 0 and the probe reaches out along z; x points to the wrist camera, and the tool plate's wires leave towards -y.

  probe foot    a square of 20 mm plate, both faces as supplied. The probe's shank slides into its bore until the probe's back lies on the foot; two M3 x 20 from the side
                press the shank against the bore's far wall. Four M3 x 10 through the tool plate's back hold it, in the same four holes as the gripper's motor. The probe's
                cable is tied through the hole beside the edge. Four spare M3 at the front's corners, for whatever comes later
  probe()       the bought one, in its published sizes. Another probe is other sizes in CAD/dims.py: PROBE_SHANK, PROBE_BODY, PROBE_STYLUS

Why it is like this: "The touch probe" in docs/mechanics.md.
"""

import importlib
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import dims  # noqa: E402
import parts_fusion as pf  # noqa: E402

importlib.reload(dims)
importlib.reload(pf)
from dims import *  # noqa: E402,F401,F403

PARTS = ["probe foot"]


def levels():
    """Heights over the tool face: the foot's two faces, the end of the probe's body, the stylus's tip."""
    front = TOOL_PLATE + PROBE_FOOT[1]
    return TOOL_PLATE, front, front + PROBE_BODY[1], front + PROBE_BODY[1] + PROBE_STYLUS[0]


def foot_screws():
    """The four from the back: where each one's thread begins, on the foot's back."""
    r, seats = TOOL_MOTOR
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), TOOL_PLATE) for a in seats]


def shank_screws():
    """The two from the side: the point under each one's head. They point along +x."""
    low = levels()[0]
    return [((PROBE_BORE - PROBE_SHANK[0]) / 2 - PROBE_SHANK[0] / 2 - 20.0, 0.0, low + z) for z in PROBE_SCREWS]


def probe_foot():
    low, front, _, _ = levels()
    half = PROBE_FOOT[0] / 2
    s = pf.rounded([-half, -half, low], [half, half, front], 2, PROBE_FOOT_CORNER)
    s.cut_cyl([0, 0, low - 1], [0, 0, front + 1], PROBE_BORE)
    for x, y, z in foot_screws():
        s.cut_cyl([x, y, z - 1], [x, y, z + PROBE_THREAD], M3_TAP)
    for _, y, z in shank_screws():
        s.cut_cyl([-half - 1, y, z], [0, y, z], M3_TAP)
        s.cut_cyl([-half - 1, y, z], [-PROBE_SHANK[0] / 2 - PROBE_SCREW_IN, y, z], PROBE_SCREW_WAY)
    for i in (1, -1):
        for j in (1, -1):
            s.cut_cyl([i * PROBE_SPARE, j * PROBE_SPARE, front - PROBE_THREAD], [i * PROBE_SPARE, j * PROBE_SPARE, front + 1], M3_TAP)
    x, y, d = PROBE_TIE
    s.cut_cyl([x, y, low - 1], [x, y, front + 1], d)
    return s


def probe():
    """The bought probe: shank, body, seal, and the stylus with its ball."""
    _, back, end, tip = levels()
    (thick, long), (body, _), (reach, stem, ball) = PROBE_SHANK, PROBE_BODY, PROBE_STYLUS
    s = pf.Solid()
    s.add_cyl([0, 0, back - long], [0, 0, back + 1], thick)
    s.add_cyl([0, 0, back], [0, 0, end - PROBE_SEAL[1]], body)
    s.add_cyl([0, 0, end - PROBE_SEAL[1] - 1], [0, 0, end], PROBE_SEAL[0])
    s.add_cyl([0, 0, end - 1], [0, 0, end + PROBE_NOSE[1]], PROBE_NOSE[0])
    s.add_cyl([0, 0, end], [0, 0, tip - ball / 2], stem)
    return s, ([0, 0, tip - ball / 2], ball)


MAKE = {"probe foot": probe_foot}
