"""How warm the arm gets, and whether it needs a fan: the sums and figures of docs/accuracy.md.

Run:  python sim/heat.py            prints the sums; writes two pictures in out/   (some five minutes)

The arm as thirteen lumps, each at one temperature: the six joints and the seven groups of metal between them. Heat is made
in the joints, on the boards and at the hotend. It leaves three ways: from a joint into the metal that holds its ring, from
a joint through its bearing and gear into the metal on its output, and from every surface into the room's air, by the air
rising along it and by radiation. Solved for the temperatures at which what comes in equals what leaves.

With the printed skin on (class Skinned) each of its six sections adds two lumps, the air inside and the skin itself. How much
of each part looks at skin, at other parts and at the room is measured on the drawn parts. The boards and light pieces are then
put into that air one by one. A second reader's own sum came within 4 degrees; it shares the film formula and the watts with this
one, so that does not prove those.

Almost nothing here is measured. Each figure taken is in ASSUMED below with a kind and an unkind value beside it, and
every result is given for all three sets. What the makers give: the joints' rated torques, sizes and weights
(arm/joints.toml), and that a joint's housing may be 60 degrees warmer than the air around it (EYOU's sheets).
"""

from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
for folder in ("sim", "arm", "CAD"):
    sys.path.insert(0, str(REPO / folder))

import dynamics  # noqa: E402
from looked import until  # noqa: E402

ROOM = 25.0                 # degrees C
ALLOWED = 60.0              # a joint's housing above the air around it (EYOU's sheets: "housing temperature rise")
SIGMA = 5.67e-8
ALUMINIUM = dict(heat=900.0, conducts=167.0, grows=23.6e-6)     # J/kg.K, W/m.K, per K: 6061
JOINT_HEAT = 600.0          # J/kg.K: a joint is steel, copper and aluminium mixed (assumed)

# what is taken, as (expected, kind, unkind)
ASSUMED = {
    "motor":    (0.85, 0.90, 0.80),       # efficiency of the joint's inner motor at its own rating (assumed, usual for the size); all it loses there is taken as the winding's. See copper()
    "idle":     (5.0, 4.0, 7.0),          # W each joint's electronics take while enabled (assumed)
    "brake":    (0.5, 0.0, 1.0),          # times 8 W (big joints) and 3 W (wrist) to hold a brake open. Not given by EYOU
    "contact":  (2000.0, 4000.0, 1000.0), # W/m2.K where a joint's ring is screwed onto bare machined aluminium
    "through":  (1.0, 2.0, 0.4),          # times 0.5, 0.4 and 0.2 W/K from a joint's housing through bearing and gear to its output
    "open":     (0.70, 0.85, 0.55),       # share of a metal lump's outside that the room's air reaches
    "shine":    (0.10, 0.15, 0.05),       # how well bare machined aluminium radiates (1 = black). Anodised: about 0.85
    "plume":    (20.0, 10.0, 30.0),       # K: how much warmer the air is where the wrist works over a 100 degree plate
    "printhead": (1.0, 0.6, 2.0),         # W the hotend tool gives the tool plate: 0.5 to 0.9 through its two prints (ADR-007), the rest from the warm air that rises round it (estimated)
    # under the skin
    "fan":      (11.0, 15.0, 8.0),        # W/m2.K a small fan gives over a whole joint: its jet meets the back, along the sides the air only creeps
    "flow":     (6e-4, 7.5e-4, 4e-4),     # m3/s the fan moves through its slots
    "fresh":    (0.7, 0.9, 0.4),          # share of the jet that comes straight from the room
    "slots":    (0.05, 0.15, 0.0),        # W/K the air slots carry off without a fan
    "back":     (0.3, 0.5, 0.1),          # W/K more at the base, whose skin is open at the rear, 126 x 58 mm
    "pockets":  (0.3, 0.5, 0.1),          # share of the faces that look at their own part or a neighbour and still give heat to the air
    "still":    (0.8, 1.0, 0.6),          # times what rising air carries off in the narrow room under a skin
    "watts":    (1.0, 0.7, 1.3),          # times what the boards make (electronics' sums from the parts' currents)
    "wires":    (0.020, 0.032, 0.0),      # W/K that the four 16 AWG wires of the trunk carry off a board into the air round them (electronics: 0.026 lying free; bundled, less)
}
MOTOR = {"PHU20H-90-101": (0.85, 267.0), "PHU17H-80-101": (0.6, 251.0), "PHU14H-70-101": (0.25, 105.0)}         # N.m, W: the motor inside, for good (EYOU's spec sheet v1.15)
RATIO = 101.0
BRAKE = [8.0, 8.0, 8.0, 3.0, 3.0, 3.0]
THROUGH = [0.5, 0.5, 0.4, 0.2, 0.2, 0.2]
DARK = 0.85                 # the joints' black housings and a printed skin
COVER_WALL = 0.17 / 0.002   # W/m2.K through 2 mm of ABS
SIZE = 0.1                  # m: the height the rising air is reckoned over

# the metal between the joints: (name, the drawn parts in it, the joint whose ring it holds, the joint whose output it sits on)
METAL = [("base", ("base plate", "base top", "base post 1", "base post 2", "base post 3", "base post 4"), "J1", None),
         ("shoulder bracket", ("shoulder bracket",), "J2", "J1"),
         ("upper arm", ("upper arm",), "J3", "J2"),
         ("forearm", ("forearm", "forearm end wall"), "J4", "J3"),
         ("wrist bracket 1", ("wrist bracket 1",), "J5", "J4"),
         ("wrist bracket 2", ("wrist bracket 2",), "J6", "J5"),
         ("tool flange", ("tool flange", "lock ring"), None, "J6")]
OVER_THE_PLATE = ("wrist bracket 1", "wrist bracket 2", "tool flange", "J5", "J6")
LONG = {"upper arm": 300.0, "forearm": 232.0}      # mm between the joints' axes, for how much a bar grows

# the skin's sections: (name, the link its pieces ride on, the joint in it, the metal in it)
SECTIONS = [("base", "bench", "J1", "base"), ("shoulder", "J1", "J2", "shoulder bracket"), ("upper arm", "J2", "J3", "upper arm"), ("forearm", "J3", "J4", "forearm"),
            ("wrist, first half", "J4", "J5", "wrist bracket 1"), ("wrist, second half", "J5", "J6", "wrist bracket 2")]
FITTED = ("shoulder", "upper arm", "forearm")      # the sections with a fan. The base has a seat for one
# our boards in them: section: (name, one face m2, its short side m, W in ordinary work, W at the most for good). The control board stands beside the base's skin, in the room
BOARDS = {"base": ("T board", .034 * .050, .034, 1.1, 1.5), "shoulder": ("T board", .034 * .050, .034, 1.3, 1.5), "upper arm": ("T board", .034 * .050, .034, 1.1, 1.5), "forearm": ("forearm board", .0093, .080, 1.8, 2.7)}
LIGHT, LIGHTS = (.057 * .010, .010, .3), 4          # a light piece: one face, its short side, W at the most; so many in each section that has a board
CONVERTER = (4.0, 10.0)     # W it loses for good, into the forearm: with the gripper on it (assumed), and while a hotend takes 60 to 80 (its maker's curve; 20 W for the minutes in which that heats up)
BOARD_AIM, BOARD_LIMIT = 70.0, 85.0         # degrees C


@lru_cache
def outsides():
    """Each metal lump's outside in m2 (the skin stretched round it, so pockets and holes do not count) and its weight in kg."""
    from scipy.spatial import ConvexHull
    import meshes
    import mill
    import solids
    shapes = solids.parts()
    out = {}
    for name, drawn, _, _ in METAL:
        if name == "base":      # the plate's top and edges; the posts and the top plate stand inside the four panels and count a third
            area = 0.3 * 0.3 - 0.124 ** 2 + 4 * 0.3 * 0.012 + sum(ConvexHull(mill.triangles(shapes[d]).reshape(-1, 3)).area for d in drawn[1:]) * 1e-6 / 3
        else:
            area = ConvexHull(np.concatenate([mill.triangles(shapes[d]).reshape(-1, 3) for d in drawn])).area * 1e-6
        out[name] = (area, sum(meshes.parts()[d]["mass"] for d in drawn))
    return out


def looks(samples=300):
    """Straight out from points all over it, what each part sees first. For metal and motors: m2 that look at (the skin, the room, other parts); for each section's skin: m2 that look outwards."""
    import tomllib
    import mill
    import solids
    rng = np.random.default_rng(1)
    corners = lambda shape: mill.triangles(shape).reshape(-1, 3, 3)
    skins = {}
    for p in tomllib.loads((REPO / "CAD" / "skin" / "pieces.toml").read_text(encoding="utf-8"))["piece"]:
        skins.setdefault(p["on"], []).append(corners(solids.step(solids.CAD / f"{p['step']}.step")))
    skins, drawn = {k: np.concatenate(v) for k, v in skins.items()}, solids.parts()
    own = {name: np.concatenate([corners(drawn[d]) for d in names]) for name, names, _, _ in METAL if name != "tool flange"}
    own |= {n: np.concatenate([corners(s) for s in solids.joint_shapes(j)["body"]]) for n, j in solids.joints().items()}
    skin, rest = np.concatenate(list(skins.values())), np.concatenate(list(own.values()))

    def first(o, d, t):
        """How far from o along d the nearest of the triangles is."""
        a, e1, e2 = t[:, 0], t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
        best = np.full(len(o), np.inf)
        for i in range(len(o)):
            p = np.cross(d[i], e2)
            det = np.einsum("ij,ij->i", e1, p)
            with np.errstate(divide="ignore", invalid="ignore"):
                s = o[i] - a
                u, q = np.einsum("ij,ij->i", s, p) / det, np.cross(s, e1)
                v, w = q @ d[i] / det, np.einsum("ij,ij->i", e2, q) / det
                hit = (u >= 0) & (v >= 0) & (u + v <= 1) & (w > .05)
            if hit.any():
                best[i] = w[hit].min()
        return best

    def seen(t):
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        area = np.linalg.norm(n, axis=1) / 2
        t, n, area = t[area > 0], n[area > 0], area[area > 0]
        k, r = rng.choice(len(t), samples, p=area / area.sum()), rng.random((samples, 2))
        r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]
        o, d = t[k, 0] + r[:, :1] * (t[k, 1] - t[k, 0]) + r[:, 1:] * (t[k, 2] - t[k, 0]), n[k] / (2 * area[k])[:, None]
        return o, d, first(o, d, skin), first(o, d, rest), area.sum() * 1e-6

    out = {}
    for name, t in own.items():
        o, d, s, m, area = seen(t)
        free = np.isinf(s) & np.isinf(m) & ~((name == "base") & (d[:, 2] < -.5) & (o[:, 2] < 6))        # the base plate's underside lies on the bench
        out[name] = tuple(area * float(x.mean()) for x in (s < m, free, m < s))
    for on, t in skins.items():
        _, _, s, m, area = seen(t)
        out[f"skin on {on}"] = area * float((np.isinf(s) & np.isinf(m)).mean())
    return out


@lru_cache
def sheets():
    """The six joints with their makers' figures."""
    import sizing
    return sizing.load(REPO / "arm" / "arm.toml", REPO / "arm" / "joints.toml")[1]


def torques(q, tool_kg, gripped=False):
    """What each joint holds, N.m, standing still in pose q with tool_kg at the payload's place, or between the gripper's fingers with the gripper on."""
    import mujoco
    import model as arm_model
    import sizing
    arm, joints, _ = sizing.load(REPO / "arm" / "arm.toml", REPO / "arm" / "joints.toml")
    out, fitted = (np.array(arm["payload"]["centre"]) - np.array(arm["tool_face"]["centre"]))[0], set(arm_model.bought.AS_DRAWN)
    if gripped:
        fitted |= {"gripper"}
        out = np.mean([s["at"][0] for s in arm_model.bought.shapes(fitted) if s["name"] in ("gripper, finger +", "gripper, finger -")]) - arm["tool_face"]["centre"][0]
    xml = arm_model.build_xml(f'<geom name="payload" type="sphere" size="0.03" pos="0 0 {out / 1000}" mass="{tool_kg}"/>', fitted=fitted).replace('gravcomp="1"', 'gravcomp="0"')
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    dynamics.pose(m, d, q)
    return np.abs(d.qfrc_inverse.copy()), joints


def rising(rise, size=SIZE):
    """W/m2.K that the air carries off as it rises along a surface `rise` K warmer than it."""
    return 1.42 * (max(abs(rise), 0.5) / size) ** 0.25


def shining(shine, mean):
    """W/m2.K by radiation, at a mean temperature of so many degrees C."""
    return 4.0 * shine * SIGMA * (mean + 273.15) ** 3


def film(rise, shine, mean):
    """W/m2.K from a surface `rise` K warmer than its air: the air rising along it, and radiation."""
    return rising(rise) + shining(shine, mean)


def copper(joint, torque, efficiency):
    """W lost in a joint's winding while it holds `torque`: what the motor inside loses at its own rating, times the square of how much of its rated torque it gives. Reckoned from
    the maker's rating with an assumed efficiency, and without the gear's friction. A joint on the bench tells its own current, resistance and torque per ampere (0x2008, 0x2013, 0x2015).
    Not in it: standing still, one of the three windings may take up to twice its share, so its warmest spot is warmer than a turning motor's; the housing is as warm as given here."""
    rated, watts = MOTOR[joint["model"]]
    return (torque / RATIO / rated) ** 2 * watts * (1 / efficiency - 1)


class Arm:
    def __init__(self, which=0, anodised=False, **changed):
        self.a = {k: v[which] for k, v in ASSUMED.items()} | changed
        if anodised:
            self.a["shine"] = DARK
        self.skin = outsides()
        self.joints = sheets()
        self.names = [j["name"] for j in self.joints] + [m[0] for m in METAL]
        n = len(self.names)
        self.links = np.zeros((n, n))
        for name, _, holds, sits_on in METAL:
            i = self.names.index(name)
            if holds:
                j = self.names.index(holds)
                s = self.joints[j]["spec"]
                ring = math.pi / 4 * (s["ring_d"] ** 2 - s["out_d"] ** 2) * 1e-6
                self.links[i, j] = self.links[j, i] = self.a["contact"] * ring
            if sits_on:
                j = self.names.index(sits_on)
                self.links[i, j] = self.links[j, i] = THROUGH[j] * self.a["through"]
        self.holds = np.array([s["mass_brake"] * JOINT_HEAT for s in (j["spec"] for j in self.joints)] + [self.skin[m[0]][1] * ALUMINIUM["heat"] for m in METAL])

    def to_air(self, name, rise, mean):
        """W/K from one lump to the air around it."""
        if name in self.skin:
            area = self.skin[name][0] * self.a["open"]
            h = film(rise, self.a["shine"], mean)
            reach = math.sqrt(max(area, 1e-6)) / 2          # how far the heat travels in the metal to reach its skin, roughly
            fin = math.sqrt(h * 4 / (ALUMINIUM["conducts"] * 0.012)) * reach        # a 12 mm wall
            return h * area * (math.tanh(fin) / fin)
        s = self.joints[self.names.index(name)]["spec"]
        body = (math.pi * s["body_d"] * s["body_len"] + math.pi / 4 * s["body_d"] ** 2) * 1e-6
        return film(rise, DARK, mean) * body

    def air(self, plate):
        return np.array([self.a["plume"] if plate and n in OVER_THE_PLATE else 0.0 for n in self.names])

    def made(self, held, extra):
        heat = np.zeros(len(self.names))
        for i, j in enumerate(self.joints):
            heat[i] = copper(j, held[i], self.a["motor"]) + self.a["idle"] + BRAKE[i] * self.a["brake"]
        for name, watts in extra.items():
            heat[self.names.index(name)] += self.a[watts] if isinstance(watts, str) else watts
        return heat

    def settled(self, heat, plate=False):
        """Each lump's temperature above the room once nothing changes any more."""
        air, rise = self.air(plate), np.full(len(self.names), 20.0)
        for _ in until("the heat has settled", 60):
            out = np.array([self.to_air(n, rise[i] - air[i], ROOM + rise[i]) for i, n in enumerate(self.names)])
            k = np.diag(out + self.links.sum(axis=1)) - self.links
            new = np.linalg.solve(k, heat + out * air)
            if np.abs(new - rise).max() < 0.01:
                break
            rise = 0.5 * rise + 0.5 * new
        return dict(zip(self.names, new)), dict(zip(self.names, out))

    def warming(self, heat, plate, minutes, dt=2.0):
        air, rise = self.air(plate), np.zeros(len(self.names))
        times, rows = [], []
        for step in range(int(minutes * 60 / dt) + 1):
            if step % 30 == 0:
                times.append(step * dt / 60)
                rows.append(rise.copy())
            out = np.array([self.to_air(n, rise[i] - air[i], ROOM + rise[i]) for i, n in enumerate(self.names)])
            flow = heat - out * (rise - air) - (self.links.sum(axis=1) * rise - self.links @ rise)
            rise = rise + flow / self.holds * dt
        return np.array(times), np.array(rows)


class Skinned(Arm):
    """The arm with its skin on, and with a fan in the sections named."""

    def __init__(self, seen, which=0, fans=FITTED, **changed):
        super().__init__(which, **changed)
        self.seen, self.fans = seen, fans

    def settled(self, heat, plate=False, most=False):
        """What each lump, each section's air and skin, and each board settles at: joints, metal, air and skin above the room, the boards in degrees C."""
        a, n, around = self.a, len(self.names), self.air(plate)
        size, t = n + 2 * len(SECTIONS), None
        t, made = np.full(size, 20.0), np.concatenate([heat, np.zeros(2 * len(SECTIONS))])
        for i, (s, *_) in enumerate(SECTIONS):
            if s in BOARDS:
                made[n + 2 * i] += (BOARDS[s][4 if most else 3] + LIGHTS * LIGHT[2]) * a["watts"]
            made[n + 2 * i] += 0.5 if s in self.fans else 0.0       # its own
        for _ in until("the heat under the skin has settled", 400):
            k, q = np.zeros((size, size)), made.copy()
            k[:n, :n] = np.diag(self.links.sum(axis=1)) - self.links

            def between(i, j, g):
                k[i, i] += g
                k[j, j] += g
                k[i, j] -= g
                k[j, i] -= g

            def away(i, g, to):
                k[i, i] += g
                q[i] += g * to

            flange = self.names.index("tool flange")
            away(flange, self.to_air("tool flange", t[flange] - around[flange], ROOM + t[flange]), around[flange])
            for i, (s, on, joint, metal) in enumerate(SECTIONS):
                j, m, air, skin, blown = self.names.index(joint), self.names.index(metal), n + 2 * i, n + 2 * i + 1, s in self.fans
                spec, room = self.joints[j]["spec"], around[m]
                body, rises = (math.pi * spec["body_d"] * spec["body_len"] + math.pi / 4 * spec["body_d"] ** 2) * 1e-6, lambda rise: a["still"] * rising(rise)
                if blown:           # part of the jet is air from the room; all that it takes up ends in the section's air
                    g = a["fan"] * body
                    k[j, j] += g
                    k[j, air] -= g * (1 - a["fresh"])
                    k[air, j] -= g
                    k[air, air] += g * (1 - a["fresh"])
                else:
                    between(j, air, rises(t[j] - t[air]) * body)
                between(j, skin, shining(0.75, ROOM + (t[j] + t[skin]) / 2) * self.seen[joint][0])
                to_skin, to_room, to_parts = self.seen[metal]
                under = to_skin / (to_skin + to_room)
                stirred = 0.6 * a["fan"] if blown else rises(t[m] - t[air])
                between(m, air, max(stirred, rises(t[m] - t[air])) * (to_skin + a["pockets"] * to_parts * under))
                between(m, skin, shining(a["shine"], ROOM + (t[m] + t[skin]) / 2) * to_skin)
                away(m, film(t[m] - room, a["shine"], ROOM + t[m]) * (to_room + a["pockets"] * to_parts * (1 - under)), room)
                wall = self.seen[f"skin on {on}"]
                between(air, skin, max(0.5 * a["fan"] if blown else 0.0, rises(t[air] - t[skin])) * wall)
                away(skin, wall / (1 / film(t[skin] - room, DARK, ROOM + t[skin]) + 1 / COVER_WALL), room)
                away(air, a["slots"] + (a["back"] if s == "base" else 0.0) + (1.15 * 1007 * a["flow"] if blown else 0.0), room)
            new = np.linalg.solve(k, q)
            if np.abs(new - t).max() < 0.01:
                break
            t = 0.5 * t + 0.5 * new
        self.left_over = float(k.sum(axis=0) @ new - q.sum())           # W made and not given to the room: nought, or the sum is wrong
        out = dict(zip(self.names, new)) | {f"air, {s}": new[n + 2 * i] for i, (s, *_) in enumerate(SECTIONS)} | {f"skin, {s}": new[n + 2 * i + 1] for i, (s, *_) in enumerate(SECTIONS)}
        for s, (name, face, short, usual, high) in BOARDS.items():
            out[f"{name}, {s}"] = ROOM + self.board((high if most else usual), face, short, s, out, a["wires"])
            out[f"light piece, {s}"] = ROOM + self.board(LIGHT[2], LIGHT[0], LIGHT[1], s, out, 0.0)
        return out

    def board(self, watts, face, short, s, around, wires):
        """How far above the room a board in this section's air gets. Both faces give to the air; one shines at the skin, the other at what is behind it, taken as warm as the air."""
        air, skin, rise = around[f"air, {s}"], around[f"skin, {s}"], 40.0
        for _ in range(200):
            blown = 0.5 * self.a["fan"] if s in self.fans else 0.0
            taken = max(rising(rise - air, short) * self.a["still"], blown) * 2 * face + wires + shining(0.5, ROOM + (rise + air) / 2) * face
            shone = shining(DARK, ROOM + (rise + skin) / 2) * face
            rise = 0.5 * rise + 0.5 * (watts * self.a["watts"] + taken * air + shone * skin) / (taken + shone)
        return rise


def spread(seen, held, extra, plate, most, fans):
    """What is expected, and how far it may be off upwards and downwards: each assumption by itself at its unkind and its kind value, the differences added as squares."""
    def one(**changed):
        arm = Skinned(seen, 0, fans, **changed)
        return arm.settled(arm.made(held, extra), plate, most)
    middle, off = one(), []
    for w in (2, 1):
        far = [one(**{k: v[w]}) for k, v in ASSUMED.items()]
        off.append({n: math.sqrt(sum(max((f[n] - middle[n]) * (1 if w == 2 else -1), 0.0) ** 2 for f in far)) for n in middle})
    return middle, *off


def jobs():
    hold, _ = torques(np.zeros(6), 2.0)
    grip, _ = torques(np.zeros(6), 2.0, gripped=True)
    work, _ = torques(dynamics.work_pose(), 0.45)
    carry, _ = torques(dynamics.work_pose(), 2.0)
    return {"holding 2 kg stretched, for good": (hold, {"forearm": CONVERTER[0]}, False),
            "holding 2 kg in the gripper stretched, for good": (grip, {"forearm": CONVERTER[0]}, False),
            "holding 2 kg in the working pose": (carry, {"forearm": CONVERTER[0]}, False),
            "printing over a 100 degree plate": (work, {"forearm": CONVERTER[1], "tool flange": "printhead"}, True)}


def figures(results, arm, heat, plate):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = REPO / "out"
    out.mkdir(exist_ok=True)
    red, blue, grey = "#c0392b", "#2c6fbb", "#8a929c"

    def dress(ax, title):
        ax.set_title(title, loc="left", fontsize=12, color="#333")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color("#999")
        ax.tick_params(labelsize=9, colors="#555")

    names = [j["name"] for j in arm.joints]
    fig, axes = plt.subplots(1, len(results), figsize=(13, 4.4), sharey=True)
    for ax, (job, sets) in zip(axes, results.items()):
        for y, n in enumerate(reversed(names)):
            exp, kind, unkind = (sets[w][0][n] - sets[w][2][n] for w in range(3))
            ax.barh(y, exp, color=blue, height=0.5, zorder=2)
            ax.plot([kind, unkind], [y, y], color="#1b3f6b", lw=1.6, zorder=3)
            for x in (kind, unkind):
                ax.plot([x, x], [y - 0.14, y + 0.14], color="#1b3f6b", lw=1.6, zorder=3)
            ax.text(1.5, y, f"{exp:.0f}", va="center", fontsize=9.5, color="white", zorder=4)
        ax.axvline(ALLOWED, color=red, lw=1.2, ls="--", zorder=1)
        ax.text(ALLOWED - 1, len(names) - 0.42, "the maker's\nlimit, 60", color=red, fontsize=9, ha="right", va="top")
        ax.set_yticks(range(len(names)), list(reversed(names)))
        ax.set_xlim(0, 90)
        ax.set_xlabel("housing warmer than the air round it, degrees", fontsize=9.5)
        dress(ax, job[0].upper() + job[1:])
        ax.title.set_fontsize(10.5)
    fig.suptitle("How warm each joint's housing gets, no skin, no fan. Bar: as expected. Whiskers: every assumption kind, and every one unkind",
                 x=0.012, ha="left", fontsize=12, color="#333")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(out / "heat-joints.png", dpi=110)

    times, rows = arm.warming(heat, plate, 240)
    fig, ax = plt.subplots(figsize=(11, 4.6))
    for n, colour, shift in (("J5", "#444", 0.0), ("forearm", "#7fb3d5", 0.0), ("J2", red, 1.2), ("upper arm", blue, -1.2)):
        ax.plot(times, rows[:, arm.names.index(n)], color=colour, lw=2.0, label=n)
        ax.text(times[-1] + 2, rows[-1, arm.names.index(n)] + shift, n, color=colour, fontsize=9.5, va="center")
    ax.axvline(92, color=grey, lw=0.9, ls=":")
    ax.text(93, 1.0, "the boat is done,\n92 minutes", fontsize=9, color="#555")
    ax.set_xlim(0, 240)
    ax.set_xlabel("minutes after switching on", fontsize=10)
    ax.set_ylabel("warmer than the room, degrees", fontsize=10)
    dress(ax, "Warming up while printing over a 100 degree plate, as expected")
    fig.tight_layout(rect=(0, 0, 0.9, 1))
    fig.savefig(out / "heat-warming.png", dpi=110)
    return times, rows


def main() -> int:
    arms = [Arm(w) for w in range(3)]
    skin = arms[0].skin
    print("The metal between the joints: its outside, its weight, and what it gives to the air when 20 degrees warmer (as expected):")
    for name, (area, weight) in skin.items():
        print(f"  {name:<18}{area * 1e4:6.0f} cm2 {weight:6.2f} kg {arms[0].to_air(name, 20.0, ROOM + 20.0):5.2f} W/K")
    print("A joint's own housing to the air, 20 degrees warmer: " + ", ".join(
        f"{n} {arms[0].to_air(n, 20.0, ROOM + 20.0):.2f} W/K" for n in ("J2", "J5")))
    print(f"Into the metal that holds its ring: J2 {arms[0].links[arms[0].names.index('shoulder bracket'), 1]:.1f} W/K, J5 {arms[0].links[arms[0].names.index('wrist bracket 1'), 4]:.1f} W/K")

    results = {}
    for job, (held, extra, plate) in jobs().items():
        print(f"\n{job[0].upper() + job[1:]}:")
        sets = []
        for arm in arms:
            heat = arm.made(held, extra)
            rise, out = arm.settled(heat, plate)
            sets.append((rise, heat, dict(zip(arm.names, arm.air(plate)))))
        results[job] = sets
        print(f"  {'':<18}{'makes':>8}{'holds':>9}   warmer than the room: {'expected':>9}{'kind':>7}{'unkind':>8}   {'housing over its air (limit 60)':>34}")
        for i, n in enumerate(arms[0].names):
            e, k, u = (s[0][n] for s in sets)
            over = "" if i >= 6 else f"{e - sets[0][2][n]:14.0f}{k - sets[1][2][n]:7.0f}{u - sets[2][2][n]:8.0f}" + ("   OVER" if u - sets[2][2][n] > ALLOWED else "")
            held_text = f"{held[i]:5.1f} N·m" if i < 6 else ""
            print(f"  {n:<18}{sets[0][1][n if False else i]:6.1f} W{held_text:>9}{'':>24}{e:9.0f}{k:7.0f}{u:8.0f}   {over}")
        total = [s[1].sum() for s in sets]
        print(f"  all together {total[0]:.0f} W (kind {total[1]:.0f}, unkind {total[2]:.0f})")

    job = "holding 2 kg stretched, for good"
    held, extra, plate = jobs()[job]
    print(f"\nWhat would change it ({job}, no skin; J2's housing over the room, expected / every assumption unkind):")
    for label, kw in (("no skin, bare metal", {}), ("the metal anodised black", dict(anodised=True)),
                      ("the joint on a paste or pad instead of dry metal (contact x 3)", None)):
        row = []
        for w in (0, 2):
            arm = Arm(w, **kw) if kw is not None else Arm(w, contact=ASSUMED["contact"][w] * 3)
            row.append(arm.settled(arm.made(held, extra), plate)[0])
        print(f"  {label:<64} J2 {row[0]['J2']:3.0f} / {row[1]['J2']:3.0f}    shoulder bracket {row[0]['shoulder bracket']:3.0f} / {row[1]['shoulder bracket']:3.0f}")
    row = []
    for w in (0, 2):
        arm = Arm(w, brake=0.0)
        row.append(arm.settled(arm.made(np.zeros(6), extra), plate)[0])
    print(f"  {'the brakes hold the pose, the motors rest':<64} J2 {row[0]['J2']:3.0f} / {row[1]['J2']:3.0f}    shoulder bracket {row[0]['shoulder bracket']:3.0f} / {row[1]['shoulder bracket']:3.0f}")
    for w, label in ((0, "as expected"), (2, "every assumption unkind")):
        arm = Arm(w)
        times, rows = arm.warming(arm.made(held, extra), plate, 600)
        r = rows[:, 1]
        print(f"  from cold, {label}: J2 is {r[np.searchsorted(times, 15)]:.0f} degrees warmer after 15 minutes, {r[np.searchsorted(times, 60)]:.0f} after an hour"
              + (f", and passes {ALLOWED:.0f} after {times[np.argmax(r > ALLOWED)]:.0f} minutes" if r.max() > ALLOWED else f", and never passes {ALLOWED:.0f}"))
    arm = arms[0]
    rise, out = arm.settled(arm.made(held, extra), plate)
    i = arm.names.index("J2")
    made = arm.made(held, extra)[i]
    print(f"  where J2's {made:.0f} W go: " + ", ".join(f"{100 * arm.links[i, k] * (rise['J2'] - rise[n]) / made:.0f} % into the {n}" for k, n in enumerate(arm.names) if arm.links[i, k])
          + f", {100 * out['J2'] * rise['J2'] / made:.0f} % from its own housing")

    arm = arms[0]
    job = "printing over a 100 degree plate"
    held, extra, plate = jobs()[job]
    times, rows = figures(results, arm, arm.made(held, extra), plate)
    print(f"\n{job[0].upper() + job[1:]}, warming up (as expected):")
    for n in ("J2", "upper arm", "forearm", "J5"):
        r = rows[:, arm.names.index(n)]
        print(f"  {n:<12} {r[np.searchsorted(times, 30)]:4.1f} after 30 min, {r[np.searchsorted(times, 92)]:4.1f} after 92 min, {r[-1]:4.1f} after 4 hours"
              + (f"; the bar grows {r[np.searchsorted(times, 92)] * ALUMINIUM['grows'] * LONG[n]:.3f} mm in the print's 92 minutes" if n in LONG else ""))

    seen = looks()
    print("\nWhat looks at what, cm2 (at the skin / at the room / at other parts); a skin: what looks outwards")
    for n, v in seen.items():
        print(f"  {n:<18}" + (" / ".join(f"{x * 1e4:4.0f}" for x in v) if isinstance(v, tuple) else f"{v * 1e4:4.0f}"))
    boards = [f"{BOARDS[s][0]}, {s}" for s in BOARDS] + [f"light piece, {s}" for s in BOARDS]
    show = [j["name"] for j in arms[0].joints] + ["upper arm", "forearm"] + [f"air, {s}" for s, *_ in SECTIONS] + boards
    sets = (("no fan", ()), ("shoulder only", ("shoulder",)), ("as fitted", FITTED), ("and in the base", ("base",) + FITTED))
    for job, (held, extra, plate) in jobs().items():
        most = "for good" in job
        print(f"\nUnder the skin: {job}, boards {'at their most' if most else 'in ordinary work'}. Joints, metal and air over the room, boards in degrees C; in brackets how far off upwards and downwards")
        print(f"  {'':<26}" + "".join(f"{label:>30}" for label, _ in sets))
        rows = [spread(seen, held, extra, plate, most, fans) for _, fans in sets]
        for n in show:
            print(f"  {n:<26}" + "".join(f"{f'{e[n]:.0f} (+{up[n]:.0f} -{down[n]:.0f})':>30}" for e, up, down in rows))
        arm = Skinned(seen)
        arm.settled(arm.made(held, extra), plate, most)
        print(f"  heat that got lost in the sum: {arm.left_over:.2f} W")
    print("\nThe brakes hold the pose stretched, the motors rest: " + ", ".join(f"{n} {v:.0f}" for n, v in Skinned(seen, brake=0.0).settled(Skinned(seen, brake=0.0).made(np.zeros(6), {}), False, True).items() if n in ["J2", *boards[:4]]))
    print(f"The control board, beside the base's skin, in the room: {ROOM + 3.0 / (film(17.0, DARK, 35.0) * 2 * .075 * .120):.0f} C in ordinary work")
    return 0


if __name__ == "__main__":
    sys.exit(main())
