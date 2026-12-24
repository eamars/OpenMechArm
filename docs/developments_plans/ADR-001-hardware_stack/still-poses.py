"""Can ten still poses and gravity tell how a motion sensor sits on its link, and how far off it reads? Tried with numbers.

Run:  python docs/developments_plans/ADR-001-hardware_stack/still-poses.py          a second

The joints' angles say which way is down in the link, the sensor says which way it feels it. Two unlike directions are enough. Assumed: a sensor
2 degrees askew, 12 mg off (ST's figure), each still reading good to 1 mg. Printed: the error that 95 of 100 tries stay under.
"""

import numpy as np

G, ASKEW, OFF, READS, TRIES = 1000.0, 2.0, 12.0, 1.0, 500      # mg, degrees, mg, mg


def turned(v):
    """The rotation by the vector v, in radians."""
    a = np.linalg.norm(v)
    x, y, z = v / a
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(a) * k + (1 - np.cos(a)) * k @ k


def found(down, rng):
    """Degrees and mg left after the fit, or None where gravity cannot tell."""
    down, errors = G * np.asarray(down), []
    known = np.c_[down, G * np.ones(len(down))]
    if np.linalg.matrix_rank(known, tol=30) < 3:
        return None
    across, size, _ = np.linalg.svd(down.T)
    for _ in range(TRIES):
        sits, off = turned(np.radians(rng.normal(0, ASKEW, 3))), rng.normal(0, OFF, 3)
        fit = np.linalg.lstsq(known, down @ sits.T + off + rng.normal(0, READS, down.shape), rcond=1e-3)[0]
        seen = fit[:3].T
        if size[2] < 30:                        # down stays in one plane: the third direction stands across the two it shows
            p, q = across[:, :2], seen @ across[:, :2]
            third = np.cross(q[:, 0], q[:, 1])
            seen = q @ p.T + np.outer(third / np.linalg.norm(third), np.cross(p[:, 0], p[:, 1]))
        u, _, v = np.linalg.svd(seen)
        turn = u @ np.diag([1, 1, np.linalg.det(u @ v)]) @ v @ sits.T
        errors.append((np.degrees(np.arccos(min(1.0, (np.trace(turn) - 1) / 2))), np.abs(G * fit[3] - off).max()))
    return np.percentile(errors, 95, axis=0)


def main():
    rng = np.random.default_rng(3)
    swing = lambda degrees: [(np.cos(t), 0, -np.sin(t)) for t in np.radians(np.linspace(90 - degrees / 2, 90 + degrees / 2, 10))]
    any_way = rng.normal(size=(10, 3))
    for where, down in (("base and shoulder: down never turns", [(0, 0, -1)] * 10), ("upper arm, J2 swung over 60 degrees", swing(60)),
                        ("upper arm, over 120 degrees", swing(120)), ("forearm, over 180 degrees", swing(180)),
                        ("tool, any way round", any_way / np.linalg.norm(any_way, axis=1)[:, None])):
        left = found(down, rng)
        print(f"  {where:<40}" + ("gravity cannot tell" if left is None else f"to {left[0]:.2f} degrees and {left[1]:.1f} mg"))


if __name__ == "__main__":
    main()
