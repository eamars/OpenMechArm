"""The arm at a tool's holder, with its forces: the drawn holder, the lock ring between its studs, a tool that lies there or hangs on the flange.

    there = AtHolder("hotend")                  the arm at rest, the tool in its holder
    there = AtHolder("hotend", on=True)         the arm at rest, the tool on the flange, its ring shut
    AtHolder(name, off=(1, 0, 0), turned=0.8)   the holder stands beside its place, mm and degrees
    AtHolder(name, empty=True)                  nobody is in it
    AtHolder("hotend", beside=("touch probe",)) both lie in their holders, and the arm may take either. All that is said of a tool here is said of the one it is at, or was at last
    AtHolder(name, on=True, full=True)          another tool lies in it already: its plate and its three screws
    AtHolder(name, chip=(180, 1.0))             a chip lies in the recess, at this angle round the waiting tool's axis and so many mm thick: a tool lies askew on it. The recess has a floor only at 0, 6 to 28 and 167 to 193: elsewhere the chip would hang in the open mouth
    there.arm, there.board                      sim/bus_arm.py's and sim/control_board.py's, as ever
    there.jam(-10.0)                            something in the ring's way: it turns no further than this, degrees from locked, from where it is now; None = it is free again
    there.studs(False)                          the holder's studs do not hold the ring any more
    there.sticks = True                         the tool stays on the flange although its ring is open
    there.catches = 0                           this one of its three heads stays caught in a ring that is not quite open, and the tool hangs there
    there.calls = "gripper"                     the wire that tells names another tool than this one
    there.switch = False                        the switch under the ring never shuts. One that is stuck shut: board.own.mount.stuck
    there.shuts, there.opens = -5.0, -7.0       it was set wrong by hand: degrees from locked at which it says shut as the ring shuts, and open as it opens
    there.lies                                  mm over the bench: the tool's place when it is in its holder, by its own frame
    there.press                                 N: how hard the tool and the ring push at the holder at this moment, all together. there.at_studs(): the lever ends alone, at its studs
    there.pulls                                 N at its three heads together
    there.ring, there.gap, there.locked         degrees from where it locks as a rule: -21 open, past 0 if it locks later; mm between tool and flange, None = far apart; whether the screws' heads hold it

What touches is MuJoCo's: tool in recess, ring against studs, three balls on six pins. Holder, tool plate, lock ring and flange have their outlines from their STEP files
(outlines.py); sim/shapes_check.py holds all of it against the files, and says what is not drawn. What the lock's ramps and the screws' heads do is said
here. As the ring shuts, it takes the heads along once the ramps have used up the air behind them, and from BEGINS on it bends and pulls: the further it turns, the harder, until J6 pushes with no more.
It holds the tool until HEADS_FREE as it opens; in truth the tool hangs loose by up to 1 mm on the way there. The heads stand on a ring that is not open. How hard it all goes, CAD/tool_mount.py says, with the most friction
and a gear that loses 40 %, which costs J6 so much more. The simulated arm's gears and metal are stiff, so the holder stands on springs that give what the real ones would, by
sim/dynamics.py. The heads' bevelled mouths are not in it, nor the wires.
"""

from __future__ import annotations

import hashlib
import math
import sys
from functools import lru_cache
from pathlib import Path

import mujoco
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [p for p in (str(REPO / n) for n in ("sim/apps", "sim", "CAD", "arm")) if p not in sys.path]

import buses  # noqa: E402
import dims  # noqa: E402
import dynamics  # noqa: E402
import loads  # noqa: E402
import mounts  # noqa: E402
import outlines  # noqa: E402
import tool_change  # noqa: E402
import tool_mount  # noqa: E402
from bus_arm import TICK, Arm  # noqa: E402
from control_board import Board  # noqa: E402
import kept  # noqa: E402  (control_board knows where it is)

BEGINS = tool_mount.begins() - dims.MOUNT_TURN      # degrees from locked: from here on the ring's ramps pull at the heads of a tool that sits
HEADS_IN = BEGINS
HEADS_FREE = -dims.MOUNT_TURN + math.degrees((dims.STUD_WAY - dims.STUD_HEAD) / 2 / dims.MOUNT_AT)       # as it opens, the heads can leave it only from here on
ALL_FREE = -dims.MOUNT_TURN + 0.6       # from here on none of the three is held, however the parts came out within their tolerances (docs/mechanics.md, "Changing tools")
HEADS_SEAT = tool_mount.BACK                    # mm over J6's output, where they bear on the ring
FACE_UP = dims.FLANGE + dims.MOUNT_GAP          # mm over J6's output: the tool face
HEADS_MEET = dims.STUD_HEAD_HIGH + dims.RING    # mm over its seat a tool's heads meet a ring that is not open
HEADS_OUT = 0.3                                 # and so near to it they are out of the open ring again, behind it, and it can turn: 0.15 to 0.65 as the parts may come out (CAD/tool_mount.py, by_lot)
NECKS = dims.RING_NECK_TURN - dims.MOUNT_TURN   # degrees past locked: there the necks of a tool's heads come to the end of their slots
ALONE = dims.RING_FOR_PIN - dims.MOUNT_TURN      # and with no tool on it goes on at least to where J6's zero pin passes it


def _lock():
    """What CAD/tool_mount.py works out of the ring's switch. That takes it seconds and every process asks, so it is kept until one of the files it comes from changes."""
    file, mark = REPO / "out" / "software" / "lock-sums.json", hashlib.md5(b"".join((REPO / "CAD" / name).read_bytes() for name in ("dims.py", "tool_mount.py"))).hexdigest()
    was = kept.read(file, {})
    if was.get("of") != mark:
        was = {"of": mark, "tells": tool_mount.switch_tells()}
        file.parent.mkdir(parents=True, exist_ok=True)
        kept.write(file, was)
    return [-float(at) for at in was["tells"]]


TELLS = _lock()                 # degrees from locked at which the switch under the ring says shut as the ring shuts, latest and earliest, and open as it opens, earliest and latest, if it is
#                                 set as arm/order.toml says
SHUTS, OPENS = (TELLS[0] + TELLS[1]) / 2, (TELLS[2] + TELLS[3]) / 2     # one that is set to the middle
WIRE = 0.9                      # mm the pin of "tool present" is pressed in when the tool sits (Hardware/boards/contact-block): so far apart it still touches
MOST_RUB, LOOSE = tool_mount.RUB[1], 0.3        # friction on the ramps and under the heads; and N·m that turn a ring which pulls at nothing: grease and three small magnets (assumed)
GEAR = buses.load()["joint"]["passes"] / (1 - tool_mount.LOSES)         # what J6 has to push with for each N·m at the ring, as it counts itself
SLOPE = math.radians(dims.RAMP_SLOPE)
BACKWARDS = dims.MOUNT_AT / 1000 * math.tan(SLOPE)                      # N·m for each N of its pull with which the ring would turn itself open,
RUBS = GEAR * dims.MOUNT_AT / 1000 * (math.tan(SLOPE + math.atan(MOST_RUB)) + MOST_RUB - math.tan(SLOPE))       # and that friction holds it with
BROKEN = outlines.BROKEN
SLIDES = 0.2                    # friction of the tool in its recess, and of the ring at the studs. Assumed, and in the recess it matters: up to 0.4 nearly all changes go well, from 0.6 on many
#                                 stop half way, at 1.0 all of them, and bare dry aluminium on itself has 1 and more (docs/mechanics.md, "Changing tools")
AWAY = (0.0, 0.0, -5.0)         # m: where something is that is not there now
NEARS, LOOKS = 0.15, 0.02       # m from the flange to a tool from which on it has its weight and can be touched, where there are several; and s between two looks at that
GIVES = 3.0                     # kg that swing on the springs a holder stands on here, instead of the arm's end (assumed: they only have to be heavy enough for steps of 1 ms)
NOSE = 0.02                     # kg that swing with the nose of the hotend's finger here (assumed: heavy enough for steps of 1 ms, and light beside the tool)
STIFF, HARD = (0.004, 1.0), (0.99, 0.999, 0.0005, 0.5, 2.0)             # MuJoCo's contacts, as hard as a step of 1 ms allows


@lru_cache
def gives(name):
    """How much further the real arm gives at this holder than the simulated one, m/N: three ways square to each other, and what each gives. sim/dynamics.py knows what gears,
    bearings and metal give while the motors hold still; in the simulated arm nothing gives but the drives."""
    at = tool_change.solve(tool_change.waiting(tool_change.TOOLS.index(name)))
    m, d, joints = dynamics.loaded_model()
    springs = dynamics.placed(m, d, at, dynamics.springs(joints))
    tip = d.site_xpos[mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_SITE, "tool_face")].copy()
    real = sum((dynamics.carry(tip - p) @ c @ dynamics.carry(tip - p).T)[:3, :3] for *_, p, c in springs)
    drives = np.zeros((3, 3))
    for i, motor in enumerate(Arm().motors):
        way = np.cross(d.xaxis[i], tip - d.xanchor[i])
        drives += np.outer(way, way) / motor.drive[0]
    more, ways = np.linalg.eigh(real - drives)
    return ways.T, np.maximum(more, 1e-6)                       # stiffer than 1000 N/mm a step of 1 ms cannot follow, and nothing here is


def bevelled(spec):
    """The recess with its tape, and its edges as they are drawn. The simulator's touching shapes have sharp ones, which is on the safe side for a look at what is near. But a tool that comes down
    beside its place would stand on the wall instead of sliding home; and J4 gives under the ring's torque, so that a lobe of the turning tool dips 0.1 mm into the
    mouth, and would catch on the floor's edge as it comes back."""
    floor, round_, tape = dims.HOLDER_FACE - dims.TOOL_PLATE, dims.MOUNT_AT + dims.TOOL_LOBE + dims.HOLDER_AIR, dims.HOLDER_TAPE
    top, cut, broken = floor + dims.HOLDER_WALL, 0, 0
    for mesh in spec.meshes:
        if not mesh.name.startswith("holder_plate_"):
            continue
        corners = np.array(mesh.uservert).reshape(-1, 3) * 1000
        corners[np.abs(corners[:, 2] - floor + tape) < 0.01, 2] = floor                     # the slip tape lies on the floor and the side
        out = np.hypot(corners[:, 0], corners[:, 1])
        side = (out > round_ + tape - 0.3) & (out < round_ + tape + 0.05) & (corners[:, 2] > floor - 0.01)
        corners[side, :2] *= (1 - tape / out[side])[:, None]
        mesh.uservert, out = corners.ravel() / 1000, np.hypot(corners[:, 0], corners[:, 1])
        edge = (np.abs(corners[:, 2] - top) < 0.01) & (out > round_ - 0.3) & (out < round_ + dims.HOLDER_LEAD - 0.01)       # also where the bevel runs out through the mouth's sides
        if edge.any():
            low, high = corners[edge].copy(), corners[edge].copy()
            low[:, 2] = top - dims.HOLDER_LEAD + np.maximum(out[edge] - round_, 0.0)
            high[:, :2] *= ((round_ + dims.HOLDER_LEAD) / out[edge])[:, None]
            runs_out = [[side, y, top] for side in dims.HOLDER_MOUTH[:2] for y in np.array([-1, 1]) * math.sqrt((round_ + dims.HOLDER_LEAD) ** 2 - side ** 2)
                        if (along := corners[(np.abs(corners[:, 0] - side) < 0.01) & (np.abs(corners[:, 2] - top) < 0.01), 1]).size and along.min() < y < along.max()]
            corners = np.concatenate([corners[~edge], low, high, *([runs_out] if runs_out else [])])
            mesh.uservert, cut = corners.ravel() / 1000, cut + 1
        for side, out in zip((*dims.HOLDER_MOUTH[:2], dims.HOLDER_BALL[0]), (-1, 1, -1)):
            edge = (np.abs(corners[:, 2] - floor) < 0.01) & (np.abs(corners[:, 0] - side) < 0.01)
            if edge.any():
                corners = np.concatenate([corners, corners[edge] + [out * BROKEN, 0, 0]])
                corners[: len(edge)][edge] -= [0, 0, BROKEN]
                mesh.uservert, broken = corners.ravel() / 1000, broken + 1
    if not cut or not broken:
        raise ValueError("the holder's touching shapes have no edges round the recess and along the mouth where dims.py puts them")


def outlined(spec, tools):
    """The outlines of ring, flange and tool plates as they are drawn, in the place of those that are good enough for a look at what is near: arm.toml's coarse pieces, and for the
    tool plate a round plate with its lobes, which keeps its weight but touches nothing."""
    plate = {"hotend": "tool plate", "touch probe": "touch probe, tool plate", "gripper": "gripper, tool plate"}
    for part, step, body in [("lock ring", "wrist/lock-ring", "lock ring, turning"), ("tool flange", "wrist/tool-flange", "link6"), *((plate[t], "wrist/tool-plate", t) for t in tools)]:
        for geom in list(spec.body(body).geoms):
            if geom.name.startswith(f"{part}, piece "):
                spec.delete(geom)
            elif geom.name == part and geom.type != mujoco.mjtGeom.mjGEOM_MESH or geom.name.startswith(f"{part}, lobe "):
                geom.contype = geom.conaffinity = 0
        for k, corners in enumerate(outlines.pieces(step), 1):
            mesh = f"{step}, piece {k}"
            if spec.mesh(mesh) is None:
                spec.add_mesh(name=mesh, uservert=(corners / 1000).ravel(), inertia=mujoco.mjtMeshInertia.mjMESH_INERTIA_CONVEX)
            spec.body(body).add_geom(name=f"{part}, piece {k}", type=mujoco.mjtGeom.mjGEOM_MESH, meshname=mesh, mass=0, group=3)


def springy(spec):
    """The finger on the hotend's wedge gives (CAD/loads.py, finger), where its outline would be a hard stop: its nose is a part of its own here, on a spring, and the rest of it touches nothing."""
    tool, out = spec.body("hotend"), tool_change.bought.all_frames()["hotend finger"][1][:, 1]
    its = [g for g in tool.geoms if g.name.startswith("hotend, wedge, finger")]
    nose = tool.add_body(name="hotend, finger")
    gives = loads.finger()[0] * 1000
    nose.add_joint(name="hotend, finger", type=mujoco.mjtJoint.mjJNT_SLIDE, axis=out, stiffness=gives, damping=0.4 * math.sqrt(gives * NOSE), armature=NOSE)
    for geom in its:
        if geom.name.endswith("nose"):
            as_drawn = dict(name=geom.name, type=geom.type, size=geom.size.copy(), fromto=geom.fromto.copy(), mass=geom.mass, rgba=geom.rgba.copy())
            spec.delete(geom)
            nose.add_geom(**as_drawn)
        else:
            geom.contype = geom.conaffinity = 0


def another(name):
    """What a tool that lies in this holder already has in the way of a second one: its plate and its screws, as MuJoCo's XML."""
    place = tool_change.waiting(tool_change.TOOLS.index(name))
    at = lambda angle, along, high: (place @ np.linalg.inv(tool_change.FACE) @ [*mounts.on_flange(along, angle, FACE_UP + high), 1.0])[:3]
    rods = [("plate", 0.0, 0.0, 0.0, dims.TOOL_PLATE, dims.MOUNT_AT + dims.TOOL_LOBE)] + [(f"screw {k}", angle, dims.MOUNT_AT, -dims.STUD_LONG - dims.STUD_HEAD_HIGH, 0.0, dims.STUD_HEAD / 2)
                                                                                      for k, angle in enumerate(dims.MOUNT_STUDS, 1)]
    return "".join(f'<geom name="another tool, {what}" type="cylinder" fromto="{tool_change._v([*at(angle, along, low), *at(angle, along, high)])}" size="{r / 1000}" mass="0"/>'
                   for what, angle, along, low, high, r in rods)


def belongs(model, body, tool):
    """Whether this body is the tool or hangs on it. By the tree and not by its name: a part drawn anew would else keep its weight while the rest of its tool has none."""
    return model.body(int(model.body_rootid[body])).name == tool


def drawn(name, off, turned, empty, full=False, chip=None, beside=()):
    """The arm with this tool and the holders, as a MuJoCo model with the mount's balls, pins and lock. beside = more tools, in their own holders, which stand as drawn."""
    tools = (name, *beside)
    spec = mujoco.MjSpec.from_string(tool_change.scene_xml(another(name) if full else "", tools=tools, plate=name != "gripper"))
    bevelled(spec)
    outlined(spec, tools)
    if "hotend" in tools:
        springy(spec)
    for tool in tools:
        stands, holder = tool_change.holder_at(tool)[:3, :3], spec.body(f"holder, {tool}")
        holder.mass, holder.inertia, holder.ipos, holder.explicitinertial, holder.gravcomp = GIVES, [.012] * 3, [0, 0, .165], True, 1.0
        for k, (way, more) in enumerate(zip(*gives(tool))):     # what the arm does not give, the holder does
            holder.add_joint(name=f"holder gives {k}, {tool}", type=mujoco.mjtJoint.mjJNT_SLIDE, axis=stands.T @ way, stiffness=1 / more, damping=0.6 * math.sqrt(GIVES / more))
        spec.add_exclude(bodyname1="world", bodyname2=holder.name)      # it is screwed to the bench
    if chip:
        holder, angle, thick, floor = spec.body(f"holder, {name}"), math.radians(chip[0]), chip[1], dims.HOLDER_FACE - dims.TOOL_PLATE
        x, y = -(dims.MOUNT_AT + 3) * math.cos(angle), (dims.MOUNT_AT + 3) * math.sin(angle)
        holder.add_geom(name=f"{holder.name}, plate, chip", type=mujoco.mjtGeom.mjGEOM_CYLINDER, size=[.002, 0, 0], fromto=np.array([x, y, floor - 1, x, y, floor + thick]) / 1000, mass=0)
    face = lambda angle, along, high: np.array(mounts.on_flange(along, angle, high)) / 1000
    flange, pushes = spec.body("link6"), list(tool_mount.pairs())
    for k, angle in enumerate(dims.MOUNT_SEATS):
        for side, (push, _) in zip((-1, 1), pushes[2 * k:]):    # each ball lies between two pins
            ends = [face(angle, dims.SEAT_PIN_AT + s * dims.SEAT_PIN_LONG / 2, tool_mount.BALL_UP) - push * (dims.BALL + dims.SEAT_PIN) / 2000 for s in (-1, 1)]
            flange.add_geom(name=f"pin {k} {side}", type=mujoco.mjtGeom.mjGEOM_CAPSULE, size=[dims.SEAT_PIN / 2000, 0, 0], fromto=np.concatenate(ends), contype=0, conaffinity=0, mass=0)
    turn = np.zeros(4)
    mujoco.mju_mat2Quat(turn, tool_change.FACE[:3, :3].ravel())
    flange.add_geom(name="shut ring", type=mujoco.mjtGeom.mjGEOM_BOX, size=[.045, .045, .002], pos=AWAY, quat=turn, contype=0, conaffinity=0, mass=0)
    for tool in tools:
        body = spec.body(tool)
        for k, angle in enumerate(dims.MOUNT_SEATS):
            body.add_geom(name=f"ball {k}, {tool}", type=mujoco.mjtGeom.mjGEOM_SPHERE, size=[dims.BALL / 2000, 0, 0], pos=face(angle, dims.MOUNT_AT, tool_mount.BALL_UP), contype=0, conaffinity=0, mass=0)
            for side in (-1, 1):
                spec.add_pair(geomname1=f"ball {k}, {tool}", geomname2=f"pin {k} {side}", solref=STIFF, solimp=HARD, condim=3, friction=[SLIDES, SLIDES, .005, .0001, .0001])
        for k, angle in enumerate(dims.MOUNT_STUDS):
            body.add_geom(name=f"head {k}, {tool}", type=mujoco.mjtGeom.mjGEOM_SPHERE, size=[.002, 0, 0], pos=face(angle, dims.MOUNT_AT, -HEADS_MEET), contype=0, conaffinity=0, mass=0)
            spec.add_pair(geomname1="shut ring", geomname2=f"head {k}, {tool}", solref=STIFF, solimp=HARD, condim=1)
        spec.add_equality(name=f"heads, {tool}", type=mujoco.mjtEq.mjEQ_WELD, objtype=mujoco.mjtObj.mjOBJ_BODY, name1="link6", name2=tool, active=False,
                          data=[0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0], solref=STIFF, solimp=HARD)
        spec.add_equality(name=f"one head, {tool}", type=mujoco.mjtEq.mjEQ_CONNECT, objtype=mujoco.mjtObj.mjOBJ_BODY, name1="link6", name2=tool, active=False, solref=STIFF, solimp=HARD)
    model = spec.compile()
    for b in range(model.nbody):
        its = model.body(b).name
        for tool in tools:
            if belongs(model, b, tool):
                model.body_gravcomp[b] = float(empty and tool == name)      # it has its weight here
        if its == f"holder, {name}":
            turn = math.radians(turned)
            model.body_pos[b] += np.array(off) / 1000
            mujoco.mju_mulQuat(model.body_quat[b], np.array([math.cos(turn / 2), 0, 0, math.sin(turn / 2)]), model.body_quat[b].copy())
    for g in range(model.ngeom):
        its = model.body(model.geom_bodyid[g]).name
        if empty and belongs(model, model.geom_bodyid[g], name):
            model.geom_contype[g] = model.geom_conaffinity[g] = 0           # it is not there
        if model.geom(g).name.startswith((*(f"holder, {tool}" for tool in tools), "lock ring")) or its.startswith(tools):
            model.geom_solref[g], model.geom_solimp[g], model.geom_friction[g, 0], model.geom_priority[g] = STIFF, HARD, SLIDES, 1
    ring = model.joint("lock ring").id
    model.jnt_limited[ring], model.jnt_range[ring] = 1, np.radians([-dims.MOUNT_TURN, ALONE])       # the flange's stop ends its way where it is open
    model.jnt_solref[ring], model.jnt_solimp[ring] = STIFF, HARD
    turns = model.jnt_dofadr[ring]
    model.dof_armature[turns] = 0.01                            # a light ring between hard contacts would rattle; and MuJoCo's friction holds nothing light:
    model.dof_solref[turns], model.dof_solimp[turns] = STIFF, (0.9999, 0.9999, 0.001, 0.5, 2.0)        # under a steady push it creeps
    for j in range(model.njnt):
        if model.joint(j).name.startswith("gripper, finger"):
            model.dof_frictionloss[model.jnt_dofadr[j]] = 500.0         # its motor holds them, and is not in here
    if "touch probe" in tools:                                  # its stylus gives way
        tip = model.geom("touch probe, tip").id
        model.geom_solref[tip], model.geom_solimp[tip], model.geom_priority[tip] = (0.05, 1.0), (0.3, 0.5, 0.002, 0.5, 2.0), 2
    return model


class AtHolder:
    def __init__(self, name, on=False, off=(0.0, 0.0, 0.0), turned=0.0, empty=False, full=False, chip=None, start=None, beside=()):
        self.names, self.sticks, self.catches, self.switch, self.locked, self.tells, self.jammed, self.through = (name, *beside), False, None, True, on, on, None, False
        self.later = 0.0                                        # degrees that this tool's lock gets tight later than as drawn: its screws' heights within their tolerances
        self.sets_switch()
        self.arm = arm = Arm(start=tool_change.REST_DEG if start is None else start, made=drawn(name, off, turned, empty, full, chip, beside))
        self.model, self.data = m, d = arm.model, arm.data
        self.at = {what: m.jnt_qposadr[m.joint(what).id] for what in ("lock ring", *self.names)}
        self.of_ring = {g for g in range(m.ngeom) if m.geom(g).name.startswith("lock ring")}
        self.turns, self.shut = m.jnt_dofadr[m.joint("lock ring").id], m.geom("shut ring").id
        self.high = {tool: tool_change._resting()[tool_change.TOOLS.index(tool)][2] * 1000 + (off[2] if tool == name else 0.0) for tool in self.names}
        self._is_at(name)
        self.front = np.array(mounts.on_flange(0.0, 0.0, 0.0)) / 1000 - 0.004 * tool_change.FACE[:3, 2]        # its face is where a head's end is as they meet
        self.link = m.body("link6").id
        tool_change.place(m, d, np.degrees(d.qpos[:6]), self.kind if on else 0, 0.0 if on else -dims.MOUNT_TURN)
        if not on:                                              # it lies in its holder, wherever that stands
            before, now = np.eye(4), np.eye(4)
            stands = tool_change.holder_at(name)
            before[:3, :3], before[:3, 3] = stands[:3, :3], stands[:3, 3] / 1000
            now[:3, :3], now[:3, 3] = d.xmat[self.holder].reshape(3, 3), d.xpos[self.holder]
            its = np.eye(4)
            its[:3, :3], its[:3, 3] = d.xmat[self.body].reshape(3, 3), d.xpos[self.body]
            its = now @ np.linalg.inv(before) @ its
            at = self.at[name]
            d.qpos[at:at + 3] = its[:3, 3] - [0, 0, float(empty)]           # an empty holder: the tool hangs a metre lower and touches nothing
            mujoco.mju_mat2Quat(d.qpos[at + 3:at + 7], its[:3, :3].ravel())
        d.eq_active[self.lock] = on
        mujoco.mj_forward(m, d)
        self.board = Board(arm, tool=name if on else None)
        if on:                                                  # as it took the tool
            self.board.link.shuts.learns(name, dims.MOUNT_TURN)
        arm.clock.every(TICK, self._look, first=TICK / 2)
        if beside:
            self.touch, self.awake = (m.geom_contype.copy(), m.geom_conaffinity.copy()), set(self.names)
            arm.clock.every(LOOKS, self._wakes, first=TICK / 2)

    def _is_at(self, name):
        m = self.model
        self.name, self.calls, self.kind, self.lies = name, name, tool_change.TOOLS.index(name), self.high[name]
        self.lock, self.one = m.equality(f"heads, {name}").id, m.equality(f"one head, {name}").id
        self.holder, self.body = m.body(f"holder, {name}").id, m.body(name).id
        self.tip = m.geom("touch probe, tip").id if name == "touch probe" else None

    def _wakes(self):
        """The arm is at the tool that its flange is nearest to, as long as it carries none. The others rest: they stay where they are and touch nothing, or the simulator could not keep up."""
        m, d = self.model, self.data
        far = {tool: float(np.linalg.norm(d.xpos[m.body(tool).id] - d.xpos[self.link])) for tool in self.names}
        nearest = min(far, key=far.get)
        if self.board.own.mount.name is None and not self.locked and nearest != self.name and far[nearest] < NEARS:
            self._is_at(nearest)
        awake = {self.name} if far[self.name] < NEARS else set()
        for tool in self.awake ^ awake:
            for g in range(m.ngeom):
                if belongs(m, m.geom_bodyid[g], tool):
                    m.geom_contype[g], m.geom_conaffinity[g] = (its[g] * (tool in awake) for its in self.touch)
            for b in range(m.nbody):
                if belongs(m, b, tool):
                    m.body_gravcomp[b] = float(tool not in awake)
            at = m.jnt_dofadr[m.joint(tool).id]
            d.qvel[at:at + 6] = 0
        self.awake = awake

    def sets_switch(self, before=None):
        """The switch under the ring says shut so many degrees before the ring is locked. Without that it is set as it should be."""
        self.shuts, self.opens = (SHUTS, OPENS) if before is None else (-before, -before - (SHUTS - OPENS))

    ring = property(lambda self: math.degrees(self.data.qpos[self.at["lock ring"]]) * tool_change.RING_WAY)

    @property
    def gap(self):
        """mm between the tool and its seat on the flange, along J6's axis, and how far beside it: both bodies have the arm's own frame, so they are one when it sits."""
        d, out = self.data, tool_change.FACE[:3, 2]
        flange, tool = d.xmat[self.link].reshape(3, 3), d.xmat[self.body].reshape(3, 3)
        away = 1000 * flange.T @ (d.xpos[self.body] - d.xpos[self.link]) + flange.T @ tool @ tool_change.FACE[:3, 3] - tool_change.FACE[:3, 3]
        along = float(away @ out)
        return along, float(np.linalg.norm(away - along * out))

    def jam(self, at):
        self.jammed = None if at is None else (int(self.ring < at), at)
        self._ends()

    def _ends(self):
        """How far the ring turns now."""
        ends = [-dims.MOUNT_TURN, NECKS if self.locked else ALONE]
        if self.through:
            ends[1] = HEADS_FREE
        if self.jammed:
            ends[self.jammed[0]] = self.jammed[1]
        self.model.jnt_range[self.model.joint("lock ring").id] = np.radians(ends)

    def takes_away(self):
        """Somebody has taken the tool away: it hangs a metre lower and touches nothing, as at an empty holder."""
        m, d = self.model, self.data
        self.locked = False
        d.eq_active[self.lock] = d.eq_active[self.one] = False
        for g in range(m.ngeom):
            if m.body(m.geom_bodyid[g]).name.startswith(self.name):
                m.geom_contype[g] = m.geom_conaffinity[g] = 0
        for b in range(m.nbody):
            if m.body(b).name.startswith(self.name):
                m.body_gravcomp[b] = 1.0
        at = m.jnt_dofadr[m.joint(self.name).id]
        d.qpos[self.at[self.name] + 2] -= 1.0
        d.qvel[at:at + 6] = 0

    def studs(self, hold):
        for g in range(self.model.ngeom):
            if self.model.geom(g).name.startswith("lock ring"):
                self.model.geom_contype[g] = self.model.geom_conaffinity[g] = int(hold)

    press = property(lambda self: self.pressed_by())

    def pressed_by(self, geoms=None):
        """N on the holder, all together: by everything, or only by these shapes."""
        m, d, force, whole = self.model, self.data, np.zeros(6), np.zeros(3)
        for k, c in enumerate(d.contact[: d.ncon]):
            on = [m.geom_bodyid[g] == self.holder for g in c.geom]
            if any(on) and (geoms is None or not geoms.isdisjoint(c.geom)):
                mujoco.mj_contactForce(m, d, k, force)
                whole += c.frame.reshape(3, 3).T @ force[:3] * (1 if on[0] else -1)
        return float(np.linalg.norm(whole))

    def at_studs(self):
        """N that the ring's two lever ends push the holder's studs with, sideways, the one and the other added up."""
        m, d, force, sides, turned = self.model, self.data, np.zeros(6), np.zeros((2, 3)), self.data.xmat[self.holder].reshape(3, 3).T
        for k, c in enumerate(d.contact[: d.ncon]):
            on = [m.geom_bodyid[g] == self.holder for g in c.geom]
            if any(on) and m.geom(c.geom[1 if on[0] else 0]).name.startswith("lock ring"):
                mujoco.mj_contactForce(m, d, k, force)
                sides[int((turned @ (c.pos - d.xpos[self.holder]))[0] > 0)] += c.frame.reshape(3, 3).T @ force[:3]
        return float(np.hypot(sides[:, 0], sides[:, 1]).sum())

    def _look(self):
        ring, (gap, beside) = self.ring, self.gap
        if self.locked and ring < HEADS_FREE and not self.sticks:
            self.locked = False
        elif not self.locked and ring > max(BEGINS + self.later - max(gap, 0.0) / dims.RAMP_RISE, HEADS_FREE) and gap < WIRE and beside < 1.0:
            self.locked = True
        self.through = not self.locked and HEADS_OUT < gap < HEADS_MEET and (self.through or ring < HEADS_FREE)        # the tool's heads stand in the open ring's ways and hold it there
        self._ends()
        self.data.eq_active[self.lock] = self.locked
        self.data.eq_active[self.one] = caught = self.catches is not None and not self.locked and ring > ALL_FREE and (gap < WIRE or bool(self.data.eq_active[self.one]))
        if caught:                                              # both bodies have the arm's own frame, so the head has one place in both
            self.model.eq_data[self.one, :6] = np.tile(np.array(mounts.on_flange(dims.MOUNT_AT, dims.MOUNT_STUDS[self.catches], HEADS_SEAT)) / 1000, 2)
        self.model.geom_pos[self.shut] = AWAY if self.locked or self.through or ring < HEADS_FREE or gap < HEADS_MEET - 2.0 else self.front
        self.pulls = float(tool_mount.pulls_at(ring + dims.MOUNT_TURN - self.later)) if self.locked else 0.0
        # friction holds the ring while nobody turns it. MuJoCo's gives way a little under any push: BACKWARDS pushes only while something touches the ring, or the lock would creep open by 0.1 degrees a second. The real one stands: friction holds it 2.3 times over
        turned = any(not self.of_ring.isdisjoint(c.geom) for c in self.data.contact[: self.data.ncon])
        self.model.dof_frictionloss[self.turns], self.data.qfrc_applied[self.turns] = LOOSE + RUBS * self.pulls, -BACKWARDS * self.pulls * tool_change.RING_WAY * turned
        self.tells = ring > (self.opens if self.tells else self.shuts)
        mount, touches, shut = self.board.own.mount, gap < WIRE and beside < 1.0, self.switch and self.tells
        if touches != (mount.name is not None):
            mount.put_on(self.calls if touches else None, ring=shut)
        elif touches and mount.ring != shut:
            mount.ring = shut
        if self.tip is not None and mount.name:
            touches = any(self.tip in c.geom for c in self.data.contact[: self.data.ncon])
            if touches != mount.touching:
                mount.touching = touches
