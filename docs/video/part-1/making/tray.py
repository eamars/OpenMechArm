"""Papers on a pile, and the tray they lie in: the end of scene 8 and the start of scene 9 are the same picture."""
import functools, math, numpy as np; from PIL import Image, ImageDraw; import kit as K
@functools.lru_cache(64)
def card(title, maker, w=560, h=320):
    im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); g = ImageDraw.Draw(im); g.rectangle((14, 14, w + 14, h + 14), fill=(120, 120, 126, 70))
    if maker == "note": g.rectangle((2, 2, w, h), fill=(255, 226, 110), outline=(206, 170, 40), width=4); g.text((w / 2, h / 2), title, font=K.F(58), fill=K.INK, anchor="mm"); return im
    g.rectangle((2, 2, w, h), fill=(255, 255, 255), outline=K.COLOUR[maker], width=11); g.text((40, 74), title, font=K.F(52), fill=K.INK, anchor="lm"); [g.line((40, 150 + 42 * i, w - 60 - 90 * (i % 2), 150 + 42 * i), fill=(206, 206, 212), width=9) for i in range(3)]; return im
NOTE = (K.Z("Please stop", "请先停一下"), "note", 380, 250)
def lay(im, what, at, size=1., rot=0., alpha=1.):
    c = card(*what); c = c.resize((max(2, int(c.width * size)), max(2, int(c.height * size))), Image.LANCZOS)
    if abs(rot) > .2: c = c.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1: c.putalpha(c.getchannel("A").point(lambda v: int(v * alpha)))
    x, y = int(at[0] - c.width / 2), int(at[1] - c.height / 2)
    if -c.width < x < im.width and -c.height < y < im.height: b = (max(0, -x), max(0, -y), min(c.width, im.width - x), min(c.height, im.height - y)); im.alpha_composite(c.crop(b), (max(0, x), max(0, y)))
PILE = ((K.Z("20 cables", "20 根线"), "electronics", 7, (-34, 26)), (K.Z("the board's bracket", "板子的支架"), "making", -5, (26, 10)), (K.Z("a new shell", "新外壳"), "making", 3, (-14, -8)), (K.Z("the films", "视频"), "software", -8, (30, -18)), (None, None, 5, (70, 20)), (K.Z("the manual", "装配手册"), "making", -3, (4, -26)))    # the note is the fifth
def pile(im, have, at, size=1.):
    """The first `have` papers of the pile, each where it came to lie."""
    for t, m, r, o in PILE[:have]: lay(im, NOTE if t is None else (t, m), np.array(at) + np.array(o) * size, size, r)
def tray(im, at, size, back=True):
    g = ImageDraw.Draw(im); w, h = 420 * size, 270 * size; x, y = at; c = (150, 152, 160)
    if back: g.rounded_rectangle((x - w, y - h, x + w, y + h), int(34 * size), fill=(226, 227, 231), outline=c, width=max(3, int(12 * size)))
    else: g.rounded_rectangle((x - w, y + h - 46 * size, x + w, y + h + 34 * size), int(24 * size), fill=(206, 208, 214), outline=c, width=max(3, int(10 * size)))
