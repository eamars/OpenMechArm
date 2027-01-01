"""Scene 2: the title, two jobs, and a way to run them. The jobs are the simulator's own (out/software/film), the stiff wrist is worked out from the same path, the gate and the ring start here."""
import math, numpy as np; from functools import lru_cache; from PIL import Image, ImageDraw; import kit as K, jobs; from kit import go, smooth, said, Z
N, LEFT, TAIL = 2, {"owner", "mechanical", "making", "software"}, 4.2
GAP = {0: 6.9, 1: .45, 2: .7, 3: 1.5, 4: .5, 5: 1.5, 6: 1.5, 7: 4.3, 8: .5, 9: .25, 10: .25, 11: .25, 12: .6, 13: .9, 14: .45, 15: .9, 16: 2., 17: .5, 18: 1.9}; SPEED = {2: 1.05, 4: 1.05, 6: 1.05, 15: 1.05, 17: 1.05}; FACE = {13: "electronics-2"}; GAP.update(K.Z({}, {1: .2}))          # in Mandarin his second line goes straight on from the first
GRN, RED, SEATS = (34, 140, 62), (200, 48, 44), ("master", "mechanical", "making", "software", "electronics"); CARRY = "film/job/with-skin/charge shell 8"; PIPE = "film/print/4 the pipe grows"; TAKE = "film/print/3 take the hot tool"; SAY, KEY = Z(("You are the master coordinator.", .062), ("你来当总协调。", .19))          # what the owner types, and the seconds a key
def times(L):
    w = lambda i, *x, **k: said(L, i, *x, **k); e = L[18]["end"]
    return dict(who=6.35, arm=L[2]["start"] - .5, take=w(2, "changes", "换工具") - .45, job=L[3]["start"] - .6, pipe=L[5]["start"] - .3, stiff=L[6]["start"] - .6, ink=L[6]["end"] + .55, type=L[6]["end"] + 1.25, sent=L[7]["start"] - .35, seats=w(7, "five", "5", "五个") - .2, out=w(12, "hand", "我派") - .1, back=w(12, "comes", "交上来") - .25, loop=L[15]["start"] - .55, slap=e + .15)
def sounds(L, put):
    T = times(L); w = lambda i, *x, **k: said(L, i, *x, **k); put(.5, "clunk", .5); put(w(0, "boards", "板子"), "tick", 2.5); put(w(0, "firmware", "固件"), "tick", 2.5); put(w(1, "project", "项目") + .1, "stamp", .7); [put(w(2, "six", "6", "六个") + .11 * k, "tick", 1.6) for k in range(6)]; put(w(2, "kilos", "kilo", "公斤") - .1, "thud", .6); put(T["take"] + 1.9, "click", 1.2); put(w(3, "two", "2", "两个"), "tick", 2.5); put(w(3, "two", "2", "两个") + .2, "tick", 2.5)
    put(w(4, "off", "端过去"), "click", .6); put(w(6, "there", "送到", end=True), "bad", .7); put(w(6, "six", "6", "后三个"), "beep", .6); n = len(SAY); [put(T["type"] + KEY * k, "tick", 1. if SAY[k] != " " else .4) for k in range(n)]; put(T["type"] + KEY * n + .35, "click", 1.3); [put(T["seats"] + .2 * k, "knock", .45) for k in range(4)]
    put(T["out"], "paper", .9); put(T["back"] + .3, "paper", .9); [put(T["back"] + .75 + .12 * k, "tick", 2.3) for k in range(4)]; put(Z(L[14]["start"], w(14, "肯定")) + .1, "tick", 2.); put(w(14, "me", "我也"), "tick", 2.)
    put(w(15, "says", "say", "没问题") + .25, "bad", .7); put(w(15, "test", "先测"), "tick", 2.5); put(w(15, "signs", "sign", "换个人"), "stamp", .9); put(L[15]["end"] + .35, "clunk", .8); put(w(16, "pass", "没过"), "bad", .8); put(w(17, "gate", "放行"), "knock", .9); put(w(17, "fix", "要改") + .15, "click", 1.2); put(L[17]["end"] - .45, "tick", 2.5); put(L[17]["end"] - .05, "stamp", .9); put(L[17]["end"] + .55, "clunk", .8); put(T["slap"], "paper", 1.6); put(T["slap"] + .03, "stamp", .8)
def lathe(profile, n=40):
    import vtk; from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray; a = np.linspace(0, 2 * np.pi, n, endpoint=False); P = np.array([(r * math.cos(q), r * math.sin(q), z) for r, z in profile for q in a]); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n) for i in range(len(profile) - 1) for j in range(n)] + [(i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(profile) - 1) for j in range(n)]; pd = vtk.vtkPolyData(); v = vtk.vtkPoints(); v.SetData(numpy_to_vtk(P, deep=True)); pd.SetPoints(v); c = vtk.vtkCellArray(); c.SetCells(len(F), numpy_to_vtkIdTypeArray(np.c_[np.full(len(F), 3), np.array(F)].ravel().astype(np.int64), deep=True)); pd.SetPolys(c); e = vtk.vtkPolyData(); ev = vtk.vtkPoints(); ev.SetData(numpy_to_vtk(P, deep=True)); e.SetPoints(ev); l = vtk.vtkCellArray()
    for i, (r, z) in enumerate(profile):
        if r > 1: l.InsertNextCell(n + 1); [l.InsertCellPoint(i * n + j % n) for j in range(n + 1)]
    e.SetLines(l); return pd, e
def jars():
    """The Mandarin film's first job is coffee: where the simulator has its cases stand small glass jars, and seven of them are filled."""
    import vtk; out = [], [], []; glass, gone = lathe(((0, 3), (12, 3), (13, 5), (13, 38), (9, 44), (9, 47), (10.5, 47), (10.5, 54), (8.5, 54))), lathe(((0, 4.5), (11.5, 4.5), (11.5, 27), (0, 27)))
    for k, (x, y) in enumerate(((488.5, 208.5), (458.3, 245.8), (428.1, 283.1), (397.9, 320.4), (367.7, 357.7), (525.8, 238.7), (495.6, 276.), (465.4, 313.3), (435.2, 350.6), (405., 387.9))):
        for j, m in enumerate((glass[0], glass[1], gone[0])):
            if j == 2 and k > 6: continue
            m_ = vtk.vtkTransform(); m_.Translate(x, y, 0); f = vtk.vtkTransformPolyDataFilter(); f.SetTransform(m_); f.SetInputData(m); f.Update(); out[j].append(f.GetOutput())
    def one(A): a = vtk.vtkAppendPolyData(); [a.AddInputData(q) for q in A]; a.Update(); return a.GetOutput()
    return (one(out[0]), one(out[1])), (one(out[2]), vtk.vtkPolyData())
COFFEE = (.30, .18, .10)
class Grains:
    """The powder, as the simulator has it: one small body at each of its two hundred places."""
    def __init__(self, n=200, r=2.3):
        import vtk; from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray; self.o = np.array([(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)]); f = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); F = (f[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3); self.pd = vtk.vtkPolyData(); self.v = vtk.vtkPoints(); self.v.SetData(numpy_to_vtk(np.zeros((6 * n, 3)), deep=True)); self.pd.SetPoints(self.v); c = vtk.vtkCellArray(); c.SetCells(len(F), numpy_to_vtkIdTypeArray(np.c_[np.full(len(F), 3), F].ravel().astype(np.int64), deep=True)); self.pd.SetPolys(c); self.mesh = (self.pd, vtk.vtkPolyData())
    def put(self, stage, name, P, alpha=1.):
        from vtk.util.numpy_support import numpy_to_vtk; self.v.SetData(numpy_to_vtk((np.array(P, float)[:, None] + self.o).reshape(-1, 3), deep=True)); self.v.Modified(); self.pd.Modified(); stage.put(name, self.mesh, Z((.12, .12, .13), COFFEE), None, alpha, 0)
class Scene:
    def __init__(self):
        import draw as d, arm3d as A; self.d, self.A = d, A; self.s = d.Stage(K.W_, K.H_); self.arm = A.Arm(); self.two = [d.Stage(952, 1080), d.Stage(952, 1080)]; hand = ["gripper", "gripper, finger +, itself", "gripper, finger -, itself"]; self.job = jobs.Job(CARRY, ["world", *hand, "cup"]); self.pipe = jobs.Job(PIPE, ["world", "hotend"] + [f"pipe {i:03d}" for i in range(68)]); self.take = jobs.Job(TAKE, ["world", "hotend", "touch probe"]); load = lambda p: np.load(jobs.S / p / "path.npz"); self.g = [Grains(), Grains()]
        if K.ZH: glass, filled = jars(); self.job.it = [(k, glass, (.74, .87, .92), b, n) if "brass" in n else (k, m, c, b, n) for k, m, c, b, n in self.job.it] + [("coffee", filled, COFFEE, "world", "coffee")]
        self.z = {k: (lambda z: (z["t_s"], np.array([z[f"J{j}_deg"] for j in range(1, 7)]).T))(load(p)) for k, p in (("job", "film/job/charge shell 8"), ("pipe", PIPE), ("take", TAKE))}; M = A.links(self.q("job", 400))["J6"]; self.off = {b: np.linalg.inv(M) @ self.job.place(b, 400) for b in [*hand, "cup"]}; self.hand = hand
        rel, held, q = self.off["cup"], self.q("job", 354)[3:], self.q("job", 354)[:3].copy(); self.held = {}                       # the same cup on the same way, with the three joints of the wrist held
        for i in range(354, 606, 6):
            goal = self.job.place("cup", i)[:3, 3]; at = lambda v: (A.links([*v, *held])["J6"] @ rel)[:3, 3]
            for _ in range(14): e = goal - at(q); J = np.array([(at(q + h) - at(q)) / .01 for h in np.eye(3) * .01]).T; q = q + np.clip(J.T @ np.linalg.solve(J @ J.T + .02 * np.eye(3), e), -5, 5)
            self.held[i] = np.r_[q, held]
        best = min(((abs(math.hypot(p[0], p[1]) - 690) + abs(p[2] - 560), a, b) for a in range(-80, 61, 4) for b in range(-136, -19, 4) for p in [(A.links((0, a, b, 0, b - a, -60))["J6"] @ rel)[:3, 3]]), key=lambda v: v[0]); self.reach = np.array([-28., best[1], best[2], 0, best[2] - best[1], -60.]); self.bottle = lathe(((0, 0), (40, 0), (45, 5), (45, 168), (20, 226), (15, 232), (15, 258), (18, 258), (18, 278), (0, 278)))
        p = d.Stage(620, 440); m = A.kept("old wrist bracket 2", lambda: d.load(d.PARTS / "old-wrist-bracket-2.step")); b = m[0].GetBounds(); mid = [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]; self.pic = {}; p.put("b", m, d.ALU); p.look(mid, (.8, -.75, .55), high=1.55 * max(b[1] - b[0], b[3] - b[2], b[5] - b[4])); self.pic["mechanical"] = Image.fromarray(p.shot()); b_ = max(b[1] - b[0], b[3] - b[2], b[5] - b[4]); big = d.Stage(1500, 1000); big.flat = 1.; big.put("b", m, (1, 1, 1)); big.look(mid, (.8, -.75, .55), high=1.45 * b_); self.plan = Image.fromarray(big.shot()).convert("RGB")
        mesh, M = A.board("control board"); q_ = d.Stage(620, 440); q_.put("c", mesh, (.15, .47, .24), np.eye(4), 1., 1.1); c = mesh[0].GetBounds(); q_.look([(c[0] + c[1]) / 2, (c[2] + c[3]) / 2, (c[4] + c[5]) / 2], (0, -.28, 1), up=(0, 1, 0), high=max(1.12 * (c[3] - c[2]), 1.06 * (c[1] - c[0]) * 440 / 620)); self.pic["electronics"] = Image.fromarray(q_.shot()); self.pic["making"] = self.cut(); self.small = d.Stage(620, 440)
        o = d.Stage(620, 440); o.flat = 1.; self.arm.put(o, (-20, -60, -75, 0, 40, 0), colour=(1, 1, 1), line=1.6); o.look((170, 20, 300), (1, -.9, .5), high=760); self.pic["arm"] = Image.fromarray(o.shot()); self.code = self.source(); self.was = Image.open(K.SHOTS / "end-01.png").convert("RGB"); f = Image.open(K.SHOTS / "scene-03-first.png").convert("RGB"); g_ = np.asarray(f).astype(int).max(2); self.first = f, Image.fromarray(np.where(g_ < 60, g_, 255).astype("uint8")).convert("RGB")
    def cut(self): return Image.open(K.SHOTS / 'cutter-hits.png').convert('RGB').crop((330, 60, 1330, 769))
    def source(self):
        f = sorted((self.d.REPO / "Firmware").rglob("*.cpp")) + sorted((self.d.REPO / "Firmware").rglob("*.c")); x = [l for l in f[0].read_text(encoding="utf-8").splitlines() if l.strip() and not l.strip().startswith(("//", "*", "/*", "#"))]; return x[:16]
    def q(self, k, i):
        J = dict(job=self.job, pipe=self.pipe, take=self.take)[k]; i = min(max(i, 0), len(J.frames) - 1); t = np.interp(i, range(len(J.frames)), [f["t"] for f in J.frames]); ts, Q = self.z[k]; return np.array([np.interp(t, ts, Q[:, j]) for j in range(6)])
    def rest(self):
        self.s.flat = 0.
        for j in (self.job, self.pipe, self.take): j.put(self.s, 0, 0.)
        self.A.bench(self.s, 0.); [self.s.put(f"bottle {k}", self.bottle, (1, 1, 1), None, 0.) for k in (0, 1)]; self.g[0].put(self.s, "grains", np.zeros((200, 3)), 0.)
    def frame(self, t, L):
        T = times(L); P = [(0, self.title), (T["who"], self.who), (T["arm"], self.whole), (T["take"], self.tools), (T["job"], self.powder), (T["pipe"], self.grows), (T["stiff"], self.stiff), (T["ink"], self.start), (T["sent"], self.seats), (T["loop"], self.loop), (T["slap"] - .2, self.slap)]; i = max(j for j, p in enumerate(P) if p[0] <= t); im = P[i][1](t, L, T); v = (t - P[i][0]) / .35
        if i and v < 1 and i != 10: im = Image.blend(P[i - 1][1](t, L, T), im, smooth(max(0., v)))
        if t > T["who"] + .3: K.note(ImageDraw.Draw(im))
        K.people(im, t, [l for l in L if not (T["sent"] - .2 < l["start"] < T["loop"] and l["who"] != "owner")], LEFT); return im
    def view(self, t):
        """The title's picture without its words: from the click out to the whole arm, and the left side goes white for them."""
        s = self.s; self.rest(); u = smooth((t - .25) / 3.6); i = float(np.interp(t, [0, .5, 2.6, 5.6], [291, 296, 352, 371])); q = self.q("take", i); M = self.A.links(q)["J6"]; c0 = (self.A.links(self.q("take", 291))["J6"] @ np.array([640., 0, 191, 1]))[:3]; a = math.radians(12 - 40 * u); v = np.array([math.cos(a), math.sin(a), .3 + .14 * u]); right = np.array([-v[1], v[0], 0]) / math.hypot(v[0], v[1]); self.arm.put(s, q, colour=None)
        for n, mesh, c, on, kind in self.arm.things: s.put("arm " + n, mesh, self.d.ORANGE, self.A.links(q)[on]) if n == "lock ring" else None
        self.take.put(s, i, line=1.5); s.look(c0 * (1 - u) + (np.array([130., 130, 270]) - right * 430) * u, v, high=150 * (1 - u) ** 1.6 + 1180 * (1 - (1 - u) ** 1.6)); im = K.canvas(s.shot()); w_ = go(t, 1.8, 2.9)
        if w_ > 0: fog = Image.fromarray(np.tile((np.clip(1.25 - np.arange(1920) / 980, 0, 1) * 255 * w_).astype("uint8"), (1080, 1))); im.paste((255, 255, 255), (0, 0), fog)
        return im
    def title(self, t, L, T):
        im = self.view(t); g = ImageDraw.Draw(im); k = go(t, 2.75, 3.4); c = lambda v: tuple(int(255 - (255 - q) * k) for q in v); g.text((130, 400), "OpenMechArm", font=K.F(132, 800), fill=c(K.INK), anchor="lm") if k else None; [g.text((134, 540 + 82 * j), x, font=K.F(62), fill=c(K.COLOUR["master"]), anchor="lm") for j, x in enumerate(Z(("Part 1: research", "and development"), ("第一集：研发",)))] if k else None
        return Image.blend(self.was, im.convert("RGB"), smooth(t / .55)).convert("RGBA") if t < .55 else im
    def who(self, t, L, T):
        im = K.paper(); w = lambda i, *x, **k: said(L, i, *x, **k); g = ImageDraw.Draw(im); own = K.COLOUR["owner"]; up = 210 * go(t, w(1, "run", "带") - .5, w(1, "run", "带"))
        for x, n, when in ((370, "robot arm", T["who"] + .2), (960, "circuit boards", w(0, "circuit", "画板子") - .2), (1550, "firmware", w(0, "firmware", "写固件") - .3)):
            k = go(t, when, when + .3)
            if k <= 0: continue
            y = int(420 - up + 60 * (1 - k)); box = (x - 265, y - 190, x + 265, y + 190)
            if n == "firmware":
                g.rounded_rectangle(box, 18, fill=(28, 31, 40)); [g.text((box[0] + 26, box[1] + 22 + 21.5 * i), l[:46], font=K.F(17, 500), fill=((150, 205, 255), (232, 200, 130), (170, 220, 160), (214, 216, 224))[(i * 7 + len(l)) % 4]) for i, l in enumerate(self.code)]; g.rectangle((box[2] - 14, box[1] + 30, box[2] + 8, box[3] - 30), fill=(28, 31, 40)) if False else None
            else: p = self.pic["arm" if n == "robot arm" else "electronics"].resize((530, 376), Image.LANCZOS); im.paste(p, (x - 265, y - 188)); g = ImageDraw.Draw(im)
            g.rounded_rectangle(box, 18, outline=(206, 208, 212), width=4); K.label(g, (x, y + 232), Z(n, {"robot arm": "机械臂", "circuit boards": "电路板", "firmware": "固件"}[n]), 46, K.INK, "mm")
            if n == "robot arm" and t > w(0, "never", "一台都没") - .1: g.text((x + 190, y - 120), "?", font=K.F(120, 800), fill=own, anchor="mm")
            if n != "robot arm" and t > w(0, *(("boards", "板子") if "boards" in n else ("firmware", "固件"))): K.tick(g, x + 150, y + 110, own, 1.6, 17)
        k = go(t, w(1, "run", "带") - .3, w(1, "project", "项目") + .3)
        if k > 0:                                               # a plan: work, and the gates in it
            x0, x1, y0 = 180, 1740, 560; span = (x1 - x0) * k; g.line((x0, y0 + 250, x0 + span, y0 + 250), fill=(150, 152, 160), width=5); bars = ((0, .26, "mechanical", 0), (.10, .36, "electronics", 1), (.22, .40, "making", 2), (.44, .70, "mechanical", 0), (.50, .78, "software", 1), (.62, .82, "making", 2), (.86, 1., "software", 1))
            for a, b, c, row in bars: e = min(b, k); g.rounded_rectangle((x0 + (x1 - x0) * a, y0 + 74 * row, x0 + (x1 - x0) * e, y0 + 74 * row + 54), 12, fill=K.COLOUR[c]) if e > a + .02 else None
            for a in (.42, .84): x = x0 + (x1 - x0) * a; (g.line((x, y0 - 22, x, y0 + 262), fill=own, width=9), K.tick(g, x - 24, y0 - 50, own, .9, 16)) if k > a else None
        return im
    def whole(self, t, L, T):
        """The arm as it is: six joints, and two litre bottles in its hand."""
        s, d, A = self.s, self.d, self.A; self.rest(); w = lambda i, *x, **k: said(L, i, *x, **k); u = (t - T["arm"]) / 7; q = self.reach + [10 * smooth(u), 0, 0, 0, 0, 0]; A.bench(s); self.arm.put(s, q); M = A.links(q)["J6"]; hang = w(2, "two", "2", "能提") - .2; kg = go(t, hang, hang + .3)
        for key, m, c, b, n in self.job.it:
            if b in self.hand: s.put(key, m, c, M @ self.off[b], 1., 1.6)
        tip = (M @ self.off["cup"] @ np.array([0, 0, 25, 1]))[:3]; side = np.array([-math.sin(math.radians(q[0])), math.cos(math.radians(q[0])), 0]); drop = 1 - smooth((t - hang) / .35); [s.put(f"bottle {k}", self.bottle, (1, 1, 1), d.shift(*(tip + side * (50 if k else -50) + [0, 0, -345 + 60 * drop])), kg, 2.4) for k in (0, 1)]
        a = math.radians(-58 - 10 * smooth(u)); s.look((250, -60, 330), (math.cos(a), math.sin(a), .34), high=960); im = K.canvas(s.shot()); g = ImageDraw.Draw(im); P = lambda p: np.array(s.where(p)); at = A.links(q); six = w(2, "six", "6", "六个")
        if kg > .6: p = P(tip); [g.line((*p, *P(tip + side * (50 if k else -50) + [0, 0, -67 + 60 * drop])), fill=K.INK, width=5) for k in (0, 1)]; K.label(g, P(tip + side * 50 + [0, 0, -230]) + [84, 0], "2 kg", 64, K.COLOUR["owner"]) if t > w(2, "kilos", "kilo", "公斤") - .1 else None
        before = ["bench"] + [j["name"] for j in A.J]
        X = [P((at[before[k]] @ np.r_[j["output_face"], 1])[:3]) for k, j in enumerate(A.J)]; B = [x.copy() for x in X]
        for _ in range(60):                                     # no number hides another
            for a_ in range(6):
                for b_ in range(a_): v = B[a_] - B[b_]; n = np.linalg.norm(v); (B[a_].__iadd__((v / n if n > 1 else np.array([0, -1.])) * (84 - n) / 2), B[b_].__isub__((v / n if n > 1 else np.array([0, -1.])) * (84 - n) / 2)) if n < 84 else None
        for k, x in enumerate(B):
            if six + .11 * k < t: g.ellipse((x[0] - 36, x[1] - 36, x[0] + 36, x[1] + 36), fill=K.COLOUR["master"], outline=(255, 255, 255), width=5); g.text((x[0], x[1] - 1), str(k + 1), font=K.F(48, 800), fill=(255, 255, 255), anchor="mm")
        return im
    def tools(self, t, L, T):
        s = self.s; self.rest(); i = float(np.interp(t, [T["take"], T["take"] + 1.9, T["take"] + 2.1, T["take"] + 3.6], [150, 292, 296, 371])); self.arm.put(s, self.q("take", i)); self.take.put(s, i, line=1.5); u = smooth((t - T["take"]) / 3.5); a = math.radians(-12 - 14 * u); s.look((130, 230, 250), (math.cos(a), math.sin(a), .5), high=800); return K.canvas(s.shot())
    def powder(self, t, L, T):
        """Job one: the cup off the powder scale, and poured out."""
        s = self.s; self.rest(); w = lambda i, *x, **k: said(L, i, *x, **k); i = float(np.interp(t, [T["job"], L[4]["start"], w(4, "cup", "一小杯"), w(4, "off", "端过去"), w(4, "pour", "倒进") - .1, L[4]["end"] - .25, L[4]["end"] + .75, L[4]["end"] + 1.3], [150, 262, 320, 354, 482, 535, 557, 580])); self.arm.put(s, self.q("job", i)); self.job.put(s, i, line=1.5, show=jobs.CLEAR); self.g[0].put(s, "grains", self.job.frames[int(i)]["powder"], 1. if i > 340 else 0.); u = go(t, w(4, "pour", "倒进") - .7, w(4, "pour", "倒进") + .5); v = go(t, T["job"] + .5, L[4]["start"] + .2); at = np.array([330., 20, 200]) * (1 - v) + np.array([400., 10, 150]) * v; at = at * (1 - u) + np.array([420., 225, 62]) * u; a = math.radians(-10 + 24 * v + 22 * u)
        s.look(at, (math.cos(a), math.sin(a), .5), high=(900 - 320 * v) * (1 - u) + 430 * u); im = K.canvas(s.shot()); g = ImageDraw.Draw(im); P = lambda p: np.array(s.where(p))
        for n, when in ((1, w(3, "two", "2", "两个")), (2, w(3, "two", "2", "两个") + .2)):
            if t > when: on = n == 1 and t > L[4]["start"] - .1; x = 110 + 130 * (n - 1); g.ellipse((x - 52, 60, x + 52, 164), fill=K.COLOUR["owner"] if on or t < L[4]["start"] - .1 else (200, 200, 206)); g.text((x, 111), str(n), font=K.F(70, 800), fill=(255, 255, 255), anchor="mm")
        if w(4, "opentrickler", "trickler", "trick", "scale", "秤上") - .1 < t < w(4, "pour", "倒进") - .5: p = P((470, -215, 245)); K.label(g, p + [110, -40], Z("powder scale: OpenTrickler", "咖啡秤"), 46, (38, 48, 150), "lm")
        if w(4, "cup", "一小杯") - .15 < t < w(4, "pour", "倒进") - .2: p = P(self.job.place("cup", i)[:3, 3] + [0, 0, 25]); g.ellipse((p[0] - 74, p[1] - 74, p[0] + 74, p[1] + 74), outline=K.COLOUR["owner"], width=8)
        return im
    def grows(self, t, L, T):
        """Job two: a pipe round a corner, each layer leaning a little more than the last."""
        s = self.s; self.rest(); w = lambda i, *x, **k: said(L, i, *x, **k); i = float(np.interp(t, [T["pipe"], w(5, "like", "你看") - .1], [4, 402])); gone = go(t, w(5, "like", "你看") - .1, w(5, "like", "你看") + .35); out = self.pipe.frames[int(i)].get("without", ()); al = 1 - gone
        self.arm.put(s, self.q("pipe", i), al); self.pipe.put(s, i, line=1.3, show=lambda b, n: 0. if b in out and gone < .5 else al if b == "hotend" else 1.); u = smooth((t - T["pipe"]) / 4); a = math.radians(-148 + 16 * u); s.look((350, -84, 92 + 8 * u), (math.cos(a), math.sin(a), .34), high=300 - 50 * u); im = K.canvas(s.shot()); g = ImageDraw.Draw(im)
        for n in (1, 2): x = 110 + 130 * (n - 1); g.ellipse((x - 52, 60, x + 52, 164), fill=K.COLOUR["owner"] if n == 2 else (200, 200, 206)); g.text((x, 111), str(n), font=K.F(70, 800), fill=(255, 255, 255), anchor="mm")
        return im
    def stiff(self, t, L, T):
        """The same cup, the same way: with the wrist held it gets there and cannot pour; with all six it turns the cup over."""
        d, A = self.d, self.A; w = lambda i, *x, **k: said(L, i, *x, **k); there = w(6, "there", "送到", end=True); i = float(np.interp(t, [T["stiff"] + .3, there, w(6, "pointing", "没用") - .1, w(6, "way", "出来") - .1, w(6, "takes", "前三个") + .3, w(6, "joints", "后三个")], [392, 480, 486, 534, 557, 580])); im = K.paper(); key = sorted(self.held); cup = self.job.place("cup", 400); rest = np.array(self.job.frames[400]["powder"]); local = (np.linalg.inv(cup) @ np.c_[rest, np.ones(len(rest))].T).T[:, :3]
        for side, s in enumerate(self.two):
            q = np.array([np.interp(i, key, [self.held[k][j] for k in key]) for j in range(6)]) if side == 0 else self.q("job", i); M = A.links(q)["J6"]; C = M @ self.off["cup"] if side == 0 else self.job.place("cup", i); tilt = math.degrees(math.acos(min(1, max(-1, C[2, 2])))); at = A.links(q)
            for n, mesh, c, on, kind in self.arm.things: s.put("arm " + n, mesh, tuple(.45 * np.array(c) + .55 * np.array((.88, .36, .32))) if side == 0 and on in ("J4", "J5", "J6") and kind == "skin" else c, at[on], 1., 1.8)
            for k_, m, c, b, n in self.job.it: s.put(k_, m, c, self.job.place(b, i) if b == "world" or side else M @ self.off[b], jobs.CLEAR(b, n) or 1., 1.4)
            self.g[side].put(s, "grains", (C @ np.c_[local, np.ones(len(local))].T).T[:, :3] if side == 0 else self.job.frames[int(i)]["powder"]); s.look((430, 265, 118), (1, .5, .42), high=500); im.paste(Image.fromarray(s.shot()), (968 * side, 0)); g = ImageDraw.Draw(im); x = 476 + 968 * side; g.rounded_rectangle((x - 250, 46, x + 250, 138), 20, fill=(255, 255, 255)); K.label(g, (x, 92), Z("wrist held stiff", "手腕锁死") if side == 0 else Z("all six joints", "六个关节都动"), 54, RED if side == 0 else GRN, "mm"); p = np.array(s.where(C[:3, 3] + C[:3, 2] * 25)) + [968 * side, 0]
            if t > there - .1: g.ellipse((p[0] - 84, p[1] - 84, p[0] + 84, p[1] + 84), outline=RED if side == 0 else GRN, width=8); K.label(g, p + [0, -124], f"{tilt:.0f}°", 58, RED if side == 0 else GRN, "mm")
            if side == 0 and t > w(6, "pointing", "没用"): g.rounded_rectangle((x - 330, 138, x + 330, 212), 20, fill=(255, 255, 255)); K.label(g, (x, 174), Z("it gets there, and can't pour", "杯子到了可粉倒不出来"), 42, RED, "mm")
        g.line((960, 0, 960, 1080), fill=(206, 208, 212), width=6); return im
    def start(self, t, L, T):
        """The arm becomes a drawing; and one sentence starts the team."""
        s = self.s; self.rest(); u = t - T["ink"]; ink = go(u, .1, .9); s.flat = ink; q = (-20, -60, -75, 0, 40, 0); at = self.A.links(q); self.A.bench(s, 1 - ink)
        for n, mesh, c, on, kind in self.arm.things: s.put("arm " + n, mesh, tuple(np.array(c) * (1 - ink) + ink), at[on], 1., 2.)
        k = go(u, .5, 1.1); s.look((170 - 0 * k, 20, 300 - 130 * k), (1, -.9, .5), high=900 + 240 * k); im = K.canvas(s.shot()); g = ImageDraw.Draw(im); n = int((t - T["type"]) / KEY); sent = t > T["type"] + KEY * len(SAY) + .35
        if k > .3: who = im.copy(); im.alpha_composite(K.seats.sprite("owner", 226, False), (64, 758)); im.paste(Image.blend(who, im, smooth((k - .3) / .5))); g = ImageDraw.Draw(im)
        if k > .3: g.rounded_rectangle((330, 796, 1590, 940), 26, fill=(255, 255, 255), outline=K.COLOUR["owner"], width=6); K.seats.tag(g, 364, 796, "owner", 32); tx = SAY[:max(n, 0)]; g.text((390, 870), tx, font=K.F(64, 600), fill=K.INK if not sent else K.COLOUR["master"], anchor="lm"); x = 394 + K.F(64, 600).getlength(tx); g.rectangle((x, 836, x + 5, 904), fill=K.INK) if (t * 2.2) % 1 < .6 or 0 < n < len(SAY) else None
        return im
    def seats(self, t, L, T):
        """Five sit down, each with what it does."""
        im = K.paper(); g = ImageDraw.Draw(im); w = lambda i, *x, **k: said(L, i, *x, **k); X = {n: 200 + 380 * i for i, n in enumerate(SEATS)}; job = {"mechanical": L[8]["start"], "making": L[9]["start"], "electronics": L[10]["start"], "software": L[11]["start"]}; wrong = Z(L[14]["start"], w(14, "肯定")) + .05
        for i, n in enumerate(SEATS):
            k = go(t, T["sent"] + .1, T["sent"] + .4) if n == "master" else go(t, T["seats"] + .2 * (i - 1), T["seats"] + .2 * (i - 1) + .3)
            if k <= 0: continue
            say = next((l for l in L if l["who"] == n and l["start"] - .12 <= t <= l["end"] + .2 and T["sent"] < l["start"] + .5), None); z = int((250 + (50 if say else 0)) * (.7 + .3 * k)) // 2 * 2; face = say["face"] if say else n; im.alpha_composite(K.seats.sprite(face, z, False), (X[n] - z // 2, 690 - z)); g = ImageDraw.Draw(im); g.text((X[n], 716), K.NAME[n], font=K.F(30, 600), fill=K.GREY, anchor="mm") if not say else None
            if n in job and t > job[n] - .1:
                e = go(t, job[n] - .1, job[n] + .2); y = int(210 + 50 * (1 - e)); p = self.moving(t) if n == "software" else self.pic[n]; p = p.resize((340, 241), Image.LANCZOS); im.paste(p, (X[n] - 170, y - 120)); g = ImageDraw.Draw(im); g.rounded_rectangle((X[n] - 172, y - 122, X[n] + 172, y + 122), 14, outline=K.COLOUR[n], width=7)
            if t > wrong + .05 * i: self.cross(g, X[n] + 92, 470, .8 + .25 * max(0, 1 - (t - wrong - .05 * i) / .2))
        if T["out"] < t < T["loop"]:
            for i, n in enumerate(SEATS[1:]):
                e, b = go(t, T["out"] + .09 * i, T["out"] + .09 * i + .55), go(t, T["back"] + .07 * i, T["back"] + .07 * i + .5); home = np.array([X["master"] - 60 + 40 * i, 400 + 0 * i]); far = np.array([X[n], 400]); p = home * (1 - e) + far * e; p = p * (1 - b) + (np.array([X["master"] - 84 + 56 * i, 330 - 46 * i])) * b; p[1] -= 90 * math.sin(math.pi * (e if b == 0 else b)) * (0 if b >= 1 else 1)
                if e > 0: x, y = p; g.rectangle((x - 62, y - 40, x + 62, y + 40), fill=(255, 255, 255), outline=K.COLOUR[n], width=8); [g.line((x - 40, y - 12 + 18 * j, x + (10 if b >= 1 else 36), y - 12 + 18 * j), fill=(206, 206, 212), width=6) for j in range(2)]; K.tick(g, x + 8, y + 6, K.COLOUR["master"], .8, 15) if b >= 1 and t > T["back"] + .7 + .12 * i else None
        if t > w(14, "me", "我也") - .05 and t < L[14]["end"] + .22: self.cross(g, 236, 850, .9)
        for l in L:
            if l["who"] == "owner" or not (T["sent"] - .2 < l["start"] < T["loop"]) or not l["start"] - .1 < t < l["end"] + .2: continue
            if any(o is not l and o["start"] > l["start"] and o["start"] - .1 < t and o["who"] != "owner" and o["start"] < T["loop"] for o in L): continue
            before = im.copy(); rows, wide = K.seats.shape(l["text"], 46, 1240); W = int(max(wide, K.seats.tag_wide(l["who"]))) + 76; x0 = min(max(X[l["who"]] - W // 2, 40), 1880 - W); y0 = 814; g.polygon([(X[l["who"]], 746), (X[l["who"]] - 26, y0 + 4), (X[l["who"]] + 26, y0 + 4)], fill=K.COLOUR[l["who"]]); g.rounded_rectangle((x0, y0, x0 + W, y0 + 56 + 58 * len(rows)), 22, fill=(255, 255, 255), outline=K.COLOUR[l["who"]], width=6); K.seats.tag(g, x0 + 28, y0, l["who"])
            for j, r in enumerate(K.typed(rows, l, t)): g.text((x0 + 38, y0 + 62 + 58 * j), r, font=K.F(46), fill=K.INK, anchor="lm")
            K.fade(im, before, smooth((t - l["start"] + .1) / .16) * smooth((l["end"] + .2 - t) / .16))
        return im
    def cross(self, g, x, y, z=1.): r = 34 * z; g.ellipse((x - r, y - r, x + r, y + r), fill=RED, outline=(255, 255, 255), width=5); h = 14 * z; [g.line((x - h, y - h * s, x + h, y + h * s), fill=(255, 255, 255), width=9) for s in (-1, 1)]
    def moving(self, t):
        s = self.small; f = lambda v: (-20 + 34 * math.sin(v), -58 + 14 * math.sin(v * 2), -75 + 16 * math.cos(v), 0, 40, 0); at = lambda v: (self.A.links(f(v))["J6"] @ np.array([640., 0, 191, 1]))[:3]; self.arm.put(s, f(t * 1.9), line=1.4); s.look((230, 0, 290), (1, -.9, .5), high=760); im = Image.fromarray(s.shot()); g = ImageDraw.Draw(im); g.line([tuple(s.where(at(v))) for v in np.linspace(0, 2 * math.pi, 60)], fill=K.COLOUR["software"], width=6); return im
    def card(self, im, at, maker, marks, words=(Z("tested", "已测试"), Z("signed off", "已签字"))):
        """A part's slip on the ring: two boxes, and what stands in them."""
        x, y = at; w, h = 330, 172; g = ImageDraw.Draw(im); g.rectangle((x - w / 2 + 9, y - h / 2 + 9, x + w / 2 + 9, y + h / 2 + 9), fill=(214, 214, 218)); g.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=(255, 255, 255), outline=K.COLOUR[maker], width=10)
        for j, n in enumerate(words):
            yy = y - 38 + 74 * j; g.rectangle((x - 136, yy - 22, x - 92, yy + 22), outline=K.INK, width=5); g.text((x - 74, yy), n, font=K.F(38), fill=K.INK, anchor="lm"); m = marks[j]
            if m == "x": [g.line((x - 134, yy - 20 * s, x - 94, yy + 20 * s), fill=RED, width=10) for s in (-1, 1)]
            elif m: K.tick(g, x - 130, yy - 2, K.COLOUR[m], .85, 16)
    def loop(self, t, L, T):
        """Nothing goes through because somebody says so: a test, another one's name, then the gate. What fails goes round again."""
        im = K.paper(); g = ImageDraw.Draw(im); w = lambda i, *x, **k: said(L, i, *x, **k); cx, cy, r = 960, 500, 285; P = lambda a: np.array([cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))]); g.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(150, 150, 158), width=14); K.label(g, (cx, cy), "a part", 64, K.INK, "mm") if False else None
        says, test, sign, go1 = w(15, "says", "say", "没问题"), w(15, "test", "先测"), w(15, "signs", "sign", "换个人"), L[15]["end"] + .35; fail, gate, fix = w(16, "pass", "没过"), w(17, "gate", "放行"), w(17, "fix", "要改"); ok2 = L[17]["end"] + .55
        opened = max(go(t, go1, go1 + .3) * (1 - go(t, go1 + 1.15, go1 + 1.45)), go(t, ok2, ok2 + .3)); c = GRN if opened > .5 else RED
        for s in (-1, 1): X = cx + s * 92; g.line((X, cy - r - 120, X, cy - r + 50), fill=c, width=18); a = math.radians(90 - 78 * opened); g.line((X, cy - r - 46, X - s * 88 * math.sin(a), cy - r - 46 - 88 * math.cos(a)), fill=c, width=15)
        for who, a, n, on in (("software", 180, Z("a test", "测试"), min(abs(t - test), abs(t - fail), abs(t - ok2 + 1.0)) < .5), ("master", 222, Z("somebody else", "换个人"), min(abs(t - sign), abs(t - ok2 + .6)) < .5)): p = P(a) + np.array([-330, 0]) if a == 180 else P(a) + np.array([-330, -76]); z = 190 if on else 160; im.alpha_composite(K.seats.sprite(who, z, False), (int(p[0] - z / 2), int(p[1] - z / 2 - 20))); g = ImageDraw.Draw(im); K.label(g, (p[0], p[1] + 92), n, 40, K.INK if on else K.GREY, "mm")
        if t > fix - .3: self.wrench(g, P(20) + np.array([150 + 90, 0]), 12 * math.sin((t - fix) * 20) if 0 < t - fix < .6 else 0)
        k1 = np.interp(t, [L[15]["start"] - .2, says - .1, says + .5, test - .1, test + .25, sign - .1, sign + .25, go1], [-122, -106, -106, 180, 180, 222, 222, 256]); k1 = k1 if k1 < -100 or t < says + .5 else k1; marks = ("software" if t > test else None, "master" if t > sign else None)
        if t < go1 + 1.: p = P(k1); p = p - [0, 420 * smooth((t - go1 - .3) / .55)] if t > go1 + .15 else p; p = p * (1 - go(t, go1, go1 + .25)) + np.array([cx, p[1]]) * go(t, go1, go1 + .25); self.card(im, p, "owner", marks) if p[1] > -100 else None
        if says - .5 < t < says + .55: p = P(k1); g = ImageDraw.Draw(im); g.rounded_rectangle((1076, p[1] - 40, 1320, p[1] + 40), 20, fill=(255, 255, 255), outline=K.COLOUR["owner"], width=5); g.text((1198, p[1] + 1), Z("It's fine!", "没问题！"), font=K.F(44), fill=K.INK, anchor="mm")
        t2 = L[16]["start"] - .35
        if t > t2:
            k2 = np.interp(t, [t2, fail - .1, fail + .35, gate - .05, gate + .45, fix - .05, fix + .35, ok2 - 1.05, ok2 - .8, ok2 - .65, ok2 - .4, ok2], [70, 180, 180, 254, 254, 380, 380, 540, 540, 582, 582, 616]); again = t > fix + .3; m2 = (("software" if t > ok2 - 1. else None) if again else "x" if t > fail else None, "master" if t > ok2 - .6 else None); p = P(k2); v = go(t, ok2 + .05, ok2 + .3); p = p * (1 - v) + np.array([cx, p[1]]) * v; p = p - [0, 460 * smooth((t - ok2 - .3) / .55)]; self.card(im, p, "mechanical", m2) if p[1] > -100 else None
        k = go(t, w(17, "how", "流程") - .35, w(17, "how", "流程"))
        if k > 0:
            x0, y0 = int(1500 + 440 * (1 - k)), 110; g = ImageDraw.Draw(im); g.rectangle((x0 + 10, y0 + 10, x0 + 390, y0 + 330), fill=(214, 214, 218)); g.rectangle((x0, y0, x0 + 380, y0 + 320), fill=(255, 255, 255), outline=K.INK, width=6); g.text((x0 + 30, y0 + 48), Z("how we work", "流程"), font=K.F(44), fill=K.INK, anchor="lm"); [g.line((x0 + 34, y0 + 108 + 44 * j, x0 + 340 - 60 * (j % 2), y0 + 108 + 44 * j), fill=(206, 206, 212), width=10) for j in range(3)]; n = go(t, w(17, "how", "流程") + .25, w(17, "how", "流程") + .7)
            if n > 0: g.rounded_rectangle((x0 + 26, y0 + 240, x0 + 26 + 328 * n, y0 + 300), 12, fill=(222, 240, 226)); g.text((x0 + 42, y0 + 270), Z("+ one more step", "+ 新加一条"), font=K.F(38), fill=GRN, anchor="lm") if n > .9 else None
        return im
    def wrench(self, g, p, a):
        u = np.array([math.cos(math.radians(a - 50)), math.sin(math.radians(a - 50))]); n = np.array([-u[1], u[0]]); q = lambda s, k: tuple(np.array(p) + u * s + n * k); g.line((*q(-70, 0), *q(50, 0)), fill=(96, 100, 112), width=30); g.ellipse((*(np.array(q(-76, 0)) - 24), *(np.array(q(-76, 0)) + 24)), fill=(96, 100, 112)); c = np.array(q(72, 0)); g.ellipse((*(c - 44), *(c + 44)), fill=(96, 100, 112)); g.polygon([q(70, -17), q(130, -22), q(130, 22), q(70, 17)], fill=(255, 255, 255)); K.label(g, (p[0], p[1] + 106), Z("fix it", "改东西"), 40, K.INK, "mm")
    def slap(self, t, L, T):
        """Making's slip: a bracket on it. The picture goes in, and the lines become a solid block."""
        u = t - T["slap"]; im = self.loop(t, L, T) if u < .55 else K.paper(); im = Image.blend(im, K.paper(), go(u, .12, .5)) if .12 < u < .55 else im; z = smooth((u - 1.2) / .9); k = smooth((u + .2) / .2); W = 1060; s = (1 + .35 * (1 - k)) * (1 + 2.4 * z); c = Image.new("RGBA", (W, 760), (255, 255, 255, 255)); g = ImageDraw.Draw(c); c.paste(self.plan.resize((930, 620), Image.LANCZOS), (65, 90)); g.rectangle((0, 0, W - 1, 759), outline=K.COLOUR["making"], width=15); g.text((56, 62), Z("wrist bracket", "腕部支架"), font=K.F(42), fill=K.GREY, anchor="lm"); a, b = self.first
        if z < 1 and k > 0:
            q = c.resize((int(W * s), int(760 * s)), Image.LANCZOS) if s < 1.9 else c.crop((int(W / 2 - 960 / s), int(400 - 540 / s), int(W / 2 + 960 / s), int(400 + 540 / s))).resize((1920, 1080), Image.LANCZOS)
            if s >= 1.9: im = q.convert("RGBA")
            else: q = q.rotate(-3 * (1 - z), Image.BICUBIC, expand=True); x, y = 960 - q.width // 2, 480 - q.height // 2 + int(60 * z); im.alpha_composite(q.crop((max(0, -x), max(0, -y), min(q.width, 1920 - x), min(q.height, 1080 - y))), (max(0, x), max(0, y)))
        v = smooth((u - 1.95) / .5)
        if v > 0: im = Image.blend(im.convert("RGB"), b, v)
        v = smooth((u - 2.6) / .7)
        if v > 0: im = Image.blend(im.convert("RGB"), a, v)
        return im.convert("RGBA")
