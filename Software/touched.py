"""What the touch probe's touches all over the bench say of the arm's own numbers: how far each joint's axis is off its drawn place and leans, and what its zero is off by. The places are those of arm/measures.toml: on the base plate's
top, and on the posts of the two holders that stand on the bench. Nobody knows better than the arm where those things stand, so their places are found along with the arm's numbers.

    it = Touched()                  or Touched(touches), rows as in that file
    numbers, misses = it.says(felt) felt: the joints' own angles at each touch, degrees. numbers: those of arm/measuring.py, Shape, and behind them the bench's. misses: mm, how far each touch lies off what they say
    it.kept_out                     which touches are kept out of the fit: what those miss by is the one thing that the real arm can show of how well it was measured

By sum in docs/developments_plans/ADR-018-v3/measuring. How large each error may be goes in with what the drawings ask, so nothing has to be chosen that is fitted: what no touch shows stays as drawn.
"""

from __future__ import annotations

import math
import sys
import tomllib
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("Software", "sim/apps", "sim", "CAD", "CAD/probe", "arm")) if p not in sys.path]

import measured  # noqa: E402
from plate import BALL, BALL_AT  # noqa: E402
from tool_change import dims, holder_at  # noqa: E402

FILE = REPO / "arm" / "measures.toml"
PROBE, PLATE = "touch probe", "base plate"
SEATS = 0.1, 1e-3               # mm and rad: how far a part's two seats may be off against each other, each way (ADR-018)
TRUST = 0.02                    # mm: so well a touch counts
MIDDLE = BALL_AT                # the ball's, in the tool face's frame
POSTS = {f"holder, {name}, post {i}": tuple((holder_at(name) @ [x, y, 0, 1])[:2]) for name in ("hotend", "gripper") for i, (x, y) in enumerate(dims.HOLDER_POSTS, 1)}
ROUND, HIGH = dims.HOLDER_POST / 2, 80.0                     # mm: a post's radius; and at which height its place is counted
TOP = 12.0                      # mm: the base plate's top
ARM, FLAT, POST, RADII, SPOTS = 77, 77, 80, 96, 100          # where the numbers begin: the arm's; the plate's height and two leans; each post's place (2) and lean (2); the posts' radii; and what each place is off its face
# each way, as spreads: the plate against J1's seat; a post on the bench, which nobody measured in, and its thickness, as it is bar as supplied
OFF = np.array([0.5, 6e-4, 6e-4] + [1.0, 1.0, 5e-3, 5e-3] * 4 + [0.08] * 4) / math.sqrt(3)
WAVY = {True: 0.1, False: 0.03}                              # mm that a place is off its face, each way: the plate's top, a post (assumed)


def load():
    return tomllib.loads(FILE.read_text(encoding="utf-8"))["touch"]


def seats(shape):
    """How large each of the arm's numbers may be, as a spread: a part's two seats as the drawings ask them, the rest as arm/measuring.py has it."""
    usual = shape.usual.copy()
    for i in range(6):
        usual[8 * i:8 * i + 2], usual[8 * i + 2:8 * i + 4] = SEATS[1] / math.sqrt(3), SEATS[0] / math.sqrt(3)
    return usual


class Touched:
    def __init__(self, touches=None):
        touches = load() if touches is None else touches
        self.shape, self.names = measured._shape(), list(POSTS)
        self.place, self.face, self.planned = (np.array([t[what] for t in touches], float) for what in ("place", "face", "joints"))
        self.flat = np.array([t["on"] == PLATE for t in touches])
        self.post = np.array([-1 if t["on"] == PLATE else self.names.index(t["on"]) for t in touches])
        self.kept_out = np.array([t["what"] == "watch" for t in touches])
        spots, self.spot = np.unique(np.column_stack([self.post, self.place.round(1)]), axis=0, return_inverse=True)
        self.spot, self.count = self.spot.ravel(), SPOTS + len(spots)
        self.wavy = np.array([WAVY[bool(post < 0)] for post in spots[:, 0]])
        self.spread = np.concatenate([seats(self.shape), OFF, self.wavy / math.sqrt(3)])

    def __len__(self):
        return len(self.place)

    def balls(self, x, q, sag, **more):
        return self.shape.tip(x[:ARM], q, sag, MIDDLE[:3], **more)

    def gap(self, x, q, sag, **more):
        """mm: how far the ball is still off what it touches, and the way it would go away from it. q in radians."""
        ball, away, far = self.balls(x, q, sag, **more), self.face.copy(), np.zeros(len(q))
        way = np.array([x[FLAT + 2], -x[FLAT + 1], 1.0])
        away[self.flat] = way / np.linalg.norm(way)
        far[self.flat] = (ball[self.flat] - [0, 0, TOP + x[FLAT]]) @ away[self.flat][0] if self.flat.any() else 0.0
        for k, name in enumerate(self.names):
            its = self.post == k
            if its.any():
                dx, dy, *lean = x[POST + 4 * k:POST + 4 * k + 4]
                up = np.array([*lean, 1.0]) / np.linalg.norm([*lean, 1.0])
                out = ball[its] - [POSTS[name][0] + dx, POSTS[name][1] + dy, HIGH]
                out -= np.outer(out @ up, up)
                long = np.linalg.norm(out, axis=1)
                away[its], far[its] = out / long[:, None], long - ROUND - x[RADII + k]
        return far - BALL - x[SPOTS:][self.spot] + x[76], away

    def _slope(self, x, q, moves, sag):
        """mm at each touch, for each number."""
        _, away = self.gap(x, q, sag)
        out, flat = np.zeros((len(q), self.count)), self.flat
        out[:, :ARM] = np.einsum("ni,nij->nj", away, moves)
        out[:, 76] = 1.0
        out[flat, FLAT], out[flat, FLAT + 1], out[flat, FLAT + 2] = -1.0, -self.place[flat, 1], self.place[flat, 0]
        for k in range(len(self.names)):
            its = self.post == k
            out[np.ix_(its, [POST + 4 * k, POST + 4 * k + 1])] = -away[its][:, :2]
            out[np.ix_(its, [POST + 4 * k + 2, POST + 4 * k + 3])] = -away[its][:, :2] * (self.place[its][:, 2:] - HIGH)
            out[its, RADII + k] = -1.0
        out[np.arange(len(q)), SPOTS + self.spot] = -1.0
        return out

    def _moves(self, q, sag):
        """How the ball moves with each of the arm's numbers there: the same for every arm that was made, as its errors are small."""
        zero, out = np.zeros(self.count), []
        stands = self.balls(zero, q, sag)
        for i in range(ARM):
            step = zero.copy()
            step[i] = 1e-4 * self.shape.usual[i]
            out.append((self.balls(step, q, sag) - stands) / step[i])
        return np.stack(out, 2)

    def slope(self):
        """As planned, for choosing among them."""
        q, sag = np.radians(self.planned), self.sag(np.radians(self.planned))
        return self._slope(np.zeros(self.count), q, self._moves(q, sag), sag)

    def sag(self, q):
        return measured._sag(PROBE)(q, self.balls(np.zeros(self.count), q, 0.0))

    def says(self, felt):
        q = np.radians(np.array(felt, float))
        sag, x, counts = self.sag(q), np.zeros(self.count), np.where(self.kept_out, 0.0, 1 / TRUST ** 2)
        moves = self._moves(q, sag)
        for _ in range(7):
            slope, off = self._slope(x, q, moves, sag), self.gap(x, q, sag)[0]
            x = x - np.linalg.solve(slope.T * counts @ slope + np.diag(1 / self.spread ** 2), slope.T @ (counts * off) + x / self.spread ** 2)
        return x, self.gap(x, q, sag)[0]
