"""The picture that stands for the film in a list of films: the title view of scene 2, its words larger and nothing else on it. 1280 x 720, under YouTube's 2 MB.  python thumbnail.py
The Mandarin one has its five colleagues under the title, and a second shape, 4:3, as Bilibili shows covers in both; what matters lies in the middle, where neither cuts. It takes the view out of the finished film, so it shows the arm that is in it."""
import io, subprocess, imageio_ffmpeg, seats
from PIL import Image, ImageDraw
from where import OUT, ZH
FF = imageio_ffmpeg.get_ffmpeg_exe(); INK, ORANGE = seats.INK, seats.COLOUR["master"]
def save(im, f, size): im.resize(size, Image.LANCZOS).save(f, optimize=True); print(f, round(f.stat().st_size / 1e6, 2), "MB")
def near(a, high, y): z = 1.1; im = Image.new("RGB", (1920, high), "white"); im.paste(a.resize((int(1920 * z), int(1080 * z)), Image.LANCZOS), (78, y)); return im          # the arm a little nearer and further right, so that the name stands free
def mandarin():
    a = Image.open(io.BytesIO(subprocess.run([FF, "-v", "error", "-ss", "5.5", "-i", str(OUT / "scene-02.mp4"), "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout)).convert("RGB"); g = ImageDraw.Draw(a); g.rectangle((90, 300, 1140, 500), fill="white"); g.rectangle((90, 490, 620, 610), fill="white")          # the title as the film has it, which stands on white
    for name, high, arm, top in (("thumbnail.png", 1080, -62, 236), ("thumbnail-4x3.png", 1440, 252, 436)):
        im = near(a, high, arm); g = ImageDraw.Draw(im); g.text((84, top), "OpenMechArm", font=seats.font(168, 800), fill=INK, anchor="lm"); g.text((84, top + 206), "第一集：研发", font=seats.font(150, 800), fill=ORANGE, anchor="lm")
        for k, who in enumerate(("master", "mechanical", "making", "software", "electronics")): s = seats.sprite(who, 262, False); im.paste(s, (56 + 208 * k, top + 420), s)
        save(im, OUT / name, (1280, high * 2 // 3))
def english():
    import kit as K, s02; im = near(s02.Scene().view(5.5).convert("RGB"), 1080, -62); g = ImageDraw.Draw(im); g.text((84, 356), "OpenMechArm", font=K.F(168, 800), fill=INK, anchor="lm"); [g.text((90, 530 + 112 * j), x, font=K.F(92, 800), fill=ORANGE, anchor="lm") for j, x in enumerate(("Part 1: research", "and development"))]; save(im, OUT / "thumbnail.png", (1280, 720))
if __name__ == "__main__": mandarin() if ZH else english()
