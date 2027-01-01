"""Scene 4: dodging air. The bracket of scene 3 flies onto the arm of that day; the simulator's own arm, all boxes, slides out of it. Software shows where the two differ."""
import math, numpy as np; from PIL import ImageDraw; import kit as K, lines; from kit import go, smooth, said, Z; from s05 import pen
N, LEFT, TAIL = 4, {"software"}, 1.0
def LINES(): return [lines.scene(3)[13]] + lines.scene(4)
GAP = {0: 4.3, 2: .35, 3: .4, 4: .5, 5: .7, 6: .7, 8: .5, 10: .6, 11: 3.4, 12: .25}; FACE = {7: "master-2", 12: "mechanical-2", 6: "mechanical"}; SPEED = {0: 1.06, 12: 1.16}
CYAN = (.52, .68, .88)
def times(L): return dict(click=1.9, slide=2.5, over=L[4]["start"] - .25, slip=L[10]["end"] + 1.5)
def sounds(L, put):
    T = times(L); put(T["click"], "clunk", .9); put(T["slide"], "paper", .8); put(T["over"] + .8, "tick", 2); put(said(L, 9, "fix", "赶紧改"), "paper", 1.); put(T["slip"], "stamp"); put(L[6]["start"] + .05, "beep", .7)
class Scene:
    def __init__(self):
        import draw as d, arm3d as A, day as Y; self.d, self.A, self.Y, S = d, A, Y, d.solids; self.s = d.Stage(K.W_, K.H_); self.day = Y.Day(); self.now = A.Arm()
        def red(names, on):
            def make():
                out = None; parts = {p["name"]: S.step(Y.D / (p["step"].split("/")[-1] + ".step")) for p in Y.DRAWN["part"] if p["name"] in names}; (x,) = parts.values()
                for n, m, o in Y.typed():
                    if o == on: x = S.cut(x, m())
                return d.solid(x)
            return make
        self.red = [(A.kept("s04 red " + n, red([n], on)), on) for n, on in (("wrist bracket 1", "J4"), ("wrist bracket 2", "J5"), ("forearm cover", "J3"))]
    def frame(self, t, L):
        d, s, Y, A = self.d, self.s, self.Y, self.A; T = times(L); w = lambda i, *x, **k: said(L, i, *x, **k); q = [0, -70 + 2.5 * math.sin(t * .5), -65 + 3 * math.sin(t * .37), 0, 30, 0]; late = t > T["slip"] + .2
        if late:                                                # today's arm, really swung; it goes over into scene 5
            e = L[-1]["end"] + TAIL; a = L[11]["start"] + .1; b = L[12]["start"]; pts = [(T["slip"], -70, -60), (a, -74, -58), (a + .55, -28, 30), (a + 1.15, -104, 46), (a + 1.75, -36, -52), (b + .05, -98, -60), (b + .6, -48, 26), (e - .25, -97, -14), (e + .1, -95, -14)]; tt = [p[0] for p in pts]; i = max(min(int(np.searchsorted(tt, t, "right")) - 1, len(pts) - 2), 0); k = smooth((t - tt[i]) / (tt[i + 1] - tt[i])); q2, q3 = (pts[i][j] + (pts[i + 1][j] - pts[i][j]) * k for j in (1, 2))
            for n in list(s.seen):
                if not n.startswith(("arm ", "bench")): s.put(n, None, (0, 0, 0), None, 0)
            A.bench(s, 1., (-620, -300), (820, 300)); self.now.put(s, (0, q2, q3, 0, 0, 0), name="arm"); s.look((-20, 0, 345), (.10, 1, .16), high=940); im = K.canvas(s.shot()); K.note(ImageDraw.Draw(im))
            K.slip(im, t, T["slip"], "mechanical", *Z(("One source", "One drawing for everybody."), ("数据同源", "大家要尺寸都从这一份图里拿就好")), by=("software", "software"), ticks=(T["slip"] - .45, T["slip"])); K.people(im, t, L, LEFT); return im
        side = np.array([-1, .5, 0]) / np.linalg.norm([-1, .5, 0]); apart = go(t, T["slide"], T["slide"] + 1.3) * (1 - go(t, T["over"], T["over"] + .8)); gone = go(t, w(9, "fix", "赶紧改"), L[9]["end"] + .2); again = go(t, L[10]["start"] - .1, L[10]["start"] + .7); split = max(apart, again); one = t > L[9]["end"] + .3
        long = 62 * go(t, w(10, "one", "一份图"), L[10]["end"] + .2) - 34 * go(t, L[10]["end"] + .3, L[10]["end"] + .9); at = Y.links(q, long); left, right = d.shift(*(-side * 275 * split)), d.shift(*(side * 275 * split)); stretch = np.eye(4); stretch[0, 0] = 1 + long / 300
        over = go(t, T["over"] + .5, T["over"] + .9) * (1 - gone) if t > T["over"] else 0.
        build = lambda k: go(t, 1.0 + .09 * k, 1.75 + .05 * k); order = {"J5": 0, "J4": 1, "J6": 1, "J3": 2, "J2": 3, "J1": 4, "bench": 5}; fly = go(t, .25, 1.3); hold = np.array(at["J5"]); c = (hold @ np.array([551, 0, 191, 1]))[:3]
        for n, m, col, on in self.day.metal + self.day.joint:
            M = at[on] @ (stretch if on == "J2" and "out" not in n else np.eye(4)); a = 1.
            if t < 2.2 and n != "wrist bracket 2": b = build(order[on]); M = d.shift(*(np.array([-60, 30, 130.]) * (1 - b) * (1 + .3 * order[on]))) @ M; a = 1. if b > .02 else 0.
            if t < 1.4 and n == "wrist bracket 2": R0 = d.turn((0, 0, 1), 205, c) @ d.turn((1, 0, 0), 180, c) @ d.shift(c[0] - 191, c[1], c[2] + 551) @ d.turn((0, 1, 0), 90); M = self.blend(R0, M, fly, c)
            white = one and again > 0; s.put("L" + n, m, (1., 1., 1.) if white else col, left @ M, a, 2.)
            s.put("R" + n, m, col, right @ M, 1. if white else 0., 2.)
        boxes = t > T["slide"] and t < L[9]["end"] + .25
        for n, m, on in self.day.boxes: s.put("B" + n, m, CYAN, d.shift(.2, .4, .14) @ right @ at[on], (1 - .64 * over) * (1 - gone) if boxes else 0., 2.)
        for n, m, col, on in self.day.joint: s.put("BJ" + n, m, col, right @ at[on], 1. if boxes and over < .5 and gone == 0 else 0., 2.)
        miss = go(t, w(4, "missing", "多块料") - .2, w(4, "missing", "多块料") + .1) * (1 - gone); air = go(t, w(4, "dodging", "forty", "空的") - .2, w(4, "dodging", "forty", "空的") + .2) * (1 - gone)
        for i, (m, on) in enumerate(self.red): s.put(f"red{i}", m, d.RED, at[on], 1. if miss > .1 and over > 0 else 0., 7.)
        for n, m, on in self.day.boxes:
            if n.startswith("elbow cover"): s.put("air" + n, m, (.18, .46, .92), d.shift(.3, .6, .21) @ at[on], .72 * air if over > 0 else 0., 3.)
        z = go(t, .5, 2.0); z2 = over * (1 - again); mid = np.array([40, 0, 240.]); eye = np.array([75, 0, 395.]); look = c * (1 - z) + (mid * (1 - z2) + eye * z2) * z; s.look(look, (.5, 1, .35), high=(215 * (1 - z) + (790 - 300 * z2) * z)); im = K.canvas(s.shot()); g = ImageDraw.Draw(im); K.note(g); P = lambda M, *p: np.array(s.where((M @ np.array([*p, 1.]))[:3]))
        if split > .9 and (boxes or one): a, b = P(left, 60, 0, 610), P(right, 60, 0, 610); K.label(g, a, Z("drawing" if one else "drawn", "图纸"), 44, anchor="mm"); K.label(g, b, Z("simulator", "仿真") if one else (Z("typed in", "又手敲了一遍") if t > w(3, "typed", "手敲") - .1 else Z("simulator", "仿真")), 44, anchor="mm")
        if miss > .1 and over > .5:
            p = P(at["J4"], 500, -40, 185); g.ellipse((p[0] - 92, p[1] - 92, p[0] + 92, p[1] + 92), outline=K.REDC, width=7); K.label(g, p + [0, -124], Z("metal it does not know", "漏掉的料"), 40, K.REDC, "mm")
        if air > .5 and over > .5: p = P(at["J2"], 300, 95, 191); q_ = p + [215, -36]; g.line((*(p + [70, -12]), *q_), fill=(24, 84, 190), width=6); K.label(g, q_ + [14, 0], Z("45 mm of air", "白绕 45 mm"), 46, (24, 84, 190))
        if L[5]["start"] + .6 < t < L[9]["start"]:              # what is counted, before the number
            g.rounded_rectangle((1330, 76, 1820, 286), 18, fill=(255, 255, 255), outline=(96, 98, 104), width=6); K.label(g, (1360, 122), Z("“fine”, and it wasn't", "漏报"), 42, (96, 98, 104)); ok = t > L[6]["start"] + .05; K.label(g, (1360, 212), "0" if ok else "?", 104, K.GREENC if ok else (96, 98, 104))
        if one and w(10, "one", "一份图") - .3 < t < T["slip"] - .6: p = P(left @ at["J3"], 300, 60, 191); pen(g, p, -35)
        K.slip(im, t, T["slip"], "mechanical", *Z(("One source", "One drawing for everybody."), ("数据同源", "大家要尺寸都从这一份图里拿就好")), by=("software", "software"), ticks=(T["slip"] - .45, T["slip"])); K.people(im, t, L, LEFT); return im
    def blend(self, A_, B_, k, c):
        """From one pose to another: turned about the part's middle, the shorter way."""
        from scipy.spatial.transform import Rotation as Ro, Slerp; r = Slerp([0, 1], Ro.from_matrix([A_[:3, :3], B_[:3, :3]]))(k).as_matrix(); i = np.linalg.inv(B_) @ np.array([*c, 1]); M = np.eye(4); M[:3, :3] = r; M[:3, 3] = c - r @ i[:3]; return M
