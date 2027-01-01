"""Hears every take of the lines without a voice back and keeps the one that sounds best, in out/video/part-1/voices: every word right, no breaks in the voice, a clean tone, and then lively. Takes no line of the script uses any more go.
Runs in the venv that has faster-whisper, candidates/gpt-sovits/.venv of the voice service. "LOOK": no take is really good.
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
m = ear.model(); K = lines.kept(); all_ = lines.every(); T = WORK / "voice/takes"
for l in all_:
    F = sorted(T.glob(f"{l['key']}-*.wav")); c = []
    if l["key"] in K: continue
    for f in F:
        x, r = sf.read(f); x = x if x.ndim == 1 else x.mean(1); s, _ = m.transcribe(str(f), language="zh" if ZH else "en", word_timestamps=True, initial_prompt="以下是普通话的句子。" if ZH else "OpenMechArm."); w = [(q.word.strip(), q.start, q.end, q.probability) for p in s for q in p.words]; ok = ear.right(l["text"], (" " if not ZH else "").join(q[0] for q in w)); j, t, live, still = tone(x, r); sure = float(np.mean([q[3] for q in w])) if w else 0
        c.append((2 * (ok > .95) + ok + sure + min(live, 9) / 9 - 12 * max(0, j - .01) + 2 * min(t, .8) - max(0, still - .7), ok, 100 * j, t, live, sure, f, [[q[0], round(float(q[1]), 3), round(float(q[2]), 3)] for q in w]))
    if not c: print("NO TAKE", l["text"]); continue
    b = max(c, key=lambda q: q[0]); x, r = sf.read(b[6], dtype="int16"); sf.write(VOICES / f"{l['key']}.flac", x, r, subtype="PCM_16"); K[l["key"]] = dict(who=l["who"], text=l["text"], words=b[7])
    print("LOOK" if b[1] <= .95 or b[2] > 3 or b[5] < .8 else "ok  ", f"{b[1]:.2f} breaks {b[2]:4.1f} % tone {b[3]:.2f} live {b[4]:4.1f} sure {b[5]:.2f}", l["who"], l["text"][:50], "| " + " ".join(q[0] for q in b[7])[:80] if b[1] <= .95 else "", flush=True)
used = {l["key"] for l in all_}; [(VOICES / f"{k}.flac").unlink(missing_ok=True) for k in K if k not in used]; K = {k: K[k] for l in all_ for k in [l["key"]] if k in K}
lines.KEPT.write_text("{\n" + ",\n".join(f' "{k}": ' + json.dumps(v, ensure_ascii=False) for k, v in K.items()) + "\n}\n", encoding="utf-8", newline="\n"); print(len(K), "of", len(all_), "lines have a voice")
