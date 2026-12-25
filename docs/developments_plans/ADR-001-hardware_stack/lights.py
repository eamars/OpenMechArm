"""Does the skin glow when lights shine behind it? Light followed through the arm as it is drawn, bounce by bounce, until it leaves the arm.

Run:  python docs/developments_plans/ADR-001-hardware_stack/lights.py            the table, half a minute
      python docs/developments_plans/ADR-001-hardware_stack/lights.py picture    and what the mast's camera would see, into out/electronics/lights.png

For each link with a board, with its lights in one of three places:
  board      on its board, in the free places nearest to where such a light would go
  mirrored   the same, and everything behind the skin but the black pieces painted white: more than any deflector could do
  spread     20 lights close behind the skin, as evenly as they go, looking at it

  gets out   how much of the light leaves the arm
  tinted     the share of the link's white outside that shows a tenth or more of what the lit room shows on white: a pale colour in a picture
  coloured   lumens needed until half of that outside shows a quarter of the room's white

Assumed, and the reason why this gives a direction and no more: 2 mm of light plastic lets 15 % through, throws 65 % back and swallows the rest.
With 5 and 30 % let through the order stays the same. The room: 400 lux.
"""

from __future__ import annotations

import sys
from pathlib import Path

import mujoco
import numpy as np
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO / n) for n in ("sim", "CAD", "arm")]
import bought  # noqa: E402
import model as arm_model  # noqa: E402

THROUGH = .15                       # of 2 mm of white skin; a thicker wall lets less through in proportion
BACK = dict(white=.65, black=.05, joint=.3, metal=.55, board=.35, other=.25, bench=.3)      # what each throws back
ROOM = 400 * .8                     # lm/m² from a white wall in the room
LUMENS = dict(red=1.13, green=2.67, blue=.61)       # one SK9822-A at 12 mA a colour: the middle of its sheet's range at 18 mA, in proportion
WATTS = dict(red=4.6e-3, green=4.9e-3, blue=9.8e-3)     # the same light as a camera's red, green and blue take it
WHITE_WATTS = .33                   # W/m² in each of the three from a white wall in the room
PATHS = 40000
LINKS = dict(base="world", shoulder="link1", **{"upper arm": "link2", "forearm": "link3"})
SHOWN = (np.array([1, 0, 1, 0, 0, 0], np.uint8), True, -1)
GEOM, BODY = mujoco.mjtObj.mjOBJ_GEOM, mujoco.mjtObj.mjOBJ_BODY


def on_t_board(origin, x, z):
    """The free places of a 2 mm light on a T board's front, as (place in m, the way it looks)."""
    origin, x, z = (np.array(v, float) for v in (origin, x, z))
    y = np.cross(z, x)
    return [((origin + x * (a - 25.05) - y * (b - 17.05) + z * 2.5) / 1000, z) for a, b in ((39.5, 15.5), (39.5, 18.6), (42.2, 24.6), (45.5, 24.6))]


BOARDS = {"base": on_t_board((48.3, 0, 16), (0, -1, 0), (0, 0, 1)), "shoulder": on_t_board((23, -55.2, 168), (-1, 0, 0), (0, -1, 0)),
          "upper arm": on_t_board((205, 102.7, 191), (0, 0, -1), (0, 1, 0)),
          "forearm": [(np.array((319.5 + a, -10.8, 191 + b)) / 1000, np.array((0., -1, 0))) for a in (-45, 55) for b in (-30, 30)]}


class Arm:
    def __init__(self):
        self.m, self.d = arm_model.load_model(fitted=("boards",))
        mujoco.mj_forward(self.m, self.d)
        self.rng = np.random.default_rng(2)
        self.name = [mujoco.mj_id2name(self.m, GEOM, g) or "" for g in range(self.m.ngeom)]
        self.kind = [self._kind(g) for g in range(self.m.ngeom)]

    def _kind(self, g):
        n = self.name[g]
        if n.startswith("skin"):
            return "white" if self.m.geom_rgba[g][:3].mean() > .5 else "black"
        if n == "bench":
            return "bench"
        if n.startswith("J") and ("body" in n or "output" in n):
            return "joint"
        return "board" if "board" in n else "metal" if self.m.geom_type[g] == 7 and "look" not in n else "other"

    def ray(self, p, v):
        hit, normal = np.array([-1], np.int32), np.zeros(3)
        far = mujoco.mj_ray(self.m, self.d, p, v, *SHOWN, hit, normal)
        return far, int(hit[0]), normal

    def scattered(self, n):
        a = self.rng.normal(size=3)
        v = n + a / np.linalg.norm(a) * .9999
        return v / np.linalg.norm(v)

    def turn(self, g):
        b = self.m.geom_bodyid[g]
        return self.d.xmat[b].reshape(3, 3), self.d.xpos[b]

    def leaves(self, lights, back=BACK):
        """Where on the white skin the light leaves: (geom, place in its link's own frame)."""
        out = []
        for i in range(PATHS):
            p, looks = lights[i % len(lights)]
            v, last = self.scattered(looks), None
            for _ in range(40):
                far, g, n = self.ray(p, v)
                if far < 0 or far > 1.5:
                    if last is not None and self.kind[last] == "white":
                        r, at = self.turn(last)
                        out.append((last, *(r.T @ (p - at))))
                    break
                k, n, q = self.kind[g], -n if n @ v > 0 else n, p + v * far
                if k == "bench":
                    break
                luck = self.rng.random()
                if luck < back[k]:
                    p, v = q + n * 1e-5, self.scattered(n)
                elif k == "white":
                    wall, behind, _ = self.ray(q - n * 1e-5, -n)
                    wall = max((wall if wall > 0 and behind == g else .002) * 1000, .5)
                    if luck > back[k] + min(THROUGH * 2 / wall, .6):
                        break
                    p, v = q - n * (wall / 1000 + 2e-5), self.scattered(-n)
                else:
                    break
                last = g
        return np.array(out)

    def outside(self, link):
        """Points all over the white outside of a link: place, the way out, the cm² each stands for, mm free behind the wall."""
        points = []
        for g in range(self.m.ngeom):
            if self.kind[g] != "white" or mujoco.mj_id2name(self.m, BODY, self.m.geom_bodyid[g]) != LINKS[link]:
                continue
            i, m = self.m.geom_dataid[g], self.m
            corners = m.mesh_vert[m.mesh_vertadr[i]:m.mesh_vertadr[i] + m.mesh_vertnum[i]] @ self.d.geom_xmat[g].reshape(3, 3).T + self.d.geom_xpos[g]
            t = corners[m.mesh_face[m.mesh_faceadr[i]:m.mesh_faceadr[i] + m.mesh_facenum[i]]]
            cross = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
            area = np.linalg.norm(cross, axis=1) / 2
            count = int(area.sum() * 2e4)
            j, r, s = self.rng.choice(len(area), count, p=area / area.sum()), np.sqrt(self.rng.random(count)), self.rng.random(count)
            at = (1 - r)[:, None] * t[j, 0] + (r * (1 - s))[:, None] * t[j, 1] + (r * s)[:, None] * t[j, 2]
            for p, n in zip(at, cross[j] / np.maximum(2 * area[j][:, None], 1e-15)):
                far, *_ = self.ray(p + n * 1e-5, n)
                if far < 0 or far > .08:
                    points.append((*p, *n, area.sum() * 1e4 / count, max(self.ray(p - n * 2.6e-3, -n)[0], 0) * 1000))
        return np.array(points)

    def spread(self, outside, count=20):
        room = outside[outside[:, 7] > 8]
        pick = [0]
        while len(pick) < count:
            pick.append(int(np.argmax(np.min(np.linalg.norm(room[:, None, :3] - room[pick][None, :, :3], axis=2), axis=1))))
        return [(q[:3] - q[3:6] * (.0026 + min(q[7] - 2, 25) / 1000), q[3:6]) for q in room[pick]]

    def places(self, left):
        return np.array([self.turn(int(q[0]))[0] @ q[1:] + self.turn(int(q[0]))[1] for q in left])


def shown(arm, left, outside, r=.018):
    """lm/m² at each point of the outside for one lumen of light."""
    near = lambda tree: tree.query_ball_point(outside[:, :3], r)
    ground = np.array([outside[x, 6].sum() for x in near(cKDTree(outside[:, :3]))])
    return np.array([len(x) for x in near(cKDTree(arm.places(left)))]) / PATHS / (ground * 1e-4)


def picture(arm, left):
    from PIL import Image, ImageDraw, ImageFont
    m, d, (w, h) = arm.m, arm.d, (900, 720)
    marks = {}                          # two light pieces on each side of a link: places by way of example, as the skin has no seats yet
    for link in LINKS:
        points, marks[link] = arm.outside(link), []
        r, at = d.xmat[mujoco.mj_name2id(m, BODY, LINKS[link])].reshape(3, 3), d.xpos[mujoco.mj_name2id(m, BODY, LINKS[link])]
        for s in (1, -1):
            q = points[points[:, 4] * s > .6]
            (x0, x1), (z0, z1) = np.quantile(q[:, 0], (.15, .85)), np.quantile(q[:, 2], (.25, .75))
            for x, z, along in ((x0, z1, 0), (x1, z0, 2)):
                for off in (-.015, .015):
                    goal = np.array([x, 0, z])
                    goal[along] += off
                    j = np.argmin((q[:, 0] - goal[0]) ** 2 + (q[:, 2] - goal[2]) ** 2)
                    marks[link].append((r.T @ (q[j, :3] - at), r.T @ q[j, 3:6]))
    for joint, angle in dict(J1=12, J2=-42, J3=-95, J5=60).items():
        d.qpos[m.jnt_qposadr[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, joint)]] = np.radians(angle)
    mujoco.mj_forward(m, d)
    eye = np.array(next(c for c in bought.cameras(("boards",)) if c["name"] == "bench mast")["at"], float) / 1000
    look = np.array([.135, 0, .215]) - eye
    look /= np.linalg.norm(look)
    right = np.cross(look, [0, 0, 1])
    right /= np.linalg.norm(right)
    x, y = np.meshgrid(np.arange(w) - w / 2 + .5, h / 2 - np.arange(h) - .5)
    v = look * h / 2 / np.tan(np.radians(15.5)) + x.reshape(-1, 1) * right + y.reshape(-1, 1) * np.cross(right, look)      # closer than its lens sees
    v /= np.linalg.norm(v, axis=1)[:, None]
    hit, far, n = np.full(w * h, -1, np.int32), np.zeros(w * h), np.zeros(3 * w * h)
    mujoco.mj_multiRay(m, d, eye, v.ravel().copy(), *SHOWN, hit, far, n, w * h, 1e10)
    n, at = n.reshape(-1, 3), eye + v * far[:, None]
    n[np.einsum("ij,ij->i", n, v) > 0] *= -1
    sun = np.array([.35, .45, .85]) / np.linalg.norm([.35, .45, .85])
    tone = dict(white=(.8, .8, .78), black=(.05, .05, .055), joint=(.16, .16, .17), metal=(.5, .5, .52), board=(.06, .22, .12), other=(.22, .2, .19), bench=(.42, .38, .33))
    room = np.array([tone[arm.kind[g]] if g >= 0 else (.3, .3, .32) for g in hit]) / .8 * np.where(hit >= 0, .45 + .55 * np.clip(n @ sun, 0, 1), 1)[:, None]
    colour = {"base": (1, 0, 0), "shoulder": (0, 1, 0), "upper arm": (0, 0, 1), "forearm": (.5, .5, 0)}
    skin = np.flatnonzero(np.isin(hit, [g for g, k in enumerate(arm.kind) if k == "white"]))

    def glow(where, count):
        add = np.zeros((w * h, 3))
        for link in LINKS:
            dense = np.array([len(q) for q in cKDTree(arm.places(left[where, link])).query_ball_point(at[skin], .014)]) / PATHS / (np.pi * .014 ** 2)
            for i, watts in enumerate(WATTS.values()):
                add[skin, i] += dense * count * watts * colour[link][i] / WHITE_WATTS
        return add

    def marked(image, halo):
        image = image.copy()
        for link, places in marks.items():
            r, o = d.xmat[mujoco.mj_name2id(m, BODY, LINKS[link])].reshape(3, 3), d.xpos[mujoco.mj_name2id(m, BODY, LINKS[link])]
            c = np.array(colour[link], float) / max(colour[link])
            for p, out in places:
                p, out = r @ p + o, r @ out
                way = p - eye
                long = np.linalg.norm(way)
                if out @ way / long < -.2 and arm.ray(eye, way / long)[0] > long - .004:
                    q = np.linalg.norm(at - p, axis=1)
                    image += (np.exp(-(q / .0045) ** 2) * halo * (hit >= 0))[:, None] * c
                    image[q < .0034] = .35 + .9 * c
        return image

    def seen(light, exposure):
        s = np.clip(light * exposure, 0, 1)
        s = np.where(s <= .0031308, 12.92 * s, 1.055 * s ** (1 / 2.4) - .055)
        return Image.fromarray((s * 255).astype(np.uint8).reshape(h, w, 3))

    boards, spread = glow("board", 8), glow("spread", 20)
    rows = (("8 lights on each board", lambda r: room * r + boards), ("20 lights a link, spread behind the skin", lambda r: room * r + spread),
            ("Light pieces as marks, 4 a link, places by way of example", lambda r: marked(room * r, .8 if r == 1 else .5)))
    sheet = Image.new("RGB", (2 * w + 30, 3 * (h + 58) + 60), "white")
    draw, font = ImageDraw.Draw(sheet), lambda size: ImageFont.load_default(size)
    draw.text((10, 10), "In a lit room, 400 lux", font=font(34), fill="black")
    draw.text((w + 40, 10), "With the room nearly dark, 8 lux", font=font(34), fill="black")
    for i, (title, light) in enumerate(rows):
        y = 60 + i * (h + 58)
        draw.text((10, y + 4), title, font=font(30), fill="black")
        sheet.paste(seen(light(1.0), .85), (0, y + 46))
        sheet.paste(seen(light(.02), 2.2), (w + 30, y + 46))
    path = REPO / "out" / "electronics" / "lights.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.resize((sheet.width * 2 // 3, sheet.height * 2 // 3)).save(path)
    print(path)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    arm, left = Arm(), {}
    white = {k: v if k in ("black", "bench") else max(v, .85) if k != "white" else v for k, v in BACK.items()}
    eight, twenty = 8 * LUMENS["green"], 20 * LUMENS["green"]
    print(f"{'link':<11}{'lights':<10}{'gets out':>9}{'tinted by 8':>13}{'by 20':>8}{'coloured, lm':>14}{'that many lights':>18}")
    for link in LINKS:
        outside = arm.outside(link)
        for where, lights, back in (("board", BOARDS[link], BACK), ("mirrored", BOARDS[link], white), ("spread", arm.spread(outside), BACK)):
            left[where, link] = arm.leaves(lights, back)
            e, cm2 = shown(arm, left[where, link], outside), outside[:, 6]
            tinted = [cm2[e * lm >= .1 * ROOM].sum() / cm2.sum() for lm in (eight, twenty)]
            middle = np.median(e)
            need = f"{.25 * ROOM / middle:,.0f}" if middle > .02 else "never"
            print(f"{link:<11}{where:<10}{len(left[where, link]) / PATHS:>9.0%}{tinted[0]:>13.0%}{tinted[1]:>8.0%}{need:>14}"
                  f"{f'{.25 * ROOM / middle / LUMENS['green']:,.0f}' if middle > .02 else '':>18}")
    if "picture" in sys.argv[1:]:
        picture(arm, left)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
