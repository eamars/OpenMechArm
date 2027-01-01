"""The control board's own copper, out of its KiCad file: every track, and the way a signal takes from pad to pad along them."""
import math, re, pickle, numpy as np, draw as d; from scipy.spatial import cKDTree; from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import dijkstra
T = (d.REPO / "Hardware/boards/control/control.kicad_pcb").read_text(encoding="utf-8")
SEG = [(np.array([float(a), float(b)]), np.array([float(c), float(e)]), float(w), l, n) for a, b, c, e, w, l, n in re.findall(r'\(segment\s+\(start (\S+) (\S+)\)\s+\(end (\S+) (\S+)\)\s+\(width (\S+)\)\s+\(layer "([^"]+)"\)\s+\(net "([^"]*)"\)', T)]
PAD = {}
for f in re.split(r"\n\t\(footprint ", T)[1:]:
    r = re.search(r'"Reference" "([^"]+)"', f).group(1); x, y, *a = map(float, re.search(r"\n\t\t\(at ([^)]*)\)", f).group(1).split()); a = math.radians(a[0] if a else 0)
    for q in re.split(r"\n\t\t\(pad ", f)[1:]:
        m, n = re.search(r"\(at (\S+) ([^ )]+)", q), re.search(r'\(net "([^"]+)"\)', q)
        if n: u, v = float(m.group(1)), float(m.group(2)); PAD.setdefault((r, n.group(1)), []).append(np.array([x + u * math.cos(a) + v * math.sin(a), y - u * math.sin(a) + v * math.cos(a)]))
def parts(net): return sorted({r for r, n in PAD if n == net})
def along(net, a, b):
    """The way on this net from one part to another, as points in the board's own mm."""
    P = np.concatenate([np.linspace(p, q, max(2, int(np.linalg.norm(q - p) / .15) + 1)) for p, q, w, l, n in SEG if n == net] + [np.array(v) for (r, n), v in PAD.items() if n == net]); t = cKDTree(P); E = t.query_pairs(.9, output_type="ndarray"); D = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); G = csr_matrix((D ** 2 + 1e-6, (E[:, 0], E[:, 1])), shape=(len(P),) * 2); best = None
    for s in PAD[a, net]:
        for e in PAD[b, net]:
            i, j = t.query(s)[1], t.query(e)[1]; c, pre = dijkstra(G, directed=False, indices=i, return_predecessors=True)
            if np.isfinite(c[j]) and (best is None or c[j] < best[0]):
                w = [j]
                while w[-1] != i: w.append(pre[w[-1]])
                best = c[j], P[w[::-1]]
    if best is None: raise SystemExit(f"{net}: no copper from {a} to {b}")
    return best[1]
if __name__ == "__main__":
    print(len(SEG), "tracks"); [print(n, parts(n)) for n in ("/A_SEND", "/A_OUT", "/CAN_A_H", "/W_A", "/SWING", "/HOLD", "/WATCH_NO", "/A_HEARD", "/FROM_JETSON", "/JETSON_SENDS", "/SENDS_RAW")]
    for n, a, b in (("/A_SEND", "U2", "U4"), ("/A_OUT", "U4", "U7"), ("/CAN_A_H", "U7", "J6"), ("/WATCH_NO", "U10", "U4")): w = along(n, a, b); print(n, a, b, w[0].round(1), w[-1].round(1), f"{np.linalg.norm(np.diff(w, axis=0), axis=1).sum():.1f} mm, longest step {np.linalg.norm(np.diff(w, axis=0), axis=1).max():.2f}")
