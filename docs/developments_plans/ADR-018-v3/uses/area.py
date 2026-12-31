"""Which share of the places that a use asks for does this arm reach, and why does it miss the rest?

    python docs/developments_plans/ADR-018-v3/uses/area.py --out 200 600 --side -300 300 --up 0 400 --lean 0 90 --heading away

Places are drawn at random in the box. At each the gripper's fingertips have to be there, the fingers pointing the asked way; how the jaws are turned about the fingers does not matter (eight turns are tried).
A place counts as reached if one posture is inside all joint limits and nothing touches: the arm in its skin with gripper, camera and cables, its base, the computer behind it and the bench. Cameras, buttons
and the power box of our own bench are left out, as they can stand elsewhere. NOT looked at: whether the arm gets there from its last place, what the thing itself stands in the way (a drawer's front, a machine's door),
weights, and accuracy. By the project's own simulator; nothing is measured, as nothing is built. Turned round it was tried on 400 poses drawn inside the limits: all were found again.
"""
import argparse
import sys
from dataclasses import replace
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path[:0] = [str(REPO / p) for p in ("sim/apps", "sim", "CAD", "arm", "moves")]
import mujoco  # noqa: E402
import numpy as np  # noqa: E402
import bought  # noqa: E402
import kinematics  # noqa: E402
import model as arm_model  # noqa: E402

OURS = ("fixed camera", "front camera", "power box", "hold-to-run button", "emergency stop button")
WAYS = {"today, J2 -110 to +3": (-110, 3), "J2 back to -119": (-119, 3), "J2 back to -125": (-125, 3), "J2 back to -140": (-140, 3), "J2 back to -180": (-180, 3), "J2 forward to +30": (-110, 30)}
_k = {}


def kit(raised):
    if not _k:
        m, d = arm_model.load_model(fitted=(*bought.AS_DRAWN, "gripper"), skin="touched")
        name = lambda g: mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, g) or ""
        off = [g for g in range(m.ngeom) if m.geom_bodyid[g] == 0 and (name(g).startswith(OURS) or (raised and name(g) == "bench"))]
        m.geom_contype[off] = m.geom_conaffinity[off] = 0
        tip = bought.on_tool_face("gripper").copy()
        tip[:3, 3] = [0, 0, bought.from_tool_face("gripper, finger +", {"gripper"})]
        a = kinematics.load()
        lim = a.limits.copy()
        lim[1], lim[5] = np.radians([-180, 30]), [-np.pi, np.pi]
        free = np.tile([-np.pi, np.pi], (6, 1))
        _k.update(m=m, d=d, mine=m.body_rootid[m.geom_bodyid] == m.body("link1").id, limits=np.degrees(a.limits), arm=replace(a, limits=lim).with_tool(tip), loose=replace(a, limits=free).with_tool(tip))
    return _k


def touches(q, raised):
    k = _k
    m, d = k["m"], k["d"]
    d.qpos[:6] = q
    mujoco.mj_kinematics(m, d)
    mujoco.mj_collision(m, d)
    g = d.contact.geom[:d.ncon][d.contact.dist[:d.ncon] < 0]
    if (k["mine"][g[:, 0]] | k["mine"][g[:, 1]]).any():
        return True
    if raised:                                          # nothing of the arm lower than the surface of the work, by the box round each piece
        i = np.flatnonzero(k["mine"] & (m.geom_contype > 0))
        r = d.geom_xmat[i].reshape(-1, 3, 3)
        low = d.geom_xpos[i, 2] + np.einsum("ij,ij->i", r[:, 2], m.geom_aabb[i, :3]) - np.einsum("ij,ij->i", np.abs(r[:, 2]), m.geom_aabb[i, 3:])
        return low.min() * 1000 < -raised - 8.0
    return False


def why_not(k, target, p, out):
    loose = [np.degrees(q) for t in target for q in k["loose"].ik(t)]
    if loose:
        over = lambda q: np.maximum(np.maximum(k["limits"][:, 0] - q, q - k["limits"][:, 1]), 0.0)[:5]
        worst = min((over(q) for q in loose), key=lambda o: o.sum())
        return ("J2 beyond -180 or +30" if worst.argmax() == 1 else f"J{int(worst.argmax()) + 1}'s limit") if worst.max() > 0 else "it would touch itself, its base or the bench"
    wrist = p - out * (136.54 + 91.2)                   # J5's axis: the tool face is 91 mm further out, the fingertips 137 more
    return "too far" if np.linalg.norm(wrist - [0, 0, 191.0]) > 300 else "too near"


def work(job):
    seed, n, a = job
    k = kit(a.raised)
    rng, rows = np.random.default_rng(seed), []
    for _ in range(n):
        p = np.array([rng.uniform(*a.out), rng.uniform(*a.side), rng.uniform(*a.up) - a.raised])
        lean, away = np.radians(rng.uniform(*a.lean)), np.arctan2(p[1], p[0])
        head = {"away": away, "side": away + rng.choice([-1, 1]) * np.pi / 2, "any": rng.uniform(-np.pi, np.pi)}[a.heading]
        out = np.array([np.sin(lean) * np.cos(head), np.sin(lean) * np.sin(head), -np.cos(lean)])
        h = np.cross(out, [0.31, -0.52, 0.79])
        h /= np.linalg.norm(h)
        w = np.cross(out, h)
        target = [kinematics.pose(np.cos(r) * h + np.sin(r) * w, out, p) for r in np.radians(np.arange(0, 360, 45))]
        free, blocked = [], False
        for t in target:
            for q in k["arm"].ik(t):
                j2 = np.degrees(q[1])
                if any(abs(j2 - f) < 0.1 for f in free):
                    continue
                if touches(q, a.raised):
                    blocked |= -110 <= j2 <= 3
                else:
                    free.append(j2)
        got = [any(lo <= x <= hi for x in free) for lo, hi in WAYS.values()]
        rows.append((got, "" if got[0] else "J2's travel (back or front, see above)" if free else "it would touch itself, its base or the bench" if blocked else why_not(k, target, p, out)))
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    two = dict(nargs=2, type=float, metavar=("FROM", "TO"))
    ap.add_argument("--out", **two, required=True, help="mm in front of the base's axis; below 0 is behind it")
    ap.add_argument("--side", **two, required=True, help="mm to the left (+) and right (-)")
    ap.add_argument("--up", **two, required=True, help="mm of the fingertips above the surface the work stands on")
    ap.add_argument("--lean", **two, required=True, help="degrees: 0 the fingers point straight down, 90 level, 180 up")
    ap.add_argument("--heading", choices=("away", "side", "any"), default="away", help="which way level fingers point, seen from above: away from the base, sideways, or any")
    ap.add_argument("--raised", type=float, default=0.0, help="mm that the base stands above the surface of the work, on a block or at a table's edge. What it stands on is not checked")
    ap.add_argument("--places", type=int, default=1600)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    from workers import side_by_side
    with side_by_side(8) as pool:
        rows = [r for part in pool.map(work, [(s, a.places // 16, a) for s in range(16)]) for r in part]
    n = len(rows)
    print(f"{n} places, {a.out[0]:.0f} to {a.out[1]:.0f} mm out, {a.side[0]:.0f} to {a.side[1]:.0f} aside, {a.up[0]:.0f} to {a.up[1]:.0f} up; fingers {a.lean[0]:.0f} to {a.lean[1]:.0f}° from straight down, heading: {a.heading}"
          + (f"; the base stands {a.raised:.0f} mm higher than the work" if a.raised else ""))
    for i, name in enumerate(WAYS):
        print(f"  reached, {name:<22}{100 * np.mean([r[0][i] for r in rows]):6.1f} %")
    missed = [r[1] for r in rows if r[1]]
    print("  missed today: " + (", ".join(f"{100 * missed.count(w) / n:.1f} % {w}" for w in sorted(set(missed), key=missed.count, reverse=True)) or "nothing"))
    print(f"  good to about ±{100 / np.sqrt(n):.0f} %")
