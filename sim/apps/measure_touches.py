"""Where the touch probe touches the bench to measure the arm once, in which order, and how it gets from each touch to the next: writes arm/measures.toml, which Software/by_measure.py works by.

    python sim/apps/measure_touches.py          about four minutes, most cores; to be run again when the base plate, the bench holders, the probe or what stands near them has changed

The places are the base plate's top and the posts of the two holders on the bench. Which of the ways to touch them tell most of the tool's place is reckoned by the study that the way was chosen with
(docs/developments_plans/ADR-018-v3/measuring). Every way from touch to touch is tried here with the arm in its skin and all that stands on the bench for a print, and with WIDE of air to it: an arm that is not
measured yet stands up to a millimetre beside where it thinks, and so may a holder.
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / p) for p in ("docs/developments_plans/ADR-018-v3/measuring", "docs/developments_plans/ADR-013-v2/research", "Software", "sim/apps", "sim", "CAD", "CAD/probe", "arm", "moves")]

import by_probe  # noqa: E402
import engine  # noqa: E402
import probes  # noqa: E402
import tool_change  # noqa: E402
import touched  # noqa: E402
import trial  # noqa: E402
from tool_change import ARM, REST_DEG, TOOLS, begin  # noqa: E402
from workers import side_by_side  # noqa: E402

FIT, WATCH = 100, 40            # touches that are fitted, and that are kept out of the fit
WIDE = 4.0                      # mm of air between the arm or the probe and whatever stands on the bench
STEM = 0.8                      # mm that the probe's stem stays off a post as the ball touches it: the arm runs on by up to 0.6 before it stands
KIND = TOOLS.index(touched.PROBE)
STANDS = ("holder, ", "hot plate", "bench", touched.PLATE)
HEAD = """# Where the touch probe touches the bench to measure the arm once, in this order. Written by sim/apps/measure_touches.py; nobody changes it by hand.
#
# what     "fit": the arm's numbers are fitted to it; "watch": kept out of the fit, to show how well it came out
# on       what is touched there. place = on the drawn thing, mm; face = the way it looks there
# joints   degrees, with the ball a hair off the place
# over     where the arm passes on its way from the touch before, degrees. The last ones are its way back to rest: [home]
"""


class Wide(tool_change.Room):
    """The bench with more air round it."""

    def __init__(self):
        super().__init__(KIND)
        self.room.geom_margin[:] = WIDE / 1000
        self.stands = np.array([name.startswith(STANDS) for name in self.names]) | np.any([its for t, its in self.tools.items() if t != KIND], axis=0)

    def blocker(self, radians):
        m, d = self.room, self.there
        tool_change.place(m, d, np.degrees(radians), self.on, self.ring, self.opening)
        mujoco.mj_collision(m, d)
        for c in d.contact[: d.ncon]:
            g = c.geom
            if not (self.arm[g].any() or self.tool[g].any()) or self.tool[g].all():
                continue
            if c.dist * 1000 < (WIDE if self.stands[g].any() else trial.NEAR):
                return " / ".join(self.names[k] for k in g)
        return None


room = None


def enters():
    global room
    room = Wide()


def stem_clears(touch):
    """Whether the ball alone touches: the stem behind it keeps STEM off a post."""
    if touch["on"] == touched.PLATE:
        return True
    long, thick, _ = probes.table()[probes.fitted()]["stylus"]
    hand = ARM.fk(np.radians(touch["joints"]))
    stem = touch["place"] + touch["face"] * touched.BALL - np.linspace(0, long, 60)[:, None] * hand[:3, 2]
    return (np.hypot(*(stem - [*touched.POSTS[touch["on"]], 0.0])[1:, :2].T) - touched.ROUND - thick / 2).min() > STEM


def begins(touch):
    """Where the search of this touch begins; None when it cannot be followed to its end, or something stands too near there."""
    if not stem_clears(touch):
        return None
    try:
        near = by_probe.near(touch)
        begin(near, KIND).line(-(by_probe.BACK + by_probe.ASIDE + by_probe.FURTHER) * np.array(touch["face"], float), 100.0)
    except engine.NoWay:
        return None
    return None if room.blocker(np.radians(near)) else near


def ways_out(touch, near):
    """Stands clear of what is touched, to which the probe may draw back before it turns to the next place."""
    face, along = np.array(touch["face"], float), ARM.fk(np.radians(near))[:3, 2]
    out = [by_probe.lifted(near, up) for up in (40.0, 100.0)]
    for by in (-30 * along, -60 * along, -100 * along, 40 * face, 80 * face, 40 * face + [0, 0, 60], -60 * along + 40 * face):
        try:
            out.append(begin(near, KIND).line(by).stands)
        except engine.NoWay:
            pass
    return [q for q in out if not room.blocker(np.radians(q))]


def takes(*stands):
    """s, about: every part of the way begins and ends at rest."""
    return sum(0.25 + (np.abs(np.subtract(b, a)) / engine.SPEEDS).max() / tool_change.MOVE["share"] for a, b in zip(stands, stands[1:]))


def way(pair):
    """The stands on the quickest free way between two touches, and s. Each is (the touch, where its search begins, its way home); there is always the one over the rest pose."""
    (one, a, homes), (other, b, comes) = pair
    outs, ins = ([] if one is None else ways_out(one, a)), ([] if other is None else ways_out(other, b))
    by = [(), *((q,) for q in outs + ins), *((p, q) for p in outs for q in ins)]
    return quickest(a, b, by) or quickest(a, b, [(*homes, *([REST_DEG] if one and other else []), *comes[::-1])])


def home(its):
    """The stands on a way from a touch to the rest pose, or None: out from where it is, and then all joints at once, or one part of the arm after the other."""
    touch, near = its
    by = []
    for out in ways_out(touch, near):
        by.append((out,))
        for parts in itertools.permutations((by_probe.WRIST, by_probe.BARS, by_probe.BASE)):
            stands = [out]
            for part in parts[:2]:
                stands.append(np.where(np.isin(np.arange(6), part), REST_DEG, stands[-1]))
            by.append(tuple(stands))
    found = quickest(near, REST_DEG, by)
    return found and found[0]


def quickest(a, b, by, tries=4):
    """The first of these ways, by how long they take, that is free; and s. None when there is none, or not among the first few that looked so."""
    for over in sorted(by, key=lambda over: takes(a, *over, b)):
        stands = [a, *over, b]
        if any(room.blocker(np.radians(p + s * (q - p))) for p, q in zip(map(np.asarray, stands), map(np.asarray, stands[1:])) for s in np.linspace(0, 1, 12)[1:-1]):
            continue
        motion = begin(a, KIND)
        for q in stands[1:]:
            motion.joints(q)
        if trial.tried(motion.path(), room, a).ok:
            return [np.round(q, 3) for q in over], motion.path().seconds
        tries -= 1
        if not tries:
            break
    return None


def candidates(pool):
    """Every way to touch that is known: as rows of the file, but for the way there."""
    import probe_touches
    import reach_more
    found = [dict(on=touched.PLATE, place=r[:3], face=r[3:6], joints=np.degrees(r[9:15])) for r in probe_touches.touches(0.0) if r[5] > 0.5]
    names = [name for name, *_ in reach_more.posts()]
    with side_by_side(18, initializer=reach_more.begin) as others:
        for rows in others.map(reach_more.one, [lot for lot in reach_more.lots() if lot[0] == "posts"], chunksize=2):
            found += [dict(on=names[int(r[6])], place=np.array(r[:3]), face=np.array(r[3:6]), joints=np.degrees(r[7:13])) for _, r in rows]
    found = [{**t, "what": "fit"} for t in found if abs(t["joints"][4]) > np.degrees(0.15)]
    nears = pool.map(begins, found, chunksize=16)
    return [(t, near) for t, near in zip(found, nears) if near is not None]


def chosen(pool, found):
    """Which are fitted, one after the other, each the one that leaves least at the tool; and which are kept out, at the same places with the probe held otherwise. Only such that have a way home:
    {which: that way}, for both."""
    import measure_once as study
    study.SHIFT, study.LEAN = touched.SEATS
    ask, all_ = study.asks(study.Work()), touched.Touched([t for t, _ in found])
    slope, homes, shut = all_.slope(), {}, np.zeros(len(found), bool)

    def picked():
        ways, pick, left = slope * all_.spread ** 2, [], ~shut
        for _ in range(FIT):
            gain = ((ways[:, :touched.ARM] @ ask.T) ** 2).sum(1) / (np.einsum("ni,ni->n", ways, slope) + touched.TRUST ** 2)
            k = int(np.argmax(np.where(left, gain, -1)))
            v = ways[k].copy()
            ways -= np.outer(slope @ v, v) / (v @ slope[k] + touched.TRUST ** 2)
            pick.append(k)
            left[k] = False
        same = np.flatnonzero(left & np.isin(all_.spot, all_.spot[pick]))
        return pick, same[np.argsort(np.random.default_rng(9).random(len(found))[same])][:WATCH].tolist()

    while True:
        fit, watch = picked()
        new = [k for k in (*fit, *watch) if k not in homes]
        if not new:
            return {k: homes[k] for k in fit}, {k: homes[k] for k in watch}
        homes.update(zip(new, pool.map(home, [found[k] for k in new])))
        shut[[k for k in new if homes[k] is None]] = True


def in_order(nears):
    """Short ways: from rest to the nearest, and so on, and then turned round wherever that is shorter."""
    stands = [REST_DEG, *nears]
    far = np.array([[takes(a, b) + 2.0 * (np.abs(np.subtract(b, a))[[0, 3]].max() > 60) for b in stands] for a in stands])
    order = [0]
    while len(order) < len(stands):
        order.append(min(set(range(len(stands))) - set(order), key=lambda k: far[order[-1], k]))
    order, better = [*order, 0], True
    while better:
        better = False
        for i in range(1, len(order) - 2):
            for j in range(i + 1, len(order) - 1):
                if far[order[i - 1], order[j]] + far[order[i], order[j + 1]] < far[order[i - 1], order[i]] + far[order[j], order[j + 1]] - 1e-9:
                    order[i:j + 1], better = order[i:j + 1][::-1], True
    return [k - 1 for k in order[1:-1]]


def behind():
    """What is wrong with the chosen touches on the arm and the bench as they are drawn now, in words. The ways between them are not tried again: the arm tries each before it goes it."""
    enters()
    wrong = []
    for k, touch in enumerate(touched.load(), 1):
        place, face = np.array(touch["place"]), np.array(touch["face"], float)
        ball = ARM.fk(np.radians(touch["joints"])) @ touched.MIDDLE
        still = place[2] == touched.TOP if touch["on"] == touched.PLATE else touch["on"] in touched.POSTS and abs(np.hypot(*(place[:2] - touched.POSTS[touch["on"]])) - touched.ROUND) < 0.02
        why = f"the {touch['on']} is not there" if not still else "the ball does not meet its place" if np.linalg.norm(ball[:3] - place - face * touched.BALL) > 0.3 else \
            "something is in the way" if begins(touch | {"place": place, "face": face}) is None else ""
        if why:
            wrong.append(f"touch {k}: {why}")
    return [f"{'; '.join(wrong)}: python sim/apps/measure_touches.py, some five minutes"] if wrong else []


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    tool_change.scene_xml()
    row = lambda values, digits: "[" + ", ".join(f"{v + 0.0:.{digits}f}" for v in values) + "]"
    rows = lambda stands: "[" + ", ".join(row(q, 3) for q in stands) + "]"
    with side_by_side(18, initializer=enters) as pool:
        found = candidates(pool)
        fit, watch = chosen(pool, found)
        its = [(found[k][0] | {"what": "watch" if k in watch else "fit"}, found[k][1], over) for k, over in (fit | watch).items()]
        its = [its[k] for k in in_order([near for _, near, _ in its])]
        nodes = [(None, REST_DEG, ()), *its, (None, REST_DEG, ())]
        ways = list(pool.map(way, zip(nodes, nodes[1:])))
    if None in ways:
        print(f"no way to touches {[k for k, w in enumerate(ways) if w is None]}")
        return 1
    text = HEAD
    for (touch, *_), (over, _) in zip(its, ways):
        text += f'\n[[touch]]\nwhat = "{touch["what"]}"\non = "{touch["on"]}"\nplace = {row(touch["place"], 2)}\nface = {row(touch["face"], 4)}\njoints = {row(touch["joints"], 3)}\nover = {rows(over)}\n'
    text += f"\n[home]\nover = {rows(ways[-1][0])}\n"
    touched.FILE.write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(found)} ways to touch; {len(its)} touches written to {touched.FILE.relative_to(REPO).as_posix()}: {sum(t['on'] == touched.PLATE for t, *_ in its)} on the base plate, the rest on the posts. "
          f"From touch to touch {sum(s for _, s in ways):.0f} s in all, over {sum(len(over) for over, _ in ways)} stands between; {sum(any(np.allclose(q, REST_DEG) for q in over) for over, _ in ways)} times over the rest pose")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
