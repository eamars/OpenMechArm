"""Writes what goes over our own boards' line as a C header, from arm/buses.toml. Our boards and the control board are both built with it.

Run:  python Firmware/shared/describe.py        prints it. Firmware/build.py puts it where the compiler looks
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [p for p in (str(REPO / "arm"),) if p not in sys.path]

import buses  # noqa: E402


def name(text):
    return text.upper().replace(" ", "_")


def packed(fields):
    return [f"    {'uint' if t[0] == 'u' else 'int'}{t[1:]}_t {field}{f'[{count}]' if count > 1 else ''};" for field, t, count in fields]


def header():
    text = buses.load()
    own, period, plug = text["own"], text["cycle"]["period"], text["plug"]
    lost = own["push"] / 1000 * 9.81 * period
    volts = lambda ohms: round(plug["supply"] * 1000 * ohms / (ohms + plug["over"]))
    out = ["// Written by Firmware/shared/describe.py from arm/buses.toml. Change it there.", "#pragma once", "#include <stdbool.h>", "#include <stdint.h>", ""]
    for key, value in (("OWN_BOARDS", len(text["board"])), ("SYNC_MS", period), ("LEADER_NODE", text["controller"]["node"]),
                       ("BOARD_HEARTBEAT_MS", own["heartbeat"]), ("BOARD_SILENT_MS", own["silent_after"]), ("BEAT", own["beat"]), ("MEAN", own["mean"]),
                       ("KNOCK", round(own["knock"] / lost)), ("KNOCK_UNIT", f"{lost:.6f}f    // mm/s for one count in one sample"), ("NO_VALUE", f"({own['no_value']})"),
                       ("HOT", round(own["hot"] * 10)), ("FAN_FROM", round(own["fan"] * 10)), ("BRIGHT", own["bright"]), ("SYNC_NUMBERS", 240),
                       *((f"DEAD_LINE_{name(what)}_MS", ms) for what, ms in text["dead_line"].items())):
        out.append(f"#define {key} {value}")
    out += [f"#define ALARM_{name(what)} 0x{code:04X}" for what, code in text["alarm"].items()]
    present, kinds = text["present"], list(dict.fromkeys(b["kind"] for b in text["board"]))
    out += [f"#define KIND_{name(kind)} {k}" for k, kind in enumerate(kinds, 1) if kind != "tool"]
    out += [f"#define AT_{name(b['name'])} {k}" for k, b in enumerate(text["board"]) if b["kind"] == b["name"]]
    for key, value in (("TOOL_PASSES", text["tool_line"]["passes"]), *((f"PRESENT_{name(what)}", round(present[what] * 1000)) for what in ("metal", "open", "none", "opens")),
                       ("TOOL_THERE", round(text["tool_power"]["there"] * 100)), ("CLAMP_BOARD", next(k for k, b in enumerate(text["board"]) if b["name"] == text["clamp"]["board"])), ("CLAMP_AMPS", round(text["clamp"]["amps"] * 100)),
                       ("BRAKE_OPEN_MS", text["by_hand"]["open"]), ("CLAMP_LEAST_MS", text["clamp"]["lasts"][0]), ("CLAMP_MOST_MS", text["clamp"]["lasts"][1]), ("CLAMP_PULSE_MS", text["clamp"]["pulse"]), ("CLAMP_JUDGED_MS", text["clamp"]["judged"]),
                       ("TOOL_EMPTY", round(text["tool_power"]["empty"] * 100)), ("TOOL_MOST", round(text["tool_power"]["most"] * 100)),
                       *((f"TOOL_{name(what)}_MS", text["tool_power"][what]) for what in ("steady", "gone", "comes", "off_for", "tried", "emptied")), *((f"TUBE_{name(what)}_MS", text["tube_power"][what]) for what in ("heard", "rests", "silent", "comes")), ("PRESENT_SETTLES_MS", present["settles"]), ("PRESENT_KNOWN_MS", present["known"]), ("PRESENT_OPENED_MS", present["opened"]), ("PLUG_NEAR", round(plug["near"] * 1000)), ("PLUG_AFTER_MS", plug["after"]),
                       ("PROGRAM_AT", text["program"]["at"]), ("PROGRAM_PART", f"0x{text['program']['part']:03X}"), ("PROGRAM_MOST", text["program"]["most"]), ("PROGRAM_PATIENCE_MS", text["program"]["patience"]),
                       ("PROGRAM_TRIED_MS", text["program"]["tried"]), ("PROGRAM_GOOD_MS", text["program"]["good_after"]), ("PROGRAM_AGAIN_MS", text["program"]["again"])):
        out.append(f"#define {key} {value}")
    out.append(f"typedef enum {{ {', '.join('PRESENT_IS_' + name(word) for word in present['says'])} }} present_t;")
    out.append(f"typedef enum {{ {', '.join('POWER_' + name(word) for word in text['tool_power']['says'])} }} power_t;")
    out.append("typedef enum { FED_NONE, FED_MOUNT, FED_TUBE } fed_t;       // where a tool's supply comes from. One with a supply has a board, which says who it is")
    out += [f"#define TOOLS {len(text['tool'])}", "// what a tool says it is; what the wire reads with it, mV; its supply; whether it has a nozzle; what the wire reads while it touches something, if it is a probe", "static const struct {", "    uint8_t kind;", "    int32_t low, high;", "    fed_t fed;", "    bool heats;", "    int32_t touch_low, touch_high;",
            "} OUR_TOOL[TOOLS] = {" + ", ".join(f"{{{t['kind']}, {round(t['reads'][0] * 1000)}, {round(t['reads'][1] * 1000)}, FED_{name(t['fed'])}, {'true' if 'cool' in t else 'false'}, {', '.join(str(round(v * 1000)) for v in t.get('touches', (0, -1)))}}}" for t in text["tool"]) + "};"]
    for t in buses.own_telegrams(text):
        out += ["", f"#define {name(t['name'])}_SAID 0x{t['id']:03X}", f"#define {name(t['name'])}_EVERY {t['every']}", "typedef struct __attribute__((packed)) {", *packed(t["fields"]), f"}} {t['name'].replace(' ', '_')}_said_t;"]
    out += ["", f"typedef enum {{ {', '.join('LOOK_' + name(k['name']) for k in text['look'])}, LOOKS }} look_t;", f"typedef enum {{ {', '.join(name(how) for how in ('steady', 'breathes', 'blinks'))} }} look_how_t;",
            "static const struct {", "    uint8_t red, green, blue, how;", "} LOOK[LOOKS] = {" + ", ".join("{" + ", ".join(map(str, k["colour"])) + ", " + name(k["how"]) + "}" for k in text["look"]) + "};",
            "", "// which board it is: its number, and what it reads of its plug, mV, where there is one", "static const struct {", "    uint8_t node;", "    int32_t plug;",
            "} BOARD[OWN_BOARDS] = {" + ", ".join(f"{{{b['node']}, {volts(b['ohms']) if 'ohms' in b else 0}}}" for b in text["board"]) + "};"]
    said = "\n".join([*out, ""])
    return said + f"\n#define OWN_MARK 0x{int(hashlib.sha256(said.encode()).hexdigest()[:8], 16):08X}u\n"


if __name__ == "__main__":
    print(header())
