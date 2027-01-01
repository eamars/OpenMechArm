"""Hears every take of the lines without a voice back and keeps the one that sounds best, in out/video/part-1/voices: every word right, no breaks in the voice, a clean tone, and then lively. Takes no line of the script uses any more go.
Runs in the venv that has faster-whisper, candidates/gpt-sovits/.venv of the voice service. "LOOK": no take is really good.
python judge.py             all of them          python judge.py 0 3     the first of three shares that hear side by side; judge.py alone afterwards puts them together
(The liveliest alone was wrong: a voice that cracks moves most.)"""
import json, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import ear
import numpy as np, soundfile as sf, lines; from where import VOICES, WORK, ZH
def tone(x, r):
    """Share of voiced steps where the pitch jumps, how clean the tone is, how far the pitch moves, the longest silence inside."""
    n, h = int(.04 * r), int(.01 * r); P, C, top = [], [], np.abs(x).max(); E = []
    for k in range(0, len(x) - n, h):
        y = x[k:k + n] - x[k:k + n].mean(); e = np.sqrt((y ** 2).mean()); E.append(e)
        if e < .08 * top: P.append(0); continue
        f = np.fft.rfft(y, 2 * n); a = np.fft.irfft(np.abs(f) ** 2)[:n]; lo, hi = int(r / 400), int(r / 65); j = lo + a[lo:hi].argmax(); v = a[j] / a[0] * n / (n - j); P.append(r / j if v > .45 else 0); C.append(min(v, 1))
    P, E = np.array(P), np.array(E); a, b = P[:-1], P[1:]; both = (a > 0) & (b > 0); jump = np.abs(12 * np.log2(np.where(both, b, 1) / np.where(both, a, 1))) > 3; q = P[P > 0]; on = np.flatnonzero(E > .04 * top); still = 0; run = 0
    for e in E[on[0]:on[-1]]: run = run + 1 if e < .01 * top else 0; still = max(still, run)
    return (jump & both).sum() / max(both.sum(), 1), float(np.mean(C)) if C else 0., float(12 * np.log2(np.percentile(q, 90) / np.percentile(q, 10))) if len(q) > 9 else 0., still * .01
def hz(x, r):
    """The pitch of a take."""
    n, P, top = int(.04 * r), [], np.abs(x).max()
    for k in range(0, len(x) - n, int(.02 * r)):
        y = x[k:k + n] - x[k:k + n].mean()
        if np.sqrt((y ** 2).mean()) < .08 * top: continue
        a = np.fft.irfft(np.abs(np.fft.rfft(y, 2 * n)) ** 2)[:n]; lo, hi = int(r / 450), int(r / 65); j = lo + a[lo:hi].argmax()
        if a[j] / a[0] * n / (n - j) > .5: P.append(r / j)
    return float(np.median(P)) if P else 0.
def turned(text, w, x, r):
    """Chinese: at what share of the places where the thought turns ("‖" in the script's line) a take makes a little pause by itself. Its other pauses are left alone: it was told nothing and made them where a person would (162 lines looked through, 2027-01-01)."""
    import re; c = [a + (b - a) * (k + 1) / len(s) for t, a, b, _ in w for s in [re.sub(r"\d+(\.\d+)?", ear.hanzi, re.sub(r"[，。！？,.!?、\s]+$", "", t))] for k, q in enumerate(s) if "\u4e00" <= q <= "\u9fff"]; said = re.findall(r"[\u4e00-\u9fff][^\u4e00-\u9fff]*", text); full = {k for k, s in enumerate(said) if "‖" in s}
    if not full: return 1.
    if len(c) != len(said): return 0.          # heard with another number of characters: its pauses cannot be placed
    on = np.flatnonzero(np.convolve(np.abs(x), np.ones(int(.02 * r)) / int(.02 * r), "same") >= .03 * np.abs(x).max()); at = [min(range(len(c)), key=lambda n: abs(c[n] - (p + q) / 2 / r)) for p, q in zip(on, on[1:]) if q - p > .05 * r]          # when a word ends is heard to about one character
    return len({t for t in full if any(abs(t - k) < 3 for k in at)}) / len(full)
m = ear.model(); K = lines.kept(); all_ = lines.every(); T = WORK / "voice/takes"; SHARE = [int(q) for q in sys.argv[1:3]]; had = set(K)
if not SHARE: [(K.update(json.loads(p.read_text(encoding="utf-8"))), p.unlink()) for p in (WORK / "voice").glob("share-*.json")]
def mono(f): x, r = sf.read(f); return x if x.ndim == 1 else x.mean(1), r
H = {f: hz(*mono(f)) for l in all_ for f in T.glob(f"{l['key']}-*.wav")} if ZH else {}          # Chinese: a take stays near the pitch its speaker mostly has; the liveliest is often the highest, and then one person sounds like two
USUAL = {w: float(np.median([H[f] for l in all_ if l["who"] == w for f in T.glob(f"{l['key']}-*.wav") if H[f]] or [0])) for w in {l["who"] for l in all_}} if ZH else {}
def off(f, who): return max(0, abs(12 * np.log2(H[f] / USUAL[who])) - 1.5) if H.get(f) and USUAL.get(who) else 0
for l in all_[SHARE[0]::SHARE[1]] if SHARE else all_:
    F = sorted(T.glob(f"{l['key']}-*.wav")); c = []
    if l["key"] in K: continue
    for f in F:
        x, r = sf.read(f); x = x if x.ndim == 1 else x.mean(1); s, _ = m.transcribe(str(f), language="zh" if ZH else "en", word_timestamps=True, initial_prompt="以下是普通话的句子。" if ZH else "OpenMechArm."); w = [(q.word.strip(), q.start, q.end, q.probability) for p in s for q in p.words]; ok = ear.right(l["text"], (" " if not ZH else "").join(q[0] for q in w)); j, t, live, still = tone(x, r); turn = turned(l["turns"], w, x, r) if ZH else 1; sure = float(np.mean([q[3] for q in w])) if w else 0
        c.append((2 * (ok > .95) + ok + sure + min(live, 9) / 9 - 12 * max(0, j - .01) + 2 * min(t, .8) - max(0, still - .7) - (.2 * off(f, l["who"]) - .6 * turn if ZH else 0), ok, 100 * j, t, live, sure, f, [[q[0], round(float(q[1]), 3), round(float(q[2]), 3)] for q in w], turn))
    if not c: print("NO TAKE", l["text"]); continue
    b = max(c, key=lambda q: q[0]); x, r = sf.read(b[6], dtype="int16"); sf.write(VOICES / f"{l['key']}.flac", x, r, subtype="PCM_16"); K[l["key"]] = dict(who=l["who"], text=l["text"], words=b[7], **(dict(said=ear.timed(l["text"], b[7])) if ZH else {}))
    print("LOOK" if b[1] <= .95 or b[2] > 3 or b[5] < .8 else "ok  ", f"{b[1]:.2f} breaks {b[2]:4.1f} % tone {b[3]:.2f} live {b[4]:4.1f} sure {b[5]:.2f}" + (f" turns {b[8]:.0%} of [{' '.join(format(q[8], '.0%') for q in c)}]" if "‖" in l.get("turns", "") else ""), f"{H[b[6]]:3.0f} Hz" if ZH else "", l["who"], l["text"][:50], "| " + " ".join(q[0] for q in b[7])[:80] if b[1] <= .95 else "", flush=True)
if SHARE: (WORK / f"voice/share-{SHARE[0]}.json").write_text(json.dumps({k: v for k, v in K.items() if k not in had}, ensure_ascii=False), encoding="utf-8"); sys.exit()
used = {l["key"] for l in all_}; [(VOICES / f"{k}.flac").unlink(missing_ok=True) for k in K if k not in used]; K = {k: K[k] for l in all_ for k in [l["key"]] if k in K}
lines.KEPT.write_text("{\n" + ",\n".join(f' "{k}": ' + json.dumps(v, ensure_ascii=False) for k, v in K.items()) + "\n}\n", encoding="utf-8", newline="\n"); print(len(K), "of", len(all_), "lines have a voice")
