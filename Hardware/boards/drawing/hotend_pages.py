"""The hotend's board on three pages. hotend_pages.py KEPT.kicad_sch FOLDER: draws it anew from the kept one into FOLDER."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from wired import Kept, Page
from circuits import can, finish, motion, processor, supply
src, to = Path(sys.argv[1]), Path(sys.argv[2]); old = Kept(*[f for f in (src, src.with_name("heater.kicad_sch"), src.with_name("motor.kicad_sch")) if f.exists()])
BOX2, BOX3 = "a4d9e2b7-3c16-4f85-b0a2-6d7c1e9f8a02", "a4d9e2b7-3c16-4f85-b0a2-6d7c1e9f8a03"
INNER = {"HEATER": ["HEAT_IN", "HEAT_DEN", "HEAT_SENSE", "HEATER_PLUS", "HEATER_MINUS", "MAY_HEAT", "BEAT_PULSE", "ALIVE", "ALIVE_LEAST", "TOO_HOT", "LIKE_HOT"],
         "MOTOR": ["VSUP", "RON", "BST", "SW", "RAMP", "FB", "MOTOR_WIRE", "MOTOR_AWAKE", "MOTOR_AMPS", "PUMP_TOP", "PUMP_A", "PUMP_B", "CORE_1V8", "COIL_A1", "COIL_A2", "COIL_B1", "COIL_B2", "FAN1_PLUS", "FAN1_MINUS", "FAN2_PLUS", "FAN2_MINUS", "FAN_GATE", "FILAMENT_5V"]}

# ==================================================================================== page 1
p = p1 = Page(old, "Hotend's board", 1)
p.block("Processor", 5.5, 5.5, 57, 46, "The pins of the T board where it has the same. First firmware by USB, later ones over CAN.")
processor(p, 37, 24, "U1", "D2", "TP1", (("L4", "CS"), ("L5", "MISO"), ("L6", "MOSI"), ("L7", "SCK"), ("L8", "BEAT"), ("B1", "HEAT"), ("B2", "LIMIT_TEST"), ("B3", "ALIVE_BEAT"), ("B4", "MOTOR_LINE"), ("B5", "MOTION_READY")),
          (("R1", "SDA"), ("R2", "SCL"), ("R3", "CAN_TX"), ("R4", "CAN_RX"), ("R5", "CAN_SILENT"), ("R6", "MOTOR_OFF"), ("R7", "STEP"), ("R8", "FAN_ON"), ("R9", "DIR")))
p.block("24 V along the tube, CAN from the mount", 58, 5.5, 111, 46, "Not isolated: the forearm board isolates this line from the arm. Stands 70 V.")
j = p.part("J1", 105, 14, name=(.5, -2.9, ""), value=(1.5, -2, "")); p.w(j["1"], (98, 13)); p.name("TOOL_24V", 98, 13); p.nc(j["2"]); p.gnd(*j["3"], "left"); p.w((61, 31), (64, 31)); p.gnd(61, 31); p.flag(64, 31)
h, l = can(p, 82, 24, "U3", "R5", "C10", "C11"); j = p.part("J5", 105, 28, name=(.5, -2.9, ""), value=(1.5, -2, "")); p.w(h, (98, 25), (98, 27), j["1"]); p.w(l, (96, 26), (96, 28), j["2"]); p.name("CANH", 88.5, 25); p.name("CANL", 88.5, 26); p.gnd(*j["3"], "left"); p.gnd(*j["MP"])
p.say("The 24 V come from the power box, whose contact opens with a stop. The\nsupply holds its own current in a short. The CAN line's zero comes beside\nits wires from the pad board, which has 2 kΩ to the arm's return: so no\nheater's current goes back through the arm. No 120 Ω, as in no tool.", 60, 36)
p.block("Motion sensor", 112, 5.5, 159.5, 46, "Beside a mounting screw, its axes along the board's edges. Samples on the beat."); motion(p, 134, 26, "U4", "R6", ("C12", "C13"))
p.block("Measuring", 5.5, 47, 86, 80, "Seven inputs, all against 3.3 V, as on the T board. How warm the board is, U4 and U7 say.")
u = p.part("U8", 55, 67, name=(-3.3, -6, ""), value=(1.2, -6, ""))
for pin, net in (("16", "HEATER_AMPS"), ("1", "HEATER_READ"), ("2", "SENSOR_READ"), ("4", "MAY_READ"), ("5", "FAN1_AMPS")): x, y = u[pin]; p.w((x, y), (x - 1, y)); p.name(net, x - 1, y, "left")
p.w(u["6"], (u["6"][0] - 1, u["6"][1])); p.name("FILAMENT_READ", u["6"][0] - 1, u["6"][1], "left"); p.w(u["3"], (42, 67)); p.gnd(42, 67, "left")
a, b = p.h("R40", 21, 73); p.w((19, 73), a); p.name("FILAMENT", 19, 73, "left"); c, d = p.v("R41", 28, 73); p.w(b, c, (30, 73)); p.gnd(*d); p.name("FILAMENT_READ", 30, 73)
p.say("The extruder's filament switch: 1.9 V while there is filament, zero\nwithout it and with the plug out. Its input is not one beside the\nsensor's, as a bridge of solder there would blind both guards.", 34, 75.5)
a, b = p.v("R35", 22, 60); p.w((22, 59), a); p.w((22, 59), (20, 59)); p.name("TOOL_24V", 20, 59, "left"); c, d = p.v("R36", 22, 63); p.gnd(*d); a, b = p.v("C37", 29, 63); p.w((22, 63), a, u["15"]); p.gnd(*b); p.name("VOLTS", 36, 63); p.say("24 V reads as 1.85 V.", 16, 69)
p.w(u["7"], (61, 63), (61, 54)); p.w(u["10"], (61, 64), (61, 63)); p.up("+3V3", 61, 54)
for r, x in (("C38", 64), ("C39", 69)): a, b = p.v(r, x, 55); p.w((61, 55), a); p.gnd(*b)
a, b = p.h("C40", 66, 65, words="above"); p.w(u["8"], a); p.gnd(*b, "right"); p.name("DECAP", 61.5, 65)
for r, x, pin, net in (("R37", 74, "14", "SDA"), ("R38", 78, "13", "SCL")): a, b = p.v(r, x, 62); p.up("+3V3", *a); p.w(u[pin], (x, u[pin][1]), b); p.name(net, 61.5, u[pin][1])
p.nc(u["11"], u["12"]); p.w(u["9"], (61, 70), (61, 72)); p.w(u["17"], (61, 71)); p.gnd(61, 72)
p.block("The other two pages", 87, 47, 159.5, 80, "")
for name, file, x, pins, box, page in (("Heater", "heater.kicad_sch", 89, (("HEAT", "input"), ("ALIVE_BEAT", "input"), ("LIMIT_TEST", "input"), ("HEATER_AMPS", "output"), ("HEATER_READ", "output"), ("SENSOR_READ", "output"), ("MAY_READ", "output"), ("SENSOR", "passive"), ("TOOL_24V", "passive"), ("{HEATER}", "passive")), BOX2, 2),
                                 ("Supply, motor and fans", "motor.kicad_sch", 124, (("STEP", "input"), ("DIR", "input"), ("MOTOR_OFF", "input"), ("MOTOR_LINE", "bidirectional"), ("FAN_ON", "input"), ("FAN1_AMPS", "output"), ("SENSOR", "passive"), ("FILAMENT", "passive"), ("TOOL_24V", "passive"), ("{MOTOR}", "passive")), BOX3, 3)):
    for (ax, ay), (net, _) in zip(p.sheet_box(name, file, x, 57, 15, len(pins) + 1, [(n, i + 1, s) for i, (n, s) in enumerate(pins)], box, page), pins): p.w((ax, ay), (ax + 2, ay), kind="bus" if "{" in net else "wire"); p.name(net, ax + 2, ay)
p.block("Screws", 5.5, 81, 58, 96, "Into the printed holder on the hotend's cooling fan.")
for r, x in (("H1", 20), ("H2", 36)): p.part(r, x, 90, name=(1.4, -.5, "left"), value=(1.4, .5, "left"))

# ==================================================================================== page 2
p = p2 = Page(old, "Hotend's board: the heater", 2, BOX2)
p.block("Two switches, one in each wire of the heater", 5.5, 5.5, 159.5, 43, "If one of them fails shut, the other still switches it off. U5 does the regulating and holds a short; Q1 is held on only by the circuit below. What is measured shows a switch that failed, before it is needed.")
u = p.part("U5", 50, 24, name=(-3.3, -6, ""), value=(1.2, -6, "")); p.out("HEAT", 14, 20, "left", "input"); a, b = p.v("R9", 17, 20); p.gnd(*b); a, b = p.h("R7", 24, 20, words="above"); p.w((14, 20), a); p.w(b, u["4"]); p.name("HEAT_IN", 36, 20)
a, b = p.h("R8", 24, 23, words="below"); p.w((22, 20), (22, 23), a); p.w(b, (33, 23), (33, 21), u["5"]); p.name("HEAT_DEN", 36, 21)
p.w(u["6"], (42, 22), (42, 31)); a, b = p.v("R10", 42, 31); p.gnd(*b); a, b = p.h("R11", 31, 31, left="2", words="above"); p.w(b, (42, 31)); p.name("HEAT_SENSE", 35, 31); c, d = p.v("C14", 28, 31); p.gnd(*d); p.w(a, (26, 31)); p.out("HEATER_AMPS", 26, 31, "left")
p.gnd(*u["3"]); p.nc(*[u[i] for i in ("1", "2", "7", "8", "9", "13", "14")])
p.w(u["15"], (59, 20), (59, 14)); p.w((59, 14), (67, 14)); p.name("TOOL_24V", 60, 14); a, b = p.v("C15", 67, 14); p.gnd(*b)
p.w(u["11"], (96, 22)); p.w(u["10"], (57, 21), (57, 22)); p.w(u["12"], (57, 23), (57, 22)); p.name("HEATER_PLUS", 60, 22); p.arrow(82, 91, 20.7)
for r, x in (("C16", 70), ("R12", 77)): a, b = p.v(r, x, 22); p.gnd(*b)
j = p.part("J3", 98, 22, name=(1.2, 0, "left"), value=(1.2, 1, "left")); p.w((96, 22), j["1"]); q = p.part("Q1", 91, 34, name=(2.6, -.5, "left"), value=(2.6, .5, "left")); p.w(j["2"], (92, 23), q["5"]); p.gnd(*q["1"]); p.w(q["4"], (87, 34)); p.name("MAY_HEAT", 87, 34, "left")
a, b = p.h("R13", 101, 29); p.w((92, 29), a); p.name("HEATER_MINUS", 93, 29); c, d = p.v("R14", 108, 29); p.w(b, c); p.gnd(*d); c, d = p.v("C17", 114, 29); p.w((108, 29), c, (118, 29)); p.gnd(*d); p.out("HEATER_READ", 118, 29)
p.say("Reads 1.85 V with only U5 on, nothing with only Q1 on: so each\nis tried by itself, and the heater with them.", 101, 36)

p.block("What holds Q1 on: a beat from the processor, and a sensor under 320 °C", 5.5, 44, 159.5, 98, "Both work without the processor.")
p.out("ALIVE_BEAT", 14, 62, "left", "input"); a, b = p.h("C18", 17, 62); p.w((14, 62), a); t = p.part("D3", 31, 60, name=(0, -2.3, ""), value=(0, -1.4, "")); p.w(b, t["3"]); p.name("BEAT_PULSE", 22, 62); p.gnd(*t["1"], "left")
u = p.part("U6", 66, 62, name=(-3.3, -5, ""), value=(1.2, -5, "")); p.w(t["2"], u["3"]); p.name("ALIVE", 55, 60)
for r, x in (("C19", 40), ("R15", 46)): a, b = p.v(r, x, 60); p.gnd(*b)
p.w(u["7"], (82, 63), (82, 51), (53, 51), (53, 60)); p.w(u["8"], (72, 60), (72, 55)); p.up("+5V", 72, 55); a, b = p.v("C21", 76, 56); p.w((72, 56), a); p.gnd(*b); p.gnd(*u["4"])
p.w(u["2"], (57, 61), (57, 69), (42, 69)); a, b = p.v("R16", 42, 66); p.up("+5V", *a); a, b = p.v("R17", 42, 69); p.gnd(*b); p.name("ALIVE_LEAST", 47, 69)
a, b = p.h("R33", 28, 75); p.w((13, 75), a); p.w(b, (59, 75), (59, 63), u["5"]); p.name("SENSOR_READ", 47, 75); a, b = p.v("C36", 36, 75); p.gnd(*b); p.w((45, 75), (45, 78), (47, 78)); p.out("SENSOR_READ", 47, 78)
p.out("SENSOR", 13, 75, "left", "passive"); a, b = p.v("R32", 17, 72); p.up("+3V3", *a); a, b = p.v("R39", 23, 75); q = p.part("Q3", 22, 82, name=(2.6, -.5, "left"), value=(2.6, .5, "left")); p.w(b, q["3"]); p.name("LIKE_HOT", 23, 79.5); p.gnd(*q["2"])
p.out("LIMIT_TEST", 14, 82, "left", "input"); p.w((14, 82), q["1"]); a, b = p.v("R34", 16, 82); p.gnd(*b)
p.w(u["6"], (60, 64), (60, 86), (44, 86)); a, b = p.v("R18", 44, 83); p.up("+3V3", *a); a, b = p.v("R19", 44, 86); p.gnd(*b); a, b = p.v("C20", 50, 86); p.gnd(*b); p.name("TOO_HOT", 52, 86)
a, b = p.h("R21", 101, 62); p.w(u["1"], a); p.name("MAY_HEAT", 93, 62); c, d = p.v("R20", 89, 59); p.up("+5V", *c); c, d = p.v("R22", 109, 62); p.w(b, c); p.gnd(*d); c, d = p.v("C22", 115, 62); p.w((109, 62), c, (119, 62)); p.gnd(*d); p.out("MAY_READ", 119, 62)
p.say("The beat, 500 a second or more, keeps ALIVE over 0.9 V. A pin that stands still,\nhigh or low, does not: Q1 opens within 0.15 s. Too hot pulls ALIVE down as well.", 88, 71)
p.say("The sensor, 104NT-4-R025H42G: 100 kΩ at 25 °C, 83 Ω at 300. At 320 it has 63 Ω:\nas much against R32 as 287 Ω against 10 kΩ. A PT1000 reads as well, but then this\nlimit does not work.", 88, 76)
p.say("With LIMIT_TEST the firmware makes the sensor read a little over 320 °C:\nQ1 has to open.", 88, 82)
p.block("Names", 5.5, 99.5, 117, 111, "The names inside this page are carried to the first one, so that they are the same there and on the board.")
p.w((12, 106.5), (18, 106.5), kind="bus"); p.out("{HEATER}", 18, 106.5, shape="passive"); p.w((52, 106.5), (58, 106.5)); p.name("TOOL_24V", 52, 106.5); p.out("TOOL_24V", 58, 106.5, shape="passive")

# ==================================================================================== page 3
p = p3 = Page(old, "Hotend's board: supply, motor and fans", 3, BOX3)
p.block("24 V to 5 V, 1 A", 5.5, 5.5, 159.5, 40, "As on the T board. The diode holds a wrong connection back.")
a, k = p.h("D1", 20, 19, left="2"); p.w((16, 19), a); p.name("TOOL_24V", 16, 19, "left"); p.w(k, (27, 19)); supply(p, 19, "U2", (("C3", 34), ("C4", 42)), "R1", "C5", "L1", ("R2", "C6", "C7", "R3", "R4"), (("C8", 126), ("C9", 133.5)))
p.block("24 V", 5.5, 41, 50, 63, "Heater, motor and fans take it as it comes.")
p.w((9, 50), (35, 50)); p.name("TOOL_24V", 9, 50); p.flag(16, 50)
for r, x in (("C1", 20), ("C2", 28), ("D6", 35)): a, b = p.v(r, x, 50); p.gnd(*b)
p.say("With plus and minus changed over in the cable D6 holds the\nvolts near 1. So a new cable is first tried at 1 A.", 7, 57.5)

p.block("Extruder's motor", 51, 41, 159.5, 98, "The LGX Lite's motor: 0.45 to 0.65 A for good. 12 kΩ and the driver's lowest range make 0.69 A for good, 0.98 A at the peak.")
u = p.part("U7", 95, 66, name=(-3.3, -11, ""), value=(1.2, -11, ""))
for pin, net in (("31", "STEP"), ("32", "DIR")): p.w(u[pin], (88, u[pin][1])); p.out(net, 88, u[pin][1], "left", "input")
p.w(u["9"], (72, 60)); a, b = p.v("R25", 75, 57); p.up("+3V3", *a); p.out("MOTOR_OFF", 72, 60, "left", "input")
a, b = p.h("R23", 70, 69); p.w((68, 69), a); p.out("MOTOR_LINE", 68, 69, "left", "bidirectional"); p.w(b, (84, 69), (84, 61), u["12"]); p.name("MOTOR_WIRE", 78.8, 69); a, b = p.v("R24", 75, 66); p.up("+3V3", *a)
p.up("+3V3", *u["10"], "left"); a, b = p.v("R26", 76, 75); p.up("+3V3", *a); p.w(b, (86, 78), (86, 63), u["25"]); p.name("MOTOR_AWAKE", 80.4, 78)
for pin in ("28", "27", "26", "30", "2", "6", "7", "8"): p.w(u[pin], (88.5, u[pin][1]))
p.w((88.5, 64), (88.5, 76)); p.gnd(88.5, 76); p.nc(u["29"], u["11"], u["13"])
p.w((102, 61), (102, 50)); [p.w(u[i], (102, u[i][1])) for i in ("17", "20", "21", "24")]; p.w((102, 50), (130, 50)); p.name("TOOL_24V", 102.5, 50)
for r, x in (("C23", 111), ("C24", 118), ("C25", 125), ("C26", 130)): a, b = p.v(r, x, 50); p.gnd(*b)
a, b = p.v("C27", 105, 57, top="2"); p.w((102, 57), a); p.w(b, (105, 62), u["16"]); p.name("PUMP_TOP", 100.5, 62)
a, b = p.h("C28", 114, 61); p.w(u["15"], (112, 63), (112, 61), a); p.w(u["14"], (119, 64), (119, 61), b); p.name("PUMP_A", 107.5, 63); p.name("PUMP_B", 107.5, 64)
p.up("+3V3", *u["5"], "right"); a, b = p.v("C30", 133, 62); p.up("+3V3", *a); p.gnd(*b)
a, b = p.v("C29", 125, 66); p.w(u["3"], a); p.gnd(*b); p.name("CORE_1V8", 107.5, 66); a, b = p.v("R27", 115, 67); p.w(u["1"], a); p.gnd(*b); p.name("MOTOR_AMPS", 107.5, 67)
p.w(u["4"], u["33"]); p.gnd(*u["33"]); j = p.part("J2", 152, 84, name=(1.2, -.5, "left"), value=(-1, 3.2, "")); x = 106
for pin, net, cap, y, end, at in (("23", "COIL_A1", "C31", 74.5, "2", 145), ("22", "COIL_A2", "C32", 80, "1", 141), ("18", "COIL_B1", "C33", 85.5, "4", 141), ("19", "COIL_B2", "C34", 91, "3", 145)):
    x -= 1; p.w(u[pin], (x, u[pin][1]), (x, y), (at, y), (at, j[end][1]), j[end]); p.name(net, 108, y); a, b = p.v(cap, 118, y); p.gnd(*b)
p.say("The firmware leaves the driver's two\nhigher ranges of current alone.", 54, 90)

p.block("Two fans and two sensors, in one plug", 5.5, 64, 50, 111, "So they cannot be changed over. Each fan's fuse heals itself.")
j = p.part("J4", 9, 84, mirror="y", name=(0, -6.4, ""), value=(0, -5.5, "")); p.gnd(*j["5"], "right"); p.w(j["6"], (12, 85)); p.name("FILAMENT", 12, 85); p.w((8, 104), (15, 104)); p.name("FILAMENT", 8, 104); p.out("FILAMENT", 15, 104, shape="passive"); p.w(j["7"], (12, 86)); p.name("FILAMENT_5V", 12, 86); a, b = p.v("D7", 45, 81, top="2"); p.up("+5V", *a); p.w(b, (45, 86), (44, 86)); p.name("FILAMENT_5V", 44, 86, "left"); p.gnd(*j["9"]); p.gnd(*j["MP"])
a, b = p.v("F1", 20, 71); p.w((20, 70), a); p.name("TOOL_24V", 20, 70); p.w(j["1"], (13, 80), (13, 74), b); p.name("FAN1_PLUS", 13.5, 74); p.w(j["2"], (15, 81), (15, 77), (33, 77)); p.name("FAN1_MINUS", 16, 77)
a, b = p.v("D4", 24, 77, top="2"); p.gnd(*b); a, b = p.v("R28", 30, 77); p.gnd(*b); a, b = p.h("R29", 34, 77, words="above"); p.w((33, 77), a); c, d = p.v("C35", 39, 77); p.w(b, c, (41, 77)); p.gnd(*d); p.out("FAN1_AMPS", 41, 77)
a, b = p.v("F2", 34, 86); p.w((34, 85), a); p.name("TOOL_24V", 34, 85); p.w(j["3"], (21, 82), (21, 89), b); p.name("FAN2_PLUS", 22, 89); k, a = p.v("D5", 34, 90); p.w(b, k); q = p.part("Q2", 33, 97, name=(2.6, -.5, "left"), value=(2.6, .5, "left")); p.w(a, q["3"]); p.gnd(*q["2"]); p.w(j["4"], (19, 83), (19, 94), (34, 94)); p.name("FAN2_MINUS", 22, 94)
a, b = p.h("R30", 24, 97); p.w(b, q["1"]); p.name("FAN_GATE", 27.2, 97); p.out("FAN_ON", 19.5, 97, "left", "input"); p.w((19.5, 97), a); a, b = p.v("R31", 21, 97); p.gnd(*b)
p.w(j["8"], (13, 87), (13, 103), (15, 103)); p.out("SENSOR", 15, 103, shape="passive")
p.say("The heatsink's fan always runs; its amps show whether it\ndoes, and their ripple whether it turns. D4 takes the amps\nwhen the fan's wires touch, so that the 2.2 Ω live.\nPins 5 to 7: the extruder's filament switch; D7 keeps a fan's\n24 V on its wire from the board.", 7, 106)
p.block("Names", 51, 99.5, 117, 111, "The names inside this page are carried to the first one, so that\nthey are the same there and on the board.")
p.w((56, 107), (62, 107), kind="bus"); p.out("{MOTOR}", 62, 107, shape="passive"); p.w((85, 107), (91, 107)); p.name("TOOL_24V", 85, 107); p.out("TOOL_24V", 91, 107, shape="passive")
finish(old, to, ((p1, "hotend-board.kicad_sch"), (p2, "heater.kicad_sch"), (p3, "motor.kicad_sch")), INNER)
