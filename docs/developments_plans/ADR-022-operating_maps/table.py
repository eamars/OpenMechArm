"""How much faster a table of what each joint holds is than working it out, and how far off.

Run:  python docs/developments_plans/ADR-022-operating_maps/table.py          half a minute on ten cores; changes nothing

The table has J2 to J5 in even steps. Turning J1 changes nothing of the weight, and J6 next to nothing. For each pose it holds what J2 to J5 hold with the gripper empty, and what each kg between its fingers adds:
what a joint holds grows evenly with the load, so any load comes out of the two. Between the poses of the table it goes by the rule of three, from the 16 that lie round the one asked for.
"""
import itertools
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import maps
import mujoco
import numpy as np

LIMITS = maps.ARM.limits[1:5]                       # rad, J2 to J5


def worked_out(poses):
    """N·m that J2 to J5 hold in each pose (rad, J2 to J5): with the gripper empty, and for each kg."""
    out = np.zeros((len(poses), 2, 4), np.float32)
    for load, (m, d, _) in enumerate((maps.arms()[3], maps.arms()[0])):
        m.opt.disableflags |= mujoco.mjtDisableBit.mjDSBL_CONSTRAINT
        for n, q in enumerate(poses):
            d.qpos[:6], d.qvel[:], d.qacc[:] = [0, *q, 0], 0, 0
            mujoco.mj_inverse(m, d)
            out[n, load] = d.qfrc_inverse[1:5]
    out[:, 1] = (out[:, 1] - out[:, 0]) / maps.KG
    return out


def looked_up(table, poses):
    """The same for many poses at once, out of a table over LIMITS."""
    last = np.array(table.shape[:4]) - 1
    at = (poses - LIMITS[:, 0]) / (LIMITS[:, 1] - LIMITS[:, 0]) * last
    low = np.clip(at.astype(int), 0, last - 1)
    past, out = (at - low).astype(np.float32), 0.0
    for corner in itertools.product((0, 1), repeat=4):
        share = 1.0
        for i, up in enumerate(corner):
            share = share * (past[:, i] if up else 1 - past[:, i])
        out = out + share[:, None, None] * table[tuple(low[:, i] + up for i, up in enumerate(corner))]
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    some = np.random.default_rng(3)
    tries, many = (some.uniform(LIMITS[:, 0], LIMITS[:, 1], (n, 4)) for n in (4000, 200000))
    worked_out(tries[:2])
    start = time.perf_counter()
    right = worked_out(tries)
    slow = (time.perf_counter() - start) / len(tries) / 2
    print(f"Worked out: {1e6 * slow:.0f} µs for a pose")
    with ProcessPoolExecutor(10) as pool:
        for step in (20, 10):
            ways = [np.linspace(*limits, math.ceil(np.degrees(limits[1] - limits[0]) / step) + 1) for limits in LIMITS]
            poses = np.stack(np.meshgrid(*ways, indexing="ij"), -1).reshape(-1, 4)
            table = np.concatenate(list(pool.map(worked_out, np.array_split(poses, 40)))).reshape(*map(len, ways), 2, 4)
            start = time.perf_counter()
            looked_up(table, many)
            fast = (time.perf_counter() - start) / len(many)
            off = np.abs((looked_up(table, tries) - right) @ np.eye(4) * np.array([1, maps.KG])[:, None]).sum(1).max(0)
            print(f"A table in steps of {step}°: {len(poses)} poses, {table.nbytes / 1e6:.0f} MB. A look into it {1e6 * fast:.1f} µs, {slow / fast:.0f} times as fast. Off by {', '.join(f'{x:.2f}' for x in off)} N·m at most, J2 to J5, with {maps.KG:g} kg")
    return 0


if __name__ == "__main__":
    sys.exit(main())
