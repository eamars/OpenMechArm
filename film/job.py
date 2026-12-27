"""The film of the reloading job: the gripper taken, one charge, one that came out too big and goes back into the hopper, the gripper put back.
Each of these motions is a piece, drawn once and joined here.

    python film/job.py run                                  the simulator runs every piece, to out/software/film/job/<piece>/path.npz
    python film/job.py things --machine=<...> [--bare]      what is seen, as blocks for Fusion: once for all pieces. film/scene.py says which machine
    python film/job.py scene [--bare]                       each piece's pictures. Fusion draws them: use("out/software/film/job/with-skin/<piece>"), one after the other in one document
    python film/job.py film <file.mp4> [--bare]             the pieces joined, each with its title

--bare is the version without the printed skin; its folder is without-skin.
Between two pieces is a cut: a tool is changed from and to the arm's rest, a charge begins and ends at the scale.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
JOB = REPO / "out" / "software" / "film" / "job"
CHARGE = "charge shell 8"
PIECES = {
    "take gripper": "Taking the gripper",
    CHARGE: "Charging a shell, one of ten",
    "overcharge": "Pouring a charge that came out too big back into the powder hopper",
    "put back gripper": "Putting the gripper back",
}
NOTES = {"take gripper": "Not shown: before this, the arm found the place of the block of shells by touch."}         # what is left out, where it would have been
ONLY = {"overcharge": (7.4, 21.9)}                      # s: before and after, the arm does what it does in a charge
WIDE = {"take gripper", "overcharge", "put back gripper"}      # these need more room above the arm
LEFT = {"overcharge": [CHARGE], "put back gripper": [CHARGE, "overcharge"]}          # whose powder lies there already


def python(*args):
    if subprocess.run([sys.executable, *map(str, args)], cwd=REPO).returncode:
        raise SystemExit(f"stopped: {' '.join(map(str, args))}")


def motion(piece):
    return JOB / piece / "path.npz"


def run():
    python("sim/apps/shell_tray.py", "find", f"--out={JOB}")
    python("sim/apps/trickler.py", CHARGE.split()[-1], f"--out={JOB}")
    python("sim/apps/trickler.py", "hopper", f"--out={JOB}")


def things(version, machine, bare):
    if drawn := [n for n in PIECES if (version / n / "pictures").exists()]:
        raise SystemExit(f"{version} has pictures of the things as they were: {', '.join(drawn)}. Take those folders away first, and draw all of them again")
    python("film/scene.py", motion(CHARGE), f"--machine={machine}", f"--out={version / 'things'}", *bare)


def scene(version):
    for n in PIECES:
        span = [f"--{k}={v}" for k, v in zip(("from", "to"), ONLY.get(n, ()))]
        after = [f"--after={';'.join(str(motion(a)) for a in LEFT[n])}"] if n in LEFT else []
        print(n, end=": ", flush=True)
        python("film/scene.py", motion(n), f"--of={version / 'things'}", f"--out={version / n}", *span, *after, *["--wide"] * (n in WIDE))


def film(version, out):
    joined({version / n: (title, NOTES.get(n, "")) for n, title in PIECES.items()}, version, out)


def joined(pieces, folder, out):
    """One film of several scenes. pieces = the folder of each -> its title and the line under it."""
    import imageio_ffmpeg
    parts = []
    for scene_, (title, note) in pieces.items():
        parts.append(scene_ / "together.mp4")
        python("film/compose.py", "together", parts[-1], f"--scene={scene_}", f"--title={title}", f"--note={note}")
    listed = folder / "parts.txt"
    listed.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listed), "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
    print(f"{out}: {out.stat().st_size / 1e6:.1f} MB")
    from compose import smaller
    smaller(out)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    words = [a for a in sys.argv[1:] if not a.startswith("--")]
    options = dict(a[2:].partition("=")[::2] for a in sys.argv[1:] if a.startswith("--"))
    bare = ["--bare"] if "bare" in options else []
    version = JOB / ("without-skin" if bare else "with-skin")
    what = words[0] if words else ""
    if what == "run":
        run()
    elif what == "things" and "machine" in options:
        things(version, options["machine"], bare)
    elif what == "scene":
        scene(version)
    elif what == "film" and len(words) == 2:
        film(version, Path(words[1]).resolve())
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
