"""Scene 11: one last question. The drawing scene 10 ends on, with the seven slips of the film on their ring; the DFMEA with five of its real lines (docs/dfmea.md: W9 before and after, W12, M5, W8, W10); the tool holder and the soldering iron, drawn first; the dark, and the card."""
import math, numpy as np; from functools import lru_cache; from PIL import Image, ImageDraw; import kit as K, jobs; from kit import go, smooth, said, Z, ZH
N, LEFT, TAIL = 11, {"mechanical", "making", "owner", "electronics"}, 6.4
MORE = {2: "1a"}                                            # a line that only the Mandarin script has: the capacitors were one too
GAP = {"1a": .12, 0: 2.3, 1: .35, 2: .5, 3: .9, 4: .4, 5: 1., 6: .5, 7: .8, 8: .8, 9: .9, 10: .7, 11: 2.4, 12: .55, 13: 1.9, 14: .9, 15: 2.3, 16: 2.5, 17: -.06}; SPEED = {11: 1.05}; FACE = {1: "mechanical-2", 2: "owner-2"}
GRN, RED = (34, 140, 62), (200, 48, 44); HOME = (-20, -60, -75, 0, 40, 0)
CARDS = (("master", 6, (300, 210, 1440, 932)), ("making", 0, (250, 60, 1370, 771)), ("mechanical", 1, (700, 170, 1700, 803)), ("mechanical", 2, (620, 50, 1640, 696)), ("electronics", 3, (30, 50, 1150, 759)), ("owner", 4, (812, 90, 1917, 790)), ("software", 5, (520, 20, 1404, 580)))      # whose, which picture, which part of it
PLACE = [(262, 640), (262, 388), (508, 160), (960, 128), (1412, 160), (1658, 388), (1658, 640)]
CREDITS = ("AI 娘形象为同人二创，友情客串，与各家公司无关，也不代表本项目实际用了哪家模型。", "形象设计：ZipZipPipe；DeepSeek 鲸鱼娘原角色“溟月”：上善无形；Gemini 娘：上善无形、ZipZipPipe", "绘图模型：aiseaK、HermitST、Aetherlyn、Ptilopsism、Nopsil　　非商用")
def times(L):
    w = lambda i, *x, **k: said(L, i, *x, **k); e = L[15]["end"]; return dict(cards=L[0]["start"] - .1, caught=w(2, "caught", "换个人") - .1, pen=L[3]["start"] - .5, ran=w(4, "ran", "我就管") - .2, list=w(6, "one", "1", "都列") - .55, name=w(6, "dfmea", "fmea", "DFMEA") - .05, lock=L[7]["start"] - .45, S=w(7, "sever", "严重") - .05, O=w(7, "occur", "频度") - .05, D=w(7, "detect", "探测") - .05, times=w(7, "multip", "一乘") - .05, rpn=w(7, "rpn", "RPN") - .05, old=w(8, "56", "fifty", "五十六") - .05, change=w(8, "changed", "换了") - .1, again=w(8, "again", "重新") - .1, less=w(8, "28", "twenty", "二十八") - .05, line=w(9, "brought", "带出来") - .1, out=w(9, "leave", "漏装") - .05, miss=w(9, "nobody", "照样") - .05, more=w(9, "80", "eighty", "八十") - .05, count=w(10, "count", "垫子数") - .05, see=w(10, "changes", "逼着") - .7, there=w(10, "changes", "逼着") - .15, back=w(10, "and", "图一改") - .05,
                blank=L[11]["start"] - .7, hold=L[12]["start"] + .1, iron=L[14]["start"] + .3, grow=L[15]["start"] - .1, dark=e + 1.2, click=e + 1.75, card=L[17]["end"] + .04)
def HARD(t, L): return t > times(L)["dark"] - .5         # the dark, the click, the card
def sounds(L, put):
    T = times(L); w = lambda i, *x, **k: said(L, i, *x, **k); n = len(CARDS); [put(T["cards"] + .33 * k + .12, "knock", .45) for k in range(n)]; [put(L[1]["start"] + .05 + .25 * k, "tick", 2.3) for k in (0, 1)]; put(w(2, "me", "算"), "tick", 2.3); [put(T["caught"] + .07 * k, "tick", 1.8) for k in range(n)]; put(T["ran"], "paper", .8); put(T["list"] + .1, "paper", 1.1); [put(T["list"] + .5 + .09 * k, "tick", 1.) for k in range(4)]
    [put(T[k], "tick", 2.) for k in ("name", "S", "O", "D", "times", "there", "back")]; [put(T[k], "stamp", .55) for k in ("rpn", "more")]; put(T["less"], "tick", 2.3); put(T["change"], "paper", .8); put(T["line"], "paper", .8); put(T["out"], "click", 1.2); [put(T["count"] + .1 + .24 * k, "tick", 2.) for k in range(3)]; put(T["blank"], "paper", 1.2); [put(a + .16 * k, "paper", .28) for a, m in ((T["hold"], 9), (T["iron"], 9)) for k in range(m)]; put(T["grow"] + .1, "paper", .8); put(T["click"], "click", 2.6); put(T["card"], "stamp", 1.1)
def ell(cx, cy, rx, ry, a=0, b=360, n=40): return [(cx + rx * math.cos(math.radians(q)), cy + ry * math.sin(math.radians(q))) for q in np.linspace(a, b, n)]
def drum(cx, top, bot, r, e=.22): return [ell(cx, top, r, r * e), [(cx - r, top), (cx - r, bot)], ell(cx, bot, r, r * e, 180, 0), [(cx + r, bot), (cx + r, top)]], [*ell(cx, top, r, r * e, 180, 360), *ell(cx, bot, r, r * e, 0, 180)]
def holder(x, y, z=1.):
    """The tool holder of scene 3 by its outline: taper, flange, body, cutter. Lines to draw, and the white behind them. (x, y) is the cutter's tip."""
    L, W = [], []
    for a, b, r in ((-210, 0, 26), (-420, -210, 62), (-470, -420, 92), (-620, -470, 58)): l, w = drum(x, y + a * z, y + b * z, r * z); L = l + L; W.append(w)
    return L, W
def iron(x, y, a, z=1.):
    u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); n = np.array([-u[1], u[0]]); q = lambda s, k: tuple(np.array([x, y], float) + z * (u * s + n * k)); tip = [q(0, 0), q(44, 10), q(44, -10), q(0, 0)]; rod = [q(44, 12), q(190, 15), q(190, -15), q(44, -12), q(44, 12)]; grip = [q(190, 27), q(215, 34), q(450, 33), q(470, 20), q(470, -20), q(450, -33), q(215, -34), q(190, -27), q(190, 27)]; wire = [q(470 + 9 * k, 26 * math.sin(k / 3.2)) for k in range(34)]; return [tip, rod, grip, [q(240, 34), q(240, -34)], [q(262, 34), q(262, -34)], wire], [tip, rod, grip]
def draw(g, lines, k, colour=K.INK, wide=7):
    """Draws the first part k of these lines; gives the place of the pencil."""
    D = [np.linalg.norm(np.diff(np.array(l), axis=0), axis=1) for l in lines]; left = k * sum(d.sum() for d in D); at = lines[0][0]
    for l, d in zip(lines, D):
        if left <= 0: break
        P = [l[0]]
        for a, b, s in zip(l, l[1:], d):
            if left <= 0: break
            v = min(1., left / max(s, 1e-6)); P.append(tuple(np.array(a) * (1 - v) + np.array(b) * v)); left -= s
        g.line(P, fill=colour, width=wide, joint="curve"); at = P[-1]
    return at
def pencil(g, p, c, z=1.):
    p = np.array(p, float); u = np.array([.62, -.78]); n = np.array([.78, .62]); q = lambda s, k: tuple(p + z * (u * s + n * k)); g.polygon([tuple(p), q(46, 15), q(46, -15)], fill=(238, 208, 160), outline=K.INK); g.polygon([tuple(p), q(16, 5), q(16, -5)], fill=K.INK); g.polygon([q(46, 15), q(300, 15), q(300, -15), q(46, -15)], fill=c, outline=K.INK, width=4); g.polygon([q(300, 15), q(330, 15), q(330, -15), q(300, -15)], fill=(226, 130, 130), outline=K.INK, width=4)
class Scene:
    def __init__(self):
        import draw as d, arm3d as A; self.d, self.A = d, A; self.s = d.Stage(K.W_, K.H_); self.arm = A.Arm(); self.rack = jobs.Job("film/print/3 take the hot tool", ["world", "hotend", "touch probe"]); self.grip = jobs.Job("film/job/with-skin/take gripper", ["gripper", "gripper, finger +, itself", "gripper, finger -, itself"]); self.back = jobs.Job("film/print/4 put the hot tool back", []); z = np.load(jobs.S / "film/print/4 put the hot tool back/path.npz"); self.n = len(z["t_s"]); self.q0 = np.array([z[f"J{j}_deg"][self.n - 2] for j in range(1, 7)]); self.pic = []
        for who, k, box in CARDS:
            im = Image.open(K.SHOTS / (f"card-{k}.png" if k else "cutter-hits.png")).convert("RGB")
            self.pic.append(im.crop(box).resize((312, 198), Image.LANCZOS))
        self.lock = {n: Image.open(K.SHOTS / f"lock-{n}.png").convert("RGB").crop(b) for n, b in (("old", (620, 320, 1300, 900)), ("new", (70, 190, 850, 830)), ("pad", (70, 190, 850, 830)))}
        self.real = self.sheet_arm(0.); self.end = self.sheet_arm(1.)
    def pose(self, q, ink, others, line=2., alpha=1.):
        s, A = self.s, self.A; s.flat = ink; mix = lambda b, n, c: tuple(np.array(c) * (1 - ink) + np.ones(3) * ink); at = A.links(q)
        for n, m, c, on, kind in self.arm.things: s.put("arm " + n, m, mix(0, 0, c), at[on], alpha, line)
        s.flat = 1.; white = lambda b, n, c: (1., 1., 1.)
        self.rack.put(s, 0, others, line=1.3, look=white, hide=lambda b, n: b == "hotend"); self.grip.put(s, 0, others, line=1.3, look=white); M = self.back.place("hotend", self.n - 2)
        for key, m, c, b, n in self.rack.it:
            if b == "hotend": s.put(key, m, (1., 1., 1.), M, others, 1.3)
        s.flat = ink
    def sheet_arm(self, ink):
        """The arm as the last drawing has it, and where its shoulder and its wrist are in it."""
        self.pose(HOME, ink, 0., 2.4); self.s.look((130, 20, 290), (1, -.9, .5), high=880); im = Image.fromarray(self.s.shot()).convert("RGB"); at = self.A.links(HOME); P = lambda on, p: self.s.where((at[on] @ np.r_[p, 1])[:3]); J = {j["name"]: j["output_face"] for j in self.A.J}; self.shoulder, self.hand = P("J1", J["J2"]), P("J5", J["J6"]); return im
    def frame(self, t, L):
        T = times(L)
        if t >= T["card"]: return self.card(t, T)
        if t >= T["dark"]: return self.dark(t, L, T)
        im = self.sheet(t, L, T) if t >= T["blank"] + .5 else self.table(t, L, T)
        if T["blank"] <= t < T["blank"] + .5: im = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, (255, 255, 255)), smooth((t - T["blank"]) / .45)).convert("RGBA")
        K.note(ImageDraw.Draw(im)); K.people(im, t, L[:16] + L[18:], LEFT); v = go(t, T["dark"] - .35, T["dark"]); return Image.blend(im.convert("RGB"), Image.new("RGB", im.size, (12, 12, 14)), v) if v > 0 else im
    def table(self, t, L, T):
        s = self.s; w = lambda i, *x, **k: said(L, i, *x, **k); u = smooth(t / 2.1); q = self.q0 * (1 - u) + np.array(HOME) * u; real = go(t, T["pen"], T["pen"] + .7); aside = go(t, T["list"] - .1, T["list"] + .5); gone = go(t, T["lock"], T["lock"] + .35) * (1 - go(t, T["see"], T["see"] + .4))
        if gone < 1:
            self.pose(q, 1 - real, 1 - go(t, .2, 1.3)); a0 = math.radians(-18); v = np.array([math.cos(a0), math.sin(a0), .49]) * (1 - u) + np.array([1, -.9, .5]) * u; turn = math.radians(7 * max(0., t - 2.1) / 10) if t > 2.1 else 0; v = np.array([v[0] * math.cos(turn) - v[1] * math.sin(turn), v[0] * math.sin(turn) + v[1] * math.cos(turn), v[2]]); right = np.array([-v[1], v[0], 0]) / math.hypot(v[0], v[1]); s.look(np.array([330., 30, 210]) * (1 - u) + np.array([130., 20, 340 - 100 * aside]) * u + right * 420 * aside, v, high=1200 * (1 - u) + 1420 * u - 340 * aside); im = K.canvas(s.shot())
        else: im = K.paper()
        g = ImageDraw.Draw(im)
        if gone > 0: im = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, (255, 255, 255)), gone).convert("RGBA") if gone < 1 else im; g = ImageDraw.Draw(im)
        show = 1 - go(t, T["list"] - .5, T["list"] - .1); dim = go(t, T["pen"] - .1, T["pen"] + .4)
        if show > 0:                                           # the ring, and on it what each was wrong about
            k = go(t, 1.5, 2.3) * show; o = Image.new("RGBA", im.size, (0, 0, 0, 0)); h = ImageDraw.Draw(o); h.arc((960 - 700, 510 - 385, 960 + 700, 510 + 385), 90, 90 + 360 * go(t, 1.2, 2.5), fill=(150, 150, 158, 255), width=13); im.alpha_composite(self.fade(o, show * (1 - .65 * dim)))
            for j, ((who, _, _), (x, y)) in enumerate(zip(CARDS, PLACE)):
                a = T["cards"] + .33 * j; k = smooth((t - a) / .25)
                if k <= 0: continue
                hot = (who == "mechanical" and L[1]["start"] + .25 * (j - 2) < t < L[2]["start"] - .1) or (who == "owner" and w(2, "me", "算") - .05 < t < w(2, "normal", "怎么说")); z = (1.5 - .5 * k) * (1.16 if hot else 1.); c = self.slip(j, t > T["caught"] + .07 * j, hot); c = c.resize((int(c.width * z), int(c.height * z)), Image.LANCZOS) if abs(z - 1) > .01 else c; im.alpha_composite(self.fade(c, k * show * (1 - .8 * dim)), (int(x - c.width / 2), max(0, int(y - c.height / 2))))
            g = ImageDraw.Draw(im)
        if T["pen"] + .2 < t < T["list"]:                       # what the owner drew of it, and what they did
            k = go(t, T["pen"] + .2, T["pen"] + .6) * show; o = Image.new("RGBA", im.size, (0, 0, 0, 0)); h = ImageDraw.Draw(o); h.rounded_rectangle((1310, 250, 1830, 480), 20, fill=(255, 255, 255), outline=K.COLOUR["owner"], width=7); h.text((1350, 305), Z("drawn by the owner", "负责人画的"), font=K.F(36, 600), fill=K.GREY, anchor="lm"); h.text((1350, 400), Z("0 lines", "0 根线"), font=K.F(104, 800), fill=K.INK, anchor="lm"); pencil(h, (1712, 458), (206, 208, 214), .6)
            r = go(t, T["ran"], T["ran"] + .9)
            if r > 0:
                x0, x1, y0 = 1310, 1830, 590; h.rounded_rectangle((1310, 520, 1830, 800), 20, fill=(255, 255, 255), outline=K.COLOUR["owner"], width=7)
                for a, b, c, row in ((0, .26, "mechanical", 0), (.10, .36, "electronics", 1), (.22, .40, "making", 2), (.47, .74, "mechanical", 0), (.52, .78, "software", 1), (.62, .82, "making", 2), (.89, 1., "software", 1)): e = min(b, r); X = lambda q: 1350 + 440 * q; h.rounded_rectangle((X(a), y0 + 54 * row, X(e), y0 + 54 * row + 38), 9, fill=K.COLOUR[c]) if e > a + .03 else None
                for a in (.43, .855): x = 1350 + 440 * a; (h.line((x, y0 - 14, x, y0 + 170), fill=K.COLOUR["owner"], width=8), K.tick(h, x - 18, y0 - 22, K.COLOUR["owner"], .7, 17)) if r > a else None
            im.alpha_composite(self.fade(o, k))
        if gone > 0: self.locks(im, t, T, gone)
        if t > T["list"]: self.dfmea(im, t, T)
        return im
    def fade(self, im, a): return im if a >= .995 else Image.merge("RGBA", (*im.split()[:3], im.getchannel("A").point(lambda v: int(v * max(a, 0)))))
    @lru_cache(64)
    def slip(self, j, ok, hot):
        who = CARDS[j][0]; c = Image.new("RGBA", (400, 290), (0, 0, 0, 0)); g = ImageDraw.Draw(c); g.rectangle((38, 46, 364, 258), fill=(190, 190, 196, 150)); c.paste(self.pic[j], (34, 42)); g.rectangle((28, 36, 351, 245), outline=K.COLOUR[who], width=14 if hot else 9); sp = K.seats.sprite(who, 118, False); c.alpha_composite(sp, (276, 168))
        if ok: g.rectangle((44, 180, 100, 236), fill=(255, 255, 255), outline=K.INK, width=4); K.tick(g, 50, 204, GRN, .9, 15)
        return c
    def locks(self, im, t, T, k):
        """What is being scored: the old lock, the new one, the new one with a pad left out, and its pads counted."""
        new, out, full = go(t, T["change"], T["change"] + .4), go(t, T["out"], T["out"] + .3), go(t, T["count"] - .1, T["count"] + .15); gap = out * (1 - full); o = Image.new("RGBA", (720, 800), (255, 255, 255, 255)); at = lambda p: (15 + p[0] * .885, 170 + p[1] * .885)
        flange = Image.blend(self.lock["new"], self.lock["pad"], gap) if gap > 0 else self.lock["new"]; c = Image.new("RGB", (720, 800), (255, 255, 255)); c.paste(flange.resize((690, 566), Image.LANCZOS), (15, 170)); b = Image.new("RGB", (720, 800), (255, 255, 255)); b.paste(self.lock["old"].resize((680, 580), Image.LANCZOS), (20, 150)); o = Image.blend(b, c, new).convert("RGBA"); g = ImageDraw.Draw(o)
        name, tone = (Z("one pad left out", "少装了一块垫子"), RED) if gap > .5 else (Z("the new lock", "新锁"), GRN) if new > .5 else (Z("the old lock", "老锁"), K.GREY); g.text((360, 66), name, font=K.F(50), fill=tone, anchor="mm")
        for j, p in enumerate(((139, 238), (648, 196), (441, 548))):
            v = smooth((t - T["count"] - .1 - .24 * j) / .15)
            if v > 0: x, y = at(p); r = 36 * (1.5 - .5 * v); g.ellipse((x - r, y - r, x + r, y + r), fill=GRN, outline=(255, 255, 255), width=5); g.text((x, y), str(j + 1), font=K.F(44, 800), fill=(255, 255, 255), anchor="mm")
        im.paste(Image.blend(im.crop((0, 40, 720, 840)).convert("RGB"), o.convert("RGB"), k), (0, 40))
    def dfmea(self, im, t, T):
        """The sheet as an engineer knows it. The figures come as they are named; what is spoken of is lit."""
        k = go(t, T["list"], T["list"] + .45); dx = int(1230 * (1 - k)); g = ImageDraw.Draw(im); C = {"S": 1372 + dx, "O": 1512 + dx, "D": 1656 + dx, "RPN": 1800 + dx}; x0, x1 = 730 + dx, 1892 + dx; soft = (186, 186, 194)
        g.rectangle((x0 + 12, 68, x1 + 12, 842), fill=(214, 214, 218)); g.rectangle((x0, 56, x1, 830), fill=(255, 255, 255), outline=K.INK, width=6); g.text((x0 + 34, 104), "DFMEA", font=K.F(62, 800), fill=K.INK if t > T["name"] else soft, anchor="lm"); g.text((x0 + 34, 166), Z("failure mode", "失效模式"), font=K.F(30, 600), fill=K.GREY, anchor="lm"); g.line((x0 + 20, 200, x1 - 20, 200), fill=(206, 206, 212), width=3)
        for n, word, q in (("S", Z("severity", "严重度"), "S"), ("O", Z("occurrence", "频度"), "O"), ("D", Z("detection", "探测度"), "D"), ("RPN", Z("risk priority\nnumber", "风险顺序数"), "rpn")): on = t > T[q]; g.text((C[n], 96), n, font=K.F(58, 800), fill=K.INK if on else soft, anchor="mm"); g.multiline_text((C[n], 160), word, font=K.F(25, 600), fill=K.INK if on else soft, anchor="mm", align="center", spacing=1)
        big = lambda q: 1 + .45 * max(0., 1 - (t - q) / .22); new, act, less, line, more, count, done = (go(t, T[q], T[q] + .3) for q in ("again", "change", "less", "line", "more", "count", "see")); num = lambda x, y, v, size, c, q=-9., w=800: g.text((x, y), str(v), font=K.F(int(size * big(q)), w), fill=c, anchor="mm") if t > q else None
        ROW = (("W9", Z("Tool falls: lock not quite shut", "工具没锁紧掉下来了")), ("W12", Z("One pad left out of the new lock", "新锁漏装一块垫子")), ("", Z("Tool hits something hard, at speed", "工具高速撞上硬物"), 7, 3, 3), ("", Z("Power out longer than the battery lasts", "停电时间超出电池续航"), 5, 2, 5), ("", Z("A plug works loose inside the arm", "臂内插头松脱"), 4, 2, 1)); y = 252.; i = 0
        for r in ROW:
            first, second = r[0] == "W9", r[0] == "W12"; h = 84. * (line if second else 1) + 52 * ((act if first else count) if r[0] else 0)
            if second and line < .6: y += h; continue
            i += 1
            if t < T["list"] + .42 + .09 * (i if i < 2 or line < .6 else i - 1): y += h; continue
            lit = (first and T["lock"] < t < T["line"]) or (second and t < T["see"]); c = K.INK if lit else (96, 96, 104); more_h = 52 * (act if first else count) if r[0] else 0
            if lit: g.rounded_rectangle((x0 + 14, y - 40, x1 - 14, y + 40 + more_h), 12, fill=(226, 237, 250))
            g.text((x0 + 34, y), r[1], font=K.F(33 if lit else 30, 700 if lit else 500), fill=c, anchor="lm")
            if more_h > 40: g.text((x0 + 34, y + 52), Z("Action: new lock, the wrist feels it tighten", "措施：换新锁并用扭矩判断锁没锁紧") if first else Z("Action: count the pads, pull by hand", "措施：数一遍垫子再用手拽一下工具"), font=K.F(31, 700), fill=GRN, anchor="lm")
            if first:
                num(C["S"], y, 7, 44, c, T["S"]); num(C["O"], y, 2, 44, c, T["O"])
                if t > T["again"]: num(C["D"] - 30, y, 4, 36, soft, w=600); g.line((C["D"] - 48, y, C["D"] - 12, y), fill=RED, width=5); num(C["D"] + 26, y, 2, 50, GRN, T["again"])
                else: num(C["D"], y, 4, 44, c, T["D"])
                if t > T["less"]: num(C["RPN"] - 40, y, 56, 36, soft, w=600); g.line((C["RPN"] - 68, y, C["RPN"] - 12, y), fill=RED, width=5); num(C["RPN"] + 32, y, 28, 54, GRN, T["less"])
                else: num(C["RPN"], y, 56, 58 * (1 + .25 * math.sin(math.pi * min(max((t - T["old"]) / .5, 0), 1))), RED, T["rpn"])
                if t < T["again"]: [g.text(((C[a] + C[b]) / 2, y), q, font=K.F(38, 700), fill=K.GREY, anchor="mm") for a, b, q in (("S", "O", "×"), ("O", "D", "×"), ("D", "RPN", "="))] if t > T["times"] else None
            elif second: num(C["S"], y, 5, 44, c); num(C["O"], y, 2, 44, c); num(C["D"], y, 8, 44, c, T["miss"]); num(C["RPN"], y, 80, 58, RED, T["more"])
            elif t > T["rpn"] + .1 * i: [num(C[n], y, v, 34, (128, 128, 136), w=600) for n, v in (("S", r[2]), ("O", r[3]), ("D", r[4]), ("RPN", r[2] * r[3] * r[4]))]
            y += h
        for q, P in (("there", [(724, 190), (640, 120), (520, 96), (420, 128), (372, 210)]), ("back", [(470, 786), (540, 824), (620, 826), (680, 800), (718, 742)])):      # round it goes: the list changes the arm, the arm changes the list
            v = go(t, T[q], T[q] + .5)
            if v <= 0: continue
            P = np.array(P, float); f = np.linspace(0, v, 40); f2 = [tuple(sum(math.comb(4, m) * (1 - z) ** (4 - m) * z ** m * P[m] for m in range(5))) for z in f]; g.line(f2, fill=K.COLOUR["master"], width=18, joint="curve"); e, d = np.array(f2[-1]), np.array(f2[-1]) - np.array(f2[-5]); d = d / max(np.linalg.norm(d), 1e-6); n = np.array([-d[1], d[0]]); g.polygon([tuple(e + d * 40), tuple(e + n * 30 - d * 4), tuple(e - n * 30 - d * 4)], fill=K.COLOUR["master"])
    def sheet(self, t, L, T):
        """An empty sheet: the tool holder, then the soldering iron, and the arm grows round the two."""
        im = K.paper(); g = ImageDraw.Draw(im); hx, hy = self.hand[0] + 20, self.hand[1] - 20; sx, sy = self.shoulder[0] - 46, self.shoulder[1] + 4; HL, HW = holder(hx, hy, .74); IL, IW = iron(sx, sy, 158, 1.05); a, b = go(t, T["hold"], T["hold"] + 1.7), go(t, T["iron"], T["iron"] + 1.7); r = smooth((t - T["grow"]) / 1.5) * 1250
        if r > 5: m = Image.new("L", im.size, 0); h = ImageDraw.Draw(m); [h.ellipse((x - r, y - r, x + r, y + r), fill=255) for x, y in ((hx, hy), (sx, sy))]; im.paste(self.end, (0, 0), m); g = ImageDraw.Draw(im)
        C1, C2 = K.COLOUR["making"], K.COLOUR["owner"]
        if a > 0: [g.polygon(w, fill=(255, 255, 255)) for w in HW] if a > .98 else None; p = draw(g, HL, a, C1 if r > 5 else K.INK, 8); pencil(g, p, C1) if a < 1 else None
        if b > 0: [g.polygon(w, fill=(255, 255, 255)) for w in IW] if b > .98 else None; p = draw(g, IL, b, C2 if r > 5 else K.INK, 8); pencil(g, p, C1) if b < 1 else None
        if t < T["hold"]: pencil(g, (HL[0][0][0] + 30 * math.sin(t * 2.4), HL[0][0][1] - 30 + 14 * math.sin(t * 3.1)), C1)
        return im
    def dark(self, t, L, T):
        """Two voices and a click."""
        im = Image.new("RGBA", (K.W_, K.H_), (12, 12, 14, 255)); g = ImageDraw.Draw(im)
        for i, x in ((16, 560), (17, 1190)):
            l = L[i]
            if t > l["start"] - .08: f = K.F(64); ws = l["text"].split(); W = int(max(f.getlength(l["text"]), K.seats.tag_wide(l["who"], 34))) + 90; g.rounded_rectangle((x, 426, x + W, 576), 26, fill=(12, 12, 14), outline=K.COLOUR[l["who"]], width=7); K.seats.tag(g, x + 34, 426, l["who"], 34); g.text((x + 45, 510), l["text"], font=f, fill=(244, 244, 246), anchor="lm")
        if T["click"] < t < T["click"] + .18: g.ellipse((954, 690, 966, 702), fill=(255, 220, 120))
        return im
    def card(self, t, T):
        u = t - T["card"]; im = K.paper(); g = ImageDraw.Draw(im); b = Image.blend(self.end, self.real, go(u, 1.2, 2.6)).resize((1440, 810), Image.LANCZOS).crop((330, 20, 1110, 800)); im.paste(b, (1130, 150)); g = ImageDraw.Draw(im); g.text((130, 400), "OpenMechArm", font=K.F(132, 800), fill=K.INK, anchor="lm"); g.text((134, 540), Z("Part 2: manufacturing,", "下一集：制造、测试、验证"), font=K.F(62), fill=K.COLOUR["master"], anchor="lm"); g.text((134, 622), Z("first tests and verification", ""), font=K.F(62), fill=K.COLOUR["master"], anchor="lm"); [g.text((134, 850 + 36 * i), s, font=K.F(23, 500), fill=K.GREY, anchor="lm") for i, s in enumerate(Z((), CREDITS))]; v = go(t, T["card"] + 5.1, T["card"] + 6.1); return Image.blend(im.convert("RGB"), Image.new("RGB", im.size, (12, 12, 14)), v) if v > 0 else im
