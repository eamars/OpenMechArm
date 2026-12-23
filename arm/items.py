"""Is every item of the arm in the CAD and in the simulation?

Run:  python arm/items.py

Reads arm/items.toml and looks for itself: the STEP file must exist, the shapes must be in the model the
simulator builds. How each thing is fastened: CAD/fit.py.
"""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "sim"), str(REPO / "CAD")]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    import bought
    import model as arm_model
    listed = tomllib.loads((REPO / "arm" / "items.toml").read_text(encoding="utf-8"))
    shapes, mocked = set(), set()
    for fitted in bought.FITTINGS:
        model, _ = arm_model.load_model(fitted=fitted)
        shapes |= {model.geom(i).name for i in range(model.ngeom)}
        mocked |= {s["name"] for s in bought.shapes(fitted)}
    used, bad = set(), []
    no_cad, no_sim = [], []
    for item in listed["item"]:
        name, cad, sim = item["name"], item["cad"], item["sim"]
        if cad and cad not in ("joint model", "mock-up") and not (REPO / "CAD" / cad).exists():
            bad.append(f"{name}: CAD/{cad} does not exist")
        for s in sim:
            if s not in shapes and not (cad == "mock-up" and any(m.startswith(s) for m in mocked)):
                bad.append(f"{name}: the simulation has no shape '{s}'")
        used |= set(sim)
        if not cad:
            no_cad.append(name)
        if not sim:
            no_sim.append(name)
    total = len(listed["item"])
    print(f"{total} items. In the CAD: {total - len(no_cad)}. In the simulation: {total - len(no_sim)}.")
    # a thing's further shapes are named after it: "forearm cover, piece 4", "J1 body, look". The joints' output stages belong to the joints
    named = tuple(n for i in listed["item"] if i["sim"] for n in (i["sim"] if i["cad"] == "mock-up" else [i["name"]]))
    for s in sorted(shapes - used - {"bench"}):
        if not s.startswith(named + tuple(used)) and " output" not in s:
            bad.append(f"the simulation's shape '{s}' belongs to no item")
    drawn = {str(p.relative_to(REPO / "CAD")).replace("\\", "/") for p in (REPO / "CAD").rglob("*.step")}
    for extra in sorted(drawn - {i["cad"] for i in listed["item"]} - {d for d in drawn if d.startswith("bought/")}):
        bad.append(f"CAD/{extra} is drawn but not on the list")
    for name in sorted(set(no_cad) | set(no_sim), key=[i["name"] for i in listed["item"]].index):
        where = [w for w, missing in (("CAD", no_cad), ("simulation", no_sim)) if name in missing]
        bad.append(f"missing from the {' and the '.join(where)}: {name}")
    for b in bad:
        print("FAIL ", b)
    print("Verdict:", f"FAIL, {len(bad)} open" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
