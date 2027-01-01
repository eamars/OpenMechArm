"""Parts as they once were, out of git: what the scenes tell of has been drawn anew since.  python old_parts.py"""
import subprocess
from where import PARTS, REPO
DAY = ("covers/J5-cover", "covers/base-front-cover", "covers/base-left-cover", "covers/base-rear-cover", "covers/base-right-cover", "covers/elbow-cover", "covers/forearm-cover", "covers/shoulder-cover", "covers/upper-arm-cover", "base/base-plate", "base/base-post-1", "base/base-top",
       "forearm/forearm", "forearm/forearm-end-wall", "shoulder/shoulder-bracket", "shoulder/upper-arm", "shoulder/upper-arm-key", "shoulder/upper-arm-lid", "shoulder/upper-arm-spacer", "wrist/tool-flange", "wrist/wrist-bracket-1", "wrist/wrist-bracket-2")
OLD = [("89a6a076", "CAD/wrist/wrist-bracket-2.step", "old-wrist-bracket-2.step"),                                       # scene 3: the first one on record
       *[("d773397a", f"CAD/{f}.step", f"day/{f.split('/')[-1]}.step") for f in DAY],                                 # scene 4: the arm of 23 December 2026
       ("d773397a", "arm/arm.toml", "day/arm-boxes.toml"), ("d8291951", "arm/arm.toml", "day/arm.toml"), ("d8291951", "arm/joints.toml", "day/joints.toml"),      # the same arm typed in as boxes, and the commit that threw the boxes away
       *[("e0748c6d~1", f, f"before/{f.split('/')[-1]}") for f in ("CAD/skin/shoulder-body.step", "CAD/carriers/T-board-carrier-shoulder.step", "Hardware/cables/shoulder-bracket.step", "Hardware/cables/shoulder-bracket-plugs.step", "Hardware/cables/shoulder-bracket-plugs-2.step", "Hardware/cables/laid.json")],      # scene 8: the shoulder before it was turned round
       *[("0de71d91", f"CAD/wrist/{f}.step", f"oldlock/{f}.step") for f in ("lock-ring", "tool-flange")]]                # scenes 10 and 11: the lock with its latch and nine springs
def fetch():
    for commit, path, name in OLD:
        f = PARTS / name
        if not f.exists(): f.parent.mkdir(exist_ok=True); f.write_bytes(subprocess.run(["git", "show", f"{commit}:{path}"], cwd=REPO, capture_output=True, check=True).stdout)
if __name__ == "__main__": fetch(); print(len(OLD), "old parts in", PARTS)
