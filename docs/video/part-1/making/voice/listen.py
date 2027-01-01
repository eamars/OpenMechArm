"""Hears whole scenes as they are laid and names each line whose words are not all there: listen.py s02 s03 ... Runs where judge.py does."""
import json, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import ear
import numpy as np, soundfile as sf; from where import WORK
V = WORK / "voice"; m = ear.model()
for s in sys.argv[1:]:
    x, r = sf.read(V / s / "mix.wav"); x = x.mean(1).astype(np.float32); bad = 0; T = json.load(open(V / s / "told.json"))["told"]
    for i, l in enumerate(T):
        a, b = max(0, int((l["start"] - .12) * r)), int((l["end"] + .12) * r); y = np.interp(np.arange(0, b - a, r / 16000), np.arange(b - a), x[a:b]).astype(np.float32); q, _ = m.transcribe(np.r_[np.zeros(4800, np.float32), y, np.zeros(4800, np.float32)], language="en", initial_prompt="OpenMechArm."); h = " ".join(p.text for p in q); ok = ear.right(l["text"], h)
        if ok < .96: bad += 1; print(f"{s} {i:2d} {ok:.2f} {l['text'][:70]} | {h[:80]}", flush=True)
    print(s, len(T), "lines,", bad, "to look at", flush=True)
