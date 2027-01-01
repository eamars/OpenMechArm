"""Scene 5: the second hit. Mechanical shows, on the arm's own parts, what one rubber ring does to the bearing and what two do; then a second reader bends the elbow."""
import math, numpy as np; from PIL import ImageDraw; import kit as K, wires; from kit import go, smooth, said, Z
N, LEFT, TAIL = 5, {"mechanical"}, 6.38
GAP = {0: 1.3, 1: .5, 2: .45, 3: .3, 4: .5, 5: .6, 6: .5, 7: .35, 8: 1.0, 9: 4.3, 10: .5, 11: 1.0, 12: 1.3, 14: 5.5}; FACE = {2: "electronics", 9: "mechanical-2", 10: "mechanical-2"}; SPEED = {1: 1.12, 8: 1.06}
FRONT, REAR = 6.0, -116.0; GLASS = ("base top", "base post 1", "base post 2", "base post 3", "base post 4", "J1 body", "J1 output", "shoulder bracket", "base plate")
def times(L):
    w = lambda i, *x, **k: said(L, i, *x, **k); b = L[8]["end"]
    return dict(one=w(1, "shoved", "一撞"), again=w(3, "still", "还是偏") + .1, pair=w(4, "now", "现在"), far=L[7]["end"] + .25, b1=b + 1.75, b2=b + 3.1, r1=w(10, "motor", "推着"), r2=w(10, "in", "顶回来", end=True) + .05, soft=w(11, "limit", "限速"), slip=L[13]["end"] + 1.0, ring=L[13]["end"] + 3.2)
def sounds(L, put):
    T = times(L); put(T["one"], "knock", 1.3); put(T["one"] + .05, "bad", .8); put(T["again"], "knock", 1.2); put(T["again"] + .05, "bad", .6); put(T["pair"], "knock", .9); put(T["far"], "knock", 1.3)
    put(T["b1"], "knock", 1.6); put(T["b2"], "knock", 1.9); put(T["r1"], "knock", 1.3); put(T["r2"], "knock", 1.6); put(T["soft"], "knock", .5); put(T["slip"], "stamp"); put(T["ring"] + 1.35, "clunk", .8)
    for k in range(8): put(L[-1]["end"] + .4 + .8 * k, "knock" if k < 3 else "pulse", .7 - .1 * k if k < 3 else 1. if k < 6 else .75); put(L[-1]["end"] + .56 + .8 * k, "knock" if k < 3 else "pulse", .5 - .1 * k if k < 3 else .6)
def pen(d, tip, a=-60, c=(132, 134, 142)):                       # the second reader's pencil
    u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); n = np.array([-u[1], u[0]]); p = np.array(tip, float); q = lambda s, k: tuple(p + u * s + n * k)
    d.polygon([tuple(p), q(46, 15), q(46, -15)], fill=(238, 214, 176), outline=K.INK); d.polygon([tuple(p), q(15, 5), q(15, -5)], fill=(60, 60, 66)); d.polygon([q(46, 15), q(250, 15), q(250, -15), q(46, -15)], fill=c, outline=K.INK, width=3); d.polygon([q(250, 15), q(282, 15), q(282, -15), q(250, -15)], fill=(214, 120, 120), outline=K.INK, width=3)
def burst(d, p, k, text="", colour=(200, 48, 44), r=70):
    if not 0 < k < 1: return
    for j in range(10): a = j * math.pi / 5 + .2; d.line((p[0] + math.cos(a) * r * (.7 + .5 * k), p[1] + math.sin(a) * r * (.7 + .5 * k), p[0] + math.cos(a) * r * (1. + .9 * k), p[1] + math.sin(a) * r * (1. + .9 * k)), fill=colour, width=int(11 * (1 - k)) + 2)
class Scene:
    def __init__(self):
        import draw as d, arm3d as A; self.d, self.A = d, A; S = d.solids; self.s = d.Stage(K.W_, K.H_); self.arm = A.Arm(); up = lambda: S.step(d.REPO / "CAD/shoulder/upper-arm.step")
        self.keys = A.kept("s05 keys", lambda: d.solid(S.cut(S.cut(S.cut(up(), S.box((-400, 47.3, -400), (900, 200, 900))), S.cut(S.box((-400, 20, -400), (900, 60, 900)), S.cylinder((0, 10, 191), (0, 70, 191), 114))), S.cylinder((0, 10, 191), (0, 70, 191), 78)))); self.ringm = A.kept("s05 ring", lambda: d.solid(S.cut(S.cylinder((0, 0, 0), (0, 7.5, 0), 30), S.cylinder((0, -1, 0), (0, 9, 0), 8))))
        self.shaft = A.kept("s05 shaft", lambda: d.solid(S.cut(S.cylinder((0, 77.3, 191), (0, 78.3, 191), 62), S.cylinder((0, 70, 191), (0, 90, 191), 10)))); self.bear = A.kept("s05 bearing", lambda: d.solid(S.cut(S.cylinder((0, 77.2, 191), (0, 78.0, 191), 88), S.cylinder((0, 70, 191), (0, 90, 191), 68))))
        self.beat = wires.Beat()
    def q(self, t, L, T):
        """The shoulder's and the elbow's angle."""
        hit = lambda a, t1, t2, A_, go_=1: a - go_ * (A_ * math.sin(math.pi * (t - t1) / (t2 - t1)) if t1 < t < t2 else .12 * A_ * abs(math.sin(math.pi * (t - t2) / .5)) * math.exp(-(t - t2) * 5) if t >= t2 else 0)
        fall = lambda a, b, t0, t1: a + (b - a) * min(max((t - t0) / (t1 - t0), 0), 1) ** 2
        w = lambda i, *x, **k: said(L, i, *x, **k)
        if t < L[1]["start"] - .2: return fall(-95, 1.5, -.25, .55), -14 * (1 - go(t, 0, .6))
        if t < L[2]["start"] + .2: return (1.5 - 16 * go(t, L[1]["start"] - .2, T["one"] - .45) if t < T["one"] - .4 else fall(-14.5, FRONT, T["one"] - .4, T["one"])), 0
        if t < L[4]["start"]: return (FRONT - 20 * go(t, L[2]["start"] + .2, T["again"] - .4) if t < T["again"] - .35 else fall(-14, FRONT, T["again"] - .35, T["again"])), 0
        if t < L[5]["start"] - .1: return (FRONT - 20 * go(t, L[4]["start"], T["pair"] - .55) if t < T["pair"] - .4 else fall(-14, FRONT, T["pair"] - .4, T["pair"])), 0
        if t < L[6]["start"]: k = go(t, L[5]["start"] - .1, w(5, "behind", "有一块")); return FRONT + (-110 - FRONT) * k, -58 * k
        if t < T["far"] - .62: k = go(t, L[6]["start"], L[7]["start"] + .9); return -110 + 48 * k, -58 * (1 - k)
        if t < L[8]["start"] + .6: return fall(-62, FRONT, T["far"] - .62, T["far"]) if t < T["far"] else hit(FRONT, T["far"], T["far"] + .25, .8), 0
        b = T["b1"]; bend = go(t, L[8]["end"] - .05, L[8]["end"] + .75); back = go(t, L[8]["start"] + .6, w(8, "bent", "人家") - .1)
        if t < L[10]["start"] - .3: return (FRONT + (-72 - FRONT) * back if t < b - .55 else fall(-72, REAR, b - .55, b) if t < b else hit(REAR, b, T["b2"], 11, -1)), 84 * bend
        if t < L[11]["start"]: return (REAR + 40 * go(t, L[10]["start"] - .3, T["r1"] - .32) if t < T["r1"] - .32 else fall(-76, REAR, T["r1"] - .32, T["r1"]) if t < T["r1"] else hit(REAR, T["r1"], T["r2"], 11, -1)), 84
        if t < T["soft"]: a = w(11, "joint", "这个关节"); return (REAR + 40 * go(t, L[11]["start"], a) if t < a else -76 + (REAR + 76) * min((t - a) / (T["soft"] - a), 1)), 84
        k = go(t, L[13]["start"], L[14]["start"] - .5); return hit(REAR, T["soft"], T["soft"] + .35, 2.0, -1) + 46 * k, 84 - 150 * k
    def frame(self, t, L):
        d, s, A = self.d, self.s, self.A; T = times(L); w = lambda i, *x, **k: said(L, i, *x, **k); q2, q3 = self.q(t, L, T); near = go(t, .9, L[1]["start"] + .1) * (1 - go(t, L[5]["start"] - .15, L[5]["start"] + .9)); end = L[-1]["end"]
        out = go(t, end + .1, end + 2.4); to = go(t, end + 3.6, end + 5.9); wide, close, base = ((-20, 0, 345), (.10, 1, .16), 940), ((-46, 45, 181), (.05, 1, .17), 232), ((-45, 0, 118), wires.cam_back(1), 400); cam = [np.array(wide[i]) * (1 - near) + np.array(close[i]) * near for i in range(3)]; cam = [c * (1 - out) + np.array(b) * out for c, b in zip(cam, base)]; cam[0] = cam[0] * (1 - to) + np.array([-96, 0, 40.]) * to; cam[1] = wires.cam_back(out) if out > 0 else cam[1]; cam[2] = cam[2] * (1 - to) + 250 * to
        bare = go(t, .5, 1.5); two = go(t, w(4, "second", "再加"), w(4, "opposite", "一个", end=True)); thick = 1 + .28 * go(t, w(2, "thicker", "加厚"), L[2]["end"]) * (1 - go(t, L[4]["start"], L[4]["start"] + .4))
        press = lambda t0, hold: max(0, min((t - t0) / .07, 1)) * (1 - go(t, hold, hold + .35)) if t > t0 else 0.
        one = max(press(T["one"], L[2]["start"] + .1), press(T["again"], L[4]["start"] - .1)); both = press(T["pair"], L[5]["start"] - .2); nud = d.shift(5.6 * one, 0, 5.8 * one); ghost = 1 - .62 * near
        A.bench(s, 1.0 if near < 1 else 0., (-620, -300), (820, 300)); arm = [x for x in self.arm.things]; at = A.links((0, q2, q3, 0, -35 * (q3 / 84 if q3 > 0 else 0), 0))
        for n, mesh, c, on, kind in arm:
            M = at[on] if on in ("bench", "J1") else nud @ at[on]; a = (1 - bare) if kind == "skin" else 1.
            if n == "upper arm": a = ghost
            if near == 1 and on not in ("bench", "J1", "J2"): a = 0.
            if out > 0 and a > 0 and n in GLASS: a = 1 - .74 * go(t, end + .9, end + 2.)
            s.put("arm " + n, mesh, c, M, a, 2.)
        seen = near; s.put("keys", self.keys, d.BLUE, nud @ at["J2"], 1. if bare > .5 and seen > .05 else 0.)
        sc = np.diag([thick, 1, thick, 1.]); red = d.RED
        for i, (x, z, a) in enumerate(((40.28, 152.1, 1.), (-40.28, 229.9, two if t < L[5]["start"] + .5 else 1.))): s.put(f"ring{i}", self.ringm, d.ORANGE, d.shift(x - (1 - a) * 60 * i, 39.1, z + (1 - a) * 46 * i) @ sc, 1. if bare > .5 and a > 0.02 else 0.)
        s.put("bear", self.bear, K.mix(d.STEEL, red, one), None, 1. if seen > .6 else 0.); s.put("shaft", self.shaft, (.92, .93, .95), nud, 1. if seen > .6 else 0.)
        self.beat.computer(s, go(t, end + .1, end + .8))
        if out > 0: self.beat.put(s, at, 1.)
        s.look(*cam[:2], high=float(cam[2])); im = K.canvas(s.shot()); g = ImageDraw.Draw(im); K.note(g); P = lambda *p: np.array(s.where(p)); sh = P(0, 60, 191)
        if seen > .97:                                          # what the bearing gets
            x, y0, h = 1500, 760, 470; v = 1.43 * one + .49 * both; lim = y0 - h / 1.6; g.rounded_rectangle((x, y0 - h, x + 96, y0), 14, fill=(238, 238, 241), outline=K.INK, width=4)
            if v > .01: g.rounded_rectangle((x + 8, y0 - 8 - (h - 16) * v / 1.6, x + 88, y0 - 8), 8, fill=K.REDC if v > 1 else K.GREENC)
            g.line((x - 26, lim, x + 122, lim), fill=K.INK, width=8); K.label(g, (x + 138, lim), Z("allowed", "许用值"), 40); K.label(g, (x + 48, y0 - h - 34), Z("sideways, on the bearing", "轴承径向力"), 36, anchor="mm")
            if one > .05: a = P(40.28 + 10, 60, 152.1 + 12); K.arrow(g, a, a + (P(70, 60, 221) - P(40, 60, 190)) * 1.5 * one, K.REDC, 18)
            if both > .05: a, b = P(44, 60, 158), P(-44, 60, 224); u = (P(70, 60, 221) - P(40, 60, 190)) * 1.1 * both; K.arrow(g, a, a + u, K.GREENC, 18); K.arrow(g, b, b - u, K.GREENC, 18)
        g2 = go(t, w(5, "reach", "背后"), w(5, "behind", "够不着", end=True)) * (1 - go(t, L[6]["start"] + .1, L[6]["start"] + .7))
        if g2 > 0:                                              # the slice behind the arm that is lost
            pts = [tuple(sh)] + [tuple(P(430 * math.cos(math.radians(a)), 60, 191 + 430 * math.sin(math.radians(a)))) for a in np.linspace(112, 112 + 66 * g2, 24)]; from PIL import Image; o = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(o).polygon(pts, fill=(120, 120, 128, 120), outline=(90, 90, 98, 255)); im.alpha_composite(o); g = ImageDraw.Draw(im)
            if g2 > .8: K.label(g, P(-250, 60, 330), Z("given up", "手臂够不着的地方"), 44, (80, 80, 88), "mm")
        burst(g, P(20, 60, 191), (t - T["far"]) / .5, r=80); v = (t - T["far"]) / .3
        if T["far"] + .1 < t < L[8]["end"] - .2: K.label(g, (960, 130), Z("one hit", "撞一下"), 64, K.INK, "mm")
        sk = go(t, w(8, "they", "人家"), w(8, "elbow", "肘", end=True)) if t < L[8]["end"] + .9 else 0.; el = at["J2"] @ np.array([300, 60, 191, 1]); u = at["J2"][:3, :3] @ np.array([math.cos(math.radians(84)), 0, math.sin(math.radians(84))]); tip = el[:3] + u * 300 * sk
        if sk > 0: a, b = P(*el[:3]), P(*tip); [g.line((*(a + o), *(b + o)), fill=(132, 134, 142), width=7) for o in ((-30, 0), (30, 0), (0, 0))]; pen(g, b, -40)
        turn = (L[10]["start"] - .2 < t < L[11]["start"] - .1) or (T["b1"] - .6 < t < L[9]["start"] + .1)
        if turn:                                                # the motor goes on pushing
            arc = [P(150 * math.cos(math.radians(a)), 60, 191 + 150 * math.sin(math.radians(a))) for a in np.linspace(20, 78, 16)]; g.line([tuple(p) for p in arc], fill=(236, 122, 20), width=16, joint="curve"); K.arrow(g, arc[-2], arc[-1] + (arc[-1] - arc[-2]) * 3.2, (236, 122, 20), 16); K.label(g, arc[3] + [-26, -8], Z("motor", "电机"), 40, (200, 96, 8), "rm")
        for t0, t1, k in ((T["b1"], T["b2"], 1), (T["b2"], L[10]["start"] - .3, 2), (T["r1"], T["r2"], 1), (T["r2"], L[11]["start"] - .1, 2)):
            burst(g, sh, (t - t0) / .55, r=84)
            if t0 < t < t1 or (t1 < t and k == 1 and t < (L[10]["start"] - .3 if t0 < L[9]["start"] else L[11]["start"] - .1)): x = 960 + (k - 1.5) * 190; g.ellipse((x - 74, 66, x + 74, 214), fill=K.REDC if k == 2 else (150, 150, 156)); g.text((x, 138), str(k), font=K.F(96), fill=(255, 255, 255), anchor="mm")
        if w(11, "speed", "冲那么快") - .2 < t < L[13]["start"]:             # a limit of its own
            a = w(11, "joint", "这个关节"); v = .46 if a < t < T["soft"] else 0.; x, y = 620, 120; g.rounded_rectangle((x, y, x + 680, y + 56), 14, fill=(238, 238, 241), outline=K.INK, width=4); g.rounded_rectangle((x + 8, y + 8, x + 8 + 664 * max(v, .02), y + 48), 8, fill=K.GREENC); g.line((x + 320, y - 22, x + 320, y + 78), fill=K.REDC, width=10); K.label(g, (x - 22, y + 28), Z("speed", "速度"), 44, anchor="rm"); K.label(g, (x + 320, y + 110), Z("limit", "限速"), 40, K.REDC, "mm")
        burst(g, sh, (t - T["soft"]) / .5, r=46, colour=(150, 150, 156))
        if out > .3:                                            # the commands on their real way, from the board into the motor
            for k in range(8):
                v = (t - end - .4 - .8 * k) / 1.5
                if 0 < v < 1: p = P(*self.beat.where(v)); r = 21; g.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=(90, 240, 140), outline=(20, 90, 50), width=5)
            a = go(t, end + 2.2, end + 2.5) * (1 - go(t, end + 4., end + 4.3))
            if a > .5: K.label(g, P(-109, -58, 28) + [-34, 66], Z("control board", "控制板"), 44, anchor="mm"); K.label(g, P(-228, 45, 38) + [0, -6], Z("computer", "电脑"), 44, anchor="mm"); K.label(g, P(0, -58, 262) + [0, -40], Z("shoulder's motor", "肩关节电机"), 44, anchor="mm")
        K.slip(im, t, T["slip"], "mechanical", *Z(("Second reader", "Every sum: a second reader."), ("独立复核", "自己算的东西要找别人复核一下哦")), by=((120, 122, 130), "master"), ticks=(T["slip"] - .45, T["slip"])); K.ring(im, t, T["ring"], Z("metal", "结构"), "mechanical"); K.people(im, t, L, LEFT); return im
