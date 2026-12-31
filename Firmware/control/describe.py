"""Writes what the control board's firmware has to know as C headers, from arm/, EYOU's EDS file and the board's own figures (zeros.py). Nothing of it is entered a second time.

said.h is what it says to the computer and hears from it; described.h is the arm; own.h is our own boards' line (Firmware/shared/describe.py).

Run:  python Firmware/control/describe.py        prints them. Firmware/build.py puts them where the compiler looks
"""

from __future__ import annotations

import hashlib
import importlib.util
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "arm"), str(REPO / "sim")]
OWN = REPO / "Firmware" / "shared" / "describe.py"

import buses  # noqa: E402
import kinematics  # noqa: E402
from eyou_joint import FORMAT, objects  # noqa: E402

SIZE = {"b": 1, "B": 1, "h": 2, "H": 2, "i": 4, "I": 4}
WRITE, CHECK, SHARE = "WRITE", "CHECK", "SHARE"         # write it; write it and read it back; the same with a share of the motor's rated current


def _script(file, called):
    its = importlib.util.module_from_spec(spec := importlib.util.spec_from_file_location(called, file))
    spec.loader.exec_module(its)
    return its


def zeros():
    """The board's own figures for finding out whether its two sides are joined."""
    return _script(REPO / "Hardware" / "boards" / "control" / "zeros.py", "zeros")


def name(text):
    return text.upper().replace(" ", "_")


def pdo_steps(node, telegrams):
    """What sets up a joint's telegrams. The ones nobody uses are switched off: as shipped they may all be on."""
    steps = []
    for way, base, at in (("Rx", 0x1400, 0x1600), ("Tx", 0x1800, 0x1A00)):
        for n in range(4):
            cob = (0x200 if way == "Rx" else 0x180) + 0x100 * n + node
            steps.append((base + n, 1, 1 << 31 | cob, CHECK))
            here = next((t for t in telegrams if t["pdo"] == f"{way}{n + 1}"), None)
            if here:
                steps += [(base + n, 2, 1 if way == "Rx" else here["every"], WRITE), (at + n, 0, 0, WRITE)]         # what it hears counts from the next sync on
                steps += [(at + n, k, index << 16 | width, WRITE) for k, (index, width) in enumerate(here["objects"], 1)]
                steps += [(at + n, 0, len(here["objects"]), CHECK), (base + n, 1, cob, CHECK)]
    return steps


def said():
    """The messages as C has them in memory, which is also how they go over the line, and the words behind their numbers."""
    text = buses.load()
    out = ["// Written by Firmware/control/describe.py from arm/buses.toml. Change it there.", "#pragma once", "#include <stdint.h>", ""]
    out += [f"#define SERIAL_BAUD {text['link']['baud']}", ""]
    for of, start in (("state", ""), ("why", "WHY_"), ("ask", "ASK_"), ("asked", "ASKED_"), ("path", "PATH_"), ("until", "UNTIL_"), ("program", "PROGRAM_"), ("watch", "WATCH_"), ("no", "NO_"), ("zero", "ZERO_"), ("sides", "SIDES_"), ("clamp", "CLAMP_"), ("contact", "CONTACT_"), ("box", "BOX_"), ("board", "BOARD_"), ("led", "LED_"), ("lead", "LEAD_"), ("tool", "TOOL_")):
        out.append(f"typedef enum {{ {', '.join(start + name(word) for word in text['says'][of])} }} {'path_answer' if of == 'path' else of}_t;")
    for message, (kind, fields) in buses.messages(text).items():
        out += ["", f"#define {name(message)}_KIND {kind}", "typedef struct __attribute__((packed)) {"]
        out += [f"    {'uint' if t[0] == 'u' else 'int'}{t[1:]}_t {field}{f'[{count}]' if count > 1 else ''};" for field, t, count in fields]
        out.append(f"}} {message}_message_t;")
    return "\n".join([*out, ""])


def shape():
    """How the arm moves: each joint's axis and a point on it, with all joints at 0, and the places whose speed counts. mm, in the bench's frame."""
    arm = kinematics.load()
    row = lambda v: "{" + ", ".join(f"{x + 0.0:.6f}f" for x in v) + "}"
    out = ["", "// each joint's axis and a point on it, all joints at 0, mm", "static const float AXIS[JOINTS][3] = {" + ", ".join(map(row, arm.axes)) + "};",
           "static const float ON_AXIS[JOINTS][3] = {" + ", ".join(map(row, arm.points)) + "};", "// the tool face then, and the elbow, which the first two joints move",
           "static const float FACE[3] = " + row(arm.home[:3, 3]) + ";", "static const float FACE_TURNED[3][3] = {" + ", ".join(map(row, arm.home[:3, :3])) + "};",
           "static const float ELBOW[3] = " + row(arm.shoulder + np.array([arm.upper, 0.0, 0.0])) + ";", "#define ELBOW_MOVED_BY 2",
           "// where J4, J5 and J6 meet", "static const float WRIST[3] = " + row(arm.wrist) + ";"]
    return out


@lru_cache(1)
def headers():
    """All three, by name, with a mark in the last that changes whenever one of them does."""
    files = {"own.h": _script(OWN, "own_describe").header(), "said.h": said(), "described.h": described()}
    files["described.h"] += f"\n#define MARK 0x{int(hashlib.sha256(''.join(files.values()).encode()).hexdigest()[:8], 16):08X}u\n"
    return files


def mark():
    return int(headers()["described.h"].rsplit("MARK ", 1)[1].rstrip("u\n"), 16)


def line_names():
    """The lines in the order in which the firmware counts them: the joints' first, then our own boards'."""
    return [*sorted({j["line"] for j in buses.joints()}), buses.load()["own"]["line"]]


def described():
    text, joints, telegrams, down, also = buses.load(), buses.joints(), buses.telegrams(buses.load()), buses.gravity(), buses.gravity(which="also")
    lines, period, sides = line_names(), text["cycle"]["period"], zeros()

    def cycles(ms):
        if ms % period:
            raise ValueError(f"{ms} ms is no whole number of cycles of {period} ms")
        return ms // period

    def turned(degrees):
        return round(degrees / 360 * text["joint"]["pulses"])

    out = ["// Written by Firmware/control/describe.py from arm/ and EYOU's EDS file. Change it there.", "#pragma once", "#include <stdbool.h>", '#include "joints.h"', ""]
    for key, value in (("JOINTS", len(joints)), ("PULSES", text["joint"]["pulses"]), ("LINES", len(lines)), ("JOINT_LINES", len(lines) - 1), ("OWN_LINE", lines.index(text["own"]["line"])), ("PERIOD_MS", period), ("MISSES", text["cycle"]["misses"]), ("OUR_NODE", text["controller"]["node"]),
                       ("HEARTBEAT_CYCLES", cycles(text["controller"]["heartbeat"])), ("BRAKE_OPENS_CYCLES", cycles(text["joint"]["brake_opens"])),
                       ("HEARTBEAT_WATCH", f"0x{next(s['value'] for s in joints[0]['settings'] if s['is'] == 'watch'):X}"),
                       ("BOX_LOOKS", text["box"]["looks"]), ("BOX_STEADY_MS", text["box"]["steady"]), ("BOX_PATIENCE_MS", text["box"]["patience"]),
                       ("PATIENCE_MS", text["watch"]["patience"]), ("WATCH_SAYS_MS", text["watch"]["says"]),
                       ("JOINED_MS", text["watch"]["joined"] * 1000), ("JOINED_OFF_MS", round(text["watch"]["joined_off"] * 1000)), ("SIDES_EACH_MS", round(sides.EACH * 1000)), ("SIDES_LOOK_MS", round(sides.LOOK * 1000)),
                       ("SIDES_LEAST", f"{sides.FREE[0]}f"), ("SIDES_MOST", f"{sides.FREE[1]}f"),
                       ("LIMIT_TOLD_MS", text["push"]["told"]), ("LIMIT_SAME_PART", round(1 / text["push"]["same"])), ("LOCK_FOR_MS", text["push"]["lock_for"] * 1000),
                       ("GRAVITY_JOINT", down["joint"]), ("GRAVITY_ALSO", also["joint"]), ("GRAVITY_OVER_MS", text["gravity"]["over"]), ("GRAVITY_WAIT_MS", text["gravity"]["wait"]), ("GRAVITY_AGREES", f"{text['gravity']['agrees']}f"), ("GRAVITY_ENOUGH", f"{text['gravity']['enough']}f"),
                       ("GRAVITY_WATCH_AGREES", f"{text['gravity']['watch_agrees']}f"), ("GRAVITY_WATCH_CLOSE", f"{text['gravity']['watch_close']}f"), ("GRAVITY_LEVEL", f"{text['gravity']['level']}f"), ("GRAVITY_WATCH_LEVEL", f"{text['gravity']['watch_level']}f"), ("ONE_G", f"{1000 / text['own']['push']:.1f}f    // counts"),
                       ("GRAVITY_BESIDE", turned(text["gravity"]["agrees"])), ("GRAVITY_WATCH_BESIDE", turned(text["gravity"]["watch_agrees"])),
                       ("ZERO_PAST", turned(text["new_zero"]["past"])), ("PAST_CYCLES", cycles(text["new_zero"]["for"])), ("ZERO_NEAR", turned(text["new_zero"]["near"])),
                       ("MODE", "0x6060"), ("MODE_IN_USE", next(s["value"] for s in joints[0]["settings"] if tuple(s["at"]) == (0x6060, 0))), ("MODE_OF_THE_ZERO", text["new_zero"]["mode"]),
                       ("KEEP_ALL", f"0x{text['new_zero']['keep']:04X}"), ("ITS_ANGLE", f"0x{text['value']['angle'][0]:04X}"), ("CONTROL_WORD", f"0x{text['value']['control word'][0]:04X}"),
                       ("WATCH_LOOKS_MS", text["new_zero"]["looks"]), ("KEEP_MS", text["new_zero"]["answers"]), ("KEPT_AFTER_MS", text["new_zero"]["kept_after"]), ("WAKES_WITHIN_MS", text["new_zero"]["wakes_within"]),
                       ("RAW_SHOWN", int(text["own_data"]["shown"])), ("SAME_ZERO", turned(text["own_data"]["same"])), ("STOOD_BRAKED", turned(text["stood"]["braked"])), ("STOOD_DRIVEN", turned(text["stood"]["driven"])), ("GOES_ON_CYCLES", cycles(text["stood"]["goes_on"])), ("STILL_CYCLES", cycles(text["stood"]["still"])),
                       ("PATH_KEEP_CYCLES", cycles(text["path"]["keep"])), ("AWAY_CYCLES", cycles(round(text["link"]["away"] * 1000))),
                       ("UNTESTED_STEP", f"{text['path']['untested'] * period:.6f}f        // mm the tool may move in one cycle"), ("TOUCH_STEP", f"{text['own']['touch'] * period / 1000:.6f}f        // and on its way to a touch"),
                       ("TOUCH_CYCLES", cycles(text["touch"]["lasts"])), ("LEFT_BEHIND", turned(text["touch"]["behind"])), ("HOLDER_NEAR", f"{text['holder']['near']}f")):
        out.append(f"#define {key} {value}")
    for t in telegrams:
        out.append(f"#define {name(t['name'])}_ID 0x{t['id']:03X}")
        out.append(f"#define {name(t['name'])}_SIZE {t['size']}")
        out.append(f"#define {name(t['name'])}_EVERY {t['every']}")
        at = 0
        for value, (_, bits) in zip(t["carries"], t["objects"]):
            out.append(f"#define {name(value)}_AT {at}")
            at += bits // 8
    led = text["led"]
    for key, value in (("LED_SILENT_CYCLES", cycles(led["silent"])), ("LED_RESTS_CYCLES", cycles(led["rests"])), ("LED_LEANED", f"{led['leaned']}f"), ("LED_OPENS", f"{led['opens']}f"), ("LED_SHUTS", f"{led['shuts']}f"), ("LED_DRAG", f"{led['drag'] / 1e6:.6e}f       // N·m for each rad/s, times mm²"), ("LED_LEAST", f"{led['least']}f"), ("LED_STEP", f"{turned(led['fastest'] * period / 1000)}       // pulses in one cycle, at most")):
        out.append(f"#define {key} {value}")
    steps = [pdo_steps(j["node"], telegrams) + [(*s["at"], round(s["of_rated"] * 1e6), SHARE) if s["value"] is None else (*s["at"], s["value"], CHECK) for s in j["settings"]] for j in joints]
    out += [f"#define STEPS {len(steps[0])}", "", "// number, line, turning limits and the furthest way in one cycle, in pulses", "static const joint_about_t JOINT[JOINTS] = {"]
    for j in joints:
        low, high = (round(x / 360 * text["joint"]["pulses"]) for x in j["limit"])
        out.append(f"    {{{j['node']}, {lines.index(j['line'])}, {low}, {high}, {int(j['speed_limit'] / 360 * text['joint']['pulses'] * period / 1000)}}},     // {j['name']}, {j['line']}")
    out += ["};", "", "// how far each may lag its target, in pulses", "static const int32_t LAG[JOINTS] = {" + ", ".join(str(next(s["value"] for s in j["settings"] if s["is"] == "lag")) for j in joints) + "};"]
    never, at = 2 ** 31 - 1, lambda degrees, else_: else_ if degrees is None else round(degrees / 360 * text["joint"]["pulses"])
    part = buses.share
    out += ["", "// how hard each may push, in millionths of its motor's rated current: with its angle rising; falling; falling in front of `front`; opening the tool's lock, and shutting it, 0 = never", "static const push_about_t PUSH[JOINTS] = {"]
    out += [f"    {{{', '.join(str(part(j, p[k])) for k in ('forth', 'back', 'strong', 'lock', 'shut'))}, {at(p['front'], never)}, {at(p['behind'], never)}, {at(p['at_latest'], -never)}}},     // {j['name']}" for j in joints for p in [j["push"]]]
    lifts = joints[down["joint"]]
    lock, turns = next((k, j) for k, j in enumerate(joints) if j["push"]["lock"])
    out += ["};", f"#define LIFT_BY_GRAVITY {part(lifts, text['gravity']['lift'])}       // GRAVITY_JOINT falling, its zero in doubt and gravity saying that it lies near level", f"#define LOCK_JOINT {lock}", "// thousandths of what its motor is rated for: it pushes so hard once the open ring is at its stop, and once the lock is shut. By lock_t",
            f"static const int RING_END[] = {{0, {', '.join(str(round(text['touch']['ring'] * part(turns, turns['push'][k]) / 1000)) for k in ('lock', 'shut'))}}};",
            "// the same, by how much J2 and J3 push otherwise when something is in the flange's way; 0 = the others, which nobody looks at",
            f"static const int32_t IN_THE_WAY[JOINTS] = {{{', '.join(str(round(part(j, text['touch']['pushes']) / 1000)) if j['name'] in ('J2', 'J3') else '0' for j in joints)}}};",
            f"static const bool FALLS[JOINTS] = {{{', '.join(str(j['name'] in text['by_hand']['falls']).lower() for j in joints)}}};         // the arm does, when this one's brake opens"]
    row = lambda v: "{" + ", ".join(f"{x + 0.0:.6f}f" for x in v) + "}"
    out += ["", "// how each gives way to a hand: arm/buses.toml, [led]. N·m, N·m for each rad/s, s, N·m/rad", "static const struct {", "    float own, dead, drag, smooth, direct, spring[3], bends[2];", "} LED[JOINTS] = {",
            *(f"    {{{', '.join(f'{by[k]:.6f}f' for k in ('own', 'dead', 'drag', 'smooth', 'direct'))}, {row(by['spring'])}, {row(by['bends'])}}},     // {j['name']}" for j in joints for by in [{"own": led["own"][j["name"]], **led["by"][j["model"]]}]), "};"]
    out += ["", "// the boards on the two links that GRAVITY_JOINT joins, the one below it first, then those of GRAVITY_ALSO: which of our boards, and what their sensors' push is multiplied with to get its parts along",
            "// up and side. Each one's lean is atan2(side, up), and the joint's angle is the first one's less the second one's", "static const struct {", "    int board;", "    float up[3], side[3];",
            "} LEANS[4] = {" + ", ".join(f"{{{b['board']}, {row(b['up'])}, {row(b['side'])}}}" for b in (down["below"], down["above"], also["below"], also["above"])) + "};"]
    tells = [*text["own_data"]["number"], text["own_data"]["raw"], text["value"]["angle"][0]]
    out += ["", "// what each joint tells of itself after that: its number in four parts, its raw count, its angle", f"#define OWN_STEPS {len(tells)}",
            f"static const step_t OWN_DATA[OWN_STEPS] = {{{', '.join(f'{{0x{index:04X}, 0, 4, TELL, {k}}}' for k, index in enumerate(tells))}}};",
            f"static const bool NO_STOP[JOINTS] = {{{', '.join(str(j['name'] in text['own_data']['no_stop']).lower() for j in joints)}}};"]
    out += ["", "// what each joint has to be set to, in this order: index, sub, bytes, how, value", "static const step_t SET_UP[JOINTS][STEPS] = {"]
    for j, own in zip(joints, steps):
        out.append(f"    {{   // {j['name']}")
        out += [f"        {{0x{index:04X}, {sub}, {SIZE[FORMAT[objects()[index, sub]['kind']]]}, {how}, {value & 0xFFFFFFFF}u}}," for index, sub, value, how in own]
        out.append("    },")
    return "\n".join([*out, "};", *shape(), ""])


if __name__ == "__main__":
    print(*headers().values(), sep="\n")
