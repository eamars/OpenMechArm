"""Can an arm whose errors are known be driven to the right place with the formula that only knows the drawn arm? The formula is asked again, each time for a pose moved by what was missed."""
import sys
import numpy as np
sys.path[:0] = ["CAD", "arm", "sim", "sim/apps"]
import kinematics, tolerance as T
arm = kinematics.load()
plate = T.poses(arm, 125.0)
def fk(built, q):
    t = np.eye(4)
    for (a, p, after, z), v in zip(built, q): t = t @ T.about(a, p, v + z) @ after
    return t @ arm.home
rng = np.random.default_rng(1)
allow = lambda s: (T.general(s[3]), 0.4 / s[0], T.FLAT / s[1], 0.1, 0.03 / s[2])
miss = [[] for _ in range(6)]
for _ in range(100):
    built = T.made(arm, rng, allow)
    for q0 in plate[::4]:
        want, ask, q = arm.fk(q0), arm.fk(q0), np.array(q0)
        for k in range(6):
            got = fk(built, q)
            miss[k].append(np.linalg.norm(got[:3, 3] - want[:3, 3]))
            ask = want @ np.linalg.inv(got) @ ask
            near = arm.ik(ask, respect_limits=False)
            q = min(near, key=lambda v: np.abs(np.array(v) - q).max())
for k, m in enumerate(miss): print(f"asked {k} times again: worst {max(m):.4f} mm")
