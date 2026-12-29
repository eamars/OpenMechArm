"""Puts the pictures Fusion drew together to films, and holds them against the simulator's.

    python film/compose.py films <folder>             one film for each view, with its name
    python film/compose.py together <film.mp4>        all views in one film: the one from outside, and each camera's as a small picture in it. --title= and
                                                      --note= write a line and a smaller one over it
    python film/compose.py check [view]               whether every view shows the arm where the simulator has it
    python film/compose.py beside <file.png> [t]      each camera's picture out of Fusion beside the simulator's own, at t seconds of the job
    --scene=<folder>                                  another scene than out/software/film/scene

The check lets the simulator look from the same place, with its own camera, and lays outlines of what is the same solid there and here over the lines
that Fusion draws along every edge: the milled parts, the scale, the shells' block, without what moves along with the camera. Five moments, at each of
which the arm is on its way. Of the simulator's poses from half a second before to half a second after, the one of this very moment has to fit best; and
it has to fit best where it lies and as large as it is, not a few pixels beside it or a hundredth larger. A moment at which every pose fits nearly as
well says nothing and is passed over; a view needs three that say something. Where only a straight edge is seen, it can be slid along itself: such a moment
tells the time and how far the edge is off across itself, not its size.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_dilation, black_tophat, gaussian_filter, map_coordinates

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "film")]

import scene  # noqa: E402
from scene import OUTSIDE, drawn_film, trickler  # noqa: E402

SCENE = REPO / "out" / "software" / "film" / "scene"

AROUND = (-12, -6, -3, -2, -1, 0, 1, 2, 3, 6, 12)       # pictures before and after that are tried
SHIFTS = np.arange(-4, 4.1, 0.5)                        # pixels to each side that are tried
SIZES = (0.97, 0.98, 0.99, 1.01, 1.02, 1.03)            # and other sizes
OFF = 1                         # what the best may be off, in pictures and in pixels
SAME = 0.03                     # two fits that differ by less say the same: a long straight edge may be shifted along itself and still fits
ON_THE_WAY = 1.0                # degrees that a joint turns in the three pictures before such a moment, and again in the three after it
MOST, UPRIGHT = 800, 640        # pixels that a small picture in the film is wide, in a row at the foot and one over the other at the right
ENOUGH = 100                    # points an outline must have to say anything


class Simulator:
    """The same job as the simulator has it, seen from the same places."""

    def __init__(self, outlines):
        self.told = json.loads((SCENE / "scene.json").read_text(encoding="utf-8"))
        rows = np.load(self.told["motion"])
        t = rows["t_s"]
        self.columns = {k: rows[k] for k in rows.files if rows[k].ndim and len(rows[k]) == len(t) and k != "powder_mm"}
        self.at = [int(np.abs(t - f["t"]).argmin()) for f in self.told["frames"]]
        self.angles = np.column_stack([rows[f"J{j}_deg"] for j in range(1, 7)])[self.at]
        self.stage = drawn_film.Stage([drawn_film.Motion(self.told["motion"])], (1920, 1080))
        self.m, self.d = self.stage.m, self.stage.d
        for g in range(self.m.ngeom):
            if self.m.geom(g).name.startswith(("skin", "fixed camera", "front camera")):       # there only when it is ready, as in Fusion
                self.m.geom_rgba[g, 3] = float(scene.ready.ready(self.m.geom(g).name)[0] and not self.told["bare"])
            elif self.m.geom(g).name.startswith("forearm board"):       # Fusion's scene has it (film/scene.py)
                self.m.geom_rgba[g, 3] = 1.0
        self.renderers, self.outlines_only = {}, outlines
        if outlines:
            self.m.vis.quality.offsamples = 0
        same = scene.meshes.parts()
        self.same = [g for g in range(self.m.ngeom) if (n := self.m.geom(g).name) in same or n == "scale" or n.startswith(("shell tray", "skin"))]
        self.bench = self.m.geom("bench").id

    def body(self, view):
        return 0 if view == OUTSIDE else self.m.body(scene.STRAND[view][0]).id if view in scene.STRAND else int(self.m.cam(view).bodyid[0])

    def camera(self, view, k):
        """One of the arm's own, or from where the picture was taken."""
        if view != OUTSIDE and view not in scene.STRAND:
            return view
        eye, target, _ = map(np.array, self.told["frames"][k]["eyes"][view])
        way = target - eye
        far = np.linalg.norm(way)
        self.m.vis.global_.fovy = np.degrees(self.told["views"][view]["angle"])
        return drawn_film.camera(target, far, np.degrees(np.arctan2(way[1], way[0])), np.degrees(np.arcsin(way[2] / far)))

    def seen(self, view, k):
        """The simulator's picture, or with `outlines` which shape is seen where."""
        size = self.told["views"][view]["size"]
        if tuple(size) not in self.renderers:
            r = self.renderers[tuple(size)] = mujoco.Renderer(self.m, size[1], size[0], max_geom=20000)
            if self.outlines_only:
                r.enable_segmentation_rendering()
        r = self.renderers[tuple(size)]
        trickler.place(self.m, self.d, {n: v[self.at[k]] for n, v in self.columns.items()})
        mujoco.mj_comPos(self.m, self.d)
        mujoco.mj_camlight(self.m, self.d)
        r.update_scene(self.d, self.camera(view, k))
        if not self.outlines_only:
            for at in self.told["frames"][k]["powder"]:
                g = r.scene.geoms[r.scene.ngeom]
                mujoco.mjv_initGeom(g, mujoco.mjtGeom.mjGEOM_SPHERE, np.full(3, self.told["kernel"] / 2000), np.array(at) / 1000, np.eye(3).ravel(), np.array([.1, .1, .11, 1], np.float32))
                r.scene.ngeom += 1
        return r.render().copy()

    def outline(self, view, k):
        """Where a shape ends that is the same here and there, and does not move along with this camera: the points' rows and columns. Only against
        another such shape, the bench or the empty background: where the gripper's boxes cover it, it ends elsewhere than in Fusion."""
        ids = self.seen(view, k)
        names = [g for g in self.same if self.m.body_weldid[self.m.geom_bodyid[g]] != self.m.body_weldid[self.body(view)]]
        shape = np.isin(ids[..., 0], names) & (ids[..., 1] == mujoco.mjtObj.mjOBJ_GEOM)
        other = ~(shape | (ids[..., 0] < 0) | (ids[..., 0] == self.bench) & (ids[..., 1] == mujoco.mjtObj.mjOBJ_GEOM))
        clear = ~binary_dilation(other, iterations=2)
        across = np.nonzero((shape[:, 1:] != shape[:, :-1]) & clear[:, 1:] & clear[:, :-1])
        down = np.nonzero((shape[1:] != shape[:-1]) & clear[1:] & clear[:-1])
        return np.r_[across[0], down[0] + 0.5], np.r_[across[1] + 0.5, down[1]]         # an edge lies between two pixels


def picture(told, view, k):
    return SCENE / "pictures" / told["views"][view]["folder"] / f"{k:04d}.png"


def slides(places):
    """If the outline fits as well anywhere along one line, it is a straight edge: how far it is off across that line. Otherwise None."""
    good = np.array([w for w, f in places.items() if f >= 0.9 * max(places.values())])
    middle = good.mean(axis=0)
    _, long, ways = np.linalg.svd(good - middle, full_matrices=False)
    if len(good) < 5 or long[0] < 3 * long[1] or np.ptp((good - middle) @ ways[0]) < 3:
        return None
    return ways[1] * (ways[1] @ middle)


def check(only=None):
    s = Simulator(outlines=True)
    n, bad = len(s.told["frames"]), 0
    turned = [min(np.abs(s.angles[k] - s.angles[max(0, k - 3)]).max(), np.abs(s.angles[min(n - 1, k + 3)] - s.angles[k]).max()) for k in range(n)]
    for view in [only] if only else s.told["views"]:
        there = [k for k in range(n) if turned[k] > ON_THE_WAY and picture(s.told, view, k).exists()]
        judged, worst = 0, []
        spread = dict.fromkeys(there[i] for many in (9, 33) for i in np.linspace(0, len(there) - 1, many).round().astype(int)) if there else ()
        for tried, k in enumerate(spread):
            if judged == 5 or judged >= 3 and tried >= 9:           # the arm passes some cameras only now and then: there it takes more moments
                break
            own = s.outline(view, k)
            if len(own[0]) < ENOUGH:
                continue
            grey = np.asarray(Image.open(picture(s.told, view, k)).convert("L"), float)
            lines = gaussian_filter(np.minimum(black_tophat(grey, size=(7, 7)), 120), 0.7)         # thin and darker than both sides, however dark these are
            middle = np.array([[lines.shape[0] - 1], [lines.shape[1] - 1]]) / 2

            def fit(points, x=0.0, y=0.0, size=1.0):
                return float(map_coordinates(lines, (np.array(points) - middle) * size + middle + [[y], [x]], order=1).mean())

            def best(points, size=1.0):
                return max(fit(points, x, y, size) for x in (-0.5, 0, 0.5) for y in (-0.5, 0, 0.5))
            fits = {i: best(p) for i in (k + a for a in AROUND) if 0 <= i < n and len((p := s.outline(view, i))[0]) >= ENOUGH}
            if min(fits.values()) > 0.8 * fits[k]:
                worst.append(f"{k}: says nothing, {fits[k]:.0f} against {min(fits.values()):.0f} at the worst moment")
                continue
            judged += 1
            places = {(x, y): fit(own, x, y) for x in SHIFTS for y in SHIFTS}
            sizes = {z: best(own, size=z) for z in SIZES}
            when = min((i for i in fits if fits[i] >= (1 - SAME) * max(fits.values())), key=lambda i: abs(i - k))
            where = min((w for w in places if places[w] >= (1 - SAME) * max(places.values())), key=lambda w: max(map(abs, w)))
            larger = max(sizes, key=sizes.get)
            across = slides(places)
            where = where if across is None else across
            wrong = abs(when - k) > OFF or max(map(abs, where)) > OFF or across is None and sizes[larger] >= fits[k]
            bad += wrong
            worst.append(f"{'FAIL ' if wrong else ''}{k}: {when - k:+d} pictures, {where[0]:+.1f} {where[1]:+.1f} pixels, {fits[k]:.0f} against {min(fits.values()):.0f} at the worst moment and {sizes[larger]:.0f} at size {larger}"
                         + ("" if across is None else ". Only a straight edge is seen: a shift along it, or another size, would not show here"))
        bad += judged < 3
        print(f"{view}: {judged} moments judged{'' if judged >= 3 else ', FAIL: too few to tell'}\n    " + "\n    ".join(worst), flush=True)
    print(f"Verdict: {'FAIL' if bad else 'pass'}")
    return 1 if bad else 0


def beside(out, t=None):
    s = Simulator(outlines=False)
    views = [v for v in s.told["views"] if v != OUTSIDE]
    there = [k for k in range(len(s.told["frames"])) if all(picture(s.told, v, k).exists() for v in views)]
    k = min(there, key=lambda k: abs(s.told["frames"][k]["t"] - float(t))) if t else there[len(there) // 2]
    wide, high, line = 800, 500, 34
    sheet = Image.new("RGB", (2 * wide + 10, len(views) * (high + line)), "white")
    pen, font = ImageDraw.Draw(sheet), ImageFont.load_default(size=22)
    for i, v in enumerate(views):
        y = i * (high + line)
        for x, words, im in ((0, f"{v}: Fusion", Image.open(picture(s.told, v, k)).convert("RGB")), (wide + 10, f"{v}: simulator", Image.fromarray(s.seen(v, k)))):
            pen.text((x + 6, y + 4), words, fill="black", font=font)
            sheet.paste(im.resize((wide, high), Image.LANCZOS), (x, y + line))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"{out}: picture {k}, {s.told['frames'][k]['t']:.2f} s of the job")
    return 0


def encoded(told, inputs, more, out):
    """One film out of the pictures of these views, each a stream of its own for ffmpeg."""
    import imageio_ffmpeg
    short = {v: n for v in inputs if (n := sum(not picture(told, v, k).exists() for k in range(len(told["frames"]))))}
    if short:
        raise SystemExit("pictures are missing, go on in Fusion first: " + ", ".join(f"{v} {n}" for v, n in short.items()))
    out.parent.mkdir(parents=True, exist_ok=True)
    read = [w for v in inputs for w in ("-framerate", str(told["fps"]), "-i", str(picture(told, v, 0).parent / "%04d.png"))]
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", *read, *more, "-frames:v", str(len(told["frames"])),
                    "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-movflags", "+faststart", str(out)], check=True)
    print(f"{out}: {len(told['frames']) / told['fps']:.1f} s, {out.stat().st_size / 1e6:.1f} MB", flush=True)


def smaller(film):
    """A film of more than 30 MB does not reach the owner's phone: a second one beside it does."""
    import imageio_ffmpeg
    if film.stat().st_size > 30e6:
        out = film.with_stem(film.stem + "-small")
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-i", str(film), "-vf", "scale=1920:-2", "-c:v", "libx264", "-crf", "23", "-preset", "slow", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", str(out)], check=True)
        print(f"{out}: {out.stat().st_size / 1e6:.1f} MB", flush=True)


def films(out):
    told = json.loads((SCENE / "scene.json").read_text(encoding="utf-8"))
    for v in told["views"]:
        encoded(told, [v], ["-vf", "format=yuv420p"], out / f"{told['views'][v]['folder']}.mp4")
    return 0


def small(sizes, wide=2560, high=1440, upright=False):
    """The size of each small picture in the large one, all as wide as each other and as high as its camera's own picture asks, and where each begins: in a row at its foot, or with upright one over the other at its right."""
    gap, many = 8, len(sizes)
    w = min((UPRIGHT if upright else MOST) * wide // 2560, (wide - gap * (many + 1)) // max(1, many)) // 2 * 2
    hs = [w * b // a // 2 * 2 for a, b in sizes]
    if upright:
        top = (high - sum(hs) - gap * (many - 1)) // 2
        return w, hs, [(wide - w - gap, top + sum(hs[:i]) + gap * i) for i in range(many)]
    return w, hs, [(x, high - h - gap) for h, x in zip(hs, [gap, wide - w - gap] if many == 2 else [(wide - many * (w + gap) + gap) // 2 + i * (w + gap) for i in range(many)])]


def together(out, title="", note=""):
    """The other views' pictures stand at the bottom of the one from outside, where there is nothing but bench: in a row or, if there are two, in the corners. One alone stands in the corner
    that its view names. A scene that says so has them one over the other at the right."""
    told = json.loads((SCENE / "scene.json").read_text(encoding="utf-8"))
    cameras = [v for v in told["views"] if v != OUTSIDE]
    wide, high, gap = 2560, 1440, 8
    w, hs, places = small([told["views"][v]["size"] for v in cameras], wide, high, told.get("upright", False))
    if len(cameras) == 1 and "corner" in told["views"][cameras[0]]:
        places = [(gap if told["views"][cameras[0]]["corner"] == "left" else wide - w - gap, places[0][1])]
    names = Image.new("RGBA", (wide, high))
    pen, font = ImageDraw.Draw(names), ImageFont.load_default(size=24)
    for (x, top), h, v in zip(places, hs, cameras):
        pen.rectangle((x - 2, top - 2, x + w + 1, top + h + 1), outline=(40, 40, 45, 255), width=2)
        box = pen.textbbox((x + 10, top + 6), v, font=font)
        pen.rectangle((x, top, box[2] + 10, box[3] + 7), fill=(40, 40, 45, 215))
        pen.text((x + 10, top + 6), v, font=font, fill="white")
    if title:
        from lock import INK, words
        clear = (255, 255, 255, 215)             # behind the words, where the arm is behind them
        words(pen, (48, 36), title, 52, INK, bold=True, back=clear)
        if note:
            words(pen, (48, 112), note, 36, (95, 95, 100), back=clear)
    sheet = SCENE / "names.png"
    names.save(sheet)
    n = len(cameras) + 1
    steps = [f"[0]scale={wide}:{high}:flags=lanczos[m0]"]
    for i, ((x, top), h) in enumerate(zip(places, hs), 1):
        steps += [f"[{i}]scale={w}:{h}:flags=lanczos[c{i}]", f"[m{i - 1}][c{i}]overlay={x}:{top}[m{i}]"]
    steps.append(f"[m{n - 1}][{n}]overlay=0:0,format=yuv420p[all]")
    encoded(told, [OUTSIDE, *cameras], ["-loop", "1", "-framerate", str(told["fps"]), "-i", str(sheet), "-filter_complex", ";".join(steps), "-map", "[all]"], out)
    smaller(out)
    return 0


def main() -> int:
    global SCENE
    sys.stdout.reconfigure(encoding="utf-8")
    words = [a for a in sys.argv[1:] if not a.startswith("--")]
    title, note = (next((a.partition("=")[2] for a in sys.argv[1:] if a.startswith(f"--{k}=")), "") for k in ("title", "note"))
    SCENE = next((Path(a.partition("=")[2]).resolve() for a in sys.argv[1:] if a.startswith("--scene=")), SCENE)
    what, more = (words[0], words[1:]) if words else ("", [])
    if what == "check":
        return check(*more[:1])
    if what == "together" and more:
        return together(Path(more[0]).resolve(), title, note)
    if what in ("films", "beside") and more:
        return {"films": films, "beside": beside}[what](Path(more[0]).resolve(), *more[1:2 if what == "beside" else 1])
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
