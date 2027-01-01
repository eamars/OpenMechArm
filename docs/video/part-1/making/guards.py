"""102 places on the arm, one for each guard: points on its skin, fixed once, each on the link that carries it."""
import numpy as np; from vtk.util.numpy_support import vtk_to_numpy
SIGNS = (["hand"] * 34 + ["flame"] * 24 + ["eye"] * 26 + [None] * 18)
def places(arm, n=102):
    rng = np.random.default_rng(11); P, O, W = [], [], []
    for name, m, c, on, kind in arm.things:
        if kind != "skin": continue
        p = vtk_to_numpy(m[0].GetPoints().GetData()); c = vtk_to_numpy(m[0].GetPolys().GetData()).reshape(-1, 4)[:, 1:]; a, b, e = p[c[:, 0]], p[c[:, 1]], p[c[:, 2]]; w = np.linalg.norm(np.cross(b - a, e - a), axis=1); k = rng.choice(len(c), 260, p=w / w.sum()); u, v = rng.random((2, 260, 1)); f = u + v > 1; u, v = np.where(f, 1 - u, u), np.where(f, 1 - v, v); P.append(a[k] + u * (b[k] - a[k]) + v * (e[k] - a[k])); O += [on] * 260; W += [w.sum()] * 260
    P = np.concatenate(P); O = np.array(O); W = np.array(W); take = [int(rng.choice(len(P), p=W / W.sum()))]; d = np.linalg.norm(P - P[take[0]], axis=1)
    while len(take) < n: i = int((d * (.6 + .4 * rng.random(len(d)))).argmax()); take.append(i); d = np.minimum(d, np.linalg.norm(P - P[i], axis=1))
    return [(O[i], P[i]) for i in take]
def chip(g, p, r, lit=(70, 220, 120), edge=(30, 30, 34)):
    if r < 1: return
    x, y = p; [g.line((x + s * r * 1.35, y + k * r * .5, x + s * r, y + k * r * .5), fill=(150, 150, 156), width=max(int(r / 5), 1)) for s in (-1, 1) for k in (-1, 0, 1)]; g.rounded_rectangle((x - r, y - r, x + r, y + r), max(int(r / 5), 2), fill=(44, 46, 52), outline=edge, width=max(int(r / 9), 1)); q = r * .42; g.ellipse((x - q, y - q, x + q, y + q), fill=lit)
