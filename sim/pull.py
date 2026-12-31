"""The arm led by hand, to try it: the arm's page in the browser, and the simulated arm in MuJoCo's window, where one pulls at it with the mouse.

    python sim/pull.py

On the page: switch on, then lead it by hand. In the window: a double click on the gripper, then hold Ctrl and drag with the right button: up, down, out and in. With Shift as well: along the bench.
The further the mouse is from the gripper, the harder it pulls. The arm's gears give, stick and turn unevenly, as far as anybody knows them (soft_gears.py), with a third less friction than assumed:
with all of it the base's own torque limit does not turn it from the page, and leading by hand feels the same. Closing that window ends it, and so does Ctrl+C.
"""

from __future__ import annotations

import sys
import threading
import webbrowser
from pathlib import Path
from types import SimpleNamespace

import mujoco
import mujoco.viewer
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / n) for n in ("sim", "arm", "Software")]

import serve  # noqa: E402
from lead_check import Leads  # noqa: E402
from situations import Situation, heard  # noqa: E402

PICTURES = 1 / 30                   # s between two in the window
MOST, TWISTS = 80.0, 8.0            # N, N·m: harder than somebody would push or twist. MuJoCo's own pull has no end
HOW = "Double click the gripper\nCtrl + right button: pull it up, down, out, in\nCtrl + Shift + right button: along the bench"
HARDER = 4                          # times MuJoCo's own pull, or 100 mm of the mouse would hardly start the arm
CLOSED = "MuJoCo's window was closed: without it nobody can pull at the arm, so the program has ended. python sim/pull.py starts it again."
SLIPS = 2 / 3                       # of the friction that is assumed
shown = {}                          # the window that is open, and the server


def pulled(arm, by):
    """What the mouse does to the arm, `by` being the window's word on it."""
    m, d = arm.model, arm.data
    d.xfrc_applied[:] = 0.0
    if by.active and by.select > 0:
        mujoco.mjv_applyPerturbForce(m, d, by)
        pull, twist = np.linalg.norm(d.xfrc_applied[by.select].reshape(2, 3), axis=1)
        d.xfrc_applied[by.select] *= min(1.0, MOST / pull if pull else TWISTS / max(twist, 1e-9))


def to_be_led():
    """The gripper is on, the arm is set up, and the window opens."""
    if shown:
        shown.pop("window").close()
    there = Leads(on=False, friction=SLIPS)
    there.arm.clock.run(2.2)
    there.board.set_up()
    there.arm.model.vis.map.stiffness *= HARDER
    window = shown["window"] = mujoco.viewer.launch_passive(there.arm.model, there.arm.data, show_left_ui=False, show_right_ui=False)
    with window.lock():
        window.cam.lookat[:], window.cam.distance, window.cam.azimuth, window.cam.elevation = (0.28, 0.0, 0.25), 1.3, 90.0, -12.0       # as on the page
    window.set_texts([(None, None, HOW, "")])

    def shows():
        if window.is_running():
            window.sync(state_only=True)                    # this puts the window's whole pull onto the arm, so what caps it comes after
            with window.lock():
                pulled(there.arm, window.perturb)
        elif "server" in shown and not shown["server"].ends:
            print(CLOSED, flush=True)
            shown["server"].ends = True
    there.arm.clock.every(PICTURES, shows)
    return heard(SimpleNamespace(arm=there.arm, board=there.board, names=[], plate=None))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    server = shown["server"] = serve.simulated(serve.PORT, paced=True, situations={"to be led by hand": Situation(to_be_led, "the gripper is on, and MuJoCo's window shows the arm, to pull at it with the mouse")})
    address = f"http://{serve.HERE}:{server.port}"
    print(__doc__.split("\n", 3)[3].rsplit(" The arm's gears", 1)[0].strip() + f"\n\nThe page is at {address}. MuJoCo's window may lie behind the browser. Closing it ends the program, and so does Ctrl+C.", flush=True)
    threading.Timer(1.0, webbrowser.open, [address]).start()
    try:
        server.run()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
