"""In which order the arm goes together (arm/order.toml), and what is already there when a screw goes in.

Run:  python CAD/order.py          prints what holds at every step, then the steps
"""

from __future__ import annotations

import sys
import tomllib
from functools import lru_cache
from pathlib import Path


@lru_cache
def _order():
    return tomllib.loads((Path(__file__).resolve().parents[1] / "arm" / "order.toml").read_text(encoding="utf-8"))


def steps():
    return _order()["step"]


def like(name, table):
    """What a table says of a name: under the name itself, or under a beginning that ends in *. The longest counts."""
    keys = [k for k in table if (name.startswith(k[:-1]) if k.endswith("*") else name == k)]
    return max(keys, key=len) if keys else None


def tight(group):
    """How hard a group of screws is tightened, in words; None where the table does not say it yet."""
    t = _order()["tight"].get(like(group, _order()["tight"]))
    return t and (f"{t['nm']:g} N·m" if "nm" in t else "by hand until the head sits") + (", thread glue on its end" if t["glue"] else ", no thread glue") + (f": {t['why']}" if "why" in t else "")


def _names(step, known):
    """What a step adds; a * at the end stands for every known name that starts so."""
    return [n for a in step["adds"] for n in ([k for k in known if k.startswith(a[:-1])] if a.endswith("*") else [a])]


def there(known, thing=None, screws=None, before=False):
    """All that is there when a thing is fitted or a group of screws goes in (before: just before that step): on the arm, or on
    the unit still apart from it."""
    units = {}
    for step in steps():
        unit = units.setdefault(step.get("apart", "arm"), set())
        for t in step.get("takes", []):
            unit |= units.pop(t)
        now = _names(step, known)
        if before and thing in now:
            return set(unit)
        unit |= set(now)
        if thing in now or screws in step.get("screws", []):
            return set(unit)
    return None


def faults(known, groups):
    """Things and screws that no step fits, that two steps fit, or that nobody knows; and units never taken in."""
    out = []
    for what, all_, done in (("", known, [n for s in steps() for n in _names(s, known)]), ("the screws ", groups, [g for s in steps() for g in s.get("screws", [])])):
        out += [f"{what}{n}: no step of arm/order.toml fits it" for n in all_ if n not in done]
        out += [f"{what}{n}: {done.count(n)} steps of arm/order.toml fit it" for n in sorted(set(done)) if done.count(n) > 1]
        out += [f"{what}{n}: arm/order.toml fits it, but there is no such thing" for n in sorted(set(done)) if n not in all_]
    apart, taken = {s["apart"] for s in steps() if "apart" in s}, {t for s in steps() for t in s.get("takes", [])}
    return out + [f"{u}: put together apart, and no step takes it in, or the other way round" for u in sorted(apart ^ taken)]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("At every step:")
    for name, rule in _order()["always"].items():
        print(f"  - {name}. {rule}.")
    for i, s in enumerate(steps(), 1):
        print(f"{i:>2}. {'(' + s['apart'] + ', beside the arm) ' if 'apart' in s else ''}{s['do']}." + (f" {s['note']}." if s.get("note") else "") + (f" Screws: {', '.join(n + (f' ({t})' if (t := tight(n)) else '') for n in s['screws'])}." if s.get("screws") else ""))
