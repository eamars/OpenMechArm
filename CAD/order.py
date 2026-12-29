"""In which order the arm goes together (arm/order.toml), and what is already there when a screw goes in.

Run:  python CAD/order.py          prints what holds at every step, then the steps
"""

from __future__ import annotations

import re
import sys
import tomllib
from functools import lru_cache
from pathlib import Path

import numpy as np


@lru_cache
def _order():
    return tomllib.loads((Path(__file__).resolve().parents[1] / "arm" / "order.toml").read_text(encoding="utf-8"))


def steps():
    return _order()["step"]


@lru_cache
def _colours():
    """The colours of a signal's or a line's wires, by its name in arm/wiring.toml."""
    text = tomllib.loads((Path(__file__).resolve().parents[1] / "arm" / "wiring.toml").read_text(encoding="utf-8"))
    return {n: s["colours"] for n, s in text["signal"].items() if "colours" in s} | {w["name"]: w["colours"] for w in text["line"] if "colours" in w}


@lru_cache
def _bench():
    """What CAD/bench.py knows of the bench top: every hole, and where the base plate stands on it."""
    import bench
    import dims
    half = np.array(dims.BASE_PLATE[:2]) / 2
    holes = {}
    for what, _, x, y in bench.holes():
        its = holes.setdefault(what, [])
        its.append(f"{abs(x):.0f} mm {'behind' if x < 0 else 'in front of'} {'that' if its else "the base plate's rear"} edge and {y:.0f} mm across")
    return holes, dict(size=f"{bench.FRONT - bench.REAR:.0f} x {bench.RIGHT - bench.LEFT:.0f} mm", rear=f"{-half[0] - bench.REAR:.0f} mm", side=f"{-half[1] - bench.LEFT:.0f} mm")


def words(text, **own):
    """A sentence of arm/order.toml with the colours of its wires in it: {CAN} for all of a signal's or a line's, {CAN, 1} for one; {torque: converter} for how hard a group of screws is tightened. {step: Beginning of its text} for a step's number, {limit: J1} for how far a joint goes, {holes: the camera's mast} for where those go through the bench top, {bench: size}, {bench: rear}, {bench: side} for the top and where the base plate stands on it. `own`: what else may stand in brackets."""
    def said(m):
        name, _, one = m[1].rpartition(", ") if re.search(r", \d$", m[1]) else (m[1], "", "")
        if name in own:
            return str(own[name])
        if name.startswith("torque: "):
            return f"{_order()['tight'][name[8:]]['nm']:g} N·m"
        if name.startswith("step: "):
            at = [i for i, step in enumerate(steps(), 1) if step["do"].startswith(name[6:])]
            if len(at) != 1:
                raise SystemExit(f"arm/order.toml: {m[0]} is the beginning of {len(at)} steps")
            return f"step {at[0]}"
        if name.startswith("holes: "):
            return ", and ".join(_bench()[0][name[7:]])
        if name.startswith("bench: "):
            return _bench()[1][name[7:]]
        if name.startswith("limit: "):
            low, high = next(j["limit"] for j in tomllib.loads((Path(__file__).parents[1] / "arm" / "arm.toml").read_text(encoding="utf-8"))["joint"] if j["name"] == name[7:])
            return f"±{high:g}°" if low == -high else f"{low:g}° to {high:+g}°"
        if name not in _colours():
            raise SystemExit(f"arm/order.toml: neither a signal nor a line of arm/wiring.toml with colours: {m[0]}")
        return _colours()[name][int(one) - 1] if one else " and ".join(_colours()[name])
    return re.sub(r"\{([^{}]+)\}", said, text)


def like(name, table):
    """What a table says of a name: under the name itself, or under a beginning that ends in *. The longest counts."""
    keys = [k for k in table if (name.startswith(k[:-1]) if k.endswith("*") else name == k)]
    return max(keys, key=len) if keys else None


def tight(group):
    """How hard a group of screws is tightened, in words; None where the table does not say it yet."""
    t = _order()["tight"].get(like(group, _order()["tight"]))
    if t and "open" in t:
        return f"how tight, and whether with thread glue, is not settled yet: {t['open']}"
    return t and (f"{t['nm']:g} N·m" if "nm" in t else f"by hand until {t.get('until', 'the head sits')}") + (", thread glue on its end" if t["glue"] else ", no thread glue") + (f": {t['why']}" if "why" in t else "")


def _names(step, known):
    """What a step adds; a * at the end stands for every known name that starts so."""
    return [n for a in step["adds"] for n in ([k for k in known if k.startswith(a[:-1])] if a.endswith("*") else [a])]


def there(known, thing=None, screws=None, before=False):
    """All of `known` that is there when a thing is fitted or a group of screws goes in (before: just before that step): on the arm, or on
    the unit still apart from it."""
    units, mine = {}, set(known)
    for step in steps():
        unit = units.setdefault(step.get("apart", "arm"), set())
        for t in step.get("takes", []):
            unit |= units.pop(t)
        now = _names(step, known)
        if before and thing in now:
            return unit & mine
        unit |= set(now)
        if thing in now or screws in step.get("screws", []):
            return unit & mine
    return None


def held_aside(screws):
    """What is held aside by hand when a group of screws is tightened once more on the finished arm."""
    return {n for s in steps() if screws in s.get("screws", []) for n in s.get("again", [])}


def skin():
    """The printed skin's pieces: name -> file. What asks whether screws, keys and boards have room does not count them, as they come last; but for the upper
    arm's band and frame, which leave the T board that follows and its two screws free."""
    here = Path(__file__).resolve().parent
    return {p["name"]: here / f"{p['step']}.step" for p in tomllib.loads((here / "skin" / "pieces.toml").read_text(encoding="utf-8"))["piece"]}


def faults(known, groups):
    """Things and screws that no step fits, that two steps fit, or that nobody knows; and units never taken in."""
    out, known = [], [*known, *skin()]
    for what, all_, done in (("", known, [n for s in steps() for n in _names(s, known)]), ("the screws ", groups, [g for s in steps() for g in s.get("screws", [])])):
        out += [f"{what}{n}: no step of arm/order.toml fits it" for n in all_ if n not in done]
        out += [f"{what}{n}: {done.count(n)} steps of arm/order.toml fit it" for n in sorted(set(done)) if done.count(n) > 1]
        out += [f"{what}{n}: arm/order.toml fits it, but there is no such thing" for n in sorted(set(done)) if n not in all_]
    out += [f"{n}: arm/order.toml holds it aside, but there is no such thing" for s in steps() for n in s.get("again", []) if n not in known]
    apart, taken = {s["apart"] for s in steps() if "apart" in s}, {t for s in steps() for t in s.get("takes", [])}
    return out + [f"{u}: put together apart, and no step takes it in, or the other way round" for u in sorted(apart ^ taken)]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("At every step:")
    for name, rule in _order()["always"].items():
        print(f"  - {name}. {words(rule)}.")
    for i, s in enumerate(steps(), 1):
        print(f"{i:>2}. {'(' + s['apart'] + ', beside the arm) ' if 'apart' in s else ''}{words(s['do'])}." + (f" {words(s['note'])}." if s.get("note") else "") + (f" Screws: {', '.join(n + (f' ({t})' if (t := tight(n)) else '') for n in s['screws'])}." if s.get("screws") else ""))
