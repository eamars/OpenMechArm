"""The clamp's schematic on one page. clamp_pages.py KEPT.kicad_sch FOLDER: draws it anew from the kept one into FOLDER."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from wired import Kept, Page
src, to = Path(sys.argv[1]), Path(sys.argv[2])
old = Kept(src)
p = Page(old, "Clamp", 1, date="2026-12-29")
own = lambda x, y, side="right": p.name("OWN_12V", x, y, side)


def hole(ref, x, y, down):
    """A hole for a meter's tip above a wire."""
    p.w(p.part(ref, x, y, name=(.8, -1.9, "left"), value=(.8, -1, "left"))["1"], (x, down))


p.block("The line, the fuse, the resistor", 5.5, 5.5, 84, 44, "What the joints send back when they brake is burnt in 6.8 Ω, which stand beside this board on the metal.")
j = p.part("J1", 12, 20, mirror="y", name=(0, -2, ""), value=(0, -1.1, "")); p.w(j["1"], (30, 20)); p.up("+48V", 18, 20); p.flag(22, 20); hole("TP1", 26, 18, 20)
a, b = p.h("F1", 30, 20); p.w(a, (30, 20)); j = p.part("J3", 76, 20, name=(0, -2, ""), value=(0, -1.1, "")); p.w(b, j["1"]); p.name("FUSED", 44, 20); hole("TP5", 38, 18, 20)
a, b = p.v("D1", 60, 20); p.w(b, (60, 27)); j = p.part("J4", 76, 27, name=(0, 1.1, ""), value=(0, 2, "")); q = p.part("Q1", 49, 31, name=(2.2, -.5, "left"), value=(2.2, .5, "left"))
p.w(q["2"], (50, 27), j["1"]); p.name("SWITCHED", 64, 27); p.w(q["3"], (50, 34)); p.gnd(50, 34); p.w(q["1"], (43, 31)); p.name("GATE", 43, 31, "left")
p.say("Takes over the current\nof the resistor and its\nwires as Q1 opens.", 66, 21.2)
j = p.part("J2", 12, 31, mirror="y", name=(0, -2, ""), value=(0, -1.1, "")); p.w(j["1"], (26, 31)); p.gnd(18, 31); p.flag(22, 31); hole("TP2", 26, 29, 31)
p.say("If Q1 sticks shut, 7 A flow: F1 opens within 3.8 s,\nand the resistor stands that power for 4.2.", 8, 39)

p.block("Its own 12 V, and 2.5 V to compare with", 85, 5.5, 159.5, 44, "")
p.up("+48V", 91, 13); a, k = p.h("D2", 92, 13, left="2"); p.w((91, 13), a); p.w(k, (106, 13))
for r, x, y in (("R1", 100, 13), ("R2", 106, 13), ("R3", 100, 18), ("R4", 106, 18)): p.v(r, x, y)
p.w((100, 16), (100, 18)); p.w((106, 16), (106, 18)); p.w((100, 17), (106, 17)); p.name("FEED_MID", 101, 17); p.name("FEED", 96, 13)
p.w((100, 21), (100, 25)); p.w((106, 21), (106, 25)); p.w((100, 25), (142, 25)); own(107, 25); p.flag(113.5, 25)
for r, x in (("D3", 118.5), ("D4", 124), ("C3", 129.5)): a, b = p.v(r, x, 25); p.gnd(*b)
hole("TP3", 134, 23, 25); a, b = p.v("R12", 142, 25); p.w(b, (142, 31)); u = p.part("U2", 142, 32.5, 90, name=(1.2, -.5, "left"), value=(1.2, .5, "left")); p.w((142, 31), u["1"]); p.gnd(*u["2"])
p.w((142, 30), (150, 30)); hole("TP4", 150, 28, 30); p.name("REF", 144, 30)
p.say("Two Zener diodes: with one alone, its breaking\nopen would not show in the trial. Not more than\n100 nF: with more, the trial would pass on what\nis stored and miss a dead supply.", 87, 33)

p.block("On above 56.5 V, off below 54.6", 5.5, 45, 110, 100, "No program is in it. Without its 12 V it is off.")
a, b = p.v("R5", 14, 55); p.up("+48V", *a); a, b = p.v("R6", 14, 60); p.w((14, 58), a); p.name("DIVIDER", 14, 59); p.w(b, (14, 67)); a, b = p.v("R7", 14, 67); p.gnd(*b); a, b = p.v("C1", 22, 67); p.gnd(*b)
u = p.part("U1", 62, 68, name=(-3.3, -5, ""), value=(1.2, -5, "")); p.w((14, 67), u["2"]); p.name("SENSE", 30, 67)
a, b = p.h("R8", 36, 63); p.w((34, 63), a); p.name("REF", 34, 63, "left"); p.w(b, (50, 63), (50, 66), u["3"]); p.name("TRIP", 41, 63); a, b = p.h("R9", 57, 59); p.w((50, 63), (50, 59), a); p.w(b, (74, 59), (74, 68)); p.w(u["1"], (84, 68)); p.name("OVER", 79.5, 68)
p.w(u["8"], (69, 66), (69, 63)); own(69, 63); p.gnd(*u["4"]); p.nc(u["7"]); p.w(u["5"], (55, 69)); p.gnd(55, 69, "left"); p.w(u["6"], (53, 70)); p.name("REF", 53, 70, "left")
a, b = p.v("R10", 78, 62); p.w(b, (78, 68)); p.w(a, (78, 61)); own(78, 61)
a, b = p.h("R11", 84, 68); q = p.part("Q2", 95, 68, mirror="x", name=(2, -.5, "left"), value=(2, .5, "left")); p.w(b, q["1"]); p.name("BASE", 87.2, 68); a, b = p.v("R13", 91, 64); p.w(b, (91, 68)); p.w(a, (91, 62), (96, 62), q["2"]); own(91, 62)
p.w(q["3"], (96, 76)); a, b = p.h("R14", 85, 76); p.w(b, (96, 76)); p.name("DRIVE", 90, 76); p.w(a, (76, 76)); p.name("GATE", 76, 76, "left"); a, b = p.v("R15", 80, 76); p.gnd(*b)
p.say("R8 and R9 make the 2 V between on and off.\nThe second comparator in U1 is not used.", 8, 90)

p.block("The trial", 111, 45, 159.5, 87, "The control board's watch joins pins 11 and 12.\nC2 makes one push of it, however long they are joined.")
j = p.part("J5", 154, 66, name=(-.8, -7.7, "right"), value=(-.2, -7.7, "left")); p.nc(*[j[str(i)] for i in range(1, 11)]); p.gnd(*j["MP"])
own(127, 71, "left"); a, b = p.h("R16", 130, 71); p.w((127, 71), a); p.w(b, j["11"]); p.name("TRIAL_OUT", 138, 71)
p.w(j["12"], (148, 72), (148, 77), (133, 77)); p.name("TRIAL_IN", 136, 77); a, b = p.h("R17", 130, 77); a2, b2 = p.h("C2", 121, 77); p.w(b2, a); p.name("PUSH", 125.5, 77); p.w((119, 77), a2); p.name("SENSE", 119, 77, "left"); a, b = p.v("R18", 142, 77); p.gnd(*b)

p.block("Screws", 111, 88, 159.5, 100, "")
p.part("H1", 125, 95); p.part("H2", 140, 95)

print("page 1:", len(p.put_), "parts; hard to read:", len(p.odd())); [print("  ", x) for x in p.odd()]
gone = sorted(set(old.parts) - set(p.put_)); print("not drawn:", ", ".join(gone) or "none")
p.save(to / "clamp.kicad_sch")
