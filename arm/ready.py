"""What may be shown in a film or a picture for others, from arm/ready.toml.

Run:  python arm/ready.py        says what is ready, and fails on a part that the list does not know and on a line that no part has

  ready(name) -> (whether, why in a word). A name that is on neither list stops the program.
  kept_free(name) -> whether it is only a place kept free, for a plug or for what is plugged in: the checks look at it, and nothing shows it.
"""

import sys
import tomllib
from fnmatch import fnmatchcase
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LIST = tomllib.loads((REPO / "arm" / "ready.toml").read_text(encoding="utf-8"))
NOT_DRAWN_HERE = ("J?", "screws*", "touch probe", "bench top", "gripper, *", "pad board*")        # lines for things that arm.toml, bought.toml and pieces.toml do not name, or not alone


def ready(name):
    for kind in ("not_ready", "ready"):
        for line, why in LIST[kind].items():
            if fnmatchcase(name, line):
                return kind == "ready", why
    raise KeyError(f"arm/ready.toml does not say whether {name!r} is ready to be shown")


def kept_free(name):
    return ready(name)[1] == "room"


def names():
    """Every part that is drawn or stands in for one."""
    import bought
    load = lambda path: tomllib.loads((REPO / path).read_text(encoding="utf-8"))
    arm = load("arm/arm.toml")
    named = [p["name"] for p in [*arm["part"], *arm["tool_part"], *load("CAD/skin/pieces.toml")["piece"], *bought.described(load("arm/bought.toml"))]]
    return list(dict.fromkeys(named + [s["name"] for fitted in bought.FITTINGS for s in bought.shapes(set(fitted))]))           # bought.py makes some by itself


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    wrong, said, all_ = [], {}, names()
    for name in all_:
        try:
            said.setdefault(ready(name), []).append(name)
        except KeyError as e:
            wrong.append(e.args[0])
    for (yes, why), there in sorted(said.items(), key=lambda s: (not s[0][0], s[0][1])):
        print(f"{'ready' if yes else 'not ready'}, {why}: {'; '.join(there)}\n")
    for kind in LIST.values():
        wrong += [f"no part has the name {line!r}" for line in kind if line not in NOT_DRAWN_HERE and not any(fnmatchcase(n, line) for n in all_)]
    for w in wrong:
        print("FAIL ", w)
    print("Verdict:", "FAIL" if wrong else "pass, every part is on the list")
    return bool(wrong)


if __name__ == "__main__":
    raise SystemExit(main())
