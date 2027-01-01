"""Scene 3: why the cutter does not get in there. Wrist bracket 2 as it was in the first record: the bore in its floor, 88 mm down; the usual Ø20 cutter stands 45 mm out of its holder, the job wanted 96, the shop's table ends at 95; turned over, the bore lies on top."""
import math, numpy as np; from PIL import Image, ImageDraw; import kit as K, lines; from kit import go, smooth, said, ZH
N, LEFT, TAIL = 3, {"making", "mechanical", "software"}, 3.1
GAP = {0: 1.15, 1: .3, 2: .55, 3: .45, 4: .8, 5: .35, 6: .35, 7: .3, 8: .4, 9: .5, 10: .3, 11: .35, 12: .3}; SPEED, FACE = {}, {6: "master-2"}
FLOOR, ORANGE = -598., (230, 126, 20); TOP, Y = -504., -16.; HOLES = [(23.5, a) for a in range(4, 364, 30)]; JAW, BLOCK = (.36, .42, .50), (.70, .73, .78)
def LINES(): return lines.scene(3)[:-1]
def times(L):
    w = lambda i, *x, **k: said(L, i, *x, **k); T = dict(c1=.62, c2=w(1, "clamp", "夹一次"), c3=w(9, "third", "多夹"), hole=w(2, "hole", "大孔") - .1, down=w(3, "straight", "直着") - .1, hit=w(3, "down", "就行", end=True) + .25, grow=w(4, "longer", "长刀") - .1, there=w(4, "there", "长刀", end=True), wob=w(4, "look", "wobble", "颤") - .05, need=w(5, "ninety", "96", "九十六") - .1, most=w(5, "longest", "最长的") - .1, bad=L[8]["start"] + .2, away=L[9]["start"] - .2, flip=w(9, "flip", "翻个面") - .1, over=w(9, "over", "翻个面", end=True) + .5, top=w(9, "right", "top", "朝上") - .5, good=w(11, "works", "花就花"), slip=L[12]["end"] + .25)
    if ZH: T.update(there=max(w(4, "你看"), T["grow"] + 1.1), over=w(9, "翻个面", end=True) + .3); T.update(c3=T["over"] + .5); T.update(wob=T["there"], top=max(w(9, "朝上") - .5, T["c3"] + .8))          # the same is said in fewer words
    return T
def sounds(L, put):
    T = times(L); [put(T[c], "clunk", 1.) for c in ("c1", "c2", "c3")]; put(T["hole"], "tick", 2.5); put(T["hit"], "knock", 1.3); put(T["need"], "tick", 2.5); put(T["most"], "bad", .7); put(T["bad"], "bad", .7); put(T["good"], "beep", .7); put(T["slip"] - .5, "paper", 1.); put(T["slip"], "stamp")
def bounds(shape):
    from OCP.Bnd import Bnd_Box; from OCP.BRepBndLib import BRepBndLib
    b = Bnd_Box(); BRepBndLib.AddOptimal_s(shape, b, False, False); p, q = b.CornerMin(), b.CornerMax(); return p.X(), p.Y(), p.Z(), q.X(), q.Y(), q.Z()
class Scene:
    def __init__(self):
        import draw as d; self.d = d; S = d.solids; part = S.step(d.PARTS / "old-wrist-bracket-2.step"); self.whole = d.solid(part); self.s = d.Stage(K.W_, K.H_); self.stand = d.turn((0, 1, 0), 90); b = bounds(part); self.whole_box = [(b[2], b[5]), (b[1], b[4]), (-b[3], -b[0])]; p = np.array(self.whole_box); self.corners = np.array([[x, y, z, 1] for x in p[0] for y in p[1] for z in p[2]]).T
        self.cut, self.hold = d.solid(S.cylinder((0, 0, 0), (0, 0, 100), 20)), [d.solid(S.cylinder((0, 0, a), (0, 0, b), q)) for a, b, q in ((0, 52, 48), (52, 66, 63), (66, 200, 40))]
        self.drill, self.chuck = d.solid(S.cylinder((0, 0, 0), (0, 0, 24), 2.7)), [d.solid(S.cylinder((0, 0, a), (0, 0, b), q)) for a, b, q in ((24, 50, 28), (50, 60, 40), (60, 200, 26))]
        self.dot = d.solid(S.cut(S.cylinder((0, 0, 0), (0, 0, .8), 7), S.cylinder((0, 0, -1), (0, 0, 2), 2.9))); self.plug = d.solid(S.cylinder((0, 0, -1), (0, 0, .12), 3.1))
        self.cube = d.solid(S.box((0, 0, 0), (1, 1, 1)), .2); self.jaw = d.solid(S.box((-55, 0, 0), (55, 24, 46))); self.bed = d.solid(S.box((-45, -108, -16), (45, 108, 0))); r = lambda a, b, D, e: d.solid(S.cut(S.cylinder((0, 0, a), (0, 0, b), D), S.cylinder((0, 0, a - 1), (0, 0, b + 1), e)))
        self.rim = [r(0, .5, 50, 42.4), r(-6, 0, 42.3, 41.5)]; self.disc = d.solid(S.cylinder((591.9, 0, 191), (598.1, 0, 191), 42.6))
    def pose(self, ang, yaw):
        """The part turned about x by ang (90: open side up, 0: rear up, 180: front up) and about the upright by yaw, always standing on the vice's floor."""
        d = self.d; m = d.turn((0, 0, 1), yaw, (191, 0, 0)) @ d.turn((1, 0, 0), ang, (191, 0, -551)); q = m @ self.corners; return d.shift(0, 0, FLOOR - q[2].min()) @ m, q
    def frame(self, t, L):
        d, s = self.d, self.s; w = lambda i, *x, **k: said(L, i, *x, **k); T = times(L); g_ = lambda a, b: go(t, a, b); c1, c2, c3 = T["c1"], T["c2"], T["c3"]
        mill = g_(c1 + .25, w(0, "clamp", "看了") + .1); up1 = g_(w(0, "clamp", "看了") + .1, w(0, "twice", "装夹", end=True) + .1); look = g_(L[2]["start"] - .1, L[2]["start"] + 1.2); flip = g_(T["flip"], T["over"]); away = g_(T["away"], T["away"] + .6)
        ang, yaw = 90 * (1 - up1) + 180 * flip, 90 * (1 - look) + 90 * flip; M0, q = self.pose(ang, yaw); hop = 26 * math.sin(math.pi * up1) if 0 < up1 < 1 else 0; st = d.shift(0, 0, hop) @ M0 @ self.stand; s.put("whole", self.whole, d.ALU, st, 1. if mill > 0 else 0.)
        # the vice closes three times, and stands aside while one looks into the part
        half = (q[1].max() - q[1].min()) / 2; mid = (q[1].max() + q[1].min()) / 2; shut = g_(c1 - .3, c1) * (1 - g_(w(0, "clamp", "看了") + .05, w(0, "clamp", "看了") + .25)) if t < w(0, "twice", "装夹") else g_(c2 - .3, c2) * (1 - g_(L[2]["start"] - .1, L[2]["start"] + .3)) if t < L[3]["start"] else g_(c3 - .3, c3)
        gone = g_(L[2]["start"], L[2]["start"] + .7) * (1 - g_(T["over"] - .3, c3 - .25)); wide = (37.5 if 0 < up1 < 1 or 0 < flip < 1 else half) + 1 + 34 * (1 - shut)
        for k, e in ((0, 1), (1, -1)): s.put(f"jaw{k}", self.jaw, JAW, d.shift(191, mid + e * wide, FLOOR - 190 * gone) @ (np.eye(4) if e > 0 else d.turn((0, 0, 1), 180)), 1. if gone < 1 else 0.)
        s.put("bed", self.bed, JAW, d.shift(191, mid, FLOOR - 190 * gone), 1. if gone < 1 else 0.)
        B0 = self.pose(90, 90)[1]; lo, hi = B0.min(1)[:3] - 4, B0.max(1)[:3] + 4; tall = (hi[2] - lo[2]) * (1 - mill); E = np.diag([hi[0] - lo[0], hi[1] - lo[1], max(tall, .1), 1.]); E[:3, 3] = (lo[0], lo[1], FLOOR); s.put("block", self.cube, BLOCK, E, 1. if mill < 1 else 0.)
        mills = 0 < mill < 1; v = 2 * math.pi * 2.5 * mill; C0 = (hi + lo) / 2
        # the hole in the floor: where it lies now, and its rim lit while it is spoken of
        R = M0 @ self.stand; c = (R @ np.array([598., 0, 191, 1]))[:3]; inner = (R @ np.array([592., 0, 191, 1]))[:3]; out_ = R[:3, 0]; lit = t > T["hole"] and t < T["away"]; lit_ = g_(T["hole"], T["hole"] + .3) * (1 - .0 * away); done = g_(T["top"] + .15, L[9]["end"] + .1); F = np.eye(4); F[:3, :3] = R[:3, :3] @ d.turn((0, 1, 0), -90)[:3, :3]; F[:3, 3] = inner; Z = d.turn((0, 1, 0), 0)
        Q = np.eye(4); Q[:3, 3] = inner if flip < .5 else c; top = flip >= .5; s.put("rim", self.rim[0], d.ORANGE if not done else d.GREEN, Q, 1. if lit or (top and flip == 1 and t > T["top"]) else 0., 1.)
        # the cutter in its holder, and how far it stands out
        hit, back, grow, there = g_(T["down"], T["hit"]), g_(L[4]["start"] - .15, L[4]["start"] + .4), g_(T["grow"], T["grow"] + .7), g_(T["grow"] + .8, T["there"]); long = 45 + 51 * grow; rest = TOP + 150; hold = rest * (1 - hit) + (TOP + .6) * hit; hold = hold * (1 - back) + (TOP + 62) * back; hold = hold * (1 - there) + (TOP + 2.) * there; shiver = 1.2 * math.sin(t * 70) * max(0, 1 - (t - T["hit"]) / .3) if T["hit"] < t < T["hit"] + .3 else 0
        bend = g_(T["wob"], T["wob"] + .25) * (1 - away); C = np.eye(4); C[2, 2] = long / 100; lean = .045 * bend * math.sin(t * 21); C[1, 2] = lean * long / 100; M = d.shift(191, Y + shiver, hold - long + 260 * away); B = d.shift(0, -lean * long, 0) @ C; on = t > T["down"] - .35 and away < 1; short = flip == 1 and t > T["top"] - .1 and t < L[10]["end"] + .1
        if mills: M, B = d.shift(C0[0] + (hi[0] - lo[0]) * .42 * math.cos(v), C0[1] + (hi[1] - lo[1]) * .42 * math.sin(v), FLOOR + max(tall, 50)), np.diag([1, 1, .6, 1.])
        bore = t < T["top"] + 1.5; n = (t - T["top"] - 1.6) / max(L[10]["end"] - T["top"] - 1.6, .5) * 12
        if short and bore: u = (t - T["top"]) / 1.5; M = d.shift(c[0] + 11.2 * math.cos(9 * u), c[1] + 11.2 * math.sin(9 * u), TOP + 40 - 47 * smooth(u / .25) + 47 * smooth((u - .85) / .15)); B = np.diag([1, 1, .45, 1.]); long = 45
        show = 1. if mills or on or (short and bore) else 0.; s.put("cut", self.cut, d.ORANGE, M @ B, show); [s.put(f"hold{i}", m, d.STEEL, M @ d.shift(0, 0, 60 if mills else long), show) for i, m in enumerate(self.hold)]
        spot = lambda h: (self.pose(180, 180)[0] @ np.array([191 + h[0] * math.sin(np.radians(h[1])), h[0] * math.cos(np.radians(h[1])), -598, 1]))[:3]; busy = short and not bore and 0 <= n < 12
        for j, h in enumerate(HOLES): x, y, z = spot(h); ok = n > j + .6; s.put(f"dot{j}", self.dot, d.GREEN, d.shift(x, y, TOP), 1. if flip == 1 and ok else 0., 1.); s.put(f"plug{j}", self.plug, d.ALU, M0 @ d.turn((1, 0, 0), -180, (191, 0, -551)) @ d.turn((0, 0, 1), -180, (191, 0, 0)) @ d.shift(x, y, TOP), 1. if flip > 0 and not ok else 0., 0)
        s.put("disc", self.disc, tuple(np.array(d.ALU) * (1 - lit_) + np.array(d.ORANGE) * lit_), st, 1. if mill > 0 and t < T["top"] + .55 else 0., 1.)
        j = int(min(max(n, 0), 11)); f = n - j; g = smooth((f - .7) / .3); xy = np.array(spot(HOLES[j])) * (1 - g) + np.array(spot(HOLES[min(j + 1, 11)])) * g; z = TOP + 14 - 24 * smooth(1 - abs(f - .45) / .3); [s.put(f"drill{i}", m, d.ORANGE if i == 0 else d.STEEL, d.shift(xy[0], xy[1], z), 1. if busy else 0.) for i, m in enumerate([self.drill] + self.chuck)]
        high = look * (1 - flip); s.look((191, 12 * high + 2, -563 + 26 * high + 8 * flip), (1, .52 - .2 * high, .55 + .05 * high + .5 * flip), high=252 + 40 * high - 20 * flip); im = K.canvas(s.shot()); self.words(im, t, L, T, inner, hold, long, away, lit, c); K.note(ImageDraw.Draw(im))
        if t > T["slip"] - .6: K.slip(im, t, T["slip"], "making", *K.Z(("Design review", "Every cutter: holder on."), ("工艺评审", "检查干涉的时候记得包含刀柄哟")), by=("master", "master"), ticks=(T["slip"] - .25, T["slip"]), hold=9); return im
        K.people(im, t, L, LEFT); return im
    def words(self, im, t, L, T, hole, hold, long, away, lit, c):
        g = ImageDraw.Draw(im); p = lambda *q: np.array(self.s.where(q)); F = K.F; grey = (96, 98, 104)
        if lit:
            a = p(hole[0], hole[1] + 24, hole[2]); b = a + [230, 60]; g.line((*a, *b), fill=ORANGE, width=6); K.label(g, b + [14, 0], K.Z("this hole", "这个孔"), 46, ORANGE)
        if T["down"] - .1 < t < T["away"]: q = p(191, Y + 26, hold + 30); K.label(g, q + [46, 0], K.Z("holder", "刀柄"), 42, K.INK); q = p(191, Y + 11, hold - 14) if t < T["hit"] or t > T["grow"] else None; K.label(g, q + [62, 20], K.Z("cutter", "刀"), 42, ORANGE) if q is not None and t < T["hit"] - .25 else None
        if T["hit"] + .15 < t < L[4]["start"] - .1: a, b = p(191, Y, hold - long), p(191, Y, hole[2]); x = (a[0] + b[0]) / 2; K.arrow(g, (x, a[1] + 8), (x, b[1]), K.REDC, 11); K.label(g, (x + 30, (a[1] + b[1]) / 2), K.Z("can't reach", "够不着"), 46, K.REDC)
        z = t - T["hit"]
        if 0 < z < 1.1:                                         # the knock
            q = p(191, Y - 19, TOP); [g.line((*(q + (34 + 10 * smooth(z / .2)) * u), *(q + (74 + 26 * smooth(z / .2)) * u)), fill=K.REDC, width=9) for u in (np.array([math.cos(v), math.sin(v)]) for v in np.radians([150, 180, 210, 240]))]; K.label(g, q + [-130, 74], K.Z("wall", "侧壁"), 42, K.REDC, "rm")
        k = go(t, T["need"], T["need"] + .3) * (1 - away)
        if k > 0:                                               # how long it would have to be, and the longest there is
            x, y = int(70 - 700 * (1 - k)), 84; m = go(t, T["most"], T["most"] + .25); g.rounded_rectangle((x, y, x + 560, y + 216), 18, outline=K.REDC if m == 1 else grey, width=6, fill=(255, 255, 255)); g.text((x + 30, y + 64), K.Z("cutter it needs", "得伸出"), font=F(40, 600), fill=grey, anchor="lm"); g.text((x + 530, y + 64), "96 mm", font=F(54), fill=ORANGE, anchor="rm")
            if m > 0: g.text((x + 30, y + 152), K.Z("longest there is", "厂里最长"), font=F(40, 600), fill=grey, anchor="lm"); g.text((x + 530, y + 152), "95 mm", font=F(54), fill=K.REDC, anchor="rm")
        n = sum(t >= T[q] for q in ("c1", "c2", "c3")); bad, good = t > T["bad"] and n == 2, t > T["good"]; col = K.REDC if bad else K.GREENC if good else grey
        if n:                                                   # how often it was clamped, and what that costs
            x = 1540; g.rounded_rectangle((x, 84, x + 340, 300), 18, outline=col, width=6, fill=(255, 255, 255)); g.text((x + 28, 122), K.Z("clamped", "装夹"), font=F(38, 600), fill=col, anchor="lm"); g.text((x + 28, 220), K.Z(f"{n}×", f"{n}次"), font=F(K.Z(120, 88)), fill=col, anchor="lm")
            if bad: [g.line((x + 234, 211 - 35 * e, x + 304, 211 + 35 * e), fill=col, width=14) for e in (-1, 1)]
            if good: g.line((x + 228, 212, x + 258, 244, x + 308, 176), fill=col, width=14, joint="curve")
            for k_, c_ in enumerate([T[q] for q in ("c1", "c2", "c3")][:n]): f = min((t - c_) / .35, 1); y = 372 - 330 * (1 - f * f) - 26 * abs(math.sin(math.pi * min(max((t - c_ - .35) / .25, 0), 1))); X = x + 62 + 104 * k_; g.ellipse((X - 44, y - 44, X + 44, y + 44), fill=(226, 178, 52), outline=(150, 108, 16), width=5); g.text((X, y), K.Z("$", "¥"), font=F(54), fill=(120, 84, 8), anchor="mm")
