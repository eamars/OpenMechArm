"""Writes what the control board's firmware has to know about the arm as a C header, from arm/ and EYOU's EDS file. Nothing of it is entered a second time.

Run:  python Firmware/control/describe.py        prints it. Firmware/control/build.py puts it where the compiler looks
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "arm"), str(REPO / "sim")]

import buses  # noqa: E402
from eyou_joint import FORMAT, objects  # noqa: E402

SIZE = {"b": 1, "B": 1, "h": 2, "H": 2, "i": 4, "I": 4}
WRITE, CHECK, SHARE = "WRITE", "CHECK", "SHARE"         # write it; write it and read it back; the same with a share of the motor's rated current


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
                steps += [(base + n, 2, here["every"], WRITE), (at + n, 0, 0, WRITE)]
                steps += [(at + n, k, index << 16 | width, WRITE) for k, (index, width) in enumerate(here["objects"], 1)]
                steps += [(at + n, 0, len(here["objects"]), CHECK), (base + n, 1, cob, CHECK)]
    return steps


def header():
    text, joints, telegrams = buses.load(), buses.joints(), buses.telegrams(buses.load())
    lines, period = sorted({j["line"] for j in joints}), text["cycle"]["period"]

    def cycles(ms):
        if ms % period:
            raise ValueError(f"{ms} ms is no whole number of cycles of {period} ms")
        return ms // period

    out = ["// Written by Firmware/control/describe.py from arm/ and EYOU's EDS file. Change it there.", "#pragma once", '#include "joints.h"', ""]
    for key, value in (("JOINTS", len(joints)), ("LINES", len(lines)), ("PERIOD_MS", period), ("MISSES", text["cycle"]["misses"]), ("OUR_NODE", text["controller"]["node"]),
                       ("HEARTBEAT_CYCLES", cycles(text["controller"]["heartbeat"])), ("BRAKE_OPENS_CYCLES", cycles(text["joint"]["brake_opens"])),
                       ("PATH_KEEP_CYCLES", cycles(text["path"]["keep"]))):
        out.append(f"#define {key} {value}")
    for t in telegrams:
        out.append(f"#define {name(t['name'])}_ID 0x{t['id']:03X}")
        out.append(f"#define {name(t['name'])}_SIZE {t['size']}")
        at = 0
        for value, (_, bits) in zip(t["carries"], t["objects"]):
            out.append(f"#define {name(value)}_AT {at}")
            at += bits // 8
    steps = [pdo_steps(j["node"], telegrams) + [(*s["at"], round(j["of_rated"] * 1e6), SHARE) if s["value"] is None else (*s["at"], s["value"], CHECK) for s in j["settings"]] for j in joints]
    out += [f"#define STEPS {len(steps[0])}", "", "// number, line, turning limits and the furthest way in one cycle, in pulses", "static const joint_about_t JOINT[JOINTS] = {"]
    for j in joints:
        low, high = (round(x / 360 * text["joint"]["pulses"]) for x in j["limit"])
        out.append(f"    {{{j['node']}, {lines.index(j['line'])}, {low}, {high}, {int(j['speed_limit'] / 360 * text['joint']['pulses'] * period / 1000)}}},     // {j['name']}, {j['line']}")
    out += ["};", "", "// what each joint has to be set to, in this order: index, sub, bytes, how, value", "static const step_t SET_UP[JOINTS][STEPS] = {"]
    for j, own in zip(joints, steps):
        out.append(f"    {{   // {j['name']}")
        out += [f"        {{0x{index:04X}, {sub}, {SIZE[FORMAT[objects()[index, sub]['kind']]]}, {how}, {value & 0xFFFFFFFF}u}}," for index, sub, value, how in own]
        out.append("    },")
    return "\n".join([*out, "};", ""])


if __name__ == "__main__":
    print(header())
