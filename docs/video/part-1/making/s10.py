"""Scene 10: back to the click. The lock with its real parts (out/software/lock/scene), the old lock out of git, the rack with the three tools (out/software/film), and the wrist's torque as the simulator recorded it."""
import math, numpy as np; from PIL import Image, ImageDraw; import kit as K, jobs; from kit import go, smooth, said, Z, ZH
N, LEFT, TAIL = 10, {"software", "mechanical", "making"}, 11.2
MORE = {1: "1a", 2: "1b"}                                    # two lines that only the Mandarin script has, before the first lock
GAP = {"1a": .55, "1b": .5, 0: 3.3, 1: .6, 2: .6, 3: .5, 4: 3.1, 5: .5, 6: .5, 7: .6, 8: .9, 9: .35, 10: .4, 11: .6, 12: .4, 13: .9, 14: .4, 15: .8, 16: .4}; SPEED = {0: 1.05, 3: 1.05, 6: 1.04, 14: 1.05, 15: 1.05}; FACE = {8: "electronics-2"}
DEG = ([600, 620, 660, 700, 733, 740, 760, 780, 800, 820, 833, 850, 900, 955, 990], [0, .5, 2.6, 5.1, 7.6, 8.2, 10, 11.7, 13.7, 15.8, 17.1, 18.9, 21.2, 21.5, 21.5]); at_angle = lambda a: float(np.interp(a, DEG[1][:-2], DEG[0][:-2])); torque = lambda a: float(np.interp(a, [0, 18, 19.5, 21], [.5, .5, 2.66, 7.5]))      # N·m over the ring's angle, as recorded
GRN, RED, PUR = (34, 140, 62), (200, 48, 44), (122, 80, 190)
def times(L):
    w = lambda i, *x, **k: said(L, i, *x, **k); e = L[16]["end"]; T = dict(rack=L[0]["start"] + .1, old=L[1]["start"] - .5, new=w(3, "shallow", "几道") - .5, shut=w(3, "turn", "一转") - .15, risk=L[3]["end"] + 1.0, run=L[5]["start"] - .5, turn=w(6, "turn", "一直转"), firm=w(6, "enough", "吃住") + .1, bad=L[11]["end"] + .05, lift=w(12, "believes", "只认") + .1, caught=w(12, "caught", "逮住") - .1, out=w(14, "leave", "少装") - .3, feel=w(14, "tight", "算锁紧") - .2, wob=w(14, "wobbles", "就是晃") - .25, count=L[15]["start"] - .3, tug=w(15, "pull", "拽一下") - .1, slip=e + 1.2, ring=e + 3., home=e + 5.1)
    if ZH: T["shut"] = max(T["shut"], w(3, "塑料垫") + .6); T["risk"] = max(T["risk"], T["shut"] + 2.1)          # the same is said in fewer words
    return T
def HARD(t, L): return t < 1                                # it begins with the click
def sounds(L, put):
    T = times(L); w = lambda i, *x, **k: said(L, i, *x, **k)
    for k in range(9): put(w(1, "nine", "9", "九片") + .1 * k, "tick", 2.)
    put(w(1, "latch", "卡舌") - .05, "click", 1.); put(w(3, "springs", "碟簧") + .1, "clunk", .6); put(w(3, "latch", "卡舌") + .1, "tick", 2.); put(w(3, "pads", "塑料垫"), "click", .9); put(T["shut"] + .35, "knock", .7); put(T["shut"] + 1.35, "clunk", 1.); put(T["risk"], "paper", 1.2); put(T["run"] + .35, "click", 1.6); put(T["firm"], "clunk", 1.); put(T["firm"] + .05, "beep", .7); put(w(7, "early", "太早"), "bad", .6); put(w(7, "late", "太晚"), "bad", .6); put(w(9, "power", "通电") - .1, "beep", .8); put(L[7]["end"] + .1, "tick", 2.5)
    put(T["bad"] + .45, "click", 1.6); put(T["caught"], "bad", 1.1); put(L[12]["end"] + .2, "tick", 2.5); put(T["out"] + .5, "click", 1.); put(T["feel"], "beep", .7); [put(T["wob"] + .32 * k, "knock", .6) for k in range(4)]
    for k in range(3): put(w(15, "count", "垫子数") + .22 * k, "tick", 2.5)
    put(T["tug"] + .15, "knock", .9); put(T["slip"], "stamp"); put(T["ring"] + 1.35, "clunk", .8); put(T["home"] + 2.55, "clunk", .7)
class Scene:
    def __init__(self):
        import draw as d, arm3d as A; S = d.solids; self.d, self.A = d, A; self.s = d.Stage(K.W_, K.H_); self.lock = jobs.Job("lock/scene", ["flange", "ring", "lever", "switch", "tool", "holder"]); self.arm = A.Arm(); self.rack = jobs.Job("film/print/3 take the hot tool", ["world", "hotend", "touch probe"]); self.grip = jobs.Job("film/job/with-skin/take gripper", ["gripper", "gripper, finger +, itself", "gripper, finger -, itself"]); self.back = jobs.Job("film/print/4 put the hot tool back", []); self.z = np.load(jobs.S / "film/print/3 take the hot tool/path.npz"); self.zb = np.load(jobs.S / "film/print/4 put the hot tool back/path.npz")
        o = d.turn((0, 1, 0), 90, (636, 0, 191)); self.up = d.shift(-636, 0, -191 + 170) @ o; P = d.PARTS / "oldlock"; self.old = {n: A.kept("old " + n, lambda n=n: d.load(P / f"{n}.step")) for n in ("lock-ring", "tool-flange")}; self.disc = d.solid(S.cut(S.cylinder((0, 0, 0), (0, 0, .5), 12.5), S.cylinder((0, 0, -1), (0, 0, 2), 6.2))); F = np.eye(4); F[:3] = np.column_stack([(0, 0, 1.), (0, 1., 0) if False else np.cross((1., 0, 0), (0, 0, 1.)), (1., 0, 0), (643.2, 0, 191.)]); self.posts = [(self.up @ F @ np.array([x, y, -6.5, 1]))[:3] for x, y in ((-14.9, 30.56), (-18.27, -28.68), (33.63, -5.03))]
        a = np.radians(14); self.latch = (self.up @ F @ np.array([34 * math.cos(a + 2.1), 34 * math.sin(a + 2.1), -9, 1]))[:3]; self.pads = None; self.green = [(k, m, c, b, n) for k, m, c, b, n in self.lock.it if b == "flange" and "0.25 0.68" in n][0]
        from vtk.util.numpy_support import vtk_to_numpy; p = vtk_to_numpy(self.green[1][0].GetPoints().GetData()); an = np.degrees(np.arctan2(p[:, 1], p[:, 0])) % 360; u = np.sort(an); cuts = [u[i] + 1 for i in np.argsort(-np.diff(np.r_[u, u[0] + 360]))[:3]]; cuts = np.sort(np.array(cuts) % 360); grp = np.searchsorted(cuts, an) % 3; self.pad = [p[grp == g].mean(0) for g in range(3)]; self.one = [self.part(self.green[1], grp == g) for g in range(3)]
        q = [x for x in self.lock.it if x[3] == "flange" and "0.20 0.21 0.24" in x[4]][0]; self.sc = q; p = vtk_to_numpy(q[1][0].GetPoints().GetData()); near = np.array([[np.linalg.norm(p[:, :2] - c[:2], axis=1)] for c in self.pad])[:, 0].argmin(0); self.screw = [self.part(q[1], near == g) for g in range(3)]
        k = 740; self.first = [Image.open(jobs.S / f"lock/scene/pictures/one-head-close/{k:04d}.png").convert("RGB").resize((820, 519), Image.LANCZOS), Image.open(jobs.S / f"lock/scene/pictures/cut-open/{k:04d}.png").convert("RGB").crop((0, 320, 1200, 650)).resize((1000, 275), Image.LANCZOS)]
    def part(self, mesh, keep):
        """One of several things in a mesh: the triangles and edges whose points are kept."""
        import vtk; from vtk.util.numpy_support import vtk_to_numpy, numpy_to_vtk, numpy_to_vtkIdTypeArray; d = self.d; pts = vtk_to_numpy(mesh[0].GetPoints().GetData()); c = vtk_to_numpy(mesh[0].GetPolys().GetData()).reshape(-1, 4)[:, 1:]; c = c[keep[c].all(1)]; P, V, C = vtk.vtkPolyData(), vtk.vtkPoints(), vtk.vtkCellArray(); V.SetData(numpy_to_vtk(pts, deep=True)); P.SetPoints(V); C.SetCells(len(c), numpy_to_vtkIdTypeArray(np.c_[np.full(len(c), 3), c].ravel().astype(np.int64), deep=True)); P.SetPolys(C); e = vtk.vtkFeatureEdges(); e.SetInputData(P); e.SetFeatureAngle(30); e.BoundaryEdgesOff(); e.ColoringOff(); e.Update(); return P, e.GetOutput()
    def side(self, k):
        """One ramp on its pad, seen from outside: the real pieces of the lock's own close picture."""
        if not hasattr(self, "s2"): self.s2 = self.d.Stage(620, 420); self.ramp = jobs.Job("lock/scene", ["ring, ramp close", "flange, ramp close"])
        b = [x for x in self.ramp.it if "0.25 0.68" in x[4]][0][1][0].GetBounds(); p = np.array([(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]); F = self.ramp.place("flange, ramp close", k); c = (F @ np.r_[p, 1])[:3]; o = (F @ np.array([0, 0, p[2], 1]))[:3]; self.ramp.put(self.s2, k, line=2.); self.s2.look(c + [0, 0, .8], (c - o) + [0, 0, 1.2], high=15); return self.s2.shot()
    def rest(self):
        self.s.flat = 0.
        for j in (self.lock, self.rack, self.grip): j.put(self.s, 0, 0.)
        self.arm.put(self.s, (0, -70, -66, 0, 30, 0), 0.)
        for n in ("old flange", "old ring"): self.s.put(n, self.old["tool-flange" if "flange" in n else "lock-ring"], self.d.ALU, None, 0.)
        [self.s.put(f"disc {j}", self.disc, self.d.STEEL, None, 0.) for j in range(9)]; [self.s.put(f"{w} {g}", m, self.d.GREEN, None, 0.) for w, M in (("pad", self.one), ("screw", self.screw), ("worn", self.one[:1])) for g, m in enumerate(M)]
    def frame(self, t, L):
        T = times(L); parts = [(0, self.start), (T["rack"] + .2, self.tools), (T["old"] + .2, self.was), (T["new"], self.now), (T["run"] - .25, self.turns), (T["bad"], self.believes), (T["out"] - .2, self.missing), (T["count"], self.hands), (T["home"] - .15, self.home)]; i = max(j for j, p in enumerate(parts) if p[0] <= t); im = parts[i][1](t, L, T); v = (t - parts[i][0]) / .35
        if i and v < 1: im = Image.blend(parts[i - 1][1](t, L, T), im, smooth(max(0., v)))
        K.note(ImageDraw.Draw(im)); self.risk(im, t, L, T); K.ring(im, t, T["ring"], Z("metal", "结构"), "mechanical"); K.people(im, t, L, LEFT); return im
    def start(self, t, L, T):
        im = K.paper(); im.paste(self.first[0], (40, 70)); im.paste(self.first[1], (890, 75)); g = ImageDraw.Draw(im); x0, x1, y = 960, 1820, 418; X = lambda a: x0 + (x1 - x0) * a / 22; a = 8.2; g.rounded_rectangle((x0, y - 7, x1, y + 7), 7, fill=(226, 226, 228)); g.rounded_rectangle((x0, y - 7, X(a), y + 7), 7, fill=(236, 122, 20))
        for v, text, an in ((7.6, Z("switch says “shut”", "到位信号"), "ma"), (19, Z("starts to pull", "开始收紧"), "ra"), (21, Z("tight", "锁紧"), "la")): g.line((X(v), y - 20, X(v), y + 20), fill=K.INK if a >= v else (150, 150, 155), width=3); g.text((X(v) + {"ma": 0, "ra": 6, "la": -8}[an], y + 26), text, font=K.F(26), fill=K.INK if a >= v else (150, 150, 155), anchor=an)
        g.ellipse((X(a) - 14, y - 14, X(a) + 14, y + 14), fill=K.INK); g.text((X(a), y - 62), "8°", font=K.F(38, 800), fill=K.INK, anchor="ma"); return im
    def tools(self, t, L, T):
        s = self.s; self.rest(); w = lambda i, *x, **k: said(L, i, *x, **k); q = [self.z[f"J{j}_deg"][0] for j in range(1, 7)]; self.arm.put(s, q); self.rack.put(s, 0, line=1.3); self.grip.put(s, 0, line=1.3); u = (t - T["rack"]) / 7; a = math.radians(-6 - 16 * smooth(u)); s.look((60, 130, 130), (math.cos(a), math.sin(a), .62), high=900 - 60 * smooth(u)); im = K.canvas(s.shot()); g = ImageDraw.Draw(im); P = lambda p: np.array(s.where(p)); tip = w(0, "three", "3", "三样") - .1
        for j, (n, p) in enumerate(((Z("printhead", "打印头"), self.rack.middle("hotend", 0)), (Z("touch probe", "测头"), self.rack.middle("touch probe", 0)), (Z("gripper", "夹爪"), self.grip.middle("gripper", 0)))):
            if t > tip + .2 * j: x = P(p); g.ellipse((x[0] - 74, x[1] - 74, x[0] + 74, x[1] + 74), outline=K.COLOUR["master"], width=8); K.label(g, x + [0, -104], n, 46, K.INK, "mm")
        if t > w(0, "wrist", "手腕") - .1: x = P((self.A.links(q)["J6"] @ np.array([640., 0, 191, 1]))[:3]); g.ellipse((x[0] - 60, x[1] - 60, x[0] + 60, x[1] + 60), outline=K.REDC, width=8); K.label(g, x + [-10, 92], Z("one wrist", "一个手腕"), 46, K.REDC, "mm")
        return im
    def was(self, t, L, T):
        """The first lock, out of git: nine disc springs and an edge of 0.2 mm."""
        s, d = self.s, self.d; self.rest(); w = lambda i, *x, **k: said(L, i, *x, **k); e = smooth((t - T["old"]) / .9); gone = w(3, "springs", "碟簧") - .1; off = w(3, "latch", "卡舌") - .05; rise = 34 * e; fall = lambda a: 900 * max(0., t - a) ** 2; s.put("old flange", self.old["tool-flange"], d.ALU, self.up, 1.); s.put("old ring", self.old["lock-ring"], d.ORANGE, d.shift(0, 0, rise + 6) @ self.up @ np.eye(4), 1.); nine = w(1, "nine", "9", "九片"); row = []
        for j in range(9):
            p0 = np.array(self.posts[j % 3]) + [0, 0, 10 + .48 * (j // 3)]; v = smooth((t - nine - .1 * j) / .4); p1 = np.array([0, 0, 262.]) + (-62 + 15.5 * j) * np.array([.963, .27, 0]); p = p0 * (1 - v) + p1 * v + np.array([0, 0, .5 * rise * (1 - v)]); M = d.shift(*p) @ d.turn((1, 0, 0), 62 * v) @ d.shift(0, 0, -fall(gone + .03 * j)); s.put(f"disc {j}", self.disc, d.BLUE if v > .2 else d.STEEL, M, 1.); row.append((v, p))
        s.look((0, 0, 200), (.28, -1, .62), high=176); im = K.canvas(s.shot()); g = ImageDraw.Draw(im); P = lambda p: np.array(s.where(p)); K.label(g, (70, 90), Z("our first lock", "头一版的锁"), 52, (96, 98, 104))
        if t < gone + .1: n = sum(v > .5 for v, _ in row); K.label(g, (1560, 150), Z(f"{n} springs", f"{n} 片碟簧"), 62, (30, 90, 170)) if n else None
        la = w(1, "latch", "卡舌") - .15
        if la < t < off + .2: p = P(self.latch + [0, 0, rise + 6]); g.ellipse((p[0] - 40, p[1] - 30, p[0] + 40, p[1] + 30), outline=K.REDC, width=7); g.line((p[0] + 36, p[1] + 14, 1360, 560), fill=K.REDC, width=6); K.label(g, (1370, 560), Z("latch: 0.2 mm", "卡舌 0.2 mm"), 46, K.REDC)
        return im
    def lid(self, u, turned):
        """The new ring, laid open like a book's cover beside the flange, or turned over onto it."""
        d = self.d; k = at_angle(turned); return d.turn((0, 1, 0), 180 * (1 - u), (57, 0, 172)) @ d.shift(0, 0, 10 * (1 - u)), k
    def now(self, t, L, T):
        s, d, J = self.s, self.d, self.lock; self.rest(); w = lambda i, *x, **k: said(L, i, *x, **k); u = smooth((t - T["shut"]) / .6); a = 21 * smooth((t - T["shut"] - .55) / .9); X, k = self.lid(u, a); J.put(s, k, hide=lambda b, n: b in ("tool", "holder", "ring", "lever", "switch") or "0.25 0.68" in n or n == self.sc[4]); F, R = J.place("flange", at_angle(0)), J.place("ring", at_angle(0)); tw = d.turn((0, 0, 1), -a, (0, 0, 0))
        for key, m, c, b, n in J.it:
            if b == "ring": s.put(key, m, c if "0.95" in n else (.1, .12, .45), X @ tw @ R, 1., 1.8)
            if b == "flange": s.put(key, m, c, F, 0. if "0.25 0.68" in n or n == self.sc[4] else 1., 1.8)
        pads = w(3, "pads", "塑料垫") - .25; v = smooth((t - pads) / .35); x = smooth((t - pads - .45) / .35)
        for g_ in range(3): lift = (26 * (1 - x) if g_ == 1 else 0) if v > 0 and g_ == 1 and x > 0 else 0; s.put(f"pad {g_}", self.one[g_], d.GREEN, d.shift(0, 0, lift) @ F, 0. if g_ == 1 and 0 < v and x <= 0 else 1., 1.6); s.put(f"screw {g_}", self.screw[g_], (.2, .21, .24), d.shift(0, 0, lift * 1.7) @ F, 0. if g_ == 1 and 0 < v and x <= 0 else 1., 1.4)
        s.put("worn 0", self.one[1], (.55, .55, .45), d.shift(-30 * v, -40 * v, 34 * v) @ F, 1. if 0 < v and x < .6 else 0., 1.6); s.look((57 * (1 - u), 0, 172), (0, -1, 1.15), high=128 - 10 * u); im = K.canvas(s.shot()); g = ImageDraw.Draw(im); P = lambda p: np.array(s.where(p))
        if t < T["shut"]:
            if t > w(3, "ramps", "斜面") - .2:
                K.label(g, (P((114, 0, 172))[0], 130), Z("three shallow ramps", "三道斜面"), 48, (190, 90, 6), "mm")
            if t > pads - .1: K.label(g, (P((0, 0, 172))[0], 130), Z("three plastic pads", "三块塑料垫"), 48, GRN, "mm")
        else:
            z = go(t, T["shut"] + .5, T["shut"] + .7)
            if z > .5:                                          # from the side: the ramp runs up on its pad
                e = Image.fromarray(self.side(at_angle(a))).convert("RGBA"); im.alpha_composite(e, (1250, 70)); g = ImageDraw.Draw(im); g.rounded_rectangle((1250, 70, 1870, 490), 16, outline=(150, 152, 160), width=5); K.label(g, (1560, 112), Z("it wedges", "越转越紧") if a > 20 else Z("it runs up", "往上爬"), 44, (190, 90, 6), "mm")
        return im
    def dial(self, im, a, tor, shut=None, far=22., bad=False, lamp=False, wide=False):
        g = ImageDraw.Draw(im); x0, x1, y = 330, 1590, 742; X = lambda v: x0 + (x1 - x0) * v / far; g.rounded_rectangle((x0, y - 9, x1, y + 9), 9, fill=(226, 226, 228)); ok = tor >= 7.4; v_ = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(v_).rounded_rectangle((270, 648, 1680, 846 if wide else 812), 24, fill=(255, 255, 255, 236)); im.alpha_composite(v_); g = ImageDraw.Draw(im)
        if wide: g.rounded_rectangle((X(0), y - 9, X(12), y + 9), 9, fill=(240, 176, 170)); g.rounded_rectangle((X(29.5), y - 9, x1, y + 9), 9, fill=(240, 176, 170)); g.rectangle((X(12), y - 9, X(29.5), y + 9), fill=(160, 214, 170))
        else: g.rounded_rectangle((x0, y - 9, max(X(a), x0 + 18), y + 9), 9, fill=GRN if ok else (236, 122, 20))
        for v, tx in ((7.6, Z("switch says “shut”", "到位信号")), (21, Z("tight", "锁紧"))): g.line((X(v), y - 24, X(v), y + 24), fill=K.INK if a >= v - .2 else (150, 150, 155), width=4); g.text((X(v), y + 48), tx, font=K.F(34), fill=K.INK if a >= v - .2 else (130, 130, 136), anchor="mm") if not wide else None
        g.ellipse((X(a) - 17, y - 17, X(a) + 17, y + 17), fill=K.INK); g.text((X(a), y - 50), f"{a:.0f}°", font=K.F(46, 800), fill=K.INK, anchor="mm")
        cx, cy, r = 1700, 300, 150; g.pieslice((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=(255, 255, 255), outline=K.INK, width=6); ang = lambda v: math.radians(180 + 180 * min(v, 8.5) / 8.5); g.arc((cx - r + 12, cy - r + 12, cx + r - 12, cy + r - 12), math.degrees(ang(7.1)), 359, fill=GRN, width=22); h = ang(tor); g.line((cx, cy, cx + 118 * math.cos(h), cy + 118 * math.sin(h)), fill=GRN if ok else K.INK, width=11); g.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=K.INK); g.text((cx, cy + 42), Z("the wrist feels", "手腕上的扭矩"), font=K.F(34, 600), fill=(96, 98, 104), anchor="mm"); g.text((cx, cy + 92), f"{tor:.1f} N·m", font=K.F(50), fill=GRN if ok else K.INK, anchor="mm")
        if lamp: lx, ly = X(7.6), y - 130; g.ellipse((lx - 34, ly - 34, lx + 34, ly + 34), fill=(255, 214, 70), outline=K.INK, width=5); [g.line((lx + 44 * math.cos(q), ly + 44 * math.sin(q), lx + 62 * math.cos(q), ly + 62 * math.sin(q)), fill=(232, 168, 20), width=7) for q in np.radians(range(0, 360, 45))]; K.label(g, (lx + 76, ly), Z("the tool has power", "工具通电了"), 42, (150, 104, 0), "lm")
    def view(self, k, tilt=None, lift=0., zoom=1., hide=(), drop=0., frm=(.22, -1, .46), at=(0, 0, 166), missing=False, only=None):
        s, d, J = self.s, self.d, self.lock; self.rest()
        for key, m, c, b, n in J.it:
            M = J.place(b, k)
            if b != "holder": M = d.shift(0, 0, lift) @ M
            if b == "tool" and tilt is not None: M = d.shift(0, 0, -drop) @ d.turn((1, 0, 0), tilt[0], (0, 0, 176 + lift)) @ d.turn((0, 1, 0), tilt[1], (0, 0, 176 + lift)) @ M
            show = b not in hide
            if missing and ("0.25 0.68" in n or n == self.sc[4]): show = False
            s.put(key, m, c, M, float(show), 1.8)
        s.look(at, frm, high=128 / zoom); return K.canvas(s.shot())
    def low(self, u): u = smooth(u); return dict(frm=(.22, -1, .46 - .34 * u), at=(0, 0, 166 + 16 * u), zoom=1 + .25 * u)
    def turns(self, t, L, T):
        w = lambda i, *x, **k: said(L, i, *x, **k); a = float(np.interp(t, [T["run"], T["run"] + .35, T["turn"] - .1, T["firm"], L[7]["start"] - .2], [3., 8.2, 8.2, 21, 21])); wide = t > L[7]["start"] - .1 and t < L[8]["start"] - .1; early, late = w(7, "early", "太早"), w(7, "late", "太晚"); lift = 7 * go(t, T["firm"] + .25, T["firm"] + .8) * (1 - go(t, L[7]["start"] - .35, L[7]["start"] - .05)); k = at_angle(a)
        if wide: a = float(np.interp(t, [early - .35, early, early + .25, late - .1, late + .25], [21, 9, 9, 32, 32]))
        leave = go(t, w(7, "stays", "tool", "工具") - .1, w(7, "rack", "架子"))
        if wide and leave > 0: im = self.view(331 + 24 * leave, hide=()); k = None
        else: im = self.view(k, lift=lift)
        sw = L[8]["start"] - .1 < t < T["bad"]; self.dial(im, min(a, 34), torque(a) if not wide else 7.5, far=34. if wide else 22., wide=wide, lamp=t > w(9, "power", "通电") - .15 and t < T["bad"]); g = ImageDraw.Draw(im)
        if wide:
            for v, a_, tx in ((early, 9, Z("too early", "太早")), (late, 32, Z("too late", "太晚"))):
                if t > v - .1: x = 330 + 1260 * a_ / 34; K.label(g, (x, 820), tx, 42, RED, "mm")
        if sw: p = np.array(self.s.where((-52, 0, 176))); q_ = np.array(self.s.where((self.lock.place("switch", 900) @ np.array([20, 3, -8., 1]))[:3])); g.line((500, 560, q_[0] - 20, q_[1] + 16), fill=PUR, width=7); g.ellipse((q_[0] - 26, q_[1] - 26, q_[0] + 26, q_[1] + 26), outline=PUR, width=7); K.label(g, (490, 580), Z("the switch", "到位信号"), 46, PUR, "rm")
        return im
    def believes(self, t, L, T):
        """The same lift by a program that takes the switch's word: nothing pulls yet, so the tool hangs loose on its three screws."""
        a = float(np.interp(t, [T["bad"] + .1, T["bad"] + .45], [3., 8.2])); up = go(t, T["lift"], T["lift"] + .7); c = (t - T["lift"]) * 7; tilt = (1.5 * up * math.sin(c), 1.2 * up * math.sin(c * .8 + 1)); im = self.view(at_angle(a), tilt=tilt, lift=24 * up, drop=1.2 * up, **self.low(up)); self.dial(im, a, .5); g = ImageDraw.Draw(im); K.label(g, (620, 92), Z("a bad program: believes the switch", "坏程序：只认到位信号"), 50, K.COLOUR["software"]); caught = t > T["caught"]
        if up > .9 and not caught: K.label(g, (1330, 470), Z("loose", "松的"), 60, RED)
        if caught: g.rounded_rectangle((1290, 480, 1670, 610), 20, fill=(255, 236, 234), outline=RED, width=8); r = 30 + 4 * math.sin(t * 14); g.ellipse((1360 - r, 545 - r, 1360 + r, 545 + r), fill=RED, outline=K.INK, width=4); g.text((1416, 545), Z("caught", "逮住了"), font=K.F(58), fill=RED, anchor="lm")
        return im
    def missing(self, t, L, T):
        w = lambda i, *x, **k: said(L, i, *x, **k); d, s, J = self.d, self.s, self.lock; lid = smooth((t - T["feel"] + .75) / .55)
        if lid < 1:                                            # the flange with its pads, one is taken out
            self.rest(); F, R = J.place("flange", at_angle(0)), J.place("ring", at_angle(0)); v = smooth((t - T["out"] - .1) / .6); X, _ = self.lid(lid, 0)
            for key, m, c, b, n in J.it:
                if b == "ring": s.put(key, m, c, X @ R, 1., 1.8)
                if b == "flange": s.put(key, m, c, F, 0. if "0.25 0.68" in n or n == self.sc[4] else 1., 1.8)
            for g_ in range(3): z = v if g_ == 1 else 0.; s.put(f"pad {g_}", self.one[g_], d.GREEN, d.shift(-46 * z, -36 * z, 40 * z) @ F, 1. if z < .98 else 0., 1.6); s.put(f"screw {g_}", self.screw[g_], (.2, .21, .24), d.shift(-46 * z, -36 * z, 44 * z) @ F, 1. if z < .98 else 0., 1.4)
            s.look((57 * (1 - lid), 0, 172), (0, -1, 1.15), high=128); im = K.canvas(s.shot()); g = ImageDraw.Draw(im); p = np.array(s.where((F @ np.r_[self.pad[1], 1])[:3]))
            if v > .8 and lid < .1: g.ellipse((p[0] - 52, p[1] - 44, p[0] + 52, p[1] + 44), outline=RED, width=8); K.label(g, (620, 92), Z("one pad left out", "少装了一块垫子"), 50, RED)
            return im
        up = 17 * go(t, T["feel"] + .1, T["feel"] + .7); wob = t > T["wob"]; c = (t - T["wob"]) * 9.8; im = self.view(at_angle(21), tilt=(2.2 * math.sin(c), 0) if wob else None, lift=up * 24 / 17, missing=True, **self.low(up / 17)); a = 24.; self.dial(im, 21, 7.5); g = ImageDraw.Draw(im); K.label(g, (620, 92), Z("one pad left out", "少装了一块垫子"), 50, RED)
        if w(14, "fall", "掉是") - .3 < t < T["wob"]: K.label(g, (1330, 470), Z("holds", "掉不了"), 56, GRN)
        if wob: K.label(g, (1330, 470), Z("wobbles", "在晃"), 56, RED); K.label(g, (1330, 526), Z("shown larger than it is", "晃动是特意放大的"), 34, (96, 98, 104))
        return im
    def hands(self, t, L, T):
        """What is left is a person's: count three pads, pull once."""
        w = lambda i, *x, **k: said(L, i, *x, **k); J, s, d = self.lock, self.s, self.d
        if t < T["tug"] - .3:
            self.rest(); F, R = J.place("flange", at_angle(0)), J.place("ring", at_angle(0)); X, _ = self.lid(0, 0)
            for key, m, c, b, n in J.it:
                if b == "ring": s.put(key, m, c, X @ R, 1., 1.8)
                if b == "flange": s.put(key, m, c, F, 1., 1.8)
            s.look((57, 0, 172), (0, -1, 1.15), high=128); im = K.canvas(s.shot()); g = ImageDraw.Draw(im); t0 = w(15, "count", "垫子数")
            for g_ in range(3):
                if t > t0 + .22 * g_: p = np.array(s.where((F @ np.r_[self.pad[g_], 1])[:3])); g.ellipse((p[0] - 46, p[1] - 46, p[0] + 46, p[1] + 46), fill=(255, 255, 255), outline=GRN, width=8); g.text((p[0], p[1] - 2), str(g_ + 1), font=K.F(62), fill=GRN, anchor="mm")
            return im
        v = math.sin(min(max((t - T["tug"]) / .5, 0), 1) * math.pi); im = self.view(at_angle(21), lift=17 - 1.2 * v, hide=("holder",)); g = ImageDraw.Draw(im); p = np.array(s.where((0, -40, 166 + 17))) + [0, 60 + 40 * v]; g.line((p[0], p[1], p[0], p[1] + 130), fill=K.COLOUR["owner"], width=26); g.polygon([(p[0], p[1] + 200), (p[0] - 50, p[1] + 120), (p[0] + 50, p[1] + 120)], fill=K.COLOUR["owner"]); K.label(g, (p[0] + 80, p[1] + 110), Z("pull once", "拽一下"), 52, K.COLOUR["owner"]); K.label(g, (1420, 330), Z("it holds", "纹丝不动"), 60, GRN) if t > T["tug"] + .55 else None; return im
    def home(self, t, L, T):
        """The arm sets its tool into the rack, and becomes a drawing."""
        s = self.s; self.rest(); n = len(self.zb["t_s"]); u = t - T["home"]; i = float(np.interp(u, [0, 4.6], [n * .10, n - 2])); q = [np.interp(i, range(n), self.zb[f"J{j}_deg"]) for j in range(1, 7)]; F = self.back.frames; at = float(np.interp(np.interp(i, range(n), self.zb["t_s"]), [f["t"] for f in F], range(len(F)))); ink = go(u, 3.6, 5.6); white = np.array((1., 1., 1.)); s.flat = ink; self.arm.put(s, q, line=2.); mix = lambda b, n_, c: tuple(np.array(c) * (1 - ink) + white * ink)
        for nme, m, c, on, kind in self.arm.things: s.put("arm " + nme, m, mix(0, 0, c), self.A.links(q)[on], 1., 2.)
        self.rack.put(s, 0, line=1.3, look=mix, hide=lambda b, n_: b == "hotend"); self.grip.put(s, 0, line=1.3, look=mix)
        for key, m, c, b, n_ in self.rack.it:
            if b == "hotend": s.put(key, m, mix(0, 0, c), self.back.place("hotend", at), 1., 1.3)
        z = smooth(u / 5.5); a = math.radians(42 - 60 * z); s.look(np.array([60., 230, 210]) * (1 - z) + np.array([330., 30, 210]) * z, (math.cos(a), math.sin(a), .55 - .06 * z), high=560 + 640 * z); return K.canvas(s.shot())
    def risk(self, im, t, L, T):
        """The line of the risk list, which the owner points at: it comes forward, stands small at the side, and is ticked where it is answered."""
        t0 = T["risk"]
        if t < t0 - .35 or t > T["ring"] + .1: return
        small = go(t, T["run"] - .5, T["run"]) * (1 - go(t, T["slip"] - .75, T["slip"] - .25)); k = smooth((t - t0 + .35) / .4) * (1 - go(t, T["ring"] - .25, T["ring"] + .05)); w, h = 1180, 560; c = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); g = ImageDraw.Draw(c); g.rectangle((14, 14, w + 14, h + 14), fill=(190, 190, 196, 160)); g.rectangle((0, 0, w, h), fill=(255, 255, 255), outline=K.COLOUR["mechanical"], width=13); g.text((60, 70), Z("Risk list", "风险清单"), font=K.F(44, 600), fill=K.GREY, anchor="lm")
        for j, row in enumerate(Z(("A tool is carried off with its lock", "not quite shut, and falls."), ("工具还没锁紧就被提走", "结果半路掉了下来"))): g.text((60, 160 + 74 * j), row, font=K.F(62), fill=K.INK, anchor="lm")
        for j, (n, when, who) in enumerate(((Z("answer", "怎么防"), L[7]["end"] + .1, "owner"), (Z("test", "怎么验"), L[12]["end"] + .2, "owner"), (Z("what is left", "还漏啥"), 1e9, "owner"))): x, y = 60 + Z((0, 370, 660), (0, 340, 680))[j], 340; g.rectangle((x, y, x + 64, y + 64), outline=K.INK, width=6); g.text((x + 86, y + 32), n, font=K.F(50), fill=K.INK, anchor="lm"); K.tick(g, x + 8, y + 30, K.COLOUR[who], 1.1, 16) if t > when else None
        if t > T["wob"] + .6: g.text((746, 452), Z("a missing pad", "少装了一块垫子"), font=K.F(46), fill=RED, anchor="lm")
        if t > T["slip"]: g.text((60, 490), Z("signed: owner", "签字：负责人"), font=K.F(46), fill=K.COLOUR["owner"], anchor="lm"); K.tick(g, 400, 496, K.COLOUR["owner"], 1., 15)
        z = (1 - small) * 1. + small * .46; c = c.resize((int(c.width * z), int(c.height * z)), Image.LANCZOS); x = int((960 - 590) * (1 - small) + 36 * small); y = int((130 + 900 * (1 - k)) * (1 - small) + 40 * small)
        if y < 1070: im.alpha_composite(c.crop((0, 0, c.width, min(c.height, 1080 - y))), (x, y))
