"""Try a change to the metal before drawing it in Fusion.

Run:  python CAD/trials/trials.py cut                            the drawn parts, cut out of their blocks: clampings, minutes, tools, metal
      python CAD/trials/trials.py bend "wrist bracket 1" J4_LEG=14     a part (or "base") with other sizes than dims.py has, bent beside the
                                                                 drawn one: strength, weight, and what it does at the tool (two minutes, 20 GB)
      python CAD/trials/trials.py draw                           every part, every piece of the skin and what carries our boards drawn from the scripts as they are now, without Fusion: the STEP files
                                                                 that the checks and the simulator read (half a minute). A part that came out as
                                                                 it was keeps its file. Fusion draws the same parts from the same scripts when it is next open

What was learnt this way: docs/mechanics.md.
"""

from __future__ import annotations

import contextlib
import io
import json
import shutil
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "sim")]
import outside  # noqa: E402
import looked  # noqa: E402
import machining  # noqa: E402
import mill  # noqa: E402

MESH = 5.0
SAME = 0.5                          # mm³: two drawings of a part that differ by less are the same part
REFIX = 7.5                         # minutes to screw a plate down through its own holes before its outline is cut (assumed, 5 to 10)
CLAMP, METAL = 10.0, 13.0           # minutes for one clamping, and for 1 kg of block: about 4 USD of metal at 20 USD a machine hour (docs/mechanics.md)

LAST = ("base plate", "base top", "upper arm", "forearm", "forearm end wall", "tool flange")       # their outline is cut last, the plate screwed down
MADE_OF = {"forearm": ["forearm", "forearm end wall"], "base": ["base plate", "base top", "base post 1"]}
BODY = {"base": 0, "shoulder bracket": 1, "upper arm": 2, "forearm": 3, "wrist bracket 1": 4, "wrist bracket 2": 5}


def file(name):
    return f"{next(f for f, names in outside.FOLDER.items() if name in names)}/{name.replace(' ', '-')}.step"


def make(name, home, **sizes):
    """One part, drawn with these sizes, as a STEP file under `home`."""
    outside.sizes(**sizes)
    with contextlib.redirect_stdout(io.StringIO()):
        shape = outside.part(name).shape()
        (home / file(name)).parent.mkdir(parents=True, exist_ok=True)
        outside.write(shape, home / file(name))
    return shape


def bend(link, sizes):
    """One part by finite elements: its compliance, strength, weight."""
    import fea
    home, weight = Path(tempfile.mkdtemp()), []
    for n in outside.NAMES:
        (home / file(n)).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(outside.CAD / file(n), home / file(n))
    for n in MADE_OF.get(link, [link]):
        g = mill.GProp_GProps()
        mill.BRepGProp.VolumeProperties_s(make(n, home, **sizes), g)
        c = g.CentreOfMass()
        weight.append((g.Mass() * 2.7e-6 * (4 if n == "base post 1" else 1), [c.X(), c.Y(), c.Z()]))
    fea.HERE = home
    _, margin, entry = fea.base(MESH) if link == "base" else fea.link(link, MESH)
    shutil.rmtree(home, ignore_errors=True)
    return dict(compliance=entry["compliance"], margin=margin, weight=weight)


def at_the_tool(link, sizes, drawn, tried):
    """(what 10 N sideways moves the tool at work and stretched, µm; what the shoulder motor holds, N·m) for the drawn arm and with the change."""
    import dynamics as dy
    entries = json.loads((outside.CAD / "fea.json").read_text(encoding="utf-8"))
    entries.pop("last run")
    m, d, joints = dy.loaded_model()
    work, b, out = dy.work_pose(), BODY[link], []
    real = dy.json.loads
    for new in (drawn, tried):
        links = json.loads(json.dumps(entries))
        links[link]["compliance"] = (np.array(entries[link]["compliance"]) + np.array(new["compliance"]) - np.array(drawn["compliance"])).tolist()
        if new is tried:                                            # J5 and all beyond it stand as much further out as the leg on J4 is thicker
            m.body_pos[5][0] += (sizes.get("J4_LEG", outside.FRESH["J4_LEG"]) - outside.FRESH["J4_LEG"]) / 1000
            for (kg, c), (kg0, _) in zip(new["weight"], drawn["weight"]):
                if b:
                    dy.pose(m, d, np.zeros(6))
                    moment = m.body_ipos[b] * m.body_mass[b] + (kg - kg0) * (np.array(c) / 1000 - d.xpos[b])
                    m.body_mass[b] += kg - kg0
                    m.body_ipos[b] = moment / m.body_mass[b]
        dy.json.loads = lambda *_: links
        springs = dy.springs(joints)
        dy.json.loads = real
        dy.pose(m, d, np.zeros(6))
        hold = abs(dy.joint_wrench(m, d, 1, joints[1])[0])
        out.append([1e7 * sum(dy.tip_give(m, d, dy.placed(m, d, q, springs)).values())[1] for q in (work, np.zeros(6))] + [hold])
    return out


def compare(link, sizes):
    with ProcessPoolExecutor(2, max_tasks_per_child=1) as pool:     # each takes some 10 GB
        drawn, tried = pool.map(bend, (link, link), ({}, sizes))
    a, b = at_the_tool(link, sizes, drawn, tried)
    grams = 1000 * sum(t[0] - w[0] for t, w in zip(tried["weight"], drawn["weight"]))
    print(f"{link}, {', '.join(f'{k} {v:g} instead of {outside.FRESH[k]:g}' for k, v in sizes.items())}: {grams:+.0f} g")
    print(f"  10 N sideways moves the tool {b[0]:.0f} µm at work instead of {a[0]:.0f}, stretched {b[1]:.0f} instead of {a[1]:.0f}")
    print(f"  payload {(a[2] - b[2]) / 9.81 / .6811 * 1000:+.0f} g for the same load on the shoulder motor")
    if link != "base":
        print(f"  margin to yield at the joints' own limits x{tried['margin']:.1f} instead of x{drawn['margin']:.1f}")


def cut(name):
    sides, skins, refix = machining.SETUPS[name], machining.SUPPLIED.get(name, ()), name in LAST
    job = mill.Job(mill.solids.step(outside.CAD / file(name)), skins=skins, name=name)
    return name, mill.total(job, sides), job.stock, len(job.holes), REFIX * refix


def cutting():
    print(f"{'part':<18}{'metal, block':<18}{'block, mm':<16}clampings  cutting   holes  tools  work   left standing")
    all_, tools = np.zeros(5), set()
    with ProcessPoolExecutor(4) as pool:
        for name, r, stock, holes, refix in pool.map(cut, machining.SETUPS):
            work = r["cutting"] + CLAMP * r["clampings"] + METAL * r["stock_kg"] + refix
            all_ += (r["part_kg"], r["stock_kg"], r["clampings"], r["cutting"], work)
            tools |= r["tools"]
            print(f"{name:<18}{r['part_kg']:.2f} of {r['stock_kg']:.2f} kg   {' x '.join(f'{x:.0f}' for x in stock):<16}{r['clampings']:>5}{r['cutting']:>10.0f} min{holes:>6}"
                  f"{len(r['tools']):>7}{work:>7.0f}{r['left']:>9.0f} mm³" + ("   GOUGED" if r["gouge"] else ""))
    print(f"{'all':<18}{all_[0]:.2f} of {all_[1]:.1f} kg{'':<18}{all_[2]:>6.0f}{all_[3]:>10.0f} min{len(tools):>13}{all_[4]:>7.0f}")
    print("tools:", ", ".join(sorted(tools, key=lambda t: (t.split()[0], float(t.split()[-1].lstrip("M")) if t[-1].isdigit() else 0))))


def one(what):
    """Draws ("part", its name) or ("skin", the section), and says which files came out another, and which there are."""
    kind, name = what
    if kind == "part":
        outside.sizes()
        with contextlib.redirect_stdout(io.StringIO()):
            shapes = {file(name): outside.part(name).shape()}
    else:
        shapes = outside.skin(name)
    return [step for step, shape in shapes.items() if replace(outside.CAD / step, shape)], list(shapes)


def replace(path, new):
    """Puts a part in the place of the one there is only if it came out another: the shop's programs hang on the file."""
    if path.exists():
        old = mill.solids.step(path)
        both = mill.solids.common(old, new)
        if max(mill.solids.volume(old), mill.solids.volume(new)) - both < SAME:
            return False
    home = Path(tempfile.mkdtemp())
    outside.write(new, home / path.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(home / path.name, path)
    home.rmdir()
    return True


def draw():
    import stamp
    with ProcessPoolExecutor(8) as pool:
        done = list(pool.map(one, [*(("part", n) for n in outside.NAMES), *(("skin", n) for n in outside.kf.SECTIONS)]))
    new, all_ = ([f for d in done for f in d[k]] for k in (0, 1))
    (outside.CAD / "skin" / "seats.toml").write_text(outside.kf.seats_text(), encoding="utf-8")
    left = looked.Looked("drawn", [*looked.steps(), *(file(n) for n in outside.cf.PARTS)])
    left.at(*all_)
    if left.missing():
        raise SystemExit("\n".join(left.missing()))
    stamp.write(all_)
    print(f"\nnew: {', '.join(new) or 'none'}; the other {len(all_) - len(new)} files came out as they were. Now run python CAD/bought/write_steps.py and python check.py")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    what, *more = sys.argv[1:] or [""]
    if what == "cut":
        cutting()
    elif what == "bend" and len(more) > 1:
        compare(more[0], {k: float(v) for k, v in (m.split("=") for m in more[1:])})
    elif what == "draw":
        draw()
    else:
        print(__doc__)
