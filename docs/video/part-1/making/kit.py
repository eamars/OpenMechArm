"""What every scene of the film shares: its lines with their times, who speaks, the slip, the ring with its gate, the sounds, and the making of the film.
A scene is a module sNN with N (its number), LEFT (who stands in the left corner), GAP / FACE / SPEED {line: value}, TAIL (seconds after the last word), sounds(L, put) and class Scene with frame(t, L) -> PIL picture.
python kit.py s05 lay | guess | still 3 8 'T["slip"]+.5' 'L[4]["end"]' ... | film          seconds, or sums of the scene's own times, its lines, its words: w(2, "caught")"""
import importlib, json, math, re, subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from where import CAST, OUT, PARTS, SHOTS, WORK, ZH; FPS, W_, H_, RATE = 25, 1920, 1080, 24000
import lines, seats; F, COLOUR, NAME = seats.font, seats.COLOUR, seats.NAME; INK, GREY, REDC, GREENC = (30, 30, 34), (120, 120, 126), (200, 48, 44), (34, 140, 62)
def Z(en, zh): return zh if ZH else en                     # what is written in a picture, in the film's language
def smooth(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def go(t, a, b): return smooth((t - a) / max(b - a, .01))
def mix(a, b, k): return tuple(np.array(a) * (1 - k) + np.array(b) * k)
def said(L, i, *x, end=False):
    """When a word of line i is said; the line's start or end if the word was heard otherwise. A scene names a word in both languages: w(2, "kilos", "公斤")."""
    if ZH:
        s, own = "".join(w for w, _, _ in L[i]["words"]), [w for w in L[i]["words"] for _ in w[0]]
        for q in x:
            if (k := s.find(q)) >= 0: return own[k + len(q) - 1][2] if end else own[k][1]
    for w, a, b in L[i]["words"]:
        if any(q in w.lower() for q in x): return b if end else a
    print("not heard:", i, x, [w[0] for w in L[i]["words"]]); return L[i]["end"] if end else L[i]["start"]
def lines_of(mod): return mod.LINES() if hasattr(mod, 'LINES') else lines.scene(mod.N)
# ---- sound
def tidy(x, ws, most, quiet=.0035):
    """A take made ready: one loudness, nothing before and after it, and no pause longer than `most` seconds, a number or a function of where the pause lies. What is taken out of a pause is its middle, well away from the words: the soft beginning of a word is easily taken for silence."""
    hot = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); x = x * .1 / np.sqrt((x[hot > .15 * hot.max()] ** 2).mean()); e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); on = np.flatnonzero(e > quiet)
    a, b = max(on[0] - int(.04 * RATE), 0), min(on[-1] + int(.09 * RATE), len(x)); lim = most if callable(most) else lambda p, q: most; runs = [(p, q, lim(p / RATE, q / RATE)) for p, q in zip(on, on[1:]) if q - p > .05 * RATE]; cuts = [(p + int(.55 * m * RATE), q - int(.45 * m * RATE)) for p, q, m in runs if q - p > m * RATE]; soft = int(.02 * RATE); up = np.linspace(0, 1, soft); out, last = [], a
    for p, q in cuts:
        if q - p < 2 * soft: continue
        piece = x[last:p].copy(); tail = piece[-soft:] * up[::-1]; x[q:q + soft] = x[q:q + soft] * up + tail; out.append(piece[:-soft]); last = q
    out.append(x[last:b]); y = np.concatenate(out); y[:240] *= np.linspace(0, 1, 240); y[-960:] *= np.linspace(1, 0, 960); done = [(p, q) for p, q in cuts if q - p >= 2 * soft]
    at = lambda t: max(0., t - a / RATE - sum(min(max(t * RATE - p, 0), q - p + soft) for p, q in done) / RATE); return y, [[w, at(q), at(z)] for w, q, z in ws]
def stops(text, said):
    """How long a take may be silent, by what the script has at that place: the end of a sentence, a comma or a turn of the thought, or nothing, where the voice still breathes as a person would. The voice waits longer at a mark than a person does for a breath (owner, 2027-01-01). When a character is said is known to about one character."""
    marks, at = [], 0
    for w, _, _ in said:
        k = text.find(w, at); at = k + len(w) if k >= 0 else at; marks.append(re.match(r"[^\u4e00-\u9fffA-Za-z0-9]*", text[at:])[0])
    def most(p, q):
        k = sum(a < (p + q) / 2 for _, a, _ in said) - 1; near = "".join(marks[max(k - 1, 0):k + 2]) if k < len(said) - 1 else marks[k - 1]; return .22 if re.search("[。！？]", near) else .15 if re.search("[，：、‖]", near) else .1
    return most
def breaths(l, out, i):
    """A Mandarin line from its takes, one a breath, with what the script waits after each. People hardly stop when they talk: between two sentences, a little at a comma or where the thought turns, less elsewhere."""
    import imageio_ffmpeg; x, ws = np.zeros(0), []
    for k, b in enumerate(l.get("breaths") or [l]):
        v = lines.take(b); f = out / f"{i}-{k}.wav"; subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-i", v["file"], "-ac", "1", "-ar", str(RATE), "-c:a", "pcm_s16le", str(f)], check=True)
        with wave.open(str(f)) as w: y = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
        y, q = tidy(y, v["said"], stops(b["turns"], v["said"]), .012); ws += [[w, a + len(x) / RATE, e + len(x) / RATE] for w, a, e in q]; x = np.concatenate([x, y, np.zeros(int(max(b.get("rest", 0) - .08, 0) * RATE))])
    return x, ws
def appear(text, ws):
    """When each piece of a Mandarin line is written: with its character, and a word in Latin letters all at once."""
    out, j, n = [], 0, 0
    for p in seats.pieces(text):
        c = re.sub(r"[^\u4e00-\u9fffA-Za-z0-9]", "", p)
        if c and j < len(ws): out.append(ws[j][1]); n += 1; (j, n) = (j + 1, 0) if n >= len(ws[j][0]) else (j, n)
        else: out.append(out[-1] if out else ws[0][1])
    return out
def typed(rows, l, t):
    """The rows of a line as far as they are said at t."""
    if ZH: P = [seats.pieces(r) for r in rows]; have = sum(t >= q - .06 for q in l["shown"])
    else: P = [r.split() for r in rows]; words, heard = l["text"].split(), [w[1] for w in l["words"]]; have = sum(1 for q in range(len(words)) if t >= np.interp(q / len(words) * len(heard), range(len(heard)), heard) - .06)
    out, g = [], 0
    for p in P: out.append(seats.SPACE.join(p[:max(have - g, 0)])); g += len(p)
    return out
def lay(mod):
    import imageio_ffmpeg; out = WORK / "voice" / mod.__name__; out.mkdir(exist_ok=True); at, told, parts, more = 0., [], [], getattr(mod, "MORE", {}) if ZH else {}; n = -1
    for i_, l in enumerate(lines_of(mod)):                     # a line that only the Mandarin script has does not count, so a scene's numbers hold for both; it has the number its scene gives it in MORE
        n, i = (n, more[i_]) if i_ in more else (n + 1, n + 1); cuts = "cuts in" in l["how"] or "抢话" in l["how"]; late = any(q in l["how"] for q in ("after a pause", "after a beat", "after a silence", "半天", "一会儿", "停了一下", "愣了一下", "噎住"))
        gap = mod.GAP.get(i, .9 if i == 0 else -.08 if cuts else .9 if late else .3); fast = min(mod.SPEED.get(i, 1.08), 1.08); f = out / f"{i}.wav"
        if ZH: x, ws = breaths(l, out, i)
        else:
            v = lines.take(l); subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-i", v["file"], "-af", f"atempo={fast}", "-ac", "1", "-ar", str(RATE), "-c:a", "pcm_s16le", str(f)], check=True)
            with wave.open(str(f)) as w: x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
            x, ws = tidy(x, [[w, q / fast, z / fast] for w, q, z in v["words"]], .6 if "..." in l["text"] else .34)
        s = at + gap; at = s + len(x) / RATE; parts.append((s, x)); lev = [float(min(np.sqrt((x[int(k * RATE / FPS):int((k + 1) * RATE / FPS)] ** 2).mean()) / .16, 1)) for k in range(int(len(x) / RATE * FPS))]
        told.append(dict(who=l["who"], face=mod.FACE.get(i, l["who"]), text=l["text"].replace("...", "…"), start=s, end=at, level=lev, words=[(w, s + q, s + z) for w, q, z in ws], **(dict(shown=[s + q for q in appear(l["text"], ws)], more=i_ in more) if ZH else {})))
    parts = [p for p, l in zip(parts, told) if not l.get("more")] + [p for p, l in zip(parts, told) if l.get("more")]; told = [l for l in told if not l.get("more")] + [l for l in told if l.get("more")]
    whole = at + (mod.TAIL(told) if callable(mod.TAIL) else mod.TAIL); m = np.zeros((int(whole * RATE) + 2 * RATE, 2)); rng = np.random.default_rng(3)
    for (s, x), l in zip(parts, told): k = int(s * RATE); p = (.0 if l["who"] in mod.LEFT else .32) - .16; m[k:k + len(x)] += x[:, None] * [math.cos((p + 1) * math.pi / 4) * 1.41, math.sin((p + 1) * math.pi / 4) * 1.41]
    n = np.arange(int(.2 * RATE)); room = rng.normal(size=(n.size, 2)) * np.exp(-n / (.045 * RATE))[:, None]; room[:190] = 0
    m += .11 * np.stack([np.convolve(m[:, c], room[:, c] / np.sqrt((room[:, c] ** 2).sum()))[:len(m)] for c in (0, 1)], 1)
    def put(t0, kind, loud=1.):                               # sounds are made, not recorded
        tones, noise, fade = dict(clunk=(((105, .16, .05), (870, .035, .05), (1390, .02, .035)), .03, .008), knock=(((190, .14, .018), (640, .03, .02)), .03, .006), thud=(((70, .30, .07), (128, .1, .04)), .04, .02), stamp=(((82, .2, .05),), .05, .01), tick=(((2100, .05, .004),), .03, .003),
                                  click=(((2400, .16, .006),), .2, .003), beep=(((660, .05, .05),), 0, .01), pulse=(((58, .22, .06),), .01, .01), paper=((), .05, .05), bad=(((196, .07, .16), (147, .07, .2)), 0, .01))[kind]
        q = np.arange(int(.6 * RATE)); k = int(t0 * RATE); y = sum((a * np.sin(q * 2 * np.pi * f / RATE) * np.exp(-q / (T_ * RATE)) for f, a, T_ in tones), np.zeros(q.size)) + noise * rng.normal(size=q.size) * np.exp(-q / (fade * RATE))
        if kind == "paper": y = np.convolve(y, np.ones(5) / 5, "same") * np.minimum(q / (.02 * RATE), 1)
        if 0 <= k < len(m) - q.size: m[k:k + q.size] += (y * loud)[:, None]
    mod.sounds(told, put)
    with wave.open(str(out / "mix.wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE); w.writeframes((np.clip(m[:int(whole * RATE)] / max(1, np.abs(m).max() / .95), -1, 1) * 32000).astype("<i2").tobytes())
    json.dump(dict(whole=whole, told=told), open(out / "told.json", "w")); print(mod.__name__, round(whole, 1), "s", [(i, round(l["start"], 1)) for i, l in enumerate(told)]); return whole, told
# ---- what lies over the picture
def note(d, text=Z("Simulation. Re-enacted conversation", "仿真 · 情景再现 · 配音和形象由 AI 生成")): d.text((1890, 22), text, font=F(22, 500), fill=GREY, anchor="ra", stroke_width=3, stroke_fill=(255, 255, 255))
def label(d, xy, text, size=40, fill=INK, anchor="lm", weight=700): d.text(tuple(xy), text, font=F(size, weight), fill=fill, anchor=anchor, stroke_width=0 if min(fill) > 240 else 6, stroke_fill=(255, 255, 255))         # white words stand on colour and have no edge
def arrow(d, a, b, colour, wide=16):
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / max(np.linalg.norm(b - a), 1e-6); n = np.array([-u[1], u[0]]); h = b - u * wide * 2.4
    d.line((*a, *h), fill=colour, width=wide); d.polygon([tuple(b), tuple(h + n * wide * 1.5), tuple(h - n * wide * 1.5)], fill=colour)
def seen(l, t): return l["start"] - .12 <= t <= l["end"] + .22
def fade(im, before, a):
    """Lets what was just drawn on im be there only by a."""
    if a < .995: im.paste(Image.blend(before, im, max(a, 0.)))
def here(l, t): return smooth((t - l["start"] + .12) / .16) * smooth((l["end"] + .22 - t) / .16)
def people(im, t, L, left):
    """Who speaks stands in a lower corner with the words: whoever shows on the left, who asks or objects on the right. They come and go softly, and one goes over into the next."""
    for side in (True, False):
        S = [l for l in L if (l["who"] in left) == side]; now = [l for l in S if seen(l, t)]
        if not now: continue
        l = max(now, key=lambda q: q["start"]); last = [q for q in S if q["start"] < l["start"] and q["end"] + .22 > l["start"] - .12]; a = smooth((t - l["start"] + .12) / .16); before = im.copy()
        if last and a < .995: one(before, t, last[-1], left)
        one(im, t, l, left); fade(im, before, a if last and a < .995 else here(l, t))
def one(im, t, l, left):
    d = ImageDraw.Draw(im)
    k = smooth((t - l["start"] + .12) / .2); right = l["who"] not in left; j = int((t - l["start"]) * FPS); lev = l["level"][j] if 0 <= j < len(l["level"]) else 0.; n = int(226 * (.85 + .15 * k) * (1 + .03 * lev)) // 2 * 2; x = 1656 if right else 38; top = 1062 - n
    im.alpha_composite(seats.sprite(l["face"], n, False), (x + (226 - n) // 2, top)); m = seats.MOUTH.get(l["face"])
    if m and lev > .05:
        g = seats.glow(l["who"]).resize((int(260 * n / 800), int(180 * n / 800))); mx, my = ((m[q] - seats.CROP[q]) * n / 800 for q in (0, 1)); im.paste(tuple(min(255, int(c * .5 + 150)) for c in COLOUR[l["who"]]), (int(x + (226 - n) // 2 + mx - g.width / 2), int(top + my - g.height / 2)), g.point(lambda v, q=lev: int(min(v * q * 1.5, 235))))
    rows, wide = seats.shape(l["text"], 42, 1180); wide = max(wide, seats.tag_wide(l["who"]) + 8); y = 1014 - 54 * len(rows); bx = 1626 - int(wide) - 60 if right else 294
    d.rounded_rectangle((bx, y - 36, bx + int(wide) + 60, 1038), 20, fill=(255, 255, 255), outline=COLOUR[l["who"]], width=5); seats.tag(d, bx + 26, y - 36, l["who"])
    for i, row in enumerate(typed(rows, l, t)): d.text((bx + 30, y + 54 * i), row, font=F(42), fill=INK)
def tick(d, x, y, colour, s=1., w=14): d.line((x, y, x + 18 * s, y + 24 * s, x + 62 * s, y - 46 * s), fill=colour, width=int(w * s), joint="curve")
def slip(im, t, t0, maker, title, rule, by=("master", "master"), boxes=(Z("tested", "已测试"), Z("signed off", "已签字")), ticks=None, hold=2.2, size=74):
    """The settled matter comes to the middle; ticked at t0 (the second box), in the colour of whoever signs; gone after `hold`."""
    k = smooth((t - t0 + .55) / .4) * (1 - smooth((t - t0 - hold) / .35))
    if k <= 0: return
    d = ImageDraw.Draw(im); Y = 1110 - 800 * k; two = "\n" in rule; size = 58 if two else size; wide = max(1030, int(max(F(size).getlength(q) for q in rule.split("\n"))) + 150); x0 = 960 - wide // 2; d.rectangle((x0 + 12, Y + 12, x0 + wide + 12, Y + 432), fill=(214, 214, 218)); d.rectangle((x0, Y, x0 + wide, Y + 420), fill=(255, 255, 255), outline=COLOUR[maker], width=12)
    d.text((x0 + 60, Y + 62), title, font=F(40, 600), fill=GREY, anchor="lm"); d.text((960, Y + 186), rule, font=F(size), fill=INK, anchor="mm", align="center", spacing=18); step = wide / (len(boxes) + .35)
    for q, word in enumerate(boxes):
        x = x0 + 90 + step * q; d.rectangle((x, Y + 296, x + 60, Y + 356), outline=INK, width=5); d.text((x + 84, Y + 326), word, font=F(42), fill=INK, anchor="lm"); when = (ticks or (t0 - .5, t0))[q] if q < len(ticks or (0, 0)) else None
        if when is not None and t > when: tick(d, x + 10, Y + 322, COLOUR.get(by[q], by[q]))
def ring(im, t, t0, word, maker, opens=True, hold=2.2, at=(960, 470), r=250):
    """The signed slip goes round to the gate, and the gate opens or stays shut. Two seconds, always the same."""
    k = smooth((t - t0) / .3) * (1 - smooth((t - t0 - hold) / .3))
    if k <= 0: return
    d = ImageDraw.Draw(im); v = Image.new("RGBA", im.size, (255, 255, 255, int(236 * k))); im.alpha_composite(v); x, y = at; c = tuple(int(255 - (255 - q) * k) for q in (150, 150, 158)); d.ellipse((x - r, y - r, x + r, y + r), outline=c, width=14)
    g = smooth((t - t0 - 1.1) / .35) if opens else 0.; ok = (34, 140, 62) if g > .5 else (200, 48, 44); c2 = tuple(int(255 - (255 - q) * k) for q in ok)
    for s in (-1, 1): d.line((x + s * 62, y - r - 84 - 66 * 0, x + s * 62, y - r + 56), fill=c2, width=16)
    for s in (-1, 1): a = math.radians(90 - 78 * g); d.line((x + s * 62, y - r - 14, x + s * 62 - s * 58 * math.sin(a), y - r - 14 - 58 * math.cos(a)), fill=c2, width=14)
    a = -math.pi / 2 + 2 * math.pi * (.35 + .61 * smooth((t - t0 - .1) / .95) + (.04 if opens else 0) * g); px, py = x + r * math.cos(a), y + r * math.sin(a)
    if opens and g > 0: py -= 120 * smooth((t - t0 - 1.35) / .5)
    d.rectangle((px - 46, py - 32, px + 46, py + 32), fill=(255, 255, 255), outline=tuple(int(255 - (255 - q) * k) for q in COLOUR[maker]), width=8); d.text((x, y + 6), word, font=F(76), fill=tuple(int(255 - (255 - q) * k) for q in INK), anchor="mm")
def canvas(shot): return Image.fromarray(shot).convert("RGBA")
def paper(): return Image.new("RGBA", (W_, H_), (255, 255, 255, 255))
# ---- the film
_scene = {}
def told_of(name): j = json.load(open(WORK / "voice" / name / "told.json")); return j["whole"], j["told"]
class Soft:
    """Where one picture is changed for quite another from one frame to the next, the old one goes over into the new one within a third of a second. Not where a scene says that it is meant to be hard: HARD(t, L)."""
    def __init__(self, hard, L): self.hard, self.L, self.was, self.k, self.before, self.calm, self.found = hard, L, None, 0, None, 1., []
    def __call__(self, raw, t, over=9):
        im = np.frombuffer(raw, np.uint8).reshape(H_, W_, 3); small = im[::12, ::12].astype(np.int16).mean(2)
        if self.before is not None:
            new = (np.abs(small - self.before) > 24).mean()
            if (new > .11 and new > 4 * self.calm + .02 or new > .2 and new > 1.8 * self.calm) and not self.hard(t, self.L): self.was, self.k = self.last, 1; self.found.append(round(t, 2))
            self.calm = new
        self.before = small
        if self.k: a = smooth(self.k / over); im = (self.was * (1 - a) + im * a + .5).astype(np.uint8); self.k = self.k + 1 if self.k < over - 1 else 0
        self.last = im; return im.tobytes()
def work(a):
    name, i0, i1 = a; f = WORK / "voice" / name / f"bit-{i0:05d}.rgb"; _, L = told_of(name)
    if name not in _scene: _scene[name] = importlib.import_module(name).Scene()
    with open(f, "wb") as o: [o.write(_scene[name].frame(i / FPS, L).convert("RGB").tobytes()) for i in range(i0, i1)]
    return f
def film(name, out, many=7):
    import imageio_ffmpeg; whole, L = told_of(name); n = int(whole * FPS); soft = Soft(getattr(importlib.import_module(name), "HARD", lambda t, L: False), L); at = 0; size = W_ * H_ * 3; enc = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", str(FPS), "-i", "-", "-i", str(WORK / "voice" / name / "mix.wav"), "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(many) as ex:
        for f in ex.map(work, [(name, a, min(a + 40, n)) for a in range(0, n, 40)]):
            with open(f, "rb") as o:
                while raw := o.read(size): enc.stdin.write(soft(raw, at / FPS)); at += 1
            f.unlink()
    enc.stdin.close(); print(name, "ffmpeg", enc.wait(), round(n / FPS, 1), "s ->", out.name, "softened at", soft.found)
def sheet(A, to, c=3):
    w = Image.new("RGB", (640 * c, 360 * -(-len(A) // c)), "white"); [w.paste(a.convert("RGB").resize((640, 360), Image.LANCZOS), (640 * (k % c), 360 * (k // c))) for k, a in enumerate(A)]; w.save(to)
PACE = Z(2.8, 4.6)
def guess(mod):
    """Times as they will be about, so that the pictures can be drawn before the voices are there."""
    out = WORK / "voice" / mod.__name__; out.mkdir(exist_ok=True); at, told, more, n = 0., [], getattr(mod, "MORE", {}) if ZH else {}, -1
    for i_, l in enumerate(lines_of(mod)):
        n, i = (n, more[i_]) if i_ in more else (n + 1, n + 1)
        ws = (seats.pieces if ZH else str.split)(l["text"].replace("...", " ")); s = at + mod.GAP.get(i, .9 if i == 0 else .3); at = s + len(ws) / PACE + .2; told.append(dict(who=l["who"], face=mod.FACE.get(i, l["who"]), text=l["text"], start=s, end=at, level=[.4] * int((at - s) * FPS), words=[(w, s + k / PACE, s + (k + .9) / PACE) for k, w in enumerate(ws)], shown=[s + k / PACE for k in range(len(ws))], more=i_ in more))
    told = [l for l in told if not l["more"]] + [l for l in told if l["more"]]
    json.dump(dict(whole=at + (mod.TAIL(told) if callable(mod.TAIL) else mod.TAIL), told=told), open(out / "told.json", "w")); print([(i, round(l["start"], 1), round(l["end"], 1)) for i, l in enumerate(told)])
if __name__ == "__main__":
    name, what, *x = sys.argv[1:]; mod = importlib.import_module(name)
    if what == "lay": lay(mod)
    if what == "guess": guess(mod)
    if what == "still": sc, L = mod.Scene(), told_of(name)[1]; known = dict(L=L, T=mod.times(L), w=lambda i, *x, **k: said(L, i, *x, **k)); sheet([sc.frame(float(eval(q, known)), L) for q in x], WORK / f"still-{name}.png")
    if what == "film": film(name, OUT / f"scene-{name[1:]}.mp4")
