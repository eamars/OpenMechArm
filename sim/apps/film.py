"""Turns motions of the arm into one film, as the simulator draws them.

    python sim/apps/film.py <film.mp4> <motion> <motion> ...
    python sim/apps/film.py out/film/demo.mp4 "out/tool-change/take hotend" "out/tool-change/to the print" out/toolpath/3DBenchy@200

First the film to write, then the motions in the order in which they are shown. A motion is a path.npz, or the folder it lies in. @200 behind it
shows it 200 times faster than real time; without it, in real time.

    --from=20 --to=30       only this stretch, in seconds of the finished film: a quick look
    --size=960x540          smaller than 1920x1080

What it reads from a motion's file:
    t_s, J1_deg .. J6_deg                   the arm, from row to row; rows may be uneven in time
    tool, ring_deg                          what the arm holds (0 nothing, 1 hotend, 2 touch probe) and the lock ring, as sim/apps/tool_change.py writes
                                            them. A file without them is a print of toolpath/generate.py: the hotend is on, the ring is locked
    x_mm .. z_mm, nozzle_x .. nozzle_z,     the lines of plastic: each is drawn when the nozzle has laid it, and stays
    plastic_mm3, width_mm, thickness_mm
    scene                                   the program in sim/apps in whose room the motion plays; left out: tool_change. All motions of a film play in one. It has
                                            scene_xml(), and place(m, d, row), which puts everything where one row of the file has it. row = {column: its value}
    powder_mm, kernel_mm                    row x kernel x (x, y, z), and the kernels' diameter: drawn as balls, and where the last row leaves them they stay
    look_at_mm                              row x (x, y, z): what the close view looks at. Left out: the nozzle over a print, else the tool face
    caption                                 one line of text at the bottom
    view                                    "close": the close view alone, over the whole picture

Each motion has to begin where the one before ended, or nothing is written. Top left: the motion's folder, the time the job itself has taken so far, and how
many times faster than that it is shown. On the right, or on the left where it would hide the tool: a close view of the nozzle or the tool.
"""

from __future__ import annotations

import importlib
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "sim" / "apps"), str(REPO / "sim"), str(REPO / "arm"), str(REPO / "CAD")]
import tool_change  # noqa: E402
from workers import side_by_side  # noqa: E402

FPS = 30
JUMP = 0.01             # degrees a joint may differ between the end of one motion and the beginning of the next
BEND = 5.0              # degrees: lines of plastic that turn by less are drawn as one
PIECE = 2500            # lines of plastic in one mesh; only the one being laid is sent to the graphics card again
PLASTIC = (0.95, 0.42, 0.08)          # the one strong colour in the picture
AT_ONCE = 6             # processes
INK, PAPER = (25, 28, 32), (255, 255, 255)
POWDER = (0.10, 0.10, 0.11, 1.0)
NOT_IN_IT = (*tool_change.NOT_SHOWN, "power box", "emergency stop button", "hold-to-run button", "controller")       # mock-ups on the bench that play no part here
# how the parts look: the first line of which a word is in the part's name counts; every other part keeps the simulator's colour. Metal
# shines, the rest is matt
LOOKS = (
    (("skin, upper arm, frame", "skin, forearm, frame", "skin, wrist 1, seam"), (0.09, 0.09, 0.10), "matt"),
    (("skin",), (0.96, 0.96, 0.96), "matt"),
    (("cup", "lid", "funnel", "hopper"), (0.86, 0.89, 0.92), "matt"),              # see-through ones stay so, as much as CLEAR says
    (("shell tray, base",), (0.30, 0.33, 0.38, 0.35), "matt"),                     # a fourth number: how much of it is seen
    (("shell ",), (0.86, 0.66, 0.27, 0.22), "matt"),                               # brass that lets the powder show
    (("screw", "pin "), (0.06, 0.06, 0.065), "matt"),
    (("wire", "plug", "trunk", "clamp", "strap", "saddle", "cradle", "elbow bridge", "stop ring"), (0.13, 0.13, 0.14), "matt"),
    (("board", "converter", "motion sensor"), (0.10, 0.21, 0.17), "matt"),
    (("camera",), (0.30, 0.31, 0.33), "matt"),
    (("hot plate",), (0.17, 0.17, 0.19), "matt"),
    (("bench",), (0.76, 0.76, 0.75), "matt"),
    (("holder",), (0.52, 0.55, 0.60), "matt"),
    (("heater",), (0.36, 0.36, 0.38), "matt"),
    (("tip",), (0.75, 0.10, 0.12), "matt"),
    (("nozzle",), (0.80, 0.62, 0.25), "metal"),
    (("hotend, its plate", "touch probe, its plate", "earth lug", "stylus", "base plate", "base top", "base post", "shoulder bracket",
      "upper arm", "forearm", "wrist bracket", "tool flange"), (0.80, 0.81, 0.83), "metal"),
)
# where the pictures are taken from: a point it looks at, distance in mm, then MuJoCo's azimuth and elevation in degrees
# for each scene the whole view, and the close view's share of the picture's width and height. A scene that is not here gets the first one
VIEWS = {"tool_change": (((420.0, 230.0, 205.0), 960.0, 135.0, -18.0), (0.46, 0.60)),
         "trickler": (((-49.0, 132.0, 112.0), 1180.0, 250.0, -24.0), (0.36, 0.56))}
CLEAR = 0.22                                        # how much of a see-through part is seen, so that the powder in it is
PRINT_VIEW = (120.0, 240.0, -20.0)                  # looks at the print, as high as it has grown
TOOL_VIEW = (320.0, 180.0, -14.0)                   # looks at the tool face, from outside towards J1: its azimuth turns with the arm
POINT_VIEW = (230.0, -30.0)                         # distance and elevation for a point a file names; its side is in SIDES


class Motion:
    def __init__(self, text):
        name, at, speed = text.rpartition("@")
        self.speed = float(speed) if at else 1.0
        self.file = Path(name if at else text)
        self.file = self.file / "path.npz" if self.file.is_dir() else self.file
        if not self.file.exists():
            raise SystemExit(f"there is no {self.file}")
        rows = np.load(self.file)
        lacks = [c for c in ("t_s", *(f"J{k}_deg" for k in range(1, 7))) if c not in rows]
        if lacks:
            raise SystemExit(f"{self.file} has no column {', '.join(lacks)}")
        self.name = self.file.parent.name
        self.t = rows["t_s"] - rows["t_s"][0]
        self.q = np.column_stack([rows[f"J{k}_deg"] for k in range(1, 7)])
        n = len(self.t)
        self.tool = rows["tool"].astype(int) if "tool" in rows else np.ones(n, int)
        self.ring = rows["ring_deg"] if "ring_deg" in rows else np.zeros(n)
        text = lambda key: str(rows[key]) if key in rows else ""
        self.scene, self.caption, self.alone = text("scene") or "tool_change", text("caption"), text("view") == "close"
        self.powder, self.kernel = (rows["powder_mm"], float(rows["kernel_mm"])) if "powder_mm" in rows else (None, 0.0)
        self.look = rows["look_at_mm"] if "look_at_mm" in rows else None
        self.columns = {}
        if self.scene != "tool_change":         # its place() wants all of a row
            every = {k: rows[k] for k in rows.files if k != "powder_mm"}
            self.columns = {k: v for k, v in every.items() if v.ndim and len(v) == n}
        self.lines = lines(rows) if "plastic_mm3" in rows and (rows["plastic_mm3"] > 0).any() else None
        self.seconds = self.t[-1] / self.speed          # in the film
        self.moments = self.calm() if self.speed > 1 else None

    def calm(self):
        """The moment of the motion that each picture shows. At 200x one picture stands for 6.7 seconds; of these it shows the moment at which the arm
        is nearest to where it was in the picture before. So the arm does not jump about, and every picture is still a real moment, in order."""
        step, last, moments = self.speed / FPS, self.q[0], []
        for n in range(int(np.ceil(self.seconds * FPS))):
            a, b = np.searchsorted(self.t, (n * step, (n + 1) * step))
            row = a + int(np.abs(self.q[a:b] - last).max(1).argmin()) if b > a else self.row(n * step)
            last = self.q[row]
            moments.append(self.t[row])
        return moments

    def row(self, t):
        """The last row passed at a time of the motion."""
        return min(int(np.searchsorted(self.t, t, "right")) - 1, len(self.t) - 1)

    def nearest(self, t):
        """The row nearest to a time of the motion."""
        a = self.row(t)
        return a + 1 if a + 1 < len(self.t) and self.t[a + 1] - t < t - self.t[a] else a

    def at(self, t):
        """The arm at a time of the motion: joints in degrees, tool, lock ring."""
        a = self.row(t)
        b = min(a + 1, len(self.t) - 1)
        u = (t - self.t[a]) / (self.t[b] - self.t[a]) if self.t[b] > self.t[a] else 0.0
        return self.q[a] + u * (self.q[b] - self.q[a]), int(self.tool[a]), float(self.ring[a] + u * (self.ring[b] - self.ring[a]))


def lines(rows):
    """The lines of plastic as bars with six sides: corners (n, 12, 3) in mm, and the row at whose end each is laid."""
    at = np.column_stack([rows[f"{c}_mm"] for c in "xyz"])
    up = -np.column_stack([rows[f"nozzle_{c}"] for c in "xyz"])
    laid = np.nonzero(rows["plastic_mm3"] > 0)[0]
    laid = laid[laid > 0]
    way = at[laid] - at[laid - 1]
    long = np.linalg.norm(way, axis=1)
    laid, way = laid[long > 1e-6], way[long > 1e-6] / long[long > 1e-6, None]
    first, limit = [], np.cos(np.radians(BEND))
    for i in range(len(laid)):          # a line goes on while the path does and has not turned from where the line began
        if not first or laid[i] != laid[i - 1] + 1 or way[i] @ way[first[-1]] < limit:
            first.append(i)
    first = np.array(first)
    last = np.append(first[1:], len(laid)) - 1
    a, b, end = at[laid[first] - 1], at[laid[last]], laid[last]
    along = (b - a) / np.linalg.norm(b - a, axis=1)[:, None]
    side = np.cross(along, up[end])
    side /= np.linalg.norm(side, axis=1)[:, None]
    w, h = rows["width_mm"][end, None], rows["thickness_mm"][end, None]
    ring = [side * w * s + up[end] * h * u for s, u in ((.5, -.5), (.32, 0), (-.32, 0), (-.5, -.5), (-.32, -1), (.32, -1))]
    return np.stack([a + r for r in ring] + [b + r for r in ring], axis=1), end


FACES = np.array([[k, (k + 1) % 6, 6 + (k + 1) % 6] for k in range(6)] + [[k, 6 + (k + 1) % 6, 6 + k] for k in range(6)]
                 + [[0, k + 1, k] for k in range(1, 5)] + [[6, 6 + k, 7 + k] for k in range(1, 5)])


class Plastic:
    """The print, grown line by line."""

    def __init__(self, motion, name):
        self.corners, self.end = motion.lines
        self.names = [f"{name}, piece {i}" for i in range(0, len(self.end), PIECE)]
        self.high = np.maximum.accumulate(self.corners[:, :, 2].max(1))
        self.shown = 0
        corners = self.corners.reshape(-1, 3)
        self.over = (corners[:, :2].min(0) + corners[:, :2].max(0)) / 2

    def add_to(self, spec):
        for name, i in zip(self.names, range(0, len(self.end), PIECE)):
            c = self.corners[i:i + PIECE]
            faces = (FACES[None] + 12 * np.arange(len(c))[:, None, None]).reshape(-1, 3)
            spec.add_mesh(name=name, uservert=(c / 1000).ravel(), userface=faces.ravel(), inertia=mujoco.mjtMeshInertia.mjMESH_INERTIA_SHELL)
            spec.worldbody.add_geom(name=name, type=mujoco.mjtGeom.mjGEOM_MESH, meshname=name, contype=0, conaffinity=0, rgba=(*PLASTIC, 1.0))

    def find_in(self, m):
        self.geoms = [m.geom(n).id for n in self.names]
        self.meshes = [m.mesh(n).id for n in self.names]
        self.faces = [m.mesh_face[m.mesh_faceadr[i]:m.mesh_faceadr[i] + m.mesh_facenum[i]].copy() for i in self.meshes]
        for g, mesh in zip(self.geoms, self.meshes):
            m.geom_rgba[g, 3] = 0.0

    def middle(self):
        """What the close view looks at: over the print's middle, a little under what was laid last."""
        return [*self.over, self.high[max(self.shown - 1, 0)] - 6.0]

    def show(self, m, renderer, row):
        """Everything laid up to this row of the motion; None = all, -1 = nothing yet."""
        n = len(self.end) if row is None else int(np.searchsorted(self.end, row, "right"))
        if n == self.shown:
            return
        renderer._gl_context.make_current()             # MuJoCo's own renderer has no public way to send a mesh again
        for k in range(min(n, self.shown) // PIECE, min(max(n, self.shown) // PIECE, len(self.names) - 1) + 1):
            here = int(np.clip(n - k * PIECE, 0, len(self.faces[k]) // len(FACES)))
            m.geom_rgba[self.geoms[k], 3] = 1.0 if here else 0.0
            if here:
                now = self.faces[k].copy()
                now[here * len(FACES):] = 0             # a face without size is not drawn
                a = m.mesh_faceadr[self.meshes[k]]
                m.mesh_face[a:a + len(now)] = now
                mujoco.mjr_uploadMesh(m, renderer._mjr_context, self.meshes[k])
        self.shown = n


# from which side the close view looks at that point, by the point's y: at the scale past the trickler, at the shells from where the arm does not reach over
SIDES = ((-150.0, 150.0), (290.0, 215.0))


def camera(look, distance, azimuth, elevation):
    c = mujoco.MjvCamera()
    c.lookat[:], c.distance, c.azimuth, c.elevation = np.array(look) / 1000, distance / 1000, azimuth, elevation
    return c


def joined(motions):
    if len({x.scene for x in motions}) > 1:
        raise SystemExit("the motions of one film have to play in one scene, not in " + " and ".join(sorted({x.scene for x in motions})))
    for a, b in zip(motions, motions[1:]):
        off = np.abs(a.q[-1] - b.q[0]).max()
        if off > JUMP or a.tool[-1] != b.tool[0]:
            held = f", and the arm holds {tool_change.TOOLS[a.tool[-1]]}, then {tool_change.TOOLS[b.tool[0]]}" if a.tool[-1] != b.tool[0] else ""
            hint = ". For a new print the ways to and from it have to be made again: sim/apps/tool_change.py --print=<its folder> --out=<a folder>" if a.lines or b.lines else ""
            raise SystemExit(f"'{b.name}' does not begin where '{a.name}' ends: a joint is {off:.2f} degrees off{held}{hint}")


class Stage:
    """The arm, its bench and the prints, and the pictures of them."""

    def __init__(self, motions, size, **bench):
        """bench: what the scene is to have on it, where that is not what it usually has."""
        self.motions, (self.wide, self.high) = motions, size
        self.ends = np.cumsum([x.seconds for x in motions])                     # in the film
        self.before = np.cumsum([0.0] + [x.t[-1] for x in motions])             # in the job
        self.room = importlib.import_module(motions[0].scene)
        spec = mujoco.MjSpec.from_string(self.room.scene_xml(**bench))
        self.prints = {i: Plastic(x, f"print {i}") for i, x in enumerate(motions) if x.lines}
        for p in self.prints.values():
            p.add_to(spec)
        spec.add_material(name="metal", specular=0.7, shininess=0.4)
        spec.add_material(name="matt", specular=0.12, shininess=0.1)
        self.m = m = spec.compile()
        for g in range(m.ngeom):
            name = m.geom(g).name
            if name.startswith(NOT_IN_IT):
                m.geom_rgba[g, 3] = 0.0
            look = next((k for k in LOOKS if any(w in name for w in k[0])), None)
            if look:
                m.geom_rgba[g, :len(look[1])], m.geom_matid[g] = look[1], m.material(look[2]).id
                if len(look[1]) == 3 and 0 < m.geom_rgba[g, 3] < 1:
                    m.geom_rgba[g, 3] = min(m.geom_rgba[g, 3], CLEAR)
        for p in self.prints.values():
            p.find_in(m)
        m.vis.global_.offwidth, m.vis.global_.offheight, m.vis.quality.offsamples = self.wide, self.high, 8
        m.vis.map.znear = 0.005
        self.d = mujoco.MjData(m)
        self.kernels = []           # (middles in mm, diameter) of the powder in this picture
        room = m.ngeom + sum(x.powder.shape[1] for x in motions if x.powder is not None) + 1000
        self.renderer = mujoco.Renderer(m, self.high, self.wide, max_geom=max(10000, room))
        self.fonts = [ImageFont.load_default(size=round(self.high * s)) for s in (.040, .030)]
        self.whole, share = VIEWS.get(motions[0].scene, VIEWS["tool_change"])
        self.close = (round(self.wide * share[0]), round(self.high * share[1]))
        self.on_left = [self.hides_tool(x) for x in motions]

    def hides_tool(self, x):
        """Whether the tool would work behind the close view if that stood on the right, as it does else."""
        (look, distance, azimuth, elevation), arm = self.whole, tool_change.ARM
        a, e = np.radians((azimuth, elevation))
        ahead, right = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)]), np.array([np.sin(a), -np.cos(a), 0.0])
        at = np.array([arm.fk(np.radians(q))[:3, 3] for q in x.q[::max(1, len(x.q) // 200)]]) - (np.array(look) - distance * ahead)
        across = 0.5 + at @ right / (at @ ahead) / (2 * np.tan(np.radians(self.m.vis.global_.fovy / 2)) * self.wide / self.high)
        return bool((across > 1 - 0.03 - self.close[0] / self.wide).mean() > 0.25)

    def picture(self, now):
        """The film's picture at this second."""
        i = min(int(np.searchsorted(self.ends, now, "right")), len(self.motions) - 1)
        x = self.motions[i]
        t = now - (self.ends[i] - x.seconds)
        t = min(t, x.t[-1]) if x.moments is None else x.moments[min(int(t * FPS + 1e-6), len(x.moments) - 1)]
        for k, p in self.prints.items():
            p.show(self.m, self.renderer, x.row(t) if k == i else (None if k < i else -1))
        row = x.nearest(t)
        if x.scene == "tool_change":
            tool_change.place(self.m, self.d, *x.at(t))
        else:                       # loose things: a real row, nothing made up between two
            self.room.place(self.m, self.d, {k: v[row] for k, v in x.columns.items()})
        self.kernels = [(o.powder[row if k == i else -1], o.kernel) for k, o in enumerate(self.motions[:i + 1]) if o.powder is not None]
        if x.alone:
            return self.written(Image.fromarray(self.seen(self.view_of(i, row))), i, t)
        whole, near = (Image.fromarray(self.seen(c)) for c in (camera(*self.whole), self.view_of(i, row)))
        cut = round((self.wide - self.high * self.close[0] / self.close[1]) / 2)
        near = near.crop((cut, 0, self.wide - cut, self.high)).resize(self.close, Image.Resampling.BILINEAR)
        edge = round(self.high * .04)
        x0, y0 = edge if self.on_left[i] else self.wide - edge - self.close[0], (self.high - self.close[1]) // 2
        whole.paste(PAPER, (x0 - 3, y0 - 3, x0 + self.close[0] + 3, y0 + self.close[1] + 3))
        whole.paste(near, (x0, y0))
        return self.written(whole, i, t)

    def written(self, whole, i, t):
        x, edge = self.motions[i], round(self.high * .04)
        write, job = ImageDraw.Draw(whole), int(self.before[i] + t)
        ink = PAPER if x.alone else INK             # the close view has no sky behind its title
        write.text((edge, edge * .8), x.name[:1].upper() + x.name[1:], font=self.fonts[0], fill=ink)
        write.text((edge, edge * .8 + self.high * .055), f"{job // 3600}:{job // 60 % 60:02d}:{job % 60:02d}   {x.speed:g}x", font=self.fonts[1], fill=ink)
        if x.caption:
            write.text((self.wide / 2, self.high - edge), x.caption, font=self.fonts[0], fill=PAPER, anchor="mb")
        return whole

    def seen(self, camera_):
        self.renderer.update_scene(self.d, camera_)
        shown = self.renderer.scene
        for middles, across in self.kernels:
            for at in middles:
                mujoco.mjv_initGeom(shown.geoms[shown.ngeom], mujoco.mjtGeom.mjGEOM_SPHERE, np.full(3, across / 2000), at / 1000.0, np.eye(3).ravel(), POWDER)
                shown.ngeom += 1
        return self.renderer.render()

    def view_of(self, i, row):
        if self.motions[i].look is not None:
            at, (distance, elevation) = self.motions[i].look[row], POINT_VIEW
            return camera(at, distance, np.interp(at[1], *SIDES), elevation)
        if i in self.prints:
            return camera(self.prints[i].middle(), *PRINT_VIEW)
        link = self.d.body("link6")
        at = link.xpos * 1000 + link.xmat.reshape(3, 3) @ tool_change.FACE[:3, 3]
        distance, azimuth, elevation = TOOL_VIEW
        return camera(at, distance, azimuth + np.degrees(np.arctan2(at[1], at[0])), elevation)


def stretch(words, size, film, frames):
    """Draws these pictures of the film into a file of their own."""
    import imageio_ffmpeg
    stage = Stage([Motion(w) for w in words], size)
    out = imageio_ffmpeg.write_frames(str(film), size, fps=FPS, codec="libx264", macro_block_size=2, output_params=["-crf", "18", "-preset", "medium"])
    out.send(None)
    for n in frames:
        out.send(np.asarray(stage.picture(n / FPS)).tobytes())
    out.close()
    return film


def make(words, film, size, frames):
    """The whole film: drawn in stretches side by side, then joined."""
    import imageio_ffmpeg
    importlib.import_module(Motion(words[0]).scene).scene_xml()         # writes the shapes it needs once, before several want them
    film.parent.mkdir(parents=True, exist_ok=True)
    many = min(AT_ONCE, max(1, len(frames) // (5 * FPS)))
    # more stretches than processes: a picture of the print takes longer than one of a tool change
    parts = np.array_split(np.array(frames), many * 3 if many > 1 else 1)
    with tempfile.TemporaryDirectory(dir=film.parent) as folder, side_by_side(many) as pool:
        files = [Path(folder) / f"{i}.mp4" for i in range(len(parts))]
        for i, _ in enumerate(pool.map(stretch, *zip(*((words, size, f, p) for f, p in zip(files, parts)))), 1):
            print(f"  {i} of {len(parts)} stretches", flush=True)
        (Path(folder) / "all.txt").write_text("".join(f"file '{f.name}'\n" for f in files), encoding="utf-8")
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "concat", "-i", str(Path(folder) / "all.txt"), "-c", "copy",
                        "-movflags", "+faststart", str(film)], check=True)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    words = [a for a in sys.argv[1:] if not a.startswith("--")]
    options = dict(a[2:].partition("=")[::2] for a in sys.argv[1:] if a.startswith("--"))
    if len(words) < 2 or not words[0].endswith(".mp4") or set(options) - {"from", "to", "size"}:
        print(__doc__)
        return 2
    film, words = Path(words[0]).resolve(), words[1:]
    motions = [Motion(w) for w in words]
    joined(motions)
    for x in motions:
        print(f"{x.name}: {x.t[-1]:.1f} s, shown {x.speed:g}x in {x.seconds:.1f} s" + (f", {len(x.lines[1])} lines of plastic" if x.lines else ""))
    size = tuple(int(v) for v in options.get("size", "1920x1080").split("x"))
    stop = min(float(options.get("to", "inf")), sum(x.seconds for x in motions))
    frames = range(round(float(options.get("from", 0)) * FPS), round(stop * FPS))
    began = time.time()
    make(words, film, size, frames)
    print(f"{film}: {len(frames) / FPS:.1f} s, {film.stat().st_size / 1e6:.1f} MB, drawn in {time.time() - began:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
