"""The T board's schematic on two pages. tboard_pages.py KEPT.kicad_sch FOLDER: draws it anew from the kept one into FOLDER."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from wired import Kept, Page
from circuits import probe
src, to = Path(sys.argv[1]), Path(sys.argv[2])
old = Kept(*[f for f in (src, src.with_name("power.kicad_sch")) if f.exists()])
BOX = "7a0f5a1e-3c0b-4d53-9d0e-2f6b1c9a4e01"
INNER = ["TRUNK_IN", "AMPS_RAW", "FUSED", "VSUP", "RON", "BST", "SW", "RAMP", "FB"]

# ==================================================================================== page 1
p = Page(old, "T board", 1)
p.block("Processor", 5.5, 5.5, 57, 46, "In low sockets. First firmware by USB before it goes in, later ones over CAN C.")
u = p.part("U1", 37, 24, name=(-3.4, -9, ""), value=(1.2, -9, ""))
p.up("+5V", 12, 17); a, k = p.h("D3", 14, 17, left="2"); p.w((12, 17), a); p.w(k, u["L1"]); p.flag(20, 17); p.name("5V_MOD", 23, 17)
p.w(u["L2"], (29, 18)); p.gnd(29, 18, "left"); p.w(u["L3"], (29, 19)); p.up("+3V3", 29, 19, "left")
for pin, net in (("L4", "CS"), ("L5", "MISO"), ("L6", "MOSI"), ("L7", "SCK"), ("L8", "BEAT"), ("B5", "MOTION_READY")): x, y = u[pin]; p.w((x, y), (x - 2, y)); p.name(net, x - 2, y, "left")
p.w(u["L9"], (22, 25)); p.part("TP1", 22, 25, 90, name=(-1.9, -.5, "right"), value=(-1.9, .5, "right")); p.name("SERIAL_TX", 23.5, 25)
p.nc(u["B4"])
for i, net in enumerate(("SDA", "SCL", "CAN_TX", "CAN_RX", "CAN_SILENT", "LIGHT_DATA", "LIGHT_CLK", "FAN_ON", "TRIGGER")): x, y = u[f"R{i + 1}"]; p.w((x, y), (x + 2, y)); p.name(net, x + 2, y)
p.say("USB on the bench runs the module alone: the diode\nkeeps its 5 V from the rest of the board.", 7, 36.5)
p.say("An ESP32-S3-Zero or -C6-Zero fits too: every pin\nnamed here but GP9 is one of theirs as well.", 7, 40)
probe(p, 51, 41, "J12", "P1", "P2")

p.block("CAN C", 58, 5.5, 111, 46, "In at one plug, on from the other: straight through, also when this board is dead. No 120 Ω here.")
u = p.part("U3", 82, 24, name=(-3.3, -4, ""), value=(1.2, -4, ""))
for pin, net in (("1", "CAN_TX"), ("4", "CAN_RX")): x, y = u[pin]; p.w((x, y), (x - 2, y)); p.name(net, x - 2, y, "left")
a, b = p.v("R9", 68, 19); p.up("+3V3", *a); p.w(b, (68, 24), u["8"]); p.w((68, 24), (66, 24)); p.name("CAN_SILENT", 66, 24, "left")
p.say("Silent until the\nfirmware pulls it low.", 61, 26)
p.w(u["2"], (76, 26), (76, 27)); p.gnd(76, 27)
p.w(u["5"], (89, 22), (89, 14)); p.up("+3V3", 89, 14); a, b = p.v("C12", 92, 15); p.w((89, 15), a); p.gnd(*b)
p.w(u["3"], (98, 23), (98, 14)); p.up("+5V", 98, 14); a, b = p.v("C13", 101, 15); p.w((98, 15), a); p.gnd(*b)
j = p.part("J1", 106, 27, name=(1.2, -4.2, "left"), value=(4, -3.2, "right")); n = p.part("J2", 106, 38, name=(1.2, -3.2, "left"), value=(4, -2.2, "right"))
p.w(u["7"], j["1"]); p.w(u["6"], j["2"]); p.w((96, 25), (96, 37), n["1"]); p.w((94, 26), (94, 38), n["2"]); p.name("CANH", 88.5, 25); p.name("CANL", 88.5, 26)
p.w(j["4"], (103, 28)); p.name("WHICH", 103, 28, "left"); p.w(j["5"], (103, 29), (103, 30)); p.gnd(103, 30); p.gnd(*j["MP"]); p.gnd(*n["MP"]); p.nc(j["3"], n["3"])

p.block("Motion sensor", 112, 5.5, 159.5, 46, "Beside a mounting screw, its axes along the board's edges. Samples on the beat.")
u = p.part("U6", 134, 26, name=(-3.3, -6, ""), value=(1.2, -6, ""))
for pin, net in (("12", "CS"), ("13", "SCK"), ("14", "MOSI"), ("1", "MISO"), ("4", "MOTION_READY")): x, y = u[pin]; p.w((x, y), (x - 2, y)); p.name(net, x - 2, y, "left")
a, b = p.h("R20", 117.5, 27, words="above"); p.w(b, u["9"]); p.name("BEAT_IN", 121.5, 27); p.w(a, (116.5, 27)); p.name("BEAT", 116.5, 27, "left")
p.w(u["5"], (140, 23), (140, 22)); p.w(u["8"], (140, 22), (140, 15)); p.up("+3V3", 140, 15)
for r, x in (("C20", 144), ("C21", 149)): a, b = p.v(r, x, 16); p.w((140, 16), a); p.gnd(*b)
p.nc(u["10"], u["11"])
for pin in "2367": p.w(u[pin], (140, u[pin][1]))
p.w((140, 26), (140, 30)); p.gnd(140, 30)

p.block("Measuring, and the fan", 5.5, 47, 86, 111, "100 kΩ both ways, so that a wire that touches 48 V burns nothing. The sensors are NTCs of 100 kΩ.")
j = p.part("J4", 11, 70, mirror="y", name=(-1.4, -4.4, "left"), value=(-3.8, -3.4, "left"))
u = p.part("U7", 60, 70, name=(-3.3, -6, ""), value=(1.2, -6, ""))
for pin in "24": p.w(j[pin], (14, j[pin][1])); p.gnd(14, j[pin][1], "right")
p.gnd(*j["MP"])
for y, up, on, cap, net, pin in ((59, "R10", "R11", "C14", "WARMTH1", "2"), (70, "R12", "R13", "C15", "WARMTH2", "3"), (81, "R14", "R15", "C16", "JOINT", "4")):
    a, b = p.v(up, 25, y - 3); p.up("+3V3", *a); c, d = p.h(on, 29, y); p.w(b, c); e, g = p.v(cap, 35, y); p.w(d, e); p.gnd(*g); p.name(net, 37.5, y)
    p.w(e, (45, y), (45, u[pin][1]), u[pin])
p.w(j["1"], (21, 68), (21, 59), (25, 59)); p.name("NTC1", 21.8, 59); p.w(j["3"], (25, 70)); p.name("NTC2", 21.8, 70); p.w((23, 81), (25, 81)); p.name("WHICH", 23, 81, "left")
p.say("The resistor in the CAN plug says which joint:\n22 kΩ at J1, 68 at J2, 220 at J3.", 41, 82.5)
for pin, net in (("15", "VOLTS"), ("16", "AMPS")): x, y = u[pin]; p.w((x, y), (x - 2, y)); p.name(net, x - 2, y, "left")
p.w(u["1"], (54, 68)); p.gnd(54, 68, "left"); p.w(u["5"], (54, 72), (54, 74)); p.w(u["6"], (54, 73)); p.gnd(54, 74)
p.w(u["7"], (66, 66), (66, 57)); p.w(u["10"], (66, 67), (66, 66)); p.up("+3V3", 66, 57)
for r, x in (("C17", 69), ("C18", 74)): a, b = p.v(r, x, 58); p.w((66, 58), a); p.gnd(*b)
a, b = p.h("C19", 71, 68, words="above"); p.w(u["8"], a); p.gnd(*b, "right"); p.name("DECAP", 66.5, 68)
for r, x, pin, net in (("R16", 78, "14", "SDA"), ("R17", 82, "13", "SCL")): a, b = p.v(r, x, 65); p.up("+3V3", *a); p.w(u[pin], (x, u[pin][1]), b); p.name(net, 66.5, u[pin][1])
p.nc(u["11"], u["12"]); p.w(u["9"], (66, 73), (66, 75)); p.w(u["17"], (66, 74)); p.gnd(66, 75)
a, b = p.v("F3", 40, 89); p.up("+5V", *a); p.w(j["5"], (18, 72), (18, 93), (40, 93)); p.w(b, (40, 93)); c, d = p.v("D2", 40, 94); p.w((40, 93), c)
q = p.part("Q1", 39, 101, name=(2.6, -.5, "left"), value=(2.6, .5, "left")); p.w(j["6"], (16, 73), (16, 98), (40, 98)); p.w(d, q["3"]); p.w(q["2"], (40, 104)); p.gnd(40, 104)
p.name("FAN_PLUS", 20, 93); p.name("FAN_MINUS", 20, 98)
a, b = p.h("R18", 28.5, 101); p.w(b, q["1"]); p.name("FAN_GATE", 32, 101); p.w((23.5, 101), a); p.name("FAN_ON", 23.5, 101, "left"); c, d = p.v("R19", 25.5, 101); p.gnd(*d)

p.block("Lights", 87, 47, 159.5, 78, "For SK9822 and the like: 5 V, zero, clock, data.")
u = p.part("U8", 115, 66, name=(1.2, 4.7, "left"), value=(1.2, 5.6, "left")); j = p.part("J3", 151, 64, name=(1.2, -.5, "left"), value=(1.2, .5, "left"))
p.w(u["1"], (114, 57), (109, 57)); a, b = p.v("C23", 109, 57); p.gnd(*b); p.up("+3V3", 111.5, 57)
p.w(u["8"], (116, 57), (121, 57)); a, b = p.v("C22", 121, 57); p.gnd(*b); p.up("+5V", 118.5, 57)
p.w(u["5"], (110, 69)); p.up("+3V3", 110, 69, "left"); p.gnd(*u["4"])
for pin, net in (("2", "LIGHT_CLK"), ("3", "LIGHT_DATA")): x, y = u[pin]; p.w((x, y), (x - 2, y)); p.name(net, x - 2, y, "left")
a, b = p.h("R21", 126, 65, words="above"); p.w(u["7"], a); p.w(b, j["3"]); p.name("CLK_5V", 120.5, 65); p.name("LIGHT_CLK_OUT", 131, 65)
a, b = p.h("R22", 126, 67, words="below"); p.w(u["6"], a); p.w(b, (143, 67), (143, 66), j["4"]); p.name("DATA_5V", 120.5, 67); p.name("LIGHT_DATA_OUT", 131, 67)
a, b = p.v("F2", 138, 57); p.up("+5V", *a); p.w(b, (138, 63), j["1"]); p.name("LIGHT_5V", 139, 63); p.w(j["2"], (148, 64)); p.gnd(148, 64, "left"); p.gnd(*j["MP"])

p.block("Camera's trigger", 87, 79, 159.5, 98.5, "It rests pulled down and lets go for 0.1 ms or more.")
u = p.part("U4", 115, 90, name=(-4.4, -2.4, "right"), value=(-3.9, -2.4, "left")); u = u
p.w((101, 89), (103, 89)); p.name("TRIGGER", 101, 89, "left"); a, b = p.h("R23", 103, 89); p.w(b, u["1"]); p.name("TRIG_LED", 107, 89); p.w(u["2"], (111, 91), (111, 92)); p.gnd(111, 92)
j = p.part("J5", 137, 89, name=(1.2, 0, "left"), value=(1.2, 1, "left")); p.w(u["4"], j["1"]); p.w(u["3"], (129, 91), (129, 90), j["2"]); p.nc(j["MP"]); p.name("CAMERA_TRIGGER", 119, 89); p.name("CAMERA_ZERO", 119, 91)
p.line((115, 84.5), (115, 88)); p.line((115, 92), (115, 97)); p.say("the arm's side", 106, 95.3); p.say("the camera's and the computer's side", 116, 95.3)

p.block("48 V, 5 V, volts and amps", 87, 99.5, 117, 111, "")
ends = p.sheet_box("Power", "power.kicad_sch", 89, 104.5, 14, 4, (("VOLTS", 1, "output"), ("AMPS", 2, "output"), ("{POWER}", 3, "passive")), BOX)
for (x, y), net in zip(ends, ("VOLTS", "AMPS", "{POWER}")): p.w((x, y), (x + 2, y), kind="bus" if "{" in net else "wire"); p.name(net, x + 2, y)

# ==================================================================================== page 2
q2 = p; p = Page(old, "T board: power", 2, BOX)
p.block("48 V: in, on, and to the joint", 5.5, 5.5, 98, 47, "Ring lugs under M3 x 6. The amps are measured between 'in' and the other two.")
lug = lambda ref, y: p.part(ref, 14, y, mirror="y", name=(0, -1.1, ""), value=(-.9, 0, "right"))["1"]
u = p.part("U5", 56, 26, name=(-3.3, -4, ""), value=(1.4, -4, ""))
on, joint, came = lug("J7", 20), lug("J8", 24), lug("J6", 28)
p.w(joint, u["1"]); p.w(on, (24, 20), (24, 24)); p.w(u["2"], (50, 25), (50, 24)); p.w(came, u["4"]); p.w(u["3"], (50, 27), (50, 28)); p.name("TRUNK_IN", 28, 28)
p.up("+48V", 32, 24); p.flag(40, 24)
p.arrow(24, 44, 30); p.say("in, and through the sensor", 25, 30.8); p.arrow(46, 28, 20); p.say("on to the next board, and to the joint", 29, 17.8)
p.w(u["8"], (63, 24), (63, 14)); p.up("+3V3", 63, 14); a, b = p.v("C7", 67, 15); p.w((63, 15), a); p.gnd(*b)
a, b = p.h("R1", 69, 26); p.w(u["7"], a); p.name("AMPS_RAW", 62, 26); c, d = p.v("C6", 76, 26); p.w(b, c, (84, 26)); p.gnd(*d); p.out("AMPS", 84, 26); p.nc(u["6"]); p.w(u["5"], (63, 28), (63, 29)); p.gnd(63, 29)
p.say("Reads downwards: 66 mV less than half the\nsupply for each amp that goes on.", 62, 34)
minus = [lug(r, y) for r, y in (("J9", 35), ("J10", 39), ("J11", 43))]
for m in minus: p.w(m, (24, m[1]))
p.w((24, 35), (24, 43), (24, 44)); p.gnd(24, 44); p.w((24, 39), (30, 39)); p.flag(30, 39)

p.block("Volts", 99, 5.5, 159.5, 47, "48 V reads as 1.92 V.")
a, b = p.v("R2", 114, 15); p.up("+48V", *a); c, d = p.v("R3", 114, 20); p.w(b, c); e, g = p.v("R4", 114, 27); p.w(d, e); p.gnd(*g)
c, d = p.v("C8", 121, 27); p.gnd(*d); p.w((114, 25), (128, 25)); p.w((121, 25), c); p.out("VOLTS", 128, 25)

p.block("48 V to 5 V, 1 A", 5.5, 48, 159.5, 84, "Stands 100 V. The diode holds a wrong connection back (line.py).")
u = p.part("U2", 68, 64, name=(-3.3, -5, ""), value=(1, -5, ""))
p.up("+48V", 11, 61); a, b = p.h("F1", 13, 61); p.w((11, 61), a); c, k = p.h("D1", 21, 61, left="2"); p.w(b, c); p.name("FUSED", 17, 61); p.w(k, u["2"]); p.flag(27, 61); p.name("VSUP", 54, 61)
for r, x in (("C1", 31), ("C2", 38.5), ("C3", 46)): p.w((x, 61), (x, 62)); a, b = p.v(r, x, 62); p.gnd(*b)
p.w(u["3"], (61, 63), (61, 61)); a, b = p.v("R5", 57, 67); p.w(u["4"], (57, 66), a); p.gnd(*b); p.name("RON", 58.5, 66)
p.w(u["1"], (67, 70), (69, 70), u["9"]); p.gnd(68, 70)
a, b = p.h("C9", 80, 57); p.w(u["7"], (77, 61), (77, 57), a); p.name("BST", 74, 61); p.w(b, (86, 57), (86, 63))
a, b = p.h("L1", 95, 63); p.w(u["8"], a); p.name("SW", 78, 63); p.w(b, (146, 63), (146, 62)); p.flag(141, 63); p.up("+5V", 146, 62)
a, b = p.h("R6", 93, 67); p.w((90, 63), (90, 67), a); c, d = p.h("C10", 104, 67, left="2"); p.w(b, c); p.name("RAMP", 97, 67); p.w(d, (110, 67), (110, 63))
a, b = p.v("C11", 100, 68); p.w((100, 67), a); p.w(u["5"], (77, 65), (77, 73), (118, 73)); p.w(b, (100, 73)); p.name("FB", 78, 73)
a, b = p.v("R7", 118, 66); p.w((118, 63), a); p.w(b, (118, 73)); a, b = p.v("R8", 118, 74); p.w((118, 73), a); p.gnd(*b); p.nc(u["6"])
for r, x in (("C4", 126), ("C5", 133.5)): p.w((x, 63), (x, 64)); a, b = p.v(r, x, 64); p.gnd(*b)
p.say("R6, C10 and C11 give the converter the ripple it looks for at FB,\nas the capacitors behind the coil leave hardly any.", 78, 76)

p.block("Screws", 5.5, 85, 58, 111, "The board's zero does not touch them: earth is joined once,\nin the power box.")
for r, x in (("H1", 20), ("H2", 36)): p.part(r, x, 100, name=(1.4, -.5, "left"), value=(1.4, .5, "left"))
p.block("Names", 59, 85, 117, 111, "The names inside this page are carried to the first one, so that\nthey are the same on both and on the board.")
p.w((78, 100), (90, 100), kind="bus"); p.out("{POWER}", 90, 100, shape="passive")

bad = 0
for page, file in ((q2, to / "t-board.kicad_sch"), (p, to / "power.kicad_sch")):
    odd = page.odd(); bad += len(odd); page.save(file); print(f"page {page.number}: {len(page.put_)} parts; hard to read: {len(odd)}"); print("".join(f"   {o}\n" for o in odd), end="")
left = set(old.parts) - set(q2.put_) - set(p.put_); twice = [r for r in q2.put_ + p.put_ if (q2.put_ + p.put_).count(r) > 1]
print("not drawn:", sorted(left) or "none", "| twice:", twice or "none")
f = to / "t-board.kicad_pro"; raw = f.read_bytes(); j = json.loads(raw); j["schematic"]["bus_aliases"] = {"POWER": INNER}; new = (json.dumps(j, indent=2, ensure_ascii=False) + "\n").encode()
f.write_bytes(new.replace(b"\n", b"\r\n") if b"\r\n" in raw else new)
