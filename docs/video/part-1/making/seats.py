"""Who sits at the table: names, colours, portraits cut out of their white, the name on a speech box, and how words fall into rows."""
import re
from functools import lru_cache
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from where import REPO, ZH, portrait

FONT = "C:/Windows/Fonts/NotoSansSC-VF.ttf" if ZH else str(next((REPO / "tools/fonts").glob("*.ttf")))
PAPER, INK = (252, 252, 252), (30, 30, 34)
SEATS = ["master", "mechanical", "making", "software", "electronics", "owner"]
NAME = {"master": "Master coordinator", "mechanical": "Mechanical", "making": "Making & assembly", "software": "Software", "electronics": "Electronics", "owner": "Owner"}
COLOUR = {"master": (236, 122, 20), "mechanical": (36, 96, 168), "making": (222, 168, 0), "software": (124, 82, 188), "electronics": (34, 140, 62), "owner": (200, 48, 44)}
MOUTH = {"master": (490, 426), "master-2": (532, 421), "mechanical": (486, 500), "mechanical-2": (499, 466), "making": (494, 410), "electronics": (506, 512), "electronics-2": (498, 473), "software": (550, 420)}
if ZH:
    NAME = {"master": "总协调", "mechanical": "机械", "making": "工艺", "software": "软件", "electronics": "硬件", "owner": "负责人"}
    MOUTH = {}                                       # people have no speaker that lights up
CROP = (100, 30, 900, 830)


@lru_cache(None)
def tag_wide(who, size=30):
    return int(font(size, 700).getlength(NAME[who])) + int(size * 1.5)


def tag(d, x, y, who, size=30):
    """The speaker's name on the upper edge of their box: filled in their colour, its middle at the height y."""
    h = int(size * 0.76)
    d.rounded_rectangle((x, y - h, x + tag_wide(who, size), y + h), int(size * 0.36), fill=COLOUR[who])
    d.text((x + tag_wide(who, size) / 2, y), NAME[who], font=font(size, 700), fill=INK if who == "making" else (255, 255, 255), anchor="mm")


def font(size, weight=700):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([weight])
    return f


@lru_cache(None)
def figure(face):
    """The character cut out of its white background."""
    im = Image.open(portrait(face)).convert("RGB").resize((1024, 1024))
    work = im.copy()
    for xy in ((2, 2), (1021, 2), (2, 1021), (1021, 1021), (512, 2), (2, 512), (1021, 512)):
        if min(work.getpixel(xy)) > 235:
            ImageDraw.floodfill(work, xy, (255, 0, 255), thresh=26)
    alpha = Image.fromarray(np.where((np.asarray(work) == (255, 0, 255)).all(-1), 0, 255).astype("uint8")).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
    im.putalpha(alpha)
    return im.crop(CROP)


@lru_cache(None)
def sprite(face, size, dim):
    who = face.split("-")[0]
    big = Image.new("RGBA", (800, 800), (0, 0, 0, 0))
    ImageDraw.Draw(big).ellipse((70, 120, 730, 780), fill=(*COLOUR[who], 255))
    big.alpha_composite(figure(face))
    cut = Image.new("L", (800, 800), 0)                                         # below its middle it ends with the disc
    d = ImageDraw.Draw(cut); d.rectangle((0, 0, 800, 450), fill=255); d.ellipse((70, 120, 730, 780), fill=255)
    big.putalpha(ImageChops.multiply(big.getchannel("A"), cut))
    im = big.resize((size, size), Image.LANCZOS)
    if dim:
        a = im.getchannel("A")
        im = Image.blend(ImageEnhance.Color(im.convert("RGB")).enhance(0.35), Image.new("RGB", im.size, PAPER), 0.35).convert("RGBA")
        im.putalpha(a)
    return im


@lru_cache(None)
def glow(who):
    im = Image.new("L", (260, 180), 0)
    ImageDraw.Draw(im).rounded_rectangle((75, 60, 185, 120), 20, fill=255)
    return im.filter(ImageFilter.GaussianBlur(20))


SPACE = "" if ZH else " "


def pieces(text):
    """What a line breaks between and appears by: words, and in Chinese single characters with the marks that follow them."""
    return re.findall(r"…*[“]?.[，。！？…、：；”]*", text) if ZH else text.split()


@lru_cache(None)
def shape(text, size, widest):
    f, rows = font(size), [""]
    for w in pieces(text):
        if f.getlength((rows[-1] + SPACE + w).strip()) > widest:
            rows.append("")
        rows[-1] = (rows[-1] + SPACE + w).strip()
    return rows, max(f.getlength(r) for r in rows)


def smooth(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)
