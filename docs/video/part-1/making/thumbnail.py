"""The picture that stands for the film in a list of films: the title view of scene 2, its words larger and nothing else on it. 1280 x 720, under YouTube's 2 MB.  python thumbnail.py"""
import kit as K, s02
from PIL import Image, ImageDraw
from where import OUT
if __name__ == "__main__":
    a = s02.Scene().view(5.5).convert("RGB"); z = 1.1; im = Image.new("RGB", (1920, 1080), "white"); im.paste(a.resize((int(1920 * z), int(1080 * z)), Image.LANCZOS), (78, -62))          # the arm a little nearer and further right, so that the name stands free
    g = ImageDraw.Draw(im); f = OUT / "thumbnail.png"; g.text((84, 356), "OpenMechArm", font=K.F(168, 800), fill=K.INK, anchor="lm"); [g.text((90, 530 + 112 * j), x, font=K.F(92, 800), fill=K.COLOUR["master"], anchor="lm") for j, x in enumerate(("Part 1: research", "and development"))]
    im.resize((1280, 720), Image.LANCZOS).save(f, optimize=True); print(f, round(f.stat().st_size / 1e6, 2), "MB")
