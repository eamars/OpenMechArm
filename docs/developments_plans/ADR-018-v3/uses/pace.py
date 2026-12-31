"""Can this arm follow whole movements that people have led another arm through, and at their pace? What requirement R9 is verified with on the design (docs/requirements.md).

    python docs/developments_plans/ADR-018-v3/uses/pace.py             some seconds
    python docs/developments_plans/ADR-018-v3/uses/pace.py speeds      and what faster joints would bring

The movements are demonstrations of BridgeData V2, a public set for training: a small arm among cups and toy kitchens, the pose of its hand five times a second. 500 of its 53,192 are fetched once, drawn at random,
without their pictures (Hugging Face, IPEC-COMMUNITY/bridge_orig_lerobot, 4 MB), into out/uses. Reading them takes pyarrow, which nothing else here needs:
    uv pip install --python .venv/Scripts/python.exe --target out/uses/pkgs --no-deps pyarrow

Our base stands 50 mm further from the work than theirs did. A movement is followed if every picture of it has a posture inside all joint limits in which nothing touches (area.py says what is looked at), and none of them
lies a jump away from the one before. Its pace is right if no joint has to go faster than arm/arm.toml allows. Between two pictures the hand may have been faster than this sees.
"""
import sys
import tomllib
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import area  # noqa: E402
import kinematics  # noqa: E402
import numpy as np  # noqa: E402

KEPT = area.REPO / "out" / "uses"
URL = "https://huggingface.co/datasets/IPEC-COMMUNITY/bridge_orig_lerobot/resolve/main/data/chunk-{:03d}/episode_{:06d}.parquet"
OF, FETCHED, TRIED = 53192, 500, 300
PICTURES = 5                        # a second
BACK = 50.0                         # mm that our base stands further from the work
JUMP = 45.0                         # degrees from one picture to the next: more is another posture, not a movement
SHARE = 90                          # of a hundred movements: what R9 asks to be followed at their pace
FASTER = {"J5 at 120": {4: 120}, "J1, J2 and J3 at 80, J5 at 120": {0: 80, 1: 80, 2: 80, 4: 120}, "all at 120, as the joints are rated": dict.fromkeys(range(6), 120)}


def fetched():
    """episode, x, y, z in mm in their robot's frame, and roll, pitch, yaw: a row for each picture."""
    whole = KEPT / "bridge.npz"
    if whole.exists():
        return np.load(whole)["q"]
    sys.path.append(str(KEPT / "pkgs"))
    import pyarrow.parquet as pq
    parts = KEPT / "bridge"
    parts.mkdir(parents=True, exist_ok=True)

    def get(e):
        to = parts / f"{e}.parquet"
        if not to.exists():
            to.write_bytes(urllib.request.urlopen(urllib.request.Request(URL.format(e // 1000, e), headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read())
        s = np.array(pq.read_table(to)["observation.state"].to_pylist(), float)
        return np.column_stack([np.full(len(s), e), s[:, :3] * 1000, s[:, 3:6]])
    print(f"fetching {FETCHED} movements, once", flush=True)
    with ThreadPoolExecutor(8) as pool:
        q = np.vstack(list(pool.map(get, np.sort(np.random.default_rng(11).choice(OF, FETCHED, replace=False)))))
    np.savez_compressed(whole, q=q)
    return q


def turned(a):
    """Roll, pitch and yaw as matrices, a hand's fingers along its third column."""
    (cx, cy, cz), (sx, sy, sz) = np.cos(a).T, np.sin(a).T
    r = np.array([[cy * cz, sx * sy * cz - cx * sz, cx * sy * cz + sx * sz], [cy * sz, sx * sy * sz + cx * cz, cx * sy * sz - sx * cz], [-sy, sx * cy, cx * cy]]).transpose(2, 0, 1)
    return r * [1.0, 1.0, -1.0]


def movements():
    q = fetched()
    names, count = np.unique(q[:, 0], return_counts=True)
    return [(s[:, 1:4], turned(s[:, 4:7])) for e in np.random.default_rng(2).permutation(names[count >= PICTURES])[:TRIED] for s in [q[q[:, 0] == e]]]


def follows(job):
    """For each movement the fastest that each joint has to go, degrees a second, on the way that asks least of `speeds`; NaN if there is none."""
    ways, speeds = job
    k = area.kit(1.0)
    low, high = k["limits"].T
    out = []
    for places, hands in ways:
        level, best = max(-min(places[:, 2].min(), 0.0), 0.001), None
        for flip in (1, -1):                            # the gripper may as well be turned by half a turn
            stands = []
            for p, r in zip(places, hands):
                z, y = r[:, 2], flip * r[:, 1]
                stands.append([a for a in (np.degrees(x) for x in k["arm"].ik(kinematics.pose(np.cross(y, z), z, p + [BACK, 0, 0]))) if (a >= low - 1e-6).all() and (a <= high + 1e-6).all()])
                if not stands[-1]:
                    break
            for first in stands[0] if stands[-1] else []:
                at, fast, goes = first, np.zeros(6), not area.touches(np.radians(first), level)
                for there in stands[1:]:
                    if not goes:
                        break
                    far = [np.abs(a - at) for a in there]
                    i = int(np.argmin([f.max() for f in far]))
                    goes, fast, at = far[i].max() <= JUMP and not area.touches(np.radians(there[i]), level), np.maximum(fast, far[i] * PICTURES), there[i]
                if goes and (best is None or (fast / speeds).max() < (best / speeds).max()):
                    best = fast
        out.append(np.full(6, np.nan) if best is None else best)
    return np.array(out)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    from workers import side_by_side
    ways, speeds = movements(), np.array([j["speed_limit"] for j in tomllib.loads((area.REPO / "arm" / "arm.toml").read_text(encoding="utf-8"))["joint"]])
    hand = np.percentile([np.linalg.norm(np.diff(p, axis=0), axis=1).max() * PICTURES for p, _ in ways], (50, 90))
    print(f"{len(ways)} movements; the hand's fastest, mm/s: {hand[0]:.0f} in the middle one, {hand[1]:.0f} or less in nine of ten")
    met = None
    with side_by_side(8) as pool:
        for name, other in {"as arm/arm.toml has it, " + ", ".join(f"{s:.0f}" for s in speeds) + " deg/s": {}, **(FASTER if "speeds" in sys.argv else {})}.items():
            may = np.array([other.get(j, s) for j, s in enumerate(speeds)], float)
            need = np.concatenate(list(pool.map(follows, [([ways[i] for i in part], may) for part in np.array_split(np.arange(len(ways)), 16)])))
            need = need[~np.isnan(need[:, 0])] / may
            share = lambda pace: 100 * (need.max(1) * pace <= 1).sum() / len(ways)
            print(f"{name}: followed {100 * len(need) / len(ways):.0f} %; at full pace {share(1):.0f} %, at three quarters {share(0.75):.0f} %, at half {share(0.5):.0f} %. Too slow first: "
                  + (", ".join(f"J{j + 1} {100 * n / len(ways):.0f} %" for j in range(6) if (n := ((need.argmax(1) == j) & (need.max(1) > 1)).sum())) or "none"), flush=True)
            met = share(1) >= SHARE if met is None else met
    print(f"R9 asks for {SHARE} % at full pace: {'met' if met else 'not met'}")


if __name__ == "__main__":
    main()
