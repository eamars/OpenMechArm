"""Joins the scenes to the film: a dark start with the click in it, a short cross-fade where two pictures do not meet, and straight on everywhere else.
python join.py [out]"""
from where import FILM, OUT, WORK, ZH
import subprocess, sys, pathlib, re, json, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe(); out = OUT / sys.argv[1] if len(sys.argv) > 1 else FILM; DARK, CLICK = .9, .30
S = ["scene-01", "scene-02", *[f"scene-{n:02d}" for n in range(3, 12)]]; FADE = {("scene-03", "scene-04"): .7, ("scene-07", "scene-08"): .5}; END = {"scene-05": .1}            # a beat that would be cut in two
def long(f): t = subprocess.run([FF, "-i", str(f)], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr; m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", t); n = re.search(r"frame=\s*(\d+)", subprocess.run([FF, "-i", str(f), "-map", "0:v", "-c", "copy", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr.split("\r")[-1]); return int(n.group(1)) / 25
D = [long(OUT / f"{s}.mp4") for s in S]
for s, d in zip(S[1:], D[1:]):                            # a scene that broke off while it was made is not joined
    w = json.load(open(WORK / f"voice/s{s[-2:]}/told.json"))["whole"]; assert abs(d - w) < .1, f"{s} is {d:.2f} s long and should be {w:.2f}"
G, at, starts = [], 0., []
for i, (s, d) in enumerate(zip(S, D)):
    v = f"[{i}:v]fps=25,format=yuv420p,setsar=1,settb=AVTB,trim=0:{d},setpts=PTS-STARTPTS"; a = f"[{i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,apad,atrim=0:{d},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={d - END.get(s, .03):.3f}:d={END.get(s, .03)}"
    if i == 0: v += f",fade=t=in:st={CLICK + .12:.2f}:d=0.3:color=black,tpad=start_duration={DARK}:start_mode=add:color=black"; a += f",adelay={int(DARK * 1000)}:all=1"; D[0] = d = d + DARK
    G += [v + f"[v{i}]", a + f"[a{i}]"]
cur, whole, starts = 0, D[0], [0.]; v, a = "v0", "a0"
for i in range(1, len(S)):
    f = FADE.get((S[i - 1], S[i]), 0)
    if f: G += [f"[{v}][v{i}]xfade=transition=fade:duration={f}:offset={whole - f:.3f},fps=25,settb=AVTB[x{i}]", f"[{a}][a{i}]acrossfade=d={f}:c1=tri:c2=tri[y{i}]"]
    else: G += [f"[{v}][{a}][v{i}][a{i}]concat=n=2:v=1:a=1[q{i}][y{i}]", f"[q{i}]fps=25,settb=AVTB[x{i}]"]
    starts.append(whole - f); whole += D[i] - f; v, a = f"x{i}", f"y{i}"
json.dump(dict(scenes=S, starts=starts, whole=whole), open(WORK / "joined.json", "w"), indent=1); print("whole", round(whole, 2), "s =", f"{int(whole // 60)}:{whole % 60:04.1f}", [round(x, 2) for x in starts])
G.append(f"[{a}]alimiter=limit=0.82:level=disabled:attack=3:release=60[end]"); a = "end"
r = subprocess.run([FF, "-v", "error", "-y", *sum((["-i", str(OUT / f"{s}.mp4")] for s in S), []), "-filter_complex", ";".join(G), "-map", f"[{v}]", "-map", f"[{a}]", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-metadata", "title=" + ("OpenMechArm 第一集：研发" if ZH else "OpenMechArm, part 1: research and development"), str(out)], capture_output=True, text=True, encoding="utf-8", errors="replace"); print(r.stderr[-1500:], "ffmpeg", r.returncode); print(out.name, round(out.stat().st_size / 1e6, 1), "MB") if not r.returncode else sys.exit(1)
