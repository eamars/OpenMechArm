"""Scene 7: a hundred and two guards. The arm at work under its guards, a computer screen that stops it, three questions, and the owner's own box of capacitors."""
import math, numpy as np; from PIL import Image, ImageDraw; import kit as K, guards, wires; from kit import go, smooth, said, Z
N, LEFT = 7, {"electronics", "software"}
def TAIL(L): return 3.6
GAP = {0: .35, 1: 4.6, 2: .3, 3: .5, 4: .45, 5: .25, 6: .9, 7: .9, 8: .7, 9: 1.7, 10: 5.8, 11: .55}; SPEED = {3: 1.08, 5: 1.06}; FACE = {1: "owner-2"}
AMBER = (236, 122, 20); THREE = Z(("hurts", "burns", "tell"), ("伤人", "着火", "不吭声"))
def times(L):
    w = lambda i, *x, **k: said(L, i, *x, **k); e = L[0]["end"]; return dict(in1=e + .9, out=e + 2.1, in2=e + 3.3, fly=w(5, THREE[0]) - .1, fall=w(6, "out", "拆了") - .2, slip=L[9]["end"] + 1.3, ring=L[9]["end"] + 3.3, flash=w(10, "breaks", "断了"), k1=L[11]["start"] + .05, k2=L[11]["end"] + .5, open=L[11]["end"] + 1.2)
def sounds(L, put):
    T = times(L); put(T["in1"], "click", 1.2); put(T["in1"] + .06, "bad", .8); put(T["out"], "click", .8); put(T["in2"], "click", 1.2); put(T["in2"] + .06, "bad", .9); put(T["slip"], "stamp"); put(T["ring"] + 1.35, "clunk", .8); put(T["flash"], "click", 1.4); put(T["k1"], "knock", 1.); put(T["k2"], "knock", 1.); put(T["open"] + .5, "clunk", .8)
    for i, q in enumerate(THREE): put(said(L, 5, q), "tick", 2.5)
    for k in range(9): put(T["fall"] + .07 * k, "tick", 1.2)
    put(said(L, 8, "alive", "有电"), "beep", .8); put(said(L, 8, "dead", "黑了"), "bad", .8); put(L[8]["end"] + .55, "paper", 1.)
def hand(g, x, y, s, c): [g.rounded_rectangle((x + a * s, y - h * s, x + (a + 15) * s, y + 20 * s), int(7 * s), fill=c) for a, h in ((-34, 44), (-16, 60), (2, 62), (20, 48))]; g.rounded_rectangle((x - 34 * s, y - 6 * s, x + 35 * s, y + 58 * s), int(18 * s), fill=c); g.line((x + 30 * s, y + 34 * s, x + 54 * s, y + 2 * s), fill=c, width=int(17 * s))
def flame(g, x, y, s, c): g.polygon([(x + a * s, y + b * s) for a, b in ((0, -66), (14, -38), (34, -14), (42, 16), (32, 44), (8, 60), (-12, 60), (-34, 44), (-42, 14), (-30, -10), (-18, 2), (-16, -24))], fill=c); g.polygon([(x + a * s, y + b * s) for a, b in ((0, -10), (14, 14), (16, 36), (4, 52), (-8, 52), (-18, 36), (-12, 16))], fill=(255, 255, 255))
def eye(g, x, y, s, c): g.arc((x - 56 * s, y - 50 * s, x + 56 * s, y + 34 * s), 15, 165, fill=c, width=int(11 * s)); [g.line((x + 44 * s * math.cos(a), y - 8 * s + 42 * s * math.sin(a), x + 64 * s * math.cos(a), y - 8 * s + 66 * s * math.sin(a)), fill=c, width=int(9 * s)) for a in (.55, 1.05, 1.57, 2.1, 2.6)]
class Scene:
    def __init__(self):
        import draw as d, arm3d as A; self.d, self.A = d, A; self.s = d.Stage(K.W_, K.H_); self.arm = A.Arm(); self.at = guards.places(self.arm); self.loom = wires.Loom(("CAN A, J1 to J2",)); self.broken = self.loom.way
    def work(self, t):
        """The job: to and fro over the bench, at its own time, which stands still while it is stopped."""
        a = t * .9; return np.array([-20 + 34 * math.sin(a), -75 + 13 * math.cos(a * 1.1) , -70 - 12 * math.sin(a * .8), 20 * math.sin(a * .7), 55 + 12 * math.cos(a), 0.])
    def frame(self, t, L):
        d, s, A = self.d, self.s, self.A; T = times(L); w = lambda i, *x, **k: said(L, i, *x, **k); im = None
        plugged = T["in1"] < t < T["out"] or T["in2"] < t < L[5]["start"]; own = np.interp(t, *zip((0, 0), (.3, .0), (T["in1"], T["in1"] - .3), (T["out"], T["in1"] - .3), (T["in2"], T["in1"] - .3 + T["in2"] - T["out"]), (L[5]["start"], T["in1"] - .3 + T["in2"] - T["out"]), (999, 999 - L[5]["start"] + T["in1"] - .3 + T["in2"] - T["out"])))
        start = np.array([-20, -75, -70, 0, 55, 0.]); k0 = go(t, .2, 1.1); q = start * (1 - k0) + self.work(own) * k0
        paper = L[7]["start"] - .35 < t < L[9]["start"] - .12; close = go(t, T["ring"] + 2.1, T["flash"] - .1) if t > T["ring"] else 0.; q = q * (1 - close) + np.array([0, -70, -66, 0, 30, 0.]) * close
        if paper: im = self.owners(t, L, T); K.people(im, t, L, LEFT); return im
        off = go(t, T["open"], T["open"] + 1.2); turn = math.radians(318 - 92 * close); wide, near = np.array([60., 20, 300]), np.array([-20., -30, 190]); A.bench(s, 1., (-420, -620), (900, 620)); lk = A.links(q); lift = {}
        for n, m, c, on, kind in self.arm.things:
            M, a = lk[on], 1.
            if kind == "skin" and "shoulder" in n and on == "J1": M = d.shift(-170 * off, -150 * off, 60 * off) @ M; a = 1 - .86 * go(t, T["flash"] - .6, T["flash"] - .2) * (1 - go(t, T["k1"] - .7, T["k1"] - .35))
            s.put("arm " + n, m, c, M, a, 2.)
        inside = close > .6; self.loom.put(s, lk, 1. if inside else 0., colour=d.RED if t > T["flash"] else wires.HOT, links=("bench", "J1")); self.loom.computer(s, 1.)
        s.look(wide * (1 - close) + near * close, (math.cos(turn), math.sin(turn), .44 + .06 * close), high=860 * (1 - close) + 330 * close); im = K.canvas(s.shot()); g = ImageDraw.Draw(im); K.note(g); P = lambda p: np.array(s.where(p)); home = [P((lk[on] @ np.array([*x, 1]))[:3]) for on, x in self.at]
        # the guards: where each sits, then the sign it goes to, or off the arm
        signs = [(300, 190), (300, 400), (300, 610)]; names = Z(("hurts somebody", "burns", "tells nobody"), THREE); fl = [w(5, q_) - .15 for q_ in THREE]; gone = t > T["ring"] - .2 or close > 0
        if t > T["fly"] - .2 and t < L[6]["end"] + .8:
            for i, ((x, y), draw, nm) in enumerate(zip(signs, (hand, flame, eye), names)):
                z = go(t, fl[i] - .15, fl[i] + .15)
                if z > 0: g.rounded_rectangle((x - 230, y - 92, x + 230, y + 92), 18, fill=(255, 255, 255), outline=(96, 98, 104), width=6); draw(g, x - 150, y - 4, .98 * z, K.REDC if i == 0 else AMBER if i == 1 else (70, 74, 84)); K.label(g, (x - 74, y), nm, 38)
        if not gone:
            seen = 102 if t < L[6]["start"] else 0; rng = np.random.default_rng(4); mix_ = list(rng.permutation(102)); stop = 41
            for j in range(102):
                sg = guards.SIGNS[mix_[j]]; p, r, lit = home[j], 20, (70, 220, 120)
                if plugged and j == stop: continue
                if t > T["fly"] - .2:
                    if sg:
                        i = ("hand", "flame", "eye").index(sg); z = smooth((t - fl[i] - .006 * mix_[j]) / .55); x, y = signs[i]; to = np.array([x - 205 + 16 * (mix_[j] % 27), y + 74.]); p = p * (1 - z) + to * z - [0, 130 * math.sin(math.pi * z)]; r = 20 - 13 * z
                    elif t > L[6]["start"]: z = max(0., t - T["fall"] - .05 * (mix_[j] % 18)); p = p + [0, 1500 * z * z]; lit = (70, 75, 80); r = 24
                if p[1] < 1100 and not (t > L[6]["end"] + .8): guards.chip(g, p, r, lit)
            if plugged and t < T["fly"]: guards.chip(g, home[stop], 52, (250, 60, 50))
            if t < L[3]["end"] + .2: g.rounded_rectangle((1460, 84, 1850, 300), 18, fill=(255, 255, 255), outline=(96, 98, 104), width=6); K.label(g, (1490, 124), Z("guards", "保护"), 42, (96, 98, 104)); K.label(g, (1490, 220), Z("102", "102 道"), Z(116, 96), K.INK)
            if L[6]["start"] - .1 < t < L[6]["end"] + .7: g.rounded_rectangle((1380, 84, 1850, 300), 18, fill=(255, 255, 255), outline=K.REDC, width=6); K.label(g, (1410, 124), Z("guards without a reason", "说不出道理的保护"), 36, (96, 98, 104)); K.label(g, (1410, 220), Z("18", "18 道"), Z(116, 96), K.REDC)
            if t > L[9]["start"] - .1 and t < T["slip"] - .2: p = np.array([960., 250]); z = smooth((t - L[9]["start"]) / .25); guards.chip(g, p, 84 * z * (1 + .05 * math.sin(t * 14)), edge=AMBER); K.label(g, p + [0, 140], Z("second chip", "第二块芯片"), 48, (190, 90, 6), "mm") if z > .9 else None
        # the computer screen with its plug
        if L[0]["end"] - .1 < t < T["fly"] - .1:
            z = go(t, L[0]["end"] - .1, L[0]["end"] + .5) * (1 - go(t, L[5]["start"], T["fly"] - .15)); x, y = -420 + 480 * z, 330; g.rounded_rectangle((x, y, x + 400, y + 250), 16, fill=(52, 56, 66), outline=K.INK, width=6); g.rectangle((x + 20, y + 20, x + 380, y + 212), fill=(150, 200, 236) if plugged else (92, 100, 116)); g.polygon([(x + 170, y + 250), (x + 230, y + 250), (x + 250, y + 300), (x + 150, y + 300)], fill=(52, 56, 66)); g.rounded_rectangle((x + 110, y + 296, x + 290, y + 314), 8, fill=(52, 56, 66))
            sock = P((-212, -2, 20)); far = sock + [-150, 30]; inn = lambda a: smooth((t - a + .22) / .22); k = inn(T["in1"]) * (1 - smooth((t - T["out"]) / .25)) if t < T["in2"] - .3 else inn(T["in2"]) * (1 - go(t, L[5]["start"], L[5]["start"] + .2)); pl = far * (1 - k) + (sock + [-44, 8]) * k; c0 = np.array([x + 400, y + 190.]); pts = [tuple((1 - u) ** 2 * c0 + 2 * u * (1 - u) * np.array([(c0[0] + pl[0]) / 2, max(c0[1], pl[1]) + 130]) + u * u * (pl - [34, 0])) for u in np.linspace(0, 1, 24)]
            if z > .9: g.line(pts, fill=(60, 62, 70), width=12, joint="curve"); g.rounded_rectangle((pl[0] - 42, pl[1] - 20, pl[0] + 14, pl[1] + 20), 8, fill=(60, 62, 70), outline=K.INK, width=3); g.rectangle((pl[0] + 14, pl[1] - 11, pl[0] + 40, pl[1] + 11), fill=(196, 198, 204), outline=K.INK)
            if plugged and z > .5: K.label(g, (960, 92), Z("STOPPED", "保护停机"), 76, K.REDC, "mm")
        # three questions
        if w(3, "bad", "严不") - .3 < t < L[5]["start"] + .1:
            for i, (q_, word) in enumerate(Z((("How bad?", "bad"), ("How likely?", "likely"), ("Would anybody see it?", "anybody")), (("严不严重？", "严不"), ("常不常见？", "常不"), ("看不看得出来？", "看不看")))):
                z = go(t, w(3, word) - .2, w(3, word) + .1)
                if z > 0: x, y = 1310, 350 + 124 * i; g.rounded_rectangle((x, y, x + 540, y + 100), 16, fill=(255, 255, 255), outline=K.COLOUR["owner"], width=6); K.label(g, (x + 30, y + 50), q_, 46)
        v = t - T["flash"]
        if 0 < v < 1.: from s05 import burst; burst(g, P(self.broken[-25]), v / .8, r=90)
        if t > T["k1"] - .5:                                     # the soldering iron looks for a way in
            A1, B1 = P((-95, -60, 205)), P((-20, -75, 262)); tip = A1 + [-170 * (1 - smooth((t - T["k1"] + .4) / .4)) - 26 * max(0, math.sin(min(max((t - T["k1"]) / .2, 0), 1) * math.pi)), 0]; z = go(t, T["k1"] + .35, T["k2"] - .25); b = B1 + [-30 - 60 * (1 - smooth((t - T["k2"] + .25) / .25)), -60 * (1 - smooth((t - T["k2"] + .25) / .25))]; z3 = go(t, T["open"] + .7, T["open"] + 1.7); tip = (tip * (1 - z) + b * z) * (1 - z3) + P(self.broken[-25]) * z3; iron(g, tip, 205 - 30 * z); from s05 import burst; burst(g, A1, (t - T["k1"]) / .4, r=44, colour=(110, 112, 120)); burst(g, B1, (t - T["k2"]) / .4, r=44, colour=(110, 112, 120))
        K.slip(im, t, T["slip"], "electronics", *Z(("Risk, weighed", "How bad? How likely? Would anybody see it?"), ("风险评估", "加保护之前先问问自己这三句")), by=("owner", "master"), ticks=(T["slip"] - .45, T["slip"]), size=Z(52, 74), hold=1.9); K.ring(im, t, T["ring"], Z("boards", "电路"), "electronics"); K.people(im, t, L, LEFT); return im
    def owners(self, t, L, T):
        """The owner's own: signed, and it keeps the wrong half alive."""
        im = K.paper(); g = ImageDraw.Draw(im); K.note(g); w = lambda i, *x, **k: said(L, i, *x, **k); cutp = w(7, "power", "停电") - .1; alive, dead, back = w(8, "alive", "有电"), w(8, "dead", "黑了") - .1, L[8]["end"] + .5; lit = (255, 206, 72)
        g.rectangle((72, 92, 812, 452), fill=(214, 214, 218)); g.rectangle((60, 80, 800, 440), fill=(255, 255, 255), outline=K.COLOUR["electronics"], width=11); g.text((106, 140), Z("A box of capacitors", "一箱电容"), font=K.F(54), fill=K.INK, anchor="lm"); g.text((106, 216), Z("for power cuts", "防停电"), font=K.F(40, 600), fill=K.GREY, anchor="lm"); g.rectangle((110, 318, 170, 378), outline=K.INK, width=5); g.text((194, 348), Z("signed off: owner", "已签字：负责人"), font=K.F(42), fill=K.INK, anchor="lm")
        n = 1 - go(t, back, back + .6)
        if t > L[7]["start"] + .2 and n > .02: o = Image.new("RGBA", im.size, (0, 0, 0, 0)); K.tick(ImageDraw.Draw(o), 120, 344, (*K.COLOUR["owner"], int(255 * n))); im.alpha_composite(o); g = ImageDraw.Draw(im)
        X, Y = 1000, 120; on = t < cutp; box = lambda x, y, wi, h, text, c, col=K.INK: (g.rounded_rectangle((x, y, x + wi, y + h), 16, fill=c, outline=K.INK, width=6), g.text((x + wi / 2, y + h / 2), text, font=K.F(44), fill=col, anchor="mm")); wire = lambda pts, hot: g.line(pts, fill=(226, 160, 20) if hot else (176, 178, 184), width=12, joint="curve"); m = t > dead
        wire([(X + 120, Y + 120), (X + 120, Y + 300)], on); wire([(X + 120, Y + 210), (X + 560, Y + 210), (X + 560, Y + 300)], on); wire([(X + 120, Y + 420), (X + 120, Y + 530)], on or t > cutp); box(X, Y, 240, 120, Z("mains", "市电"), lit if on else (226, 226, 230)); box(X, Y + 300, 240, 120, Z("capacitors", "电容"), lit)
        box(X, Y + 530, 240, 120, Z("motors", "电机"), lit); box(X + 410, Y + 300, 300, 120, Z("computer", "电脑"), (226, 226, 230) if not on else lit, (150, 152, 160) if not on else K.INK); box(X + 410, Y + 530, 300, 120, Z("controls", "控制"), (226, 226, 230) if not on else lit, (150, 152, 160) if not on else K.INK); wire([(X + 560, Y + 420), (X + 560, Y + 530)], on)
        if not on: z = smooth((t - cutp) / .2); g.line((X + 120 - 60 * z, Y + 60 - 60 * z, X + 120 + 60 * z, Y + 60 + 60 * z), fill=K.REDC, width=16); g.line((X + 120 + 60 * z, Y + 60 - 60 * z, X + 120 - 60 * z, Y + 60 + 60 * z), fill=K.REDC, width=16)
        if t > alive: g.rounded_rectangle((X - 16, Y + 514, X + 256, Y + 666), 24, outline=K.GREENC, width=10)
        if m: g.rounded_rectangle((X + 394, Y + 284, X + 726, Y + 666), 24, outline=K.REDC, width=10)
        return im
def iron(g, tip, a):
    """A soldering iron, its tip at `tip`, its handle towards angle a (degrees, in the picture)."""
    u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); n = np.array([-u[1], u[0]]); p = np.array(tip, float); q = lambda s, k: tuple(p + u * s + n * k); g.polygon([tuple(p), q(34, 8), q(34, -8)], fill=(206, 130, 60), outline=K.INK); g.polygon([q(34, 9), q(150, 12), q(150, -12), q(34, -9)], fill=(190, 192, 198), outline=K.INK, width=3); g.polygon([q(150, 22), q(360, 27), q(360, -27), q(150, -22)], fill=(200, 48, 44), outline=K.INK, width=4); g.line([q(360, 0), q(430, 14), q(520, -10), q(700, 30)], fill=(50, 52, 58), width=13, joint="curve")
