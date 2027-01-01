"""For scene 6: one of ADR-003's faults as the simulator runs it, angles every 0.02 s: the plan, the board gone wrong without the second chip, and with it.  python fault.py"""
import sys, numpy as np; from where import PARTS, REPO as R
KEPT = PARTS / "fault.npz"; sys.path[:0] = [str(R / "docs/developments_plans/ADR-003-who_controls_what"), str(R / "sim")]
def kept():
    if not KEPT.exists(): import subprocess; subprocess.run([sys.executable, "-W", "ignore", __file__], check=True)
    return np.load(KEPT)
def run(a):
    import failures as f
    name, fault, watched, when = a; arm = f.Arm(start=f.HOME); board = f.Board(arm, watched=watched); arm.power(48.); arm.clock.run(2.2); assert board.set_up() and board.switch_on(), board.why; board.follow(f.swing); q = []; hit = None
    def go(s):
        nonlocal hit
        for _ in range(round(s / .02)):
            arm.clock.run(.02); q.append(np.array(arm.angles()))
            if arm.hit and hit is None: hit = (len(q) * .02, str(sorted(arm.hit)[0]))
    go(when)
    if fault: arm.hit.clear(); hit = None; f.watch_check.goes_wrong(board, *fault)
    go(5.5 - when); return name, np.array(q), hit
if __name__ == "__main__":
    import failures as f
    f.arm_model.meshes.parts(); [f.build.pc(p) for p in f.build.PROGRAMS]; W = 2.2
    with f.side_by_side(3) as pool: out = list(pool.map(run, [("plan", None, True, W), ("wrong", ("runs away", 1, 1), False, W), ("cut", ("runs away", 1, 1), True, W)]))
    np.savez(KEPT, when=W, **{n: q for n, q, _ in out}, hit=next(h[0] for n, _, h in out if n == "wrong"))
    for n, q, h in out: print(n, q.shape, "hit", h, q[0].round(0), q[int(W / .02)].round(0), q[-1].round(0))
