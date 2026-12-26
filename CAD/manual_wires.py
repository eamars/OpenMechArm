"""The cables in the assembly manual's pictures, laid out to be read, as lines on a map of an underground railway are: each follows the general way of the real cable, those that go
the same way run side by side, none lies on another, and they cross at a right angle where they have to. CAD/manual.py draws them.

A line is looked for on a grid over the picture, one cable after the other, with what the others already take counted against it; then each is taken out and laid again,
and the one that is pressed furthest aside gets the first choice, until nothing gets better. How small a wiggle of the real cable the lines should follow, and how far they keep off
each other's ends, differs from picture to picture. So each picture is laid out more than once, and `muddle` says which is the easiest to read.
"""

from __future__ import annotations

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

PITCH = 7.0                             # px: the grid
STEPS = np.array([(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)])       # the eight ways on from a cell
TURN = {0: 0.0, 1: 28.0, 2: 60.0}       # px of way that a bend costs, by eighths of a turn
STRAY = 60.0                            # px off its own way at which a line's px costs twice
ON, SLANT, ACROSS = 45.0, 14.0, 6.0     # what a px costs that lies on another line, crosses it at half a right angle, or at a right one
ALIKE = 3.0                             # so many times that where the other has the same colour
BEND = 13.0                             # px: the radius of a bend
TRIED = (48.0, 20), (48.0, 32), (66.0, 20), (66.0, 32), (84.0, 20)      # px: a wiggle smaller than the first is not followed, and a line keeps the second off another's end.
                                        # Each picture is laid out with each of these pairs, and the one that reads best is taken
SPUR = 200.0                            # px: a line does not show where its cable goes out and back again by less than this
FREE = 2                                # rounds in which a line may end in any place of its row; the places are given out again after each
TRIES = 10                              # so many lines in turn are given the first choice before the best is taken
OUTSIDE = 30.0                          # what a px costs outside the picture


def simple(way, off):
    """The corners of a way that matter: no point of it lies further than `off` from the lines between them."""
    way = np.asarray(way, float)
    if len(way) < 3:
        return way
    a, b = way[0], way[-1]
    along = b - a
    t = np.clip((way - a) @ along / max(along @ along, 1e-9), 0, 1)
    far = np.linalg.norm(way - (a + t[:, None] * along), axis=1)
    k = int(far.argmax())
    if far[k] <= off:
        return np.array([a, b])
    return np.concatenate([simple(way[:k + 1], off)[:-1], simple(way[k:], off)])


def straight(corners, least):
    """Without the short bits between two corners, which would only make a line curl."""
    q = [np.asarray(c, float) for c in corners]
    while len(q) > 3:
        long = [np.linalg.norm(b - a) for a, b in zip(q[1:], q[2:-1])]
        if min(long) >= least:
            break
        k = int(np.argmin(long)) + 1
        q[k:k + 2] = [(q[k] + q[k + 1]) / 2]
    for end in (1, -2):                                                     # nor right before an end
        while len(q) > 2 and np.linalg.norm(q[end] - q[0 if end == 1 else -1]) < least * .8:
            q.pop(end)
    while True:                                                             # nor out and straight back again
        spurs = []
        for k in range(1, len(q) - 1):
            there, back = q[k] - q[k - 1], q[k + 1] - q[k]
            one, two = np.linalg.norm(there), np.linalg.norm(back)
            if min(one, two) < SPUR and there @ back < -.75 * one * two:
                spurs.append((min(one, two), k))
        if not spurs:
            return np.array(q)
        q.pop(min(spurs)[1])


class Sheet:
    """The grid, and which lines lie on it, by the four directions a line can have there. It is turned so that most of the cables' way runs along one of its directions: across them a line would
    climb in stairs."""

    def __init__(self, size, lane, ways):
        legs = np.concatenate([np.diff(w, axis=0) for w in ways])
        long, at = np.linalg.norm(legs, axis=1), np.degrees(np.arctan2(legs[:, 1], legs[:, 0]))
        stairs = [(long * np.abs((at - turn + 22.5) % 45 - 22.5)).sum() for turn in range(45)]
        turn = np.radians(int(np.argmin(stairs)) if min(stairs) < .9 * stairs[0] else 0)
        self.turned = np.array([[np.cos(turn), -np.sin(turn)], [np.sin(turn), np.cos(turn)]])       # from the grid to the picture
        frame = np.concatenate([*ways, [[0, 0]]])[:-1] @ self.turned
        self.zero = frame.min(axis=0) - 160
        self.shape = tuple(int(v / PITCH) + 1 for v in (frame.max(axis=0) + 160 - self.zero)[::-1])
        self.y, self.x = np.mgrid[:self.shape[0], :self.shape[1]] * PITCH
        self.at = self.back(np.stack([self.x, self.y], axis=-1))             # each cell's place in the picture
        self.out = OUTSIDE * ((self.at < 12) | (self.at > np.array(size) - 12)).any(axis=-1)
        n = int(lane / PITCH) + 1
        self.near = np.array([(i, j) for i in range(-n, n + 1) for j in range(-n, n + 1) if np.hypot(i, j) * PITCH < lane - .5])
        self.lines = {}                                                     # who: (colour, its cells by direction)

    def back(self, q):
        return (np.asarray(q, float) + self.zero) @ self.turned.T

    def into(self, p):
        return np.asarray(p, float) @ self.turned - self.zero

    def put(self, who, colour, cells, ways):
        taken = np.zeros((4, *self.shape), bool)
        for w in range(4):
            at = (cells[ways % 4 == w][:, None] + self.near[None]).reshape(-1, 2)
            at = at[((at >= 0) & (at < self.shape)).all(axis=1)]
            taken[w, at[:, 0], at[:, 1]] = True
        self.lines[who] = colour, taken

    def cost(self, who, colour, tips, others):
        """What a px costs in each cell for each direction, beside its length, for one line past all others."""
        out = np.repeat(self.out[None], 4, axis=0)
        for other, (its, taken) in self.lines.items():
            if other != who:
                more = ALIKE if its == colour else 1.0
                for w in range(4):
                    out[w] += more * (ON * taken[w] + SLANT * (taken[(w + 1) % 4] | taken[(w - 1) % 4]) + ACROSS * taken[(w + 2) % 4])
        for t, room in others:                                              # nor over another's end
            out += 30.0 * (np.hypot(self.x - t[0], self.y - t[1]) < room)
        for t in tips:                                                      # several may end in one lug
            out *= np.where(np.hypot(self.x - t[0], self.y - t[1]) < 30, .12, 1.0)
        return out

    def back_and_forth(self, way, k):
        """What a line that comes back beside itself pays for lying on its own way there, or for crossing it: for each direction, by the cells of the legs before leg k."""
        out = np.zeros((8, *self.shape))
        for w in range(8):
            at = (way[(way[:, 3] < k) & (way[:, 2] == w), :2][:, None] + self.near[None]).reshape(-1, 2)
            at = at[((at >= 0) & (at < self.shape)).all(axis=1)]
            for turn, much in ((3, ON), (4, ON), (5, ON), (2, SLANT), (6, SLANT)):
                out[(w + turn) % 8, at[:, 0], at[:, 1]] = np.maximum(out[(w + turn) % 8, at[:, 0], at[:, 1]], much)
        return out

    def straight_out(self, rim):
        """The ways of the grid that lead straight out of the picture over its rim 0 to 3: left, top, right, bottom."""
        out = np.array([(-1, 0), (0, -1), (1, 0), (0, 1)][rim]) @ self.turned
        return [w for w, s in enumerate(STEPS) if s @ out > .85 * np.linalg.norm(s)]

    def find(self, corners, wide, starts, ends, more, was=None):
        """The cheapest line along these corners: its cells, and which leg each belongs to. `starts` and `ends`: masks of the cells where it may begin and end, and in which of the grid's ways. `was`: its way in the round before."""
        source, rows, cols, costs, legs, base = 0, [], [], [], [], 1
        ahead = np.diff(corners, axis=0) / np.maximum(np.linalg.norm(np.diff(corners, axis=0), axis=1), 1e-9)[:, None]
        for k, (a, b) in enumerate(zip(corners, corners[1:])):
            own = self.back_and_forth(was, k) if was is not None and k and (ahead[:k] @ ahead[k]).min() < -.2 else None
            t = np.clip(((self.x - a[0]) * (b[0] - a[0]) + (self.y - a[1]) * (b[1] - a[1])) / max(float((b - a) @ (b - a)), 1e-9), 0, 1)
            off = np.hypot(self.x - a[0] - t * (b[0] - a[0]), self.y - a[1] - t * (b[1] - a[1]))
            cells = np.argwhere(off < wide + 60)
            index = np.full((self.shape[0] + 2, self.shape[1] + 2), -1)
            index[cells[:, 0] + 1, cells[:, 1] + 1] = np.arange(len(cells))
            legs.append((base, cells, index, off))
            for w, (dx, dy) in enumerate(STEPS):
                to = index[cells[:, 0] + 1 + dy, cells[:, 1] + 1 + dx]
                ok = np.flatnonzero(to >= 0)
                at = cells[ok] + (dy, dx)
                far = PITCH * np.hypot(dx, dy)
                price = far * (1 + (off[at[:, 0], at[:, 1]] / STRAY) ** 2 + more[w % 4, at[:, 0], at[:, 1]] + (0 if own is None else own[w, at[:, 0], at[:, 1]]))
                for turn in range(-2, 3):
                    rows.append(base + ok * 8 + (w - turn) % 8)
                    cols.append(base + to[ok] * 8 + w)
                    costs.append(price + TURN[abs(turn)])
            base += 8 * len(cells)
        for k, corner in enumerate(corners[1:-1]):                          # from leg to leg near the corner between them
            (one, cells, _, _), (two, _, index, _) = legs[k], legs[k + 1]
            close = np.flatnonzero(np.hypot(cells[:, 1] * PITCH - corner[0], cells[:, 0] * PITCH - corner[1]) < 1.6 * wide)
            to = index[cells[close, 0] + 1, cells[close, 1] + 1]
            for w in range(8):
                rows.append(one + close[to >= 0] * 8 + w)
                cols.append(two + to[to >= 0] * 8 + w)
                costs.append(np.full((to >= 0).sum(), .01))
        for (mask, ways), (first, cells, _, off), begin in ((starts, legs[0], True), (ends, legs[-1], False)):
            ok = np.flatnonzero(mask[cells[:, 0], cells[:, 1]])
            for w in ways:
                nodes, zero = first + ok * 8 + w, np.full(len(ok), source if begin else base)
                rows.append(zero if begin else nodes)
                cols.append(nodes if begin else zero)
                costs.append(.01 + .3 * off[cells[ok, 0], cells[ok, 1]])
        graph = coo_matrix((np.concatenate(costs), (np.concatenate(rows), np.concatenate(cols))), shape=(base + 1, base + 1)).tocsr()
        whole, back = dijkstra(graph, indices=source, return_predecessors=True)
        if not np.isfinite(whole[base]):
            return None
        way, i = [], back[base]
        while i != source:
            k = max(j for j, (first, *_) in enumerate(legs) if first <= i)
            way.append((*legs[k][1][(i - legs[k][0]) // 8], (i - legs[k][0]) % 8, k))
            i = back[i]
        way = np.array(way[::-1])
        keep = np.concatenate([[True], (np.diff(way[:, :2], axis=0) != 0).any(axis=1)])
        return whole[base], way[keep]


def _unlooped(cells, most=45):
    """A line's cells without the small loops in which it comes back to where it was: at most `most` cells long."""
    cells, i = [tuple(c) for c in cells], 0
    while i < len(cells):
        for j in range(min(len(cells) - 1, i + most), i + 4, -1):
            if max(abs(cells[i][0] - cells[j][0]), abs(cells[i][1] - cells[j][1])) <= 1:
                del cells[i + 1:j + (cells[i] == cells[j])]
                break
        i += 1
    return np.array(cells)


def _bent(points):
    """A line's corners rounded: points a px or two apart."""
    points = np.asarray(points, float)
    out = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        one, two = np.linalg.norm(a - b), np.linalg.norm(c - b)
        if min(one, two) < 1e-6:
            continue
        r = min(BEND, one / 2, two / 2)
        p, q = b + (a - b) / one * r, b + (c - b) / two * r
        out += [(1 - t) ** 2 * p + 2 * t * (1 - t) * b + t ** 2 * q for t in np.linspace(0, 1, 9)]
    out.append(points[-1])
    dense = [out[0]]
    for a, b in zip(out, out[1:]):
        n = max(1, int(np.linalg.norm(b - a) / 3))
        dense += [a + (b - a) * i / n for i in range(1, n + 1)]
    return np.array(dense)


def muddle(lines, laid, lane):
    """How hard a picture is to read, in px of line: where lines lie on each other, cross, pass another's end, bend, and stray from the real cable's way."""
    ways = [q for q, _ in laid]
    aim = [np.gradient(q, axis=0) / np.maximum(np.linalg.norm(np.gradient(q, axis=0), axis=1), 1e-9)[:, None] for q in ways]
    far = [np.concatenate([[0], np.linalg.norm(np.diff(q, axis=0), axis=1).cumsum()]) for q in ways]
    out = 0.0
    for n, (q, x) in enumerate(zip(ways, lines)):
        step = far[n][-1] / max(len(q) - 1, 1)
        for m in range(n, len(ways)):
            apart = np.linalg.norm(q[:, None] - ways[m][None], axis=2)
            if m == n:
                apart[np.abs(far[n][:, None] - far[n][None]) < 3.5 * lane] = 1e9
            for a in (0, -1):                                               # two that end in one place meet there
                for b in (0, -1):
                    if m != n and np.linalg.norm(q[a] - ways[m][b]) < 1.6 * lane:
                        apart[np.ix_(np.linalg.norm(q - q[a], axis=1) < 3 * lane, np.linalg.norm(ways[m] - ways[m][b], axis=1) < 3 * lane)] = 1e9
            near, along = apart < .75 * lane, np.abs(aim[n] @ aim[m].T) > .5
            alike = ALIKE if m == n or x["colour"] == lines[m]["colour"] else 1.0
            out += 6 * alike * step * (near & along).any(axis=1).sum()
            cross = (near & ~along).any(axis=1)
            out += 80 * (np.diff(np.concatenate([[0], cross.astype(int)])) == 1).sum()
        for m, other in enumerate(ways):
            for tip, (kind, _) in zip((other[0], other[-1]), lines[m]["ends"]):
                if m != n and min(np.linalg.norm(q[0] - tip), np.linalg.norm(q[-1] - tip)) > 1.6 * lane:
                    out += 12 * step * (np.linalg.norm(q - tip, axis=1) < (1.5 if kind == "tip" else 1) * lane).sum()
        out += 40 * np.abs(np.diff(np.unwrap(np.arctan2(aim[n][:, 1], aim[n][:, 0])))).sum() / (np.pi / 4)
        off = np.linalg.norm(q[:, None] - x["way"][None, ::3], axis=2)
        room = STRAY + lane * len(lines) / 2                                # a bundle has to spread, and that is no fault
        for d, much in ((off.min(axis=1), step), (off.min(axis=0), 3)):
            out += 2 * much * (np.maximum(d - room, 0) / STRAY).sum()
    return out


def lay(lines, size, lane):
    """Every line of a picture laid out, the way that is the easiest to read. What it takes and gives: see `lay_at`."""
    if not lines:
        return []
    done = [lay_at([dict(x) for x in lines], size, lane, *how) for how in TRIED]
    real = [dict(x, way=np.asarray(x["way"], float)) for x in lines]
    return min(done, key=lambda laid: muddle(real, laid, lane))


def lay_at(lines, size, lane, calm, clear):
    """Every line of a picture laid out, with no wiggle followed that is smaller than `calm`, and `clear` px off the others' single ends. `lines`: [dict(way = its real way in px, hidden = for each of those points, whether something stands before it, colour, ends = for each of its two ends
    either ("tip", point), ("row", name): one of a row of places, where cables pass a bore side by side, or ("edge", point): where it leaves the picture)].
    Gives for each its points and which of them are hidden."""
    for x in lines:
        x["way"] = np.asarray(x["way"], float)
        x["corners"] = straight(simple(x["way"], calm), 1.6 * calm)
        if len(x["corners"]) == 2 and np.linalg.norm(x["way"][-1] - x["way"][0]) < 1:
            x["corners"] = np.array([x["way"][0], x["way"][-1] + (0, PITCH)])
    sheet, rows = Sheet(size, lane, [x["corners"] for x in lines]), {}
    for n, x in enumerate(lines):
        x["real"], x["corners"] = sheet.into(x["way"]), sheet.into(x["corners"])
        x["tips"] = [sheet.into(at) if kind != "row" else x["real"][-1 if side else 0] for side, (kind, at) in enumerate(x["ends"])]
        for side, (kind, name) in enumerate(x["ends"]):
            if kind == "row":
                rows.setdefault(name, []).append((n, side))
    wide = max(30.0, lane * len(lines) / 2 + 8)
    for name, those in rows.items():                                        # the places of a row stand across the way the cables leave by
        ahead = np.zeros(2)
        for n, side in those:
            q = lines[n]["real"][::-1 if side else 1]
            ahead += q[min(150, len(q) - 1)] - q[0]
        across = np.array([0., 1]) if abs(ahead[0]) >= abs(ahead[1]) else np.array([1., 0])
        middle = np.mean([lines[n]["tips"][side] for n, side in those], axis=0)
        rows[name] = dict(those=those, across=across, middle=middle, places=[middle + across * max(lane, 28.0) * (i - (len(those) - 1) / 2) for i in range(len(those))])
        for (n, side), at in zip(those, rows[name]["places"]):
            lines[n]["tips"][side] = at
    cell = lambda p: tuple(np.clip((int(round(p[1] / PITCH)), int(round(p[0] / PITCH))), 0, np.array(sheet.shape) - 1))

    def one(n, laid, free=False):
        """One line past all the others that lie there: what it costs. `free`: it may end in any place of its row."""
        x, masks = lines[n], []
        for side, (kind, at) in enumerate(x["ends"]):
            mask, ways = np.zeros(sheet.shape, bool), range(8)
            if kind == "edge":                                              # anywhere along the picture's edge near there, straight over it
                rim = int(np.argmin([at[0], at[1], size[0] - at[0], size[1] - at[1]]))
                mask = (np.linalg.norm(sheet.at - at, axis=-1) < wide) & (np.abs(sheet.at[..., rim % 2] - at[rim % 2]) < PITCH)
                ways = [w if side else (w + 4) % 8 for w in sheet.straight_out(rim)]
            for p in rows[at]["places"] if free and kind == "row" else [x["tips"][side]]:
                mask[cell(p)] = True
            masks.append((mask, ways))
        firm = [x["tips"][side] for side, (kind, _) in enumerate(x["ends"]) if kind != "edge"]
        others = [(o["tips"][side], 20 if kind == "row" else clear) for m, o in enumerate(lines) if m != n for side, (kind, _) in enumerate(o["ends"]) if kind != "edge" and all(np.linalg.norm(o["tips"][side] - t) > 24 for t in firm)]
        more = sheet.cost(n, x["colour"], firm, others)
        for room in (wide, 2 * wide, 4 * wide):
            if found := sheet.find(x["corners"], room, *masks, more, laid.get(n)):
                break
        else:
            raise SystemExit(f"no way for a cable's line from {x['way'][0].round()} to {x['way'][-1].round()}")
        sheet.put(n, x["colour"], found[1][:, :2], found[1][:, 2])
        laid[n] = found[1]
        return found[0]

    def settle(laid):
        """In a row each line gets the place it comes to first, so that none crosses another right before its end."""
        for row in rows.values():
            comes = []
            for n, side in row["those"]:
                q = laid[n][::-1 if side else 1, 1::-1] * PITCH
                off = np.linalg.norm(q - row["middle"], axis=1) > 14 * len(row["those"]) + 70
                comes.append(q[int(off.argmax()) if off.any() else -1] @ row["across"])
            for place, k in zip(row["places"], np.argsort(comes, kind="stable")):
                n, side = row["those"][k]
                lines[n]["tips"][side] = place

    def whole(turns):
        """All lines, one after the other in this order, each round knowing the round before: what they cost together, their ways and their ends."""
        sheet.lines.clear()
        laid = {}
        for k in range(FREE + 1):
            for n in turns:
                one(n, laid, k < FREE)
            if k < FREE:
                settle(laid)
        each = {n: one(n, laid) for n in turns}
        return sum(each.values()), dict(laid), [list(x["tips"]) for x in lines], each

    def beside(n, laid):
        """The others, the nearest to this one first."""
        q = laid[n][:, :2]
        return sorted((m for m in range(len(lines)) if m != n), key=lambda m: np.median(np.linalg.norm(laid[m][:, None, :2] - q[None], axis=2).min(axis=1)))

    long = [np.linalg.norm(np.diff(x["way"], axis=0), axis=1).sum() for x in lines]
    best = min((whole(t) for t in ([sorted(range(len(lines)), key=lambda n: -long[n]), sorted(range(len(lines)), key=lambda n: long[n])] if len(lines) > 1 else [[0]])), key=lambda b: b[0])
    alone = []
    for n in range(len(lines)):                                             # what each would cost if it were the only one
        sheet.lines.clear()
        alone.append(one(n, {}, True))
    tried, count = set(), 0
    while len(lines) > 2 and count < TRIES:                            # the one that the others press furthest aside goes first, and they make room for it
        left = [n for n in range(len(lines)) if n not in tried]
        if not left:
            break
        n = max(left, key=lambda n: best[3][n] - alone[n])
        if best[3][n] - alone[n] < 40:
            break
        tried.add(n)
        count += 1
        now = whole([n, *beside(n, best[1])])
        if now[0] < best[0] - 1:
            best, tried = now, {n}
    laid = best[1]
    sheet.lines.clear()
    for n, x in enumerate(lines):
        x["tips"] = list(best[2][n])
        sheet.put(n, x["colour"], laid[n][:, :2], laid[n][:, 2])
    for _ in range(3):                                                      # two neighbours in a row change places where that costs less
        better = False
        for row in rows.values():
            for i in range(len(row["those"]) - 1):
                (a, p), (b, q) = sorted(row["those"], key=lambda e: lines[e[0]]["tips"][e[1]] @ row["across"])[i:i + 2]
                if a == b:
                    continue
                was = sum(one(n, laid) for n in (a, b))
                old = laid[a], laid[b]
                lines[a]["tips"][p], lines[b]["tips"][q] = lines[b]["tips"][q], lines[a]["tips"][p]
                one(a, laid)
                if sum(one(n, laid) for n in (b, a)) < was - 1:
                    better = True
                    continue
                lines[a]["tips"][p], lines[b]["tips"][q] = lines[b]["tips"][q], lines[a]["tips"][p]
                for n, way in zip((a, b), old):
                    laid[n] = way
                    sheet.put(n, lines[n]["colour"], way[:, :2], way[:, 2])
        if not better:
            break
    for n in range(len(lines)):
        one(n, laid)
    best = laid, [x["tips"] for x in lines]
    out = []
    for n, x in enumerate(lines):
        way = _unlooped(best[0][n][:, :2])
        points = way[:, ::-1] * PITCH
        for side, (kind, _) in enumerate(x["ends"]):
            if kind != "edge":
                points[-1 if side else 0] = best[1][n][side]
        ways = np.diff(way, axis=0)
        bends = [0, *(i for i in range(1, len(points) - 1) if (ways[i] != ways[i - 1]).any()), len(points) - 1]
        line = sheet.back(_bent(points[bends]) if len(points) > 1 else np.array([points[0], points[0] + (0, 1)]))
        # hidden where the nearest bit of the real way is, looked for near the same share of the way
        far = np.concatenate([[0], np.linalg.norm(np.diff(line, axis=0), axis=1).cumsum()])
        real = np.concatenate([[0], np.linalg.norm(np.diff(x["way"], axis=0), axis=1).cumsum()])
        share, its = far / max(far[-1], 1e-9), real / max(real[-1], 1e-9)
        off = np.linalg.norm(line[:, None] - x["way"][None], axis=2) + 400 * np.abs(share[:, None] - its[None])
        out.append((line, _calm(np.asarray(x["hidden"], bool)[off.argmin(axis=1)], far)))
    return out


def _calm(hidden, far, least=42.0):
    """No stretch, hidden or not, shorter than `least` px."""
    hidden = hidden.copy()
    for what in (True, False):                                              # first short looks behind an edge, then short gaps
        edges = np.flatnonzero(np.diff(np.concatenate([[False], hidden == what, [False]]).astype(int)))
        for a, b in zip(edges[::2], edges[1::2]):
            if far[b - 1] - far[a] < least and not (a == 0 and b == len(hidden)):
                hidden[a:b] = not what
    return hidden
