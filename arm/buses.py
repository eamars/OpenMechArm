"""What is said on the arm's lines, in the joints' own units: from arm/buses.toml, arm/wiring.toml and arm/arm.toml.

Run:  python arm/buses.py            the checks, one line each
      python arm/buses.py settings   what every joint has to be set to, and why the numbers are what they are is in arm/buses.toml

Looked at: every joint is on one line and has a number of its own; each telegram fits a classic CAN frame; how busy each line is at worst,
and the one between the computer and the control board.
"""

from __future__ import annotations

import math
import re
import struct
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
RATE = 1000                         # bits in a millisecond: 1 Mbit/s, as the joints ship, and the most a classic frame may have (docs/joints.md)
BUSY = .60                          # of a line, at most: room for settings asked for while the arm moves, and for a disturbed frame said again


def _read(name, folder):
    return tomllib.loads((Path(folder) / name).read_text(encoding="utf-8"))


def knows_after(present, tool):
    """Seconds from when the switch under a tool's lock ring shuts until the forearm board knows it: its reading creeps from "not shut" into this tool's range, and has to stay there."""
    volts = lambda ohms: present["supply"] * ohms / (ohms + present["over"])
    is_at = volts(tool["ohms"])
    return (present["filter"] * math.log((volts(tool["ohms"] + present["ring"]) - is_at) / (tool["reads"][1] - is_at)) + present["known"]) / 1000


def load(folder=HERE):
    text = _read("buses.toml", folder)
    for tool in text["tool"]:
        tool["speaks"] = tool["fed"] != "none"                  # a board of its own needs a supply, and nothing else in a tool does
    return text


def marks(text):
    """The magnet marks, each with the angle at which its joint stands before the magnet, as the metal has it: the first figure of MARKS in CAD/dims.py."""
    if str(HERE.parent / "CAD") not in sys.path:
        sys.path.append(str(HERE.parent / "CAD"))
    import dims
    return [at | {"stands": dims.MARKS[at["joint"]][0]} for at in text["magnet"]["at"]]


def longest(size):
    """Bits on the line for a classic frame of `size` bytes, the gap after it counted, with every stuff bit it can have."""
    return 47 + 8 * size + (33 + 8 * size) // 4


def telegrams(text):
    """Each telegram with its COB-ID's base, its size in bytes, and what it carries as (index, bits)."""
    out = []
    for t in text["telegram"]:
        way, number = t["pdo"][:2], int(t["pdo"][2:])
        carries = [tuple(text["value"][v]) for v in t["carries"]]
        out.append({**t, "number": number, "from_joint": way == "Tx", "id": (0x80 if way == "Tx" else 0x100) + 0x100 * number,
                    "size": sum(bits for _, bits in carries) // 8, "objects": carries})
    return out


FORMAT = {"u8": "B", "i8": "b", "u16": "H", "i16": "h", "u32": "I", "i32": "i"}


def messages(text):
    """What goes between the computer and the control board, by name: its kind and its fields as (name, type, how many)."""
    return {m["name"]: (m["kind"], [(f[0], f[1], f[2] if len(f) > 2 else 1) for f in m["fields"]]) for m in text["message"]}


def format_of(fields):
    """The same fields for Python's struct."""
    return "<" + "".join((str(count) if count > 1 else "") + FORMAT[kind] for _, kind, count in fields)


def pushes(joint):
    """How hard a joint of arm/arm.toml may push, N·m. forth: with its angle rising; back: falling, which is also what it wakes with; strong: falling, while it
    is in front of `front` and until it passes `behind`; by `at_latest` it has to have said that it is back to the low one. lock: for the lock ring, None = never.
    ever: the most of all of them."""
    most = joint["torque_limit"]
    out = {"forth": joint.get("torque_limit_down", most), "back": joint.get("torque_limit_back", most), "strong": most, "lock": joint.get("lock_torque"),
           "front": joint.get("front"), "behind": joint.get("behind"), "at_latest": joint.get("behind_at_latest")}
    return {**out, "ever": max(most, out["forth"], out["back"], out["lock"] or 0.0)}


def share(joint, newtonmetres):
    """That torque at the joint's output, in millionths of what its motor is rated for: as the control board counts it. joint: one of joints()."""
    return round((newtonmetres or 0.0) / joint["geared"] / joint["motor_torque"] * 1e6)


def joints(folder=HERE):
    """Each joint as the lines see it: number, line, pulses for a radian, and what it has to be set to. motor_torque = what its motor is rated for, N·m before
    the gear; geared = what comes out for each N·m of that; push = its torque limits, see pushes(). A setting that is a torque limit has no value but `of_rated`,
    its share of the motor's rating, and so of its rated current."""
    text, arm, types = load(folder), _read("arm.toml", folder), _read("joints.toml", folder)
    line_of = {j: w["name"] for w in _read("wiring.toml", folder)["line"] if w["name"].startswith("CAN") for j in w.get("calls", [])}
    shared, out = text["joint"], []
    for j in arm["joint"]:
        spec, speed = types[j["model"]], j["speed_limit"]
        motor = shared["gear"] / 6.0                    # rpm of the motor for one degree a second at the output
        worked_out = {
            "stop rate": round(speed / text["stop"]["seconds"] * motor),
            "stop rate in pulses": round(speed / text["stop"]["seconds"] / 360 * shared["pulses"]),
            "stop time": round(text["stop"]["seconds"] * 1000),
            "motor speed limit": round(speed * motor),
            "lower limit": round(j["limit"][0] / 360 * shared["pulses"]),
            "upper limit": round(j["limit"][1] / 360 * shared["pulses"]),
            "lag": round(speed * shared["behind"] / 360 * shared["pulses"]),
            "period": text["cycle"]["period"],
            "period in us": round(text["cycle"]["period"] * 1000),
            "watch": text["controller"]["node"] << 16 | text["controller"]["silent_after"],
            "own heartbeat": shared["own_heartbeat"],
        }
        motor_torque, geared, push = text["motor_torque"][j["model"]], shared["gear"] * shared["passes"], pushes(j)
        torques = {"current limit": push["ever"], "current limit forwards": push["forth"], "current limit backwards": push["back"]}
        settings = []
        for s in text["setting"]:
            value = s["is"]
            if value in torques:                        # the joint says its rated current itself (0x2008), so this one is worked out from that
                settings.append({**s, "value": None, "of_rated": torques[value] / geared / motor_torque})
                continue
            settings.append({**s, "value": worked_out.get(value, value)})
        out.append({"name": j["name"], "model": j["model"], "node": text["node"].get(j["name"]), "line": line_of.get(j["name"]), "pulses": shared["pulses"] / (2 * math.pi),
                    "limit": j["limit"], "speed_limit": speed, "push": push,
                    "motor_torque": motor_torque, "geared": geared, "spec": spec, "settings": settings})
    return out


def busy(text, count):
    """Share of the time a line with `count` joints is in use, every frame at its longest."""
    bits = longest(0) / text["cycle"]["period"] + longest(1) / text["controller"]["heartbeat"]
    bits += count * longest(1) / text["joint"]["own_heartbeat"]
    bits += sum(count * longest(t["size"]) / (t["every"] * text["cycle"]["period"]) for t in telegrams(text))
    return bits / RATE


def own_telegrams(text):
    """What goes round on our own boards' line: each with its COB-ID, or its base when a board says it, its fields and its size."""
    out = []
    for t in text["own_telegram"]:
        way, number = t["pdo"][:2], int(t["pdo"][2:])
        fields = [(f[0], f[1], f[2] if len(f) > 2 else 1) for f in t["fields"]]
        out.append({**t, "from_board": way == "Tx", "id": 0x80 + 0x100 * number if way == "Tx" else 0x100 + 0x100 * number + text["controller"]["node"],
                    "fields": fields, "size": struct.calcsize(format_of(fields))})
    return out


def own_busy(text, kinds=None):
    """The same for our own boards' line, with all boards of arm/buses.toml, or with those of these kinds."""
    period, boards = text["cycle"]["period"], [b for b in text["board"] if kinds is None or b["kind"] in kinds]
    bits = longest(1) / period + longest(1) / text["controller"]["heartbeat"] + len(boards) * longest(1) / text["own"]["heartbeat"]
    for t in own_telegrams(text):
        say_it = sum(t.get("by") in (None, b["kind"], b["name"]) for b in boards) if t["from_board"] else 1
        bits += say_it * longest(t["size"]) / (t["every"] * period)
    return bits / RATE


def babble(text):
    """What a tool can add to our line when it says as much as the forearm board lets through."""
    return text["tool_line"]["passes"] * longest(8) / text["cycle"]["period"] / RATE


MOTION = "LSM6DSV16X"


def _motion_on(board):
    """The motion sensor's axes on one of our own boards, as columns: x to the right as KiCad shows the board, y up, z out of its front. By the sensor's datasheet, figure 5, its x
    goes from pin 1 to pin 11 and its y from pin 4 to pin 1, so the pads tell it whichever way it is turned and on whichever side it sits."""
    import numpy as np
    text = (HERE.parent / "Hardware" / "boards" / board / f"{board}.kicad_pcb").read_text(encoding="utf-8")
    found = [f for f in re.findall(r"\n\t\(footprint .*?\n\t\)", text, re.S) if f'"Value" "{MOTION}"' in f]
    if len(found) != 1:
        raise ValueError(f"{board}.kicad_pcb has {len(found)} parts {MOTION}, and one is needed")
    turn = re.search(r"\n\t\t\(at \S+ \S+?(?: (\S+))?\)", found[0]).group(1)
    pad = {int(n): np.array([float(x), -float(y), 0.0]) for n, x, y in re.findall(r'\(pad "(\d+)" [^\n]*\n\t\t\t\(at (\S+) (\S+?)(?: \S+)?\)', found[0])}
    x, y = ((pad[b] - pad[a]) / np.linalg.norm(pad[b] - pad[a]) for a, b in ((1, 11), (4, 1)))
    z = np.cross(x, y)
    if abs(z[2] - (-1 if '\n\t\t(layer "B.Cu")' in found[0] else 1)) > 1e-6:
        raise ValueError(f"the pins of {MOTION} on {board} do not go round as its datasheet shows them: it would lie on its back")
    c, s = math.cos(math.radians(float(turn or 0))), math.sin(math.radians(float(turn or 0)))
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]) @ np.column_stack([x, y, z])


def motion_sensors(folder=HERE):
    """How the motion sensor of each of our boards lies on the arm, by the board's name: its axes as columns, in the arm's own frame with all joints at 0; and the link it is on.
    Of a board of which only the room stands on the arm yet, arm/bought.toml says it: `sensor`. A room without that is left out."""
    import bought
    import numpy as np
    places = {s["name"]: s for s in bought.shapes(("boards",), folder)}
    ours = {b["name"]: places[b["shape"]] for b in load(folder)["board"] if "shape" in b}
    return {name: (s["on"], s["board"][2] @ _motion_on(s["board"][0]) if "board" in s else np.array(s["sensor"], float)) for name, s in ours.items() if "board" in s or "sensor" in s}


def gravity(folder=HERE, which="joint"):
    """What tells the angle of a joint that is held against gravity, the one named in "joint" or the one in "also": its number, and for the board below it and the one above it (their places among our boards), what to
    multiply the sensor's push with to get its part along `up` and along `side`. Each board's lean is atan2(side, up), and the joint's angle that of the one below less that of
    the one above. up is square to the joint's axis; side is where up goes when the joint turns by 90 degrees."""
    import numpy as np
    text, arm = load(folder), _read("arm.toml", folder)["joint"]
    j = next(k for k, about in enumerate(arm) if about["name"] == text["gravity"][which])
    links, sensors, out = ["bench" if j == 0 else arm[j - 1]["name"], arm[j]["name"]], motion_sensors(folder), []
    axis = np.array(arm[j]["axis"], float)
    if abs(axis[2]) > 0.1:
        raise ValueError(f"{arm[j]['name']} turns about an upright axis: gravity cannot tell its angle")
    up = np.array([0.0, 0.0, 1.0])
    for link in links:
        name = next((n for n, (on, _) in sensors.items() if on == link), None)
        if name is None:
            raise ValueError(f"none of our boards is on {link}, so gravity cannot tell the angle of {arm[j]['name']}")
        lies = sensors[name][1]
        out.append({"board": next(k for k, b in enumerate(text["board"]) if b["name"] == name), "name": name, "up": lies.T @ up, "side": lies.T @ np.cross(axis, up)})
    return {"joint": j, "below": out[0], "above": out[1]}


def gravity_beside(text):
    """Degrees by which the two boards are beside the truth together at most, in 997 arms of 1000."""
    return sum(text["gravity"]["askew"]) + 2 * math.degrees(math.sqrt(2) * text["gravity"]["off"] / 1000)


def rings(text):
    """By which part of what a joint without a stop turns the ring on the earth wire behind it turns: the wire is gripped in front of the ring and behind the joint, and its twist spreads evenly in between."""
    import json
    import numpy as np
    sys.path[:0] = [str(HERE.parent / p) for p in ("Hardware/cables", "CAD")]
    import draw, lay  # noqa: E401
    laid, out = json.loads((lay.HERE / "laid.json").read_text(encoding="utf-8")), {}
    for rope in lay.ropes():
        if not rope["cable"].startswith("earth"):
            continue
        lay.begin(rope)
        way = np.array(laid[rope["cable"]]["wires"][0]["way"])
        along_wire = np.r_[0, np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))]
        at = lambda point: along_wire[np.linalg.norm(way - np.array(point), axis=1).argmin()]
        for name in text["own_data"]["no_stop"]:
            joint, (middle, axis) = lay.solids.joints()[name], draw.BORES[int(name[1]) - 1]
            deep = (way - joint["face"]) @ axis
            inside = (np.linalg.norm(way - middle - np.outer((way - middle) @ axis, axis), axis=1) < joint["spec"]["bore_d"]) & (deep < 0) & (deep > -joint["spec"]["body_len"])
            if not inside.any():
                continue
            ring = along_wire[inside].min() - text["own_data"]["ring"]
            grips = [0.0, along_wire[-1], *(at(point) for tie in rope["ties"] if tie[0] == name for point in tie[3:])]
            before, behind = max(g for g in grips if g < ring), min(g for g in grips if g > along_wire[inside].max())
            out[name] = (ring - before) / (behind - before)
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    text, all_joints, bad = load(), joints(), 0

    def say(good, line):
        nonlocal bad
        bad += not good
        print(("pass  " if good else "FAIL  ") + line)

    if "settings" in sys.argv[1:]:
        for s in range(len(text["setting"])):
            of = [j["settings"][s] for j in all_joints]
            shown = [f"{of[i]['of_rated']:.3f} x its rated current" if of[i]["value"] is None else f"{of[i]['value']}" for i, j in enumerate(all_joints)]
            print(f"0x{of[0]['at'][0]:04X}:{of[0]['at'][1]:02X}  {of[0]['name']:<42}{'all: ' + shown[0] if len(set(shown)) == 1 else '  '.join(shown)}")
        return 0
    nodes = [j["node"] for j in all_joints]
    ours = [b["node"] for b in text["board"]]
    say(None not in nodes and len({*nodes, *ours, text["controller"]["node"]}) == len(nodes) + len(ours) + 1,
        f"every joint and board has a number of its own: {nodes}, {ours}, the controller {text['controller']['node']}")
    plug, tools, present = text["plug"], text["tool"], text["present"]
    reads = [0.0, *(plug["supply"] * b["ohms"] / (b["ohms"] + plug["over"]) for b in text["board"] if "ohms" in b), plug["supply"]]
    say(all(a + 3 * plug["near"] < b for a, b in zip(reads, reads[1:])), "the resistors by which our boards know their place cannot be taken for each other, nor for a plug that is not in")
    own = text["own"]
    say(own["knock"] > 2.2 * own["touch"], f"a touch on purpose, at {own['touch']:.0f} mm/s at most, is no knock: that begins at {own['knock']:.0f} mm/s lost, and a touch gives twice its speed at most")
    volts = lambda ohms: present["supply"] * ohms / (ohms + present["over"])
    ranges, probes = [(t["reads"], t["ohms"]) for t in tools], [t for t in tools if "touches" in t]
    edges = sorted([(0.0, present["metal"]), *(tuple(r) for r, _ in ranges), (present["open"], present["supply"])])
    say(all(a[1] + 0.02 < b[0] for a, b in zip(edges, edges[1:])) and all(r[0] < volts(ohms) < r[1] for r, ohms in ranges) and len({t["kind"] for t in tools}) == len(tools)
        and all(present["open"] < volts(present["ring"] + ohms) < present["none"] - 0.05 for ohms in (0, *(t["ohms"] for t in tools))),
        "nor can those of the tools, nor a ring that is not shut, a broken wire or one that touches metal")
    say(all(present["window"][0] < t["ohms"] < present["window"][1] for t in tools if t["fed"] == "mount") and all(t["ohms"] > present["window"][1] for t in tools if t["fed"] == "tube"),
        "the circuit allows the 48 V to a tool that lives on them, and to none that has a supply of its own or whose bridge was forgotten")
    creeps = present["filter"] * math.log((present["supply"] - present["open"]) / (present["supply"] - present["none"]))
    say(2 * creeps < present["opened"] < 100, f"as a tool goes, the wire creeps past \"ring not shut\" in {creeps:.0f} ms; {present['opened']} are asked for until the ring counts as seen open")
    say(all(t["reads"][1] < present["opens"] < t["touches"][0] < volts(t["touch_ohms"]) < t["touches"][1] for t in probes) and len(probes) == 1
        and all(o["speaks"] for t in probes for o in tools if o["reads"][0] < t["touches"][1] and o["reads"][1] > t["touches"][0]),
        "a probe that touches is told from one at rest; put on while it touches it can only be taken for a tool that would have to say who it is")
    room, marked = {f[0]: f[2] for f in messages(text)["felt"][1] if f[2] > 1}, marks(text)
    say(all(t["size"] <= 8 for t in own_telegrams(text)) and room == {"felt": 6 * len(text["board"]), "magnet": len(text["board"])}, "our boards' telegrams fit a frame, and \"felt\" has room for each board")
    say(all(sum(b["name"] == at["board"] and b["kind"] == "T board" for b in text["board"]) == 1 for at in marked) and len({at["board"] for at in marked}) == len(marked),
        "each magnet mark has a T board of its own that reads its sensor")
    say(all(j["line"] for j in all_joints), "every joint is on one of the lines in arm/wiring.toml")
    for t in telegrams(text):
        say(t["size"] <= 8 and 1 <= t["every"] <= 240, f"\"{t['name']}\": {t['size']} bytes of 8, every {t['every'] * text['cycle']['period']} ms")
    told = text["push"]["told"] / 1000
    for j in (j for j in all_joints if j["push"]["front"] is not None):
        push = j["push"]
        left = push["behind"] - push["at_latest"] - j["speed_limit"] * told
        say(j["limit"][0] < push["at_latest"] < push["behind"] < push["front"] < j["limit"][1] and left > 0,
            f"{j['name']} at full speed says that it is back to {push['back']:.0f} N·m by {push['behind'] - j['speed_limit'] * told:.0f} degrees, or the arm stops: {left:.0f} degrees before that would be dangerous")
    holds, down = text["gravity"], gravity()
    j = all_joints[down["joint"]]
    beside, two = gravity_beside(text), j["push"]["at_latest"] - holds["late"] - holds["rear_stop"]
    one = j["push"]["behind"] - j["speed_limit"] * told - holds["rear_stop"]
    say(holds["watch_close"] < holds["agrees"] and beside < holds["agrees"] < holds["watch_agrees"] < min(two - beside, one - holds["worst"]),
        f"{j['name']} is held against gravity by the {down['below']['name']} and the {down['above']['name']}: {holds['agrees']:.0f} degrees apart it is in doubt, for the watch {holds['watch_agrees']:.0f}. The two boards "
        f"are {beside:.1f} off by themselves at most, so {holds['watch_agrees'] + beside:.1f} can go unnoticed, and {holds['watch_agrees'] + holds['worst']:.1f} were everything at its worst. "
        f"A wrong zero does harm from {one:.0f} on, and from {two:.1f} if the joint also keeps its torque")
    say(text["push"]["told"] > 3 * max(t["every"] for t in telegrams(text) if t["name"] in ("limits", "in force")) * text["cycle"]["period"], "a joint tells its torque limits often enough: two lost in a row stop nothing")
    say(text["controller"]["silent_after"] >= 3 * text["controller"]["heartbeat"], f"a joint waits for {text['controller']['silent_after'] // text['controller']['heartbeat']} heartbeats before it stops")
    sizes = {name: struct.calcsize(format_of(fields)) + 6 for name, (_, fields) in messages(text).items()}      # its kind, two of CRC, two of COBS, the 0
    kilobytes = (sizes["report"] + max(sizes["joint"], sizes["board"], sizes["tool"], sizes["touch"], sizes["zero"]) + sizes["felt"] / text["own"]["mean"]) / text["cycle"]["period"]
    carries = text["link"]["baud"] / 10 / 1000
    say(kilobytes < carries / 3, f"computer and control board: {kilobytes:.0f} kB a second up, {sizes['points'] / text['link']['points'] / text['cycle']['period']:.0f} down; the serial line carries {carries:.0f} each way")
    say(set(text["says"]["why"]) == set(text["why"]) and set(text["says"]["no"]) == set(text["no"]) and set(text["says"]["sides"]) == set(text["sides"]) and set(text["says"]["zero"]) == set(text["zero"])
        and set(text["says"]["tool"]) == set(text["at_tool"]) and set(text["says"]["box"]) == set(text["at_box"]) and set(text["says"]["clamp"]) == set(text["at_clamp"]), "every reason for a stop has its words")
    for line in sorted({j["line"] for j in all_joints if j["line"]}):
        share = busy(text, sum(j["line"] == line for j in all_joints))
        say(share <= BUSY, f"{line}: busy {share * 100:.0f} % of the time at worst, {BUSY * 100:.0f} allowed")
    say(own_busy(text) <= BUSY, f"{text['own']['line']}: busy {own_busy(text) * 100:.0f} % of the time at worst, a tool's messages counted, {BUSY * 100:.0f} allowed")
    worst = own_busy(text, [b["kind"] for b in text["board"] if b["kind"] != "tool"]) + babble(text)
    say(worst <= BUSY, f"{text['own']['line']}: {worst * 100:.0f} % with a tool that says whatever it can")
    # last, as it needs the arm's cables laid (Hardware/cables)
    # by eye the two are told apart at an eighth of a turn from the top, 45 degrees: 25 to either side of that are for a stripe painted a little off
    parts, stripe = rings(text), text["own_data"]["stripe"]
    say(set(parts) == set(text["own_data"]["no_stop"]) and all(part * stripe < 20 and part * (360 - stripe) > 70 for part in parts.values()),
        f"a whole turn of {' and one of '.join(parts)} turns the ring on the earth wire behind it by {' and '.join(f'{360 * part:.0f}' for part in parts.values())} degrees. Up to {stripe} degrees from the joint's 0 "
        f"its stripe is {max(parts.values()) * stripe:.0f} from the top at most when all is well, and {min(parts.values()) * (360 - stripe):.0f} at the least when the wires are twisted by a turn. A person takes it for right up to 45")
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
