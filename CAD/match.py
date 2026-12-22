"""Do the plain shapes of arm/arm.toml still match the drawn parts, and are the STEP files up to date?

Run:  python CAD/match.py           (a few seconds)

The simulator and the sizing check know our parts only as boxes and cylinders in arm.toml, copied by hand.
For every drawn part: the masses of its shapes add up to its own, and none of it sticks out of them.
A shape belongs to the part it is named after: "upper arm, elbow end" to "upper arm".
Before that, every STEP file has to be the one its script exported, from today's sizes (stamp.py).
On a mismatch it prints the masses its shapes should have: the metal inside each, the overlaps counted once.
"""

from __future__ import annotations

import sys
import tomllib
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import solids
import stamp

ALUMINIUM, ABS = 2.70e-6, 1.05e-6       # kg per mm³
MASS_OFF, STICKS_OUT = 0.02, 2.5        # share; mm (small roundings between two shapes are let through)


def shapes():
    """Each drawn part's shapes in arm.toml. The longest part name that fits wins."""
    arm = tomllib.loads((solids.REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))
    names, out = sorted(solids.parts(), key=len, reverse=True), {}
    for p in arm["part"]:
        owner = next((n for n in names if p["name"].startswith(n)), None)
        if owner is None:
            raise SystemExit(f"arm.toml has a part that is not drawn: {p['name']}")
        out.setdefault(owner, []).append(p)
    return out


def outside(p, point):
    """How far a point lies outside one shape, mm."""
    if p["shape"] == "box":
        return float(np.linalg.norm(np.maximum(0, np.maximum(np.array(p["min"]) - point, point - np.array(p["max"])))))
    a, b = np.array(p["from"], float), np.array(p["to"], float)
    long = np.linalg.norm(b - a)
    along = (point - a) @ (b - a) / long
    across = np.linalg.norm(point - a - along * (b - a) / long)
    return float(np.hypot(max(0, -along, along - long), max(0, across - p["diameter"] / 2)))


def solid(p):
    return solids.box(p["min"], p["max"]) if p["shape"] == "box" else solids.cylinder(p["from"], p["to"], p["diameter"])


def one(name):
    part, of = solids.parts()[name], shapes().get(name, [])
    density = ABS if name.endswith("cover") else ALUMINIUM
    mass = solids.volume(part) * density
    given = sum(p["mass"] for p in of)
    probe = solids.Probe(part)
    far, where = 0.0, None
    for face in solids.faces(part):
        for point, _ in probe.samples(face, 9, 7):
            d = min((outside(p, point) for p in of), default=1e9)
            if d > far:
                far, where = d, point
    wrong = []
    if abs(given - mass) > max(MASS_OFF * mass, .002):
        left, split = part, {}
        for p in of:
            split[p["name"]] = round(solids.common(left, solid(p)) * density, 3)
            left = solids.cut(left, solid(p))
        wrong.append(f"weighs {mass:.3f} kg as drawn, {given:.3f} in arm.toml. Should be: {split}")
    if far > STICKS_OUT:
        wrong.append(f"sticks {far:.1f} mm out of its shapes at {[round(float(c)) for c in where]}")
    return name, mass, wrong


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    old = stamp.stale()
    for w in old:
        print(f"FAIL  {w}")
    bad = 0
    with ProcessPoolExecutor(8) as pool:
        for name, mass, wrong in pool.map(one, list(solids.parts())):
            bad += bool(wrong)
            for w in wrong:
                print(f"FAIL  {name} {w}")
    print("Verdict:", f"FAIL, {bad} parts, {len(old)} files out of date" if bad or old else "pass, every drawn part is up to date and has its weight and outline in arm.toml")
    return 1 if bad or old else 0


if __name__ == "__main__":
    raise SystemExit(main())
