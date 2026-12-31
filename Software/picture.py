"""The arm drawn as it says that it stands: from its side, wherever its base is turned to, and from above. And in blue where it would stand after a step.

    painter = Painter()
    painter.draws("side", degrees, tool="hotend", shut=False, then=None)       a JPEG. then = six more angles: the arm there is laid over it in blue

It uses the drawn parts and the look of the films (sim/apps/film.py). Everything is drawn in one thread of its own, as the graphics card wants it.
"""

from __future__ import annotations

import io
import queue
import sys
import threading
from pathlib import Path
from types import SimpleNamespace

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("sim/apps", "sim", "CAD", "arm")) if p not in sys.path]

import dims  # noqa: E402
from tool_change import PRINTING, TOOLS  # noqa: E402

VIEWS = {"side": (1218, 870), "above": (380, 380)}      # each with the size of its picture
BLUE, SHARE = np.array([31, 95, 174]), 0.65             # and how much of it lies over the picture
OTHER = 6                                               # steps of colour, of 255, by which two pictures have to differ at a point where the arm is in one of them
BENCH = [0.30, 0.33, 0.36, 1.0]                         # from above, or the white arm could not be seen on it


class Painter:
    def __init__(self):
        self._asked, self._stages = queue.Queue(), {}
        threading.Thread(target=self._works, daemon=True).start()

    def draws(self, view, degrees, tool=None, shut=True, then=None):
        answer = queue.Queue()
        self._asked.put((answer, (view, np.array(degrees, float), TOOLS.index(tool) if tool else 0, 0.0 if tool and shut else -dims.MOUNT_TURN, then)))
        got = answer.get(timeout=60)
        if isinstance(got, Exception):
            raise got
        return got

    def _works(self):
        while True:
            answer, what = self._asked.get()
            try:
                self._comes_to(what[2])
                answer.put(self._picture(*what))
            except Exception as slip:                   # whoever asked has to hear of it
                answer.put(slip)

    # ---- in its own thread
    def _comes_to(self, tool):
        """The bench for a print, or the one with the gripper, which never share it. Each is made when it is asked for the first time."""
        import film
        import mujoco
        import tool_change
        self.film, self.mj, self.change = film, mujoco, tool_change
        printing = not tool or TOOLS[tool] in PRINTING
        if printing not in self._stages:
            stands = SimpleNamespace(scene="tool_change", seconds=1.0, t=np.array([0.0, 1.0]), lines=None, powder=None, moments=None, q=np.zeros((2, 6)), tool=np.zeros(2, int), name="")
            self._stages[printing] = film.Stage([stands], VIEWS["side"], **({} if printing else {"tools": (TOOLS[tool],), "plate": False}))
        self.stage = self._stages[printing]
        m = self.stage.m
        links = {m.body(f"link{k}").id for k in range(1, 7)}

        def carried(body):
            while body and body not in links:
                body = m.body_parentid[body]
            return bool(body)
        self.arm = np.array([carried(m.geom_bodyid[g]) for g in range(m.ngeom)])
        self.bench = [g for g in range(m.ngeom) if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_PLANE]

    def _camera(self, view, base):
        if view == "above":
            return self.film.camera((150, 0, 200), 1180, 90, -89.9)
        turn = np.radians(base)
        return self.film.camera((150 * np.cos(turn), 150 * np.sin(turn), 290), 1330, 87 + base, -10)

    def _seen(self, camera, shadow):
        renderer = self.stage.renderer
        renderer.update_scene(self.stage.d, camera)
        for flag in (self.mj.mjtRndFlag.mjRND_SHADOW, self.mj.mjtRndFlag.mjRND_REFLECTION):
            renderer.scene.flags[flag] = shadow
        return renderer.render().astype(int)

    def _stands(self, degrees, tool, ring):
        self.change.place(self.stage.m, self.stage.d, degrees, tool, ring)
        self.mj.mj_forward(self.stage.m, self.stage.d)              # which puts the lamps where they are, too

    def _where(self, camera, degrees, tool, ring):
        """At which points of the picture the arm is, with its tool."""
        m = self.stage.m
        self._stands(degrees, tool, ring)
        whole, was = self._seen(camera, False), m.geom_rgba.copy()
        its = [b for b in range(m.nbody) if tool and m.body(b).name.startswith(TOOLS[tool])]
        m.geom_rgba[self.arm | np.isin(m.geom_bodyid, its), 3] = 0.0
        without = self._seen(camera, False)
        m.geom_rgba[:] = was
        return np.abs(whole - without).max(axis=2) > OTHER

    def _picture(self, view, degrees, tool, ring, then):
        from PIL import Image
        m, camera = self.stage.m, self._camera(view, degrees[0])
        was = m.geom_matid.copy(), m.geom_rgba.copy(), m.light_diffuse.copy()
        try:
            if view == "above":
                m.geom_matid[self.bench], m.geom_rgba[self.bench], m.light_diffuse[:] = -1, BENCH, 0.45 * m.light_diffuse
            self._stands(degrees, tool, ring)
            seen = self._seen(camera, view == "side")
            if then is not None:
                blue = self._where(camera, np.array(then, float), tool, ring) & ~self._where(camera, degrees, tool, ring)
                seen[blue] = (1 - SHARE) * seen[blue] + SHARE * BLUE
        finally:
            m.geom_matid[:], m.geom_rgba[:], m.light_diffuse[:] = was
        picture = Image.fromarray(seen.astype(np.uint8))
        if view == "above":
            beside = (picture.width - picture.height) // 2
            picture = picture.crop((beside, 0, picture.width - beside, picture.height)).resize(VIEWS[view], Image.Resampling.LANCZOS)
        out = io.BytesIO()
        picture.save(out, "JPEG", quality=90)
        return out.getvalue()
