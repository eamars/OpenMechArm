"""Scene 1: the click. Acted takes that cut into each other, six seats, the speaker large with a bubble. python s01.py"""
import json, math, subprocess, wave
import lines
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
from seats import *                                  # noqa: F403
from where import JOBS, OUT, SHOTS, WORK, ZH

PICS, S = JOBS / "lock/scene/pictures", WORK / "opening"
W, H, FPS, RATE = 1920, 1080, 25, 24000
# gap before each line in seconds, less than nothing where it cuts in; the face; louder or softer in dB
PLAY = [(0.9, "master", 0), (0.12, "electronics", 0), (-0.45, "mechanical-2", 2), (0.05, "master-2", 0), (-0.12, "mechanical", 0), (0.3, "software", -1),
        (0.3, "owner-2", 0), (0.12, "electronics-2", 0), (0.02, "owner-2", 1), (-0.1, "electronics-2", 1), (0.45, "making", 0)]
FAST = [1.14] * 4 + [1.24, 1.1] + [1.14] * 5          # how much quicker than it was recorded
HUSH = [None] * 4 + [.3] + [None] * 6                                   # the longest silence inside a line, where it is not the usual one
SAYS = ("switch says “shut”", "starts to pull", "tight", "Simulation, slowed down. Re-enacted conversation")
COUNTS = (("15", "fifteen"), ("19", "nineteen"), ("there", "they"))          # Software's words on which the ring stands at 15, at 19 and tight
if ZH:
    PLAY = [(0.9, "master", 0), (0.12, "electronics", 0), (-0.35, "mechanical-2", 2), (0.05, "master-2", 0), (-0.12, "mechanical-2", 1), (0.3, "mechanical", 0), (0.3, "software", 0),
            (0.3, "owner-2", 0), (0.15, "electronics", 0), (0.3, "electronics-2", 0), (0.1, "owner-2", 1), (0.43, "electronics-2", 1), (0.45, "making", 0)]
    FAST = [1, 1.15, 1.15, 1, 1.05, 1, 1, 1, 1.15, 1, 1, 1.05, 1]
    HUSH = [None] * 13
    SAYS = ("到位信号", "开始收紧", "锁紧", "仿真画面，慢放 · 对话为情景再现 · 配音和人物形象由 AI 生成")
    COUNTS = (("15", "十五"), ("19", "十九"), ("吃", "上劲", "上进"))


def sound():
    def read(f):
        with wave.open(str(f)) as w: return np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).astype(float) / 32768, w.getframerate()
    def spoken(l, i, fast):
        """One take, quicker by so much, without the silence round it and with no pause inside longer than it may be."""
        file = S / f"{i}.wav"
        import imageio_ffmpeg
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-i", lines.take(l)["file"], "-af", f"atempo={fast}", "-c:a", "pcm_s16le", str(file)], check=True)
        x, r = read(file)
        x = x if x.ndim == 1 else x.mean(1)
        x = np.interp(np.arange(int(len(x) * RATE / r)) * r / RATE, np.arange(len(x)), x)
        loud = np.abs(x) > 0.02
        a, b = max(loud.argmax() - 480, 0), min(len(x) - loud[::-1].argmax() + 1400, len(x))
        x = x[a:b]
        words = [[w, q / fast - a / RATE, v / fast - a / RATE] for w, q, v in lines.take(l)["words"]]
        quiet = np.convolve(np.abs(x), np.ones(720) / 720, "same") < (0.02 if ZH else 0.008)          # a breath drawn aloud is a pause too
        longest = HUSH[i - 1] or (0.5 if "..." in l["text"] or "……" in l["text"] else 0.16)
        if ZH: longest = next((t for m, t in (("。！？", 0.22), ("，", 0.13)) if any(q in l["text"][:-1] for q in m)), 0.09)          # people hardly stop when they talk: between two sentences, a little at a marked breath, and nowhere else, where the voice stops by itself
        keep, run, most = np.ones(len(x), bool), 0, int(longest * RATE)
        for n, q in enumerate(quiet):
            run = run + 1 if q else 0
            keep[n] = run <= most
        gone = np.cumsum(~keep) / RATE
        for w in words:
            for n in (1, 2):
                w[n] -= gone[min(max(int(w[n] * RATE), 0), len(x) - 1)]
        return x[keep], words
    at, told = 0.0, []
    for i, (l, (gap, face, db)) in enumerate(zip(lines.scene(1), PLAY, strict=True), 1):
        x, words = np.zeros(0), []
        for b in l.get("breaths") or [l]:
            y, w = spoken(b, i, FAST[i - 1])
            words += [[t, q + len(x) / RATE, v + len(x) / RATE] for t, q, v in w]
            x = np.concatenate([x, y, np.zeros(int(b.get("rest", 0) * RATE))])
        e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same"))
        x = x * 0.1 * 10 ** (db / 20) / np.sqrt((x[e > 0.02] ** 2).mean())
        x[:120] *= np.linspace(0, 1, 120); x[-600:] *= np.linspace(1, 0, 600)
        start = at + gap
        at = start + len(x) / RATE
        told.append(dict(who=l["who"], text=l["text"].replace("...", "…"), face=face, start=start, end=at, x=x, words=[(w, start + q, start + v) for w, q, v in words]))
    whole = at + 1.3
    mix = np.zeros((int(whole * RATE) + RATE, 2))
    for l in told:
        p = (SEATS.index(l["who"]) - 2.5) / 2.5 * 0.45                          # each speaks from their seat
        k = int(l["start"] * RATE)
        mix[k:k + len(l["x"])] += l["x"][:, None] * [math.cos((p + 1) * math.pi / 4) * 1.41, math.sin((p + 1) * math.pi / 4) * 1.41]
    rng = np.random.default_rng(3)
    n = np.arange(int(0.22 * RATE))
    room = rng.normal(size=(n.size, 2)) * np.exp(-n / (0.045 * RATE))[:, None]  # one small room round all of them
    room[:int(0.008 * RATE)] = 0
    wet = np.stack([np.convolve(mix[:, c], room[:, c] / np.sqrt((room[:, c] ** 2).sum()))[:len(mix)] for c in (0, 1)], 1)
    mix += 0.13 * wet
    n = np.arange(int(0.03 * RATE))
    click = rng.normal(size=n.size) * np.exp(-n / 70) * 0.28 + np.sin(n * 2 * np.pi * 2400 / RATE) * np.exp(-n / 150) * 0.22
    for t, v in ((0.3, 1.0), (0.335, 0.45)):
        mix[int(t * RATE):int(t * RATE) + n.size] += (click * v)[:, None]
    mix = mix[:int(whole * RATE)]
    with wave.open(str(S / "mix.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes((np.clip(mix / max(1, np.abs(mix).max() / 0.95), -1, 1) * 32000).astype("<i2").tobytes())
    for l in told:
        x = l.pop("x")
        m = [float(np.sqrt((x[int(k * RATE / FPS):int((k + 1) * RATE / FPS)] ** 2).mean())) for k in range(int(len(x) / RATE * FPS))]
        l["level"] = [min(v / 0.16, 1.0) for v in m]
    json.dump(dict(whole=whole, told=told), open(S / "told.json", "w"))
    return whole, told


def picture_at(t, told):
    """Which of the simulator's pictures: held while they argue, turned on while Software counts the degrees, so that each number falls on its angle."""
    c, late = next(l for l in told if l["who"] == "software"), told[-2]
    def word(*names):
        W = c["words"]
        if ZH: return next((s for k, (_, s, _) in enumerate(W) if any("".join(q[0] for q in W[k:k + 3]).strip().startswith(n) for n in names)), None)          # a number may be heard in two pieces
        return next((s for w, s, _ in c["words"] if any(n in w.lower() for n in names)), None)
    f15, f19, tight = word(*COUNTS[0]) or c["start"] + 1.4, word(*COUNTS[1]) or c["start"] + 2.4, word(*COUNTS[2]) or c["start"] + 3.8
    marks = [(0, 740), (c["start"] + 0.5, 740), (f15 + 0.2, 813), (f19 + 0.2, 851), (tight + 0.1, 900), (late["start"], 955), (late["end"] + 0.3, 988), (999, 988)]
    return int(np.interp(t, *zip(*marks)))


DEGREES = ([600, 620, 660, 700, 733, 740, 760, 780, 800, 820, 833, 850, 900, 955, 990], [0, .5, 2.6, 5.1, 7.6, 8.2, 10, 11.7, 13.7, 15.8, 17.1, 18.9, 21.2, 21.5, 21.5])


def places(told):
    """Where each line's bubble stands: over its speaker; higher while another one is in its way, until when, and then it glides down."""
    if hasattr(places, "had"):
        return places.had
    had, base = [], H - 8 - 340 - 30
    for l in told:
        rows, wide = shape(l["text"], 38, 760)
        bw, bh = int(max(wide, tag_wide(l["who"], 28)) + 64), 54 + 48 * len(rows) + 18
        left, high, free = min(max(160 + 320 * SEATS.index(l["who"]) - bw // 2, 24), W - 24 - bw), base, 0.0
        for o, p in zip(told, had):
            if o["end"] + 0.3 > l["start"] - 0.12 and left < p[0] + p[1] and left + bw > p[0]:
                high, free = min(high, stands(p, l["start"]) - p[3] - 38), max(free, o["end"] + 0.12)
        had.append((left, bw, base, bh, high, free))
    places.had = had
    return had


def stands(p, t):
    return int(round(p[4] + (p[2] - p[4]) * smooth((t - p[5]) / 0.35)))


def frame(i):
    told = json.load(open(S / "told.json"))["told"] if not hasattr(frame, "told") else frame.told
    frame.told = told
    t = i / FPS
    k = picture_at(t, told)
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    im.paste(Image.open(PICS / f"one-head-close/{k:04d}.png").convert("RGB").resize((820, 519), Image.LANCZOS), (40, 70))
    im.paste(Image.open(PICS / f"cut-open/{k:04d}.png").convert("RGB").crop((0, 320, 1200, 650)).resize((1000, 275), Image.LANCZOS), (890, 75))
    # the ring's angle
    a, x0, x1, y = float(np.interp(k, *DEGREES)), 960, 1820, 418
    X = lambda g: x0 + (x1 - x0) * g / 22
    d.rounded_rectangle((x0, y - 7, x1, y + 7), 7, fill=(226, 226, 228))
    d.rounded_rectangle((x0, y - 7, X(a), y + 7), 7, fill=(34, 140, 62) if a >= 21 else (236, 122, 20))
    for g, text, anchor in ((7.6, SAYS[0], "ma"), (19, SAYS[1], "ra"), (21, SAYS[2], "la")):
        d.line((X(g), y - 20, X(g), y + 20), fill=INK if a >= g else (150, 150, 155), width=3)
        d.text((X(g) + {"ma": 0, "ra": 6, "la": -8}[anchor], y + 26), text, font=font(26), fill=INK if a >= g else (150, 150, 155), anchor=anchor)
    d.ellipse((X(a) - 14, y - 14, X(a) + 14, y + 14), fill=INK)
    d.text((X(a), y - 62), f"{min(a, 21):.0f}°", font=font(38, 800), fill=INK, anchor="ma")
    d.text((1880, 22), SAYS[3], font=font(22, 500), fill=(140, 140, 146), anchor="ra")
    # who is how large
    now = [l for l in told if l["start"] - 0.12 <= t <= l["end"] + 0.3]
    size, face = {}, {}
    for w in SEATS:
        size[w] = max([0] + [min(smooth((t - l["start"] + 0.12) / 0.16), smooth((l["end"] + 0.3 - t) / 0.2)) for l in told if l["who"] == w])
        said = [l for l in told if l["who"] == w and l["start"] - 0.12 <= t]
        face[w] = said[-1]["face"] if said else w
    for w in sorted(SEATS, key=lambda w: size[w]):
        x = 160 + 320 * SEATS.index(w)
        level = 0.0
        for l in told:
            j = int((t - l["start"]) * FPS)
            if l["who"] == w and 0 <= j < len(l["level"]):
                level = max(level, l["level"][j])
        px = int((210 + 130 * size[w]) * (1 + 0.035 * level)) // 2 * 2
        s = sprite(face[w], px, size[w] < 0.5)
        top = H - 8 - px - (34 if size[w] < 0.5 else 0)
        im.paste(s, (x - px // 2, top), s)
        if size[w] >= 0.5 and face[w] in MOUTH and level > 0.05:
            g = glow(w).resize((int(260 * px / 800), int(180 * px / 800)))
            mx, my = ((MOUTH[face[w]][n] - CROP[n]) * px / 800 for n in (0, 1))
            light = tuple(min(255, int(c * 0.5 + 150)) for c in COLOUR[w])
            im.paste(light, (int(x - px / 2 + mx - g.width / 2), int(top + my - g.height / 2)), g.point(lambda v, q=level: int(min(v * q * 1.5, 235))))
        if size[w] < 0.5:
            d.text((x, H - 36), NAME[w], font=font(22, 600), fill=(150, 150, 155), anchor="ma")
    # bubbles: each keeps its place for as long as it is there, and comes and goes softly
    for l in now:
        g = smooth((t - l["start"] + 0.12) / 0.14)
        rows, wide = shape(l["text"], 38, 760)
        p = places(told)[told.index(l)]
        left, bw, bottom, bh = p[0], p[1], stands(p, t), p[3]
        x = 160 + 320 * SEATS.index(l["who"])
        before, box = im.copy(), (left, bottom - bh, left + bw, bottom)
        d.rounded_rectangle((box[0] + 5, box[1] + 7, box[2] + 5, box[3] + 7), 24, fill=(222, 222, 226))
        d.rounded_rectangle(box, 24, fill=(255, 255, 255), outline=COLOUR[l["who"]], width=5)
        tx = min(max(x, left + 50), left + bw - 50)
        d.polygon([(tx - 20, bottom - 5), (tx + 20, bottom - 5), (x, bottom + 26)], fill=(255, 255, 255))
        d.line([(tx - 20, bottom - 3), (x, bottom + 26), (tx + 20, bottom - 3)], fill=COLOUR[l["who"]], width=5, joint="curve")
        tag(d, left + 28, bottom - bh, l["who"], 28)
        words = pieces(l["text"])
        heard = [w[1] for w in l["words"]]
        said = sum(1 for n in range(len(words)) if t >= np.interp(n / len(words) * len(heard), range(len(heard)), heard) - 0.06)
        for n, row in enumerate(rows):
            part = pieces(row)
            d.text((left + 32, bottom - bh + 42 + 48 * n), SPACE.join(part[:max(said, 0)]), font=font(38), fill=INK)
            said -= len(part)
        im.paste(Image.blend(before, im, g * smooth((l["end"] + 0.3 - t) / 0.18)))
    im.save(S / "frames" / f"{i:04d}.jpg", quality=93)


if __name__ == "__main__":
    import imageio_ffmpeg
    S.mkdir(exist_ok=True); whole, told = sound()
    for l in told:
        print(f"{l['start']:5.2f} {l['end']:5.2f} {l['who']:12} {l['text']}")
    (S / "frames").mkdir(exist_ok=True)
    for old in (S / "frames").glob("*.jpg"):
        old.unlink()
    with ProcessPoolExecutor(8) as pool:
        list(pool.map(frame, range(int(whole * FPS)), chunksize=12))
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, "-v", "error", "-y", "-framerate", "25", "-i", str(S / "frames/%04d.jpg"), "-i", str(S / "mix.wav"), "-af", "loudnorm=I=-16:TP=-1:LRA=11", "-ar", "48000", "-c:v", "libx264", "-crf", "19", "-preset", "fast",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(OUT / "scene-01.mp4")], check=True)
    Image.open(S / "frames" / f"{int(whole * FPS) - 1:04d}.jpg").save(SHOTS / "end-01.png")          # scene 2 begins with it
