"""Remembers what each STEP file was drawn from, so that a check can tell when one is out of date.

The other checks read some sizes from dims.py and some from the STEP files. That is only sound while the two agree:
a size changed without drawing and exporting again, or a STEP file changed by hand, would go unnoticed.
Used by trials/trials.py, by bought/write_steps.py and by match.py. And it says which files the arm's model in Fusion is made of.
"""

import hashlib
import json
import re
import tomllib
from pathlib import Path

import dims
import mounts

CAD = Path(__file__).resolve().parent
FILE = CAD / "drawn.json"
CABLES = CAD.parent / "Hardware" / "cables"           # electronics'

# The arm's model, in Fusion (bought/bought_fusion.py) and as one STEP file (assembly/whole_arm.py)
OPTIONS = ("tool plate", "wired camera", "boards")      # what has files of its own there and can be left off
FITTED = OPTIONS            # the arm as it is designed
SKINS = "skins"
KINDS = (       # which files make a kind, and its group in the tree: the first that fits. What is fixed in the skin comes off with it, so it is hidden with it, but can stay as it is when only the shells are faded.
                # With our own boards goes what holds them and what is plugged into them
    (r"skin, ", (SKINS, "shells")), (r"in the skin |cables, .* skin\b", (SKINS, "lights and fans in them")), (r"tool, |(metal, )?tool plate$", ("tools",)),
    (r"metal, ", ("metal",)), (r"cables, ", ("cables",)), (r"screws ", ("screws",)),
    (r"boards", ("boards",)), (r"wired camera", ("cameras",)), (r"", ("bought parts",)))
BLACKENED = ("lock ring",)   # steel, blackened like the screws


def _text(path):
    """A source without its comments, docstrings and empty lines: changing those does not make a part out of date."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".py":
        text = re.sub(r'^[ \t]*""".*?"""[ \t]*$', "", text, flags=re.S | re.M)
    lines = (re.sub(r"\s*#.*", "", line).rstrip() for line in text.splitlines())
    return "\n".join(line for line in lines if line)


def _places(group):
    """The part of arm.toml that parts are drawn from: each joint's model, place and direction. How far a joint is rolled about its axis only
    matters to the metal, whose holes follow the joint's screws: what is printed sees its round outline."""
    keys = ("name", "model", "output_face", "axis") + (() if group in ("skin", "gripper", "carriers") else ("turn",))
    text = _text(CAD.parent / "arm" / "arm.toml").split("[[part]]")[0]
    return "\n".join(line for line in text.splitlines() if line.startswith(keys))


def boards():
    """What arm/bought.toml shows as drawn: our own boards, by their folder's name in Hardware/boards, and the printed parts that carry them, by theirs."""
    return sorted(set(re.findall(r'^(?:board|printed) = "(.+)"', _text(CAD.parent / "arm" / "bought.toml"), re.M)))


def board(name):
    """Its STEP file: a board's is written by Hardware/boards/check.py, that of a part of ours, printed or of the tools' holders, by trials/trials.py."""
    ours = (CAD / folder / f"{name.replace(' ', '-')}.step" for folder in ("carriers", "rack"))
    return next((f for f in ours if f.exists()), CAD.parent / "Hardware" / "boards" / name / f"{name}.step")


def _cameras():
    """Where the cameras stand and look, from bought.toml: their printed mounts are drawn from it."""
    text = tomllib.loads((CAD.parent / "arm" / "bought.toml").read_text(encoding="utf-8"))
    return repr((text["camera"], {n: f for n, f in text["frame"].items() if n in ("camera", "camera foot", "tool face")}))


def _joints():
    """The part of joints.toml that parts are drawn from: each joint's model and shape, not its ratings or sockets."""
    keys = ("[", "fusion_model", "model_", "ring_", "out_d", "body_", "seat_", "bore_d", "rear_room")
    return "\n".join(line for line in _text(CAD.parent / "arm" / "joints.toml").splitlines() if line.startswith(keys))


def _sizes(texts):
    """The sizes of dims.py that these sources name, with their values: a change to any other does not make a part out of date."""
    named = set(re.findall(r"\b[A-Z][A-Z0-9_]+\b", "\n".join(texts)))
    return "\n".join(f"{k} = {v!r}" for k, v in sorted(vars(dims).items()) if k in named)


def sources(step):
    """The fingerprint of everything a STEP file ("shoulder/upper-arm.step") is drawn from. All of bought/ share one."""
    group = step.split("/")[0]
    if group == "bought":           # from the descriptions and our own boards, and the screws from the holes of the drawn parts
        arm = CAD.parent / "arm"
        texts = [_text(p) for p in (arm / "bought.toml", arm / "bought.py", arm / "wiring.toml", arm / "wiring.py", arm / "arm.toml", arm / "joints.toml", CAD / "screws.py", CAD / "mounts.py", CAD / "fasteners.py",
                                      CAD / "bought" / "write_steps.py", CAD / "skin" / "seats.toml")]
        texts += [hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(CAD.glob("*/*.step")) if p.parent.name not in ("bought", "skin", "gripper", "rack", "carriers")]
        for name in boards():
            place = board(name).with_name("place.toml")
            texts += [hashlib.sha256(board(name).read_bytes()).hexdigest(), _text(place) if place.exists() else ""]
    else:
        texts = [_text(CAD / "parts_fusion.py"), _text(CAD / group / f"{group}_fusion.py"),
                   _joints(), _places(group), repr(mounts.of(name := Path(step).stem.replace("-", " ")))] + ([_cameras()] if group == "carriers" else [])
        texts += [repr(held) for m in mounts.MOUNTS if name in (held := m)[1]]           # the threads it hangs on, in another part
    return hashlib.sha256("\n".join([_sizes(texts), *texts]).encode()).hexdigest()[:16]


def of(step):
    """The fingerprints of a STEP file and of what it is drawn from."""
    return {"file": hashlib.sha256((CAD / step).read_bytes()).hexdigest()[:16], "drawn from": sources(step)}


def write(steps):
    known = json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else {}
    known.update({s: of(s) for s in steps})
    FILE.write_text(json.dumps(dict(sorted(known.items())), indent=1) + "\n", encoding="utf-8")


def stale():
    """What is wrong with each STEP file that no longer matches its sources, in words."""
    known, out = json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else {}, []
    for path in sorted(CAD.glob("*/*.step")):
        step = path.relative_to(CAD).as_posix()
        now, then = of(step), known.get(step)
        if then is None:
            out.append(f"CAD/{step} was not written by the drawing scripts: run python CAD/trials/trials.py draw")
        elif then["file"] != now["file"]:
            out.append(f"CAD/{step} was changed after it was exported")
        elif then["drawn from"] != now["drawn from"]:
            out.append(f"CAD/{step} is older than the sizes or the script it is drawn from: "
                       + {"bought": "run python CAD/bought/write_steps.py", "gripper": "run python CAD/gripper/try_gripper.py write"}.get(step.split("/")[0], "run python CAD/trials/trials.py draw"))
    return out


def in_the_model():
    """The files of the arm's model in Fusion beside our own metal and skin: name -> (where it is, its mark). A cable file's mark is which wires it holds: written anew from the same wires it is no new one."""
    known, laid = json.loads(FILE.read_text(encoding="utf-8")), json.loads((CABLES / "files.json").read_text(encoding="utf-8"))
    return {f"cables, {p.stem.replace('-', ' ')}": (p, laid[p.stem][0]) for p in sorted(CABLES.glob("*.step"))} | {
        p.stem.replace("-", " "): (p, known[f"bought/{p.name}"]["file"]) for p in sorted((CAD / "bought").glob("*.step"))}


def kind(file):
    """The group a file of the model stands in, from the top of the tree."""
    return next(k for pattern, k in KINDS if re.match(pattern, file))


def not_shown(held, options=FITTED):
    """What of the model is not on an arm with these options fitted. `held`: file -> the names of the things in it. Returns the files, and the single things, (file, name): what an option takes the place of, and
    the screws of what is not there, which would stand there alone."""
    files = {f for f in held if (which := re.sub(r" more( \d+)?$", "", f).removeprefix("metal, ")) in OPTIONS and which not in options}
    instead = {s["name"] for s in tomllib.loads((CAD.parent / "arm" / "bought.toml").read_text(encoding="utf-8"))["shape"] if s.get("not_with") in options}
    there = {n for f, names in held.items() if f not in files for n in names} - instead
    gone = ({n for f in files for n in held[f]} | instead) - there
    return files, {(f, n) for f, names in held.items() for n in names if n in instead or f.startswith("screws") and n.removeprefix("screws, ") in gone}
