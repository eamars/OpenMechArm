"""The trickler job: the arm takes the powder cup off the scale by its handle, pours it either
into a shell through a funnel or back into the powder hopper, puts the cup back and lets go.

    python sim/apps/trickler.py shell           plan the cycle and check it, then run it with powder
    python sim/apps/trickler.py hopper
    python sim/apps/trickler.py shell --view    the same, in MuJoCo's viewer
    python sim/apps/trickler.py shell --plan    the plan's checks only
    python sim/apps/trickler.py where           how far from J1 each station can stand

The bench is described in trickler.toml, next to this file. Change positions there.

Two layers:
  1. The plan: the path as joint angles, checked for reach, joint limits, joint speed and for
     anything touching anything. As exact as the simulator's shapes are. Here the cup is drawn
     fixed in the gripper.
  2. The run: the same joint targets sent to the simulated joints. The cup is a loose object
     standing on the scale, with loose balls in it for powder; the gripper's two fingers close
     on its handle and hold it by friction. Counted at the end: where the balls are, how far the
     cup slipped in the fingers, and how far from its place it was put back.
     A direction, not a measurement: balls roll more easily than powder kernels, and the grip
     depends on friction values that are guesses.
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
OUT = REPO / "out"             # its pictures
sys.path.insert(0, str(REPO / "arm"))
sys.path.insert(0, str(REPO / "sim"))

import bought  # noqa: E402
import kinematics  # noqa: E402
import model as arm_model  # noqa: E402
import motion  # noqa: E402
import shapes  # noqa: E402

CFG = tomllib.loads(Path(__file__).with_suffix(".toml").read_text(encoding="utf-8"))
CUP, GRIP, PAN, HOPPER, SHELL, POUR, POWDER = (CFG[k] for k in ("cup", "gripper", "pan", "hopper", "shell", "pour", "powder"))

TOOL = {"gripper", "moving fingers", "camera"}  # from arm/bought.toml
FINGERS = bought.boxes("gripper, finger")      # closed on the handle, in the gripper's frame
if abs(2 * FINGERS["gripper, finger +"][0][1] - CUP["handle_w"]) > .01:
    raise SystemExit("the gripper's fingers in arm/bought.toml do not close on a handle as wide as trickler.toml's")
TURNED = bought.on_tool_face("gripper")        # the gripper sits turned on the tool face
FRONT = bought.from_tool_face("gripper, finger +, carrier", {"gripper"})     # the fingers stand on this
CUP_R = CUP["outer_d"] / 2
HANDLE_NEAR = CUP_R - 4.0                      # the handle starts this far from the cup's axis
HANDLE_TIP = HANDLE_NEAR + CUP["handle_len"]   # and ends this far from it
CUP_OUT = FRONT + 5.0 + HANDLE_TIP  # the held cup's axis, along `out` from the tool face
RIM = np.array([CUP["height"] / 2, 0.0, CUP_OUT])   # centre of the held cup's rim, gripper's frame
FUNNEL_RIM_Z = SHELL["block_h"] + SHELL["case_len"] + SHELL["funnel_h"]
HOPPER_RIM_Z = HOPPER["bottom_z"] + HOPPER["height"]
SIM_STEP = 0.001
DARK, ORANGE = "0.25 0.25 0.28 1", "0.85 0.5 0.1 1"
GRIPPY = f'friction="{GRIP["friction"]} 0.02 0.001" condim="4"'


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
    text = shapes.wall(f"{name} wall", bottom, axis, CUP["height"], inner, inner, CUP["wall"], sides=24, rgba="0.85 0.5 0.1 0.55")
    text += shapes.cylinder(f"{name} floor", bottom + 0.5 * axis, bottom + (0.5 + CUP["wall"]) * axis, inner + 1.0, rgba=ORANGE)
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
    """The stations, in a body of their own: MuJoCo then also tests them against the arm's first link."""
    sx, sy = SHELL["centre"]
    hx, hy = HOPPER["centre"]
    px, py = PAN["centre"]
    scale = CFG["scale"]
    case_top = SHELL["block_h"] + SHELL["case_len"]
    text = shapes.box("scale", scale["min"], scale["max"], rgba="0.82 0.82 0.85 1")
    text += shapes.box("cup base", [px - 27, py - 27, scale["max"][2]], [px + 27, py + 27, PAN["cup_bottom_z"]], rgba="0.3 0.3 0.33 1")
    text += shapes.box("trickler", CFG["trickler"]["min"], CFG["trickler"]["max"], rgba="0.3 0.3 0.33 1")
    text += shapes.wall("hopper", [hx, hy, HOPPER["bottom_z"]], [0, 0, 1], HOPPER["height"], HOPPER["inner_d"],
                        HOPPER["inner_d"], 2.0, rgba="0.6 0.75 0.9 0.4")
    text += shapes.box("shell block", [sx - 30, sy - 30, 0], [sx + 30, sy + 30, SHELL["block_h"]], rgba="0.3 0.3 0.33 1")
    text += shapes.wall("case", [sx, sy, SHELL["block_h"]], [0, 0, 1], SHELL["case_len"], SHELL["case_inner_d"],
                        SHELL["case_inner_d"], 2.0, sides=12, rgba="0.8 0.65 0.2 0.5")
    text += shapes.wall("funnel", [sx, sy, case_top], [0, 0, 1], SHELL["funnel_h"], SHELL["funnel_throat_d"],
                        SHELL["funnel_mouth_d"], 2.0, rgba="0.9 0.9 0.95 0.45")
    return f'<body name="stations">\n{text}</body>\n'


def standing_cup_xml(loose=""):
    """The cup standing on the scale, its handle towards J1."""
    px, py = PAN["centre"]
    h = math.atan2(py, px)
    # The cup's own frame: z up its axis, x pointing away from J1, so its handle lies along -x.
    return (f'<body name="cup" pos="{px / 1000:.6g} {py / 1000:.6g} {PAN["cup_bottom_z"] / 1000:.6g}" '
           f'xyaxes="{math.cos(h):.6f} {math.sin(h):.6f} 0 {-math.sin(h):.6f} {math.cos(h):.6f} 0">{loose}\n'
            + cup_shapes([0, 0, 0], [0, 0, 1], [-1, 0, 0]) + '</body>\n')


def loose_cup_xml():
    """The same cup free to move, with balls in it."""
    px, py = PAN["centre"]
    cup = standing_cup_xml("<freejoint/>")
    d = POWDER["diameter"]
    pitch, reach_r = d * 1.15, CUP_R - CUP["wall"] - d
    floor_z = PAN["cup_bottom_z"] + 0.5 + CUP["wall"]
    centres, layer = [], 0
    while len(centres) < POWDER["count"]:
        z = floor_z + d * (0.7 + 1.1 * layer)
        offset = (layer % 2) * pitch / 2
        for x in np.arange(-reach_r, reach_r, pitch):
            for y in np.arange(-reach_r, reach_r, pitch):
                if math.hypot(x + offset, y + offset) < reach_r and len(centres) < POWDER["count"]:
                    centres.append([px + x + offset, py + y + offset, z])
        layer += 1
    return cup + shapes.loose_balls("powder", centres, d)


def heading(xy):
    return math.degrees(math.atan2(xy[1], xy[0]))


def pour_start_z(target_rim_z):
    """Height of the cup's rim when it stands upright over a target, about to pour: the cup's
    bottom clears the target's rim."""
    return target_rim_z + POUR["clearance"] + CUP["height"]


def pour_station(target):
    """Where the cup's rim centre must be, and which way the arm reaches, to pour into `target`."""
    centre = np.array(HOPPER["centre"] if target == "hopper" else SHELL["centre"])
    rim_z = pour_start_z(HOPPER_RIM_Z if target == "hopper" else FUNNEL_RIM_Z)
    h = math.radians(heading(centre))
    pour_dir = POUR["side"] * np.array([math.sin(h), -math.cos(h)])     # the tool face's y, on the bench
    lip = centre - POUR["lead"] * pour_dir
    rim = lip - CUP_R * pour_dir
    return np.array([rim[0], rim[1], rim_z]), math.degrees(h)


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
    pan_xy = np.array(PAN["centre"], float)
    pan_rim = np.array([pan_xy[0], pan_xy[1], PAN["cup_bottom_z"] + CUP["height"]])
    pour_rim, pour_heading = pour_station(target)
    pan_heading = heading(pan_xy)
    carry_z = max(pan_rim[2] + PAN["lift"], pour_rim[2])
    speed = POUR["carry_speed"]
    poses, marks = [], {}

    def hold(name, point, head, seconds):
        marks[name] = len(poses)
        poses.extend(motion.upright_poses([point] * motion.steps(seconds), [head] * motion.steps(seconds)))

    def move(name, p0, h0, p1, h1):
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

    back = np.array([math.cos(math.radians(pan_heading)), math.sin(math.radians(pan_heading)), 0.0]) * GRIP["retreat"]
    clear_of_handle = pan_rim - back
    above_pan = np.array([pan_rim[0], pan_rim[1], carry_z])
    above_pour = np.array([pour_rim[0], pour_rim[1], carry_z])

    hold("wait", clear_of_handle, pan_heading, 0.5)
    move("approach", clear_of_handle, pan_heading, pan_rim, pan_heading)
    hold("close", pan_rim, pan_heading, 0.8)
    move("lift", pan_rim, pan_heading, above_pan, pan_heading)
    move("carry", above_pan, pan_heading, above_pour, pour_heading)
    if carry_z - pour_rim[2] > 1.0:
        move("lower", above_pour, pour_heading, pour_rim, pour_heading)
    carry = motion.upright_poses([pour_rim], [pour_heading])[0]
    marks["tilt"] = len(poses)
    poses.extend(tilted(carry, POUR["tilt"] * s) for s in motion.ease(motion.steps(POUR["tilt_seconds"])))
    marks["hold"] = len(poses)
    poses.extend([tilted(carry, POUR["tilt"])] * motion.steps(POUR["hold_seconds"]))
    marks["untilt"] = len(poses)
    poses.extend(tilted(carry, POUR["tilt"] * (1 - s)) for s in motion.ease(motion.steps(POUR["tilt_seconds"])))
    if carry_z - pour_rim[2] > 1.0:
        move("raise", pour_rim, pour_heading, above_pour, pour_heading)
    move("carry back", above_pour, pour_heading, above_pan, pan_heading)
    move("set down", above_pan, pan_heading, pan_rim, pan_heading)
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


def check_plan(target):
    """Layer 1. Returns (joint path, marks, True if everything passes)."""
    arm = kinematics.load().with_tool(tool_pose())
    poses, marks = plan(target)
    print(f"Plan: take the cup, pour into the {target}, put it back: {len(poses) * motion.DT:.1f} s")
    try:
        path = arm.follow(poses)
    except ValueError as e:
        print("  reach and joint limits: FAIL:", e)
        return None, marks, False
    print("  reach and joint limits: pass, every pose has an answer in the working posture")
    lines, speed_ok = motion.speed_report(path, arm.names)
    print(f"  joint speed: {'pass' if speed_ok else 'FAIL'}")
    print("\n".join("  " + line for line in lines))
    pairs = set()
    open_fingers = turned(finger_box(1, GRIP["opening"]) + finger_box(-1, GRIP["opening"]))
    for tool, cup, part in ((tool_xml_fixed_cup(), "", path[marks["close"]: marks["open"]]),            # the cup in the gripper
                            (open_fingers, standing_cup_xml(), np.vstack((path[: marks["close"]], path[marks["open"]:])))):     # coming and going
        model, data = arm_model.load_model(tool=tool, world=world_xml() + cup, fitted=TOOL)
        for q in part:
            data.qpos[:6] = q
            mujoco.mj_kinematics(model, data)
            mujoco.mj_collision(model, data)
            pairs |= touching(model, data)
    print(f"  nothing touching on the whole way: {'pass' if not pairs else 'FAIL'}")
    for a, b in sorted(pairs):
        print(f"     {a}  /  {b}")
    return path, marks, speed_ok and not pairs


def where_powder_went(model, data):
    """Count the balls by where they lie now."""
    cup = model.body("cup").id
    r_cup, p_cup = data.xmat[cup].reshape(3, 3), data.xpos[cup] * 1000.0
    sx, sy = SHELL["centre"]
    hx, hy = HOPPER["centre"]
    counts = {"in the cup": 0, "in the shell": 0, "in the funnel": 0, "in the hopper": 0, "spilled": 0}
    for i in range(model.nbody):
        if not model.body(i).name.startswith("powder"):
            continue
        p = data.xpos[i] * 1000.0
        in_cup = r_cup.T @ (p - p_cup)
        if math.hypot(in_cup[0], in_cup[1]) < CUP_R and 0.0 < in_cup[2] < CUP["height"] + 1:
            counts["in the cup"] += 1
        elif math.hypot(p[0] - sx, p[1] - sy) < SHELL["case_inner_d"] / 2 + 1 and p[2] < SHELL["block_h"] + SHELL["case_len"]:
            counts["in the shell"] += 1
        elif math.hypot(p[0] - sx, p[1] - sy) < SHELL["funnel_mouth_d"] / 2 and SHELL["block_h"] < p[2] < FUNNEL_RIM_Z + 2:
            counts["in the funnel"] += 1
        elif math.hypot(p[0] - hx, p[1] - hy) < HOPPER["inner_d"] / 2 + 1 and HOPPER["bottom_z"] - 2 < p[2] < HOPPER_RIM_Z + 2:
            counts["in the hopper"] += 1
        else:
            counts["spilled"] += 1
    return counts


def cup_rim(model, data):
    """The loose cup's rim centre (mm) and its axis."""
    cup = model.body("cup").id
    r = data.xmat[cup].reshape(3, 3)
    return data.xpos[cup] * 1000.0 + r @ np.array([0.0, 0.0, CUP["height"]]), r[:, 2]


def run(target, path, marks, view=False, pictures=True):
    """Layer 2. Returns a dict of results."""
    arm = kinematics.load().with_tool(tool_pose())
    extra = (f'<option timestep="{SIM_STEP}" integrator="implicitfast" solver="CG" cone="elliptic" impratio="10"/>\n'
             + FINGER_MOTORS)
    model, data = arm_model.load_model(tool=tool_xml_fingers(), world=world_xml() + loose_cup_xml(), extra=extra, fitted=TOOL)
    for g in range(model.ngeom):                       # stiff contact for small, light things
        body = model.body(model.geom_bodyid[g]).name
        if body.startswith("powder") or body.startswith("finger"):
            model.geom_solref[g] = [4 * SIM_STEP, 1.0]
            model.geom_priority[g] = 1
    data.qpos[:6] = path[0]
    data.ctrl[:6] = path[0]
    mujoco.mj_forward(model, data)
    rim_start, _ = cup_rim(model, data)

    per_point = int(round(motion.DT / SIM_STEP))
    closed = (GRIP["opening"] + PAST) / 1000.0
    shots = {marks["lift"]: "gripped", marks["hold"]: "pouring", len(path) - 2: "end"} if pictures else {}
    renderer = mujoco.Renderer(model, height=800, width=1200) if pictures else None
    focus = HOPPER["centre"] if target == "hopper" else SHELL["centre"]

    def camera_for(shot):
        """At the pan for the grip and the put-back; at the target for the pour."""
        camera = mujoco.MjvCamera()
        if shot == "pouring":
            camera.lookat[:] = [focus[0] / 1000, focus[1] / 1000, 0.3 if target == "hopper" else 0.15]
            camera.distance, camera.azimuth, camera.elevation = 0.75, 150.0, -20.0
        else:
            camera.lookat[:] = [PAN["centre"][0] / 1000 - 0.05, PAN["centre"][1] / 1000, 0.14]
            camera.distance, camera.azimuth, camera.elevation = 0.55, 55.0, -28.0
        return camera

    viewer = mujoco.viewer.launch_passive(model, data) if view else None
    worst_lag = slip = 0.0
    slip_ref = None
    started = time.time()
    for i in range(len(path) - 1):
        # The fingers close and open over half a second: a step would throw them through the handle.
        grip = closed * min(1.0, max(0.0, (i - marks["close"]) / 50.0), max(0.0, 1.0 - (i - marks["open"]) / 50.0))
        for k in range(per_point):
            data.ctrl[:6] = path[i] + (path[i + 1] - path[i]) * (k / per_point)
            data.ctrl[6:8] = grip
            mujoco.mj_step(model, data)
        worst_lag = max(worst_lag, float(np.degrees(np.abs(data.qpos[:6] - path[i + 1]).max())))
        if marks["lift"] <= i < marks["open"]:           # how far the cup moves in the fingers
            rim, _ = cup_rim(model, data)
            offset = arm.fk(data.qpos[:6])
            in_tool = offset[:3, :3].T @ (rim - offset[:3, 3])
            slip_ref = in_tool if slip_ref is None else slip_ref
            slip = max(slip, float(np.linalg.norm(in_tool - slip_ref)))
        if viewer:
            if not viewer.is_running():
                break
            viewer.sync()
        if i in shots:
            from PIL import Image
            renderer.update_scene(data, camera_for(shots[i]))
            Image.fromarray(renderer.render()).save(OUT / f"trickler-{target}-{shots[i]}.png")
    counts = where_powder_went(model, data)
    rim_end, axis_end = cup_rim(model, data)
    if viewer:
        while viewer.is_running():
            viewer.sync()
            time.sleep(0.05)
    total = sum(counts.values())
    result = {
        "landed": counts["in the hopper" if target == "hopper" else "in the shell"] / total,
        "slip": slip,
        "put_back": float(np.linalg.norm(rim_end - rim_start)),
        "lean": math.degrees(math.acos(max(-1.0, min(1.0, float(axis_end[2]))))),
    }
    print(f"Run: {total} balls, {len(path) * motion.DT:.1f} s simulated in {time.time() - started:.0f} s")
    for place, n in counts.items():
        if n:
            print(f"  powder {place}: {n} ({100 * n / total:.0f} %)")
    print(f"  the cup moved {result['slip']:.1f} mm in the fingers while carried and poured")
    print(f"  the cup was put back {result['put_back']:.1f} mm from where it stood, leaning {result['lean']:.1f} deg")
    print(f"  the joints followed their targets within {worst_lag:.2f} deg")
    return result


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
        return motion.upright_poses([[r - GRIP["retreat"], 0.0, rim[2]], rim, [r, 0.0, rim[2] + PAN["lift"]]], [0.0] * 3)

    def pour_poses(rim_z):
        def at(r):
            carry = motion.upright_poses([[r, 0.0, rim_z]], [0.0])[0]
            return [tilted(carry, a) for a in np.linspace(0.0, POUR["tilt"], 26)]
        return at

    print("How far from J1 each station can stand (distance to the cup's centre; no other objects):")
    print(f"  the pan, cup's rim {PAN['cup_bottom_z'] + CUP['height']:.0f} mm up, with a {PAN['lift']:.0f} mm lift: {band(pan_poses)}")
    print(f"  pouring into the funnel, rim {FUNNEL_RIM_Z:.0f} mm up: {band(pour_poses(pour_start_z(FUNNEL_RIM_Z)))}")
    print(f"  pouring into the hopper, rim {HOPPER_RIM_Z:.0f} mm up: {band(pour_poses(pour_start_z(HOPPER_RIM_Z)))}")


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    what = args[0] if args else "shell"
    if what == "where":
        where()
        return 0
    if what not in ("shell", "hopper"):
        print(__doc__)
        return 2
    path, marks, ok = check_plan(what)
    if path is None:
        print("Verdict: FAIL, the plan cannot be followed")
        return 1
    if "--plan" in sys.argv:
        print("Verdict:", "pass" if ok else "FAIL", "(plan only)")
        return 0 if ok else 1
    r = run(what, path, marks, view="--view" in sys.argv)
    good = ok and r["landed"] >= 0.95 and r["slip"] <= 3.0 and r["put_back"] <= 3.0 and r["lean"] <= 3.0
    print(f"Verdict: {'pass' if good else 'FAIL'}: plan {'ok' if ok else 'not ok'}; {100 * r['landed']:.0f} % of the powder "
          f"in the {what}; cup slipped {r['slip']:.1f} mm in the grip; put back {r['put_back']:.1f} mm off")
    return 0 if good else 1


if __name__ == "__main__":
    raise SystemExit(main())
