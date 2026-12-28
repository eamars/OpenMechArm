"""Every touch probe of probes.toml on the arm: its foot, its place in the holder, the ways it goes and what it can touch on the base plate.

    python CAD/probe/try_probes.py                  all of them
    python CAD/probe/try_probes.py MT25-2-PLus      only this one
    python CAD/probe/try_probes.py write MT25-2-PLus [printed]      only its foot as a STEP file, milled or for the printer, into out/probe

For each: the foot goes through a holder's mouth and has metal enough round its holes; the tip hangs clear of the bench while it waits; the arm fetches it, puts it back and levels the hot plate
with it, in its skin, and nothing touches; and it reaches the places on the base plate that the arm's zero is to be found by.
"""
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / p) for p in ("sim/apps", "sim", "CAD", "CAD/probe", "arm", "CAD/bought", "")]
import dims as D  # noqa: E402
import probes  # noqa: E402

MOUTH = 31.5            # what goes through a holder's mouth: so far from the axis, as the hotend's wedge
OVER_BENCH = 9.0        # the tip while it waits
YOKE, YOKE_AIR = 130.0, 3.0             # the shoulder cameras' yoke passes over the waiting tool: its underside, and the least left
HEADS = 14.0            # how far the heads of the tool plate's shoulder screws stand behind the tool face
WAYS = ("take touch probe", "level", "put back touch probe")
TOP, EDGE, HOLE = [(140, y) for y in (-125, -75, 0, 75, 125)] + [(110, 0), (75, 125), (-100, 120)], [(152.2, y) for y in (-125, 0, 125)] + [(130, 152.2), (130, -152.2)], [(130, 50), (130, -50)]
METAL = 1.5


def geometry(name, r):
    f, wrong = probes.follows(r), []
    far = max(math.hypot(x, y) for a, b in probes.blocks(r).values() for x in (a[0], b[0]) for y in (a[1], b[1])) - probes.CHAMFER * (math.sqrt(2) - 1)
    if far > MOUTH:             # only the foot goes through; the body hangs below the holder's plate
        wrong.append(f"reaches {far:.1f} from the axis; a holder's mouth takes {MOUTH}")
    if f["slot"]:
        wall = probes.CORE - f["slot"]
        if wall < METAL:
            wrong.append(f"a nut of {r['nut'][0]:g} leaves legs of {wall:.1f}")
        if f["kind"] == "neck" and r["body"][0] < f["bore"] + 2:
            wrong.append("its body is no thicker than the bore, so it does not lie on the foot")
        if f["kind"] == "neck" and f["nuts"][0] < f["begins"]:
            wrong.append("its neck is too short for wall and nut")
    lift = r["lift"]
    face = D.PROBE_HOLDER_FACE
    if face - f["tip"] < OVER_BENCH:
        wrong.append(f"the tip waits {face - f['tip']:.1f} over the bench")
    if face + HEADS > YOKE - YOKE_AIR:
        wrong.append(f"its holder, {lift:g} higher, comes too near to the camera yoke")
    return wrong, f"foot {f['front'] - D.TOOL_PLATE:.1f} high, tip {f['tip']:.1f} before the tool face, {face - f['tip']:.1f} over the bench"


def touches(T, ball):
    """On the base plate: at each place the ways of holding the wrist at which nothing but the ball touches."""
    import mujoco
    import numpy as np
    m, d = T.scene(skin="touched", tools=("touch probe",))
    names, mine = [m.geom(g).name for g in range(m.ngeom)], ("touch probe, tip", "touch probe, stylus")
    long, out = T.TIP[2][2, 3], {}

    def clear(q):
        T.place(m, d, np.degrees(q), 2, 0.0)
        mujoco.mj_collision(m, d)
        for c in d.contact[:d.ncon]:
            a, b = names[c.geom1], names[c.geom2]
            if c.dist < 0 and not (a.startswith("touch probe") and b.startswith("touch probe")) and not (any(n.startswith(mine) for n in (a, b)) and any("base plate" in n for n in (a, b))):
                return False
        return True

    for kind, places, z, leans in (("top", TOP, D.BASE_PLATE[2], (0, 15, 30, 45)), ("edge", EDGE, 8.0, (0, 10)), ("hole", HOLE, 8.0, (0, 10))):
        for x, y in places:
            ways = 0
            for lean in map(math.radians, leans):
                for az in map(math.radians, range(0, 360, 45) if lean else (0,)):
                    look = np.array([math.sin(lean) * math.cos(az), math.sin(lean) * math.sin(az), -math.cos(lean)])
                    for spin in map(math.radians, range(0, 360, 45)):
                        side = np.cross([math.sin(spin), math.cos(spin), 0.1], look)
                        side /= np.linalg.norm(side)
                        p = np.eye(4)
                        p[:3, 0], p[:3, 1], p[:3, 2], p[:3, 3] = side, np.cross(look, side), look, np.array([x, y, z]) - long * look
                        if any(clear(q) for q in map(np.asarray, T.ARM.ik(p)) if T.ARM.working(q)):
                            ways += 1
                            break
            out[f"{kind} {x:g}, {y:g}"] = ways
    return out


def one(name):
    probes.pick(name)
    r = probes.table()[name]
    wrong, words = geometry(name, r)
    import tool_change as T
    lines = [words]
    for way in WAYS:
        bad, facts = T.check(T.MOTIONS[way](), way, "touched")
        wrong += [f"{way}: {b}" for b in bad]
        lines.append(f"{way}: nearest {facts['nearest_mm']} ({facts['nearest']})")
    found = touches(T, r["stylus"][2])
    wrong += [f"does not reach the base plate at {n}" for n, k in found.items() if not k]
    lines.append("base plate, ways of holding the wrist: " + "; ".join(f"{n}: {k}" for n, k in found.items()))
    if r["stylus"][2] > 3.5:
        lines.append(f"its ball of {r['stylus'][2]:g} does not go into the reference holes of 4 to feel them from inside")
    return name, r, lines, wrong


def write(names):
    """A foot's STEP file, z = 0 where it lies on the tool plate: the milled one, or the one for the printer."""
    printed = names[-1:] == ["printed"]
    names = names[:-1] if printed else names
    if len(names) != 1 or names[0] not in probes.table():
        print(f"One of {', '.join(probes.table())}, and \"printed\" behind it for the printer's")
        return 2
    sys.path.insert(0, str(REPO / "CAD" / "trials"))
    import outside
    import probe_fusion
    from OCP.BRepCheck import BRepCheck_Analyzer
    r = probes.table()[names[0]]
    shape, to = probe_fusion.foot(r, printed).shape(), REPO / "out" / "probe" / f"foot-{names[0]}{'-printed' if printed else ''}.step"
    to.parent.mkdir(parents=True, exist_ok=True)
    outside.write(shape, to)
    print(f"{to.relative_to(REPO).as_posix()}{'' if BRepCheck_Analyzer(shape).IsValid() else ': NOT SOUND'}")
    wrong, said = geometry(names[0], r)
    print("\n".join([said, *(f"WRONG: {w}" for w in wrong)]))
    return int(not BRepCheck_Analyzer(shape).IsValid())


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:2] == ["write"]:
        return write(sys.argv[2:])
    names = sys.argv[1:] or list(probes.table())
    if set(names) - set(probes.table()):
        print(f"There is {', '.join(probes.table())}")
        return 2
    from workers import side_by_side
    bad = 0
    with side_by_side(min(3, len(names))) as pool:
        for name, r, lines, wrong in pool.map(one, names):
            bad += bool(wrong)
            print(f"{name} ({r['is']}): {'NOT GOOD' if wrong else 'good'}")
            print("\n".join(f"    {x}" for x in lines + [f"WRONG: {w}" for w in wrong] + [f"assumed: {'; '.join(r['assumed'])}"]))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
