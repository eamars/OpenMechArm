"""The control board's schematic on four pages. control_pages.py KEPT.kicad_sch FOLDER: draws it anew from the kept one into FOLDER."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from wired import Kept, Page
src, to = Path(sys.argv[1]), Path(sys.argv[2])
old = Kept(*[f for f in (src, src.with_name("can.kicad_sch"), src.with_name("power.kicad_sch"), src.with_name("outputs.kicad_sch")) if f.exists()])
BOX2, BOX3 = "c1b0a7d2-5e34-4f0b-8a61-0d9b7a2e4c02", "c1b0a7d2-5e34-4f0b-8a61-0d9b7a2e4c03"; BOX4 = "c1b0a7d2-5e34-4f0b-8a61-0d9b7a2e4c04"
INNER = {"CAN": ["A_OUT", "B_OUT", "C_OUT", *[f"CAN_{c}_{w}" for c in "ABC" for w in "HL"], "PUMP_IN", "PUMP", "HOLD", "ARM_CS"],
         "SUPPLY": ["SUPPLY_IN", "FUSED", "VIN", "SW", "BST", *[f"BOX_{n}{x}" for n in "1234" for x in ("", "_LED")], "ARM_5V_LED", "POINT", "POINT_OUT", "TEST_LED", "TEST_JOIN"],
         "OUTPUTS": ["OUT_IN", "OUT_PUMP", "OUT_HOLD", "CONTACT_LED", "CONTACT_ON", "TRIAL_EDGE", "TRIAL_READ", "TRIAL_LED", "TRIAL_ON", "CONTACT_FED", "CONTACT_1", "CONTACT_2", "TRIAL_1", "TRIAL_2"]}
AG = dict(net="ARM_GND")
def stub(p, u, pins, far=2):
    for pin, net in pins:
        x, y = u[pin]; d = -far if pin[0] in "LB" else far; p.w((x, y), (x + d, y)); p.name(net, x + d, y, "left" if d < 0 else "right")

# ==================================================================================== page 1
p = p1 = Page(old, "Control board", 1)
def debug(p, x, plug, pads, name):
    j = p.part(plug, x + 40, 45, name=(1.2, -.5, "left"), value=(1.2, .5, "left")); at = [p.part(t, x + 22, y, 90, name=(-1.9, -.5, "right"), value=(-1.9, .5, "right"))["1"] for t, y in zip(pads, (42, 45, 48))]
    p.w(at[0], (x + 34, 42), (x + 34, 44), j["1"]); p.w(at[1], j["2"]); p.w(at[2], (x + 34, 48), (x + 34, 46), j["3"]); p.gnd(x + 29, 45); p.gnd(*j["MP"])
    p.name(name + "_SWCLK", x + 23, 42); p.name(name + "_SWDIO", x + 23, 48)

p.block("First processor", 5.5, 5.5, 57, 57, "Streams to the joints. Its firmware comes over the Jetson's serial line, on the bench by USB.")
u = p.part("U2", 32, 25, name=(-3.4, -9, ""), value=(1.2, -9, ""))
p.up("+5V", 9, 18); a, k = p.h("D2", 11, 18, left="2"); p.w((9, 18), a); p.w(k, u["L1"]); p.flag(16.5, 18); p.name("FIRST_5V", 19, 18)
p.gnd(*u["L2"], "left"); p.w(u["L3"], (18.5, 20)); p.up("+3V3", 18.5, 20, "left")
stub(p, u, (("L4", "TRIGGER_MAST"), ("L5", "TRIGGER_LOW"), ("L6", "LIGHT_DATA"), ("L7", "LIGHT_CLK"), ("L8", "C_NO"), ("L9", "C_HEARD"), ("B1", "GO_4"), ("B2", "GO_3"), ("B3", "GO_2"), ("B4", "GO_1"), ("B5", "ARM_5V_THERE")))
stub(p, u, [(f"R{i + 1}", n) for i, n in enumerate(("TO_JETSON", "FROM_JETSON", "A_SEND", "A_HEARD", "A_NO", "B_SEND", "B_HEARD", "B_NO", "C_SEND"))])
debug(p, 5.5 - 1.5, "J9", ("TP1", "TP2", "TP3"), "FIRST")
p.say("For the Raspberry Pi Debug Probe. Three short wires go down from\nthe pads under the module into the three holes.", 7, 52.5)

p.block("The watch", 58, 5.5, 113, 57, "Hears all, sends nothing. Its USB plug goes to the Jetson.")
u = p.part("U3", 86, 25, name=(-3.4, -9, ""), value=(1.2, -9, ""))
p.up("+5V", 64, 18); a, k = p.h("D3", 66, 18, left="2"); p.w((64, 18), a); p.w(k, u["L1"]); p.flag(71.5, 18); p.name("WATCH_5V", 74, 18)
p.gnd(*u["L2"], "left"); p.w(u["L3"], (78, 20)); p.name("WATCH_3V3", 78, 20, "left")
p.nc(*[u[i] for i in ("L4", "L5", "L6", "R1", "R2")]); stub(p, u, (("L7", "APART"), ("L9", "TEST_ON"), ("B1", "SWING"), ("R5", "ALIVE"))); stub(p, u, (("R7", "CONTACT"), ("R8", "TRIAL")), 1)
for pin, r, x, y, hears, net in (("L8", "R5", 80, 25, "W_JETSON_ON", "FROM_JETSON"), ("B2", "R9", 77, 29, "W_GO_3", "GO_3"), ("B3", "R8", 78, 32, "W_GO_2", "GO_2"), ("B4", "R7", 79, 35, "W_GO_1", "GO_1"), ("B5", "R6", 80, 38, "W_ARM_5V", "ARM_5V_THERE")):
    a, b = p.h(r, 71, y, words="above"); p.w(u[pin], (x, u[pin][1]), (x, y), b); p.name(hears, min(x, 79.5) - .3, y, "left"); p.w(a, (70, y)); p.name(net, 70, y, "left")
for pin, r, x, y, hears, net in (("R3", "R1", 92, 15, "W_A", "A_HEARD"), ("R4", "R4", 94, 18, "W_GATES", "WATCH_NO"), ("R6", "R2", 93, 23, "W_B", "B_HEARD"), ("R9", "R3", 94, 28, "W_C", "C_HEARD")):
    a, b = p.h(r, 99, y, left="2", words="above"); p.w(u[pin], (x, u[pin][1]), (x, y), a); p.name(hears, x + .3, y); p.w(b, (103, y)); p.name(net, 103, y)
p.say("1 kΩ in front of every pin that listens,\nso that a dead watch holds no line.", 94, 32)
debug(p, 58, "J10", ("TP4", "TP5", "TP6"), "WATCH")

p.block("Serial line to the Jetson", 114, 5.5, 159.5, 35, "Lets go of both sides when either is off.")
u = p.part("U18", 135, 19, name=(-3.3, -5, ""), value=(1, -5, "")); j = p.part("J2", 157, 27, name=(2, -4.6, "right"), value=(2, -3.7, "right"))
p.w(u["3"], (128, 17), (128, 12)); p.up("+3V3", 128, 12); a, b = p.v("C30", 119, 12); p.w((128, 12), a); p.gnd(*b)
p.w(u["5"], (128, 18)); p.name("TO_JETSON", 128, 18, "left"); a, b = p.v("R45", 122, 19); p.w(u["4"], a, (121, 19)); p.gnd(*b); p.name("FROM_JETSON", 121, 19, "left")
p.w(u["6"], (128, 20)); p.up("+3V3", 128, 20, "left"); p.gnd(*u["2"])
p.w(u["7"], (140, 12), (152, 12), (152, 25), j["1"]); p.name("JETSON_3V3", 146, 12); p.flag(142.5, 12); a, b = p.v("C31", 145, 12); p.gnd(*b)
a, b = p.v("R43", 148, 20); p.w(u["8"], (148, 18), a); p.w(b, (148, 27), j["3"]); p.name("HEARS_RAW", 140.5, 18); p.name("JETSON_HEARS", 148.5, 27)
a, b = p.v("R44", 142, 20); p.w(u["1"], (142, 19), a); p.w(b, (142, 26), j["2"]); p.name("SENDS_RAW", 141, 19); p.name("JETSON_SENDS", 148.5, 26)
p.gnd(*j["4"], "left"); p.nc(j["5"]); p.gnd(*j["MP"])
p.say("The Jetson's own line rests high: so high\nat the watch means that the Jetson is on.", 115.5, 29)

p.block("Triggers of three cameras", 114, 36, 159.5, 78, "Open outputs that only pull down, for up to 5 V. They rest\npulled down, also while this board starts, and let go for the pulse.")
j = p.part("J4", 156, 58, name=(0, -5.4, ""), value=(0, -4.5, ""))
for q, r, y, raw, net in (("Q1", "R48", 50, "LOW_1_RAW", "LOW_1"), ("Q2", "R49", 60, "LOW_2_RAW", "LOW_2"), ("Q3", "R50", 70, "MAST_RAW", "MAST")):
    t = p.part(q, 135, y, name=(2.6, -.5, "left"), value=(2.6, .5, "left")); a, b = p.h(r, 141.5, y - 3, left="2", words="above"); p.w(t["3"], (136, y - 3), a); p.gnd(*t["2"]); p.name(raw, 136.5, y - 3); p.name(net, 145, y - 3)
    p.w(b, *{"Q1": ((150, 47), (150, 56), j["1"]), "Q2": ((149, 57), (149, 58), j["3"]), "Q3": ((150, 67), (150, 61), j["6"])}[q])
a, b = p.v("R51", 126, 47); p.up("+3V3", *a); p.w((123, 50), b, (133, 50)); p.w((131, 50), (131, 60), (133, 60)); p.name("TRIGGER_LOW", 123, 50, "left")
a, b = p.v("R52", 126, 67); p.up("+3V3", *a); p.w((123, 70), b, (133, 70)); p.name("TRIGGER_MAST", 123, 70, "left")
for i in "24": p.gnd(*j[i], "left")
p.nc(j["5"]); p.gnd(*j["MP"])

p.block("Lights", 5.5, 58, 58, 88, "For SK9822 and the like: 5 V, zero, clock, data.")
u = p.part("U19", 25, 76, name=(1.2, 4.7, "left"), value=(1.2, 5.6, "left")); j = p.part("J3", 53, 74, name=(1.2, -.5, "left"), value=(1.2, .5, "left"))
p.w(u["1"], (24, 67), (17, 67)); a, b = p.v("C33", 17, 67); p.gnd(*b); p.up("+3V3", 21.5, 67)
p.w(u["8"], (26, 67), (31, 67)); a, b = p.v("C32", 31, 67); p.gnd(*b); p.up("+5V", 28.5, 67)
p.w(u["5"], (20, 79)); p.up("+3V3", 20, 79, "left"); p.gnd(*u["4"])
for pin, net in (("2", "LIGHT_CLK"), ("3", "LIGHT_DATA")): x, y = u[pin]; p.w((x, y), (x - 2, y)); p.name(net, x - 2, y, "left")
a, b = p.h("R46", 34.5, 75, words="above"); p.w(u["7"], a); p.w(b, j["3"]); p.name("CLK_5V", 30, 75); p.name("LIGHT_CLK_OUT", 38, 75)
a, b = p.h("R47", 34.5, 77, words="below"); p.w(u["6"], a); p.w(b, (47, 77), (47, 76), j["4"]); p.name("DATA_5V", 30, 77); p.name("LIGHT_DATA_OUT", 38, 77)
a, b = p.v("F2", 43, 66); p.up("+5V", *a); p.w(b, (43, 73), j["1"]); p.name("LIGHT_5V", 43.5, 73); p.gnd(*j["2"], "left"); p.gnd(*j["MP"])

p.block("Two of the other pages", 59, 58, 113, 88, "")
one = [f"{c}_{w}" for c in "ABC" for w in ("SEND", "HEARD", "NO")]
for name, file, x, pins, box, page in (("CAN lines", "can.kicad_sch", 61, [(n, "output" if "HEARD" in n else "input") for n in one] + [("ALIVE", "input"), ("WATCH_NO", "output"), ("{CAN}", "passive"), ("ARM_5V", "output"), ("ARM_GND", "passive")], BOX2, 2),
                                 ("Supply and power box", "power.kicad_sch", 86, [(f"GO_{n}", "output") for n in "1234"] + [("ARM_5V_THERE", "output"), ("WATCH_3V3", "input"), ("SWING", "input"), ("APART", "output"), ("TEST_ON", "input"), ("{SUPPLY}", "passive"), ("ARM_5V", "input"), ("ARM_GND", "passive")], BOX3, 3)):
    for (ax, ay), (net, _) in zip(p.sheet_box(name, file, x, 65, 14, len(pins) + 1, [(n, i + 1, s) for i, (n, s) in enumerate(pins)], box, page), pins):
        if net in old.ours: p.w((ax, ay), (ax + 2, ay)); (p.gnd(ax + 2, ay, "right", net) if "GND" in net else p.up(net, ax + 2, ay, "right"))
        else: p.w((ax, ay), (ax + 2, ay), kind="bus" if "{" in net else "wire"); p.name(net, ax + 2, ay)

p.block("The fourth page", 114, 79, 159.5, 104, "")
outs = [("CONTACT", "input"), ("TRIAL", "input"), ("{CAN}", "passive"), ("{OUTPUTS}", "passive"), ("ARM_5V", "input"), ("ARM_GND", "passive")]
for (ax, ay), (net, _) in zip(p.sheet_box("The watch's outputs, and holes for a meter", "outputs.kicad_sch", 118, 86, 20, len(outs) + 1, [(n, i + 1, s) for i, (n, s) in enumerate(outs)], BOX4, 4), outs):
    if net in old.ours: p.w((ax, ay), (ax + 2, ay)); (p.gnd(ax + 2, ay, "right", net) if "GND" in net else p.up(net, ax + 2, ay, "right"))
    else: p.w((ax, ay), (ax + 2, ay), kind="bus" if "{" in net else "wire"); p.name(net, ax + 2, ay)

p.block("Screws", 5.5, 89, 58, 104, "No copper near them: the base plate is earthed, and this board's zero is tied to nothing.")
for r, x in (("H1", 10), ("H2", 21), ("H3", 32), ("H4", 43)): p.part(r, x, 98, name=(1.4, -.5, "left"), value=(1.4, .5, "left"))

# ==================================================================================== page 2
p = p2 = Page(old, "Control board: CAN lines", 2, BOX2)
p.block("CAN A, B, C", 5.5, 5.5, 113, 82, "A gate lets a line's data through only while neither the first processor nor the watch says no.")
for i, c in enumerate("ABC"):
    y, gate, u, cap, fuse, end, jack = 22 + 25 * i, f"U{4 + i}", f"U{7 + i}", 8 + 4 * i, f"F{3 + i}", f"R{11 + 2 * i}", f"J{6 + i}"
    p.say(f"CAN {c}", 7, y - 9.5, 2, True)
    g = p.part(gate, 36, y, name=(1.2, -2.6, "left"), value=(1.2, 3, "left")); p.w(g["5"], (36, y - 7)); p.up("+3V3", 36, y - 7); a, b = p.v(f"C{cap}", 42, y - 6); p.w((36, y - 6), a); p.gnd(*b); p.gnd(*g["2"])
    p.w(g["6"], (29, y - 2)); p.name("WATCH_NO", 29, y - 2, "left"); p.w(g["1"], (29, y)); p.out(f"{c}_SEND", 29, y, "left", "input")
    a, b = p.v(f"R{10 + 2 * i}", 20, y - 1); p.up("+3V3", *a); p.w(g["3"], b, (18, y + 2)); p.out(f"{c}_NO", 18, y + 2, "left", "input")
    t = p.part(u, 64, y + 1, name=(-3.3, -4, ""), value=(1.4, -4, "")); p.w(g["4"], t["2"]); p.name(f"{c}_OUT", 47, y)
    p.w(t["1"], (58, y - 1), (58, y - 7)); p.up("+3V3", 58, y - 7); a, b = p.v(f"C{cap + 1}", 52, y - 6); p.w((58, y - 6), a); p.gnd(*b)
    p.w(t["3"], (57, y + 1)); p.out(f"{c}_HEARD", 57, y + 1, "left"); p.gnd(*t["4"])
    p.w(t["8"], (69, y - 9)); p.up("ARM_5V", 69, y - 9)
    for r, x in ((f"C{cap + 2}", 73), (f"C{cap + 3}", 79)): a, b = p.v(r, x, y - 8); p.w((69, y - 8), a); p.gnd(*b, **AG)
    p.w(t["5"], (71, y + 3), (71, y + 3.5)); p.gnd(71, y + 3.5, **AG); j = p.part(jack, 106, y + 1, name=(1.2, -.5, "left"), value=(1.2, .5, "left"))
    p.w(t["7"], (86, y), (86, y - 4), (101, y - 4), (101, y), j["1"]); p.w(t["6"], (84, y + 1), (84, y + 4), (99, y + 4), (99, y + 1), j["2"]); p.name(f"CAN_{c}_H", 75, y); p.name(f"CAN_{c}_L", 75, y + 1, "right")
    a, b = p.v(fuse, 92, y - 4); d, e = p.v(end, 92, y + 1); p.w(b, d); assert e == (92, y + 4); p.nc(j["3"]); p.gnd(*j["MP"], **AG)
p.line((64, 11), (64, 18)); [p.line((64, 27 + 25 * i), (64, 43 + 25 * i)) for i in range(2)]; p.line((64, 77), (64, 81)); p.say("the board's own side", 53.5, 80); p.say("the arm's side", 65, 80)
p.say("120 Ω of 2 W: they stand 48 V on a wire. The fuse\nopens when one wire of the pair touches 48 V and\nthe other metal. No protection diodes: the parts\nthemselves stand 70 V.", 83, 7)

p.block("5 V for the arm's side of the three lines", 114, 5.5, 159.5, 36, "Isolated, 1.5 kV. The converter wants 50 mA of load at least: more\nthan three idle lines take, so two resistors take it.")
u = p.part("U11", 128, 22, name=(-3, -3.6, ""), value=(-1, 3.7, "")); p.w(u["2"], (121, 21), (121, 20)); p.up("+5V", 121, 20); a, b = p.v("C23", 117, 21); p.w((121, 21), a); p.gnd(*b); p.gnd(*u["1"], "left"); p.nc(u["3"])
p.w(u["6"], (133, 16), (137, 16)); p.up("ARM_5V", 137, 16); a, b = p.v("C24", 138, 22); p.w(u["8"], a); p.gnd(*b, **AG); p.name("ARM_CS", 133.5, 22); p.w(u["7"], (133, 24.5)); p.gnd(133, 24.5, **AG)
for r, x in (("C25", 139.5), ("C26", 145), ("R18", 151), ("R19", 155.5)): a, b = p.v(r, x, 16); p.w((137, 16), a); p.gnd(*b, **AG)
p.line((128, 13), (128, 17.7)); p.line((128, 27.5), (128, 34)); p.say("the board's own side", 117, 33); p.say("the arm's side", 129, 33)

p.block("The watch's yes", 5.5, 83, 113, 111, "Its pin has to keep changing, every 0.125 ms. The gates shut 0.9 to 3.7 ms after it stops, at high or at low (watch.py).")
p.out("ALIVE", 12, 99, "left", "input"); a, b = p.h("R16", 15, 99); p.w((12, 99), a); c, d = p.h("C20", 25, 99); p.w(b, c); p.name("PUMP_IN", 19, 99); t = p.part("D4", 34, 97, name=(0, -2.3, ""), value=(0, -1.4, "")); p.w(d, (34, 99)); p.name("PUMP", 29, 99); p.gnd(*t["1"], "left")
u = p.part("U10", 66, 97, name=(-1, 3.4, "left"), value=(-1, 4.3, "left")); p.w(t["2"], u["2"]); p.name("HOLD", 38, 97)
for r, x in (("C21", 45), ("R17", 52)): a, b = p.v(r, x, 97); p.gnd(*b)
p.w(u["5"], (64, 90)); p.up("+3V3", 64, 90); a, b = p.v("C22", 69, 91); p.w((64, 91), a); p.gnd(*b); p.gnd(*u["3"]); p.nc(u["1"])
a, b = p.v("R53", 77, 94); p.up("+3V3", *a); p.w(u["4"], b, (82, 97)); p.out("WATCH_NO", 82, 97); p.say("Low: the gates may open.", 81, 99)

p.block("Names", 114, 37, 159.5, 52, "The names inside this page are carried to the first one, so that\nthey are the same there and on the board.")
p.w((118, 47), (124, 47), kind="bus"); p.out("{CAN}", 124, 47, shape="passive"); p.up("ARM_5V", 134, 46); p.w((134, 46), (134, 47), (136, 47)); p.out("ARM_5V", 136, 47); p.w((146, 46), (146, 47)); p.w((146, 46), (148, 46)); p.gnd(146, 47, **AG); p.flag(147, 46); p.out("ARM_GND", 148, 46, shape="passive")

# ==================================================================================== page 3
p = p3 = Page(old, "Control board: supply and power box", 3, BOX3)
p.block("9 to 20 V to 5 V, 2 A", 5.5, 5.5, 159.5, 37, "From the Jetson's power brick, branched off before the Jetson. The diode holds a wrong connection back. About 0.9 A with everything on, eight lights too.")
j = p.part("J1", 11, 21, mirror="y", name=(0, -6.6, ""), value=(0, -5.7, "")); p.w(j["1"], (15, 18), (15, 19)); p.w(j["2"], (15, 19)); p.gnd(15, 19); p.flag(15, 18); p.nc(*[j[i] for i in "3456"]); p.gnd(*j["MP"])
p.w(j["7"], (17, 24)); p.w(j["8"], (17, 25), (17, 24)); a, b = p.h("F1", 25, 24); p.w((17, 24), a); p.flag(18.5, 24); p.name("SUPPLY_IN", 20, 24); c, k = p.h("D1", 33, 24, left="2"); p.w(b, c); p.name("FUSED", 28.8, 24)
u = p.part("U1", 68, 25, name=(-2.4, -3, ""), value=(1.2, -3, "")); p.w(k, u["3"]); p.flag(38, 24); p.w(u["2"], (62, 26), (62, 24)); p.name("VIN", 58, 24); p.gnd(*u["4"])
for r, x in (("C1", 42), ("C2", 48), ("C3", 54)): p.w((x, 24), (x, 25)); a, b = p.v(r, x, 25); p.gnd(*b)
l, m = p.h("L1", 84, 24); p.w(u["5"], l); p.name("SW", 73, 24); a, b = p.v("C4", 78, 24, top="2"); p.w(b, (74, 27), (74, 25), u["6"]); p.name("BST", 74.5, 27); p.w(u["1"], (73, 26), (73, 30), (92, 30), (92, 24)); p.w(m, (126, 24), (126, 23)); p.up("+5V", 126, 23); p.flag(120, 24)
for r, x in (("C5", 98), ("C6", 105), ("C7", 112)): p.w((x, 24), (x, 25)); a, b = p.v(r, x, 25); p.gnd(*b)

p.block("Signals of the power box, 24 V, and the arm's 5 V", 5.5, 38, 84, 104, "Low means go: the signal is there. No signal or a broken wire: high, which means stop. Pulled up and not down, as\nthe RP2350 holds a line up that only a resistor pulls down (its fault E9). The two resistors in a row stand 60 V.")
j = p.part("J5", 11, 66, mirror="y", name=(0, -5.4, ""), value=(0, -4.5, ""))
for n, (y, jog) in enumerate(((50, 17), (61, 19), (72, 19), (83, 17), (94, 0)), 1):
    u = p.part(f"U{11 + n}", 58, y + 1, name=(-1.4, -2.2, ""), value=(-.6, 2.2, "")); led = f"BOX_{n}_LED" if n < 5 else "ARM_5V_LED"
    if n < 5:
        r = 21 + 3 * (n - 1); a, b = p.h(f"R{r}", 27, y); c, d = p.h(f"R{r + 1}", 34, y); p.w(j[str(n)], (jog, j[str(n)][1]), (jog, y), a); p.w(b, c); p.name(f"BOX_{n}", 20, y); p.w(d, u["1"])
        a, b = p.v(f"D{4 + n}", 47, y); p.w(b, (53, y + 3), (53, y + 2), u["2"]); p.gnd(50.5, y + 3, **AG); up, net = f"R{r + 2}", f"GO_{n}"
    else: a, b = p.h("R20", 34, y); p.w((30, y), a); p.up("ARM_5V", 30, y); p.w(b, u["1"]); p.w(u["2"], (53, y + 2), (53, y + 3)); p.gnd(53, y + 3, **AG); up, net = "R33", "ARM_5V_THERE"
    p.name(led, 38, y); a, b = p.v(up, 66, y - 3); p.up("+3V3", *a); p.w(u["4"], b, (71, y)); p.out(net, 71, y); p.gnd(*u["3"])
    p.line((58, y + 4), (58, y + 8))
p.w(j["5"], (15, 67), (15, 69)); p.w(j["6"], (15, 68)); p.gnd(15, 69, **AG); p.nc(j["7"]); p.gnd(*j["MP"], **AG)
p.say("1, 2: the safety relay's\n        two quick contacts\n3: 48 V is there\n4: free", 7, 86); p.say("the arm's side", 50, 101.7); p.say("the board's own side", 59, 101.7)

p.block("Are the two sides apart?", 85, 38, 159.5, 88, "The watch swings a point; joined to the arm's zero it swings a quarter less (zeros.py). The relay joins them for the test.")
p.out("SWING", 92, 55, "left", "input"); a, b = p.h("R34", 94, 55); p.w((92, 55), a); u = p.part("U17", 126, 56, name=(-3, -4, ""), value=(1.5, -4, "")); p.w(b, u["3"]); p.name("POINT", 115.5, 55)
a, b = p.v("R35", 103, 52); p.w(a, (103, 51)); p.w((103, 51), (101, 51)); p.out("WATCH_3V3", 101, 51, "left", "input"); a, b = p.v("R36", 103, 55); p.gnd(*b); a, b = p.v("C27", 108, 55); p.gnd(*b)
p.w(u["4"], (119, 56), (119, 61), (133, 61), (133, 56)); p.gnd(*u["2"]); a, b = p.h("R40", 139, 56); p.w(u["1"], a); p.name("POINT_OUT", 133.5, 56); a, b = p.v("C28", 144, 56); p.gnd(*b); p.w((142, 56), (149, 56)); p.out("APART", 149, 56)
p.w(u["5"], (131, 49)); p.name("WATCH_3V3", 131.3, 49); a, b = p.v("C29", 137, 49); p.w((131, 49), a); p.gnd(*b)
p.w((114, 55), (114, 67)); a, b = p.h("R37", 118, 67); p.w((114, 67), a); c, d = p.h("R38", 124, 67); p.w(b, c); a, b = p.h("R39", 130, 67); p.w(d, a); p.w(b, (136, 67)); p.gnd(136, 67, **AG)
p.out("TEST_ON", 92, 79, "left", "input"); a, b = p.h("R41", 94, 79); p.w((92, 79), a); u = p.part("K1", 111, 79, name=(-3, -3.8, ""), value=(1.2, -3.8, "")); p.w(b, u["1"]); p.name("TEST_LED", 98.5, 79); p.gnd(*u["2"])
p.gnd(*u["4"], "right", **AG); a, b = p.h("R54", 132, 80, words="below"); p.w(u["3"], a); p.name("TEST_JOIN", 124.5, 80); c, d = p.h("R42", 138, 80, words="below"); p.w(b, c); p.w(d, (143, 80)); p.gnd(143, 80); p.line((111, 82.5), (111, 86)); p.say("the board's own side", 100, 85); p.say("the arm's side", 112, 85)
p.say("To the arm's zero, over 1.5 MΩ:", 114.5, 63.8); p.say("The test joins the arm's zero to the board's,\nover 200 kΩ:", 117.5, 75)

p.block("Names", 85, 89, 159.5, 98.5, "The names inside this page are carried to the first one, so that they are the same there and on the board.")
p.w((90, 96), (96, 96), kind="bus"); p.out("{SUPPLY}", 96, 96, shape="passive"); p.up("ARM_5V", 118, 95); p.w((118, 95), (118, 96), (120, 96)); p.out("ARM_5V", 120, 96, shape="input"); p.w((134, 95), (136, 95)); p.gnd(134, 95, **AG); p.out("ARM_GND", 136, 95, shape="passive")

# ==================================================================================== page 4
p = p4 = Page(old, "Control board: the watch's outputs, and holes for a meter", 4, BOX4)
p.block("The hot tool's contact in the power box", 5.5, 5.5, 159.5, 34, "The watch permits it: its pin has to keep changing, as for the gates, so a watch that hangs lets the contact go. It drives a small relay's coil there, 24 V and 0.05 A at most, with a diode across it.")
y = 21; p.out("CONTACT", 12, y + 2, "left", "input"); a, b = p.h("R55", 15, y + 2); p.w((12, y + 2), a); c, d = p.h("C34", 25, y + 2); p.w(b, c); p.name("OUT_IN", 19, y + 2); t = p.part("D9", 34, y, name=(0, -2.3, ""), value=(0, -1.4, "")); p.w(d, (34, y + 2)); p.name("OUT_PUMP", 28.5, y + 2); p.gnd(*t["1"], "left")
u = p.part("U20", 66, y, name=(-1, 3.4, "left"), value=(-1, 4.3, "left")); p.w(t["2"], u["2"]); p.name("OUT_HOLD", 38, y)
for r, x in (("C35", 45), ("R56", 52)): a, b = p.v(r, x, y); p.gnd(*b)
def relay(u, k, cap, led, name, on, y):
    """An inverter that pulls a light relay's lamp down."""
    p.w(u["5"], (64, y - 7)); p.up("+3V3", 64, y - 7); a, b = p.v(cap, 69, y - 6); p.w((64, y - 6), a); p.gnd(*b); p.gnd(*u["3"]); p.nc(u["1"])
    k = p.part(k, 96, y - 1, name=(-3, -3.8, ""), value=(1.2, -3.8, "")); a, b = p.h(led, 80, k["1"][1], words="above"); p.up("+3V3", 78, a[1], "left"); p.w((78, a[1]), a); p.w(b, k["1"]); p.name(name, 84, a[1]); p.w(u["4"], (74, y), (74, k["2"][1]), k["2"]); p.name(on, 86, k["2"][1])
    p.line((96, y + 2.5), (96, y + 6)); p.say("the board's own side", 85, y + 5); p.say("the arm's side", 97, y + 5); return k
k = relay(u, "K2", "C37", "R57", "CONTACT_LED", "CONTACT_ON", y)
a, b = p.h("F6", 112, k["4"][1], words=("above" if k["4"][1] < k["3"][1] else "below")); p.w(k["4"], a); p.name("CONTACT_FED", 102, a[1]); p.w(b, (118, a[1])); p.name("CONTACT_1", 118, a[1]); p.w(k["3"], (118, k["3"][1])); p.name("CONTACT_2", 118, k["3"][1])
p.say("The fuse saves the relay when a\nwire of this pair touches metal.", 128, 17)

p.block("The clamp's trial", 5.5, 35, 159.5, 62, "One rising edge gives one pulse of some 50 ms, made by the capacitor. A pin that stays high or low does nothing more. The clamp takes one push from it, whatever the relay does after.")
y = 50; p.out("TRIAL", 12, y, "left", "input"); a, b = p.h("C36", 25, y); p.w((12, y), a); a2, b2 = p.h("R59", 50, y); p.w(b, a2); p.name("TRIAL_EDGE", 30, y); a, c = p.v("R58", 42, y); p.gnd(*c); u = p.part("U21", 66, y, name=(-1, 3.4, "left"), value=(-1, 4.3, "left")); p.w(b2, u["2"]); p.name("TRIAL_READ", 54, y)
k = relay(u, "K3", "C38", "R60", "TRIAL_LED", "TRIAL_ON", y); p.w(k["4"], (118, k["4"][1])); p.name("TRIAL_1", 118, k["4"][1]); p.w(k["3"], (118, k["3"][1])); p.name("TRIAL_2", 118, k["3"][1])

p.block("Their plug", 5.5, 63, 58, 100, "12 pins, as nothing else on the arm's boards but the clamp has.")
j = p.part("J11", 45, 82, name=(1.2, -.5, "left"), value=(1.2, .5, "left"))
for n, net in (("1", "CONTACT_1"), ("2", "CONTACT_2"), ("11", "TRIAL_1"), ("12", "TRIAL_2")): p.w((36, j[n][1]), j[n]); p.name(net, 36, j[n][1], "left")
p.nc(*[j[str(i)] for i in range(3, 11)]); p.gnd(*j["MP"], **AG); p.say("1, 2: the hot tool's contact\n11, 12: the clamp's trial, on the\n        same pins as at the clamp", 8, 92)

p.block("Holes for a meter's tip", 59, 63, 159.5, 88, "")
for i, (r, net) in enumerate((("TP7", "+5V"), ("TP8", "+3V3"), ("TP9", "GND"), ("TP10", "ARM_5V"), ("TP11", "ARM_GND"))):
    x = 63 + 9 * i + (3 if i > 2 else 0) + (3 if i > 3 else 0); q = p.part(r, x, 72, name=(.8, -1.9, "left"), value=(.8, -1, "left"))["1"]; p.w(q, (x, 74)); (p.gnd(x, 74, **(AG if "ARM" in net else {})) if "GND" in net else p.w((x, 74), (x + 2, 74)) or p.up(net, x + 2, 74))
for i, (r, net) in enumerate((f"TP{12 + 2 * n + m}", f"CAN_{c}_{w}") for n, c in enumerate("ABC") for m, w in enumerate("HL")):
    x = 112 + 24 * (i % 2); y = 70 + 6 * (i // 2); q = p.part(r, x, y, name=(.8, -1.9, "left"), value=(.8, -1, "left"))["1"]; p.w(q, (x, y + 1), (x + 3, y + 1)); p.name(net, x + 3, y + 1)

p.block("Names", 59, 89, 159.5, 100, "The names inside this page are carried to the first one, so that they are the same there and on the board.")
p.w((64, 96), (70, 96), kind="bus"); p.out("{CAN}", 70, 96, shape="passive"); p.w((82, 96), (88, 96), kind="bus"); p.out("{OUTPUTS}", 88, 96, shape="passive"); p.up("ARM_5V", 108, 95); p.w((108, 95), (108, 96), (110, 96)); p.out("ARM_5V", 110, 96, shape="input"); p.w((128, 95), (130, 95)); p.gnd(128, 95, **AG); p.out("ARM_GND", 130, 95, shape="passive")

pages = ((p1, "control.kicad_sch"), (p2, "can.kicad_sch"), (p3, "power.kicad_sch"), (p4, "outputs.kicad_sch"))
for page, file in pages:
    odd = page.odd(); page.save(to / file); print(f"page {page.number}: {len(page.put_)} parts; hard to read: {len(odd)}"); print("".join(f"   {o}\n" for o in odd), end="")
put = [r for page, _ in pages for r in page.put_]; print("not drawn:", sorted(set(old.parts) - set(put)) or "none", "| twice:", [r for r in put if put.count(r) > 1] or "none")
f = to / "control.kicad_pro"; raw = f.read_bytes(); j = json.loads(raw); j["schematic"]["bus_aliases"] = INNER; new = (json.dumps(j, indent=2, ensure_ascii=False) + "\n").encode()
f.write_bytes(new.replace(b"\n", b"\r\n") if b"\r\n" in raw else new)
