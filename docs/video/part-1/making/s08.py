"""Scene 8: a small change. The shoulder as it stood on 30 December before its joint was turned (before.py), its half turn, and all that had to be made again. Cables, plugs, board, shell and carrier are the real ones, old and new."""
import math, numpy as np; from PIL import Image, ImageDraw; import kit as K, wires, before, tray; from kit import go, smooth, said, Z, ZH; from s07 import iron
N, LEFT, TAIL = 8, {"electronics", "making", "mechanical", "software"}, 6.4
GAP = {0: .5, 1: .3, 2: .5, 3: .5, 4: .4, 5: .5, 6: .35, 7: 1.5, 8: .5, 9: 1.1, 10: .6, 11: .2, 12: .25, 13: .7, 14: 1.9, 15: .3, 16: 5.3, 17: .45, 18: .35, 19: .7, 20: .5, "7a": -.06, "7b": .55}; MORE = {8: "7a", 9: "7b"}; SPEED = {1: 1.06, 3: 1.06, 14: 1.04, 16: 1.04}; FACE = {13: "master-2"}          # the Mandarin script has two lines more after the seventh: who is fat, and what the owner thinks of
GREEN, AMBER, DARK = (.10, .78, .36), (1., .58, .12), (.30, .31, .34); AX = np.array([0, 0, 191.])
OWN = (("tap to J1", "J1's CAN"), ("tap to J2", "J2's CAN"), ("tap to J3", "J3's CAN"), ("48 V, to J4", "CAN B, to J4"), ("48 V, to J5", "CAN B, J4 to J5"), ("48 V, to J6", "CAN B, J5 to J6"))
LIST = Z((("its STEP file", "mechanical"), ("its shop drawing", "making"), ("its tool paths, 3 clampings", "making"), ("its page for the shop", "making"), ("4 cables that lie against it", "electronics"), ("43 pictures in the manual", "making"), ("every film", "software")), (("STEP 模型", "mechanical"), ("加工图纸", "making"), ("3 次装夹的刀路", "making"), ("发给工厂的工艺单", "making"), ("贴着它走的 4 根线", "electronics"), ("装配手册里的 43 张图", "making"), ("所有视频", "software")))
def turned(L): return said(L, 22, "转半圈") if ZH else said(L, 7, "turn")
def times(L):
    w = lambda i, *x, **k: said(L, i, *x, **k); end = L[20]["end"]; return dict(page=L[2]["start"] - .2, c1=w(2, "plugs", "插头") + .1, c2=L[3]["start"] + .15, back=w(4, "somebody", "等线") - .5, fat=w(7, "fat", "胖了") - .1, out=w(8, "twelve", "12", "十二个") - .2, turn=w(8, "half", "转半圈") - .1, home=w(8, "yes", "对得上") - .1, small=L[9]["start"] - .7, box=L[13]["end"] + .15, slip=L[15]["end"] + 1.2, ring=L[15]["end"] + 3.1, run=end + .35)
def sounds(L, put):
    T = times(L); put(T["c1"] + .5, "knock", 1.); put(T["c2"] + .75, "knock", 1.); put(T["turn"] + .9, "tick", 2.); put(T["home"] + .32, "clunk", 1.2); put(T["slip"] - .2, "paper", 1.)
    for i in range(6): put(said(L, 1, "each", "每个") + .18 * i, "click", .8)
    for i, x in Z(((10, "twenty"), (11, "bracket"), (11, "shell"), (12, "film")), ((10, "二十根"), (11, "支架"), (11, "外壳"), (12, "视频"))): put(said(L, i, x, "20") + .55, "paper", 1.)
    for k in range(22): put(T["box"] + .25 + .045 * k, "tick", 1.3)
    for k in range(len(LIST)): put(T["box"] + 1.35 + .13 * k, "tick", 2.)
    for k in range(4): put(T["run"] + .9 + .42 * k, "thud", .5); put(T["run"] + 1. + .42 * k, "paper", .8)
    put(T["run"] + 3., "paper", 1.2); put(T["run"] + 4.1, "paper", 1.2)
def burst(*a, **k): from s05 import burst as b; b(*a, **k)
class Scene:
    def __init__(self):
        import draw as d, arm3d as A; self.d, self.A = d, A; self.s = d.Stage(K.W_, K.H_); self.arm = A.Arm(); S = d.solids; P = wires.pieces(); self.twenty = {n for on, n, t, p, c, skin in P if on == "J1" and not skin and ((p[:, 1] < -43) & (p[:, 2] > 140)).any()} | {"lights, shoulder, to the first", "lights, shoulder, 1 to 2", "fan, shoulder"}; assert len(self.twenty) == 20, len(self.twenty)
        want = self.twenty | {n for o in OWN for n in o}; self.w = [(f"w{i}", wires.tube(q, t / 2), on, n, skin) for i, (on, n, t, q, c, skin) in enumerate(P)]; self.hot = [(f"h{i}", wires.tube(q, max(1.7, t / 2 + .25)), on, n) for i, (on, n, t, q, c, skin) in enumerate(P) if n in want]; self.plugs = [(f"p{i}", m, on, c) for i, (on, n, c, m) in enumerate(wires.plugs())]
        self.boards = [(n, *A.board(n), on) for n, on in wires.BOARDS]; self.old = [(n, before.load(n)) for n in ("shoulder-bracket", "shoulder-bracket-plugs", "shoulder-bracket-plugs-2")]; self.shell = before.load("shoulder-body"); self.carry = [A.kept("CAD/carriers/T-board-carrier-shoulder", lambda: d.load(d.REPO / "CAD/carriers/T-board-carrier-shoulder.step")), before.load("T-board-carrier-shoulder")]
        r = before.way("trunk, J1 to J2"); far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(r, axis=0), axis=1))]; self.last = r[far > far[-1] - 100]; self.spare = wires.tube(self.last, 2.6)
        self.plug = d.solid(S.box((-4.8, -20, -4.7), (4.8, 0, 4.7))); self.tails = [wires.tube(np.array([(x, -20., z), (x, -60., z), (x * 2, -110., z * 1.6)]), 1.) for x in (-2.4, 2.4) for z in (-2.3, 2.3)]; self.bare = [(wires.tube(np.array([(x, 0., 0), (x, -60., 0), (x * 1.6, -170., -2)]), 1.5), wires.tube(np.array([(x, 6., 0), (x, 0., 0)]), .9)) for x in (-1.9, 1.9)]
    def frame(self, t, L):
        T = times(L)
        if t > T["ring"] - .1 and t > T["slip"]: return self.ring(t, L, T)
        d, s, A = self.d, self.s, self.A; w = lambda i, *x, **k: said(L, i, *x, **k); q = np.array([0, -70, -66, 0, 30, 0.]); at = A.links(q); page = go(t, T["page"], T["page"] + .45) * (1 - go(t, T["back"], T["back"] + .6)); past = T["page"] + .5 < t < T["home"] + .6
        close = ((-20, -30, 190), 226, .50, 330.); wide = ((110, 0, 235), 292, .42, 800.); look = ((34, -72, 191), 241, .32, 118.); shut = ((-6, -20, 196), 226, .50, 320.); far_ = ((270, 120, 235), 236, .42, 800.); cams = [(0, close), (.3, close), (1.9, wide), (T["page"] - .25, wide), (T["page"] + .5, look), (T["back"], look), (T["back"] + .9, shut), (T["small"], shut), (T["small"] + 1.3, far_), (999, far_)]
        i = max(j for j, c in enumerate(cams) if c[0] <= t); k = smooth((t - cams[i][0]) / (cams[i + 1][0] - cams[i][0])) if i + 1 < len(cams) else 0.; a, b = cams[i][1], cams[min(i + 1, len(cams) - 1)][1]; c, an, el, hi = (np.array(x, float) * (1 - k) + np.array(y, float) * k for x, y in zip(a, b)); an = math.radians(an)
        glass = go(t, L[1]["start"] - .3, L[1]["start"] + .2) * (1 - go(t, T["page"], T["page"] + .3)) + go(t, L[10]["start"] - .3, L[10]["start"] + .1); lid = go(t, .2, 1.5); pull = go(t, T["out"], T["out"] + .7) * (1 - go(t, T["home"], T["home"] + .35)); spin = go(t, T["turn"], T["turn"] + .9); new = t > T["home"] + .6
        fail = (w(0, "dies", "坏了") - .15 < t < L[0]["end"] + .1); open_ = past or t < T["page"] + .5 and False; see = 1 - page; A.bench(s, see, (-420, -620), (900, 620)); J2 = at["J1"] @ d.shift(0, -135 * pull, 0) @ d.turn((0, 1, 0), 180 * (1 - spin) if past else 0, AX)
        for n, m, col, on, kind in self.arm.things:
            M, a = at[on], see
            if n == "J2 body": M, a = J2, 1.; col = tuple(np.array(DARK) * (1 - page) + np.array((.66, .68, .72)) * page) if not fail else (.86, .22, .18)
            elif kind == "skin":
                if on == "J1" and "shoulder" in n: a = 0. if past else see * (lid if t < T["page"] else go(t, T["home"] + 1., T["home"] + 1.5)); M = M @ d.shift(-170 * (1 - lid), -150 * (1 - lid), 60 * (1 - lid)); a *= .25 if fail or (T["home"] < t < T["small"] - .1) else 1.
                if glass: a *= 1 - .88 * glass
                if t > w(11, "shell", "外壳") - .1 and on == "J1" and "shoulder" in n: col, a = (1., .62, .22), .62
            elif glass: a *= 1 - .6 * glass if kind == "metal" else 1.
            s.put("arm " + n, m, col, M, a, 2.)
        s.put("computer", A.kept("computer", None), (.30, .33, .40), None, see, 2.)
        # cables with their plugs: today's, or those of before the turn
        lit = {n: GREEN for i_, o in enumerate(OWN) if L[1]["start"] - .2 < t < T["page"] and t > w(1, "each", "每个") - .1 + .18 * i_ for n in o}; lit |= {n: GREEN for n in self.twenty} if t > L[10]["start"] - .1 else {}; now = 0. if past or page > .5 else 1.; inner = now * (see if t < T["small"] - .1 or glass > .3 or t > T["small"] and t < T["small"] + .2 else 0.)
        for n, m, on, name, skin in self.w: s.put(n, m, wires.GREY, at[on], 0. if name in lit or (skin and not glass) else inner, .9)
        for n, m, on, name in self.hot: s.put(n, m, lit.get(name, GREEN), at[on], inner if name in lit else 0., 1.1)
        for n, m, on, cs in self.plugs: s.put(n, m, wires.PLUG if any(x in lit for x in cs) else wires.GREY, at[on], inner, 1.)
        for n, m, M, on in self.boards: s.put("b " + n, m, (.16, .44, .26), at[on] @ M, inner if not (n.endswith("shoulder") and past) else 0., 1.)
        was = float(past and t < T["out"] + .1) * see; [s.put("old " + n, m, wires.GREY, at["J1"], was, 1.) for n, m in self.old]; tb = next(b_ for b_ in self.boards if b_[0].endswith("shoulder")); s.put("old tb", tb[1], (.16, .44, .26), at["J1"] @ before.MOVE @ tb[2], was, 1.)
        s.put("carry", self.carry[0], (1., .62, .22) if t > w(11, "bracket", "支架") - .1 else A.BLACK, at["J1"], inner if new or t < T["page"] else 0., 1.); s.put("carry old", self.carry[1], A.BLACK, at["J1"], was, 1.); hot = w(6, "hundred", "100", "一百") - .2 < t < T["fat"] + .2; s.put("spare", self.spare, AMBER, at["J1"], was if hot else 0., 1.4)
        grow = smooth((t - T["fat"]) / .5); z = .84 + .16 * grow + .012 * math.sin(max(0, t - T["fat"]) * 9) * math.exp(-2 * max(0, t - T["fat"])); G = np.eye(4); G[:3, :3] *= z; G[:3, 3] = (np.array([0, -10, 175.]) * (1 - z)); fat = float(t > T["fat"]) * (1 - .6 * go(t, T["out"], T["out"] + .4)) * (1 - go(t, T["small"] - .5, T["small"])); s.put("fat", self.shell, AMBER, at["J1"] @ G, .30 * fat, 2.4)
        # the plug at the hollow shaft, both as large as they are
        face, c1, c2, gone = -43., T["c1"], T["c2"], L[4]["start"] + .1; y = face - 60 * (1 - smooth((t - c1) / .5)) - 9 * max(0, math.sin(min(max((t - c1 - .5) / .25, 0), 1) * math.pi)) - 26 * max(0, math.sin(min(max((t - c2) / .75, 0), 1) * math.pi)); M = d.shift(0, y, 191) @ d.turn((0, 1, 0), 45 * go(t, c2 + .1, c2 + .6)); show = page * (1 - go(t, gone, gone + .2)); s.put("plug", self.plug, (.95, .93, .84), M, show, 2.); [s.put(f"tail{j}", m, (.72, .24, .20) if j % 2 else (.22, .22, .25), M, show, 1.2) for j, m in enumerate(self.tails)]
        slide = d.shift(0, face - 50 + 120 * smooth((t - gone - .1) / 1.1), 191)
        for j, (m, tip) in enumerate(self.bare): u = page * float(t > gone); s.put(f"bare{j}", m, (.72, .24, .20) if j else (.22, .22, .25), slide, u, 1.2); s.put(f"tip{j}", tip, (.86, .52, .28), slide, u, 1.)
        s.look(c, (math.cos(an), math.sin(an), el), high=float(hi)); im = K.canvas(s.shot()); g = ImageDraw.Draw(im); K.note(g); P = lambda p: np.array(s.where(p))
        for c_ in (c1 + .5, c2 + .75): burst(g, P((0, face, 197)), (t - c_) / .4, r=70)
        k = go(t, L[3]["start"] - .1, L[3]["start"] + .3) * (1 - go(t, L[4]["start"] - .1, L[4]["start"] + .2))
        if k > .5:                                              # end on, ten times over
            x, y, z = 1500, 400, 44.; g.rounded_rectangle((1130, 60, 1870, 780), 20, fill=(186, 190, 200), outline=(120, 124, 134), width=5); g.ellipse((x - 6.5 * z, y - 6.5 * z, x + 6.5 * z, y + 6.5 * z), fill=(255, 255, 255), outline=K.INK, width=5); u, v = 4.8 * z, 4.7 * z; g.rectangle((x - u, y - v, x + u, y + v), fill=(240, 236, 214), outline=K.INK, width=5); [g.ellipse((x + a_ * 2.4 * z - 30, y + b_ * 2.3 * z - 30, x + a_ * 2.4 * z + 30, y + b_ * 2.3 * z + 30), fill=(196, 160, 70), outline=K.INK, width=3) for a_ in (-1, 1) for b_ in (-1, 1)]
            if t > w(3, "thirteen", "13.4", "13", "十三点") - .1: g.line((x - u, y + v, x + u, y - v), fill=K.REDC, width=9); [g.ellipse((x + e * u - 14, y - e * v - 14, x + e * u + 14, y - e * v + 14), fill=K.REDC) for e in (-1, 1)]; K.label(g, (x, y), "13.4 mm", 58, K.REDC, "mm")
            if t > w(3, "hole", "孔") - .1: g.line((x - 6.5 * z, 738, x + 6.5 * z, 738), fill=K.INK, width=6); [g.line((x + e * 6.5 * z, y, x + e * 6.5 * z, 752), fill=(120, 120, 126), width=3) for e in (-1, 1)]; K.label(g, (x, 738), "13 mm", 58, K.INK, "mm")
        if past and was and t > T["back"] + .5:
            end = P((at["J1"] @ np.r_[self.last[-1], 1])[:3]); i0 = L[5]["start"] - .2; tw = w(6, "twice", "两回"); u = smooth((t - i0) / .6) * (1 - go(t, T["fat"] - .6, T["fat"] - .2)); dab = 30 * max(0, math.sin(min(max((t - tw) / .3, 0), 1) * math.pi)) + 30 * max(0, math.sin(min(max((t - tw - .38) / .3, 0), 1) * math.pi))
            if t > i0 and u > .02: iron(g, end + [-380 * (1 - u) - dab, -240 * (1 - u) - dab * .6], 207); [burst(g, end, (t - tw - .3 - .38 * j) / .35, r=54) for j in (0, 1)]
            if hot and t < T["fat"] - .1: m = P((at["J1"] @ np.r_[self.last[len(self.last) // 2], 1])[:3]); K.label(g, m + [70, 60], "100 mm", 56, (190, 90, 6), "lm")
        if turned(L) - .2 < t < T["out"] + .2:                 # the thought: once round
            v = smooth((t - turned(L) + .2) / .8); n_ = [P((58 * math.cos(x), -50, 191 + 58 * math.sin(x))) for x in np.radians(np.linspace(100, 100 - 290 * v, 40))]; g.line([tuple(p) for p in n_], fill=(214, 92, 0), width=14, joint="curve"); e = n_[-1]; f = n_[-4] if v > .1 else n_[0]; u = (e - f) / (np.linalg.norm(e - f) + 1e-6); o = np.array([-u[1], u[0]]); g.polygon([tuple(e + u * 34), tuple(e + o * 26), tuple(e - o * 26)], fill=(214, 92, 0))
        if T["out"] + .3 < t < T["home"] + .9:                   # twelve holes, twelve screws; one of each is marked
            for j in range(12):
                x = math.radians(15 + 30 * j); p = P((42 * math.cos(x), 23., 191 + 42 * math.sin(x))); r = 13; h_ = math.radians(15 + 30 * j + 180 * spin); u = P((at["J1"] @ np.r_[42 * math.cos(h_), 30 - 135 * pull, 191 + 42 * math.sin(h_), 1])[:3]); g.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=(255, 255, 255), outline=(214, 92, 0) if j == 6 else K.INK, width=5); r = 10; g.ellipse((u[0] - r, u[1] - r, u[0] + r, u[1] + r), fill=(236, 122, 20) if j == 0 else (70, 74, 84), outline=K.INK, width=2)
        # what has to be made again leaves as papers, each on its word
        src = (((-30, -60, 210), w(10, "twenty", "20", "二十根")), ((-30, -50, 180), w(11, "bracket", "支架")), ((-60, -40, 240), w(11, "shell", "外壳")), ((220, 0, 300), w(12, "film", "视频")))
        if t > L[10]["start"] - .1:
            for j, (p, t0) in enumerate(src):
                v = smooth((t - t0) / .55)
                if v > 0: a_, b_ = P((at["J1"] @ np.r_[p, 1])[:3]), np.array([1560., 150 + 196 * j]); ttl, mk, ro, _ = tray.PILE[j]; tray.lay(im, (ttl, mk), a_ * (1 - v) + b_ * v - [0, 130 * math.sin(math.pi * v)], .18 + .40 * v, (1 - v) * 30 + ro * .4)
        g = ImageDraw.Draw(im); k = go(t, T["box"], T["box"] + .25) * (1 - go(t, T["slip"] - .6, T["slip"] - .3))
        if k > .02: self.ask(im, t, L, T, k)
        K.slip(im, t, T["slip"], "mechanical", *Z(("Change control", "Ask first what hangs on it."), ("变更管理", "改东西之前先看看会影响到谁")), ticks=(1e9, 1e9), hold=2.); K.people(im, t, L, LEFT); return im
    def ask(self, im, t, L, T, k):
        """The question to the computer, python behind.py "shoulder bracket", and what it answered, shortened."""
        o = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(o); g.rounded_rectangle((130, 54, 1790, 812), 22, fill=(30, 33, 41, 250), outline=(90, 94, 106, 255), width=5); cmd = 'python behind.py "shoulder bracket"' + Z("", "    # 改它会影响到谁？"); n = int((t - T["box"] - .25) / .03); g.text((180, 112), "> " + cmd[:max(n, 0)], font=K.F(46), fill=(150, 232, 176, 255), anchor="lm"); ann = said(L, 15, "annoy", "得罪") - .2
        for i, (what, who) in enumerate(LIST):
            if t > T["box"] + 1.35 + .13 * i: y = 208 + 82 * i; g.text((220, y), what, font=K.F(48), fill=(238, 240, 244, 255), anchor="lm"); g.rounded_rectangle((1080, y - 32, 1500, y + 32), 14, fill=(*K.COLOUR[who], 255)); g.text((1290, y), K.NAME.get(who, who).lower(), font=K.F(40), fill=(255, 255, 255, 255), anchor="mm")
        for j, who in enumerate(("mechanical", "making", "electronics", "software")):
            v = smooth((t - ann - .12 * j) / .2); y = (150, 330, 510, 690)[j]
            if v > .1: n = int(168 * v) // 2 * 2; o.alpha_composite(K.seats.sprite(who, n, False), (1640 - n // 2, y - n // 2))
        im.alpha_composite(o if k > .99 else Image.fromarray((np.asarray(o) * np.array([1, 1, 1, k])).astype("uint8")))
    def ring(self, t, L, T):
        """The round of the metal, the boards, and the metal again; the gate stays shut and what has to be made again piles up before it."""
        im = K.paper(); g = ImageDraw.Draw(im); K.note(g); w = lambda i, *x, **k: said(L, i, *x, **k); run = T["run"]; zoom = smooth((t - run - 4.3) / 1.6); x, y, r = 960, 410, 262 * (1 + 3.9 * zoom); c = (150, 150, 158); far = t - T["ring"]; stop = L[20]["start"] - .1
        m1, b1 = w(16, "metal", "结构"), w(16, "boards", "电路"); m2 = [q[1] for q in L[16]["words"] if "metal" in q[0].lower()]; m2 = w(16, "回来改") if ZH else m2[-1] if len(m2) > 1 else b1 + .9; word = Z("metal", "结构") if t < b1 - .15 else Z("boards", "电路") if t < m2 - .15 else Z("metal", "结构")
        g.ellipse((x - r, y - r, x + r, y + r), outline=c, width=14)
        gy = y - r
        if gy > -200:
            hit = max(0., 1 - abs(t - w(18, "gate", "评审") - .15) / .3); f = 1 + .25 * hit; [g.line((x + s * 64, gy - 84 * f, x + s * 64, gy + 56 * f), fill=(200, 48, 44), width=int(16 * f)) for s in (-1, 1)]; g.line((x - 64, gy - 14, x + 64, gy - 14), fill=(200, 48, 44), width=int(14 * f))
        if t < run + .5: k = 1 - go(t, run, run + .4); g.text((x, y + 6), word, font=K.F(80), fill=tuple(int(255 - (255 - q) * k) for q in K.INK), anchor="mm")
        if t < run + .2:                                        # the slip: to the gate, turned back, round again
            u = min(t, stop) - T["ring"]; z = (u % 1.9) / 1.9; a = math.radians(-62 + 305 * smooth(z / .82) * (1 if z < .82 else 1) - (18 * math.sin((z - .82) / .18 * math.pi / 2) if z > .82 else 0)); a = a if z < .82 else a; p = (x + r * math.cos(a), y + r * math.sin(a)); g.rectangle((p[0] - 48, p[1] - 33, p[0] + 48, p[1] + 33), fill=(255, 255, 255), outline=K.COLOUR["mechanical"], width=9)
        size = .62 + .56 * zoom; order = [(run + .1 + .42 * j, j) for j in range(4)] + [(run + 2.5, 4), (run + 3.3, 5)]; have = sum(t > a + .9 for a, _ in order)
        if zoom > 0: tray.tray(im, (x, y), size * 1.05 * (1.35 - .35 * zoom))
        tray.pile(im, have, (x, y), size)
        for a0, j in order:
            v = (t - a0) / .9
            if not 0 < v < 1: continue
            ttl, mk, ro, off = tray.PILE[j]; land = np.array([x, y]) + np.array(off) * size
            if j == 4: e = smooth(v); tray.lay(im, tray.NOTE, np.array([1500, 1000]) * (1 - e) + land * e, size * (1.25 - .25 * e), ro + 20 * (1 - e)); continue
            if v < .66: a = math.radians(90 + 168 * smooth(v / .66)); p, e, sz = np.array([x + r * math.cos(a), y + r * math.sin(a)]), 0., .2
            else: e = smooth((v - .66) / .34); a = math.radians(258); p0 = np.array([x + r * math.cos(a), y + r * math.sin(a)]); p = p0 * (1 - e) + land * e; sz = .2 + (size - .2) * e
            tray.lay(im, (ttl, mk), p, sz, ro * e)
        if t < T["slip"] + 2.4 - .0: K.slip(im, t, T["slip"], "mechanical", *Z(("Change control", "Ask first what hangs on it."), ("变更管理", "改东西之前先看看会影响到谁")), ticks=(1e9, 1e9), hold=2.)
        K.people(im, t, L, LEFT); return im
