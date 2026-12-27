"""The powder job: the trickler fills the cup on the scale, the arm takes the cup by its handle, pours it into a shell through a funnel or back
into the powder hopper, puts the cup back and lets go.

    python sim/apps/trickler.py ten                     charges ten shells, one after the other, and says where every kernel went
    python sim/apps/trickler.py ten --out=out/shells    writes them as well, each to <folder>/charge shell <n>/path.npz
    python sim/apps/trickler.py 3                       only shell 3
    python sim/apps/trickler.py hopper                  a charge that came out too big: back into the hopper. --out= writes it as "overcharge"
    python sim/apps/trickler.py 3 --view                in MuJoCo's viewer
    python sim/apps/trickler.py 8 --from-rest           the arm comes from its rest first; --to-rest: it goes back there at the end. Between two charges it stays at the scale, so ten begin and
                                                        end at the rest by themselves
    python sim/apps/trickler.py ten --plan              the plans' checks only
    python sim/apps/trickler.py where                   how far from J1 each station can stand

The bench is described in trickler.toml, the shells and their funnels in shell_tray.toml, next to this file. Change positions there.

Two layers:
  1. The plan: the path as joint angles, checked for reach, joint limits, joint speed and for anything touching anything. As exact as the
     simulator's shapes are. Here the cup is drawn fixed in the gripper.
  2. The run: the same joint targets sent to the simulated joints. The cup is a loose object standing on the scale; loose balls fall into it for
     powder; the gripper's two fingers close on its handle and hold it by friction. Counted at the end: where the balls are, how far the cup
     slipped in the fingers, and how far from its place it was put back.
     A direction, not a measurement: balls roll more easily than powder kernels, and the grip depends on friction values that are guesses.
Each shell is a run of its own: the cup stands on its place and all shells are empty. So a cup put back a little off is not carried on to the next.

For the film:
    m, d = scene()          the arm, touch probe and gripper with their holders, the powder machine, the ten shells and the cup; without powder.
                            scene_xml() is its text
    place(m, d, row)        everything as it is in one row of a path.npz: a dictionary with the file's columns
"""

from __future__ import annotations

import math
import sys
import time
import tomllib
from pathlib import Path

import mujoco
import mujoco.viewer
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("sim/apps", "sim", "CAD", "arm")) if p not in sys.path]

import bought  # noqa: E402
import kinematics  # noqa: E402
from looked import until  # noqa: E402
import model as arm_model  # noqa: E402
import motion  # noqa: E402
import shapes  # noqa: E402
import shell_tray  # noqa: E402
import tool_change  # noqa: E402
from workers import side_by_side  # noqa: E402

CFG = tomllib.loads(Path(__file__).with_suffix(".toml").read_text(encoding="utf-8"))
CUP, GRIP, PAN, HOPPER, POUR, POWDER, TRICKLE = (CFG[k] for k in ("cup", "gripper", "pan", "hopper", "pour", "powder", "trickle"))

TOOL = {"gripper", "moving fingers", "wired camera"}  # from arm/bought.toml
FINGERS = bought.boxes("gripper, finger")      # closed on the handle, in the gripper's frame
if abs(2 * FINGERS["gripper, finger +"][0][1] - CUP["handle_w"]) > .01:
    raise SystemExit("the gripper's fingers in arm/bought.toml do not close on a handle as wide as trickler.toml's")
TURNED = bought.on_tool_face("gripper")        # the gripper sits turned on the tool face
FRONT = bought.from_tool_face("gripper, finger +, carrier", {"gripper"})     # the fingers stand on this
CUP_R = CUP["outer_d"] / 2
HANDLE_NEAR = CUP_R - 4.0                      # the handle starts this far from the cup's axis
HANDLE_TIP = HANDLE_NEAR + CUP["handle_len"]   # and ends this far from it
CUP_OUT = FRONT + GRIP["hold"] + HANDLE_TIP         # the held cup's axis, along `out` from the tool face
RIM = np.array([CUP["height"] / 2, 0.0, CUP_OUT])   # centre of the held cup's rim, gripper's frame
HOPPER_RIM_Z = HOPPER["bottom_z"] + HOPPER["height"]
SHELLS = {s.number: s for s in shell_tray.SHELLS}
SIM_STEP = 0.001
STILL = 0.2                         # mm: a kernel that moves less in a tenth of a second lies where it is counted
AT_ONCE = 10                                # processes
ROW = 0.02                                  # seconds from row to row in a path.npz
DARK, ORANGE = "0.25 0.25 0.28 1", "0.85 0.5 0.1 1"
PAN_AT = math.atan2(PAN["centre"][1], PAN["centre"][0])       # the way from J1 to the cup
AWAY, LEFT = np.array([math.cos(PAN_AT), math.sin(PAN_AT), 0.0]), np.array([-math.sin(PAN_AT), math.cos(PAN_AT), 0.0])
GRIPPY = f'friction="{GRIP["friction"]} 0.02 0.001" condim="4"'


def on_bench(p):
    """A point of the powder machine's own frame, in the arm's."""
    return np.array([*PAN["centre"], 0.0]) + p[0] * AWAY + p[1] * LEFT + np.array([0.0, 0.0, p[2]])


HOPPER_AT = on_bench([HOPPER["behind"], 0.0, 0.0])[:2]


def tool_pose():
    """The working point: the centre of the held cup's rim, axes as the gripper's."""
    t = np.eye(4)
    t[:3, 3] = RIM
    return TURNED @ t


def turned(text):
    """Shapes given in the gripper's frame, for the tool face."""
    x, y = TURNED[:3, 0], TURNED[:3, 1]
    return (f'<body name="gripper frame" gravcomp="1" xyaxes="{x[0]:.6f} {x[1]:.6f} {x[2]:.6f} {y[0]:.6f} {y[1]:.6f} {y[2]:.6f}">\n{text}</body>\n')


def cup_shapes(bottom, axis, handle_dir, name="cup"):
    """The cup's wall, floor and handle. `bottom` is the centre of its underside, `axis` points
    to its rim, `handle_dir` is the way the handle sticks out. All in the frame it is placed in;
    both directions must lie along that frame's axes, since the handle is a box."""
    bottom, axis, handle_dir = (np.array(v, float) for v in (bottom, axis, handle_dir))
    side = np.cross(axis, handle_dir)
    inner = CUP["outer_d"] - 2 * CUP["wall"]
    foot, thin = CUP["foot"], 0.5
    text = shapes.wall(f"{name} wall", bottom + foot * axis, axis, CUP["height"] - foot, inner, inner, CUP["wall"], sides=24, rgba="0.85 0.5 0.1 0.55")
    for i in range(round(foot / thin)):                # the foot's slope in steps. Every disc reaches up to the floor, or nearly: a kernel would go through a thin one
        text += shapes.cylinder(f"{name} floor {i}", bottom + i * thin * axis, bottom + (foot - 0.05 * i) * axis, CUP["outer_d"] - 2 * (foot - i * thin), rgba=ORANGE)
    mid = bottom + CUP["height"] / 2 * axis
    corner = CUP["handle_h"] / 2 * axis + CUP["handle_w"] / 2 * side
    a, b = mid + HANDLE_NEAR * handle_dir - corner, mid + HANDLE_TIP * handle_dir + corner
    text += shapes.box(f"{name} handle", np.minimum(a, b), np.maximum(a, b), rgba=ORANGE, mass=CUP["handle_mass"], more=GRIPPY)
    return text


def finger_box(sign, opening):
    """One finger, in the gripper's frame, standing `opening` mm off the handle's side."""
    off = np.array([0.0, sign * opening, 0.0])
    return "".join(shapes.box(name.removeprefix("gripper, "), low + off, high + off, rgba=DARK, mass=mass, more=GRIPPY)
                   for name, (low, high, mass) in FINGERS.items() if name.startswith(f"gripper, finger {'+' if sign > 0 else '-'}"))


def tool_xml_fixed_cup():
    """For the plan's checks: the gripper closed, with the cup drawn fixed in it."""
    return turned(finger_box(1, 0.0) + finger_box(-1, 0.0)
                  + cup_shapes([-CUP["height"] / 2, 0.0, CUP_OUT], [1, 0, 0], [0, 0, -1]))


def tool_xml_fingers():
    """For the run: the gripper with two sliding fingers, open."""
    text = ""
    for sign in (1, -1):
        name = "finger +" if sign > 0 else "finger -"
        text += (f'<body name="{name}" gravcomp="1">\n'
                 f'  <joint name="{name}" type="slide" axis="0 {-sign} 0" range="0 {(GRIP["opening"] + 6) / 1000}" damping="1"/>\n'
                 f'  {finger_box(sign, GRIP["opening"])}</body>\n')
    return turned(text)


PAST = 5.0            # mm the fingers are asked to go past the handle: that times their stiffness is the grip's force
# the pinion between their racks lets neither jaw move without the other
FINGER_MOTORS = ('<actuator>\n' + "".join(
    f'  <position name="{n} target" joint="{n}" kp="{1000 * GRIP["force"] / PAST}" kv="30" ctrlrange="0 {(GRIP["opening"] + 6) / 1000}"/>\n'
    for n in ("finger +", "finger -")) + '</actuator>\n<equality><joint joint1="finger +" joint2="finger -" polycoef="0 1 0 0 0"/></equality>\n')


def world_xml():
    """The powder machine and the shells, in bodies of their own: MuJoCo then also tests them against the arm's first link."""
    text = "".join(shapes.box(b["name"], *b["box"], rgba=b["colour"]) for b in CFG["machine"])
    foot = CUP["outer_d"] - 2 * CUP["foot"] + 2 * PAN["air"]
    text += shapes.wall("cup base, rim", [0, 0, PAN["cup_bottom_z"]], [0, 0, 1], PAN["recess"], foot, foot + 2 * PAN["recess"], 1.0, sides=24, rgba="0.3 0.3 0.33 1")
    text += shapes.wall("hopper", [HOPPER["behind"], 0, HOPPER["bottom_z"]], [0, 0, 1], HOPPER["height"], HOPPER["inner_d"], HOPPER["inner_d"], 2.0, rgba="0.6 0.75 0.9 0.4")
    return f'<body name="stations" {machine_frame(0.0)}>\n{text}</body>\n' + shell_tray.xml()


def machine_frame(z):
    x, y = PAN["centre"]
    return (f'pos="{x / 1000:.6g} {y / 1000:.6g} {z / 1000:.6g}" xyaxes="{AWAY[0]:.6f} {AWAY[1]:.6f} 0 {LEFT[0]:.6f} {LEFT[1]:.6f} 0"')


def standing_cup_xml(loose=""):
    """The cup standing on the scale, its handle towards J1. Its own frame: z up its axis, x away from J1."""
    return f'<body name="cup" {machine_frame(PAN["cup_bottom_z"])}>{loose}\n' + cup_shapes([0, 0, 0], [0, 0, 1], [-1, 0, 0]) + '</body>\n'


def kernels_waiting(count):
    """Where the kernels are before they fall: inside the trickler's front body, not touching each other."""
    low, high = np.array(next(b for b in CFG["machine"] if b["name"] == "trickler, front body")["box"])
    pitch = POWDER["diameter"] * 1.2
    grid = np.stack(np.meshgrid(*(np.arange(a + pitch, b - pitch, pitch) for a, b in zip(low, high)), indexing="ij"), axis=-1)
    grid = grid.transpose(2, 0, 1, 3).reshape(-1, 3)            # the lowest first
    return [on_bench(p) for p in grid[:count]]


def heading(xy):
    return math.degrees(math.atan2(xy[1], xy[0]))


def pour_start_z(target_rim_z):
    """Height of the cup's rim when it stands upright over a target, about to pour: the cup's
    bottom clears the target's rim."""
    return target_rim_z + POUR["clearance"] + CUP["height"]


def goal(target):
    """What is poured into: its middle, the height of its rim, and which way the arm reaches for it, in degrees from X. The shells are where the arm
    has found them by touch. It reaches square to their rows: then the powder falls along the row, and the fingers come in between the same
    neighbours for all of a row."""
    if target == "hopper":
        return np.array(HOPPER_AT), HOPPER_RIM_Z, heading(HOPPER_AT)
    shell = shell_tray.found()[target - 1]
    return np.array([shell.x, shell.y]), shell.rim, heading(shell_tray.found_frame()[2])


def pour_station(target):
    """Where the cup's rim centre must be, and which way the arm reaches, to pour into `target`."""
    centre, rim_z, h = goal(target)
    h = math.radians(h)
    pour_dir = POUR["side"] * np.array([math.sin(h), -math.cos(h)])     # the tool face's y, on the bench
    lip = centre - POUR["lead"] * pour_dir
    rim = lip - CUP_R * pour_dir
    return np.array([rim[0], rim[1], pour_start_z(rim_z)]), math.degrees(h)


def tilted(carry_pose, angle_deg):
    """The carry pose turned about the cup's lip (the point of the rim on the pouring side), and
    lowered as it turns, so that the cup's lowest point stays the same height above the target:
    upright, that point is the cup's bottom; past level, it is the lip."""
    pivot = np.array([0.0, POUR["side"] * CUP_R, 0.0])
    turn = np.eye(4)
    turn[:3, :3] = kinematics.rotation(np.array([0.0, 0.0, 1.0]), math.radians(POUR["side"] * angle_deg))
    turn[:3, 3] = pivot - turn[:3, :3] @ pivot
    pose = carry_pose @ turn
    pose[2, 3] -= CUP["height"] * (1.0 - max(0.0, math.cos(math.radians(angle_deg))))
    return pose


def plan(target):
    """The whole cycle as poses of the held cup's rim centre, every motion.DT seconds.
    Returns (poses, marks) where marks names the index at which each phase starts."""
    pan_rim = np.array([*PAN["centre"], PAN["cup_bottom_z"] + CUP["height"]])
    pour_rim, pour_heading = pour_station(target)
    pan_heading = math.degrees(PAN_AT)
    speed = POUR["carry_speed"]
    poses, marks = [], {}

    def hold(name, point, head, seconds):
        marks[name] = len(poses)
        poses.extend(motion.upright_poses([point] * motion.steps(seconds), [head] * motion.steps(seconds)))

    def move(name, p0, h0, p1, h1, speed=speed):
        """Carry the cup upright from p0 to p1: radius, bearing and height each go evenly."""
        r0, r1 = math.hypot(p0[0], p0[1]), math.hypot(p1[0], p1[1])
        b0, b1 = math.atan2(p0[1], p0[0]), math.atan2(p1[1], p1[0])
        length = max(np.linalg.norm(np.array(p1) - p0), abs(b1 - b0) * max(r0, r1), 1.0)
        marks[name] = len(poses)
        pts, heads = [], []
        for s in motion.ease(motion.steps(1.5 * length / speed)):
            r, b = r0 + (r1 - r0) * s, b0 + (b1 - b0) * s
            pts.append([r * math.cos(b), r * math.sin(b), p0[2] + (p1[2] - p0[2]) * s])
            heads.append(h0 + (h1 - h0) * s)
        poses.extend(motion.upright_poses(pts, heads))

    up = np.array([0.0, 0.0, PAN["up"]])
    clear_of_handle = pan_rim - GRIP["retreat"] * AWAY
    outside = pan_rim + up - PAN["out"] * AWAY                          # in front of the trickler: from here the cup can go anywhere
    above = np.array([*outside[:2], max(outside[2], pour_rim[2])])
    if target != "hopper":                              # past the front of the block and in from there: a kernel that hangs on the cup's outside
        o, across, away = shell_tray.found_frame()            # must not fall into a shell on the way
        front = -shell_tray.TRAY["rows"] * shell_tray.TRAY["pitch"] / 2 - CUP_R - POUR["front"]
        before = np.array([*(o + ((pour_rim[:2] - o) @ across) * across + front * away), pour_rim[2]])

    hold("trickle", clear_of_handle, pan_heading, TRICKLE["seconds"] + TRICKLE["settle"])
    move("approach", clear_of_handle, pan_heading, pan_rim, pan_heading)
    hold("close", pan_rim, pan_heading, 0.8)
    move("lift", pan_rim, pan_heading, pan_rim + up, pan_heading, POUR["seat_speed"])
    hold("lifted", pan_rim + up, pan_heading, POUR["pause"])
    move("out", pan_rim + up, pan_heading, outside, pan_heading)
    if above[2] > outside[2] + 1.0:
        move("rise", outside, pan_heading, above, pan_heading)
    if target == "hopper":
        move("carry", above, pan_heading, pour_rim, pour_heading)
    else:
        move("carry", above, pan_heading, before, pour_heading)
        move("over", before, pour_heading, pour_rim, pour_heading)
    carry = motion.upright_poses([pour_rim], [pour_heading])[0]
    marks["tilt"] = len(poses)
    poses.extend(tilted(carry, POUR["tilt"] * s) for s in motion.ease(motion.steps(POUR["tilt_seconds"])))
    marks["hold"] = len(poses)
    poses.extend([tilted(carry, POUR["tilt"])] * motion.steps(POUR["hold_seconds"]))
    marks["untilt"] = len(poses)
    poses.extend(tilted(carry, POUR["tilt"] * (1 - s)) for s in motion.ease(motion.steps(POUR["tilt_seconds"])))
    if target == "hopper":
        move("carry back", pour_rim, pour_heading, above, pan_heading)
    else:
        move("back", pour_rim, pour_heading, before, pour_heading)
        move("carry back", before, pour_heading, above, pan_heading)
    if above[2] > outside[2] + 1.0:
        move("sink", above, pan_heading, outside, pan_heading)
    move("in", outside, pan_heading, pan_rim + up, pan_heading)
    hold("inside", pan_rim + up, pan_heading, POUR["pause"])
    move("set down", pan_rim + up, pan_heading, pan_rim, pan_heading, POUR["seat_speed"])
    hold("standing", pan_rim, pan_heading, POUR["pause"])
    hold("open", pan_rim, pan_heading, 0.8)
    move("retreat", pan_rim, pan_heading, clear_of_handle, pan_heading)
    hold("end", clear_of_handle, pan_heading, 0.5)
    return poses, marks


def touching(model, data, deeper_than=0.2):
    """Pairs of shapes overlapping by more than `deeper_than` mm."""
    pairs = set()
    for c in data.contact[: data.ncon]:
        if c.dist * 1000.0 < -deeper_than:
            pairs.add((arm_model.thing(model.geom(c.geom1).name), arm_model.thing(model.geom(c.geom2).name)))
    return pairs


def from_rest(q):
    """The way from where every motion of the arm begins and ends to the joint angles `q` in front of the cup. As a motion of tool_change.py."""
    gripper = tool_change.TOOLS.index("gripper")
    rise = tool_change.Motion(np.degrees(q), gripper).line([0.0, 0.0, GRIP["above"]], POUR["carry_speed"])
    way = tool_change.Motion(tool_change.REST_DEG, gripper).joints(rise.rows[-1])
    back = rise.rows[-2::-1]
    way.rows, way.tools, way.rings = way.rows + back, way.tools + [gripper] * len(back), way.rings + way.rings[-1:] * len(back)
    return way


def often(way):
    """The joint angles of such a motion every motion.DT seconds."""
    rows = np.radians(way.rows)
    at = np.arange(0, (len(rows) - 1) * tool_change.DT + 1e-9, motion.DT)
    return np.column_stack([np.interp(at, np.arange(len(rows)) * tool_change.DT, column) for column in rows.T])


def check_plan(target, first=False, last=False):
    """Layer 1. `first` and `last`: the arm comes from its resting place, and goes back there.
    Returns (joint path, marks, what is wrong, how near each joint comes to its allowed speed)."""
    arm = kinematics.load().with_tool(tool_pose())
    poses, marks = plan(target)
    try:
        path = arm.follow(poses)
    except ValueError as e:
        return None, marks, [f"reach and joint limits: {e}"], ""
    outside = []
    if first or last:                                  # it passes the tool holders, which stand in the film's scene only. One way, there and back
        there = from_rest(path[0])
        for opening, fingers in ((0.0, "closed"), (GRIP["opening"], "open")):
            outside += [f"between rest and scale, fingers {fingers}: {w}" for w in tool_change.check(there, "to the scale", "touched", scene, opening=opening)[0]]
    if first:
        way = often(there)
        path, marks = np.vstack([way[:-1], path]), {n: i + len(way) - 1 for n, i in marks.items()}
    marks["to rest"] = len(path)
    if last:
        path = np.vstack([path, often(there)[::-1][1:]])
    lines, speed_ok = motion.speed_report(path, arm.names)
    wrong = [] if speed_ok else ["a joint turns too fast"]
    open_fingers = turned(finger_box(1, GRIP["opening"]) + finger_box(-1, GRIP["opening"]))
    pairs = set()
    for tool, cup, part in ((tool_xml_fixed_cup(), "", path[marks["close"]: marks["open"]]),            # the cup in the gripper
                            (open_fingers, standing_cup_xml(), np.vstack((path[: marks["close"]], path[marks["open"]:])))):     # coming and going
        model, data = arm_model.load_model(tool=tool, world=world_xml() + cup, extra=shell_tray.assets(), fitted=TOOL)
        for q in part[::2]:
            data.qpos[:6] = q
            mujoco.mj_kinematics(model, data)
            mujoco.mj_collision(model, data)
            pairs |= touching(model, data)
    return path, marks, wrong + outside + [f"{a} touches {b}" for a, b in sorted(pairs)], "\n".join(lines)


def where_powder_went(cup, powder):
    """Counts the kernels by where they lie: `cup` is its place (mm) and quaternion, `powder` their middles in mm. The shells and funnels by number."""
    turn = np.zeros(9)
    mujoco.mju_quat2Mat(turn, cup[3:])
    own = (powder - cup[:3]) @ turn.reshape(3, 3)
    in_cup = (np.hypot(own[:, 0], own[:, 1]) < CUP_R) & (own[:, 2] > 0) & (own[:, 2] < CUP["height"] + 1)
    in_hopper = (np.hypot(*(powder[:, :2] - HOPPER_AT).T) < HOPPER["inner_d"] / 2 + 1) & (powder[:, 2] > HOPPER["bottom_z"] - 2) & (powder[:, 2] < HOPPER_RIM_Z + 2)
    tray = shell_tray.where(powder)
    counts = {}
    for c, h, n in zip(in_cup, in_hopper, tray):
        place_ = "the cup" if c else "the hopper" if h else f"shell {n}" if 1 <= n <= 10 else f"the funnel of shell {n - 10}" if n > 10 else "beside"
        counts[place_] = counts.get(place_, 0) + 1
    return counts


def run(target, path, marks, view=False):
    """Layer 2. Returns (results, the rows for a path.npz)."""
    arm = kinematics.load().with_tool(tool_pose())
    count = round(POWDER["count"] * (TRICKLE["over"] if target == "hopper" else 1.0))
    extra = (f'<option timestep="{SIM_STEP}" integrator="implicitfast" solver="CG" cone="elliptic" impratio="10"/>\n' + FINGER_MOTORS + shell_tray.assets())
    world = world_xml() + standing_cup_xml("<freejoint/>") + shapes.loose_balls("powder", kernels_waiting(count), POWDER["diameter"])
    model, data = arm_model.load_model(tool=tool_xml_fingers(), world=world, extra=extra, fitted=TOOL)
    grains = [b for b in range(model.nbody) if model.body(b).name.startswith("powder")]
    for g in range(model.ngeom):                       # stiff contact for small, light things
        if model.geom_bodyid[g] in grains or model.body(model.geom_bodyid[g]).name.startswith("finger"):
            model.geom_solref[g] = [4 * SIM_STEP, 1.0]
            model.geom_priority[g] = 1
        if model.geom(g).name.startswith(("cup floor", "cup base")):
            model.geom_friction[g, 0] = PAN["friction"]
    at = np.array([model.jnt_qposadr[model.body_jntadr[b]] for b in grains])
    speed_at = np.array([model.jnt_dofadr[model.body_jntadr[b]] for b in grains])
    shape = np.array([model.body_geomadr[b] for b in grains])
    for k in range(3):                                 # what stops a rolling kernel; how it falls and slides stays as it is
        model.dof_damping[speed_at + 3 + k] = 1.4 * model.body_mass[grains] * (POWDER["diameter"] / 2000.0) ** 2 / POWDER["rolls"]
    model.body_gravcomp[grains] = 1.0                  # a waiting kernel hangs still and touches nothing
    model.geom_contype[shape] = model.geom_conaffinity[shape] = 0
    cup_at = model.jnt_qposadr[model.body_jntadr[model.body("cup").id]]
    jaws_at = [model.jnt_qposadr[model.joint(n).id] for n in ("finger +", "finger -")]

    points = np.arange(len(path))                      # the fingers open and close over half a second: a step would throw them through the handle
    ramp = lambda mark: np.clip((points - marks[mark]) / 50.0, 0.0, 1.0)
    on_handle, squeeze = GRIP["opening"] / 1000.0, (GRIP["opening"] + PAST) / 1000.0
    jaws = squeeze * (ramp("close") - ramp("open"))
    if marks["trickle"]:                               # without power the springs keep the fingers closed: that is how the arm comes and goes
        jaws += on_handle * (1.0 - np.clip(points / 50.0, 0.0, 1.0))
    if len(path) > marks["to rest"]:
        jaws += on_handle * np.clip((points - len(path) + 51) / 50.0, 0.0, 1.0)

    data.qpos[:6] = data.ctrl[:6] = path[0]
    data.qpos[jaws_at] = data.ctrl[6:8] = jaws[0]
    mujoco.mj_forward(model, data)
    cup = lambda: np.concatenate([data.qpos[cup_at:cup_at + 3] * 1000.0, data.qpos[cup_at + 3:cup_at + 7]])
    powder = lambda: data.qpos[at[:, None] + np.arange(3)] * 1000.0

    def rim():
        """The loose cup's rim centre (mm) and its axis."""
        turn = np.zeros(9)
        mujoco.mju_quat2Mat(turn, cup()[3:])
        return cup()[:3] + CUP["height"] * turn[2::3], turn[2::3]

    chance = np.random.default_rng(target if target != "hopper" else 0)
    begins = marks["trickle"] * motion.DT
    falls = begins + np.sort(chance.uniform(0.0, TRICKLE["seconds"], len(grains)))
    fallen = 0
    per_point, per_row = int(round(motion.DT / SIM_STEP)), int(round(ROW / motion.DT))
    viewer = mujoco.viewer.launch_passive(model, data) if view else None
    rim_start, slip_ref = rim()[0], None
    worst_lag = slip = 0.0
    rows = {n: [] for n in ("q", "opening_mm", "cup", "powder_mm")}

    def record():
        rows["q"].append(np.degrees(data.qpos[:6]))
        rows["opening_mm"].append(GRIP["opening"] - 1000.0 * data.qpos[jaws_at].mean())
        rows["cup"].append(cup())
        rows["powder_mm"].append(powder().astype(np.float32))

    record()
    for i in range(len(path) - 1):
        for k in range(per_point):
            data.ctrl[:6] = path[i] + (path[i + 1] - path[i]) * (k / per_point)
            data.ctrl[6:8] = jaws[i] + (jaws[i + 1] - jaws[i]) * (k / per_point)
            while fallen < len(grains) and data.time >= falls[fallen]:
                a, r = chance.uniform(0, 2 * math.pi), TRICKLE["wide"] * math.sqrt(chance.uniform())
                data.qpos[at[fallen]:at[fallen] + 3] = on_bench(np.array(TRICKLE["from"]) + [r * math.cos(a), r * math.sin(a), 0.0]) / 1000.0
                data.qvel[speed_at[fallen] + 2] = -TRICKLE["fall"]
                model.body_gravcomp[grains[fallen]] = 0.0
                model.geom_contype[shape[fallen]] = model.geom_conaffinity[shape[fallen]] = 1
                fallen += 1
            mujoco.mj_step(model, data)
        worst_lag = max(worst_lag, float(np.degrees(np.abs(data.qpos[:6] - path[i + 1]).max())))
        if marks["lift"] <= i < marks["open"]:           # how far the cup moves in the fingers
            offset = arm.fk(data.qpos[:6])
            in_tool = offset[:3, :3].T @ (rim()[0] - offset[:3, 3])
            slip_ref = in_tool if slip_ref is None else slip_ref
            slip = max(slip, float(np.linalg.norm(in_tool - slip_ref)))
        if (i + 1) % per_row == 0 or i == len(path) - 2:
            record()
        if viewer:
            if not viewer.is_running():
                break
            viewer.sync()
    while viewer and viewer.is_running():
        viewer.sync()
        time.sleep(0.05)
    lay = powder()
    for _ in until("every kernel lies still, so that it can be counted", 100):      # tenths of a second after the arm is at rest
        for _ in range(round(0.1 / SIM_STEP)):
            mujoco.mj_step(model, data)
        moved, lay = float(np.linalg.norm(powder() - lay, axis=1).max()), powder()
        if moved < STILL:
            break
    rim_end, axis_end = rim()
    rows = {n: np.array(v) for n, v in rows.items()}
    rows["t_s"] = np.minimum(np.arange(len(rows["q"])) * ROW, (len(path) - 1) * motion.DT)
    counts = where_powder_went(cup(), powder())
    right = "the hopper" if target == "hopper" else f"shell {target}"
    return dict(counts=counts, landed=counts.get(right, 0) / len(grains),
                wrong=sum(n for place_, n in counts.items() if place_ != right and place_.startswith("shell")),
                slip=slip, put_back=float(np.linalg.norm(rim_end - rim_start)), lean=math.degrees(math.acos(max(-1.0, min(1.0, float(axis_end[2]))))),
                lag=worst_lag, seconds=float(rows["t_s"][-1])), rows


# ---- for the film

def save(target, rows, folder):
    """One charge as a path.npz, for sim/apps/film.py."""
    n = len(rows["t_s"])
    middle, rim_z, _ = goal(target)
    mouth = np.array([*middle, rim_z - 15.0])
    look = rows["cup"][:, :3] + [0.0, 0.0, CUP["height"] / 2]          # the close view follows the cup, and looks at what it is poured into meanwhile
    near = np.linalg.norm(look - mouth, axis=1)
    share = np.clip((120.0 - near) / 60.0, 0.0, 1.0)[:, None]
    look = look + share * (mouth - look)
    soft = np.ones(25) / 25                                            # half a second
    look = np.column_stack([np.convolve(np.pad(c, 12, "edge"), soft, "valid") for c in look.T])
    name, caption = (("overcharge", "Too much powder: back into the hopper") if target == "hopper" else
                     (f"charge shell {target}", f"Shell {target} of {len(SHELLS)}, trickling shortened"))
    file = Path(folder).resolve() / name / "path.npz"
    file.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(file, t_s=rows["t_s"], **{f"J{k + 1}_deg": rows["q"][:, k] for k in range(6)}, tool=np.full(n, tool_change.TOOLS.index("gripper")),
                        tool_names=np.array(tool_change.TOOLS), ring_deg=np.zeros(n), opening_mm=rows["opening_mm"], cup=rows["cup"], powder_mm=rows["powder_mm"],
                        kernel_mm=POWDER["diameter"], look_at_mm=look, scene="trickler", caption=caption)


def scene_xml(skin="seen"):
    return tool_change.scene_xml(world_xml() + shell_tray.outline_xml() + standing_cup_xml("<freejoint/>"), skin, ("touch probe", "gripper"), False, shell_tray.assets())


def scene(skin="seen"):
    model = mujoco.MjModel.from_xml_string(scene_xml(skin))
    return model, mujoco.MjData(model)


def place(model, data, row):
    tool_change.place(model, data, [row[f"J{k}_deg"] for k in range(1, 7)], int(row["tool"]), float(row.get("ring_deg", 0.0)), float(row.get("opening_mm", 0.0)))
    if "cup" in row:                                   # without it the cup stands where the scene has it
        at = model.jnt_qposadr[model.body_jntadr[model.body("cup").id]]
        data.qpos[at:at + 3], data.qpos[at + 3:at + 7] = np.asarray(row["cup"][:3]) / 1000.0, row["cup"][3:]
        mujoco.mj_kinematics(model, data)


def where():
    """How far from J1 each station can stand, on its own, at the heights in trickler.toml."""
    arm = kinematics.load().with_tool(tool_pose())
    model, data = arm_model.load_model(tool=tool_xml_fixed_cup(), fitted=TOOL)

    def ok(poses):
        try:
            path = arm.follow(poses)
        except ValueError:
            return False
        for q in path[:: max(1, len(path) // 40)]:
            data.qpos[:6] = q
            mujoco.mj_kinematics(model, data)
            mujoco.mj_collision(model, data)
            if touching(model, data):
                return False
        return True

    def band(poses_at):
        good = [r for r in range(100, 801, 10) if ok(poses_at(float(r)))]
        return f"{good[0]} to {good[-1]} mm" if good else "nowhere"

    def pan_poses(r):
        rim = [r, 0.0, PAN["cup_bottom_z"] + CUP["height"]]
        return motion.upright_poses([[r - GRIP["retreat"], 0.0, rim[2]], rim, [r - PAN["out"], 0.0, rim[2] + PAN["up"]]], [0.0] * 3)

    def pour_poses(rim_z):
        def at(r):
            carry = motion.upright_poses([[r, 0.0, rim_z]], [0.0])[0]
            return [tilted(carry, a) for a in np.linspace(0.0, POUR["tilt"], 26)]
        return at

    print("How far from J1 each station can stand (distance to the cup's centre; no other objects):")
    print(f"  the pan, cup's rim {PAN['cup_bottom_z'] + CUP['height']:.0f} mm up, and {PAN['out']:.0f} mm nearer: {band(pan_poses)}")
    for name, rim_z in (("the funnels", shell_tray.RIM), ("the hopper", HOPPER_RIM_Z)):
        print(f"  pouring into {name}, rim {rim_z:.0f} mm up: {band(pour_poses(pour_start_z(rim_z)))}")


def work(target, first=False, last=False, only_plan=False, view=False, out=None):
    """One cycle. Returns (what is said about it, True if it passes, how many kernels went into another shell)."""
    began = time.time()
    path, marks, wrong, speeds = check_plan(target, first, last)
    name = "hopper" if target == "hopper" else f"shell {target}"
    if wrong or only_plan:
        return f"{name}: the plan {'is good, nothing touches' if not wrong else 'FAILS'}" + "".join(f"\n    {w}" for w in wrong) + (f"\n{speeds}" if speeds else ""), not wrong, 0
    r, rows = run(target, path, marks, view)
    if out:
        save(target, rows, out)
    # a cup that is not back in its base is weighed wrong the next time
    good = r["landed"] >= 0.95 and r["wrong"] == 0 and r["slip"] <= 3.0 and r["put_back"] <= 1.0 and r["lean"] <= 0.5
    went = ", ".join(f"{n} in {p}" if p != "beside" else f"{n} beside" for p, n in sorted(r["counts"].items(), key=lambda e: -e[1]))
    return (f"{name}: {'pass' if good else 'FAIL'}. Of {sum(r['counts'].values())} kernels {went}. The cup slipped {r['slip']:.1f} mm in the grip and was put back {r['put_back']:.1f} mm off, "
            f"leaning {r['lean']:.1f} deg; joints within {r['lag']:.1f} deg of the plan. {r['seconds']:.0f} s, simulated in {time.time() - began:.0f} s"), good, r["wrong"]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    what = args[0] if args else "ten"
    out = next((a.partition("=")[2] for a in sys.argv[1:] if a.startswith("--out=")), None)
    if what == "where":
        where()
        return 0
    if what not in ("ten", "hopper", *map(str, SHELLS)):
        print(__doc__)
        return 2
    only_plan, view = "--plan" in sys.argv, "--view" in sys.argv
    if what != "ten":
        text, good, _ = work(what if what == "hopper" else int(what), "--from-rest" in sys.argv, "--to-rest" in sys.argv, only_plan, view, out)
        print(text)
        return 0 if good else 1
    shell_tray.assets()                                # made once, before several ask for it
    with side_by_side(AT_ONCE) as pool:
        waiting = [pool.submit(work, k, k == 1, k == len(SHELLS), only_plan, False, out) for k in SHELLS]
        results = []
        for job in waiting:
            results.append(job.result())
            print(results[-1][0], flush=True)
    bad, strays = sum(not good for _, good, _ in results), sum(n for *_, n in results)
    print(f"Verdict: {'FAIL' if bad else 'pass'}: {len(results) - bad} of {len(results)} shells" + ("" if only_plan else f"; {strays or 'no'} kernels in a wrong shell"))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
