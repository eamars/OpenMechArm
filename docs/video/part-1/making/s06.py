"""Scene 6: on time, and completely wrong. The arm on its real cables, the control board from above with its real tracks, and one of ADR-003's faults as the simulator ran it (fault.npz): the plan as a grey ghost. Nothing that carries a signal is drawn by hand."""
import math, numpy as np; from PIL import Image, ImageDraw; import kit as K, guards, wires, tracks as TR; from s05 import GLASS; from kit import go, smooth, said, ZH; say = K.Z          # Z is a scale here
N, LEFT, TAIL = 6, {"software", "electronics"}, 4.6
GAP = {0: 1.2, 1: .35, 4: .5, 5: .25, 6: 2.7, 7: .6, 8: .8, 9: .35, 11: -.05, 12: 1.3, 13: .5, 14: .35, 15: 3.5}; SPEED = {7: 1.12, 12: 1.06, 1: 1.14}; FACE = {11: "electronics-2"}
import fault; FAULT = fault.kept(); HIT = float(FAULT["hit"]); BEAT, LIT, AMBER = (90, 240, 140), (26, 199, 92), (255, 150, 40)
X0, Y0, WI, HI = 56, 128, 740, 460; Z = WI / 124.                                     # the board's picture: 124 mm of it from left to right
pan = lambda p: np.array([X0 + WI / 2 + (p[0] - 160.05) * Z, Y0 + HI / 2 + (p[1] - 117.6) * Z]); U2, U3, U4 = (pan(p) for p in ((156, 93.2), (188, 105), (144.7, 96.16)))
chain = lambda *k: np.concatenate([[pan(p) for p in TR.along(n, a, b)] for a, n, b in k])
OUT1, OUT2 = chain(("U2", "/A_SEND", "U4")), chain(("U4", "/A_OUT", "U7"), ("U7", "/CAN_A_H", "J6")); HEAR = chain(("U7", "/A_HEARD", "R1"), ("R1", "/W_A", "U3")); IN = chain(("J2", "/JETSON_SENDS", "R44"), ("R44", "/SENDS_RAW", "U18"), ("U18", "/FROM_JETSON", "U2"))
WATCH = (("U3", "/ALIVE", "R16"), ("R16", "/PUMP_IN", "C20"), ("C20", "/PUMP", "D4"), ("D4", "/HOLD", "U10"), ("U10", "/WATCH_NO", "U4"))      # the second chip's yes: while it beats, the gate stands open
def times(L):
    w = lambda i, *x, **k: said(L, i, *x, **k); return dict(part=w(4, "发错") if ZH else w(5, "wrong"), hit=L[6]["start"] - .75, cut=w(11, "cut", "刹车"), slip=L[14]["end"] + .95, dots=w(7, "hundred", "120", "一百二"), hop=L[15]["end"] + .25)
def sounds(L, put):
    T = times(L); put(T["hit"], "thud", 1.5); put(said(L, 7, "thirteen", "13", "十三种"), "bad", .8); put(T["cut"] + .18, "click", 1.2); put(said(L, 12, "none", "零"), "beep", .9); put(T["slip"], "stamp"); put(L[3]["start"] - .3, "beep", .8)
    for k in range(60):
        t = .4 + .8 * k
        if t < L[2]["end"] or L[4]["start"] < t < L[7]["start"] - .2 or L[8]["start"] < t < T["cut"]: put(t, "pulse", .5); put(t + .16, "pulse", .3)
    for k in range(8): put(T["hop"] + .5 + .36 * k, "tick", 2. + .5 * k)
def run(p, v): f = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; z = np.clip(v, 0, 1) * f[-1]; return np.array([np.interp(z, f, p[:, i]) for i in (0, 1)])
def dot(g, p, r, c=BEAT, e=(20, 90, 50)): g.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=c, outline=e, width=max(3, int(r / 4)))
def fade(o, k): return o if k > .99 else Image.fromarray((np.asarray(o) * np.array([1, 1, 1, k])).astype("uint8"))
class Scene:
    def __init__(self):
        import draw as d, arm3d as A; self.d, self.A = d, A; self.s = d.Stage(K.W_, K.H_); self.arm = A.Arm(); m, M = A.board("control board"); b = d.Stage(WI * 2, HI * 2); b.put("b", m, (.16, .44, .26), M, 1., 1.4); b.look((-109.5, 0, 24), (.02, 0, 1), (-1, 0, 0), high=HI / Z); pic = Image.fromarray(b.shot()).convert("RGBA"); g = ImageDraw.Draw(pic); o = np.array([X0, Y0])
        for a, e, w, l, n in TR.SEG: g.line([tuple((pan(a) - o) * 2), tuple((pan(e) - o) * 2)], fill=(64, 138, 88) if l == "F.Cu" else (46, 118, 72), width=3)   # all its tracks, pale
        self.pic = pic.resize((WI, HI), Image.LANCZOS); self.at = guards.places(self.arm); self.loom = wires.Loom(); self.line = wires.Loom(("Jetson's serial line",))
        self.no = chain(*WATCH); self.path = [(A.links(q)["J6"] @ np.array([643., 0, 191, 1]))[:3] for q in FAULT["plan"][int(1.2 / .02):int(4.6 / .02):6]]
    def tau(self, t, L, T):
        """Which moment of the simulated run is shown: slowed down while they talk, and never let go."""
        w = lambda i, *x, **k: said(L, i, *x, **k); a = [(0, .2), (L[1]["start"], .3), (w(3, "stop", "自己就停", end=True), 1.15), (w(4, "perfectly", "没死机"), 1.15), (T["part"], 2.2), (T["hit"], HIT), (L[7]["start"] + 1.2, HIT + .5)]; b = [(L[7]["end"] + .3, 1.0), (L[8]["start"], 1.1), (T["cut"], 2.2), (T["cut"] + 1.9, 3.9), (L[12]["start"] + .9, 4.1), (L[14]["end"] + .5, 4.1), (T["slip"] + 1.8, 4.1)]
        k = a if t < L[7]["end"] + .2 else b; return float(np.interp(t, *zip(*k))), 0 if k is a else 1
    def frame(self, t, L):
        d, s, A = self.d, self.s, self.A; T = times(L); w = lambda i, *x, **k: said(L, i, *x, **k); tau, second = self.tau(t, L, T); rows = lambda n, x: FAULT[n][min(int(x / .02), len(FAULT[n]) - 1)] * (1 - (x / .02) % 1) + FAULT[n][min(int(x / .02) + 1, len(FAULT[n]) - 1)] * ((x / .02) % 1); q = rows("cut" if second else "wrong", tau); plan = rows("plan", tau)
        side = go(t, L[0]["end"] - .2, L[1]["start"] + .7); hop = go(t, T["hop"] - .1, T["hop"] + 1.3); mid = np.array([-232., 84, 214]); cam = [(np.array([-96, 0, 40.]) * (1 - side) + mid * side) * (1 - hop) + np.array([60., 20, 300]) * hop]; turn = math.radians(218 + 32 * side + 68 * hop); cam.append(np.array([math.cos(turn), math.sin(turn), .52 - .04 * side - .04 * hop])); high = (250 * (1 - side) + 800 * side) * (1 - hop) + 860 * hop
        dots = T["dots"] - .15 < t < L[8]["start"] - .15 or L[12]["start"] - .1 < t < T["slip"] + .2; ghost = not dots and (T["part"] - 1.2 < t < L[7]["start"] + .2 or (second and L[8]["start"] < t < L[12]["start"]))
        if t > T["slip"]: q = np.array([-20, -75, -70, 0, 55, 0.])
        start = np.array([0, -70, -66, 0, 30, 0.]); q = start * (1 - side) + q * side; see = 0. if dots else 1.; A.bench(s, see, (-420, -620), (900, 620)); lk = A.links(q); dead = w(3, "stop", "自己就停") - .9 < t < L[4]["start"]; cut = t > T["cut"] + .18 and t < T["slip"]
        for n, m, c, on, kind in self.arm.things:
            low = on in ("bench", "J1"); a = (.26 + .74 * hop if n in GLASS else 1.) if kind != "skin" else (hop if low else float(side > .5)); s.put("arm " + n, m, c, lk[on], a * see, 2.)
        pk = A.links(plan); [s.put("plan " + n, m, (.55, .57, .62), pk[on], .26 if ghost else 0., 1.) for n, m, c, on, kind in self.arm.things if kind != "metal" and on not in ("bench", "J1")]
        told = w(1, "computer", "电脑") - .1 < t < w(1, "board", "它再") - .2; self.loom.put(s, lk, see * (hop < .9), colour=wires.GREY if cut or dead or told else wires.HOT, links=("bench", "J1") if side > .5 else ("bench", "J1", "J2", "J3", "J4", "J5", "J6"), only=lambda n: not (told and n in self.line.route))
        for k, m, on, n in self.line.hot: s.put("in " + k, m, wires.HOT, None, see if told else 0., 1.2)
        self.loom.computer(s, see); s.look(*cam, high=high); im = K.canvas(s.shot()); g = ImageDraw.Draw(im); K.note(g); P = lambda p: np.array(s.where(p)); beat = max(0., 1 - ((t - .4) % .8) / .28)
        # the commands on their real way, from the board into the shoulder's motor
        if not dots and hop < .1 and not told:
            for k in range(-2, int((t + 1) / .8) + 1):
                v = (t - .2 - .8 * k) / 1.5; born = .2 + .8 * k
                if 0 < v < 1 and not (dead or (w(3, "stop", "自己就停") - .9 < born < L[4]["start"])) and not cut: dot(g, P(self.loom.where(v, lk)), 21 - 5 * side)
        if told:
            for k in range(6):
                v = (t - w(1, "computer", "电脑") - .35 * k) / .7
                if 0 < v < 1: dot(g, P(self.line.where(v)), 16)
        if side > .9 and hop < .1 and not dots: p = P((-228, 45, 38)); K.label(g, p + [0, -4], say("computer", "电脑"), 40, K.INK, "mm") if t < T["part"] - .5 or second else None
        # the board from above: its own tracks, lit where they speak of them
        k = side * (1 - go(t, T["hop"], T["hop"] + .5))
        if k > .02:
            o = Image.new("RGBA", im.size, (0, 0, 0, 0)); h = ImageDraw.Draw(o); h.rounded_rectangle((X0 - 16, 58, X0 + WI + 16, 738), 20, fill=(255, 255, 255, 255), outline=(206, 208, 212, 255), width=3); h.text((X0 + 6, 94), say("control board", "控制板"), font=K.F(42), fill=(*K.INK, 255), anchor="lm"); o.paste(self.pic, (X0, Y0)); line = lambda p, c, wd: h.line([tuple(q_) for q_ in p], fill=(*c, 255), width=wd, joint="curve")
            two = go(t, w(8, "second", "旁边") - .1, w(8, "chip", "放了一块", end=True)); hears = two > .9 and w(9, "hears", "hear", "每条指令") - .1 < t < w(9, "one", "一看") - .2; gate = two > .9 and w(9, "one", "一看") - .2 < t and t < T["slip"] + .3; out = (150, 152, 158)
            if told: line(IN, LIT, 9)
            elif t > w(1, "board", "它再") - .2: line(OUT1, out if dead else LIT, 9); line(OUT2, out if dead or cut else LIT, 9)
            if hears: line(HEAR, AMBER, 9)
            if gate: line(self.no, AMBER if not cut else (236, 60, 46), 9)
            for (p, lab, c, at) in ((U2, None, None, None),): b = (70, 75, 80) if dead else tuple(int(v) for v in K.mix((36, 120, 66), BEAT, beat)); h.rounded_rectangle((p[0] - 56, p[1] - 70, p[0] + 56, p[1] + 62), 10, outline=(255, 255, 255, 255), width=6); h.ellipse((p[0] - 20, p[1] - 20, p[0] + 20, p[1] + 20), fill=(*b, 255), outline=(255, 255, 255, 255), width=4)
            if two > 0: r = 66 + 60 * (1 - two); h.rounded_rectangle((U3[0] - r, U3[1] - r, U3[0] + r, U3[1] + r), 10, outline=(*AMBER, 255), width=8); h.rounded_rectangle((U3[0] - 126, U3[1] + 82, U3[0] + 126, U3[1] + 138), 12, fill=(255, 255, 255, 255), outline=(*AMBER, 255), width=5); h.text((U3[0], U3[1] + 110), say("second chip", "第二块芯片"), font=K.F(38), fill=(176, 84, 0, 255), anchor="mm")
            if gate:
                p = U4; c = (236, 60, 46) if cut else AMBER; r = 24 + 14 * max(0., 1 - abs(t - T["cut"] - .2) / .35); h.rounded_rectangle((p[0] - r, p[1] - r, p[0] + r, p[1] + r), 6, fill=(255, 255, 255, 255), outline=(*c, 255), width=6)
                if cut: h.line((p[0] - r * .6, p[1] - r * .6, p[0] + r * .6, p[1] + r * .6), fill=(*c, 255), width=8); h.line((p[0] + r * .6, p[1] - r * .6, p[0] - r * .6, p[1] + r * .6), fill=(*c, 255), width=8)
                h.rounded_rectangle((p[0] - 250, p[1] - 62, p[0] - 44, p[1] - 8), 12, fill=(255, 255, 255, 255), outline=(*c, 255), width=5); h.text((p[0] - 147, p[1] - 35), say("gate shut", "掐断") if cut else say("gate", "通路"), font=K.F(38), fill=(190, 40, 30, 255) if cut else (176, 84, 0, 255), anchor="mm")
            if not dead and not told and t > w(1, "board", "它再") - .2: v = ((t - .4) % .8) / .62; (dot(h, run(OUT1, v / .45) if v < .45 else run(OUT2, (v - .45) / .55), 13) if v < 1 and not (cut and v > .45) else None)
            if told: v = ((t - w(1, "computer", "电脑") - .5) % .5) / .45; (dot(h, run(IN, v), 13) if 0 < v < 1 else None)
            if hears: v = ((t - .4) % .8) / .5; (dot(h, run(HEAR, v), 13, (255, 206, 130), (140, 70, 0)) if v < 1 else None)
            y, pts = 672, []; h.rounded_rectangle((X0, 606, X0 + WI, 722), 12, fill=(250, 251, 250, 255), outline=(206, 208, 212, 255), width=3); h.text((X0 + 18, 630), say("heartbeat", "心跳"), font=K.F(30, 600), fill=(96, 98, 104, 255), anchor="lm")
            for X in range(X0 + 10, X0 + WI - 8, 3): u = (t - .4 - (X0 + WI - 10 - X) / 260); v = (u % .8); up = 0. if (w(3, "stop", "自己就停") - .9 < u + .4 < L[4]["start"] and t > w(3, "stop", "自己就停") - .9) or u < -.4 else (46 * math.exp(-((v - .05) / .022) ** 2) - 20 * math.exp(-((v - .11) / .025) ** 2) + 12 * math.exp(-((v - .24) / .05) ** 2)); pts.append((X, y + 14 - up))
            h.line(pts, fill=((150, 150, 156) if dead else K.GREENC) + (255,), width=6, joint="curve")
            if T["hit"] + .2 < t < L[7]["start"] - .1: h.rounded_rectangle((X0 - 6, 600, X0 + WI + 6, 728), 16, outline=(34, 140, 62, 255), width=10)
            im.alpha_composite(fade(o, k)); g = ImageDraw.Draw(im)
        if not dots and side > .9 and w(1, "path", "路线") - .2 < t < L[4]["start"]: [g.ellipse((p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6), fill=(120, 124, 134)) for p in (P(x) for x in self.path)]
        if ghost and T["part"] + .5 < t < L[7]["start"]: p = P((A.links(plan)["J6"] @ np.array([620., 0, 191, 1]))[:3]); K.label(g, p + [70, -70], say("the plan", "计划"), 42, (110, 114, 124), "lm")
        v = (t - T["hit"]) / .5
        if 0 < v < 1: from s05 import burst; burst(g, P((A.links(rows("wrong", HIT))["J6"] @ np.array([640., 0, 191, 1]))[:3]), v, r=90)
        if dots:                                                # 120 ways of going wrong, and what came of each
            late = t > L[12]["start"] - .2; n = 120 * go(t, T["dots"], T["dots"] + .9) if not late else 120; f = 13 * go(t, w(7, "thirteen", "13", "十三种") - .05, w(7, "thirteen", "13", "十三种") + .5) if not late else 13 - 9 * go(t, w(12, "four", "四种") - .1, w(12, "four", "四种") + .3) - 4 * go(t, w(12, "none", "零") - .1, w(12, "none", "零") + .2); rng = np.random.default_rng(5); order = list(rng.permutation(120))
            for i in range(120):
                if i >= n: continue
                x, y = 892 + 67 * (i % 15), 154 + 70 * (i // 15); bad = order.index(i) < round(f); c = K.REDC if bad else (34, 140, 62) if late or t > w(7, "thirteen", "13", "十三种") + .5 else (176, 178, 186); r = 27 if bad else 20; g.ellipse((x - r, y - r, x + r, y + r), fill=c)
            K.label(g, (866, 88), say("each dot: one way of going wrong, tried in the simulator", "每个点都是仿真里试过的一种故障"), 34, (96, 98, 104))
            if late or t > w(7, "thirteen", "13", "十三种"): K.label(g, (866, 756), say(f"{round(f)} hit something", f"撞了 {round(f)} 种"), 62, K.REDC if f > .5 else K.GREENC)
        if t > T["hop"]:                                        # the second chip hops onto the arm and doubles
            steps = [1, 2, 4, 8, 16, 32, 64, 102]; i = int((t - T["hop"] - .5) / .36); have = 0 if i < 0 else steps[min(i, 7)]; first = P((lk[self.at[0][0]] @ np.array([*self.at[0][1], 1]))[:3]); z = smooth((t - T["hop"]) / .5)
            if have == 0: p = U3 * (1 - z) + first * z - [0, 260 * math.sin(math.pi * z)]; guards.chip(g, p, 60 - 40 * z)
            for j in range(have): new = j >= (steps[i - 1] if 0 < i < 8 else 0) and i < 8; z = smooth(((t - T["hop"] - .5) - .36 * i) / .25) if new else 1.; on, x = self.at[j]; guards.chip(g, P((lk[on] @ np.array([*x, 1]))[:3]), 20 * z)
            if have: g.rounded_rectangle((1460, 84, 1850, 300), 18, fill=(255, 255, 255), outline=(96, 98, 104), width=6); K.label(g, (1490, 124), say("guards", "保护"), 42, (96, 98, 104)); K.label(g, (1490, 220), say(str(have), f"{have} 道"), say(116, 96), K.INK)
        K.slip(im, t, T["slip"], "electronics", *say(("What if?", "Try what can go wrong."), ("故障注入", "先在仿真里让板子把能犯的错都犯一遍")), by=("software", "master"), ticks=(T["slip"] - .45, T["slip"])); K.people(im, t, L, LEFT); return im
