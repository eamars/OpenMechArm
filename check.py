"""Every check of the arm, in one command. They run side by side.

Run:  python check.py             the best part of an hour: the tool change alone is tried for half an hour or more (sim/change_check.py). The strength simulation runs only if a part changed or the copy is fresh
      python check.py -v          also shows each check's full output

It takes no other word. A check that this computer lacks the tools for is not tried, which its line says, and that is no fail.
A check's own program can be run alone; its first lines say what it does.
"""

from __future__ import annotations

import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "arm"))
from workers import starts  # noqa: E402

CHECKS = [
    ("the BOM has everything that is drawn, and counts right", ["arm/bom.py"]),
    ("every part is said to be ready to show, or why not", ["arm/ready.py"]),
    ("machining: sides, corners, drill reach", ["CAD/machining.py"]),
    ("goes together: overlaps, screws, keys", ["CAD/fit.py"]),
    ("no round post turns along with its screw", ["CAD/posts.py"]),
    ("every part gets to its place, step by step", ["CAD/manual.py", "ways"]),
    ("everything bought has its place, plugs come out", ["CAD/room.py"]),
    ("every joint turns to its limit and its stop", ["CAD/travel.py"]),
    ("the arm still goes together and turns with every size at the edge of its drawing", ["CAD/edges.py"]),
    ("the printed skin clears the arm, still and turning", ["CAD/skin/try_skin.py"]),
    ("wiring: fuses, heat, bores, wear", ["arm/wiring.py"]),
    ("every cable from pin to pin, and no plug does harm in a wrong socket", ["arm/cables.py"]),
    ("the cables as they lie: bends, clear of every part, as long as cut", ["Hardware/cables/check.py"]),
    ("our own boards: circuit, copper, room in the arm", ["Hardware/boards/check.py"]),
    ("every processor has the pins its firmware needs", ["Firmware/pins.py"]),
    ("the boards' programs build for their own chip", ["Firmware/build.py", "chip"]),
    ("the joints' zeros outlast a power cut", ["Firmware/control/kept_check.py"]),
    ("programs that work side by side take no memory they do not use", ["arm/workers.py"]),
    ("every picture on the pages has its maker, and is the one it made", ["arm/noted.py"]),
    ("the CAN lines: numbers, sizes, load", ["arm/buses.py"]),
    ("the control board's firmware on simulated joints", ["sim/bus_check.py"]),
    ("the watch: a wrong leader, broken gates, false alarms", ["sim/watch_check.py"]),
    ("no joint pushes harder than it should where it stands", ["sim/limits_check.py"]),
    ("the big joints find their zeros by their magnet marks", ["sim/marks_check.py"]),
    ("the arm finds its zeros by itself, up first, and waits where it should", ["sim/up_first_check.py"]),
    ("the arm gives way to a hand at its tool, and stands once it is let go", ["sim/lead_check.py"]),
    ("the touch probe sets new zeros fine, and only then jobs run", ["sim/fine_check.py"]),
    ("an arm made wrong measures itself, and works true after it", ["sim/measure_check.py", "worst"]),
    ("a brake that a person holds open, and what shuts it", ["sim/brake_check.py"]),
    ("our own boards on their line: silence, pictures in step, new programs", ["sim/boards_check.py"]),
    ("tools: known, wrong, loose, broken", ["sim/tool_check.py"]),
    ("what touches in a tool change is the drawn metal", ["sim/shapes_check.py"]),
    ("the arm changes its tools, also when something is wrong", ["sim/change_check.py"]),
    ("the arm led over HTTP, with nothing but its address", ["sim/serve_check.py"]),
    ("the page of the real arm, with nothing but two wires to the arm", ["sim/real_check.py"]),
    ("a whole print through planner, computer, control board and joints", ["sim/job_check.py"]),
    ("the emergency stop, each part broken in turn", ["sim/stop.py"]),
    ("the simulator has the arm that is drawn", ["CAD/match.py"]),
    ("strength: hand sums, screws, stops", ["CAD/loads.py"]),
    ("strength: stress simulation", ["CAD/fea.py"]),
    ("the tool mount holds a tool, and opens", ["CAD/tool_mount.py"]),
    ("the gripper: overlaps, keys, strength", ["CAD/gripper/try_gripper.py"]),
    ("every touch probe on its foot: fetched, used, put back", ["CAD/probe/try_probes.py"]),
    ("the hot tool with each printhead: taken, printed with, put back", ["CAD/carriers/try_heads.py"]),
    ("printed carriers: under their boards, stiff enough", ["CAD/carriers/try_carriers.py"]),
    ("stiffness at work", ["sim/dynamics.py", "stiffness"]),
    ("hard stops take a runaway", ["sim/dynamics.py", "stops"]),
    ("joints strong enough, stretched", ["arm/sizing.py"]),
    ("joints strong enough, 6000 poses", ["sim/dynamics.py", "loads"]),
    ("kinematics", ["arm/kinematics.py"]),
    ("simulation agrees, nothing touches", ["sim/check.py"]),
    ("reach", ["sim/reach.py"]),
    ("job: powder into ten shells", ["sim/apps/trickler.py", "ten"]),
    ("job: powder into the hopper", ["sim/apps/trickler.py", "hopper"]),
    ("job: printing", ["sim/apps/printer.py"]),
    ("job: changing tools", ["sim/apps/tool_change.py"]),
    ("job: finding the shells", ["sim/apps/shell_tray.py", "find"]),
    ("printing paths clear the growing print", ["toolpath/check.py"]),
    ("a pipe bent from upright to level is printed whole", ["toolpath/pipe.py"]),
]

# Four threads for the equation solver of the strength sums. Left alone it takes one for every core in each of them, while up to seven checks run side by side, and they wait for each other: the
# posts take 76 s with four and 145 with all. The verdicts are the same. It saves no memory, 19 GB either way for the posts. A check that is started by hand does not get this setting
# With starts() no check asks Windows what machine this is, of which programs die when it is as full as this makes it, and one that dies says where it stood: arm/workers.py
ENVIRONMENT = starts({**os.environ, "PYTHONIOENCODING": "utf-8", "MKL_NUM_THREADS": "4"})
LEFT = []                                                       # (time, GB) while the checks run
NOT_TRIED = 3                                                   # what a check ends with when this computer lacks what it needs. Its last line says what


def watch_memory():
    """How much memory Windows can still promise, all programs together. A program that is refused some dies wherever it stands, often without a word."""
    import ctypes
    now = (ctypes.c_uint64 * 8)()                               # its MEMORYSTATUSEX: first the size of it, fifth what is left
    while True:
        now[0] = ctypes.sizeof(now)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(now):
            LEFT.append((time.time(), now[4] / 2 ** 30))
        time.sleep(0.25)


def run(check, strength=None):
    if check[1] == ["sim/dynamics.py", "stiffness"]:
        strength.result()                                   # it reads what the stress simulation writes
    start = time.time()
    p = subprocess.run([sys.executable, *check[1]], cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENVIRONMENT)
    return p.returncode, p.stdout + p.stderr, time.time() - start, min((gb for t, gb in list(LEFT) if t >= start - 0.5), default=None)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if strange := [word for word in sys.argv[1:] if word != "-v"]:
        print(f"check.py does not know {' '.join(strange)}, so nothing was run. It takes -v, which shows each check's full output as well, or no word at all. Either way all {len(CHECKS)} checks run, the best part of an hour")
        return 2
    failed = not_tried = 0
    if sys.platform == "win32":
        threading.Thread(target=watch_memory, daemon=True).start()
    taken = subprocess.run([sys.executable, "CAD/meshes.py"], cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           env=ENVIRONMENT)                     # first, or the checks side by side would each do it
    if taken.returncode:
        print("FAIL  taking the drawn parts into the simulator\n" + taken.stderr[-800:])
        return 1
    with ThreadPoolExecutor(7) as pool:
        jobs = {}
        for check in CHECKS:
            jobs[check[0]] = pool.submit(run, check, jobs.get("strength: stress simulation"))
        for name, command in CHECKS:
            code, text, seconds, left = jobs[name].result()
            if code == NOT_TRIED:
                not_tried += 1
                print(f"{'-':<6}{name:<44}   not tried: {(text.strip().splitlines() or [''])[-1]}", flush=True)
                continue
            failed += code != 0
            print(f"{'pass' if code == 0 else 'FAIL':<6}{name:<44}{seconds:4.0f} s   python {' '.join(command)}", flush=True)
            if code != 0 and not text.strip():
                print(f"        it ended with exit code {code} and wrote nothing: it was ended from outside or died below Python", flush=True)
            if code != 0 and left is not None:
                print(f"        while it ran, Windows had {left:.0f} GB of memory left to promise at the least", flush=True)
            if "-v" in sys.argv[1:]:
                print(text)
            elif code != 0:
                lines = [line for line in text.splitlines() if "FAIL" in line and not line.startswith("Verdict")]
                print("\n".join("        " + line.replace("FAIL  ", "") for line in lines or text.splitlines()[-5:]))
    print(f"\n{len(CHECKS) - failed - not_tried} of {len(CHECKS)} checks pass{f', {not_tried} not tried' if not_tried else ''}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
