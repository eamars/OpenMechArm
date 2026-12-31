"""The arm of bus_arm.py with gears as they are: each gives like a spring, sticks, and turns a little unevenly, and the drive's loops work on the motor behind it. For what only shows there, as an arm that a
hand leads by what it feels in its gears (docs/developments_plans/ADR-019-led_by_hand).

    arm = SoftArm(start, friction=4/3, uneven=1.0)     the same as bus_arm.Arm, and what is not known of the joints, times what is assumed
    arm.hand = lambda now, place, speed: [0, 0, -10]    N with which somebody pushes at the tool, HAND mm in front of its face. place and speed are those of that point, m and m/s. A hand weighs HEAVY kg, which
                                                        the arm has to move along but not to carry
                                                        And whatever stands in arm.data.xfrc_applied, as MuJoCo's window writes it there when somebody pulls at a part with the mouse
    arm.more = 0.3                                      kg at that place that the arm has to carry as well

What it does not do: an arm that touches something goes on as if there were nothing (arm.hit tells of it), and its links and bearings are stiff.

The figures are those of the studies, ADR-006, "under-load", and ADR-019: Harmonic Drive's gears and joints of these sizes, as EYOU gives none. The drive's gains are those that the joints were set to.
"""

from __future__ import annotations

import ctypes
import hashlib
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "arm")]

import buses  # noqa: E402
import heat  # noqa: E402
from bus_arm import Arm, _InArm  # noqa: E402
from eyou_joint import TICK  # noqa: E402

HAND, HEAVY = 60.0, 1.0                     # mm in front of the tool face: the middle of the gripper's body; kg
ARCMIN = math.radians(1 / 60)
STEPS = 80                                  # in one millisecond
BANDWIDTH = 27.0                            # Hz: how fast the drive's speed loop is, as it believes itself
# by size: how unevenly the gear turns, up and down, as far as Harmonic Drive allows it (rad); friction that grows with speed, N·m; the motor's cogging, N·m; friction behind the gear, N·m; damping of the gear
SIZES = {"PHU20H-90-101": dict(error=0.5 * ARCMIN, fv=5.0, cog=0.9, fl=1.5, damp=6.0), "PHU17H-80-101": dict(error=0.75 * ARCMIN, fv=3.0, cog=0.56, fl=0.9, damp=2.5),
         "PHU14H-70-101": dict(error=0.75 * ARCMIN, fv=0.96, cog=0.26, fl=0.5, damp=0.4)}

_GEAR = "jm k1 k2 k3 t1 t2 damp f0 stick fv pv fl error place cog kp ff kv ti".split()
_STATE = "pm vm pl vl zm zl sum filtered torque seen gives how".split()
_ROOM = ctypes.POINTER(ctypes.c_double)


@lru_cache(1)
def library():
    source, out = HERE / "soft_gears.c", HERE.parent / "out" / "software" / "soft-gears"
    made = out / f"{hashlib.sha256(source.read_bytes()).hexdigest()[:12]}{'.dll' if sys.platform == 'win32' else '.so'}"
    if not made.exists():
        out.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, "-m", "ziglang", "cc", "-O2", "-shared", "-o", str(made), str(source)], check=True)
    lib = ctypes.CDLL(str(made))
    lib.soft_gears.argtypes, lib.soft_gears.restype = [_ROOM, _ROOM, ctypes.c_int, _ROOM, _ROOM, _ROOM, _ROOM, _ROOM, ctypes.c_double, ctypes.c_int], None
    return lib


class _Soft(_InArm):
    """A joint's motor behind its gear."""

    angle = property(lambda self: self._its("pl") - self.zero)
    speed = property(lambda self: self._its("vl"))
    torque = property(lambda self: self._its("torque") * self.arm.passes if self.how == "driven" else 0.0, doc="of the motor, as its current shows it")
    wound = property(lambda self: self._its("pm") - self._its("pl"), doc="rad by which the motor's side is ahead of the output")

    def _its(self, what):
        return float(self.arm.state[self.i, _STATE.index(what)])

    def _gains(self, stiff, damp):
        self.arm.state[self.i, _STATE.index("how")] = {"held": 0, "loose": 1, "driven": 2}[self.how]

    def follow(self, angle, most):
        if self.how != "driven":
            self.arm.state[self.i, [_STATE.index(n) for n in ("sum", "filtered", "torque", "seen")]] = 0.0
            self.arm.before[self.i] = angle + self.zero
        self.arm.target[self.i] = angle + self.zero
        super().follow(angle, most)


class SoftArm(Arm):
    def __init__(self, start=None, friction=1.0, uneven=1.0, stiffness=1.0, place=0.0, **model):
        super().__init__(start, **model)
        m, d, n, self.passes = self.model, self.data, len(self.about), buses.load()["joint"]["passes"]
        if m.nv != n:
            raise ValueError("only the arm itself may move here")
        m.dof_armature[:n] = 0.0                            # the rotors are behind the gears
        m.actuator_gainprm[:], m.actuator_biasprm[:] = 0.0, 0.0
        self.hand, self.more, self.felt, self.pushed = None, 0.0, np.zeros(n), np.zeros(3)     # felt: N·m of the hand at each joint; pushed: N, as it last pushed
        self.body, self.face = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, "tool"), mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, "tool_face")
        self.gears, self.state = np.zeros((n, len(_GEAR))), np.zeros((n, len(_STATE)))
        self.before, self.target = d.qpos[:n].copy(), d.qpos[:n].copy()
        led = buses.load()["led"]["by"]
        for i, j in enumerate(self.about):
            jm, by, size = j["spec"]["rotor_inertia"], led[j["model"]], SIZES[j["model"]]
            self.gears[i] = [{"jm": jm, "f0": heat.FRICTION[j["model"]] * friction, "stick": 1.32, "pv": 0.55, "place": place + i, "ti": 0.021, "kv": 2 * math.pi * BANDWIDTH * jm * 2, **size,
                              "k1": by["spring"][0] * stiffness, "k2": by["spring"][1] * stiffness, "k3": by["spring"][2] * stiffness, "t1": by["bends"][0], "t2": by["bends"][1],
                              "error": size["error"] * uneven, "kp": 0.0, "ff": 0.0}[name] for name in _GEAR]
        self._forward()
        self.state[:, _STATE.index("pl")] = d.qpos[:n]
        self.state[:, _STATE.index("pm")] = d.qpos[:n] + self._winds(self.holds)
        self.motors = [_Soft(self, i, 1.0) for i in range(n)]

    def _winds(self, torque):
        """rad by which N·m wind up each gear."""
        k, (t1, t2) = self.gears[:, [_GEAR.index(f"k{x}") for x in (1, 2, 3)]].T, self.gears[:, [_GEAR.index(f"t{x}") for x in (1, 2)]].T
        t = np.abs(torque)
        return np.sign(torque) * (np.minimum(t, t1) / k[0] + np.clip(t - t1, 0, t2 - t1) / k[1] + np.maximum(t - t2, 0) / k[2])

    def _forward(self):
        """What the arm is at this moment, as a weight: self.holds = N·m that keep it where it is, self.moves = how a push at each joint speeds up all of them."""
        m, d, n = self.model, self.data, len(self.about)
        mujoco.mj_forward(m, d)
        inertia, go = np.zeros((n, n)), np.zeros((3, n))
        mujoco.mj_fullM(m, d, inertia)
        self.at = d.site_xpos[self.face] + d.site_xmat[self.face].reshape(3, 3)[:, 2] * HAND / 1000
        mujoco.mj_jac(m, d, go, None, self.at, self.body)
        self.holds = d.qfrc_bias[:n] - d.qfrc_passive[:n] + d.qfrc_gravcomp[:n] + go[2] * 9.81 * self.more
        self.going = go @ d.qvel[:n]
        self.pushed = np.asarray(self.hand(self.clock.now, self.at, self.going), float) if self.hand else np.zeros(3)
        self.felt = go.T @ self.pushed
        for body in np.flatnonzero(d.xfrc_applied.any(axis=1)):
            pull = np.zeros(m.nv)
            mujoco.mj_applyFT(m, d, d.xfrc_applied[body, :3], d.xfrc_applied[body, 3:], d.xipos[body], int(body), pull)
            self.felt = self.felt + pull[:n]
        self.moves = np.linalg.inv(inertia + go.T @ go * (self.more + (HEAVY if self.hand else 0.0)))

    def _step(self):
        m, d, n = self.model, self.data, len(self.about)
        self.gears[:, _GEAR.index("kp")] = [j.od[0x222A, 0] / 1000 for j in self.joints] if self.joints else 0.0
        self.gears[:, _GEAR.index("ff")] = [j.od[0x222B, 0] / 10000 for j in self.joints] if self.joints else 0.0
        self._forward()
        most = np.array([np.minimum(motor.most, 1e6) for motor in self.motors]) / self.passes        # what the joints' limits leave after their gears, before them
        room = lambda x: np.ascontiguousarray(x, dtype=np.float64).ctypes.data_as(_ROOM)
        library().soft_gears(self.gears.ctypes.data_as(_ROOM), self.state.ctypes.data_as(_ROOM), n, room(self.moves), room(self.holds - self.felt), room(self.before), room(self.target), room(most), TICK, STEPS)
        self.before[:] = self.target
        d.qpos[:n], d.qvel[:n] = self.state[:, _STATE.index("pl")], self.state[:, _STATE.index("vl")]
        d.time += TICK
        self._touches()
