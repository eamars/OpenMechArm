# Working on this repository

OpenMechArm: a 6-axis arm with its tools, its boards and its software, all in this one repo. [`README.md`](README.md) says what the arm is and how to run the checks. [`docs/todo.md`](docs/todo.md) is the one list of what is open. This page is for any agent about to change something here. [`docs/team.md`](docs/team.md) says how a team of agents is started and how it works together.

## The stage (owner, 2026-12-25)

- **Design, simulation and verification; the six joints are ordered (owner, 2026-12-30).** Nothing else is ordered, and orders are the owner's. What is ordered stands in `BOM.csv`, in its column `state`. A change that would ask for another joint than those ordered is the owner's to decide.
- **Nothing is final.** Earlier work may be changed where it has to fit.
- **Hardware first (owner, 2026-12-26).** Motors, metal and boards take long to arrive, so their design is settled before software is polished. Software at this stage drives the simulated arm and gives a simple way to control it. Safety is designed into the hardware; software security and polish wait until the owner takes them up.
- **Conventional control first (owner, 2026-12-28).** Training on the arm's recordings is three to six months away at the least, and large models will want a dedicated computer beside the arm, not the Jetson. So the arm is first made to work under conventional control. What is recorded for training stays as designed; where large models run is not a question for this stage.
- **One revision at a time (owner, 2026-12-28).** A decision that changes the architecture is recorded when it is taken and goes into the design after the current iteration, as one change across all areas, so that no design holds parts of two revisions. Until then it is studied, not drawn. What waits for the cut is in `docs/todo.md` and in its ADR.
- **Not designed to tolerate failure (owner, 2026-12-29).** A part that fails is seen and replaced; that is what the arm's repairability is for. A way of failing is weighed as in a DFMEA: how bad it is, how likely, and whether one would see it. Most get no guard. A guard, a threshold, a second part or a self-test is added only where that weighing asks for it: for what hurts a person, what burns, or what is silent and costly. Readers and what-ifs look for what is wrong while everything works. v2 is there to take over-engineering out, not to add to it.
- **Core first, polish apart (owner, 2026-12-29).** The owner pays for the usage. A task is first brought to work end to end and landed. What refines it is listed as polish in `docs/todo.md` and begun only once the master coordinator releases it: one small item a turn, each landed whole, so that polish can be stopped or paused at any moment.
- **What the owner rejected or parked stays so:** [`docs/looks.md`](docs/looks.md), and "Parked by the owner" in `docs/todo.md`.

## Where things go

Four areas work here: **mechanical design**, **making and assembly** (DFM, DFA, CAM), **electronics** and **software**. Each file belongs to one of them.

| Where | What | Area |
|---|---|---|
| `arm/` | the arm as data: joints, wires, bought parts, order of assembly | by file, below |
| `CAD/` | metal and printed parts, tools, the tool rack: sizes, drawing scripts, STEP files, checks | mechanical |
| `Hardware/vendor/` | EYOU's own files | nobody changes them |
| `Hardware/boards/<board>/` | one KiCad project per board, what the board must do, its STEP file | electronics |
| `Hardware/cables/` | the arm's cables as solids, laid as they lie: the script that lays them, each section's STEP files, their check | electronics |
| `Firmware/<board>/` | the firmware of each board that has a processor; `Firmware/shared/` once two boards need the same code | software |
| `Software/` | what runs on the arm's computer | software |
| `sim/` | the simulator | mechanical; the simulated CAN lines, the boards on them and the `*_check.py` that run the firmware are software's |
| `moves/` | the engine that makes every motion of the arm, and the trial each has to pass before it is run | software |
| `film/` | films of the simulated jobs, rendered in Fusion | software |
| `toolpath/` | the slicer for curved layers | mechanical |
| `docs/` | one page per subject | the subject's area |
| `docs/developments_plans/ADR-NNN-title/README.md` | one folder for each architecture decision the owner takes, with what closes it | whoever writes it |
| `.claude/skills/team/` | what `/team` does in Claude Code: it makes a session the master coordinator and starts the others | the master coordinator |
| `.claude/skills/design-for-cnc/`, `design-for-assembly/`, `design-for-3dp/` | the owner's rules for milled parts, joints and printed parts, the last with its checker for printed parts; copies of the owner's own | nobody changes them but the owner |
| `tools/` | the script and the font that label the assembly manual's pictures, taken from the owner's OpenTrickler | making and assembly |
| `out/<area>/` | what scripts write. Not kept in git | each area its own |

- **`arm/` by file:** `arm.toml`, `joints.toml`, `bought.toml`, `held.toml` and the sums beside them are mechanical's. `order.toml` is making and assembly's, with `CAD/mill.py`, `CAD/machining.py`, `CAD/cam.py`, `CAD/cam_fusion.py`, `CAD/clampings.toml`, `CAD/sheet.py`, `CAD/printing.toml`, `CAD/drawing.py` and `CAD/drawings.toml`. `wiring.toml`, `wiring.py`, `cables.toml` and `cables.py` are electronics'. `buses.toml`, `buses.py` and `touches.toml` are software's, and so is `workers.py`, which starts the programs that work side by side and which every area's scripts use. `behind.py` at the root, `arm/follows.py` and `arm/noted.py` are software's too. A note in `arm/notes/` is written by a run through `noted.py` and committed by whoever made that run, with what it made.
- **`docs/` by page:** `electrics.md` and `safety.md` are electronics'. `joints.md` is software's. `making.md`, the pages on how each part is made in `making-sheets/`, the shop drawings in `drawings/` and the assembly manual in `manual/` are making and assembly's. `team.md`, `dfmea.md` and `requirements.md` are the master coordinator's. The other pages are mechanical's. `todo.md` is shared.
- **This page** is the owner's. The master coordinator keeps it for them; anyone else asks.
- **Nothing is entered twice.** `arm/` and `CAD/dims.py` are the source; CAD, simulator, boards, firmware and checks read from there. A board's own STEP file takes the place of its placeholder block.
- **A board is a folder, never a switch.**
- **A new folder appears with its first file.**
- **Before a part, a board or a cable is changed,** `python behind.py "<its name>"` names what is made from it, and whose each thing is. Without a name it says what is behind today.

## Who decides

- **A detail inside your own area:** you.
- **A change in another area's files, or one that undoes a recorded decision:** the master coordinator while the owner has set one up; otherwise the owner. Say what you need and why; the owning area makes the change.
- **Architecture:** while the design phase lasts, the master coordinator decides for the owner (owner, 2026-12-25, given when nothing was bought). Since the joints are ordered, a decision that would leave a bought part unused is the owner's own. The options and the criteria are written down first, in an ADR for a large decision. Each decision taken this way gets a line under "For the owner's review" in `docs/todo.md`; the owner reviews it later and may change it.
- **Orders, pushing, publishing:** the owner.

## Several sessions in one folder

All sessions work in the same checkout, on `main`.

- **Change only your own area's files.** Read anything.
- **End your turn after each finished piece,** a part or a page. A message from another session reaches you only when your turn ends, so a turn of an hour is an hour in which nobody can stop or redirect you.
- **Commit your own finished, checked files by name,** without asking. Never `git add -A` or `git add .`. Never stash, reset or check out over changes you did not make. Do not push.
- **Shared files** are `BOM.csv`, `README.md`, `check.py`, `docs/todo.md`, `requirements.txt` and `.gitignore`. Edit one and commit it in the same step, that file alone, with only complete lines in it. Never leave a shared file modified.
- **Fusion is one program for all.** One session at a time, one call at a time. Take it before your first call: `python -c "open('out/fusion-in-use.txt','x').write('<your area>')"`, which fails if another session has it; then wait and do other work. Give it back whenever you stop calling it for more than a few minutes: close your designs, then delete that file. The master coordinator says who goes first when two wait, and clears a file left by a session that is gone. Close each design you opened as soon as you are done with it, and leave none of yours open when you stop: an open design is what Fusion crashes with while the owner is away. Do not close a design that has changes you did not make; report it. Leave no throwaway design in it.
- **The owner opens the boards in KiCad and the whole arm's STEP file in Fusion to follow the work,** and changes nothing there without telling the session that works on it. So a file that such a program rewrote while it was open is not an edit of theirs. Leave it out of your commit and tell the area that owns it, which keeps it or puts it back. Nobody asks the owner about it.
- **One venv,** `.venv` at the root. A new package goes into `requirements.txt`. KiCad brings its own Python.
- **Run only your own area's checks while you work.** `check.py` at the root runs all of them but the CAM check, and takes the best part of an hour and every core: say so before you start it, or give it a low priority.

## Before a push

A push is the owner's to ask for, each time. Before it:

- **README and docs are up to date,** with no stale statement: checked against the latest decisions, against each other, and against what the repo holds.
- **The README reads as a project page,** not as a record of the work: no dated status, no "next", no who-said-what. What is open belongs in `docs/todo.md`.
- **The whole `check.py` ran in a clean copy of the commit that is pushed,** `git clone . <somewhere else>`, and that commit is the one pushed. The working folder holds other sessions' unfinished files, so a run there says nothing about what goes out.
- **The README's figures are those of that run,** with `-v`.
- **The assembly manual shows the arm that is pushed:** making and assembly makes its pages and pictures again from that commit (`CAD/manual.py`) and commits them once. Between pushes a manual older than the arm is no fault, and nobody else has to make it again.
- **The pages on how each part is made show the parts that are pushed:** making and assembly makes them again (`CAD/sheet.py`) and commits them once. That works only in the working folder, as the simulated cuts and Fusion's word on the printed parts lie in `out/`. `python CAD/sheet.py current` names a page that is older than its part, and runs in a clean copy. Between pushes an older page is no fault.
- **The shop drawings show the parts that are pushed:** `python CAD/drawing.py current` names a drawing that is older than its part, its words or the tolerances it uses, and runs in a clean copy. Making and assembly makes it again (`CAD/drawing.py`) and commits it once. Between pushes an older drawing is no fault.
- **Nothing is behind:** `python behind.py` names, area by area, what is older than the design it is made from. The master coordinator runs it with the whole check. Each area makes its own again; `python behind.py make <area>` does it for what needs neither Fusion nor a look. The pictures of the tool change, which Fusion draws, are settled once before a push, as the manual is.
- **Nothing in it identifies the owner or their devices.**
- **A new check has joined `check.py`,** and a new folder or script has its line in the README.

## Tools

- **Python:** `.venv\Scripts\python.exe`, set up as the README says.
- **KiCad 10.0.8:** `C:\Program Files\KiCad\10.0\bin` has `kicad-cli.exe` and KiCad's own Python with `pcbnew`.
- **Skills:** `design-for-cnc`, `design-for-assembly` and `design-for-3dp` hold the owner's rules for milled parts, joints and printed parts. This repo has a copy of each in `.claude/skills/`, and its checks use that copy. The owner keeps the originals; a copy here is replaced whole when they change, never edited.
