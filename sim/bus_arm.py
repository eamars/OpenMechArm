"""The arm with its six joints on their two CAN lines: MuJoCo's arm underneath, the simulated EYOU joints on top.

    arm = Arm()
    port = arm.lines["CAN A"].join("controller", hear)     # join before anything is sent: the controller sits at the head of the line
    arm.power(48.0)
    arm.clock.run(1.0)
    arm.angles()                                           # where the arm really is, degrees

Which joint is on which line comes from arm/wiring.toml, each joint's number from arm/buses.toml, shapes and weights from the CAD through sim/model.py.
Whoever controls the arm hangs on the lines and nowhere else: the firmware built for the PC, or a check.

What moves the arm is a stand-in for EYOU's drive: an angle loop and a speed loop, figures below, within the torque its current limit allows. A joint
without drive and brake falls under the arm's weight. The gears are stiff here, and turn without friction (sim/soft_gears.py has an arm whose gears give, stick and turn unevenly; sim/dynamics.py knows how far
the whole arm gives), and nothing gets warm by itself.
"""

from __future__ import annotations

import sys
from pathlib import Path

import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "arm")]

import buses  # noqa: E402
import model as arm_model  # noqa: E402
from can_bus import Clock, Line  # noqa: E402
from eyou_joint import TICK, Joint  # noqa: E402
from power_box import PowerBox  # noqa: E402

ANGLE_LOOP, SPEED_LOOP = 48.0, 200.0        # 1/s: how fast the drive corrects an angle (0x222A as shipped) and a speed (assumed)
BRAKE = 20000.0                             # N·m/rad: a shut brake, about as stiff as the gear in front of it
RATED = 5000                                # mA, each motor's rated current. Any figure will do: the controller asks the joint for it


class _InArm:
    """What a joint's drive and brake do to its axis in the arm."""

    def __init__(self, arm, i, inertia):
        self.arm, self.i, self.warm = arm, i, (25.0, 25.0)
        self.drive = (inertia * SPEED_LOOP * ANGLE_LOOP, inertia * SPEED_LOOP)
        self.most, self.how, self.fell = (np.inf, np.inf), "", False                            # N·m: with its angle falling, and rising
        self.zero = 0.0                                                                         # rad: where it really stands when it says 0. Anything else is a wrong zero
        self.hold()

    angle = property(lambda self: float(self.arm.data.qpos[self.i]) - self.zero, doc="as the joint knows it. Where it really is: Arm.angles()")
    speed = property(lambda self: float(self.arm.data.qvel[self.i]))
    wound = property(lambda self: float(self.arm.data.actuator_force[self.i] + self.arm.data.qfrc_gravcomp[self.i]) / self.arm.about[self.i]["spec"]["stiffness"] if self.how != "loose" else 0.0,
                     doc="rad by which the push in its gear would wind it up: the gear itself is stiff here")
    torque = property(lambda self: float(self.arm.data.actuator_force[self.i] + self.arm.data.qfrc_gravcomp[self.i]) if self.how == "driven" else 0.0)

    def _gains(self, stiff, damp):
        m = self.arm.model
        m.actuator_gainprm[self.i, 0], m.actuator_biasprm[self.i, 1], m.actuator_biasprm[self.i, 2] = stiff, -stiff, -damp

    def follow(self, angle, most):
        """most = N·m, one figure, or two: with the angle falling, and rising."""
        self.arm.data.ctrl[self.i], self.most = angle + self.zero, most if isinstance(most, tuple) else (most, most)
        if self.how != "driven":
            self.how = "driven"
            self._gains(*self.drive)

    def loose(self):
        self.how, self.fell = "loose", True
        self._gains(0.0, 0.0)

    def hold(self):
        self.how, self.most = "held", (np.inf, np.inf)
        self.arm.data.ctrl[self.i] = self.arm.data.qpos[self.i]
        self._gains(BRAKE, self.drive[1])


class Arm:
    def __init__(self, start=None, made=None, **model):
        """start = the six angles it lies at when it is switched on, degrees. made = a MuJoCo model whose first six joints are the arm's. Without it the rest goes to
        sim/model.py: a tool, things on the bench."""
        self.clock = Clock()
        self.model, self.data = (made, mujoco.MjData(made)) if made else arm_model.load_model(**{"fitted": arm_model.bought.AS_DRAWN, **model})
        m, d = self.model, self.data
        m.opt.timestep = TICK
        m.opt.integrator = mujoco.mjtIntegrator.mjINT_IMPLICITFAST
        self.about = buses.joints()
        n = len(self.about)
        m.dof_damping[:n], m.dof_armature[:n] = 0.0, [j["spec"]["rotor_inertia"] for j in self.about]
        m.actuator_ctrllimited[:n], m.actuator_forcelimited[:n] = 0, 1
        d.qpos[:n] = 0.0
        mujoco.mj_forward(m, d)
        inertia = np.zeros((m.nv, m.nv))
        mujoco.mj_fullM(m, d, inertia)                                      # stretched out: the most each axis ever turns
        d.qpos[:n] = np.radians(start if start is not None else np.mean([j["limit"] for j in self.about], axis=1))
        mujoco.mj_forward(m, d)
        self.motors = [_InArm(self, i, inertia[i, i]) for i in range(n)]
        self.lines, self.joints = {name: Line(self.clock, name) for name in sorted({j["line"] for j in self.about})}, []
        self.box = PowerBox(self)
        self.beside = []                                                    # what else hangs on the 48 V (sim/own_boards.py)
        self.hit = set()
        self.clock.every(TICK, self._step, first=TICK)

    def fit_joints(self):
        """The joints take their places on the lines, behind whoever has joined by now."""
        for j, motor in zip(self.about, self.motors):
            self.joints.append(Joint(self.clock, self.lines[j["line"]], j["node"], motor, (j["motor_torque"], RATED), j["geared"], j["name"], steps_motor=False))

    def power(self, volts):
        if not self.joints:
            self.fit_joints()
        self.box.powered(volts)
        for j in [*self.joints, *self.beside]:
            j.power(volts)

    def angles(self):
        return np.degrees(self.data.qpos[: len(self.motors)])

    def _step(self):
        m, d = self.model, self.data
        for i, motor in enumerate(self.motors):
            weight = d.qfrc_gravcomp[i]                                     # the model takes the arm's weight off the joints: count it as the drive's, or let it act
            m.actuator_forcerange[i] = np.clip((-motor.most[0] - weight, motor.most[1] - weight), -1e6, 1e6)
            d.qfrc_applied[i] = -weight if motor.how == "loose" else 0.0
        mujoco.mj_step(m, d)
        self._touches()

    def _touches(self):
        for c in self.data.contact[: self.data.ncon]:
            if c.dist < 0:
                self.hit.add(tuple(sorted(arm_model.thing(self.model.geom(g).name) for g in c.geom)))
