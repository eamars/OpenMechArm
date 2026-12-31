"""Is what touches in a tool change the drawn metal?

Run:  python sim/shapes_check.py        one line for each part; about a minute

behind() says in a moment whether a part, or how its shape is made, has changed since this last passed.

sim/holders.py changes the tools with forces, and what it finds is worth as much as its shapes. This holds each of them against its STEP file:
1. Holder, tool plate, lock ring and flange, both ways: how far metal stands out of the simulator's shapes, and how much air they take for metal where something can get to it.
   Left out: what is nearer to the axis than any part of a holder comes, in the ring all but its rim and levers. The holder's plate is held against the drawn one with its slip tape in it.
2. Balls, pins and shoulder screws, which the simulator puts where dims.py says: do they lie in the drawn seats, pockets and threads?
3. What the simulator works out instead of touching it, the lock: from which angles on does the drawn ring pull at the heads over the drawn pads, and let them go?
4. A waiting tool: does it stand on its lobes, with its weight well inside them? The balls stand a little out of the tool plate's front, and glue alone holds them from there.

Not drawn, so nothing here speaks for it:
- The heads' bevelled mouths in the flange, which draw a tool in: here they are not there. A head that misses its way in the ring is met, one that misses it in the flange is not.
- The tools beyond their plates, the camera, plugs and wires: boxes and cylinders from arm/bought.toml and sim/apps/tool_change.toml. The wrist bracket and J6: CAD/match.py.
- Another tool that lies in the holder already: a round plate as wide as its lobes, and its screws. A chip: a round one, 4 mm across.
- Every part has its drawn size. What comes out larger or smaller within its tolerance is in CAD/tool_mount.py's sums, not in what touches. Friction is assumed.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys

import mujoco
import numpy as np
from scipy.spatial import ConvexHull

import holders
import dims
import meshes
import mounts
import outlines
import solids
import stamp
import tool_change
import tool_mount
from workers import side_by_side

OUT, AIR = 0.1, 0.25            # mm: metal outside the shapes; air inside them, which is what outlines.py allows in a hollow corner
FITS = 0.05                     # mm a ball or a pin may stand in the metal or off it, and a screw beside its thread
ANGLE, SAFE = 0.3, 1.0          # degrees that the worked-out angles may be off the drawn ring's; and to the safe side
SAMPLES = 6000
LOW, CLEAR = 0.25, 0.3          # mm that a ball may stand further out than drawn: the plate thinner by 0.2, the seat deeper by 0.05; and how far it stays from the holder even so
SLOPE = math.radians(dims.RAMP_SLOPE)
INSIDE = 5.0                    # mm that a waiting tool's weight lies inside the places it stands on, at least
TOOL = "touch probe"
PARTS = {                       # its STEP file; the body it is in, and its shapes there; how many times it stands there, by its place in holder_parts()
    "holder's plate": ("rack/holder-plate", f"holder, {TOOL}", "plate"), "holder's post 1": ("rack/probe-post", f"holder, {TOOL}", "post 1"), "holder's post 2": ("rack/probe-post", f"holder, {TOOL}", "post 2"),
    "bench holder's post 1": ("rack/holder-post", "holder, hotend", "post 1"), "bench holder's post 2": ("rack/holder-post", "holder, hotend", "post 2"), "bench holder's foot": ("rack/holder-foot", "holder, hotend", "foot"),
    "tool plate": ("wrist/tool-plate", TOOL, None), "lock ring": ("wrist/lock-ring", "lock ring, turning", None), "tool flange": ("wrist/tool-flange", "link6", None)}

PASSED = solids.REPO / "out" / "software" / "shapes-passed.json"        # what it was that passed last, in this copy


def _marks():
    """Each part's file, and the sources that make its shape in the simulator."""
    files = {name: solids.REPO / "CAD" / f"{step}.step" for name, (step, *_) in PARTS.items()}
    sources = [solids.REPO / "sim" / f for f in ("holders.py", "outlines.py", "apps/tool_change.py", "apps/tool_change.toml")]
    return {n: hashlib.sha256(f.read_bytes()).hexdigest()[:16] for n, f in files.items()} | {f"how {f.name} makes the shapes": hashlib.sha256(stamp._text(f).encode()).hexdigest()[:16] for f in sources}


def behind():
    """What has changed since this last passed, in words."""
    if not PASSED.exists():
        return ["not held against the drawn metal in this copy yet: python sim/shapes_check.py"]
    then, now = json.loads(PASSED.read_text(encoding="utf-8")), _marks()
    new = [n for n in now if then.get(n) != now[n]]
    return [f"changed since it was held against the drawn metal: {', '.join(new)}: python sim/shapes_check.py"] if new else []


def hulls(model, body, start):
    """The simulator's pieces of a part, in the body's own frame, mm."""
    out, turn = [], np.zeros(9)
    for g in range(model.ngeom):
        geom = model.geom(g)
        if model.body(model.geom_bodyid[g]).name == body and geom.name.startswith(f"{start}, piece ") and model.geom_contype[g]:
            i = model.geom_dataid[g]
            mujoco.mju_quat2Mat(turn, model.geom_quat[g])
            corners = model.mesh_vert[model.mesh_vertadr[i]:model.mesh_vertadr[i] + model.mesh_vertnum[i]]
            out.append(ConvexHull(1000 * (corners @ turn.reshape(3, 3).T + model.geom_pos[g])))
    return out


def distance(p, shape):
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    return BRepExtrema_DistShapeShape(BRepBuilderAPI_MakeVertex(solids.pnt(p)).Vertex(), shape).Value()


def _from_the_axis(points):
    """How far along J6's axis from the tool face, outwards, and how far from the axis."""
    seen = (points - tool_change.FACE[:3, 3]) @ tool_change.FACE[:3, :3]
    return seen[:, 2], np.hypot(seen[:, 0], seen[:, 1])


def taped():
    """The holder's plate with the tape in its recess: drawn as if that were metal."""
    sys.path.append(str(solids.REPO / "CAD" / "trials"))
    import outside
    outside.sizes(HOLDER_TAPE=0.0, HOLDER_FLOOR=dims.HOLDER_FLOOR + dims.HOLDER_TAPE)
    plate = solids.pieces(outside.part("holder plate").shape())[0]
    outside.sizes()
    return plate


def held_against(name):
    step, body, what = PARTS[name]
    pieces = hulls(holders.drawn(TOOL if TOOL in body else "hotend", (0, 0, 0), 0, False), body, f"{body}, {what}" if what else f"{TOOL}, {name}" if body == TOOL else name)
    by = np.array(next(at for part, _, at in tool_change.holder_parts(body.split(", ")[1])[0] if part == what), float) if what else np.zeros(3)
    part = taped() if step == "rack/holder-plate" else solids.pieces(solids.step(solids.REPO / "CAD" / f"{step}.step"))[0]
    probe, rng = solids.Probe(part), np.random.default_rng(1)
    points = np.array([p for face in solids.faces(part) for p, _ in probe.samples(face, 13, 11)]) + by
    if not what:
        along, away = _from_the_axis(points)
        points = points[away > outlines.MIDDLE]
    out = np.min([(points @ h.equations[:, :3].T + h.equations[:, 3]).max(axis=1) for h in pieces], axis=0)
    tris = np.concatenate([h.points[h.simplices] for h in pieces])
    area = np.linalg.norm(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), axis=1)
    on = np.einsum("nk,nkj->nj", rng.dirichlet((1, 1, 1), SAMPLES), tris[rng.choice(len(tris), SAMPLES, p=area / area.sum())])
    if not what:
        on = on[_from_the_axis(on)[1] > (dims.RING_D / 2 - 2 if name == "lock ring" else outlines.MIDDLE + AIR)]          # the ring's ways and slots are for the heads alone, and those are not touched
    whole = meshes.filled(part)
    metal, up = solids.Probe(whole), np.array([0, 0, 1.0]) if what else tool_change.FACE[:3, 2]
    side = np.eye(3)[int(abs(up[0]) > .5)]
    ways = [side * math.cos(a) + np.cross(up, side) * math.sin(a) for a in np.radians(np.arange(0, 360, 15))]
    air, worst = 0.0, None
    for p in on - by:
        if not metal.metal(p) and (off := distance(p, whole)) > max(air, 0.02) and any(metal.free(p, way) for way in ways):       # a hole or a pocket inside its outline counts as filled
            air, worst = off, p
    return name, len(pieces), float(out.max()), (points[out.argmax()] - by).round(1).tolist(), air, worst if worst is None else worst.round(1).tolist()


def seats():
    """Balls, pins and screws in the drawn metal: how far each is off its place, mm."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    model = holders.drawn(TOOL, (0, 0, 0), 0, False)
    plate, flange = (solids.pieces(solids.step(solids.REPO / "CAD" / "wrist" / f"{n}.step"))[0] for n in ("tool-plate", "tool-flange"))
    out, turn = {"a ball in the tool plate": [], "a pin in the flange": [], "a shoulder screw over its thread": []}, np.zeros(9)
    for g in range(model.ngeom):
        geom, at = model.geom(g), model.geom_pos[g] * 1000
        mujoco.mju_quat2Mat(turn, model.geom_quat[g])
        axis = turn.reshape(3, 3)[:, 2]
        if geom.name.startswith("ball "):
            out["a ball in the tool plate"].append(distance(at, plate) - dims.BALL / 2)
        elif geom.name.startswith("pin "):
            ends = [at + s * axis for s in (-1, 1)]             # its middle: the pocket goes on past its ends
            out["a pin in the flange"].append(BRepExtrema_DistShapeShape(BRepBuilderAPI_MakeEdge(*map(solids.pnt, ends)).Edge(), flange).Value() - dims.SEAT_PIN / 2)
        elif geom.name.startswith(f"{TOOL}, tool plate, shoulder screw") and geom.name.endswith("head"):
            out["a shoulder screw over its thread"].append(min(np.linalg.norm(np.cross(h["at"] - at, h["axis"])) for h in solids.Probe(plate).rounds()
                                                               if h["whole"] and abs(h["axis"] @ axis) > .999 and abs(2 * h["r"] - dims.STUD_TAP) < .05))
    return {what: (len(off), max(off, key=abs)) for what, off in out.items()}


def under_the_heads():
    """The drawn ring under the three screws' heads, turned from locked to open: how much higher than in its seat each head stands, mm, where one is on the ring; and from where on it can pass."""
    ring = solids.pieces(solids.step(solids.REPO / "CAD" / "wrist" / "lock-ring.step"))[0]
    tris = (meshes.triangles(ring, .01, .1) - tool_change.FACE[:3, 3]) @ tool_change.FACE[:3, :3]        # in the tool face's frame, which looks out of the flange
    a, b, c = (tris[:, k, :2] for k in range(3))
    twice = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    level = np.abs(twice) > 1e-9
    a, b, c, twice, high = a[level], b[level], c[level], twice[level], tris[level][:, :, 2]
    r, w = np.meshgrid(np.linspace(0.05, dims.STUD_HEAD / 2, 12), np.radians(np.arange(0, 360, 6)))
    disc = np.column_stack([(r * np.cos(w)).ravel(), (r * np.sin(w)).ravel()])
    turned, stands = np.arange(0.0, -dims.MOUNT_TURN - 0.05, -0.1), []
    for angle in dims.MOUNT_STUDS:
        spot = (np.linalg.inv(tool_change.FACE) @ [*mounts.on_flange(dims.MOUNT_AT, angle, 0.0), 1.0])[:2]
        row = []
        for t in np.radians(turned):
            back = t * tool_change.RING_WAY                     # the heads go round the ring as the ring goes round them, the other way
            q = (disc + spot) @ np.array([[math.cos(back), -math.sin(back)], [math.sin(back), math.cos(back)]])
            u = ((q[:, None, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (q[:, None, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / twice
            v = ((b[:, 0] - a[:, 0]) * (q[:, None, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (q[:, None, 0] - a[:, 0])) / twice
            hit = (u >= 0) & (v >= 0) & (u + v <= 1)
            z = np.where(hit, high[:, 0] + u * (high[:, 1] - high[:, 0]) + v * (high[:, 2] - high[:, 0]), np.inf).min(axis=1)     # its back is the side away from the tool
            row.append(-z.min() if np.isfinite(z).any() else np.nan)
        stands.append(row)
    stands = np.array(stands)
    return turned, stands - stands[:, :1]


def heads_as_worked_out():
    """(what, degrees in sim/holders.py, the drawn ring's at the three heads, which side is the safe one)."""
    turned, stands = under_the_heads()
    return [("the heads can come out of the ring", holders.HEADS_FREE, [float(turned[np.flatnonzero(np.isnan(row))[0]]) for row in stands], -1)]


def on_the_pads():
    """mm between the drawn ring and the drawn pads: as it is drawn, and turned back towards open by 10 degrees. And what they share as drawn, mm³."""
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    ring = solids.pieces(solids.step(solids.REPO / "CAD" / "wrist" / "lock-ring.step"))[0]
    pads = [solids.own_board(item) for item, _ in solids.bought(()) if item["name"].startswith("lock pad")]
    back = np.eye(4)
    c, s = math.cos(math.radians(10)), math.sin(math.radians(10)) * -tool_change.RING_WAY
    back[:2, :2] = [[c, -s], [s, c]]
    back = tool_change.FACE @ back @ np.linalg.inv(tool_change.FACE)
    apart = [[BRepExtrema_DistShapeShape(r, p).Value() for p in pads] for r in (ring, solids.placed(ring, back))]
    return apart, max(solids.common(ring, p) for p in pads)


def waits():
    """How near the balls come to the holder while a tool turns in it, mm; and how far inside the places it stands on each waiting tool's weight lies, mm."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    drawn, floor = solids.tool_parts(), dims.HOLDER_FACE - dims.TOOL_PLATE
    at = lambda name, turn: np.linalg.inv(tool_change.holder_at(name)) @ tool_change.held(name, turn) @ np.linalg.inv(tool_change.FACE)      # what is drawn on the arm, in the holder's frame
    near, more, opened = 9.0, tool_change.play(), tool_change.SHUT_AT + dims.MOUNT_TURN
    for turn in np.linspace(opened - dims.MOUNT_SHUTS[1] - more, opened + more, 25):
        for angle in dims.MOUNT_SEATS:
            ball = (at("hotend", turn) @ [*mounts.on_flange(dims.MOUNT_AT, angle, tool_mount.BALL_UP), 1.0])[:3] - [0, 0, LOW]
            near = min(near, BRepExtrema_DistShapeShape(solids.BRepPrimAPI_MakeSphere(solids.pnt(ball), dims.BALL / 2).Shape(), drawn["holder plate"]).Value())
    feet = BRepAlgoAPI_Common(solids.moved(solids.placed(drawn["tool plate"], at("hotend", opened)), (0, 0, -dims.HOLDER_TAPE - .05)), drawn["holder plate"]).Shape()
    corners = meshes.triangles(feet, .05, .1).reshape(-1, 3)
    edge, inside = ConvexHull(corners[np.abs(corners[:, 2] - floor + dims.HOLDER_TAPE) < .01, :2]).equations, {}
    for name in tool_change.TOOLS[1:]:
        m, d = tool_change.scene(tools=(name,), plate=name != "gripper")
        mujoco.mj_forward(m, d)
        weight = (np.linalg.inv(tool_change.holder_at(name)) @ [*d.subtree_com[m.body(name).id] * 1000, 1.0])[:2]
        inside[name] = -float((edge[:, :2] @ weight + edge[:, 2]).max())
    return near, inside


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    wrong, marks = 0, _marks()

    def say(good, line):
        nonlocal wrong
        wrong += not good
        print(f"{'pass' if good else 'FAIL'}  {line}", flush=True)

    with side_by_side(7) as pool:
        parts, small, heads, pads, waiting = pool.map(held_against, PARTS), pool.submit(seats), pool.submit(heads_as_worked_out), pool.submit(on_the_pads), pool.submit(waits)
        for name, count, out, at, air, there in parts:
            say(out < OUT and air < AIR, f"the {name}, {count} pieces: metal outside them {out:.2f} mm at most, air inside them {air:.2f}" + (f", at {at}" if out >= OUT else "") + (f", at {there}" if air >= AIR else ""))
        for what, (count, off) in small.result().items():
            say(count in (3, 6) and abs(off) < FITS, f"{what}: {count}, each within {abs(off):.2f} mm")
        for what, says, drawn, safe in heads.result():
            say(all(abs(says - at) < (SAFE if (says - at) * safe > 0 else ANGLE) for at in drawn), f"{what}: {says:.1f} degrees from locked by the simulator's sums, {', '.join(f'{at:.1f}' for at in drawn)} on the drawn ring")
        (now, back), shares = pads.result()
        say(max(now) < 0.02 and shares < 0.5, f"the ring as it is drawn lies on its three pads: {max(now):.3f} mm off at most, and {shares:.2f} mm³ in them")
        up = 10 * dims.RAMP_RISE * math.cos(SLOPE)
        say(max(abs(b - up) for b in back) < 0.03, f"10 degrees back towards open it is {', '.join(f'{b:.2f}' for b in back)} mm off them, {up:.2f} by the simulator's slope")
        near, inside = waiting.result()
        say(near >= CLEAR, f"the balls of a tool that turns in its holder, standing out as far as they may: {near:.2f} mm from the holder at least")
        for name, by in inside.items():
            say(by >= INSIDE, f"the waiting {name}: its weight lies {by:.0f} mm inside the places it stands on")
    if wrong:
        PASSED.unlink(missing_ok=True)
    else:
        PASSED.parent.mkdir(parents=True, exist_ok=True)
        PASSED.write_text(json.dumps(marks, indent=1), encoding="utf-8")
    print("Verdict:", f"FAIL, {wrong} of them" if wrong else "pass, what touches in a tool change is the drawn metal")
    return int(bool(wrong))


if __name__ == "__main__":
    raise SystemExit(main())
