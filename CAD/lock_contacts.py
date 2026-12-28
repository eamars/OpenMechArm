"""Every pair of surfaces that touch in the tool lock and at a tool's holder: what presses on it, what the softer side stands, how far it slides,
how it is damaged first, and whether it gets to CHANGES changes. Hand sums from the sizes in dims.py and the forces of tool_mount.py; and the lock
ring bent by finite elements (ring.py's own mesh and way of counting) as a knock on the tool bends it, which no other sum here does.

Run:  python CAD/lock_contacts.py            two minutes, three processes: the ring is bent some forty times
      python CAD/lock_contacts.py 5 11       the same, but only these contacts' rows are printed

Marks behind the figures:  (s) summed from the drawing, with the repo's own sizes and forces
                           (n) from a named source: MATERIAL, FRICTION, WEAR and what follows them below, or the file named in the line
                           (a) assumed

Wear is counted by Archard's law, volume = K x force x way / hardness. K comes from handbook bands that are a factor of ten wide to either side:
every "after so many changes" here is an estimate, never a result. Nothing here has been measured.
"""

from __future__ import annotations

import math
import os
import sys
import textwrap
import tomllib
from functools import lru_cache
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from pypardiso import PyPardisoSolver
from scipy.spatial import cKDTree

REPO = next(p for p in Path(__file__).resolve().parents if (p / "CAD" / "dims.py").exists())
sys.path[:0] = [p for p in (str(REPO / n) for n in ("CAD", "arm", "sim", "sim/apps")) if p not in sys.path]
import dims as D  # noqa: E402
import holders  # noqa: E402
import loads  # noqa: E402
import ring as lock_ring  # noqa: E402
import sizing  # noqa: E402
import tool_mount as T  # noqa: E402
from looked import until  # noqa: E402
from workers import side_by_side  # noqa: E402

CHANGES = 20_000                # what the lock is to stand: ten changes a day for five and a half years (the coordinator's figure; the owner may change it)
# One change = one tool put back and another taken. What is on the arm (ring, springs, rollers, hub, posts, pins, switch) goes through both: the ring opens
# once and shuts once. A tool and its holder go through one of the two: with two tools taking turns, each is taken CHANGES / 2 times (assumed)
KG = 9.80665                    # a Brinell or Vickers number, kgf/mm², as MPa

# ---- materials: E MPa, Poisson, yield MPa, the pressure a lasting dent needs MPa (= its hardness number), its hardness in words, the source
MATERIAL = {
    "6061-T651": (68900.0, 0.33, loads.YIELD, 95 * KG, "95 HB",
                  "the Aluminum Association's typical values, as on ASM's data sheet for 6061-T6 and T651: E 68.9 GPa, 95 HB. The yield is CAD/loads.py's"),
    "42CrMo4": (lock_ring.E, lock_ring.NU, T.RING_YIELD, 300 * KG, "about 30 HRC under its skin",
                "the lock ring, bought quenched and tempered: EN 10083-3, 42CrMo4+QT, 16 to 40 mm: yield 750, tensile 1000 to 1200 MPa. From memory"),
    "ring's skin": (lock_ring.E, lock_ring.NU, None, 690 * KG, "about 700 HV",
                    "the same steel nitrocarburised and oxidised after milling (QPQ): 685 to 711 HV0.2 at the surface, where the bare steel had 344, in a layer 9 to 24 µm thick: "
                    "'The effect of QPQ treatment on the wear and corrosion resistance of 42CrMo bearing steel', PMC12624107"),
    "screw 12.9": (lock_ring.E, lock_ring.NU, 1100.0, 410 * KG, "39 to 44 HRC (385 to 435 HV)", "ISO 898-1, class 12.9: proof 970 MPa, yield 1100 MPa. From memory"),
    "bearing steel": (208e3, 0.3, None, 700 * KG, "58 HRC or more (about 700 HV)", "the BOM asks HRC 58 or more of the rollers; E as in CAD/tool_mount.py's Hertz sum"),
    "disc spring": (lock_ring.E, lock_ring.NU, 1400.0, 460 * KG, "42 to 52 HRC", "DIN EN 16983 (was DIN 2093), group 1, 51CrV4 or C67S: yield 1400 to 1600 MPa. From memory"),
    "washer": (lock_ring.E, lock_ring.NU, None, 140 * KG, "140 HV", "ISO 7093-1, hardness class 140 HV: assumed, the BOM names none"),
}
# what the ring could be made of: yield MPa, and the source
RING_OF = {
    "42CrMo4 (4140), bought quenched and tempered, with or without the skin (as drawn: with it)": (MATERIAL["42CrMo4"][2], "as above"),
    "C45, bought quenched and tempered": (490.0, "EN 10083-2, C45+QT up to 16 mm: yield 490, tensile 700 to 850 MPa. From memory"),
    "C45, normalised": (355.0, "45# of GB/T 699: yield 355, tensile 600 MPa"),
}
FIRST = 1.79                    # x yield: the highest pressure along a line contact at which the metal under it first yields (Johnson, Contact Mechanics, 1985, chapter 6. From memory)
BALL_RATED = T.RATED            # GPa: ISO 76, the pressure that leaves a dent of 1/10,000 of the ball's diameter in a ball bearing
UNDER_HEAD = (360.0, 0.7)       # MPa that AlMgSi1 F31 (6082-T6) stands under a screw's head, and the part of it to keep to where no dent is allowed: VDI 2230 (2015),
#                                 as Bossard's technical paper F-040 gives it; read in a search engine's summary only. CAD/loads.py takes 386 for 6061-T6
EPOXY = 80.0                    # MPa a filled epoxy stands in compression before it flows (assumed: makers give 60 to 100, and much less near its glass temperature)
WOOD = 35.0                     # MPa a hard wooden bench top needs for a dent (assumed: Brinell hardness of beech, 34 N/mm²)

# ---- friction: what a pair slides with. VDI 2230's classes for steel on steel (B, C, D as Bossard's technical paper gives them; A from memory)
FRICTION = {
    "steel on steel, a paste with MoS2, graphite or PTFE": (0.04, 0.10, "VDI 2230, class A"),
    "steel on steel, blackened or phosphated, greased or oiled": (0.08, 0.16, "VDI 2230, class B"),
    "steel on steel, as delivered, a trace of oil": (0.14, 0.24, "VDI 2230, class C"),
    "steel on steel, dry and clean": (0.20, 0.35, "VDI 2230, class D"),
    "bare 42CrMo on a bearing ball, dry, rubbed for half an hour": (0.56, 0.56, "the paper named at RING_OF: ball on disc, 10 N"),
    "the same steel nitrocarburised and oxidised, dry": (0.33, 0.38, "the same paper"),
    "steel on aluminium, dry": (0.47, 0.61, "handbook table (CRC), from memory: sliding, at rest"),
    "aluminium on aluminium, dry": (1.05, 1.4, "handbook table (CRC), from memory: at rest 1.05 to 1.35, sliding 1.4"),
}
# ---- wear: Archard's K in volume = K x force x way / hardness, without the 3 that some tables put under it: least, middle, most; and where the band comes from
WEAR = {
    "steel on steel, greased": (3e-7, 3e-6, 3e-5, "Rabinowicz's bands for like metals (Friction and Wear of Materials; Wear Control Handbook, 1980), from memory and not found again: "
                                                  "3e-7 with excellent lubrication, 1e-5 with good, 1e-4 with poor. Grease on a slow slide in the open is taken from excellent to between good and poor"),
    "steel on steel, dry": (4e-5, 3e-4, 2e-3, "Archard and Hirst 1956, as in Wikipedia's 'Wear coefficient', divided by the 3 of that table's formula: hard tool steel on itself 4e-5, "
                                              "mild steel on itself 2e-3; the middle between them"),
    "steel on aluminium, greased": (3e-6, 3e-5, 3e-4, "assumed: ten times the steel pair's, as the aluminium is the soft side and smears"),
    "steel on aluminium, dry": (4e-5, 3e-4, 2e-3, "assumed: as steel on steel, dry"),
    "aluminium on aluminium, dry": (2e-4, 2e-3, 2e-2, "assumed: from mild steel on itself, 2e-3, upwards and downwards by ten: like on like, the worst kind of pair"),
    "gold on gold": (1e-5, 1e-4, 5e-4, "Rabinowicz's bands for like metals, as above: good lubrication, poor lubrication, none"),
}
# ---- what is bought, by its maker's sheet
PIN_FORCE = (25 * KG / 1000, 120 * KG / 1000, 1.14, 2.29)     # N free, N at the middle of its way, mm there, mm at its end: Mill-Max 0853 and 0851, catalogue page 28
PIN_LIFE, PIN_GOLD = 1_000_000, 0.5     # strokes "up to"; µm of gold over nickel on plunger and sleeve: the same page
SMALL_PIN = (10_000, 0.25, 1.0) # the same of the six small pins, for CAN and "tool present", and N on the pad: YIYUAN YTC1P-5025-01 and -5020-01 (Hardware/boards/contact-block)
PAD_GOLD = (0.04, 0.10)         # µm of gold on a pad of ENIG (IPC-4552A: 1.58 to 3.94 µin; read in a search engine's summary only)
HARD_GOLD = 1.27                # µm on the pads as drawn (Hardware/boards/pad-board)
GOLD_HARD = (70 * KG, 170 * KG)         # MPa: the gold of ENIG, hard gold (assumed: 60 to 90 and 130 to 200 Knoop)
PIN_PRESSED = {"earth": 2.0, "24 V and its return": 1.2}      # mm with a tool on: Hardware/boards/contact-block/README.md, in words only
PIN_TIP = 1.27 / 2              # mm: the plunger's round end, taken as half a ball of its own diameter (the catalogue draws 1.27 DIA; its end's radius is assumed)
PIN_WIPE = 0.3                  # mm that a pin slides across its pad as a tool is taken (assumed: by as much as the holder stands off)
SWITCH_LIFE, SWITCH_FORCE = 1_000_000, 0.8      # operations, mechanical (Omron D2F, by distributors' copies of its sheet; not read on Omron's own); N at the lever (assumed)
SPRING_LIFE = (10.29085532, 0.00542096)         # a disc spring thinner than 1.25 mm lasts 10^(a - b x (highest - half the lowest tensile stress, MPa)) strokes: Machinery's Handbook, 31st edition
SPRING_EDGE = 0.05              # mm: the radius of a disc spring's edges (assumed; DIN asks them rounded)

# ---- what stands in the repo in words only, or as a figure inside a function
RING_BROKEN = 0.3               # mm: the edges of the ring's slots and the ridges of its ramps are broken by this much (docs/mechanics.md, notes for the shop drawings)
SCREW_TIGHT = 1.5               # N·m on a shoulder screw, "and no more" (arm/order.toml, the tool plate's step)
M4, M4_CORE, M4_AREA = 4.0, 3.14, 8.78  # mm, mm, mm²: an M4 thread's outside, its core (design-for-assembly) and its stress area (ISO 898-1)
WASHER = 9.0                    # mm: the wide M3 washer's outside (BOM: 3.2 x 9 x 0.8)
OUT = 100.0                     # mm from the tool face: where CAD/tool_mount.py puts the heaviest tool's weight
KNOCKS = (17.0, None)           # N·m: the two knocks CAD/tool_mount.py prints, the second J6's bending limit
LANDS = 420.0                   # N: the tool on its holder when the 48 V die as it is over its place (the simulator, the most as a mean over 10 ms, of tries at every tenth of a second: the touch probe;
#                                 hotend and gripper 310). A little earlier it is the wrist that lands, harder: loads.WRIST_LANDS. That goes round the mount, not through it
GRAIN = 0.3                     # mm: the thickest grain under a ball that the lock still shuts over (film/lock.py sums)
OFF_PRESS = 160.0               # N: the hardest press with the holder 1 mm off (sim/change_check.py, off_sideways: 159 and 167 on 2026-12-26)
DROPPED = (0.65, 0.3)           # kg, m: the gripper with its tool plate (docs/mechanics.md: 0.58 kg without the plate), let fall from a hand
ARM_GIVES = (25.0, 100.0)       # N/mm: how stiffly the arm stands at a holder (docs/mechanics.md, "Base": the arm gives 0.1 to 0.4 mm for a 10 N push)

# ---- the lock's geometry, from dims.py
AT = D.MOUNT_AT
EDGE, RIDGE, FOOT = D.RING_WAY
SLOPE_EDGE, SLOPE_RAMP = D.RING_SEAT / (RIDGE - EDGE), D.RING_DROP / (FOOT - RIDGE)      # tangents: out of the seat, and down the ramp
REACH = holders.REACH                                   # a head bears on the ring this far ahead of its middle and behind it
ON_EDGE, ON_RIDGE, ON_RAMP = RIDGE - EDGE, 2 * REACH, holders.MEETS - RIDGE             # mm a head goes with its rim on the seat's edge, with the ridge under its face, with its rim on the ramp
TURN = math.radians(D.MOUNT_TURN) * AT                  # mm a head goes along the ring from locked to open
HEAD, SLOT = D.STUD_HEAD / 2, D.RING_NECK / 2 + RING_BROKEN            # a head's radius; half the slot under it, with its broken edges
RIDGE_LINE = 2 * (HEAD - SLOT)                          # mm of ridge under a head that stands right over it
SEAT_AREA = 2 * (HEAD ** 2 * math.acos(SLOT / HEAD) - SLOT * math.sqrt(HEAD ** 2 - SLOT ** 2))         # mm² of a head on the flat of its seat: two slices of a circle
ACROSS = SLOT / math.sqrt(HEAD ** 2 - SLOT ** 2)        # how fast a head's rim runs back as one goes outwards from the slot: mm for each mm
RING_EDGE = D.RING - 2 * RING_BROKEN                    # mm of the ring's 3 that bear where its edge meets a post, a stud or the hub
NECK_ARM = D.STUD_LONG - (D.RING - D.RING_SEAT) / 2     # mm from the tool plate's face to the middle of the ring, where something jammed between them would push at a screw's neck
SOLID = D.SPRINGS * T.SPRING[2]                         # a stack pressed flat
TO_WALL = T.LOCKED                                      # mm the locked ring can be drawn towards the flange's wall before it lies against it

TIPS = [(-1.0, a) for a in D.MOUNT_SEATS] + [(1.0, a) for a in D.MOUNT_SEATS]   # how a knock tips the tool: over the ball at this angle; or over the other two, so that this one lifts
LIFTS = (0.0, 0.3, 0.5, 0.75, 1.0, TO_WALL)             # mm that the head farthest from that line is lifted: the steps at which the ring is bent

PLACES = {
    1: ("A ball on a roller", "six places: each of the tool's three balls between two rollers in the tool flange"),
    2: ("A roller on the floor and the side of its pocket", "twelve lines: each of the six rollers lies in the corner of a milled pocket of the tool flange, epoxy round it"),
    3: ("A ball in its cone", "three circles: each ball sits in the 90° bottom of its hole in the tool plate, epoxy round it"),
    4: ("A head's rim on the ramp", "three heads, two places each: beside the slot for the screw's neck, on the back of the lock ring"),
    5: ("A head on the ridge and on the seat's edge: the latch", f"three heads: the {D.RING_SEAT:g} mm step between a seat and its ramp, on the back of the lock ring"),
    6: ("A head in its seat", "three places: the flat under each head on the flat of its seat, while a tool is locked"),
    7: ("A spring's rim on the ring's front", "three places: the last spring of each stack presses on the ring with its outer rim, beside the slot its post stands in"),
    8: ("The springs on their post and on the flange's wall", "three stacks: the springs' inner edges round a post of the flange, and the first spring's inner rim on the wall at the post's foot"),
    9: ("The ring's bore on the flange's hub", f"one place: the ring turns round the hub with {(D.RING_BORE - D.FLANGE_HUB) / 2:.1f} mm of air, and leans on it when one stud pushes more than the other"),
    10: ("The ends of the ring's slots on the spring posts, open", "three places: where the open ring stops. J6 turns until it feels this"),
    11: ("The other ends of those slots on the same posts, locked", f"three places: where the locked ring stops, {math.radians(D.RING_PAST) * D.MOUNT_AT:.1f} mm past locked. J6 turns until it feels this, each time a tool is taken"),
    12: ("The ring's back on its three washers", "three places: the wide washers on the posts' ends, on which the open ring rests when no tool is on"),
    13: ("A shoulder screw on the tool plate", "three places: the end of each screw's shoulder stands on a narrow ring of aluminium round its M4 thread"),
    14: ("The ring's lever ends on the holder's studs", "two lever ends, each between two studs that are one piece with the holder's plate"),
    15: ("The tool plate on the recess's floor", f"one face: the tool lies on the floor of its holder's recess by its lobes, and turns on it by {D.MOUNT_TURN:g}° each time it is taken"),
    16: ("The tool plate's lobes on the recess's wall and bevel", f"the rim of the recess: a close nest for its lowest {D.HOLDER_WALL - D.HOLDER_LEAD:g} mm, a 45° bevel above it"),
    17: ("A head in the bevelled mouth of its way", f"three places: the mouths of the heads' ways in the flange's face, bevelled by {D.STUD_MOUTH:g} mm"),
    18: ("Whatever lands on the holder's plate when something is wrong", "the tool plate's lobes, or the tool under it, on the top of the holder's plate or on a tool that lies there already"),
    19: ("The spring pins on the gold pads", "eleven places in the middle of the mount: pins on the arm's contact block, flat pads on the tool's pad board"),
    20: ("A spring pin in its sleeve", "inside each of the eleven pins"),
    21: ("The switch's lever on the ring's bore", "one place: the bent end of the small switch's lever rides on the edge of the ring's bore"),
    22: ("The disc springs themselves", "nine springs, three in a row at three places. Not a contact, but what presses every contact here"),
    23: ("The lock ring itself", "one part, between the heads and the springs. Not a contact, but what carries every pull here"),
}


def stiff(a, b):
    """E* of two materials pressed together, MPa."""
    return 1 / sum((1 - MATERIAL[m][1] ** 2) / MATERIAL[m][0] for m in (a, b))


def line(per_mm, radius, a, b):
    """Two cylinders, or one on a flat, pressed along a line (Hertz): the highest pressure, MPa. radius = 1 / (1/r1 + 1/r2), a hollow one counted negative."""
    return math.sqrt(per_mm * stiff(a, b) / (math.pi * radius))


def flat_on(per_mm, radius, soft):
    """A line contact that has gone past what the soft side stands: how wide the flat is that it presses, and how deep, mm."""
    wide = per_mm / MATERIAL[soft][3]
    return wide, wide ** 2 / (8 * radius)


def dent(force):
    """mm that stay in a ball and its roller together after this force (Palmgren's formula as Harris gives it, Rolling Bearing Analysis: 1.3e-7 x Q² / D x the two
    sums of curvatures; for steel of 63.5 to 65.5 HRC, N and mm. From memory; it gives 1/10,000 of the ball at a bearing's static rating, as it should)."""
    ball, pin = 2 / D.BALL, 2 / D.SEAT_PIN
    return 1.3e-7 * force ** 2 / D.BALL * (ball + pin) * ball


def worn(k, force, way, soft):
    """mm³ rubbed off the softer side: Archard. force N, way m."""
    return k * force * way * 1000 / (MATERIAL[soft][3] if isinstance(soft, str) else soft)


def spring_stress(high):
    """MPa in a disc spring of a stack this high: at its lower inner edge (II), at its lower outer edge (III), and the figure that says whether it sets (OM).
    DIN EN 16984's formulas, with the same factor that CAD/tool_mount.py's `spring` has for the force."""
    out, inside, t, cone = T.SPRING
    s, d = cone + t - high / D.SPRINGS, out / inside
    k1 = ((d - 1) / d) ** 2 / math.pi / ((d + 1) / (d - 1) - 2 / math.log(d))
    k2, k3 = 6 / math.pi * ((d - 1) / math.log(d) - 1) / math.log(d), 3 / math.pi * (d - 1) / math.log(d)
    c, lean = 4 * lock_ring.E / (1 - lock_ring.NU ** 2) * t * t / (k1 * out * out) * s / t, cone / t - s / 2 / t
    return -c * (k2 * lean - k3), -c / d * ((k2 - 2 * k3) * lean - k3), -c * 3 / math.pi


def spring_lasts(ridge, locked=T.LOCKED):
    """Changes that a stack's springs last, with these heights on the ridge and locked: in each change they go once from open to the ridge and back,
    and once from locked to the ridge and back. The two are added by Miner's rule."""
    strokes = lambda low: 10 ** (SPRING_LIFE[0] - SPRING_LIFE[1] * max(top - 0.5 * foot for foot, top in zip(spring_stress(low)[:2], spring_stress(ridge)[:2])))
    return 1 / (1 / strokes(T.OPEN) + 1 / strokes(locked))


def rub_at(torque, pull):
    """The friction, the same under the heads and under the springs, at which the ring takes this torque to pass the edge of its seats."""
    low, high = 0.0, 1.0
    for _ in range(50):
        low, high = ((low + high) / 2, high) if T.turning(pull, (low + high) / 2, T.STEP) < torque else (low, (low + high) / 2)
    return low


def pin_force(pressed):
    free, middle, at, _ = PIN_FORCE
    return free + (middle - free) * pressed / at


@lru_cache
def drawn():
    return lock_ring.Ring()


def tipped(tip):
    """A knock tips the tool, which is taken as stiff, about a line through one ball or through two. Each head lifts the lock ring by its distance from that
    line; the stacks press as their height says, and stand like posts once they are flat; and where the tool plate's rim has come down on the flange's face,
    the tool tips about that place from then on. For each of LIFTS: N·m of knock at which it is reached, and up to which it stays; MPa in the ring; N on the
    head that pulls most; N on the ball that is pressed most, at the first and at the second of these knocks; mm the farthest head has been lifted.
    Mesh, way of counting the stress and what is left out of it are CAD/ring.py's."""
    side, angle = tip
    ring = drawn()
    x, n3 = ring.x, 3 * len(ring.x)
    out, along = (np.array(way) for way in ring._way(angle))
    off = AT if side < 0 else AT / 2
    arm, beside = side * ((x - ring.middle) @ out) + off, (x - ring.middle) @ along              # each node's distance from the line; and its place along it
    lobes = [*D.MOUNT_SEATS, *D.MOUNT_STUDS, *D.TOOL_RESTS]
    beyond = max(-side * AT * math.cos(math.radians(a - angle)) for a in lobes) + D.TOOL_LOBE - off      # the tool plate's rim on the side that goes down: mm from the line
    touch = D.MOUNT_GAP / beyond                            # rad at which that rim lies on the flange's face
    heads = [np.where((abs(ring.high - lock_ring.BACK - D.RING_SEAT) < .025) & (ring._near(a) < D.STUD_HEAD / 2))[0] for a in D.MOUNT_STUDS]
    stacks = [np.where((abs(ring.high - lock_ring.BACK - D.RING) < .02) & (ring._near(a) > lock_ring.SPRING_EDGE[0]) & (ring._near(a) < lock_ring.SPRING_EDGE[1]))[0]
              for a in D.MOUNT_SPRINGS]
    head, far = np.concatenate(heads), max(float(arm[h].mean()) for h in heads)
    of = np.concatenate([np.full(len(h), k) for k, h in enumerate(heads)])
    hub = np.where(ring.away < D.RING_BORE / 2 + .02)[0]
    loose = 3 * hub[::max(1, len(hub) // 40)]               # a hair of hold for a ring that nothing keeps from drifting sideways, as in ring.py
    free = D.SPRINGS * (T.SPRING[2] + T.SPRING[3])
    on_head, flat, press, found = np.ones(len(head), bool), [np.zeros(len(s), bool) for s in stacks], [T.spring(T.LOCKED)] * len(stacks), []
    for lift in sorted({*LIFTS, touch * far}) if touch * far < LIFTS[-1] else LIFTS:
        up = min(lift / far, touch) * arm[head] + max(0.0, lift - touch * far) / (far + beyond) * (arm[head] + beyond)
        for _ in until("the ring touches where it is pressed, and only there", 80):
            f, back = np.zeros(n3), np.zeros(n3)
            for nodes, by in zip(stacks, press):
                ring._spread(f, nodes, np.array([-by, 0.0, 0.0]))
            rows, vals = [3 * head[on_head]], [np.full(on_head.sum(), 1e7)]
            back[3 * head[on_head]] = 1e7 * up[on_head]
            for nodes, is_flat in zip(stacks, flat):
                rows.append(3 * nodes[is_flat]), vals.append(np.full(is_flat.sum(), 1e7))
                back[3 * nodes[is_flat]] = 1e7 * (T.LOCKED - SOLID)
            for i in (1, 2):
                rows.append(loose + i), vals.append(np.full(len(loose), 30.0))
            at = np.concatenate(rows)
            solver = PyPardisoSolver(mtype=2)
            u = solver.solve(sp.triu((ring.k + sp.csr_matrix((np.concatenate(vals), (at, at)), shape=(n3, n3))).tocsr(), format="csr"), f + back)
            solver.free_memory(everything=True)
            now_head, now_flat = u[3 * head] < up, [u[3 * nodes] > T.LOCKED - SOLID for nodes in stacks]
            high = [T.LOCKED - float(u[3 * nodes].mean()) for nodes in stacks]
            now_press = [T.spring(max(h, SOLID)) if h < free else 0.0 for h in high]
            same = (now_head == on_head).all() and all((a == b).all() for a, b in zip(now_flat, flat)) and max(abs(a - b) for a, b in zip(now_press, press)) < 0.5
            on_head, flat, press = now_head, now_flat, [(a + b) / 2 for a, b in zip(now_press, press)]
            if same:
                break
        pull = np.where(on_head, 1e7 * (up - u[3 * head]), 0.0)                                 # N with which each node of a head draws the ring towards the tool
        on_balls, on_rim = float(pull @ arm[head]) / 1000, float(pull @ (arm[head] + beyond)) / 1000
        ball = float(pull.sum() if side < 0 else pull.sum() / 2 + abs(pull @ beside[head]) / (2 * AT * math.sin(math.radians(60))))
        s = np.einsum("jk,egkl,el->egj", ring.d, ring.b, u[ring.dof], optimize=True)
        vm = np.sqrt(.5 * ((s[..., 0] - s[..., 1]) ** 2 + (s[..., 1] - s[..., 2]) ** 2 + (s[..., 2] - s[..., 0]) ** 2) + 3 * (s[..., 3:] ** 2).sum(-1)).max(1)
        pressed = np.concatenate([head[on_head], *(nodes[is_flat] for nodes, is_flat in zip(stacks, flat))])
        keep = cKDTree(x[pressed]).query(x[ring.tets[:, :4]].mean(1))[0] > .8
        order, vol = np.argsort(vm[keep]), ring.w.sum(1)
        mpa = float(vm[keep][order][np.searchsorted(np.cumsum(vol[keep][order]) / vol[keep].sum(), .9995)])
        most = max(float(pull[of == k].sum()) for k in range(len(heads)))
        before, after = lift < touch * far - 1e-9, lift > touch * far + 1e-9
        found.append((on_rim if after else on_balls, on_balls if before else on_rim, mpa, most, 0.0 if after else ball, ball if before else 0.0, lift))
    return found


def knocked(curve, moment):
    """What a knock of so many N·m does, read between the steps of one way of tipping: MPa in the ring, N on a head, N on a ball (the most on the way there),
    mm the farthest head is lifted."""
    points = []
    for first, last, mpa, head, ball, ball_last, lift in curve:
        points += [(first, mpa, head, ball, lift)] + [(last, mpa, head, ball_last, lift)] * (last > first)
    m, mpas, heads, balls, lifts = (np.array(c) for c in zip(*points))
    if (np.diff(m) <= 0).any():
        raise RuntimeError("a harder knock should tip the tool further")
    return (float(np.interp(moment, m, mpas)), float(np.interp(moment, m, heads)), max([float(np.interp(moment, m, balls)), *balls[m <= moment]]),
            float(np.interp(moment, m, lifts)))


def knocks(j6):
    """The ring in a knock, every way the tool can tip; printed, and for each of KNOCKS the worst of each over those ways: N·m, MPa in the ring and mm of lift with it,
    N on a head, N along a ball's hole."""
    os.environ.setdefault("MKL_NUM_THREADS", "2")
    with side_by_side(3) as pool:
        curves = list(pool.map(tipped, TIPS))
    moments = [k if k else j6["spec"]["bending_moment"] for k in KNOCKS]
    worst = lambda moment: max(knocked(c, moment)[0] for c in curves)
    print("\nThe lock ring in a knock, by finite elements (s). The tool tips as one stiff piece; the heads draw the ring towards the flange's wall; the stacks go flat and then stand like posts:")
    for (side, angle), curve in zip(TIPS, curves):
        said = "; ".join(f"at {m:.0f} N·m {mpa:.0f} MPa, {head:.0f} N on one head, lifted {lift:.2f} mm" for m in moments for mpa, head, _, lift in [knocked(curve, m)])
        rim = [f", the plate's rim lies on the flange from {a:.0f} to {b:.0f} N·m" for a, b, *_ in curve if b > a]
        print(f"  over {'the ball at' if side < 0 else 'two balls, lifting the one at'} {angle:.0f}°: tips from {curve[0][0]:.1f} N·m{''.join(rim)}; {said}; "
              f"drawn to the wall ({TO_WALL:.1f} mm) by {curve[-1][0]:.0f} N·m, with {curve[-1][2]:.0f} MPa")
    limit = max(c[-1][2] for c in curves)
    print(f"  The most the ring can be bent before it lies against the wall: {limit:.0f} MPa.")
    for name, (yields, source) in RING_OF.items():
        first = next((m for m in np.arange(5.0, 100.0, 0.5) if worst(m) >= yields), None)
        print(f"  {name}: yields at {yields:.0f} MPa ({source}). " + (f"Bent for good by a knock of {first:.0f} N·m or more; x{yields / worst(moments[1]):.2f} at J6's {moments[1]:.0f}" if first
              else f"No knock bends it for good: x{yields / limit:.2f} with the ring against the wall"))
    out = []
    for m in moments:
        mpa, _, _, lift = max(knocked(c, m) for c in curves)
        out.append((m, mpa, max(knocked(c, m)[1] for c in curves), max(knocked(c, m)[2] for c in curves), lift))
    return out


def lasts(most, mid, least):
    """How a wear figure stands to CHANGES, as words: each is the number of changes the part lasts."""
    part = lambda n: f"x{n / CHANGES:.0f}" if n / CHANGES >= 10 else f"x{n / CHANGES:.1f}"
    return f"{part(mid)} at the middle wear figure, {part(least)} to {part(most)} across its band"


def rows(j6, passes, felt, hit, bends, still):
    """One for each of PLACES: its number and what is to be said of it."""
    now, ridge, open_, solid = T.spring(T.LOCKED), T.spring(T.RIDGE), T.spring(T.OPEN), T.spring(SOLID)
    strong, strong_ridge = T.SPREAD[1] * now, T.SPREAD[1] * ridge
    al, steel, hard, screw = MATERIAL["6061-T651"], MATERIAL["42CrMo4"], MATERIAL["bearing steel"], MATERIAL["screw 12.9"]
    skin = MATERIAL["ring's skin"]
    first_al, first_steel = FIRST * al[2], FIRST * steel[2]
    lock = j6["lock_torque"]
    end_least, end_felt, end_most = felt * lock * (1 - T.LOSES) / passes, felt * lock, T.hardest(j6)      # N·m at the ring's end: weakest gear, the gear as counted, strongest
    per_nm = lock_ring.pushed(1.0)              # N at the studs, both together, for each N·m at the ring
    rotor = math.radians(holders.tool_change.MOVE["ring"]) * math.sqrt(j6["spec"]["rotor_inertia"] * j6["spec"]["stiffness"])
    grease, dry = WEAR["steel on steel, greased"], WEAR["steel on steel, dry"]
    on_al, on_al_dry = WEAR["steel on aluminium, greased"], WEAR["steel on aluminium, dry"]
    (knock1, _, head1, ball1, _), (knock2, _, head2, ball2, _) = hit
    out = []

    def add(n, **said):
        out.append((n, said))

    # ---- 1 to 3: what places the tool
    six = T.contacts(now)
    heavy = max(T.contacts(T.SPREAD[1] * now, roll=a, moment=T.HOLDS, push=1000 * T.HOLDS / OUT).max() for a in T.ROUND)
    turned = T.contacts(strong_ridge, twist=T.turning(strong_ridge, T.RUB[1])).max()
    landed = LANDS / 3 * (1 + 2 * (AT + D.TOOL_LOBE) / AT) + math.sqrt(2) * six.max()       # N along the hole of the ball whose lobe lands alone, with what it carries anyway
    axial = [math.sqrt(2) * six.max(), ball1, ball2, landed]
    pins = [f / math.sqrt(2) for f in axial]
    slide, home = (D.STUD_WAY - D.STUD_HEAD) / 2 * math.sqrt(2), 15.0                       # mm a ball slides down a roller at most; N it is pressed with on the way (assumed)
    track = lambda k: 1000 * k * home * CHANGES / (hard[3] * 2 * math.sqrt(1.5 * home / (math.pi * 1000 * T.hertz(home)[0])))      # µm off a roller where the balls slide home
    add(1, pair=f"bearing ball Ø{D.BALL:g} on bearing roller Ø{D.SEAT_PIN:g}, both bearing steel, {hard[4]} (n: BOM)",
        force=f"{six.min():.0f} to {six.max():.0f} N at rest (s). {turned:.0f} N on one while J6 presses the ring over the edge, strongest springs, most friction (s). "
              f"In a knock of {knock1:.0f} N·m {pins[1]:.0f} N, of {knock2:.0f} N·m {pins[2]:.0f} N (s: the ring's bending, above). The tool landing with {LANDS:.0f} N on one lobe, as the 48 V die: {pins[3]:.0f} N (s)",
        stress=f"{T.hertz(six.max())[0]:.2f} GPa at rest, {T.hertz(heavy)[0]:.1f} with the heaviest tool and the strongest springs, {T.hertz(turned)[0]:.1f} as the ring turns, "
               f"{T.hertz(pins[1])[0]:.1f} and {T.hertz(pins[2])[0]:.1f} in the two knocks, {T.hertz(pins[3])[0]:.1f} in the landing (s). Stands {BALL_RATED:g} GPa without a dent that counts (n: ISO 76). "
               f"The dent that stays, ball and roller together: {1000 * dent(six.max()):.2f} µm at rest, {1000 * dent(pins[1]):.1f} and {1000 * dent(pins[2]):.1f} µm after the knocks, "
               f"{1000 * dent(pins[3]):.1f} µm after the landing (s, by n: Palmgren's formula)",
        slides=f"not at all while locked. Up to {slide:.1f} mm as the rollers draw the tool to the middle, each time it is taken, with 7 to 25 N (a: the tool's weight and the pins' push, on a floor that rubs)",
        damage="a dull track where the ball slides home; brown rust from tiny rubbing at work if the steel is bare and dry (fretting); a dent only after a hit or over a hard grain",
        function=f"where the tool sits. A dent of {1000 * dent(pins[2]):.1f} µm moves the tool's end, {OUT:.0f} mm out, by about {1000 * dent(pins[2]) * OUT / AT:.0f} µm (s). "
                 f"A soft grain of up to {GRAIN:g} mm (plastic, powder, a chip of aluminium) is squeezed flat and leaves no dent, but the tool's end is up to 0.5 mm off (n: film/lock.py). "
                 "A grain of sand is harder than the balls and leaves pits",
        after=f"off a roller along that track in {CHANGES} changes: {track(grease[0]):.1f} to {track(grease[2]):.0f} µm oiled, {track(grease[1]):.1f} at the middle figure; "
              f"{track(dry[0]):.0f} µm bare and dry, with the figure for hard steel on itself (s, with n: WEAR). The track ends where the ball comes to rest",
        noticed="by the tool touching its reference ball: the tip has moved. Not by the lock",
        done="a wipe of thin oil on balls and rollers, no grease, which holds grains. Balls are the tool's and cheap; the rollers are glued into the flange, which has to come off J6 for new ones",
        verdict=f"gets there. Dents: sure, the hardest knock leaves {1000 * dent(pins[2]):.1f} µm. Wear: micrometres, which the touch at the reference ball takes out")

    floor = [f / math.sqrt(2) / D.SEAT_PIN_LONG for f in pins]
    lines = [line(f, D.SEAT_PIN / 2, "bearing steel", "6061-T651") for f in floor]
    film = [1000 * (f / EPOXY) ** 2 / (8 * D.SEAT_PIN / 2) for f in floor]
    add(2, pair=f"bearing roller Ø{D.SEAT_PIN:g} x {D.SEAT_PIN_LONG:g}, {hard[4]}, on milled 6061-T651, {al[4]} (n)",
        force=f"on each line {floor[0] * D.SEAT_PIN_LONG:.0f} N at rest, {floor[1] * D.SEAT_PIN_LONG:.0f} and {floor[2] * D.SEAT_PIN_LONG:.0f} N in the knocks, {floor[3] * D.SEAT_PIN_LONG:.0f} N in the landing (s)",
        stress=f"{lines[0]:.0f} MPa at rest, {lines[1]:.0f} and {lines[2]:.0f} in the knocks, {lines[3]:.0f} in the landing (s). The aluminium first yields under a line at {first_al:.0f} MPa "
               f"(s, by n: Johnson) and takes a dent one can see from {al[3]:.0f} MPa (n)",
        slides="not at all",
        damage=f"the metal: it settles by micrometres in the hardest knock. The glue: if a film of it is left under a roller, it flows. Up to {1000 * T.GLUE[1]:.0f} µm of it are allowed for "
               f"(CAD/tool_mount.py, GLUE); at {EPOXY:.0f} MPa (a) the roller sinks {film[0]:.1f} µm into it at rest and {film[2]:.0f} µm in the hardest knock (s), and more when the flange is warm",
        function="where the tool sits: that ball comes to lie lower by what its roller has sunk",
        after="no matter of count: of heat, time and knocks",
        noticed="by the tool touching its reference ball",
        done="the rollers have to lie metal on metal, the glue only beside them. The order of assembly already presses each pair down with a ball under a weight for a day: this rests on that step",
        verdict=f"gets there if the rollers lie on metal: x{first_al / lines[0]:.1f} at rest, x{first_al / lines[2]:.2f} in the hardest knock")

    circle = math.pi * D.BALL * math.cos(math.radians(45))
    cone = [line(f * math.sqrt(2) / circle, D.BALL / 2, "bearing steel", "6061-T651") for f in axial]
    add(3, pair=f"bearing ball Ø{D.BALL:g} on milled 6061-T651, {al[4]} (n)",
        force=f"along the hole {axial[0]:.0f} N at rest, {axial[1]:.0f} and {axial[2]:.0f} N in the knocks, {axial[3]:.0f} N in the landing (s)",
        stress=f"on a circle of Ø{circle / math.pi:.2f}: {cone[0]:.0f} MPa at rest, {cone[1]:.0f} and {cone[2]:.0f} in the knocks, {cone[3]:.0f} in the landing (s). Stands {first_al:.0f} MPa (as 2)",
        slides="not at all",
        damage="a cone from a 90° cutter is not round to a few hundredths: the ball first sits on its high places, which give way until a whole circle bears. Then as 2",
        function="where the tool sits: the ball sinks by micrometres in the first days, and again after the first hard knock",
        after="in the first changes, and after each knock harder than any before; then no more",
        noticed="by the tool touching its reference ball",
        done="each ball tapped home once before the glue sets, so that it makes its own seat; the tip measured again after the first day of use. The tool plate is the cheap side here",
        verdict=f"gets there: x{first_al / cone[0]:.1f} at rest, x{first_al / cone[2]:.2f} in the hardest knock, where it settles by micrometres")

    # ---- 4 to 6: a head on the ring
    ring_hard = steel[3]
    patch = lambda slope: 0.5 / slope / (slope * ACROSS)                       # mm² that bear, for each mm² of depth, where a head's rim has sunk into a slope
    sinks = lambda slope, f: math.sqrt(f / (2 * patch(slope) * ring_hard))     # mm a rim sinks in before two such places carry the head
    groove = lambda slope: 0.5 / (slope * ACROSS)                              # mm² of groove for each mm² of depth
    ramp_way = 2 * ON_RAMP * CHANGES / 1000
    ramp = lambda k: math.sqrt(sinks(SLOPE_RAMP, strong_ridge) ** 2 + worn(k, (open_ + ridge) / 2, ramp_way, "42CrMo4") / (2 * groove(SLOPE_RAMP) * ON_RAMP))
    add(4, pair=f"the rim of a shoulder screw's head, {screw[4]} (n), on the milled ramp of the ring, 42CrMo4, {steel[4]}, {skin[4]} in it (n)",
        force=f"{open_:.0f} to {ridge:.0f} N on each head as it goes along the ramp, {strong_ridge:.0f} with the strongest springs (s)",
        stress=f"a corner on a slope of {SLOPE_RAMP:.3f}: it presses itself a track at once, as the skin is far thinner than the track is deep. It stops sinking when the track bears with the hardness of the steel under it, {ring_hard:.0f} MPa (n): "
               f"{1000 * sinks(SLOPE_RAMP, ridge):.0f} to {1000 * sinks(SLOPE_RAMP, strong_ridge):.0f} µm deep at the slot's edge and {sinks(SLOPE_RAMP, strong_ridge) / (SLOPE_RAMP * ACROSS):.1f} mm wide (s)",
        slides=f"{ON_RAMP:.1f} mm each way, {2 * ON_RAMP:.0f} mm in a change, under that pressure",
        damage="a track pressed and then rubbed into the ring, on both sides of each slot. The hard skin may crack along it: then its crumbs rub too. The first test shows it",
        function="none on the ramp itself: it only moves the angle at which the springs begin to pull, by a fraction of a degree. The track's dust goes where the grease takes it",
        after=f"{1000 * ramp(grease[1]):.0f} µm deep after {CHANGES} changes greased, {1000 * ramp(grease[2]):.0f} at the worst grease figure, {1000 * ramp(dry[1]):.0f} dry, all as if the skin were not there (s, with n: WEAR)",
        noticed="not by the arm. Seen when the flange is off",
        done="grease, as planned. A new ring means the flange off J6 and every tool's tip measured again: see 5",
        verdict="gets there: the ramp may wear, it only leads the heads")

    ridge_way = 2 * ON_RIDGE * CHANGES / 1000
    wedge = 0.5 * (1 / SLOPE_EDGE + 1 / SLOPE_RAMP) * RIDGE_LINE              # mm³ off the ridge for each mm² of depth: both its sides are slopes
    low = lambda k, hard_=ring_hard: math.sqrt(worn(k, ridge, ridge_way, hard_) / wedge)            # mm off the ridge: of the bare steel, or of its skin
    half = lambda k, hard_=ring_hard: CHANGES * (D.RING_SEAT / 2 / low(k, hard_)) ** 2
    crush = ridge / RIDGE_LINE / ring_hard
    face = lambda k: 1000 * worn(k, ridge, ON_RIDGE * CHANGES / 1000, "screw 12.9") / (RIDGE_LINE * ON_RIDGE)      # µm off a head's face, if the ring is the harder side
    add(5, pair=f"the flat under a head, {screw[4]}, on a ridge whose skin is harder, {skin[4]} (n)",
        force=f"{ridge:.0f} N on each head, {strong_ridge:.0f} with the strongest springs (s): the most the springs give, as they are nearly flat here",
        stress=f"the ridge is a blunt edge, {RIDGE_LINE:.1f} mm of it under a head (s). It is pressed flat to a land {1000 * crush:.0f} µm wide, which costs {1000 * crush / (1 / SLOPE_EDGE + 1 / SLOPE_RAMP):.0f} µm of its height "
               f"(s, with n: hardness). On the seat's edge the rim runs in a track like 4's, {1000 * sinks(SLOPE_EDGE, strong_ridge):.0f} µm deep",
        slides=f"{ON_RIDGE:.1f} mm with the ridge under the head and {ON_EDGE:.1f} mm on the seat's edge, each way: {2 * (ON_RIDGE + ON_EDGE):.0f} mm in a change, always over the same line of the ring",
        damage="the heads' flat faces are rubbed, as they are the softer side, and the ridge less. It is one line of the ring that every head of every tool crosses twice in each change",
        function=f"the latch. Each µm off the ridge is a µm off its {1000 * D.RING_SEAT:.0f}. The torque to open hardly changes while any slope is left, so J6 does not feel it going. "
                 f"The pull does not change: the springs lose {(now - T.spring(T.LOCKED + 0.1)):.0f} N for 0.1 mm (s). With the latch gone only friction keeps the ring shut",
        after=f"after {CHANGES} changes, off the heads of the one tool that saw half of them {face(grease[1]) / 2:.1f} µm at the middle grease figure and {face(grease[2]) / 2:.0f} at the worst, spread over {RIDGE_LINE * ON_RIDGE:.0f} mm² of each. "
              f"Off the ridge, as long as its skin holds, {1000 * low(grease[1], skin[3]):.0f} µm at the middle figure and {1000 * low(grease[2], skin[3]):.0f} at the worst; {1000 * low(dry[1], skin[3]):.0f} dry (s, with n: WEAR). "
              f"The skin is 9 to 24 µm thick. If it broke, or a shop could not make it, the bare steel would lose {1000 * low(grease[1]):.0f} and {1000 * low(grease[2]):.0f} µm, and half the latch would be gone after "
              f"{half(grease[1]):,.0f} changes at the middle figure, {half(grease[2]):,.0f} at the worst, {half(dry[1]):,.0f} dry",
        noticed="not by the arm as it is. J6's torque from 3 to 6° of every opening shows the step, and its torque from 6 to 17° the friction: both can be written down at every change, for nothing",
        done="grease. The skin is the ring's last step at the shop: nothing on ramps, ridges and seats is cut after it",
        verdict=f"gets there greased if the skin holds: half the latch lasts {lasts(half(grease[0], skin[3]), half(grease[1], skin[3]), half(grease[2], skin[3]))}. Without the skin "
                f"{lasts(half(grease[0]), half(grease[1]), half(grease[2]))}. Dry, not: x{half(dry[1], skin[3]) / CHANGES:.2f}. K is a handbook band, and whether the skin holds is not known; a test settles both")

    held = [f / SEAT_AREA for f in (now, strong, head1, head2)]
    add(6, pair="as 4, flat on flat",
        force=f"{now:.0f} N each, {strong:.0f} with the strongest springs; {head1:.0f} and {head2:.0f} N on one in the knocks (s)",
        stress=f"over {SEAT_AREA:.0f} mm² (s): {held[0]:.0f} MPa, {held[1]:.0f} with the strongest springs, {held[2]:.0f} and {held[3]:.0f} in the knocks. The ring's steel yields at {steel[2]:.0f} MPa (n)",
        slides=f"{EDGE - REACH + (D.RING_NECK - D.STUD) / 2:.1f} mm in and as much out again, flat on flat",
        damage="none that counts. The ring is bent under the springs, so a head bears more on one side at first and beds in",
        function="how high the ring stands on the heads, and with that the springs' height: not sensitive, as under 5",
        after="not within any count that matters",
        noticed="-",
        done="nothing",
        verdict=f"gets there: x{steel[2] / held[1]:.0f} at rest, x{steel[2] / held[3]:.0f} in the hardest knock")

    # ---- 7, 8: the springs
    rim = T.SPRING[0] / 2
    arcs = 4 * rim * math.acos(D.SPRING_SLOT / 2 / rim)
    swept = 2 * rim * TURN + math.pi * rim ** 2 - D.SPRING_SLOT * TURN
    lean = T.SPRING[3] / ((T.SPRING[0] - T.SPRING[1]) / 2)                   # how steep the cone of a free spring is: what is rubbed off its rim is a wedge between that and the rim
    blunt = lambda k: 1000 * math.sqrt(2 * lean * worn(k, now, 2 * TURN * CHANGES / 1000, "disc spring") / arcs)
    band = lambda k: 1000 * worn(k, now, 2 * TURN * CHANGES / 1000, "ring's skin") / swept
    add(7, pair=f"the edge of a disc spring, {MATERIAL['disc spring'][4]} (n), on the plate face of the ring, 42CrMo4, whose skin is harder, {skin[4]} (n)",
        force=f"{open_:.0f} N with the ring open, {now:.0f} locked, {ridge:.0f} on the ridge; {strong_ridge:.0f} with the strongest springs (s). In a knock the stack is pressed flat and then stands "
              f"like a post: it carries what the knock brings",
        stress=f"a line of {arcs:.0f} mm (s). With an edge of radius {SPRING_EDGE:g} (a): {line(ridge / arcs, SPRING_EDGE, 'disc spring', '42CrMo4'):.0f} MPa on the ridge by Hertz, where the steel under the skin first yields at {first_steel:.0f} (s)",
        slides=f"{TURN:.1f} mm each way, {2 * TURN:.0f} mm in a change: the ring turns under it",
        damage="a polished band on the ring's front",
        function="half of the ring's friction comes from here. Its wear lets the stack stand a hair taller, which the springs do not feel",
        after=f"after {CHANGES} changes greased the spring's rim, the softer side, is {blunt(grease[1]):.0f} µm lower, {blunt(grease[2]):.0f} at the worst, {blunt(dry[1]):.0f} dry; and {band(grease[1]):.1f} µm are off the band, {band(grease[2]):.0f} at the worst, {band(dry[1]):.0f} dry (s, with n: WEAR)",
        noticed="-",
        done="grease on the ring's front as well as on its ramps",
        verdict="gets there greased; dry the spring's rim goes, and J6's torque is higher")

    drag = [T.RUB[0] * open_, T.RUB[1] * strong_ridge]
    wall = [f / (math.pi * T.SPRING[1]) for f in (now, head2)]
    scrape = (T.OPEN - T.RIDGE) / D.SPRINGS
    notch = lambda k: 1000 * worn(k, drag[1], CHANGES * 2 * scrape / 1000, "6061-T651") / (1.5 * 0.3)
    gap = (T.SPRING[1] - D.SPRING_POST) / 2
    add(8, pair=f"edges of disc springs, {MATERIAL['disc spring'][4]}, on milled 6061-T651, {al[4]} (n)",
        force=f"sideways on the post {drag[0]:.0f} to {drag[1]:.0f} N, one way and then the other in every change: the turning ring drags the stack along (s). On the wall {now:.0f} N locked, "
              f"and what a knock brings once the stack is flat",
        stress=f"on the wall a line of {math.pi * T.SPRING[1]:.0f} mm: {wall[0]:.1f} N/mm, which a hard edge carries after sinking {1000 * flat_on(wall[0], SPRING_EDGE, '6061-T651')[1]:.1f} µm; "
               f"{1000 * flat_on(wall[1], SPRING_EDGE, '6061-T651')[1]:.0f} µm in the hardest knock (s, a: the edge's radius)",
        slides=f"the edges scrape along the post by up to {scrape:.2f} mm each as the stack is pressed and let go, while they are pushed against it",
        damage="notches in the post, one under each spring's edge, and a groove in the wall. Hard edges on bare aluminium are what the spring makers warn against for stacks that work often",
        function=f"the springs may catch in the notches: the pull then comes late or uneven. A groove in the wall lowers the stack, which the springs do not feel. "
                 f"The foot of each post has to be square: on a rounding of 0.3 mm the first spring would stand {0.3 - math.sqrt(0.3 ** 2 - (0.3 - gap) ** 2):.2f} mm high (s), "
                 f"more than the {T.EXACT:g} mm the heights are asked to",
        after=f"notches of {notch(on_al[1]):.0f} µm after {CHANGES} changes greased, {notch(on_al[2]):.0f} at the worst (s, a: 1.5 mm of edge bears, 0.3 mm wide)",
        noticed="by J6's torque record: the ramp's part of it turns ragged",
        done="grease on the posts; a note on the drawing that the posts' feet are square, R0.1 at most. Posts and wall are the flange: not cheap to change, but slow to wear",
        verdict="gets there if greased")

    # ---- 9 to 13: the ring on the flange, and where it ends its way
    both, alone = lock_ring.studs(ridge, T.SLOPE, T.RUB[0])[0] / 2, lock_ring.studs(strong_ridge, T.SLOPE, T.RUB[1])[0]
    full = lock_ring.pushed(T.hardest(j6))
    in_bore = D.FLANGE_HUB / 2 * D.RING_BORE / (D.RING_BORE - D.FLANGE_HUB)
    hub_way = 2 * math.radians(D.MOUNT_TURN) * D.FLANGE_HUB / 2 * CHANGES / 1000
    hub_wear = lambda k: 1000 * worn(k, both, hub_way, "6061-T651") / (RING_EDGE * 25.0)
    add(9, pair=f"the edge of the ring's bore, 42CrMo4, {skin[4]}, milled, on the milled hub, 6061-T651, {al[4]} (n)",
        force=f"nothing when both studs push alike. As much as one stud pushes more than the other: up to {alone:.0f} N if one stands alone (s); with a holder 1 mm off the arm gives way, "
              f"and {ARM_GIVES[0]:.0f} to {ARM_GIVES[1]:.0f} N are left (n: docs/mechanics.md). {full:.0f} N if one stands alone as J6 pushes with all it has (s)",
        stress=f"{line(full / RING_EDGE, in_bore, '42CrMo4', '6061-T651'):.0f} MPa at {full:.0f} N: a hollow round on a round nearly as large (s). Stands {first_al:.0f} MPa",
        slides=f"{math.radians(D.MOUNT_TURN) * D.FLANGE_HUB / 2:.1f} mm each way",
        damage="aluminium smeared onto the bore's edge, then aluminium rubbing on aluminium: a rough band on the hub. A bore cut by laser has a hard, ridged edge that files the hub",
        function=f"the ring's air on the hub grows, so an open ring lies less true to the heads' ways. They have {(D.STUD_WAY - D.STUD_HEAD) / 2:g} mm to spare",
        after=f"{hub_wear(on_al[1]):.0f} µm off the hub after {CHANGES} changes greased, {hub_wear(on_al_dry[1]):.0f} dry, with {both:.0f} N each time (s, a: a band of 25 mm bears)",
        noticed="not by the arm",
        done="grease on the hub; the bore milled, not left as a laser cut it: a note on the drawing",
        verdict="gets there greased. Dry it grinds the hub, slowly")

    post = (D.SPRING_POST / 2) * (D.SPRING_SLOT / 2) / ((D.SPRING_SLOT - D.SPRING_POST) / 2)
    ends = [1000 * t / AT for t in (end_least, end_felt, end_most)]
    post_bend = ends[2] * (D.FLANGE_WALL - D.SPRING_POST_END - D.RING / 2) / (math.pi * (D.SPRING_POST ** 4 - D.M3_TAP ** 4) / (32 * D.SPRING_POST))
    shared, lone = line(ends[2] / 3 / RING_EDGE, post, "42CrMo4", "6061-T651"), line(ends[2] / RING_EDGE, post, "42CrMo4", "6061-T651")
    add(10, pair=f"the round end of a slot in the ring, 42CrMo4, on a post of the flange, Ø{D.SPRING_POST:g}, 6061-T651, {al[4]} (n)",
        force=f"J6 pushes until its drive counts {100 * felt:.0f} % of {lock:g} N·m (arm/buses.toml): {end_least:.1f} N·m at the ring if its gear loses {100 * T.LOSES:.0f} %, {end_felt:.1f} as the drive counts, "
              f"up to {end_most:.1f} at its limit with a gear that loses 10 % (s). That is {ends[0]:.0f} to {ends[2]:.0f} N on the three posts together, at every opening. The rotor's own swing adds up to {rotor:.0f} N·m "
              "against a stop that does not give, at the ring's full speed (s, from arm/joints.toml); the program has slowed to about 0.7 of that there, and the arm gives",
        stress=f"{shared:.0f} MPa if the three share, {lone:.0f} if one post takes it all (s). Stands {first_al:.0f} MPa. The post bent at its foot, one alone: {post_bend:.0f} of {al[2]:.0f} MPa (s)",
        slides="not at all: a push",
        damage="none by sum: the slot's end fits the post closely, so the pressure stays low",
        function="-",
        after="-",
        noticed="-",
        done="nothing",
        verdict=f"gets there: x{first_al / lone:.1f} on one post alone, at J6's most")

    add(11, pair="as 10",
        force=f"as 10, from J6 the other way round, at every taking: {ends[0]:.0f} to {ends[2]:.0f} N on the three posts together (s)",
        stress=f"as 10: {shared:.0f} MPa if the three share, {lone:.0f} on one post alone, of {first_al:.0f} (s)",
        slides="not at all: a push",
        damage="none by sum",
        function=f"the ring stops {math.radians(D.RING_PAST) * AT:.2f} mm past locked, and there the necks of the tool's screws still have {(D.RING_NECK - D.STUD) / 2 + math.radians(1.0 - D.RING_PAST) * AT:.1f} mm "
                 "of air to the ends of their own slots (s): J6's push never reaches the tool's screws",
        after="-",
        noticed="-",
        done="nothing",
        verdict=f"gets there: x{first_al / lone:.1f} on one post alone, at J6's most")

    area, modulus = math.pi / 4 * (D.STUD ** 2 - M4 ** 2), math.pi * (D.STUD ** 4 - M4 ** 4) / (32 * D.STUD)
    pull_in = SCREW_TIGHT / (0.2 * M4 / 1000)
    side = [lock_ring.studs(1.0, T.STEP, T.RUB[0])[1] * ridge, lock_ring.studs(1.0, T.SLOPE, T.RUB[1])[1] * strong_ridge]          # N: what a head is dragged with as it passes the ridge
    tips = [pull_in / area + f * D.STUD_LONG / modulus for f in side]
    washer = MATERIAL["washer"]
    add(12, pair=f"the ring's back, 42CrMo4, {skin[4]}, on a wide M3 washer, {washer[4]} (a)",
        force=f"{open_:.0f} N on each, as long as no tool is on (s)",
        stress=f"over the washer's {(WASHER - D.SPRING_SLOT) / 2:.1f} mm on each side of the slot: about {open_ / (2 * (WASHER - D.SPRING_SLOT) / 2 * 5.0):.0f} MPa (s, a: 5 mm of it bear)",
        slides=f"{TURN - holders.MEETS - REACH:.1f} mm at the open end of each turn, before the heads take the ring off the washers",
        damage="none that counts",
        function="how far back the open ring lies, and so whether the heads pass under it: 0.2 mm of air (dims.py)",
        after="-",
        noticed="-",
        done="nothing. Washers and screws are the cheap side",
        verdict="gets there")

    proof, neck_bends = loads.PROOF["12.9"] * M4_AREA, screw[2] * math.pi * M4_CORE ** 3 / 32 / 1000
    stretch = 1000 * pull_in * 3.5 / (lock_ring.E * M4_AREA)
    add(13, pair=f"the shoulder of a screw, {screw[4]}, on milled 6061-T651, {al[4]} (n)",
        force=f"drawn tight with {SCREW_TIGHT:g} N·m (arm/order.toml): about {pull_in:.0f} N (a: a screw factor of 0.2). The springs pull it off with {now:.0f} N, the hardest knock with {head2:.0f} (s). "
              f"Sideways {side[0]:.0f} to {side[1]:.0f} N at the head as it passes the ridge (s: CAD/ring.py). A hand that drops the tool on a head: see the hits",
        stress=f"docs/mechanics.md calls the seat 1 mm wide, which counts from the tap drill's {D.STUD_TAP:g}. Once the M4 is cut, the solid ring outside the thread is {(D.STUD - M4) / 2:.1f} mm wide, {area:.1f} mm² (s). "
               f"From the tightening alone it carries {pull_in / area:.0f} MPa, where CAD/loads.py allows {loads.BEARING:.0f} and VDI 2230 gives {UNDER_HEAD[0]:.0f} for the sister alloy, "
               f"{UNDER_HEAD[0] * UNDER_HEAD[1]:.0f} where no dent is allowed (n). With the heads' drag on the ridge {tips[0]:.0f} to {tips[1]:.0f} MPa at one edge (s). "
               f"The screw itself: {head2:.0f} of {proof:.0f} N in a knock; its thread's neck bends for good at {neck_bends:.1f} N·m, which is {1000 * neck_bends / (D.STUD_LONG + D.STUD_HEAD_HIGH / 2):.0f} N sideways at the head (s, with n: ISO 898-1)",
        slides="not at all, as long as it is tight",
        damage=f"the seat settles. The screw is stretched by only about {stretch:.0f} µm (s, a: 3.5 mm of it stretch), so a few µm of settling take all its pull. Then the thread glue alone holds it, and it rocks a little at every taking",
        function=f"how high the head stands, which is asked to {T.EXACT:g} mm: a head that has sunk makes its stack flatter on the ridge. And a loose screw leans, so its head meets its way off the middle",
        after="in the first hundreds of takings, if at all: a matter of the first settling, not of slow wear",
        noticed="not by the arm. By a key on the screw; by the head's height over the plate, with a calliper",
        done="the screws are the cheap side, five in a pack; the thread they sit in is the tool plate's. The ring's stop is on the posts (11), so that J6 does not lean on them",
        verdict=f"not shown. By sum the seat holds, x{loads.BEARING / tips[1]:.2f}, but it is near its limit from the tightening alone. A test settles it: see the tests")

    # ---- 14 to 18: at the holder
    stud = D.RING_LEVER[1] / 2 * D.HOLDER_STUD / 2 / (D.RING_LEVER[1] / 2 + D.HOLDER_STUD / 2)
    pushes = [both, alone, per_nm * end_most / 2, per_nm * end_most]
    marks = [line(f / RING_EDGE, stud, "42CrMo4", "6061-T651") for f in pushes]
    mark = flat_on(pushes[3] / RING_EDGE, stud, "6061-T651")
    stud_flat = lambda k: (12 * D.HOLDER_STUD / 2 * worn(k, both, CHANGES / 2 * 1.5 / 1000, "6061-T651") / RING_EDGE) ** (1 / 3)
    deep = lambda k: 1000 * stud_flat(k) ** 2 / (8 * D.HOLDER_STUD / 2)
    add(14, pair=f"the round end of a lever, 42CrMo4, {skin[4]}, {RING_EDGE:.1f} mm of its edge bearing, on a round stud Ø{D.HOLDER_STUD:g}, 6061-T651, {al[4]} (n)",
        force=f"{both:.0f} N on each as the ring passes the edge, {alone:.0f} N on one alone at worst (s: CAD/ring.py). At the end of every turn {pushes[2]:.0f} N on each, {pushes[3]:.0f} N if one stands alone, at J6's most (s)",
        stress=f"{marks[0]:.0f} MPa at {both:.0f} N, {marks[1]:.0f} at {alone:.0f}, {marks[2]:.0f} and {marks[3]:.0f} at the turn's end (s). The stud first yields at {first_al:.0f} MPa and takes a flat one can see from {al[3]:.0f} (n): "
               f"at the worst a line {mark[0]:.2f} mm wide and {1000 * mark[1]:.0f} µm deep",
        slides="about 1.5 mm in each turn (a), as the arm gives way sideways until both lever ends bear",
        damage="a flat pressed and rubbed into each stud's flank; aluminium smeared onto the lever ends",
        function="none: J6 turns until the ring is at its end, so the air at the studs need not be known. It grows by the flat's depth",
        after=f"a flat {stud_flat(on_al[1]):.1f} mm wide and {deep(on_al[1]):.0f} µm deep after {CHANGES // 2} turns at one holder, greased; {stud_flat(on_al_dry[1]):.1f} mm and {deep(on_al_dry[1]):.0f} µm dry (s, with a: WEAR)",
        noticed="seen from outside, at any time",
        done="nothing has to be. The stud is the right side to wear: the holder's plate is the simplest part of the lock to make again, two screws hold it, and the arm measures its place itself",
        verdict="gets there. The studs' own strength: over twice what J6's full push asks, counted twice as it comes all at once (CAD/loads.py)")

    floor_way = math.radians(D.MOUNT_TURN) * AT * CHANGES / 2 / 1000
    FLOOR = 100.0                                           # mm² of the holder's floor under the lobes, by the drawing
    floor_wear = lambda k, f: 1000 * worn(k, f, floor_way, "6061-T651") / FLOOR
    bare = WEAR["aluminium on aluminium, dry"]
    add(15, pair=f"milled 6061-T651 on milled 6061-T651, {al[4]} both (n): like on like",
        force=f"the tool's weight, 3 to 6 N, and what the arm presses with while J6 turns: 10 to 30 N in all (a: the few tenths of a millimetre that Software/change.py presses, on an arm that "
              f"gives {ARM_GIVES[0]:.0f} to {ARM_GIVES[1]:.0f} N/mm)",
        stress="under 1 MPa over the lobes (a). No matter of strength",
        slides=f"{math.radians(D.MOUNT_TURN) * AT:.0f} mm at each taking; none when a tool is put back, as it turns {holders.tool_change.MOVE['drop']:g} mm above the floor and then drops",
        damage="grey to black smear and fine scores: aluminium on aluminium rubs off oxide dust and, pressed harder, picks up lumps",
        function=f"the dust is hard and lies open, right under the balls and the gold pads of the tool. Friction counts too: the holder's sums take {holders.SLIDES:g} (sim/holders.py, SLIDES), and bare aluminium on itself "
                 f"has {FRICTION['aluminium on aluminium, dry'][0]:g} to {FRICTION['aluminium on aluminium, dry'][1]:g} (n)",
        after=f"{floor_wear(bare[0], 20):.0f} to {floor_wear(bare[2], 20):.0f} µm off the floor after {CHANGES // 2} takings of one tool, bare and dry, with 20 N (s; of the floor {FLOOR:.0f} mm² bear, 83 to 118 as the tool turns)",
        noticed="seen: a dark ring on the floor",
        done="the holder's plate anodised, or a dry lubricant on the recess; no grease on an open bench with powder on it. The holder's plate is the cheap side",
        verdict="gets there as to strength. As to dust and friction: not sure bare; see 16")

    nest = D.HOLDER_WALL - D.HOLDER_LEAD - holders.BROKEN
    recess = AT + D.TOOL_LOBE + D.HOLDER_AIR
    in_nest = D.TOOL_LOBE * recess / (recess - D.TOOL_LOBE)
    add(16, pair="as 15: aluminium on aluminium, the round rim of a lobe on the recess's wall",
        force=f"nothing with the holder where the arm thinks it is: {D.HOLDER_AIR:g} mm of air. Up to {OFF_PRESS:.0f} N with the holder 1 mm off (n: sim/change_check.py); a tool let go on the bevel: its weight",
        stress=f"{line(OFF_PRESS / nest, in_nest, '6061-T651', '6061-T651'):.0f} MPa at {OFF_PRESS:.0f} N on {nest:.1f} mm of wall (s). Stands {first_al:.0f} MPa: past its limit",
        slides=f"up to {math.radians(D.MOUNT_TURN) * (AT + D.TOOL_LOBE):.0f} mm round the wall while J6 turns, if the holder stands off; up to {D.HOLDER_LEAD * math.sqrt(2):.1f} mm down the bevel",
        damage="scores and picked-up lumps on wall and lobes, as this is aluminium on aluminium under a real load",
        function=f"a tool let go a little high has to slide down a 45° bevel by its weight. That takes a friction below 1; bare aluminium on itself has {FRICTION['aluminium on aluminium, dry'][0]:g} or more (n), "
                 "so a tool can hang on the bevel. The next taking then finds it too high",
        after="from the first days, if it happens at all: a matter of friction, not of count",
        noticed="by the arm, at the next taking: the tool is felt too high",
        done="as 15: a surface on the holder's plate that is not bare aluminium",
        verdict=f"not shown. It rests on a friction of {holders.SLIDES:g}, which bare aluminium does not have")

    mouth = [f * math.sqrt(2) / al[3] for f in (60.0, 90.0)]
    add(17, pair=f"the outer rim of a screw's head, {screw[4]}, on a 45° bevel in 6061-T651, {al[4]} (n)",
        force=f"nothing while the tool lies within {(D.STUD_WAY - D.STUD_HEAD) / 2:g} mm of its place. 60 to 90 N sideways on the first taking of a tool whose holder nobody has measured (n: docs/mechanics.md)",
        stress=f"a steel rim on aluminium: it scores. The score bears with {al[3]:.0f} MPa, so it is {mouth[0]:.2f} to {mouth[1]:.2f} mm² in section (s)",
        slides=f"{D.STUD_MOUTH * math.sqrt(2):.1f} mm down the bevel",
        damage="a score in the bevel, and a burr at its lower end",
        function=f"none, as long as the burr is small beside the {(D.STUD_WAY - D.STUD_HEAD) / 2:g} mm of air",
        after="only on takings that are far off: a handful in the arm's life",
        noticed="seen with the tool off",
        done="nothing",
        verdict="gets there")

    most = loads.PRESSES
    add(18, pair="aluminium on aluminium, edge on face",
        force=f"up to {most:.0f} N as the arm drives a tool down onto a holder that stands off or is full (n: the simulator's highest, CAD/loads.py). "
              f"{LANDS:.0f} N by the tool when the 48 V die over its place, {loads.WRIST_LANDS:.0f} by the wrist when they die a little earlier (s: the simulator)",
        stress=f"an edge on a face gives until {al[3]:.0f} MPa bear: {most / al[3]:.2f} mm² of dent at the first, {loads.WRIST_LANDS / al[3]:.2f} mm² at the last (s)",
        slides="-",
        damage="a nick with a raised lip, on a lobe or on the plate's top",
        function=f"a lip on a lobe's rim may bind in the nest, which has {D.HOLDER_AIR:g} mm of air; one on the tool plate's back may stand in the {D.MOUNT_GAP:g} mm between plate and flange, and hold the tool off its balls. "
                 "Through the mount only the tool's own landing goes, as in 1 to 3",
        after="at each such fault",
        noticed="the fault itself is noticed; the nick only by looking",
        done="after such a fault: a finger round the lobes, a file for a lip, and the tool's tip measured again",
        verdict="no matter of count")

    # ---- 19 to 21: what feeds the tool and tells of the ring
    press = {name: pin_force(p) for name, p in PIN_PRESSED.items()}
    one = press["24 V and its return"]
    spot = (3 * one * PIN_TIP / (4 * 65e3)) ** (1 / 3)      # mm, the radius of what touches (s; E* of 65 GPa assumed for gold on copper and board)
    gold = WEAR["gold on gold"]
    pad = lambda k, h: k * one * PIN_WIPE / h / (2 * spot * PIN_WIPE) * 1000         # µm off a pad in one mating
    tip = lambda k, thick=PIN_GOLD, push=one: math.pi * PIN_TIP * (thick / 1000) ** 2 / (k * push * PIN_WIPE / GOLD_HARD[1])     # matings until a flat as deep as the gold is thick is rubbed onto a pin's round end
    add(19, pair=f"a gold-plated plunger with a round end, {PIN_GOLD:g} µm of gold over nickel (n: Mill-Max), on a pad of hard gold, {HARD_GOLD:g} µm over nickel (n: Hardware/boards/pad-board)",
        force=f"{one:.1f} N on a 24 V pin, {press['earth']:.1f} N on the earth pin (s, with n: Mill-Max's spring and the contact block's page); about 12 N all together",
        stress=f"about {one / (math.pi * spot ** 2):.0f} MPa over a spot of Ø{2000 * spot:.0f} µm (s, a: the tip's radius). The gold is softer than that, the nickel under it is not",
        slides=f"by as much as the tool lies off as the arm comes down on it: {PIN_WIPE:g} mm taken (a), {(D.STUD_WAY - D.STUD_HEAD) / 2:g} mm at most (s), with the pins already pressed. "
               "Not as J6 turns: tool and flange turn together",
        damage="the gold is rubbed through: on the pins' tips, which rub the same spot each time, and on the pads along the wipe",
        function="the contact is then nickel on nickel, which grows a skin. 24 V at 4 A breaks through it. The \"tool present\" wire carries 0.2 mA at 3 V and CAN a few mA: they do not, and begin to drop out",
        after=f"a pad's gold is through after {HARD_GOLD / pad(gold[2], GOLD_HARD[1]):,.0f} to {HARD_GOLD / pad(gold[0], GOLD_HARD[1]):,.0f} matings, {HARD_GOLD / pad(gold[1], GOLD_HARD[1]):,.0f} at the middle figure; the most is for a contact with lubricant on it; "
              f"a pin's tip after {tip(gold[2]):.0f} to {tip(gold[0]):,.0f}, {tip(gold[1]):.0f} at the middle, and of a small pin's {tip(gold[1], *SMALL_PIN[1:]):.0f} (s, with n: WEAR; its tip taken as round as a large one's). A tool is mated {CHANGES // 2} times, the pins {CHANGES}. "
              f"ENIG alone, {PAD_GOLD[0]:g} to {PAD_GOLD[1]:g} µm (n: IPC-4552A), would be through after {PAD_GOLD[1] / pad(gold[1], GOLD_HARD[0]):.0f}. "
              "Without any wipe a pin on a pad lasts far longer: these figures stand and fall with the wipe",
        noticed="by the arm: no 24 V, or \"no tool\" in the middle of a job, which ends a print. Before that: the forearm board reads the tool's resistor at every change, and its reading begins to wander",
        done="nothing on the pads: a contact lubricant would make the gold last longer, but they lie open with the tool in its holder, face up, and powder would stick to it (electronics' advice). A look with a loupe after 100, 300 and 1,000 takings decides, at the small pins above all, and with a tool really taken from its holder each time (Hardware/boards/pad-board). The pad board is glued into its tool plate, the pins are soldered into the contact block: neither is quick to change",
        verdict=f"not shown, by these sums: the pads' gold lasts x{HARD_GOLD / pad(gold[1], GOLD_HARD[1]) / (CHANGES / 2):.2f} of a tool's matings at the middle figure. "
                "Gold rubbed through is not yet a bad contact: what it means needs a test")

    add(20, pair="gold-plated copper alloy, a spring of stainless steel (n: Mill-Max). The six small ones are of another make",
        force=f"its own spring: {PIN_FORCE[0]:.2f} N free, {PIN_FORCE[1]:.2f} N at {PIN_FORCE[2]:g} mm, its end at {PIN_FORCE[3]:g} mm (n)",
        stress="-",
        slides=f"{PIN_PRESSED['24 V and its return']:g} mm of its {PIN_FORCE[3]:g} for the 24 V pins, {PIN_PRESSED['earth']:g} mm for the earth pin, which is {100 * PIN_PRESSED['earth'] / PIN_FORCE[3]:.0f} % of its way. "
               "By the contact block's own sum of tolerances the earth pin can reach its end 0.3 mm early: then it is a rigid post, and the board bends",
        damage="the maker's figure is for a straight stroke to the middle of the way. Pushed sideways while pressed, the plunger rubs in its sleeve; pressed to its end, the spring is solid",
        function="a pin that sticks, or one that makes contact only now and then",
        after=f"the large ones \"up to {PIN_LIFE:,} cycles\" (n), which is x{PIN_LIFE / CHANGES:.0f}; the small ones {SMALL_PIN[0]:,} (n), x{SMALL_PIN[0] / CHANGES:g}. With a sideways wipe in every stroke: not given by either maker",
        noticed="as 19",
        done=f"the earth pin's way looked at again, as its own page says; the contact block is changed after {SMALL_PIN[0]:,} changes, or sooner if the readings wander",
        verdict="the large ones get there if the maker's figure holds half-way under a sideways wipe; the small ones do not, so the contact block is a part that is changed")

    begins = next(a for a in np.arange(0, 9, .1) if T.lever(a, 0.0) > 0.02)            # degrees open: there the lever begins to come out
    out_by, within = T.lever(begins + 3, 0.0), 3.0
    rides = math.radians(begins) * D.RING_BORE / 2          # mm of the bore's edge that pass under the lever's end before the bore widens
    bore_way = 2 * rides * CHANGES / 1000
    lever = lambda k: 1000 * worn(k, SWITCH_FORCE, bore_way, 400 * KG) / 0.6
    add(21, pair="a lever of thin spring steel with a round bent end (n: Omron D2F-01L3) on the edge of the ring's bore, harder than it, milled",
        force=f"up to {SWITCH_FORCE:g} N (a)",
        stress="no matter of strength",
        slides=f"{rides:.1f} mm each way, until the bore widens and lets the lever out: {bore_way:.0f} m in {CHANGES} changes",
        damage="the lever's bent end is rubbed thin. A bore cut by laser would be a file to it",
        function=f"the angle at which the switch tells moves: the lever comes out {out_by:.1f} mm within {within:g}° (CAD/tool_mount.py), so each 0.1 mm off its end is {0.1 * within / out_by:.1f}° later (s)",
        after=f"{lever(grease[1]):.1f} µm off the lever's end greased, {lever(grease[2]):.0f} at the worst, {lever(dry[1]):.0f} µm on a dry milled bore, {lever(dry[2]):.0f} µm on a rough one "
              f"(s, a: the lever 400 HV, 0.6 mm² of it bearing). The switch itself: {SWITCH_LIFE:,} operations (n), one in each change: x{SWITCH_LIFE / CHANGES:.0f}",
        noticed="by the arm, at the next change: the ring turned all the way but does not read as shut, or was never seen to open",
        done="the bore milled, as the drawing asks, and greased. The switch is cheap, but it sits under the flange",
        verdict="gets there on the milled, greased bore; it would not on a dry rough one")

    # ---- 22, 23: the two parts that carry all of it
    as_drawn, stiff_ring, quite_flat = spring_lasts(T.RIDGE + bends[1], T.LOCKED + bends[0]), spring_lasts(T.RIDGE), spring_lasts(SOLID)
    pressed = lambda high: 100 * (T.SPRING[3] + T.SPRING[2] - high / D.SPRINGS) / T.SPRING[3]
    add(22, pair=f"spring steel, {MATERIAL['disc spring'][4]} (n)",
        force=f"{open_:.0f} N open, {ridge:.0f} N on the ridge, {solid:.0f} N flat (s)",
        stress=f"at the outer lower edge {spring_stress(T.OPEN)[1]:.0f} MPa open and {spring_stress(T.RIDGE + bends[1])[1]:.0f} MPa on the ridge, where each spring is pressed to {pressed(T.RIDGE + bends[1]):.0f} % of flat, "
               f"as the ring bends away by {bends[1]:.2f} mm there (CAD/ring.py); {spring_stress(T.RIDGE)[1]:.0f} MPa and {pressed(T.RIDGE):.0f} % under a ring that did not bend (s, by n: DIN EN 16984). "
               f"Flat: {abs(spring_stress(SOLID)[2]):.0f} MPa by the figure that tells of setting, of {MATERIAL['disc spring'][2]:.0f} allowed (n)",
        slides="in every change one stroke from open to the ridge and back, and one from locked to the ridge and back",
        damage="fatigue: a crack from the outer lower edge, after which that spring is a flat washer. Its stack then still pulls when locked, as two springs do the work of three, but hardly at all when open",
        function="the pull on one ball. With one stack dead a ball lifts at 0 to 0.7 N·m, where the heaviest tool asks 3.3 (n: film/lock.py sums)",
        after=f"{as_drawn:,.0f} changes as drawn; {stiff_ring:,.0f} if the ring did not bend; {quite_flat:,.0f} if the heights' tolerances bring the springs quite flat on the ridge (s, by n: Machinery's Handbook). "
              "Such figures scatter by three to either side, and are for springs made to the standard",
        noticed="not by the arm. J6's torque on the ridge falls by a third, which is seen only if it is written down every time",
        done="springs from a maker who states DIN EN 16983, not unnamed ones. They are cheap, but changing them means the flange off J6",
        verdict=f"gets there as drawn, x{as_drawn / CHANGES:.1f}; x{stiff_ring / CHANGES:.1f} to x{quite_flat / CHANGES:.1f} at the bad end of the tolerances. Not sure: the springs' make is not chosen")

    add(23, pair=f"42CrMo4, quenched and tempered, {steel[4]}, yield {steel[2]:.0f} MPa (n: CAD/tool_mount.py)",
        force=f"three heads and three stacks, {now:.0f} N each, {strong_ridge:.0f} with the strongest springs on the ridge; the studs' push; in a knock up to {head2:.0f} N on one head against flat stacks (s)",
        stress=f"{hit[0][1]:.0f} MPa in a knock of {knock1:.0f} N·m, {hit[1][1]:.0f} in one of {knock2:.0f} (s: above). At every change {still:.0f} MPa with the strongest springs (s: CAD/ring.py's own case)",
        slides="-",
        damage=f"none by sum. From bending at every change: nothing, {still:.0f} MPa from nought and back is well under what such steel stands for ever "
               "(about 450 MPa each way, 0.45 of its tensile strength: rule of thumb)",
        function="a bent ring holds the three heads at three heights: one stack pulls less, and one ball sits lighter than the sums say",
        after="-",
        noticed="not by the arm, if it ever were bent. By a feeler gauge between ring and washers with no tool on; by J6's torque record, which shows three bumps of different height",
        done="nothing. In C45, normalised, the hardest knock could have bent it: see the materials",
        verdict=f"gets there, through the hardest knock too: x{steel[2] / hit[1][1]:.2f} at J6's {knock2:.0f} N·m")
    return out


def friction(j6, passes, felt):
    """What the ring does at each friction, the same under the heads and under the springs."""
    ridge, lock = T.spring(T.RIDGE), j6["lock_torque"]
    weak, counted = felt * lock * (1 - T.LOSES) / passes, felt * lock
    stays, falls = SLOPE_RAMP / 2, SLOPE_EDGE / 2
    print(f"\nFriction. On a ramp (slope {SLOPE_RAMP:.3f}) the ring stays where it is left only above {stays:.3f} on each side; on a seat's edge (slope {SLOPE_EDGE:.3f}) it slides home into the seat by itself below {falls:.3f} (s).")
    print(f"J6 calls the ring's end when its drive counts {100 * felt:.0f} % of {lock:g} N·m: that is {weak:.1f} N·m at the ring with a gear that loses {100 * T.LOSES:.0f} %, {counted:.1f} with the gear as counted (s, arm/buses.toml).")
    print(f"So J6 cannot open the lock above a friction of {rub_at(weak, T.SPREAD[1] * ridge):.2f} with the strongest springs and the weakest gear, {rub_at(weak, ridge):.2f} with springs as meant, "
          f"{rub_at(counted, ridge):.2f} with springs as meant and the gear as counted (s). CAD/tool_mount.py takes {T.RUB[0]:g} to {T.RUB[1]:g}.")
    print(f"  {'friction':>8}  {'over the edge, N·m':>19}  {'strongest springs':>17}  {'on the ridge, N·m':>17}  {'left on a ramp':<22}  {'left on a seat edge':<20}  J6 opens it, at worst")
    for rub in (0.04, 0.06, 0.08, 0.10, 0.12, 0.15, 0.20, 0.25, 0.30, 0.40):
        most = T.turning(T.SPREAD[1] * ridge, rub, T.STEP)
        print(f"  {rub:8.2f}  {T.turning(ridge, rub, T.STEP):19.1f}  {most:17.1f}  {3 * ridge * AT / 1000 * 2 * rub:17.1f}  {'stays' if rub > stays else 'runs open to the stud':<22}  {'stays there' if rub > falls else 'slides home':<20}  "
              f"{'yes' if most <= weak else 'no: it calls a jam'}, x{weak / most:.2f}")
    print("What the pairs slide with (n):")
    for name, (low, high, source) in FRICTION.items():
        print(f"  {low:4.2f} to {high:4.2f}  {name}  ({source})")


def hits(j6, hit):
    """Each hard hit, through the contacts in the order they take it."""
    now, al, steel, screw = T.spring(T.LOCKED), MATERIAL["6061-T651"], MATERIAL["42CrMo4"], MATERIAL["screw 12.9"]
    first_al = FIRST * al[2]
    lock, most = j6["lock_torque"], T.hardest(j6)
    per_nm = lock_ring.pushed(1.0)
    stud = D.RING_LEVER[1] / 2 * D.HOLDER_STUD / 2 / (D.RING_LEVER[1] / 2 + D.HOLDER_STUD / 2)
    area, modulus = math.pi / 4 * (D.STUD ** 2 - M4 ** 2), math.pi * (D.STUD ** 4 - M4 ** 4) / (32 * D.STUD)
    pull_in, neck = SCREW_TIGHT / (0.2 * M4 / 1000), screw[2] * math.pi * M4_CORE ** 3 / 32 / 1000
    circle = math.pi * D.BALL * math.cos(math.radians(45))
    in_cone = lambda f: line(f * math.sqrt(2) / circle, D.BALL / 2, "bearing steel", "6061-T651")
    on_floor = lambda f: line(f / 2 / D.SEAT_PIN_LONG, D.SEAT_PIN / 2, "bearing steel", "6061-T651")
    print("\nHard hits (s, with the sources named in the rows):")
    for moment, mpa, head, ball, lift in hit:
        pin = ball / math.sqrt(2)
        print(f"  A knock of {moment:.0f} N·m on the tool at work. Its balls lift, the heads draw the ring towards the wall by {lift:.2f} mm, the stacks go flat. Then, in the order of the load:")
        print("    22 the springs, flat: allowed. 7 and 8, their rims on ring and wall: they bed in by micrometres")
        print(f"    23 the lock ring, bent between one head and the flat stacks: {mpa:.0f} of {steel[2]:.0f} MPa, x{steel[2] / mpa:.2f}")
        print(f"    13 that screw: {head:.0f} of {loads.PROOF['12.9'] * M4_AREA:.0f} N. 6, its head on the seat: {head / SEAT_AREA:.0f} of {steel[2]:.0f} MPa")
        print(f"    1  the ball the tool tips over, on its rollers: {pin:.0f} N, {T.hertz(pin)[0]:.1f} of {BALL_RATED:g} GPa, a dent of {1000 * dent(pin):.1f} µm")
        print(f"    2  those rollers on the flange's aluminium: {on_floor(ball):.0f} of {first_al:.0f} MPa. 3, the ball in the tool plate's cone: {in_cone(ball):.0f} of {first_al:.0f} MPa")
    print("  At J6's own limit two places are past the point where their metal first yields: the ball's cone in the tool plate, and the rollers' seats in the flange. Neither breaks. "
          "They settle by micrometres, which moves the tool's tip. The ring springs back. Nothing tells the arm. No part is made to give first. And where the tool tips over two balls, the tool plate's rim comes down on the flange's face "
          "with all of the heads' pull: a nick there, as at 18.")
    press = loads.PRESSES
    one_pin = T.contacts(now).max() + press / math.sqrt(2)
    print(f"  The arm drives a tool down onto a holder that stands off or is full: up to {press:.0f} N (CAD/loads.py). Contact 18 takes a nick of {press / al[3]:.2f} mm². "
          f"Through the mount it is a press, not a pull: a ball gets {T.hertz(one_pin)[0]:.1f} GPa at most, if all of it goes through one roller. Lock and ring carry none of it. The arm notices and stops.")
    one = per_nm * most
    mark = flat_on(one / RING_EDGE, stud, "6061-T651")
    in_bore = D.FLANGE_HUB / 2 * D.RING_BORE / (D.RING_BORE - D.FLANGE_HUB)
    print(f"  J6 turns a jammed ring with its raised limit: {most:.1f} N·m at the ring with a gear that loses 10 % ({lock:g} as the drive counts). 14: {one:.0f} N on one stud, "
          f"{line(one / RING_EDGE, stud, '42CrMo4', '6061-T651'):.0f} MPa, a flat {mark[0]:.2f} mm wide and {1000 * mark[1]:.0f} µm deep; the stud itself is bent to a fraction of its strength (CAD/loads.py). "
          f"23: the ring stays under its yield (python CAD/tool_mount.py). 9: the hub takes the same {one:.0f} N, at {line(one / RING_EDGE, in_bore, '42CrMo4', '6061-T651'):.0f} MPa.")
    for share, name in ((3, "the three screws alike"), (1, "one screw alone")):
        f = 1000 * most / AT / share
        print(f"    If what jams sits at the heads, on {name}: {f:.0f} N sideways, {NECK_ARM:.1f} mm from the plate. 13: the seat's edge {pull_in / area + f * NECK_ARM / modulus:.0f} of {loads.BEARING:.0f} MPa; "
              f"the screw is tipped with {f * NECK_ARM / 1000:.1f} N·m, its seat opens at one edge from {pull_in * modulus / area / 1000:.1f}, and its thread's neck bends for good at {neck:.1f} N·m")
    print("    So a jam at one head bends that screw or spoils its thread in the tool plate; shared by three it settles their seats. The screw is the part to give, and the cheap one; the thread is not.")
    energy, head_area = DROPPED[0] * KG * DROPPED[1], math.pi / 4 * D.STUD_HEAD ** 2
    print(f"  A tool of {DROPPED[0]:g} kg dropped by hand from {DROPPED[1]:g} m: {energy:.1f} J, {math.sqrt(2 * KG * DROPPED[1]):.1f} m/s.")
    print(f"    On its plate's edge, onto a wooden bench top: the wood gives at {WOOD:.0f} MPa (a), a dent of {1000 * energy / WOOD:.0f} mm³ in the wood, and the aluminium is not marked. "
          f"Onto metal (the base plate, a holder): up to {1000 * energy / al[3]:.1f} mm³ of dent between the two, if all of it goes into the dent, with a raised lip. See 18.")
    print(f"    Flat on a screw's head, onto wood: up to {WOOD * head_area:.0f} N along the screw (a), on a seat of {area:.1f} mm² that already carries {pull_in:.0f} N: {(pull_in + WOOD * head_area) / area:.0f} MPa, of {loads.BEARING:.0f} "
          f"allowed and {al[3]:.0f} at which it is punched in. 13: the seat sinks, and that head stands lower than the other two.")
    print(f"    Sideways on a screw's head: the thread's neck bends for good at {1000 * neck / (D.STUD_LONG + D.STUD_HEAD_HIGH / 2):.0f} N at the head, and the fall has {energy:.1f} J where bending it by 5° takes "
          f"{1.5 * neck * math.radians(5):.2f} J: the screw bends. A head {(D.STUD_WAY - D.STUD_HEAD) / 2:g} mm off no longer enters its way, which the arm feels; less than that, it enters and pulls askew, which it does not.")
    print("    After any fall: the three heads' heights with a calliper, a new screw where one leans, and the tip measured again. The lock is safe again only after that look.")
    recess, nest = AT + D.TOOL_LOBE + D.HOLDER_AIR, D.HOLDER_WALL - D.HOLDER_LEAD - holders.BROKEN
    print(f"  A knock against a tool that waits in its holder: it lies there by its weight alone. It creeps by 0.7 mm at most (dims.py) and may turn. From {math.degrees(((D.STUD_WAY - D.STUD_HEAD) / 2 + D.STUD_MOUTH) / AT):.1f}° on its heads "
          f"miss the flange's ways, and the arm feels the flange land on them. 16: a lobe on the nest's wall, {line(100.0 / nest, D.TOOL_LOBE * recess / (recess - D.TOOL_LOBE), '6061-T651', '6061-T651'):.0f} MPa at 100 N, "
          f"of {first_al:.0f}: a harder knock dents the nest's lip. Nothing of the lock is in its way: ring, springs and rollers are on the arm.")
    landed = LANDS / 3 * (1 + 2 * (AT + D.TOOL_LOBE) / AT) + math.sqrt(2) * T.contacts(now).max()
    print(f"  The 48 V die with a tool over its place, and it lands on its holder with {LANDS:.0f} N. A press again: on one lobe it is {LANDS * (AT + D.TOOL_LOBE) / 1000:.0f} N·m about the mount, "
          f"of the {j6['spec']['bending_moment']:.0f} that J6's bearing stands, and {LANDS:.0f} of its {j6['spec']['axial_load']:.0f} N along the axis. 1: one ball gets {landed:.0f} N, {T.hertz(landed / math.sqrt(2))[0]:.1f} GPa, a dent of "
          f"{1000 * dent(landed / math.sqrt(2)):.1f} µm. 2: {on_floor(landed):.0f}, and 3: {in_cone(landed):.0f} of {first_al:.0f} MPa, below the first yield. "
          f"The lock carries none of it and stays shut. If they die a little earlier, the wrist lands on the holder's plate instead, with {loads.WRIST_LANDS:.0f} N, and nothing of that goes through mount or lock (CAD/loads.py).")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    only = [int(a) for a in sys.argv[1:]]
    _, joints, _ = sizing.load(REPO / "arm" / "arm.toml", REPO / "arm" / "joints.toml")
    j6 = next(j for j in joints if j["name"] == "J6")
    buses = tomllib.loads((REPO / "arm" / "buses.toml").read_text(encoding="utf-8"))
    passes, felt = buses["joint"]["passes"], buses["touch"]["ring"]
    print(f"The tool lock's contacts, for {CHANGES} changes. (s) summed from the drawing, (n) from a named source, (a) assumed.")
    print("\nWhat the materials stand (n):")
    for name, (e, _, yields, dents, words, source) in MATERIAL.items():
        print(f"  {name:<14} E {e / 1000:.0f} GPa, {f'yields at {yields:.0f} MPa, ' if yields else ''}dented from {dents:.0f} MPa ({words}). {source}")
    print("Wear, K in volume = K x force x way / hardness: least, middle, most (n, a):")
    for name, (low, mid, high, source) in WEAR.items():
        print(f"  {name:<28} {low:.0e}  {mid:.0e}  {high:.0e}   {source}")
    hit = knocks(j6)
    still = max(drawn().case(at, T.SPREAD[1] * T.spring(T.RIDGE))[0] for at in (lock_ring.LOCKED, lock_ring.RIDGE, lock_ring.PAST))     # MPa, as CAD/tool_mount.py asks it
    bends = [float(np.mean(drawn().case(at, T.spring(high))[1])) for at, high in ((lock_ring.LOCKED, T.LOCKED), (lock_ring.RIDGE, T.RIDGE))]     # as CAD/tool_mount.py asks it
    print()
    for n, said in rows(j6, passes, felt, hit, bends, still):
        if only and n not in only:
            continue
        print(f"{n:>2}  {PLACES[n][0]}  [{PLACES[n][1]}]")
        for what, text in said.items():
            for k, part in enumerate(textwrap.wrap(text, 150)):
                print(f"      {what + ':' if not k else '':<10}{part}")
        print()
    friction(j6, passes, felt)
    hits(j6, hit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
