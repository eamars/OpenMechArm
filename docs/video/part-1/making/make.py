"""The whole film from this folder, to out/video/part-1: the scenes, the film and its thumbnail. About a quarter of an hour, the shapes of the arm included, which are made the first time.
python make.py              everything
python make.py s05 s10      these scenes again, and the film
What it needs besides: the simulated jobs and the lock's pictures as film/ writes them to out/software. It says what is missing before it begins."""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import lines, old_parts
from where import HERE, JOBS, OUT, ZH
NEEDS = {"film/job/charge shell 8/path.npz": "film/job.py", "film/job/with-skin/charge shell 8/scene.json": "film/job.py", "film/job/with-skin/take gripper/scene.json": "film/job.py", "film/print/3 take the hot tool/scene.json": "film/print_job.py", "film/print/4 put the hot tool back/scene.json": "film/print_job.py", "film/print/4 the pipe grows/scene.json": "film/print_job.py",
         "lock/scene/scene.json": "film/lock.py", "lock/scene/pictures/one-head-close/0740.png": "film/lock.py and Fusion", "lock/scene/pictures/cut-open/0740.png": "film/lock.py and Fusion"}
def run(*a): print("·", *a, flush=True); subprocess.run([sys.executable, "-W", "ignore", *a], cwd=HERE, check=True)
if __name__ == "__main__":
    gone = [f"{f}   comes from {who}" for f, who in NEEDS.items() if not (JOBS / f).exists()] + [f"a voice for {l['who']}: {l['text']}   comes from voice/record.py" for l in lines.every() if l["key"] not in lines.kept()]
    if gone: sys.exit("Missing. What film/ makes is told in film/README.md.\n" + "\n".join(gone))
    every = [f"s{n:02d}" for n in range(2, 12)]; S = sys.argv[1:] or ["s01", *every]; old_parts.fetch()
    if "s01" in S: run("s01.py")
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda s: run("kit.py", s, "lay"), every))
    run("borrowed.py")
    for s in S:
        if s != "s01": run("kit.py", s, "film")
    run("join.py")
    if not ZH: run("thumbnail.py")
