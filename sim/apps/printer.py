"""The printing job: a hotend on the tool face, printing on a hot plate.

    python sim/apps/printer.py            check the build volume and the test paths
    python sim/apps/printer.py --view     watch the test paths in MuJoCo's viewer
    python sim/apps/printer.py where      where the plate can stand, for hotends of several lengths

The bench is described in printer.toml, next to this file.

The hotend is mounted with its nozzle at an angle to the flange's axis. A nozzle can be turned
about itself without changing the print; with the nozzle off the flange's axis that turn moves
the wrist, and a rule (nozzle_pose) uses it to keep the wrist away from its singular pose (J5 = 0)
and to keep J4 and J6 from winding up.

What is checked, all with the simulator's model:
  1. Build volume: at every 10 mm of the plate and at several heights, can the nozzle be there
     pointing straight down, and leaning each way, inside the joint limits with nothing touching?
  2. Test paths at printing speed: the plate's outline and a zigzag across it, at the first
     layer and at the top, then a dome printed in rings with the nozzle square to its surface.
     For each: reach, joint limits, joint speed, nothing touching, and how far the wrist's
     joints go.
  3. Small rings with the nozzle leaning all the way round the compass, at several places and
     heights: the same checks, on a tighter curve than the dome's.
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
sys.path.insert(0, str(REPO / "arm"))
sys.path.insert(0, str(REPO / "sim"))

import bought  # noqa: E402
import kinematics  # noqa: E402
import model as arm_model  # noqa: E402
import motion  # noqa: E402
import shapes  # noqa: E402

CFG = tomllib.loads(Path(__file__).with_suffix(".toml").read_text(encoding="utf-8"))
HOTEND, PLATE, PRINT = CFG["hotend"], CFG["plate"], CFG["print"]
GAP = 0.2   # nozzle above the surface on the first layer, mm
TOOL = {"hotend"}       # from arm/bought.toml. Flat layers are tried with the wrist camera on; for leaning ones it comes off,
CAMERA = {"wired camera"}     # because it would meet the plate


def drawn_nozzle():
    """The nozzle of the printhead that is on the tool, in the tool face's frame: where it begins and its tip."""
    origin, axes = bought.all_frames()["tool face"]
    return (np.array(next(s for s in bought.shapes(TOOL) if s["name"] == "nozzle")["ends"]) - origin) @ axes


def hotend(length=None):
    """The hotend as mounted, in the tool face's frame (x = up, z = out): the way its nozzle
    points, the nozzle's tip, the middle of its body, and the body's length along the nozzle."""
    length = HOTEND["length"] if length is None else length
    a = math.radians(HOTEND["angle"])
    along = np.array([math.sin(a), 0.0, math.cos(a)])
    body, tip = min(HOTEND["body"][2], length - 15.0), drawn_nozzle()[1] + along * (length - HOTEND["length"])
    return along, tip, tip - along * (length - body / 2), body


def tool_pose(length=None):
    """The working point: the nozzle's tip. Its z is the way the nozzle points, and its x is the
    side of the nozzle that the flange's axis leans to."""
    along, tip, _, _ = hotend(length)
    a = math.radians(HOTEND["angle"])
    return kinematics.pose([-math.cos(a), 0.0, math.sin(a)], along, tip)


def check_tool():
    """The nozzle has to point the way the drawn toolhead has it."""
    begins, tip = drawn_nozzle()
    drawn = (tip - begins) / np.linalg.norm(tip - begins)
    if abs(drawn - hotend()[0]).max() > .001:
        raise SystemExit(f"from the tool face, arm/bought.toml has the nozzle point along {drawn.round(3).tolist()}, printer.toml along {hotend()[0].round(3).tolist()}")


def block_xml(length):
    """A plain block in place of the toolhead, for lengths that are not drawn."""
    along, tip, middle, body = hotend(length)
    half = np.array([HOTEND["body"][0] / 2, HOTEND["body"][1] / 2, body / 2])
    text = shapes.box("hotend body", middle - half, middle + half, rgba="0.2 0.2 0.22 1", mass=HOTEND["mass"],
                      more=f'zaxis="{along[0]:.6g} 0 {along[2]:.6g}"')
    text += shapes.cylinder("nozzle", middle + along * body / 2, tip, HOTEND["nozzle"], rgba="0.8 0.6 0.2 1", mass=0.01)
    text += shapes.cylinder("hotend bracket", [0, 0, 0], middle, 30.0, rgba="0.5 0.5 0.55 1", mass=0.05)
    return text


def dome():
    """The test dome: its sphere's radius, its footprint's radius, and the height of its sphere's
    centre. It stands on print.flat_base of flat layers."""
    radius, base = 150.0, PLATE["size"][0] / 2 - 25.0
    return radius, base, PLATE["top_z"] + PRINT["flat_base"] - math.sqrt(radius**2 - base**2)


def world_xml(centre=None, with_dome=False):
    cx, cy = PLATE["centre"] if centre is None else centre
    sx, sy = PLATE["size"]
    top = PLATE["top_z"]
    text = shapes.box("hot plate", [cx - sx / 2, cy - sy / 2, top - PLATE["thickness"]],
                      [cx + sx / 2, cy + sy / 2, top], rgba="0.25 0.25 0.3 1")
    text += shapes.box("plate stand", [cx - sx / 2 + 20, cy - sy / 2 + 20, 0],
                       [cx + sx / 2 - 20, cy + sy / 2 - 20, top - PLATE["thickness"]], rgba="0.5 0.5 0.5 1")
    if with_dome:
        # The finished dome, in the way of the wrist and the hotend. 1 mm under size: where the
        # lean is held at print.lean the nozzle's rim dips that far into rings not yet printed.
        radius, _, centre_z = dome()
        text += (f'<geom name="finished dome" type="sphere" pos="{cx / 1000:.6g} {cy / 1000:.6g} {centre_z / 1000:.6g}" '
                 f'size="{(radius - 1.0) / 1000:.6g}" rgba="0.85 0.45 0.2 1"/>\n')
    return f'<body name="plate">\n{text}</body>\n'         # a body of its own: MuJoCo then also tests it against the first link


def nozzle_pose(point, lean_deg=0.0, lean_towards_deg=0.0):
    """Nozzle tip at `point`, pointing down, leaned by lean_deg so that its tip end swings towards
    the bearing lean_towards_deg (degrees from +X).

    A nozzle can be turned about itself without changing the print, and that turn decides where
    the wrist sits. The rule: the flange's axis leans away from the nozzle as nearly as it can
    towards the level direction print.turn degrees round from the bearing of the tip as seen from
    J1. That direction never comes near the nozzle's own, so the rule has no pose where it breaks
    down, and it comes back to where it started when the lean goes all the way round."""
    lean, b = math.radians(lean_deg), math.radians(lean_towards_deg)
    out = np.array([math.sin(lean) * math.cos(b), math.sin(lean) * math.sin(b), -math.cos(lean)])
    t = math.atan2(point[1], point[0]) + math.radians(PRINT["turn"])
    side = np.array([math.cos(t), math.sin(t), 0.0])
    return kinematics.pose(side - out * (out @ side), out, point)


def joints_for(arm, pose):
    """The joint angles a print uses for a nozzle pose, or None if there are none inside the
    limits: arm facing the nozzle, elbow up, and J5 on the side it keeps for the whole print
    (print.wrist). That is one answer per pose, the same whatever came before it."""
    for q in arm.ik(pose):
        if arm.working(q) and q[4] * PRINT["wrist"] > 0.0:
            return q
    return None


def clear(model, data, q):
    data.qpos[:6] = q
    mujoco.mj_kinematics(model, data)
    mujoco.mj_collision(model, data)
    return all(c.dist >= 0.0 for c in data.contact[: data.ncon])


def reachable(arm, model, data, pose):
    q = joints_for(arm, pose)
    return q is not None and clear(model, data, q)


def build_volume(arm, model, data):
    """Layer by layer, the share of the plate the nozzle can reach, upright and leaning."""
    cx, cy = PLATE["centre"]
    sx, sy = PLATE["size"]
    xs = np.arange(cx - sx / 2, cx + sx / 2 + 1, 10.0)
    ys = np.arange(cy - sy / 2, cy + sy / 2 + 1, 10.0)
    heights = [GAP, 10.0, 25.0] + [float(h) for h in range(50, int(PRINT["height"]) + 1, 50)]
    lean = PRINT["lean"]
    print(f"1. Build volume over the {sx:.0f} x {sy:.0f} mm plate (share of the plate reached):")
    print(f"     height above plate   nozzle upright   leaning {lean:.0f} deg, all four ways")
    print("     (leaning is not checked on the bare plate: there a leaning nozzle's edge touches it;")
    print("      low over the plate what stops a lean is the wrist, which sits beside the nozzle)")
    all_upright = True
    for h in heights:
        z = PLATE["top_z"] + h
        upright = leaning = 0
        for x in xs:
            for y in ys:
                upright += reachable(arm, model, data, nozzle_pose([x, y, z]))
                leaning += h > 1.0 and all(reachable(arm, model, data, nozzle_pose([x, y, z], lean, b)) for b in (0, 90, 180, 270))
        n = len(xs) * len(ys)
        all_upright &= upright == n
        leaning_text = f"{100 * leaning / n:5.0f} %" if h > 1.0 else "     -"
        print(f"     {h:6.1f} mm            {100 * upright / n:5.0f} %           {leaning_text}")
    return all_upright


def layer_points(z, spacing):
    """The plate's outline, then a zigzag across it, as points `spacing` apart."""
    cx, cy = PLATE["centre"]
    hx, hy = PLATE["size"][0] / 2 - 5, PLATE["size"][1] / 2 - 5
    corners = [(cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy), (cx - hx, cy - hy)]
    y = cy - hy + 20
    while y <= cy + hy - 20:
        corners += [(cx - hx + 20, y), (cx + hx - 20, y), (cx + hx - 20, y + 20), (cx - hx + 20, y + 20)]
        y += 40
    pts = []
    for (x0, y0), (x1, y1) in zip(corners, corners[1:]):
        n = max(1, int(round(math.hypot(x1 - x0, y1 - y0) / spacing)))
        pts += [[x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, z] for i in range(n)]
    return [nozzle_pose(p) for p in pts]


def ring_points(centre, r, lean, spacing):
    """One ring about the upright line through `centre`, the nozzle's tip end leaning towards
    that line. It starts and ends on the +X side of the centre."""
    n = max(8, int(round(2 * math.pi * r / spacing)))
    return [nozzle_pose([centre[0] + r * math.cos(a), centre[1] + r * math.sin(a), centre[2]], lean, math.degrees(a) + 180.0)
            for a in (2 * math.pi * k / n for k in range(n + 1))]


def dome_points(spacing):
    """Rings up the dome, 4 mm apart and all the same way round, the nozzle square to the dome's
    surface but never leaning more than print.lean, with a straight move at printing speed from
    each ring to the next."""
    cx, cy = PLATE["centre"]
    radius, r, centre_z = dome()
    poses, rings = [], []
    while r > 20.0:
        rings.append((r, centre_z + math.sqrt(radius**2 - r * r) + GAP, min(math.degrees(math.asin(r / radius)), PRINT["lean"])))
        r -= 4.0
    for ring, (r, z, lean) in enumerate(rings):
        poses += ring_points([cx, cy, z], r, lean, spacing)
        if ring + 1 < len(rings):
            r1, z1, lean1 = rings[ring + 1]
            n = max(1, int(round(math.hypot(r1 - r, z1 - z) / spacing)))
            poses += [nozzle_pose([cx + r + (r1 - r) * i / n, cy, z + (z1 - z) * i / n], lean + (lean1 - lean) * i / n, 180.0)
                      for i in range(1, n)]
    return poses


def lean_rings(spacing):
    """A harder probe than the dome: small rings with the nozzle leaning print.lean inwards, so
    the lean goes once round the compass in each, at five places on the plate and at several
    heights. Returns (name, poses) per ring."""
    cx, cy = PLATE["centre"]
    r = PRINT["ring"]
    d = PLATE["size"][0] / 2 - r - 5.0
    places = (("nearest J1", -d, 0), ("near corner", -d, d), ("middle", 0, 0), ("farthest", d, 0), ("far corner", d, -d))
    return [(f"{name}, {h} mm up", ring_points([cx + dx, cy + dy, PLATE["top_z"] + h], r, PRINT["lean"], spacing))
            for h in range(50, int(PRINT["height"]) + 1, 50) for name, dx, dy in places]


def check_path(arm, model, data, poses):
    """Reach, limits, speed and contact for one path, and what it asks of the wrist. Returns a
    dict: ok, words (the result as text) and, if the path is in reach, path, speed (each joint's
    fastest, deg/s) and touch (points with something touching)."""
    path = []
    for i, pose in enumerate(poses):
        q = joints_for(arm, pose)
        if q is None:
            p = pose[:3, 3]
            return {"ok": False, "words": f"FAIL, pose {i} of {len(poses)} is out of reach or past a joint limit: "
                                          f"nozzle at ({p[0]:.0f}, {p[1]:.0f}, {p[2]:.0f}) mm"}
        path.append(q)
    path = np.array(path)
    _, speed_ok = motion.speed_report(path, arm.names)
    speed = np.degrees(np.abs(np.diff(path, axis=0)).max(axis=0)) / motion.DT
    touch, pairs = 0, {}
    for q in path[::5]:
        if not clear(model, data, q):
            touch += 1
            for c in data.contact[: data.ncon]:
                if c.dist < 0:
                    pair = " / ".join(sorted((arm_model.thing(model.geom(c.geom1).name), arm_model.thing(model.geom(c.geom2).name))))
                    pairs[pair] = min(pairs.get(pair, 0.0), c.dist * 1000)
    ok = speed_ok and touch == 0
    fastest = int(np.argmax(speed / motion.allowed_speeds()))
    words = (f"{'pass' if ok else 'FAIL'}: {len(path) * motion.DT:.0f} s, in reach and inside limits; "
             f"fastest joint {arm.names[fastest]} at {speed[fastest]:.0f} of {motion.allowed_speeds()[fastest]:.0f} deg/s; "
             f"points with something touching: {touch}"
             + (f" ({', '.join(f'{k} by {-v:.1f} mm' for k, v in sorted(pairs.items(), key=lambda kv: kv[1])[:4])})" if pairs else "")
             + f"; {wrist_words([path])}")
    return {"ok": ok, "words": words, "path": path, "speed": speed, "touch": touch}


def wrist_words(paths):
    deg = np.degrees(np.vstack(paths))
    return (f"J5 from {deg[:, 4].min():.0f} to {deg[:, 4].max():.0f} deg, J4 from {deg[:, 3].min():.0f} to {deg[:, 3].max():.0f}, "
            f"J6 from {deg[:, 5].min():.0f} to {deg[:, 5].max():.0f}")


def test_paths(arm, model, data):
    """Returns (paths for the viewer, flat layers passed, leaning paths passed)."""
    spacing = PRINT["speed"] * motion.DT
    print(f"2. Test paths at {PRINT['speed']:.0f} mm/s:")
    paths, planar_ok, leaning_ok = [], True, True
    flat_model, flat_data = arm_model.load_model(world=world_xml(), fitted=TOOL | CAMERA)
    for name, poses in (
        ("first layer, outline and zigzag", layer_points(PLATE["top_z"] + GAP, spacing)),
        (f"layer at {PRINT['height']:.0f} mm", layer_points(PLATE["top_z"] + PRINT["height"], spacing)),
    ):
        result = check_path(arm, flat_model, flat_data, poses)
        print(f"   {name}, camera on: {result['words']}")
        planar_ok &= result["ok"]
        if "path" in result:
            paths.append((result["path"], poses))
    # The dome is checked with the finished dome standing on the plate, in the way.
    dome_model, dome_data = arm_model.load_model(world=world_xml(with_dome=True), fitted=TOOL)
    poses = dome_points(spacing)
    result = check_path(arm, dome_model, dome_data, poses)
    print(f"   dome on {PRINT['flat_base']:.0f} mm of flat layers, in rings all the same way round, nozzle square to it up to "
          f"{PRINT['lean']:.0f} deg, camera off: {result['words']}")
    leaning_ok &= result["ok"]
    if "path" in result:
        paths.append((result["path"], poses))

    rings = [(name, check_path(arm, model, data, poses)) for name, poses in lean_rings(spacing)]
    print(f"3. Rings of {PRINT['ring']:.0f} mm radius, the nozzle leaning {PRINT['lean']:.0f} deg inwards, at {PRINT['speed']:.0f} mm/s, "
          f"at five places on the plate and {len(rings) // 5} heights:")
    print(f"   {sum(r['ok'] for _, r in rings)} of {len(rings)} pass")
    for name, result in rings:
        if not result["ok"]:
            print(f"   {name}: {result['words']}")
        leaning_ok &= result["ok"]
    reached = [(name, r) for name, r in rings if "path" in r]
    if reached:
        rated = motion.allowed_speeds()
        name, worst = max(reached, key=lambda nr: float((nr[1]["speed"] / rated).max()))
        fastest = int(np.argmax(worst["speed"] / rated))
        print(f"   fastest joint {arm.names[fastest]} at {worst['speed'][fastest]:.0f} of {rated[fastest]:.0f} deg/s ({name}); "
              f"points with something touching: {sum(r['touch'] for _, r in reached)}; {wrist_words([r['path'] for _, r in reached])}")
    return paths, planar_ok, leaning_ok


def where():
    """Where the plate's centre can stand in front of J1, for hotends of several lengths."""
    sx, sy = PLATE["size"]
    print(f"Where a {sx:.0f} x {sy:.0f} mm plate can stand (its centre's distance in front of J1), nozzle upright,")
    print(f"surface {PLATE['top_z']:.0f} mm above the bench, by hotend length (its back to the nozzle tip):")
    for length in (40, 80, 120, 160, 200, 250):
        arm = kinematics.load().with_tool(tool_pose(length))
        model, data = arm_model.load_model(tool=block_xml(length))
        rows = []
        for height in (0.0, 100.0, 200.0, 300.0):
            z = PLATE["top_z"] + max(height, GAP)
            ring = [r for r in range(60, 801, 10) if reachable(arm, model, data, nozzle_pose([float(r), 0.0, z]))]
            if not ring:
                rows.append(None)
                continue
            # J1 turns the picture, so what is reached is a ring: the plate must fit inside it.
            inner, outer = ring[0], ring[-1]
            fits = [c for c in range(100, 700, 10) if c - sx / 2 >= inner and math.hypot(c + sx / 2, sy / 2) <= outer]
            rows.append((min(fits), max(fits)) if fits else None)
        tallest = max((h for h, r in zip((0, 100, 200, 300), rows) if r), default=None)
        usable = [r for r in rows[:3] if r]
        if len(usable) == 3:
            lo, hi = max(r[0] for r in usable), min(r[1] for r in usable)
            band = f"centre {lo} to {hi} mm for prints up to 200 mm tall" if lo <= hi else "no one place serves 0 to 200 mm"
        else:
            band = "a print 200 mm tall does not fit"
        print(f"  {length:4d} mm: {band}; tallest layer the whole plate reaches somewhere: {tallest} mm")


def show(model, data, paths):
    """Play the test paths in the viewer, leaving a trail where the nozzle has been."""
    with mujoco.viewer.launch_passive(model, data) as viewer:
        while viewer.is_running():
            viewer.user_scn.ngeom = 0
            for path, poses in paths:
                for i, q in enumerate(path):
                    if not viewer.is_running():
                        return
                    data.qpos[:6] = q
                    mujoco.mj_forward(model, data)
                    if i % 8 == 0 and viewer.user_scn.ngeom < viewer.user_scn.maxgeom:
                        g = viewer.user_scn.geoms[viewer.user_scn.ngeom]
                        mujoco.mjv_initGeom(g, mujoco.mjtGeom.mjGEOM_SPHERE, np.array([0.0015, 0, 0]),
                                            poses[i][:3, 3] / 1000.0, np.eye(3).flatten(),
                                            np.array([0.9, 0.3, 0.1, 1.0], dtype=np.float32))
                        viewer.user_scn.ngeom += 1
                    viewer.sync()
                    time.sleep(motion.DT / 4)


def main() -> int:
    if "where" in sys.argv[1:]:
        where()
        return 0
    check_tool()
    arm = kinematics.load().with_tool(tool_pose())
    model, data = arm_model.load_model(world=world_xml(), fitted=TOOL)
    volume_ok = build_volume(arm, model, data)
    paths, planar_ok, leaning_ok = test_paths(arm, model, data)
    print(f"Verdict, printing in flat layers: {'pass' if volume_ok and planar_ok else 'FAIL'}")
    print(f"Verdict, printing with a leaning nozzle (the dome and the rings): {'pass' if leaning_ok else 'FAIL'}")
    if "--view" in sys.argv:
        show(model, data, paths)
    return 0 if volume_ok and planar_ok and leaning_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
