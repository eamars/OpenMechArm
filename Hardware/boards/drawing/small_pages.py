"""The schematics of the boards with one page: converter-board, contact-block, pad-board, gripper-board, light-piece. small_pages.py KEPT.kicad_sch FOLDER"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from wired import Kept, Page
from circuits import can, finish, motion, processor, stub, supply
src, to = Path(sys.argv[1]), Path(sys.argv[2]); old = Kept(src)
def lug(p, ref, x, y, left): return p.part(ref, x, y, mirror="y" if left else None, name=(0, -1.1, ""), value=(-.9, 0, "right") if left else (.9, 0, "left"))["1"]

def converter_board():
    p = Page(old, "Converter's board", 1)
    p.block("48 V to 24 V, 300 W", 5.5, 5.5, 159.5, 43, "XP Power QSB30048S24, screwed to the forearm; this board is soldered onto its nine pins. Its case is the forearm's metal, which is earth. Its maker asks for 220 µF or more before it.")
    plus, minus = lug(p, "J1", 16, 18, True), lug(p, "J2", 16, 27, True); p.w(plus, (75, 18)); p.w(minus, (75, 27)); p.name("CONV_48V", 19, 18); p.name("CONV_MINUS", 19, 27); p.arrow(18, 27, 16)
    for r, x in (("D1", 27), ("C1", 33), ("C2", 39.5), ("C3", 46), ("C4", 52.5), ("C5", 59), ("C6", 65.5)): a, b = p.v(r, x, 21); p.w((x, 18), a); p.w(b, (x, 27))
    u = p.part("U1", 86, 22, name=(-3.2, -5, ""), value=(1, -5, "")); p.w(u["1"], (79, 20), (79, 18), (75, 18)); p.w(u["4"], (79, 23), (79, 27), (75, 27)); p.w(u["2"], (80, 21), (80, 32), (77, 32)); p.name("RUNS", 77, 32, "left")
    a, b = p.v("C7", 73, 23); p.w(u["3"], (73, 22), a); p.w(b, (73, 27)); p.name("CASE", 74.5, 22)
    p.w(u["9"], (92, 20), (92, 18)); p.w(u["8"], (92, 21), (92, 20)); p.w((92, 18), (134, 18)); p.w(u["6"], (92, 23), (92, 27)); p.w(u["5"], (92, 24)); p.w((92, 27), (134, 27)); p.nc(u["7"]); p.name("V24", 94, 18); p.arrow(124, 133, 16)
    for r, x in (("C9", 98), ("C10", 105), ("C11", 112), ("C12", 119), ("C13", 126)): a, b = p.v(r, x, 21); p.w((x, 18), a); p.w(b, (x, 27))
    for r, y, rail in (("J3", 15, 18), ("J4", 18, 18), ("J5", 27, 27), ("J6", 30, 27)): p.w((134, rail), (134, y), lug(p, r, 139, y, False))
    a, b = p.h("C8", 84, 37); p.w((73, 27), (73, 37), a); p.w(b, (92, 37), (92, 27)); p.gnd(110, 27); p.flag(130, 27); p.flag(71, 18); p.flag(70, 27); p.say("C7 and C8 keep the converter's switching\nin a small circle, out of the arm.", 95, 36)
    p.say("From the forearm board, which has the fuse\nand the guard against wrong connection.", 8, 30); p.say("One cable, with the six-pin plug of the\nforearm board at its end.", 134, 33)
    p.block("It runs only while the forearm board says so", 5.5, 44, 100, 75, "Held off by itself: also when the wire breaks, or the forearm board has no supply. The wire may touch 48 V.")
    j = lug(p, "J7", 16, 60, True); a, b = p.h("R1", 26, 60); p.w(j, a); p.name("CONV_RUN", 19, 60); q = p.part("Q1", 48, 60, name=(2.6, .5, "left"), value=(2.6, 1.5, "left")); p.w(b, q["1"]); p.name("RUN_GATE", 40.8, 60)
    for r, x in (("R2", 33), ("D2", 38)): a, b = p.v(r, x, 60); p.w(b, (x, 66))
    a, b = p.v("R3", 57, 51); p.w((57, 50), a); p.w((57, 50), (55, 50)); p.name("CONV_48V", 55, 50, "left"); p.w(b, (57, 57)); t = p.part("Q2", 74, 57, name=(2.6, .5, "left"), value=(2.6, 1.5, "left")); p.w(q["3"], (49, 57), t["1"]); p.name("HOLD", 50, 57)
    k, a = p.v("D3", 64, 57); p.w(a, (64, 66)); p.w(t["3"], (75, 53), (78, 53)); p.name("RUNS", 78, 53); p.w(q["2"], (49, 66)); p.w(t["2"], (75, 66)); p.w((33, 66), (75, 66)); p.name("CONV_MINUS", 52, 66)
    return p

def contact_block():
    p = Page(old, "Contact block, on the arm's flange", 1, paper="A4")
    p.block("Wires from the forearm board, and spring pins to the tool", 5.5, 5.5, 111.5, 65, "Wires soldered on from below, a cable tie takes the pull. Earth is the longest pin and touches first, \"tool present\" the shortest.")
    row = lambda j, q, y: p.w(lug(p, j, 33, y, True), lug(p, q, 71, y, False))
    row("J1", "P1", 13); row("J2", "P2", 16); p.w((44, 13), (44, 16)); p.name("TOOL_24V", 37, 13); row("J3", "P3", 20); row("J4", "P4", 23); p.w((44, 20), (44, 23)); p.gnd(44, 23); p.flag(54, 23)
    row("J5", "P5", 29); p.name("EARTH", 37, 29); [p.part(h, x, 28, name=(1.2, -.4, "left"), value=(1.2, .4, "left")) for h, x in (("H1", 44), ("H2", 56))]
    row("J6", "P6", 34); row("J7", "P7", 41); p.name("CAN_H", 37, 34); p.name("CAN_L", 37, 41); a, b = p.v("F1", 48, 34); c, d = p.v("R1", 48, 38); p.w(b, c)
    row("J8", "P8", 45); p.name("CAN_ZERO", 37, 45); row("J10", "P9", 48.5); p.name("FREE_1", 37, 48.5); row("J11", "P10", 52); p.name("FREE_2", 37, 52)
    a, b = p.h("R2", 50, 56); p.w(lug(p, "J9", 33, 56, True), a); p.w(b, lug(p, "P11", 71, 56, False)); p.name("PRESENT", 37, 56); p.name("LOCKED", 60, 56)
    p.w((44, 56), (44, 61), lug(p, "J12", 47, 61, False)); p.w((59, 56), (59, 61)); q = p.part("J13", 61, 61, name=(0, -1.1, ""), value=(.9, 0, "left"))["1"]; p.w((59, 61), q)
    for y, t in ((13, "No 24 V on the small pins."), (27.6, "Earth goes on into the\nflange by the two ears."), (35, "The line ends here, on the arm's\nside, so that no tool needs 120 Ω.\nThe fuse opens for sure from 31 V up."),
                 (55, "The lock ring's switch goes between C\nand NO, NO is its middle leg. Closed only\nby the ring fully shut. Open, it leaves\n100 kΩ in the line: the forearm board\nthen allows no 24 V.")): p.say(t, 87, y)
    return p

def pad_board():
    p = Page(old, "Pad board, on the back of a tool", 1)
    p.block("Pads for the spring pins, and wires into the tool", 5.5, 5.5, 110, 78, "Bare gold, in the same places as the pins of the contact block. Wires soldered on before the board is glued in; a tool uses what it needs.")
    def row(q, j, y): a = lug(p, q, 23, y, True); b = lug(p, j, 78, y, False); p.w(a, b)
    row("P1", "J1", 15); row("P2", "J2", 18); p.name("TOOL_24V", 28, 15); p.w((45, 15), (45, 18), (45, 22)); a, b = p.h("F1", 53, 22); p.w((45, 22), a); p.w(b, lug(p, "J13", 78, 22, False)); p.name("THIN_24V", 60, 22)
    row("P3", "J3", 27); row("P4", "J4", 30); p.w((45, 27), (45, 30), (45, 34), lug(p, "J14", 78, 34, False)); p.gnd(45, 34); p.flag(50, 34); row("P5", "J5", 40); p.name("EARTH", 28, 40)
    row("P6", "J6", 45); p.w((45, 45), (45, 48), lug(p, "J11", 78, 48, False)); p.name("CAN_H", 28, 45); row("P7", "J7", 52); p.w((45, 52), (45, 55), lug(p, "J12", 78, 55, False)); p.name("CAN_L", 28, 52)
    row("P8", "J8", 60); p.name("CAN_ZERO", 28, 60); a, b = p.v("R4", 45, 60); p.gnd(*b); row("P9", "J9", 69); p.name("FREE_1", 28, 69); row("P10", "J10", 73); p.name("FREE_2", 28, 73)
    p.say("28 AWG, for a tool's own board. The\nfuse heals once the 24 V were off.", 92, 21); p.say("Joined to the return here, in the tool, and nowhere\nelse: the arm's side of this line is isolated.", 52, 62)
    p.block("Which tool it is", 111, 5.5, 159.5, 50, "10 kΩ as it comes. Bridge A closed: 4.7 kΩ.\nBridge B closed: 2.2 kΩ. Never both.")
    p.w(lug(p, "P11", 119, 20, True), (149, 20)); p.name("PRESENT", 122, 20); a, b = p.v("R1", 130, 22); p.w((130, 20), a); p.gnd(*b)
    for r, jp, x in (("R2", "JP1", 139), ("R3", "JP2", 149)): a, b = p.v(r, x, 22); p.w((x, 20), a); q = p.part(jp, x, 30, 90, name=(1, -.5, "left"), value=(1, .5, "left")); p.w(b, q["2"]); p.gnd(*q["1"])
    return p

def gripper_board():
    p = Page(old, "Gripper's board", 1)
    p.block("Processor", 5.5, 5.5, 57, 46, "The same pins as on the T board. First firmware by USB, later ones over CAN.")
    processor(p, 37, 24, "U1", "D2", "TP1", (("L4", "CS"), ("L5", "MISO"), ("L6", "MOSI"), ("L7", "SCK"), ("L8", "BEAT"), ("B5", "MOTION_READY")), (("R3", "CAN_TX"), ("R4", "CAN_RX"), ("R5", "CAN_SILENT")), ("B1", "B2", "B3", "B4", "R1", "R2", "R6", "R7", "R8", "R9"))
    p.block("24 V and the tool's CAN line", 58, 5.5, 111, 46, "Not isolated: the forearm board isolates this line from the arm. Stands 70 V.")
    h, l = can(p, 82, 24, "U3", "R5", "C8", "C9"); j = p.part("J1", 107, 28, name=(3, -4.8, "right"), value=(3, -3.9, "right")); p.w(h, (98, 25), (98, 29), j["3"]); p.w(l, (96, 26), (96, 30), j["4"]); p.name("CANH", 88.5, 25); p.name("CANL", 88.5, 26)
    p.w(j["1"], (102, 27), (102, 21)); p.name("TOOL_24V", 102, 21); p.w((61, 32), (64, 32)); p.gnd(61, 32); p.flag(64, 32); p.gnd(*j["2"], "left"); p.gnd(*j["MP"])
    p.say("One thin cable from the pad board, which has its fuse. The motor\nhas a cable of its own. No 120 Ω here: they are at the contact\nblock and on the forearm board.", 61, 36)
    p.block("Motion sensor", 112, 5.5, 159.5, 46, "Beside a mounting screw, its axes along the board's edges. Samples on the beat."); motion(p, 134, 26, "U4", "R6", ("C10", "C11"))
    p.block("24 V to 5 V, 1 A", 5.5, 47, 159.5, 81, "As on the T board. The diode holds a wrong connection back.")
    a, k = p.h("D1", 20, 60, left="2"); p.w((16, 60), a); p.name("TOOL_24V", 16, 60, "left"); p.w(k, (27, 60)); supply(p, 60, "U2", (("C1", 34), ("C2", 42)), "R1", "C5", "L1", ("R2", "C6", "C7", "R3", "R4"), (("C3", 126), ("C4", 133.5)))
    p.block("Screws", 5.5, 82, 58, 97, "Into printed plastic: no metal of the arm near.")
    for r, x in (("H1", 20), ("H2", 36)): p.part(r, x, 91, name=(1.4, -.5, "left"), value=(1.4, .5, "left"))
    return p

def light_piece():
    p = Page(old, "Light piece", 1, paper="A4")
    p.block("Two lights in a row", 5.5, 5.5, 111.5, 40, "10 mA for each colour at most: 60 mA for the piece.")
    i = p.part("J1", 12, 21, mirror="y", name=(0, -4.6, ""), value=(0, -3.7, "")); o = p.part("J2", 104, 21, name=(0, -4.6, ""), value=(0, -3.7, ""))
    lamp = [p.part(d, x, 22, name=(1.2, 3, "left"), value=(1.2, 3.9, "left")) for d, x in (("D1", 43), ("D2", 66))]
    for u in lamp: p.w(u["4"], (u["4"][0], 17)); p.up("+5V", u["4"][0], 17); p.gnd(*u["3"])
    p.w(i["1"], (16, 20), (16, 17)); p.up("+5V", 16, 17); p.w(o["1"], (100, 20), (100, 17)); p.up("+5V", 100, 17); p.gnd(*i["2"], "right"); p.gnd(*o["2"], "left"); p.gnd(*i["MP"]); p.gnd(*o["MP"])
    a, b = p.h("R3", 22, 22); p.w(i["3"], a); p.w(b, lamp[0]["2"]); a, b = p.h("R4", 22, 28); p.w(i["4"], (18, 23), (18, 28), a); p.w(b, (37, 28), (37, 21), lamp[0]["1"])
    p.name("CLK_IN", 18.3, 22); p.name("DATA_IN", 18.2, 28); p.name("CLK_FIRST", 28, 22); p.name("DATA_FIRST", 28, 28)
    p.w(lamp[0]["6"], lamp[1]["1"]); p.w(lamp[0]["5"], lamp[1]["2"]); p.name("DATA_MID", 51, 21); p.name("CLK_MID", 51, 22)
    a, b = p.h("R1", 82, 22); p.w(lamp[1]["5"], a); p.w(b, o["3"]); a, b = p.h("R2", 82, 28); p.w(lamp[1]["6"], (73, 21), (73, 28), a); p.w(b, (97, 28), (97, 23), o["4"])
    p.name("CLK_END", 75, 22); p.name("DATA_END", 75, 28); p.name("CLK_OUT", 88, 22); p.name("DATA_OUT", 88, 28)
    p.say("From the board of this link,\nor from the piece before.", 7, 31); p.say("220 Ω at both ends: a crossed\ncable must not burn a light.", 42, 31); p.say("To the next piece. The\nlast one's stays empty.", 87, 31)
    p.block("The 5 V", 5.5, 41, 68, 58, "One small capacitor beside each light, one large for the piece.")
    p.up("+5V", 12, 49); p.w((12, 49), (12, 50), (40, 50))
    for r, x in (("C3", 18), ("C1", 29), ("C2", 40)): a, b = p.v(r, x, 50); p.gnd(*b)
    p.flag(23, 50); p.gnd(52, 52); p.flag(52, 52)
    p.block("Screw", 69, 41, 111.5, 58, "Into the printed skin."); p.part("H1", 76, 51, name=(1.4, -.5, "left"), value=(1.4, .5, "left"))
    return p

page = {"converter-board": converter_board, "contact-block": contact_block, "pad-board": pad_board, "gripper-board": gripper_board, "light-piece": light_piece}[old.project]()
finish(old, to, ((page, f"{old.project}.kicad_sch"),))
