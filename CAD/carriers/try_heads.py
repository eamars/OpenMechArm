"""The hot tool with each of its two printheads: the arm takes it, prints with it and puts it back, and nothing touches (docs/developments_plans/ADR-007-hotend_feed).

    python CAD/carriers/try_heads.py                the Orbiter and the Rapido
    python CAD/carriers/try_heads.py Rapido         only this one

For each: the four ways of a tool change, in the skin; the printing job with its flat layers, its dome and its leaning rings; and what the tool weighs.
The tube beyond its hold hangs free and is not in it. The two ways between the holder and a print need a sliced one, from toolpath/generate.py.
"""
import contextlib
import io
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / p) for p in ("sim/apps", "sim", "CAD", "arm", "CAD/bought", "")]
import bought  # noqa: E402

HEADS = ("Orbiter", "Rapido")


def pick(name):
    """From here on this printhead is on the tool, in this program."""
    bought.HEAD = name if name in bought.OPTIONS else None


def change(name):
    pick(name)
    import tool_change as T
    lines, wrong = [], []
    joining = T.JOINING if T.PRINTED.exists() else []
    if not joining:
        lines.append("without the ways to and from a print: none is sliced here")
    for way in ("take hotend", *joining, "put back hotend"):
        bad, facts = T.check(T.MOTIONS[way](), way, "touched")
        wrong += [f"{way}: {b}" for b in bad]
        lines.append(f"{way}: nearest {facts['nearest_mm']} ({facts['nearest']})")
    return lines, wrong


def prints(name):
    pick(name)
    import printer
    said = io.StringIO()
    sys.argv = [sys.argv[0]]
    with contextlib.redirect_stdout(said):
        bad = printer.main()
    lines = [x.strip() for x in said.getvalue().splitlines()]
    return [x for x in lines if x.startswith("Verdict") or " pass" in x], [x for x in lines if "FAIL" in x] if bad else []


def weighs(name):
    pick(name)
    return sum(s["mass"] for s in bought.shapes({"hotend"}) if s["on"] == "J6") - sum(s["mass"] for s in bought.shapes(()) if s["on"] == "J6")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    names = sys.argv[1:] or list(HEADS)
    if set(names) - set(HEADS):
        print(f"There is {', '.join(HEADS)}")
        return 2
    from workers import side_by_side
    bad = 0
    with side_by_side(min(4, 2 * len(names)), max_tasks_per_child=1) as pool:
        jobs = {n: [pool.submit(what, n) for what in (change, prints)] for n in names}
        for n, parts in jobs.items():
            parts = [p.result() for p in parts]
            wrong = [w for _, some in parts for w in some]
            bad += bool(wrong)
            print(f"{n}, {1000 * weighs(n):.0f} g with its tool plate: {'NOT GOOD' if wrong else 'good'}")
            print("\n".join(f"    {x}" for x in [x for lines, _ in parts for x in lines] + [f"WRONG: {w}" for w in wrong]))
    print("Verdict:", "FAIL" if bad else "pass, the arm works with each of them")
    return int(bool(bad))


if __name__ == "__main__":
    raise SystemExit(main())
