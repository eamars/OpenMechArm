"""A whole 3DBenchy printed in curved layers: the path, whether the arm can follow it, and what it asks of the joints.

    python sim/apps/benchy.py <3DBenchy.stl>              the checks and the numbers (about three minutes)
    python sim/apps/benchy.py <3DBenchy.stl> <out.npz>    the same, and the path saved for sim/cameras.py
    python sim/apps/benchy.py <3DBenchy.stl> --waves=0.5  the same boat with waves half as high; --waves=0 is flat layers

The boat stands in the middle of the hot plate of printer.toml. Its layers are flat for the first 2 mm and then bend into a
wave, 3 mm from crest to trough along the boat and 2 mm across it; the nozzle stays square to the layer, so it leans up to 24
degrees. Each layer is cut where the boat's skin crosses it: one wall, every loop, no infill, the loops taken in the order they
are found, a 1 mm hop between them. Nothing here is tuned: it is a plain path to see the arm on, not a slicer.

What is worked out, with the simulator's model of the arm and the hotend of printer.toml:
  1. Reach: every point inside the joint limits, on the posture of printer.py, with nothing touching.
  2. Time: the path is run as fast as the joints allow. No joint turns faster than it may (motion.allowed_speeds) or speeds up
     harder than the sizing assumes (sizing.ACCEL_DEG_S2), and the nozzle never goes faster than the printing speed. The same
     with more acceleration, at all six joints and at the three wrist joints alone.
  3. Load: each joint's holding torque along the path against its rated torque, the torque of that motion against its peak,
     and the tilting moment on each output bearing against its limit.
  4. Lost motion: how far the nozzle moves if a joint gives by its backlash, which joints gravity keeps loaded one way, and
     how often each joint turns back.
  5. Sag: how far the nozzle sags under the arm's own weight, through the gears (which a joint's output encoder sees) and
     through bearings and parts (which nothing sees), and how much each changes over the boat.
  6. Give: how far a push moves the nozzle, the slowest vibrations, and what speeding up leaves behind.
  7. All of it added up, for a position loop closed on the output encoders and for one closed on the motors' (EYOU ships
     the second; the first is a setting, object 0x221A = 2).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "arm"), str(REPO / "sim"), str(REPO / "sim" / "apps"), str(REPO / "CAD")]

import dynamics  # noqa: E402
import kinematics  # noqa: E402
from looked import until  # noqa: E402
import model as arm_model  # noqa: E402
import motion  # noqa: E402
import printer  # noqa: E402
import sizing  # noqa: E402

LAYER = 0.2                 # mm
FLAT, BENT = 2.0, 8.0       # layers are flat up to FLAT mm and fully bent from BENT mm
WAVES = ((1.5, 30.0, 0), (1.0, 20.0, 1))        # height of each wave above and below the flat layer, its length, the axis it runs along
HOP = 1.0                   # the nozzle lifts this far between loops
SHORTEST = 3.0              # loops shorter than this are left out
BACKLASH = 20.0             # arc seconds, EYOU's figure for all three joint models (manual, tables 1-3 and 1-6)
ENCODER = 360 * 3600 / 2**19        # arc seconds in one count of the 19-bit encoder on each output


def boat(path):
    """The STL's triangles (n x 3 x 3), the boat standing on z = 0 with its middle over x = y = 0."""
    raw = Path(path).read_bytes()
    n = int(np.frombuffer(raw, "<u4", 1, 80)[0])
    t = np.frombuffer(raw, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), n, 84)["v"].astype(float)
    lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
    return t - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]


def wave(xy):
    """Height of the bent layer above the flat one at (x, y), and its slope there."""
    f, s = np.zeros(len(xy)), np.zeros((len(xy), 2))
    for a, long, k in WAVES:
        w = 2 * math.pi / long
        f += a * np.sin(w * xy[:, k])
        s[:, k] += a * w * np.cos(w * xy[:, k])
    return f, s


def bend(t):
    """How far the layer at height t is bent: 0 flat, 1 fully."""
    u = np.clip((np.asarray(t, float) - FLAT) / (BENT - FLAT), 0.0, 1.0)
    return u * u * (3 - 2 * u)


def layer_of(points):
    """The layer height t on whose bent layer each point lies: t + bend(t) * wave = z."""
    f, _ = wave(points[:, :2])
    t = points[:, 2].copy()
    for _ in until("each point has found its layer", 200):
        before, t = t, points[:, 2] - bend(t) * f
        if np.abs(t - before).max(initial=0.0) < 1e-6:
            return t


def loops_at(tri, t, level):
    """The closed loops where the triangles (their corners' layer heights in t) cross one level: [n x 2 arrays of x, y]."""
    ends = {}
    for i in np.nonzero((t.min(1) < level) & (t.max(1) > level))[0]:
        p, h = tri[i], t[i]
        cut = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (h[a] < level) != (h[b] < level):
                w = (level - h[a]) / (h[b] - h[a])
                cut.append(tuple(np.round(p[a, :2] + w * (p[b, :2] - p[a, :2]), 4)))
        if len(cut) == 2 and cut[0] != cut[1]:
            ends.setdefault(cut[0], []).append(cut[1])
            ends.setdefault(cut[1], []).append(cut[0])
    loops, used = [], set()
    for start in ends:
        if start in used:
            continue
        loop, here, before = [start], start, None
        used.add(start)
        while True:
            onward = [p for p in ends[here] if p != before and (p not in used or p == start)]
            if not onward:
                break
            before, here = here, onward[0]
            if here == start:
                loops.append(np.array(loop + [start]))
                break
            used.add(here)
            loop.append(here)
    return loops


def spaced(line, step):
    """Points `step` apart along a line of points (n x k); what the further columns hold is carried along."""
    d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line[:, :3], axis=0), axis=1))])
    if d[-1] < step:
        return line[[0, -1]]
    s = np.linspace(0.0, d[-1], int(math.ceil(d[-1] / step)) + 1)
    return np.column_stack([np.interp(s, d, line[:, k]) for k in range(line.shape[1])])


def path(stl):
    """The whole print, a row for each point: the nozzle's tip (x, y, z in mm, the boat's middle over x = y = 0, the plate at
    z = 0), the layer's slope there (in x and in y), the layer's number, and 1 where plastic is laid, 0 on a hop."""
    tri = boat(stl)
    t = layer_of(tri.reshape(-1, 3)).reshape(-1, 3)
    step = printer.PRINT["speed"] * motion.DT
    rows, here = [], np.zeros(2)
    for k in range(int(tri[:, :, 2].max() / LAYER)):
        top = (k + 1) * LAYER
        loops = [lp for lp in loops_at(tri, t, top - LAYER / 2) if np.linalg.norm(np.diff(lp, axis=0), axis=1).sum() >= SHORTEST]
        while loops:
            i = min(range(len(loops)), key=lambda j: np.linalg.norm(loops[j][0] - here))
            xy = loops.pop(i)
            xy = spaced(np.column_stack([xy, np.zeros(len(xy))]), step)[:, :2]
            f, s = wave(xy)
            line = np.column_stack([xy, top + bend(top) * f, s * bend(top), np.full(len(xy), k), np.ones(len(xy))])
            if rows:
                a, b = rows[-1][-1].copy(), line[0].copy()
                a[2] += HOP
                b[2] += HOP
                hop = spaced(np.array([a, b]), step)        # the nozzle's lean goes over evenly on the way
                hop[:, 5], hop[:, 6] = k, 0
                rows.append(hop)
            rows.append(line)
            here = xy[-1]
    return np.concatenate(rows)


def nozzle(row):
    """The nozzle's pose for one row of the path: square to the layer, but never leaning more than print.lean."""
    lean = min(math.degrees(math.atan(math.hypot(row[3], row[4]))), printer.PRINT["lean"])
    return printer.nozzle_pose(row[:3], lean, math.degrees(math.atan2(row[4], row[3])))


def timed(q, fastest, hardest):
    """Seconds for each step of a joint path, as short as these allow: the nozzle's printing speed (one step in motion.DT),
    each joint's speed (rad/s), and each joint's acceleration (rad/s2). Half of the acceleration is kept for speeding up and
    slowing down along the path and half for going round its bends, so that the two together stay inside it."""
    hardest = hardest / 2
    dq = np.abs(np.diff(q, axis=0))
    bend_ = np.abs(np.diff(q, n=2, axis=0))
    with np.errstate(divide="ignore"):
        rate = np.minimum(1 / motion.DT, (fastest / np.maximum(dq, 1e-12)).min(1))             # steps a second
        round_ = np.sqrt((hardest / np.maximum(bend_, 1e-12)).min(1))
        gain = 2 * (hardest / np.maximum(dq, 1e-12)).min(1)                 # how much rate squared may change in one step
    rate[1:] = np.minimum(rate[1:], round_)
    rate[:-1] = np.minimum(rate[:-1], round_)
    sq = rate**2
    sq[0] = sq[-1] = min(sq[0], 1.0)
    for k in range(1, len(sq)):
        sq[k] = min(sq[k], sq[k - 1] + gain[k])
    for k in range(len(sq) - 2, -1, -1):
        sq[k] = min(sq[k], sq[k + 1] + gain[k])
    return 1 / np.sqrt(sq)


def sag(m, d, items, tip):
    """How far the arm's own weight moves the nozzle, by kind of spring (gear, bearing, parts): mm in x, y, z."""
    out = {"gear": np.zeros(3), "bearing": np.zeros(3), "parts": np.zeros(3)}
    heavy = []
    for b in range(1, m.nbody):
        link = b
        while link > 6:                 # the tool's body hangs on one of the six links; the hot plate on none
            link = m.body_parentid[link]
        if link and m.body_mass[b] > 0:
            heavy.append((link, d.xipos[b], np.array([0, 0, -9.81 * m.body_mass[b]])))
    for _, kind, body, p, c in items:
        load = np.zeros(6)
        for link, at, w in heavy:
            if link >= body:            # everything from this spring outward hangs on it
                load[:3] += w
                load[3:] += np.cross(at - p, w)
        out[kind] += 1000 * (dynamics.carry(tip - p) @ c @ load)[:3]
    return out


def weighed_model():
    """The arm with the hotend and the plate, for working out loads: gravity on, the rotors left out as in dynamics.loads."""
    xml = arm_model.build_xml(world=printer.world_xml(), fitted=printer.TOOL).replace('gravcomp="1"', 'gravcomp="0"')
    m = mujoco.MjModel.from_xml_string(xml)
    m.dof_armature[:] = 0.0
    m.dof_damping[:] = 0.0
    m.actuator_gainprm[:] = 0.0
    m.actuator_biasprm[:] = 0.0
    return m, mujoco.MjData(m)


def numbers(names, title, rows):
    print("     " + f"{title:<18}" + "".join(f"{n:>9}" for n in names))
    for label, values in rows:
        print("     " + f"{label:<18}" + "".join(f"{v:>9}" for v in values))


def main() -> int:
    global WAVES
    sys.stdout.reconfigure(encoding="utf-8")
    files = [a for a in sys.argv[1:] if not a.startswith("--")]
    options = dict(a[2:].split("=") for a in sys.argv[1:] if a.startswith("--"))
    if not files or set(options) - {"waves"}:
        print(__doc__)
        return 2
    WAVES = tuple((high * float(options.get("waves", 1)), long, axis) for high, long, axis in WAVES)
    arm = kinematics.load().with_tool(printer.tool_pose())
    m, d = arm_model.load_model(world=printer.world_xml(), fitted=printer.TOOL)
    rows = path(files[0])
    rows[:, :3] += [*printer.PLATE["centre"], printer.PLATE["top_z"]]
    laid = rows[1:, 6] > 0
    long = np.linalg.norm(np.diff(rows[:, :3], axis=0), axis=1)
    lean = np.degrees(np.arctan(np.hypot(rows[:, 3], rows[:, 4])))
    print(f"The path: {int(rows[:, 5].max()) + 1} layers of {LAYER} mm, {len(rows)} points {printer.PRINT['speed'] * motion.DT:.1f} mm apart, "
          f"{long[laid].sum() / 1000:.1f} m of plastic and {long[~laid].sum() / 1000:.1f} m of hops. The nozzle leans up to {lean.max():.0f} degrees.")

    # 1. reach
    q = np.full((len(rows), 6), np.nan)
    for i, r in enumerate(rows):
        got = printer.joints_for(arm, nozzle(r))
        if got is not None:
            q[i] = got
    out = np.isnan(q[:, 0])
    touching = sum(not printer.clear(m, d, q[i]) for i in range(0, len(q), 25) if not out[i])
    print(f"\n1. Reach: {'every point' if not out.any() else f'{out.sum()} points NOT'} inside the joint limits; "
          f"of every 25th point, {touching} with something touching (the boat itself is not in the model).")
    if out.any():
        return 1
    numbers(arm.names, "joint", [("from, deg", [f"{v:.0f}" for v in np.degrees(q.min(0))]), ("to, deg", [f"{v:.0f}" for v in np.degrees(q.max(0))])])

    # 2. time
    fastest, hardest = np.radians(motion.allowed_speeds()), math.radians(sizing.ACCEL_DEG_S2)
    dt = timed(q, fastest, hardest)
    speed = long / dt
    flat = rows[1:, 5] * LAYER < FLAT
    full = rows[1:, 5] * LAYER >= BENT
    print(f"\n2. Time, no joint faster than it may ({', '.join(f'{v:.0f}' for v in np.degrees(fastest))} deg/s) or speeding up harder than {sizing.ACCEL_DEG_S2:.0f} deg/s2:")
    print(f"     the whole boat {dt.sum() / 60:.0f} minutes, against {len(rows) * motion.DT / 60:.0f} at an even {printer.PRINT['speed']:.0f} mm/s. "
          f"The nozzle's speed while laying plastic: {long[laid].sum() / dt[laid].sum():.0f} mm/s on average,")
    print(f"     {long[laid & flat].sum() / dt[laid & flat].sum():.0f} mm/s in the flat layers and {long[laid & full].sum() / dt[laid & full].sum():.0f} mm/s in the fully bent ones; "
          f"{100 * dt[speed > 0.95 * printer.PRINT['speed']].sum() / dt.sum():.0f} % of the time at full speed.")
    for label, factors in (("all six joints at twice the acceleration", [2] * 6), ("all six at four times", [4] * 6),
                           ("the three wrist joints alone at twice", [1, 1, 1, 2, 2, 2]), ("the wrist joints alone at four times", [1, 1, 1, 4, 4, 4])):
        other = timed(q, fastest, hardest * np.array(factors, float))
        print(f"     {label}: {other.sum() / 60:.0f} minutes, {long[laid].sum() / other[laid].sum():.0f} mm/s on average.")
    qd = np.zeros_like(q)
    qd[1:-1] = (np.diff(q, axis=0)[1:] / dt[1:, None] + np.diff(q, axis=0)[:-1] / dt[:-1, None]) / 2
    step_speed = np.diff(q, axis=0) / dt[:, None]
    qdd = np.zeros_like(q)
    qdd[1:-1] = (step_speed[1:] - step_speed[:-1]) / ((dt[1:] + dt[:-1]) / 2)[:, None]
    numbers(arm.names, "joint", [("fastest, deg/s", [f"{v:.0f}" for v in np.degrees(np.abs(step_speed).max(0))]),
                                 ("hardest, deg/s2", [f"{v:.0f}" for v in np.degrees(np.abs(qdd).max(0))])])

    # 3. load
    joints = dynamics.loaded_model(payload=False)[2]
    w, wd = weighed_model()
    picks = range(0, len(q), 10)
    hold, move, tilt = [], [], []
    for i in picks:
        dynamics.pose(w, wd, q[i])
        hold.append([dynamics.joint_wrench(w, wd, j, joints[j])[0] for j in range(6)])
        dynamics.pose(w, wd, q[i], qd[i], qdd[i])
        both = [dynamics.joint_wrench(w, wd, j, joints[j]) for j in range(6)]
        move.append([b[0] for b in both])
        tilt.append([b[1] for b in both])
    hold, move, tilt = np.abs(hold), np.abs(move), np.array(tilt)
    spec = [j["spec"] for j in joints]
    rated, peak, bearing = (np.array([s[k] for s in spec]) for k in ("rated_torque", "peak_torque", "bending_moment"))
    print(f"\n3. Load along the path, hotend {printer.HOTEND['mass']} kg:")
    numbers(arm.names, "joint", [("holding, N·m", [f"{v:.1f}" for v in hold.max(0)]), ("of rated", [f"{100 * v:.0f} %" for v in hold.max(0) / rated]),
                                 ("moving, N·m", [f"{v:.1f}" for v in move.max(0)]), ("of peak", [f"{100 * v:.0f} %" for v in move.max(0) / peak]),
                                 ("tilt, N·m", [f"{v:.1f}" for v in tilt.max(0)]), ("bearing's limit", [f"x{v:.0f}" for v in bearing / tilt.max(0)])])

    # 4. lost motion
    lever = np.zeros((len(picks), 6))
    for row, i in enumerate(picks):
        tip = arm.fk(q[i])[:3, 3]
        d.qpos[:6] = q[i]
        mujoco.mj_kinematics(m, d)
        for j in range(6):
            lever[row, j] = np.linalg.norm(np.cross(d.xaxis[j], tip - d.xanchor[j] * 1000))
    arc = math.radians(1 / 3600)
    loose = lever * BACKLASH * arc
    pressed = (hold > 0.03 * rated).mean(0)
    turns = [int((np.diff(np.sign(qd[np.abs(qd[:, j]) > math.radians(0.5), j])) != 0).sum()) for j in range(6)]
    free = pressed < 0.99
    lost_worst, lost_rule, count = loose.sum(1).max(), np.sqrt((loose**2).sum(1)).max(), (lever * ENCODER * arc).sum(1).max()
    print(f"\n4. Lost motion at the nozzle, if a joint gives by its backlash of {BACKLASH:.0f} arc seconds:")
    numbers(arm.names, "joint", [("lever, mm", [f"{v:.0f}" for v in lever.max(0)]), ("nozzle moves, mm", [f"{v:.3f}" for v in loose.max(0)]),
                                 ("loaded one way", [f"{100 * v:.0f} %" for v in pressed]), ("turns back", turns)])
    print(f"     All six at once, worst: {lost_worst:.3f} mm; if they fall independently: {lost_rule:.3f} mm.")
    print("     'Loaded one way' is the share of the path on which gravity alone loads the joint past 3 % of its rated torque, the load")
    print("     between which EYOU measures backlash. EYOU calls it a loss by friction inside the gear, so a load may not take it away.")
    print(f"     If it does, only {', '.join(nm for nm, fr in zip(arm.names, free) if fr)} are left: {loose[:, free].sum(1).max():.3f} mm. A joint on the bench settles it.")
    print(f"     One count of an output encoder ({ENCODER:.1f} arc seconds), all six at once: {count:.3f} mm. An encoder that is off by 10 arc")
    print(f"     seconds at a big joint moves the nozzle {lever[:, :3].max() * 10 * arc:.3f} mm; EYOU gives no figure for that.")

    # 5. sag
    items0 = dynamics.springs(joints)
    sags = []
    for i in list(picks)[::40]:
        s = sag(w, wd, dynamics.placed(w, wd, q[i], items0), arm.fk(q[i])[:3, 3] / 1000)
        sags.append(np.concatenate([s["gear"], s["bearing"] + s["parts"]]))
    sags = np.array(sags)
    seen, unseen = np.ptp(sags[:, 2]), math.hypot(np.ptp(sags[:, 5]), max(np.ptp(sags[:, 3]), np.ptp(sags[:, 4])))
    print("\n5. Sag of the nozzle under the arm's own weight, mm (down is negative):")
    print(f"     through the gears, which an output encoder sees:   z {sags[:, 2].min():.3f} to {sags[:, 2].max():.3f}; over the boat it changes by {seen:.3f}")
    print(f"     through bearings and parts, which nothing sees:    z {sags[:, 5].min():.3f} to {sags[:, 5].max():.3f}, sideways up to {np.abs(sags[:, 3:5]).max():.3f}; "
          f"over the boat it changes by {np.ptp(sags[:, 5]):.3f} in height, {max(np.ptp(sags[:, 3]), np.ptp(sags[:, 4])):.3f} sideways")
    print("     What stays the same over the boat shifts the whole print; only the change matters to it.")

    # 6. give
    print("\n6. Give at the nozzle. A 10 N push moves it by (mm):")
    slowest = []
    for label, i in (("first layer", 0), ("half way up", len(q) // 2), ("at the top", len(q) - 1)):
        items = dynamics.placed(w, wd, q[i], items0)
        tip = arm.fk(q[i])[:3, 3] / 1000
        soft = {"gear": np.zeros((3, 3)), "bearing": np.zeros((3, 3)), "parts": np.zeros((3, 3))}
        for _, kind, _, p, c in items:
            soft[kind] += (dynamics.carry(tip - p) @ c @ dynamics.carry(tip - p).T)[:3, :3]
        both = sum(soft.values())
        f = dynamics.frequencies(w, wd, items)
        slowest.append(f[0])
        x, y, z = 1e4 * np.diag(both)
        print(f"     {label:<12} x {x:.2f}  y {y:.2f}  z {z:.2f}, of it the gears {100 * np.trace(soft['gear']) / np.trace(both):.0f} %; "
              f"the softest way of all {1e-3 / np.linalg.eigvalsh(both).max():.0f} N/mm; slowest vibrations {f[0]:.0f} and {f[1]:.0f} Hz")
    speeding = hardest * lever[:, :3].max() / 1000
    ringing = 1000 * speeding / (2 * math.pi * min(slowest)) ** 2
    print(f"     Speeding up: {sizing.ACCEL_DEG_S2:.0f} deg/s2 at a big joint is {speeding:.1f} m/s2 at the nozzle. An arm that rings at {min(slowest):.0f} Hz gives "
          f"{ringing:.3f} mm under that.")

    # 7. added up
    print("\n7. Added up: the errors that change within one print, mm at the nozzle. 'As a rule' takes them as independent.")
    for label, sagging, more in (("position loop on the output encoders (a setting)", unseen, f"encoder grain {count:.3f}, and the encoders' own error"),
                                 ("position loop on the motors' encoders (as shipped)", math.hypot(seen + np.ptp(sags[:, 5]), max(np.ptp(sags[:, 3]), np.ptp(sags[:, 4]))),
                                  "and the gears' own turning error")):
        grain = count if "output" in label else 0.0
        rule = math.sqrt(sagging**2 + lost_rule**2 + grain**2 + ringing**2)
        print(f"     {label + ':':<52} as a rule {rule:.2f}, at the worst {sagging + lost_worst + grain + ringing:.2f}"
              f"   (sag {sagging:.3f}, lost motion {lost_rule:.3f} to {lost_worst:.3f}, speeding up {ringing:.3f}, {more})")
    if len(files) > 1:
        np.savez_compressed(files[1], rows=rows, q=q, dt=dt)
        print(f"\nSaved to {files[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
