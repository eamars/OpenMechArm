"""Has every processor of ours the pins that its firmware needs? Firmware/pins.toml, what the firmware needs, against the circuits as they are drawn.

Run:  python Firmware/pins.py          all boards, in seconds; then every board once more with each two of its processor's pins changed over, to see that this is found
      python Firmware/pins.py list     every pin, what it is for and where it leads
      python Firmware/pins.py header "T board"     the same as the firmware reads it, pins.h. Firmware/build.py puts it where the compiler looks

Looked at, for each pin: that the chip can do there what it has to; that it leads through the board to the right leg of the right part, and on to the right plug; that a resistor gives it the level it has to
rest at while no program runs, and no other; that a low reaches it in spite of the chip's fault E9; that the part it meets works at 3.3 V; and that no pin is wired of which the firmware knows nothing.
The same for the inputs of the part that measures, and that the resistors before each make of its volts what pins.toml says. For the firmware: that everything it asks of the chip has its pin. And for the board's page: that its table names the same pins, not what it says of each.
On every board of ours, whatever pins.toml says of its pins: that each CAN part is kept quiet while its processor starts.

The circuit comes from the schematic. That the copper is the same is for Hardware/boards/check.py. Needs KiCad 10. Not seen here: whether a part's symbol has its legs where the part has them.
"""

from __future__ import annotations

import heapq
import math
import re
import sys
import tomllib
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOARDS, OUT = HERE.parent / "Hardware" / "boards", HERE.parent / "out" / "software" / "pins"
sys.path += [str(BOARDS), str(HERE)]
TOKEN = re.compile(r'\(|\)|"((?:[^"\\]|\\.)*)"|([^\s()"]+)')
SUPPLY = 3.3


def said(text):
    """KiCad's brackets as lists."""
    stack = [[]]
    for m in TOKEN.finditer(text):
        if m[0] == "(":
            stack.append([])
        elif m[0] == ")":
            done = stack.pop()
            stack[-1].append(done)
        else:
            stack[-1].append(m[2] if m[1] is None else m[1])
    return stack[0][0]


def ohms(value):
    """Of a resistor's value as the circuits write it, kΩ: 4.7k, 120 2W, 5m 3W, 1M."""
    n, unit = re.match(r"([\d.]+)([mkM]?)", value).groups()
    return float(n) * {"": 1e-3, "m": 1e-6, "k": 1.0, "M": 1e3}[unit]


class Circuit:
    """One board: part = {"U3": what it is}, net = {("U3", "1"): the net at that leg}, legs = {net: [("U3", "1"), ...]}, rails = nets that feed something, drives = legs that a part drives by itself."""

    def __init__(self, board):
        from check import kicad
        OUT.mkdir(parents=True, exist_ok=True)
        kicad("sch", "export", "netlist", "--format", "kicadsexpr", "-o", OUT / f"{board}.net", BOARDS / board / f"{board}.kicad_sch")
        text = {e[0]: e[1:] for e in said((OUT / f"{board}.net").read_text(encoding="utf-8"))[1:]}
        value = lambda e, key: next((x[1] for x in e if x[0] == key and len(x) > 1), "")
        self.part = {value(c[1:], "ref"): value(c[1:], "value") for c in text["components"]}
        self.net, self.called, self.rails, self.drives = {}, {}, {"GND"}, set()
        for n in text["nets"]:
            name, nodes = value(n[1:], "name"), [x[1:] for x in n[1:] if x[0] == "node"]
            for x in nodes:
                at = value(x, "ref"), value(x, "pin")
                self.net[at], self.called[at] = name, value(x, "pinfunction").removesuffix(f"_{at[1]}")
                if value(x, "pintype").startswith("power_"):
                    self.rails.add(name)
                if value(x, "pintype").split("+")[0] in ("output", "tri_state", "open_collector", "open_emitter"):
                    self.drives.add(at)
        self._sort()

    def _sort(self):
        self.legs, self.joins = defaultdict(list), defaultdict(list)
        for at, net in self.net.items():
            self.legs[net].append(at)
        for ref, value in self.part.items():
            if re.fullmatch(r"[RFL]\d+", ref) and (ref, "1") in self.net and (ref, "2") in self.net:
                a, b, k = self.net[ref, "1"], self.net[ref, "2"], ohms(value) if ref[0] == "R" else 0.0
                self.joins[a].append((b, k))
                self.joins[b].append((a, k))

    def changed_over(self, a, b):
        """The same board with the wires of two legs changed over."""
        other = object.__new__(Circuit)
        other.part, other.called, other.rails, other.drives, other.net = self.part, self.called, self.rails, self.drives, {**self.net, a: self.net[b], b: self.net[a]}
        other._sort()
        return other

    def near(self, net):
        """All that is joined to a net by resistors and fuses, {net: kΩ on the way}. A rail is reached and not passed."""
        out, waiting = {}, [(0.0, net)]
        while waiting:
            k, at = heapq.heappop(waiting)
            if at in out:
                continue
            out[at] = k
            if at not in self.rails or at == net:
                for there, more in self.joins[at]:
                    heapq.heappush(waiting, (k + more, there))
        return out

    def follow(self, net, way):
        """"" when the way leads there, or what is missing; and the kΩ up to its first part."""
        at, first = {net}, None
        for stop in way.split(" -> "):
            near = {}
            for n in at:
                for there, k in self.near(n).items():
                    near[there] = min(k, near.get(there, math.inf))
            if stop.startswith("net "):
                found = [(near[stop[4:]], None)] if stop[4:] in near else []
            else:
                what, legs = stop.rsplit(" ", 1)
                enters, _, leaves = legs.partition(">")
                found = [(near[self.net[ref, enters]], self.net.get((ref, leaves))) for ref, value in self.part.items() if value == what and self.net.get((ref, enters)) in near]
                if what not in self.part.values():
                    return f"there is no {what} on the board", first
            if not found:
                return f"it does not lead to {stop}", first
            first = min(k for k, _ in found) if first is None else first
            at = {n for _, n in found}
        return "", first


def pins_of(text, its):
    return [p for a in its.get("alike", []) for p in text["alike"][a]["pins"]] + its["pins"]


def word(p):
    return next(p[k] for k in ("out", "in", "both") if k in p)


def pads(module):
    return {f"{side}{i + 1}": at for side, row in (("L", module["left"]), ("B", module["below"]), ("R", module["right"])) for i, at in enumerate(row)}


def leads(circuit, net, p):
    """What is wrong with where it leads: sentences; and the kΩ to the first part."""
    ways, wrong, first = p["way"] if isinstance(p["way"], list) else [p["way"]], [], None
    for way in ways:
        bad, k = circuit.follow(net, way)
        if bad:
            wrong.append(bad)
        first = k if first is None else first
    return wrong, first


def one_pin(text, circuit, its, p, pad):
    """What is wrong with one pin of a processor."""
    chip, net = text["chip"], circuit.net.get((its["part"], pad), "")
    can = chip["can"].get(p["by"])
    if can is None and p["by"] not in ("pin", "PIO", "can2040"):
        return [f"nobody has said which pins can be {p['by']}"]
    if can is not None and p["gp"] not in can:
        return [f"the chip has no {p['by']} there. It has it at GP{', GP'.join(map(str, can))}"]
    wrong, first = leads(circuit, net, p)
    if wrong:
        return wrong
    # what it meets first works at 3.3 V
    near, volts = circuit.near(net), {n for (ref, _), n in circuit.net.items() if circuit.part[ref] == text["module"]["name"] and _ == "L3"}
    for way in p["way"] if isinstance(p["way"], list) else [p["way"]]:
        what, legs = way.split(" -> ")[0].rsplit(" ", 1)
        for ref, value in circuit.part.items():
            if value == what and circuit.net.get((ref, legs.split(">")[0])) in near and value in text["logic"] and circuit.net[ref, str(text["logic"][value])] not in volts:
                wrong.append(f"{value} ({ref}) takes its signals' voltage from {circuit.net[ref, str(text['logic'][value])]}, which is not the 3.3 V")
        if what not in text["logic"] and what not in text["no_logic"]["parts"] and not what.endswith("C0G"):
            wrong.append(f"nobody has said from which leg {what} takes its signals' voltage")
    # what holds it while nobody drives it. What pulls more weakly than the chip itself does not count
    weak = chip["pull_down"]
    up, down = ([k for n, k in near.items() if ok(n) and 0 < k < weak] for ok in (lambda n: n in volts, lambda n: n == "GND"))
    others = [n for n, k in near.items() if n in circuit.rails and n not in volts and n != "GND" and k < weak]
    if others:
        wrong.append(f"a resistor ties it to {', '.join(others)}")
    rests = p.get("rests")
    holds = "both ways" if up and down else "high" if up else "low" if down else None
    if holds != rests:
        wrong.append(f"while no program runs it has to rest {rests}, and {'no resistor stronger than the chip’s own pull-down holds it' if holds is None else f'a resistor holds it {holds}'}" if rests else
                     f"a resistor holds it {holds} while no program runs, and pins.toml does not know it")
    elif rests == "high":
        parallel = 1 / sum(1 / k for k in up)
        if (volt := SUPPLY * weak / (weak + parallel)) < chip["high"]:
            wrong.append(f"it rests at {volt:.1f} V only, against the chip's own pull-down: {chip['high']} V are high")
    if p["by"] not in chip["free_of_it"]:
        limit = chip["low_through"]
        if rests == "low" and min(down, default=0) > limit:
            wrong.append(f"it is held low through {min(down):.3g} kΩ. More than {limit} do not hold it: fault E9 of the chip")
        if "out" not in p and first > limit:
            wrong.append(f"what it reads comes through {first:.3g} kΩ. Through more than {limit} a low may not reach it, and it goes on reading high: fault E9 of the chip")
    return wrong


def one_input(circuit, its, m):
    """The same for an input of the part that measures."""
    at = [leg for leg, name in circuit.called.items() if circuit.part[leg[0]] == "TLA2528" and name == f"AIN{m['n']}"]
    if not at:
        return ["there is no such input on the board"]
    wrong, above = leads(circuit, net := circuit.net[at[0]], m)
    below = [k for there, k in circuit.joins[net] if there == "GND"]
    stands_for = 1 + above / below[0] if below and above is not None else 1.0
    if not wrong and abs(stands_for / m.get("volt", 1.0) - 1) > 0.001:
        wrong = [f"one volt there stands for {stands_for:.4g} by the board's resistors, and pins.toml says {m.get('volt', 1.0):.4g}"]
    return wrong


def called(p):
    return p.get("called", "")


def flashes(name):
    """How often the module's own light flashes to say that it has this processor's program."""
    return next(p["flashes"] for p in tomllib.loads((HERE / "pins.toml").read_text(encoding="utf-8"))["processor"] if p["name"] == name)


def header(name):
    """pins.h of one processor: where each pin and each input is that the chip's layer uses, and what a measured volt means."""
    text = tomllib.loads((HERE / "pins.toml").read_text(encoding="utf-8"))
    its, eight = next(p for p in text["processor"] if p["name"] == name), text["eight"]
    inputs, warm = [m for m in its.get("measures", []) if called(m)], eight["warm"]
    out = [f"// Written by Firmware/pins.py from Firmware/pins.toml, for the {name}. Change it there.", "#pragma once", ""]
    out += [f"#define PIN_{called(p)} {p['gp']}" for p in sorted(pins_of(text, its), key=lambda p: p["gp"]) if called(p)]
    out += [f"#define OWN_LIGHT {text['module']['light']}", f"#define FLASHES {its['flashes']}"]
    for m in inputs:
        out += [f"#define IN_{called(m)} {m['n']}"] + ([f"#define IN_{called(m)}_STAND_FOR {m['volt']}f"] if "volt" in m else [])
    if inputs:
        out.append(f"#define IN_ALL 0x{sum(1 << m['n'] for m in inputs):02X}")
    out += ["", f"#define EIGHT_FULL {round(eight['full'] * 1000)}          // mV", f"#define AMPS_NONE {round(eight['amps']['none'] * 1000)}", f"#define AMPS_AMPERE {eight['amps']['ampere'] * 1000}f",
            f"#define WARM_LEAST {round(warm['least'] * 1000)}", f"#define WARM_MOST {round(warm['most'] * 1000)}", f"#define WARM_UP {warm['up']}f          // kΩ", f"#define WARM_AT_25 {warm['at_25']}f", f"#define WARM_B {warm['b']}f"]
    if "tool" in its:
        sys.path[:0] = [p for p in (str(HERE.parent / "arm"),) if p not in sys.path]
        import buses
        out += ["", f"#define TOOL_KIND {next(t['kind'] for t in buses.load()['tool'] if t['name'] == its['tool'])}          // {its['tool']}"]
    return "\n".join([*out, ""])


def check(text, its, circuit):
    """[(which pin, what is wrong)] for one processor."""
    where, out = {pad: gp for pad, gp in pads(text["module"]).items() if isinstance(gp, str) or (its["part"], pad) in circuit.net}, []      # a module in sockets may leave free pins out, never its supply
    at = {gp: pad for pad, gp in where.items()}
    if circuit.part.get(its["part"]) != text["module"]["name"]:
        return [(its["part"], f"is no {text['module']['name']} on this board")]
    for pad, gp in where.items():
        drawn = circuit.called.get((its["part"], pad))
        if drawn != (gp if isinstance(gp, str) else f"GP{gp}"):
            out.append((f"pad {pad}", f"the circuit calls it {drawn}, and the module has {gp} there"))
    wanted = pins_of(text, its)
    for gp in {p["gp"] for p in wanted}:
        if len(twice := [word(p) for p in wanted if p["gp"] == gp]) > 1:
            out.append((f"GP{gp}", f"is wanted for {' and for '.join(twice)}"))
    for by in {p["by"] for p in wanted} & set(text["chip"]["can"]):
        if by != "ADC" and len(twice := [word(p) for p in wanted if p["by"] == by]) > 1:
            out.append((by, f"there is one, and it is wanted for {' and for '.join(twice)}"))
    lines = sum(p["by"] == "can2040" and "in" in p for p in wanted)
    if lines + any(p["by"] == "PIO" for p in wanted) > text["chip"]["pio"]:
        out.append(("PIO", f"{lines} CAN lines take a block each, and something else needs one: the chip has {text['chip']['pio']}"))
    for p in wanted:
        out += [(f"GP{p['gp']}, {word(p)}", w) for w in (one_pin(text, circuit, its, p, at[p["gp"]]) if p["gp"] in at else ["has no contact on this board"])]
    for pad, gp in where.items():
        if isinstance(gp, int) and gp not in {p["gp"] for p in wanted} and len(circuit.legs[circuit.net.get((its["part"], pad))]) > 1:
            out.append((f"GP{gp}", f"is wired, to {circuit.net[its['part'], pad]}, and the firmware knows nothing of it"))
    for m in its.get("measures", []):
        out += [(f"input {m['n']}, {word(m)}", w) for w in one_input(circuit, its, m)]
    return out


def at_rest(text, circuit, ref, leg):
    """V at a leg of a part while no processor runs, held by resistors to the part's own supply against the processors' pull-downs. 0 where another part drives it: that part decides then, not the resistor."""
    net, supply, weak = circuit.net[ref, str(leg)], circuit.net[ref, str(text["logic"][circuit.part[ref]])], text["chip"]["pull_down"]
    if net in circuit.rails:
        return SUPPLY if net == supply else 0.0
    near = {n: k for n, k in circuit.near(net).items() if k < weak}
    legs = [at for n in near if n not in circuit.rails for at in circuit.legs[n]]
    if circuit.drives & set(legs) or supply not in near:
        return 0.0
    down = sum(circuit.part[r] == text["module"]["name"] for r, _ in legs) / weak + sum(1 / k for n, k in near.items() if n in circuit.rails and n != supply)
    return SUPPLY / (1 + down * near[supply])


def quiet(text, circuit):
    """How many CAN parts a board has, and [(which, what is wrong)]: each has to be kept quiet until a program runs, at its silent leg, at its sending one, or by a gate before that."""
    out, parts = [], sorted({ref for (ref, _), name in circuit.called.items() if name.startswith("CANH")} | {ref for ref, value in circuit.part.items() if value in text["can"]})
    for ref in parts:
        if (its := text["can"].get(circuit.part[ref])) is None:
            out.append((f"{circuit.part[ref]} ({ref})", "nobody has said by which of its legs this CAN part is kept quiet"))
            continue
        ways = [(f"its {name} leg", its["high"], ref, its[name]) for name in ("silent", "send") if name in its]
        ways += [(f"leg {leg} of the gate {g}", gate["high"], g, leg) for g, value in circuit.part.items() if (gate := text["gate"].get(value)) and circuit.net[g, str(gate["gives"])] == circuit.net[ref, str(its["send"])]
                 for leg in gate["takes"]]
        rest = [(name, at_rest(text, circuit, r, leg), high) for name, high, r, leg in ways]
        if not any(volt >= high for _, volt, high in rest):
            out.append((f"{circuit.part[ref]} ({ref})", "nothing keeps this CAN part quiet while its processor starts, and it would hold the line. One of these has to be held high by a resistor: " +
                        ", ".join(f"{name} ({volt:.1f} V, high from {high:.1f})" for name, volt, high in rest)))
    return len(parts), out


def asked(program):
    """Everything a program asks of the chip: the port_... that its sources call. What stands in for the chip on the PC does not count."""
    from build import PROGRAMS
    return {name for pattern in PROGRAMS[program][0] if "pc/" not in pattern for file in HERE.glob(pattern) for name in re.findall(r"\b(port_\w+)\(", file.read_text(encoding="utf-8"))}


def ports(text, its):
    """What the program asks for and nobody has a pin for, and the other way round."""
    have = {p["port"] for p in pins_of(text, its) if "port" in p}
    known = have | set(its.get("elsewhere", {})) | set(its.get("lacks", [])) | set(text["no_pin"]["ports"])
    wants = asked(its["program"])
    return [(name, "the firmware asks for it, and it has no pin") for name in sorted(wants - known)] + [(name, "has a pin, and the firmware does not ask for it") for name in sorted(have - wants)]


def on_page(text, its):
    """What the table "Pin" on the board's page has too much or too little. A board with two processors has two. What a page leaves to the T board's has to be alike there."""
    page = (BOARDS / its["board"] / "README.md").read_text(encoding="utf-8")
    tables = [found for table in re.findall(r"^\| Pin \|.*\n(?:\|.*\n)+", page, re.M) if (found := {
        n for row in table.splitlines() for a, b in re.findall(r"GP(\d+)(?: to GP(\d+))?", row.split("|")[1]) for n in range(int(a), int(b or a) + 1)})]
    mine = [p["name"] for p in text["processor"] if p["board"] == its["board"]].index(its["name"])
    if mine >= len(tables):
        return [("its page", "has no table of its pins")]
    wanted, model = {p["gp"]: word(p) for p in pins_of(text, its)}, next(p for p in text["processor"] if p["board"] == "t-board")
    left = {p["gp"]: word(p) for p in pins_of(text, model)} if "The pins are those of the T board" in page else {}
    return [(f"GP{n}", "stands on the board's page, and the firmware knows nothing of it") for n in sorted(tables[mine] - set(wanted))] + [
        (f"GP{n}", f"{wanted[n]}: missing on the board's page") for n in sorted(set(wanted) - tables[mine]) if left.get(n) != wanted[n]]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:2] == ["header"]:
        print(header(sys.argv[2]))
        return 0
    text = tomllib.loads((HERE / "pins.toml").read_text(encoding="utf-8"))
    names = sorted(p.parent.name for p in BOARDS.glob("*/*.kicad_pro"))
    with ThreadPoolExecutor() as pool:
        circuits = dict(zip(names, pool.map(Circuit, names)))
    if sys.argv[1:] == ["list"]:
        for its in text["processor"]:
            print(its["name"])
            for p in sorted(pins_of(text, its), key=lambda p: p["gp"]):
                way = p["way"] if isinstance(p["way"], str) else "; ".join(p["way"])
                print(f"  GP{p['gp']:<3} {'out' if 'out' in p else 'in' if 'in' in p else 'both':5}{word(p):52}{p['by']:13}{'rests ' + p['rests'] if 'rests' in p else '':12}{way}")
            for m in its.get("measures", []):
                print(f"  in {m['n']}      {word(m):52}{'':25}{m['way']}")
        return 0
    found = {name: quiet(text, circuit) for name, circuit in circuits.items()}
    bad, tried, missed = sum(len(wrong) for _, wrong in found.values()), 0, []
    for name, (_, wrong) in found.items():
        for at, what in wrong:
            print(f"FAIL  {name}, {at}: {what}")
    if not bad:
        print(f"pass  all {sum(n for n, _ in found.values())} CAN parts are kept quiet while their processor starts. {len(names)} boards looked through")
    for its in text["processor"]:
        circuit = circuits[its["board"]]
        wrong = check(text, its, circuit) + ports(text, its) + on_page(text, its)
        bad += len(wrong)
        for at, what in wrong:
            print(f"FAIL  {its['name']}, {at}: {what}")
        wanted, later = pins_of(text, its), [f"GP{p['gp']}" for p in pins_of(text, its) if p.get("later")]
        if not wrong:
            print(f"pass  {its['name']}: {len(wanted)} pins{f' and {len(its["measures"])} inputs that measure' if 'measures' in its else ''} lead where the firmware needs them" +
                  (f". No program uses {', '.join(later)} yet" if later else ""))
        where = {gp: pad for pad, gp in pads(text["module"]).items() if isinstance(gp, int) and (its["part"], pad) in circuit.net}
        for a, b in combinations(sorted(where), 2):
            if {a, b} & {p["gp"] for p in wanted}:
                tried += 1
                fresh = set(check(text, its, circuit.changed_over((its["part"], where[a]), (its["part"], where[b])))) - set(wrong)
                if not {at.split(",")[0] for at, _ in fresh} & {f"GP{a}", f"GP{b}"}:
                    missed.append(f"{its['name']}, GP{a} and GP{b}")
    bad += len(missed)
    print(f"{'FAIL' if missed else 'pass'}  {tried} wrong boards, each with two pins of a processor changed over: " + (f"{len(missed)} not found: {'; '.join(missed[:12])}" if missed else "every one is found, by the pin's name"))
    print(f"Verdict: {'FAIL' if bad else 'pass'}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
