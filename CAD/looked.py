"""What a check is meant to look at, and whether it did; and what runs until something happens, and whether it has.

A check that passes something by still passes, and nobody notices. So a check says what it is meant to look at, ticks off each thing once it has looked,
and fails by name for what is left:

    left = Looked("the wrist camera sees its work", tools(), {"touch probe": "it finds things by touch"})
    left.at("gripper")
    wrong += left.missing()         # "the wrist camera sees its work: never looked at hotend"

What it is meant to look at is read from the sources themselves, by the functions below, and never from what the check goes through: what that leaves out
would be missing here as well. An exception is named, with its reason; one that is looked at after all, or that is gone, is a fault too.

In the same way a sum that is worked out in rounds must not hand back its last round as if it were done:

    for _ in until("the heat has settled", 60):
        ...
        if near_enough:
            break                   # without this, after 60 rounds: RuntimeError, "still not so after 60 rounds: the heat has settled"
"""

from __future__ import annotations

import tomllib
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


class Looked:
    def __init__(self, what, wanted, but=None):
        self.what, self.wanted, self.but, self.seen = what, set(wanted), dict(but or {}), set()

    def at(self, *names):
        self.seen |= set(names)

    def _there(self, name, names):
        """A * at the end stands for every name that starts so."""
        return any(n.startswith(name[:-1]) for n in names) if name.endswith("*") else name in names

    def missing(self):
        out = [f"{self.what}: never looked at {n}" for n in sorted(self.wanted) if not self._there(n, self.seen) and not any(self._there(b, {n}) for b in self.but)]
        out += [f"{self.what}: {b} is named as an exception, and is looked at" for b in sorted(self.but) if self._there(b, self.seen)]
        out += [f"{self.what}: {b} is named as an exception, and there is none" for b in sorted(self.but) if not self._there(b, self.wanted)]
        return out + ([] if self.wanted else [f"{self.what}: there is nothing to look at"])


def until(what, most):
    """Rounds to go through until a break; an error if there is none."""
    yield from range(most)
    raise RuntimeError(f"still not so after {most} rounds: {what}")


@lru_cache
def _toml(name):
    return tomllib.loads((REPO / name).read_text(encoding="utf-8"))


def joints():
    return [j["name"] for j in _toml("arm/arm.toml")["joint"]]


def parts():
    """Our own metal parts on the arm."""
    return [p["name"] for p in _toml("arm/arm.toml")["part"]]


def skin():
    """The printed skin's pieces. skin/try_skin.py looks at them, no other check has to."""
    return [p["name"] for p in _toml("CAD/skin/pieces.toml")["piece"]]


def steps():
    """The files that the drawing scripts write: parts and skin. Not the gripper's, which draws itself, nor what carries our boards: nobody mills or bends those."""
    listed = [*_toml("arm/arm.toml")["part"], *_toml("arm/arm.toml")["tool_part"], *_toml("CAD/skin/pieces.toml")["piece"]]
    return sorted({p["step"] + ".step" for p in listed if not p["step"].startswith(("gripper/", "carriers/"))})


def things(*words):
    """Everything bought or printed but the skin, by the names in the order of assembly; with words, what has one of them in its name."""
    names = {n for step in _toml("arm/order.toml")["step"] for n in step["adds"]} - set(parts()) - set(joints()) - set(skin())
    return sorted(n for n in names if not words or any(w in n for w in words))


def tools():
    """What the arm changes at its holders."""
    holders = _toml("sim/apps/tool_change.toml")["holders"]
    return [*holders["at"], holders["on_base"]]
