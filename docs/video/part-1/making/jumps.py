"""Every place where one picture differs from the next by much more than its neighbours do: hard cuts, wanted or not."""
from where import OUT, WORK
import json, subprocess, sys, pathlib, numpy as np, imageio_ffmpeg
film = OUT / "openmecharm-part-1.mp4"; J = json.load(open(WORK / "joined.json")); w, h = 160, 90
x = np.frombuffer(subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", str(film), "-vf", f"scale={w}:{h}", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, h, w).astype(np.int16)
d = np.array([(np.abs(x[i + 1] - x[i]) > 24).mean() for i in range(len(x) - 1)]); out = []
for i in np.flatnonzero(d > .022):
    near = np.r_[d[max(0, i - 4):i], d[i + 1:i + 5]]
    if d[i] > 4 * np.median(near) + .008 and (not out or i - out[-1][0] > 3): out.append((i, d[i]))
name = lambda t: max((s, n) for s, n in zip(J["starts"], J["scenes"]) if s <= t + .05)
for i, v in out: s, n = name((i + 1) / 25); print(f"{(i+1)/25:7.2f}  {n:24s} at {(i+1)/25-s:6.2f}  {v*100:4.1f} %")
from PIL import Image; from concurrent.futures import ThreadPoolExecutor
def two(a): k, (i, _) = a; f = WORK / f"parts/jump-{k:02d}.png"; subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-ss", f"{i/25-.01:.2f}", "-i", str(film), "-vf", "scale=316:-1,tile=2x1", "-frames:v", "1", str(f)]); return f
with ThreadPoolExecutor(6) as ex: F = list(ex.map(two, enumerate(out[:45])))
W = Image.new("RGB", (1920, 184 * -(-len(F) // 3)), "red"); [W.paste(Image.open(f).convert("RGB"), (640 * (k % 3), 184 * (k // 3))) for k, f in enumerate(F)]; W.save(WORK / "watch-jumps.png"); print(len(out), "jumps")
