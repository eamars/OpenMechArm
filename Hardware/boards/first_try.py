"""The pictures for each board's "First try, on the bench": the board without its module, with the places where the meter goes, the module's pins that are measured, and where its USB socket points.

Run:  python Hardware/boards/first_try.py                 all of them, some seconds
      python Hardware/boards/first_try.py t-board         one

Writes first-try.png into the board's folder. The pad board has no module and is shown from the side of its pads. Run it again when a board's parts have moved. The values belong to the board's page.
"""

from __future__ import annotations

import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
KICAD = Path(r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe")
FONT = "C:/Windows/Fonts/segoeui.ttf"
WIDE, HIGH, MARGIN = 2000, 1400, 190        # pixels: the picture as KiCad draws it, and the room for the words round the board

# what is measured: (part, pin of the red tip, of the black one, words, side of the board where the words stand). None where there is no such tip. "P3.1" is a pin of another part
PLACES = {
    "control": [("U2", "L1", "L2", "1  5 V for the first module", "above"), ("U3", "L1", "L2", "2  5 V for the watch", "above"),
                ("C26", "1", "2", "3  5 V of the arm's side", "below")],
    "t-board": [("U1", "L1", "L2", "1  5 V for the module", "below"), ("J6", "1", None, "bench supply, plus", "below"), ("J11", None, "1", "bench supply, minus", "below")],
    "gripper-board": [("U1", "L1", "L2", "1  5 V for the module", "below")],
    "forearm-board": [("U3", "L1", "L2", "1  5 V for the module", "below"), ("C18", "1", "2", "2  5 V of the tool's side", "above"), ("F3", "1", None, "3  24 V from the converter, against '- trunk'", "below"),
                      ("J9", "1", None, "4  24 V for the tool, against '- trunk'", "above"), ("J1", "1", None, "bench supply, plus", "above"), ("J4", None, "1", "bench supply, minus", "above")],
    "pad-board": [("P11", "1", "P3.1", "'tool present', against the return", "below")],
}
# the modules' pins that are measured once they are on, and whether the board itself says where the USB socket is
MODULES = {"control": {"U2": ("L1", "L2", "L3", "B5", "B4", "B3", "B2"), "U3": ("L1", "L2", "L3", "R4")}, "t-board": {"U1": ("L1", "L2", "L3")}, "gripper-board": {"U1": ("L1", "L2", "L3")},
           "forearm-board": {"U3": ("L1", "L2", "L3")}}
SAYS_USB = "control",
PINS = {"L": ("5V", "GND", "3V3", "29", "28", "27", "26", "15", "14"), "B": ("13", "12", "11", "10", "9"), "R": tuple("012345678")}        # as Waveshare names them, by our footprint's pads


def blocks(text, word):
    """Every (word ...) at any depth, whole."""
    for m in re.finditer(r"\(" + word + r"[\s\"]", text):
        depth, quoted = 0, False
        for k in range(m.start(), len(text)):
            c = text[k]
            if c == '"' and text[k - 1] != "\\":
                quoted = not quoted
            depth += 0 if quoted else (c == "(") - (c == ")")
            if depth == 0:
                yield text[m.start():k + 1]
                break


def pads(text):
    """{part: {pin: [(x, y), ...]}} in mm, as the board lies in KiCad."""
    out = {}
    for foot in blocks(text, "footprint"):
        name = re.search(r'\(property "Reference" "([^"]+)"', foot)
        x, y, turn = (float(v or 0) for v in re.search(r"\n\s*\(at (\S+) (\S+?)(?: (\S+?))?\)", foot).groups())
        a, here = math.radians(turn), out.setdefault(name[1], {})
        for pad in blocks(foot, "pad"):
            px, py = map(float, re.search(r"\(at (\S+) ([^\s)]+)", pad).groups())
            here.setdefault(re.match(r'\(pad "([^"]*)"', pad)[1], []).append((x + px * math.cos(a) + py * math.sin(a), y - px * math.sin(a) + py * math.cos(a)))
    return out


def draw(board):
    text = (HERE / board / f"{board}.kicad_pcb").read_text(encoding="utf-8")
    where = pads(text)
    bare = text
    for foot in blocks(text, "footprint"):
        if "RP2350" in foot:                                   # the module off, so that its place or its empty sockets show
            for model in blocks(foot, "model"):
                bare = bare.replace(model, model.replace("in_low_socket_tied", "low_socket_empty") if "in_low_socket" in model else "", 1)
    with tempfile.TemporaryDirectory() as folder:
        there = Path(folder) / board
        there.mkdir()
        shutil.copytree(HERE / "lib", Path(folder) / "lib")
        (there / f"{board}.kicad_pcb").write_text(bare, encoding="utf-8")
        subprocess.run([str(KICAD), "pcb", "render", "-o", str(there / "a.png"), "--side", "top", "--zoom", "1", "-w", str(WIDE), "--height", str(HIGH), "--background", "transparent",
                        str(there / f"{board}.kicad_pcb")], check=True, capture_output=True, timeout=120)
        seen = Image.open(there / "a.png").convert("RGBA")
    left, top, right, low = seen.getchannel("A").point(lambda v: 255 if v > 200 else 0).getbbox()
    edge = [tuple(map(float, p)) for line in blocks(text, "gr_(?:line|arc|rect|poly|curve|circle)") if '"Edge.Cuts"' in line for p in re.findall(r"\((?:start|mid|end|xy|center) (\S+) ([^\s)]+)\)", line)]
    x0, x1, y0, y1 = min(p[0] for p in edge), max(p[0] for p in edge), min(p[1] for p in edge), max(p[1] for p in edge)
    scale = (right - left) / (x1 - x0)
    page = Image.new("RGB", (right - left + 80, low - top + 2 * MARGIN), "white")
    page.paste(seen.crop((left, top, right, low)), (40, MARGIN), seen.crop((left, top, right, low)))
    pen, font, small = ImageDraw.Draw(page), ImageFont.truetype(FONT, 27), ImageFont.truetype(FONT, 18 if scale < 15 else 24)

    def at(part, pin):
        x, y = where[part][pin][0]
        return 40 + (x - x0) * scale, MARGIN + (y - y0) * scale

    def tag(words, x, y, upright):
        """Words on a white label with its middle at x, y."""
        wide, high = int(pen.textlength(words, font=small)) + 6, small.size + 4
        label = Image.new("RGB", (wide, high), "white")
        ImageDraw.Draw(label).text((3, -small.size // 7), words, fill="black", font=small)
        label = label.rotate(90, expand=True) if upright else label
        page.paste(label, (round(x - label.width / 2), round(y - label.height / 2)))
        return label.size

    for part, pins in MODULES.get(board, {}).items():
        (ax, ay), (bx, by) = at(part, "L1"), at(part, "R1")                                  # the two corners at its USB end
        middle = [sum(at(part, p)[k] for p in ("L1", "L9", "R1", "R9")) / 4 for k in (0, 1)]
        for row in "LBR":
            named = [p for p in pins if p[0] == row]
            if not named:
                continue
            (px, py), (qx, qy) = at(part, row + "1"), at(part, row + "2")
            pitch, flat = math.dist((px, py), (qx, qy)), abs(qx - px) > abs(qy - py)
            texts = {p: PINS[row][int(p[1]) - 1] for p in named}
            upright = flat and max(pen.textlength(t, font=small) for t in texts.values()) + 6 > pitch
            for p, t in texts.items():
                x, y = at(part, p)
                off = max(15, scale) + (pen.textlength(t, font=small) + 6 if upright or not flat else small.size + 4) / 2
                tag(t, x + (0 if flat else math.copysign(off, middle[0] - x)), y + (math.copysign(off, middle[1] - y) if flat else 0), upright)
        if board not in SAYS_USB:
            ux, uy, much = (ax + bx) / 2, (ay + by) / 2, math.dist(((ax + bx) / 2, (ay + by) / 2), middle)
            nx, ny = (ux - middle[0]) / much, (uy - middle[1]) / much                        # outwards
            tx, ty = ux - nx * .5 * much, uy - ny * .5 * much
            wide, high = tag("USB", tx, ty, False)
            sx, sy = tx + nx * (wide / 2 + 2), ty + ny * (high / 2 + 2)
            pen.polygon([(sx + nx * 16, sy + ny * 16), (sx - ny * 9, sy + nx * 9), (sx + ny * 9, sy - nx * 9)], fill="black")

    for side in ("above", "below"):
        rows = sorted((p for p in PLACES[board] if p[4] == side), key=lambda p: at(p[0], p[1] or p[2])[0])
        for k, (part, red, black, words, _) in enumerate(rows):
            x, y = at(part, red or black)
            colour = "#e00000" if red else "black"
            line = 14 + 44 * k if side == "above" else page.height - 48 - 44 * k         # the leftmost farthest out, so that no line crosses another's words
            long = pen.textlength(words, font=font)
            start = min(max(x - 20, 10), page.width - long - 14)
            pen.line([(x, y), (x, line + (36 if side == "above" else -2))], fill="#d00000" if red else "black", width=4)
            pen.text((start, line), words, fill="black", font=font)
            pen.ellipse([x - 13, y - 13, x + 13, y + 13], fill=colour, outline="white", width=3)
            if red and black:
                bx, by = at(*(black.split(".") if "." in black else (part, black)))
                pen.ellipse([bx - 13, by - 13, bx + 13, by + 13], fill="black", outline="white", width=3)
    page.save(HERE / board / "first-try.png", optimize=True)
    print(f"{board}: first-try.png, {page.width} x {page.height}")


if __name__ == "__main__":
    for name in sys.argv[1:] or PLACES:
        draw(name)
