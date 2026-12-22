"""Forward and inverse kinematics of the arm, read from arm/arm.toml.

Units: mm for positions, radians for joint angles. A pose is a 4x4 matrix of the tool face in the
arm's frame (origin on the bench under J1, Z up):
    columns 0..2 = the tool face's own x, y, z directions; column 3 = its centre
    z = the direction a tool points (`out`), x = `up`, y = z cross x
A joint angle is zero in the zero pose and positive right-handed about the joint's `axis`.

    arm = load()
    pose = arm.fk(q)                 # joint angles -> tool-face pose
    solutions = arm.ik(pose)         # tool-face pose -> every set of joint angles that reaches it
                                     # inside the joints' limits (up to 8)

fk() works for any six turning joints. ik() is exact and closed-form, and it relies on the shape of
wrist layout A: J1 upright, J2 and J3 parallel and level, and J4, J5, J6 meeting in one point. load()
checks the description still has that shape and refuses to build a solver if it does not.

Run this file to check ik() against fk() on random poses:  python arm/kinematics.py
"""

from __future__ import annotations

import math
import tomllib
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
ARM_TOML = REPO / "arm" / "arm.toml"


def _unit(v):
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)


def rotation(axis, angle):
    """3x3 rotation by `angle` about the unit vector `axis`."""
    x, y, z = axis
    c, s = math.cos(angle), math.sin(angle)
    k = np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]])
    return np.eye(3) + s * k + (1.0 - c) * (k @ k)


def _about_line(axis, point, angle):
    """4x4 turn by `angle` about the line through `point` along `axis`."""
    t = np.eye(4)
    r = rotation(axis, angle)
    t[:3, :3] = r
    t[:3, 3] = point - r @ point
    return t


def _wrap(angle):
    return (angle + math.pi) % (2.0 * math.pi) - math.pi


@dataclass
class Arm:
    names: list[str]
    axes: np.ndarray      # 6x3 unit vectors, zero pose
    points: np.ndarray    # 6x3 a point on each axis, zero pose, mm
    limits: np.ndarray    # 6x2 radians
    home: np.ndarray      # 4x4 tool-face pose in the zero pose
    # what ik() needs, found by load():
    shoulder: np.ndarray  # where J2's axis crosses J1's
    wrist: np.ndarray     # where J4, J5 and J6 meet, zero pose
    upper: float          # J2's axis to J3's axis
    fore: float           # J3's axis to the wrist centre
    signs: np.ndarray     # +1 or -1 per joint: its axis along (+) or against (-) Z, Y, Y, X, Y, X

    def fk(self, q):
        """Tool-face pose for the joint angles q."""
        t = np.eye(4)
        for axis, point, angle in zip(self.axes, self.points, q):
            t = t @ _about_line(axis, point, angle)
        return t @ self.home

    def with_tool(self, tool_pose):
        """The same arm with a tool on its face. `tool_pose` is the tool's working point as a pose
        in the tool face's own frame (x = up, z = out). fk() and ik() then speak of that point."""
        return replace(self, home=self.home @ np.asarray(tool_pose, dtype=float))

    def working(self, q):
        """True in the posture a job stays in: arm facing the wrist, elbow above the line from
        shoulder to wrist."""
        t1 = _about_line(self.axes[0], self.points[0], q[0])
        t2 = t1 @ _about_line(self.axes[1], self.points[1], q[1])
        t3 = t2 @ _about_line(self.axes[2], self.points[2], q[2])
        elbow = (t2 @ np.append(self.shoulder + [self.upper, 0.0, 0.0], 1.0))[:3]
        wrist = (t3 @ np.append(self.wrist, 1.0))[:3]
        facing = t1[:3, :3] @ np.array([1.0, 0.0, 0.0])
        u, e = wrist - self.shoulder, elbow - self.shoulder
        return bool(u @ facing > 0.0 and (u @ facing) * e[2] - u[2] * (e @ facing) > 0.0)

    def follow(self, poses, start=None):
        """Joint angles for a run of poses, each the working-posture answer nearest the one
        before it. Raises ValueError naming the first pose that has no answer."""
        path, previous = [], start
        for i, pose in enumerate(poses):
            answers = [q for q in self.ik(pose) if self.working(q)]
            if not answers:
                p = pose[:3, 3]
                raise ValueError(f"pose {i} of {len(poses)} is out of reach or past a joint limit: "
                                 f"working point at ({p[0]:.0f}, {p[1]:.0f}, {p[2]:.0f}) mm")
            if previous is None:
                q = min(answers, key=lambda a: float(np.abs(a).max()))
            else:
                q = min(answers, key=lambda a: float(np.abs(a - previous).max()))
            path.append(q)
            previous = q
        return np.array(path)

    def within_limits(self, q, slack=1e-9):
        q = np.asarray(q)
        return bool(np.all(q >= self.limits[:, 0] - slack) and np.all(q <= self.limits[:, 1] + slack))

    def ik(self, pose, respect_limits=True):
        """Every joint-angle set that puts the tool face at `pose`. Empty if out of reach."""
        pose = np.asarray(pose, dtype=float)
        r_target, p_target = pose[:3, :3], pose[:3, 3]
        r_home, p_home = self.home[:3, :3], self.home[:3, 3]
        s1, s2, s3, s4, s5, s6 = self.signs

        # The wrist centre is a fixed point of the tool face: find where it must be.
        wrist = p_target + r_target @ (r_home.T @ (self.wrist - p_home))
        wx, wy = wrist[0] - self.shoulder[0], wrist[1] - self.shoulder[1]
        h = wrist[2] - self.shoulder[2]
        reach = math.hypot(wx, wy)
        if reach < 1e-9:
            return []  # wrist centre on J1's axis: J1 is free, no single answer

        solutions = []
        for front in (True, False):          # arm facing the target, or reaching over backwards
            theta1 = math.atan2(wy, wx) + (0.0 if front else math.pi)
            r = reach if front else -reach
            cos_elbow = (r * r + h * h - self.upper**2 - self.fore**2) / (2.0 * self.upper * self.fore)
            if abs(cos_elbow) > 1.0:
                continue
            for elbow_sign in (1.0, -1.0):   # elbow below or above the line to the wrist
                beta = elbow_sign * math.acos(cos_elbow)
                alpha = math.atan2(h, r) - math.atan2(self.fore * math.sin(beta), self.upper + self.fore * math.cos(beta))
                q1, q2, q3 = s1 * theta1, -s2 * alpha, -s3 * beta
                r_arm = (rotation(self.axes[0], q1) @ rotation(self.axes[1], q2) @ rotation(self.axes[2], q3))
                w = r_arm.T @ r_target @ r_home.T      # = Rx(a) Ry(b) Rx(c)
                sin_b = math.hypot(w[0, 1], w[0, 2])
                for wrist_sign in (1.0, -1.0):
                    if sin_b < 1e-9:                    # J4 and J6 in line: only their sum counts
                        if wrist_sign < 0:
                            continue
                        a, b, c = 0.0, math.atan2(0.0, w[0, 0]), math.atan2(-w[1, 2], w[1, 1])
                    else:
                        b = math.atan2(wrist_sign * sin_b, w[0, 0])
                        a = math.atan2(wrist_sign * w[1, 0], -wrist_sign * w[2, 0])
                        c = math.atan2(wrist_sign * w[0, 1], wrist_sign * w[0, 2])
                    q = np.array([_wrap(v) for v in (q1, q2, q3, s4 * a, s5 * b, s6 * c)])
                    q = self._into_limits(q)
                    if respect_limits and not self.within_limits(q):
                        continue
                    solutions.append(q)
        return solutions

    def _into_limits(self, q):
        """A whole turn more or less is the same pose: use it if it brings a joint inside its limits."""
        q = q.copy()
        for i in range(len(q)):
            for turn in (0.0, 2.0 * math.pi, -2.0 * math.pi):
                if self.limits[i, 0] - 1e-9 <= q[i] + turn <= self.limits[i, 1] + 1e-9:
                    q[i] += turn
                    break
        return q


def load(path: Path = ARM_TOML) -> Arm:
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    joints = data["joint"]
    if len(joints) != 6:
        raise ValueError("the kinematics needs six joints")
    axes = np.array([_unit(j["axis"]) for j in joints])
    points = np.array([j["output_face"] for j in joints], dtype=float)
    limits = np.radians(np.array([j["limit"] for j in joints], dtype=float))

    tool = data["tool_face"]
    z = _unit(tool["out"])
    x = _unit(tool["up"])
    if abs(float(z @ x)) > 1e-9:
        raise ValueError("tool_face: `up` must be square to `out`")
    home = np.eye(4)
    home[:3, 0], home[:3, 1], home[:3, 2], home[:3, 3] = x, np.cross(z, x), z, tool["centre"]

    # The closed-form solver's assumptions, checked against the description.
    X, Y, Z = np.eye(3)
    expected = [Z, Y, Y, X, Y, X]
    signs = np.array([float(a @ e) for a, e in zip(axes, expected)])
    problems = []
    if not np.allclose(np.abs(signs), 1.0, atol=1e-9):
        problems.append("the joint axes are no longer along Z, Y, Y, X, Y, X")
    if abs(points[0][0]) > 1e-9 or abs(points[0][1]) > 1e-9:
        problems.append("J1's axis no longer passes through the origin")
    shoulder = np.array([points[0][0], points[0][1], points[1][2]])
    elbow = np.array([points[2][0], 0.0, points[2][2]])
    wrist = np.array([points[4][0], points[3][1], points[3][2]])
    if abs(points[1][0]) > 1e-9:
        problems.append("J2's axis no longer crosses J1's")
    if abs(elbow[2] - shoulder[2]) > 1e-9 or abs(wrist[2] - shoulder[2]) > 1e-9:
        problems.append("in the zero pose the shoulder, elbow and wrist are no longer level")
    if abs(points[3][1]) > 1e-9 or abs(points[5][1]) > 1e-9 or abs(points[5][2] - points[3][2]) > 1e-9:
        problems.append("J4 and J6 are no longer on one line through J1's plane")
    if abs(points[4][2] - points[3][2]) > 1e-9:
        problems.append("J5's axis no longer crosses J4's")
    if problems:
        raise ValueError("arm.toml no longer has the shape of wrist layout A, which ik() relies on: " + "; ".join(problems))

    return Arm(
        names=[j["name"] for j in joints],
        axes=axes,
        points=points,
        limits=limits,
        home=home,
        shoulder=shoulder,
        wrist=wrist,
        upper=float(elbow[0] - shoulder[0]),
        fore=float(wrist[0] - elbow[0]),
        signs=signs,
    )


def pose(x, z, origin):
    """A 4x4 pose from the directions of its x and z axes (square to each other) and its origin."""
    t = np.eye(4)
    x, z = _unit(x), _unit(z)
    t[:3, 0], t[:3, 1], t[:3, 2], t[:3, 3] = x, np.cross(z, x), z, origin
    return t


def pose_error(a, b):
    """How far two poses are apart: (mm between centres, degrees between orientations)."""
    d = float(np.linalg.norm(a[:3, 3] - b[:3, 3]))
    r = a[:3, :3].T @ b[:3, :3]
    sin = math.sqrt((r[2, 1] - r[1, 2]) ** 2 + (r[0, 2] - r[2, 0]) ** 2 + (r[1, 0] - r[0, 1]) ** 2) / 2.0
    return d, math.degrees(math.atan2(sin, (np.trace(r) - 1.0) / 2.0))


def self_check(samples=2000, seed=1):
    """ik() against fk(): every solution must reproduce the pose, and the angles that made the pose
    must be among the solutions."""
    arm = load()
    rng = np.random.default_rng(seed)
    worst_mm = worst_deg = 0.0
    counts = {}
    missed = 0
    for _ in range(samples):
        q = rng.uniform(arm.limits[:, 0], arm.limits[:, 1])
        pose = arm.fk(q)
        solutions = arm.ik(pose)
        counts[len(solutions)] = counts.get(len(solutions), 0) + 1
        for s in solutions:
            mm, deg = pose_error(arm.fk(s), pose)
            worst_mm, worst_deg = max(worst_mm, mm), max(worst_deg, deg)
        if not any(np.allclose(np.cos(s - q), 1.0, atol=1e-6) for s in solutions):
            missed += 1
    print(f"{samples} random poses inside the joint limits")
    print(f"  worst error of any solution: {worst_mm:.2e} mm, {worst_deg:.2e} deg")
    print(f"  poses whose own joint angles were not among the solutions: {missed}")
    print("  solutions per pose:", dict(sorted(counts.items())))
    ok = worst_mm < 1e-6 and worst_deg < 1e-6 and missed == 0
    print("Verdict:", "pass" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    raise SystemExit(0 if self_check() else 1)
