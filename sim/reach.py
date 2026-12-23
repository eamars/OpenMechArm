"""Where can the arm hold a tool pointing straight down?

For each point of a grid on the bench, at a few heights of the tool face, it asks the inverse
kinematics for joint angles that put the tool face there, pointing down, and keeps those that are
inside the joint limits and where nothing in the MuJoCo model touches anything else (the bench
included). The tool may be turned about its own axis: four turns are tried.

It reports two things per height:
  - "working": reachable with the arm facing the point and its elbow up, the posture a job
    would stay in from start to end;
  - "any": reachable in some posture.
and where a square work area fits inside "working" at every height.

Run:  python sim/reach.py            writes out/reach-down.png
"""

from __future__ import annotations

import math
import sys
import tomllib
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "arm"))
sys.path.insert(0, str(REPO / "sim"))

import kinematics  # noqa: E402
import model as arm_model  # noqa: E402

HEIGHTS = [100.0, 200.0, 300.0]   # tool face above the bench, mm
STEP = 10.0                       # grid spacing, mm
SPAN = 720.0                      # the grid runs from -SPAN to +SPAN in x and y
AREA = 250.0                      # side of the square work area, mm
TURNS = [0.0, 90.0, 180.0, 270.0]
PLATE_X = tomllib.loads((REPO / "sim/apps/printer.toml").read_text(encoding="utf-8"))["plate"]["centre"][0]     # the middle of the print plate, in front of J1


def down_pose(x, y, z, turn_deg):
    """Tool face at (x, y, z), pointing down, turned about its own axis by turn_deg."""
    t = math.radians(turn_deg)
    up = np.array([math.cos(t), math.sin(t), 0.0])
    out = np.array([0.0, 0.0, -1.0])
    pose = np.eye(4)
    pose[:3, 0], pose[:3, 1], pose[:3, 2], pose[:3, 3] = up, np.cross(out, up), out, (x, y, z)
    return pose


def clear(model, data, q):
    data.qpos[:] = q
    mujoco.mj_kinematics(model, data)
    mujoco.mj_collision(model, data)
    return all(c.dist >= 0.0 for c in data.contact[: data.ncon])


def scan():
    arm = kinematics.load()
    model, data = arm_model.load_model()
    xs = np.arange(-SPAN, SPAN + STEP / 2, STEP)
    working = np.zeros((len(HEIGHTS), len(xs), len(xs)), dtype=bool)   # [height, iy, ix]
    anyhow = np.zeros_like(working)
    for k, z in enumerate(HEIGHTS):
        for iy, y in enumerate(xs):
            for ix, x in enumerate(xs):
                for turn in TURNS:
                    for q in arm.ik(down_pose(x, y, z, turn)):
                        if anyhow[k, iy, ix] and not arm.working(q):
                            continue
                        if not clear(model, data, q):
                            continue
                        anyhow[k, iy, ix] = True
                        if arm.working(q):
                            working[k, iy, ix] = True
                            break
                    if working[k, iy, ix]:
                        break
    return xs, working, anyhow


def square_fits(xs, reachable, centre_x):
    """True if the square work area centred at (centre_x, 0) is wholly reachable."""
    inside_x = np.abs(xs - centre_x) <= AREA / 2 + 1e-9
    inside_y = np.abs(xs) <= AREA / 2 + 1e-9
    return bool(reachable[np.ix_(inside_y, inside_x)].all())


def main() -> int:
    xs, working, anyhow = scan()
    common = working.all(axis=0)
    # J1 turns the whole picture, so only centres in front of the arm (x > 0) need trying.
    centres = [float(c) for c in xs if c > 0 and c + AREA / 2 <= xs[-1]]

    print(f"Tool pointing straight down, grid {STEP:.0f} mm")
    for k, z in enumerate(HEIGHTS):
        fit = [c for c in centres if square_fits(xs, working[k], c)]
        area_w = working[k].sum() * STEP * STEP / 1e6
        area_a = anyhow[k].sum() * STEP * STEP / 1e6
        where = f"centre {min(fit):.0f} to {max(fit):.0f} mm in front of J1" if fit else "does not fit"
        print(f"  tool face {z:.0f} mm above the bench: working posture {area_w:.2f} m^2, any posture "
              f"{area_a:.2f} m^2; a {AREA:.0f} mm square: {where}")
    fit = [c for c in centres if square_fits(xs, common, c)]
    if fit:
        best = (min(fit) + max(fit)) / 2
        print(f"A {AREA:.0f} x {AREA:.0f} mm area reachable at every height from {HEIGHTS[0]:.0f} to "
              f"{HEIGHTS[-1]:.0f} mm: centre {min(fit):.0f} to {max(fit):.0f} mm in front of J1 "
              f"(middle: {best:.0f} mm)")
    else:
        best = None
        print(f"A {AREA:.0f} x {AREA:.0f} mm area reachable at every height: does not fit")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle

    fig, axes = plt.subplots(1, len(HEIGHTS), figsize=(5.2 * len(HEIGHTS), 5.6), sharey=True)
    extent = [xs[0] - STEP / 2, xs[-1] + STEP / 2, xs[0] - STEP / 2, xs[-1] + STEP / 2]
    for k, ax in enumerate(axes):
        shade = np.zeros(working[k].shape + (3,)) + 1.0
        shade[anyhow[k]] = (0.80, 0.86, 0.93)
        shade[working[k]] = (0.33, 0.55, 0.78)
        ax.imshow(shade, origin="lower", extent=extent)
        ax.add_patch(Circle((0, 0), 55, color="0.35"))
        if best is not None:
            ax.add_patch(Rectangle((best - AREA / 2, -AREA / 2), AREA, AREA, fill=False, edgecolor="#d9480f", linewidth=2))
        ax.set_title(f"tool face {HEIGHTS[k]:.0f} mm above the bench")
        ax.set_xlabel("x, mm (in front of the arm when J1 is at zero)")
        ax.set_aspect("equal")
        ax.grid(color="0.85", linewidth=0.5)
    axes[0].set_ylabel("y, mm")
    fig.suptitle("Where the tool face can be, pointing straight down.  Dark: arm facing the point, elbow up.  "
                 f"Pale: other postures only.  Orange: a {AREA:.0f} mm square work area.  Grey disc: the pedestal.",
                 fontsize=10)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    target = Path(__file__).resolve().parents[1] / "out" / "reach-down.png"
    target.parent.mkdir(exist_ok=True)
    fig.savefig(target, dpi=110)
    print("picture saved:", target.name)
    return 0 if fit else 1


if __name__ == "__main__":
    raise SystemExit(main())
