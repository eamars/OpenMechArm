"""How warm the arm gets, and whether it needs a fan: the sums and figures of docs/017.

Run:  python sim/heat.py            prints the sums; writes docs/017/heat-joints.png and docs/017/heat-warming.png   (about a minute)

The arm as thirteen lumps, each at one temperature: the six joints and the seven groups of metal between them. Heat is made
in the joints, on the boards and at the hotend. It leaves three ways: from a joint into the metal that holds its ring, from
a joint through its bearing and gear into the metal on its output, and from every surface into the room's air, by the air
rising along it and by radiation. Solved for the temperatures at which what comes in equals what leaves.

Almost nothing here is measured. Each figure taken is in ASSUMED below with a kind and an unkind value beside it, and
every result is given for all three sets. What the makers give: the joints' rated torques, sizes and weights
(arm/joints.toml), and that a joint's housing may be 60 degrees warmer than the air around it (EYOU's sheets).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
for folder in ("sim", "arm", "CAD"):
    sys.path.insert(0, str(REPO / folder))

import dynamics  # noqa: E402

ROOM = 25.0                 # degrees C
ALLOWED = 60.0              # a joint's housing above the air around it (EYOU's sheets: "housing temperature rise")
SIGMA = 5.67e-8
ALUMINIUM = dict(heat=900.0, conducts=167.0, grows=23.6e-6)     # J/kg.K, W/m.K, per K: 6061
JOINT_HEAT = 600.0          # J/kg.K: a joint is steel, copper and aluminium mixed (assumed)

# what is taken, as (expected, kind, unkind)
ASSUMED = {
    "copper":   (1.0, 0.7, 2.0),          # times docs/010's winding loss at rated torque: 40, 40, 30 and 10 W
    "idle":     (5.0, 4.0, 7.0),          # W each joint's electronics take while enabled (docs/010 takes 5)
    "brake":    (0.5, 0.0, 1.0),          # times 8 W (big joints) and 3 W (wrist) to hold a brake open. Not given by EYOU
    "contact":  (2000.0, 4000.0, 1000.0), # W/m2.K where a joint's ring is screwed onto bare machined aluminium
    "through":  (1.0, 2.0, 0.4),          # times 0.5, 0.4 and 0.2 W/K from a joint's housing through bearing and gear to its output
    "open":     (0.70, 0.85, 0.55),       # share of a metal lump's outside that the room's air reaches
    "shine":    (0.10, 0.15, 0.05),       # how well bare machined aluminium radiates (1 = black). Anodised: about 0.85
    "plume":    (20.0, 10.0, 30.0),       # K: how much warmer the air is where the wrist works over a 100 degree plate
}
COPPER = [40.0, 40.0, 30.0, 10.0, 10.0, 10.0]
BRAKE = [8.0, 8.0, 8.0, 3.0, 3.0, 3.0]
THROUGH = [0.5, 0.5, 0.4, 0.2, 0.2, 0.2]
DARK = 0.85                 # the joints' black housings and the printed covers
COVER_WALL = 0.17 / 0.002   # W/m2.K through 2 mm of ABS
SIZE = 0.1                  # m: the height the rising air is reckoned over
FAN = 20.0                  # W/m2.K where a small fan blows over a joint's housing (assumed: 15 to 25 for a few m/s)

# the metal between the joints: (name, the drawn parts in it, the joint whose ring it holds, the joint whose output it sits on)
METAL = [("base", ("base plate", "base top", "base post 1", "base post 2", "base post 3", "base post 4"), "J1", None),
         ("shoulder bracket", ("shoulder bracket",), "J2", "J1"),
         ("upper arm", ("upper arm", "upper arm lid", "upper arm spacer", "upper arm key"), "J3", "J2"),
         ("forearm", ("forearm", "forearm end wall"), "J4", "J3"),
         ("wrist bracket 1", ("wrist bracket 1",), "J5", "J4"),
         ("wrist bracket 2", ("wrist bracket 2",), "J6", "J5"),
         ("tool flange", ("tool flange",), None, "J6")]
OVER_THE_PLATE = ("wrist bracket 1", "wrist bracket 2", "tool flange", "J5", "J6")
LONG = {"upper arm": 300.0, "forearm": 232.0}      # mm between the joints' axes, for how much a bar grows


def outsides():
    """Each metal lump's outside in m2 (the skin stretched round it, so pockets and holes do not count) and its weight in kg."""
    import tomllib
    from scipy.spatial import ConvexHull
    import mill
    import solids
    shapes = solids.parts()
    weights = {}
    for p in tomllib.loads((REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))["part"]:
        if "cover" not in p["name"]:
            weights[p["name"]] = p["mass"]
    out = {}
    for name, drawn, _, _ in METAL:
        if name == "base":      # the plate's top and edges; the posts and the top plate stand inside the four panels and count a third
            area = 0.3 * 0.3 - 0.124 ** 2 + 4 * 0.3 * 0.012 + sum(ConvexHull(mill.triangles(shapes[d]).reshape(-1, 3)).area for d in drawn[1:]) * 1e-6 / 3
        else:
            area = ConvexHull(np.concatenate([mill.triangles(shapes[d]).reshape(-1, 3) for d in drawn])).area * 1e-6
        out[name] = (area, sum(w for n, w in weights.items() if any(n == d or n.startswith(d + ",") for d in drawn)))
    return out


def torques(q, tool_kg):
    """What each joint holds, N.m, standing still in pose q with tool_kg at the payload's place."""
    import mujoco
    import model as arm_model
    import sizing
    arm, joints, _ = sizing.load(REPO / "arm" / "arm.toml", REPO / "arm" / "joints.toml")
    out = np.array(arm["payload"]["centre"]) - np.array(arm["tool_face"]["centre"])
    xml = arm_model.build_xml(f'<geom name="payload" type="sphere" size="0.03" pos="0 0 {out[0] / 1000}" mass="{tool_kg}"/>').replace('gravcomp="1"', 'gravcomp="0"')
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    dynamics.pose(m, d, q)
    return np.abs(d.qfrc_inverse.copy()), joints


def film(rise, shine, mean):
    """W/m2.K from a surface `rise` K warmer than its air: the air rising along it, and radiation."""
    return 1.42 * (max(rise, 0.5) / SIZE) ** 0.25 + 4.0 * shine * SIGMA * (mean + 273.15) ** 3


class Arm:
    def __init__(self, which=0, covers=True, anodised=False, fan=(), **changed):
        self.a = {k: v[which] for k, v in ASSUMED.items()} | changed
        self.covers, self.fan = covers, fan
        if anodised:
            self.a["shine"] = DARK
        self.skin = outsides()
        _, self.joints = torques(np.zeros(6), 0.0)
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
        if name in self.fan:
            return (FAN + 4.0 * DARK * SIGMA * (mean + 273.15) ** 3) * body
        inside = film(rise, DARK, mean) * body
        if not self.covers:
            return inside
        cover = 1.6 * body
        return 1.0 / (1.0 / inside + 1.0 / (COVER_WALL * cover) + 1.0 / (film(rise / 2, DARK, mean) * cover))

    def air(self, plate):
        return np.array([self.a["plume"] if plate and n in OVER_THE_PLATE else 0.0 for n in self.names])

    def made(self, held, extra):
        heat = np.zeros(len(self.names))
        for i, j in enumerate(self.joints):
            heat[i] = COPPER[i] * self.a["copper"] * (held[i] / j["spec"]["rated_torque"]) ** 2 + self.a["idle"] + BRAKE[i] * self.a["brake"]
        for name, watts in extra.items():
            heat[self.names.index(name)] += watts
        return heat

    def settled(self, heat, plate=False):
        """Each lump's temperature above the room once nothing changes any more."""
        air, rise = self.air(plate), np.full(len(self.names), 20.0)
        for _ in range(60):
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


def jobs():
    hold, _ = torques(np.zeros(6), 2.0)
    work, _ = torques(dynamics.work_pose(), 0.45)
    carry, _ = torques(dynamics.work_pose(), 2.0)
    boards = {"base": 8.0, "forearm": 2.0}                                  # supply board with its diode, and the boards' own needs (assumed)
    return {"holding 2 kg stretched, for good": (hold, boards, False),
            "holding 2 kg in the working pose": (carry, boards, False),
            "printing over a 100 degree plate": (work, boards | {"forearm": 6.0, "tool flange": 3.0}, True)}   # converter loss, heat up the hotend's mount (assumed)


def figures(results, arm, heat, plate):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = REPO / "docs" / "017"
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
    fig.suptitle("How warm each joint's housing gets, covers on, no fan. Bar: as expected. Whiskers: every assumption kind, and every one unkind",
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
        f"{n} {Arm(0, covers=c, fan=f).to_air(n, 20.0, ROOM + 20.0):.2f} W/K {label}" for n in ("J2", "J5")
        for label, c, f in (("under its cover", True, ()), ("bare", False, ()), ("with a fan", True, ("J2", "J5")))))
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
    print(f"\nWhat would change it ({job}; J2's housing over the room, expected / unkind):")
    for label, kw in (("as drawn: covers on, bare metal, no fan", {}), ("covers off", dict(covers=False)), ("the metal anodised black", dict(anodised=True)),
                      ("a fan on J2", dict(fan=("J2",))), ("a fan on J2 and the metal anodised", dict(fan=("J2",), anodised=True)),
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
    return 0


if __name__ == "__main__":
    sys.exit(main())
