"""Looks at the joined film: a picture every 4 s, each join frame by frame, still or black stretches, loudness over time."""
from where import OUT, WORK
import json, subprocess, sys, pathlib, imageio_ffmpeg; from concurrent.futures import ThreadPoolExecutor
FF = imageio_ffmpeg.get_ffmpeg_exe(); film = OUT / "openmecharm-part-1.mp4"; J = json.load(open(WORK / "joined.json")); run = lambda *a: subprocess.run([FF, "-hide_banner", "-nostats", *map(str, a)], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
def sheet(k): return run("-y", "-ss", 248 * k, "-t", 248, "-i", film, "-vf", "fps=1/4,scale=320:-1,tile=6x11", "-frames:v", 1, WORK / f"watch-{k}.png")[-200:]
def join(i): s = J["starts"][i]; return run("-y", "-ss", max(s - .32, 0), "-i", film, "-vf", "fps=12.5,scale=240:-1,tile=8x2", "-frames:v", 1, WORK / f"parts/seam-{i:02d}.png")[-200:]
def still(_): return [l.split("]")[-1].strip() for l in run("-i", film, "-vf", "scale=480:-1,freezedetect=n=-60dB:d=2.6", "-an", "-f", "null", "-").splitlines() if "freeze_" in l]
def loud(_): t = run("-i", film, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"); return [l.strip() for l in t.splitlines()[-16:] if any(q in l for q in ("I:", "LRA:", "Peak:"))]
with ThreadPoolExecutor(5) as ex:
    a = [ex.submit(sheet, k) for k in range(3)] + [ex.submit(join, i) for i in range(1, 11)]; b, c = ex.submit(still, 0), ex.submit(loud, 0); [x.result() for x in a]; print("stands still:", b.result()); print(c.result())
from PIL import Image; W = Image.new("RGB", (1920, 2 * 135 * 10 + 90), "red"); [W.paste(Image.open(WORK / f"parts/seam-{i:02d}.png").convert("RGB"), (0, 279 * (i - 1))) for i in range(1, 11)]; W.save(WORK / "watch-seams.png")
