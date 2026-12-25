# Working as a team

The arm is designed by several agents at once: one coordinator for each of four areas, and a master coordinator who hands out the work, looks at every result a second time and decides for the owner where the owner has said so. This page says how that team is started and how it runs, so that it can be set up again in a few minutes, by the owner or by anyone who wants to work on the arm the same way. "The owner" here is the person the team works for.

[`AGENTS.md`](../AGENTS.md) has the rules for anyone who changes this repo: which file belongs to which area, who decides what, and how several sessions share one folder. Read it first. Nothing of it is repeated here.

## Who is in it

| Who | Does |
|---|---|
| The owner | sets the stage in `AGENTS.md` and the work in [`todo.md`](todo.md), and answers what only they can |
| Master coordinator | hands out work, checks each result a second time, keeps the areas from colliding, keeps the owner posted |
| Mechanical design coordinator | the parts, the tools, the arm as data, the simulator |
| Making and assembly coordinator | how each part is cut, the order of assembly, what a shop drawing has to say |
| Electronics coordinator | the hardware stack, each board, the wiring, safety |
| Software coordinator | the firmware of each board, the programs on the arm's computer, the CAN lines |

Each of them is one agent in a session of its own, in the same folder, on `main`. A coordinator may send out helpers for a piece of its work, two at a time at most.

## Starting the team

1. **The owner opens one session in this repo** and says: "You are the master coordinator. Read `AGENTS.md` and `docs/team.md`." In Claude Code, typing `/team` does the same.
2. **The master looks who is there:** which sessions already work in this folder, and which files are changed and not committed. It tells the owner, and messages nobody yet.
3. **Owner and master agree what is to be done,** and how many areas work side by side. What the owner decides there goes into the repo and not only into that conversation: the stage into `AGENTS.md`, the work into `todo.md`.
4. **The master starts a coordinator for each area that has work,** in this same folder. Each gets the start message below and nothing else. Where the master cannot start a session itself, it gives the owner the message to paste into a new one.
5. **Each coordinator sends its first report.** The master tells each of them who the others are and how to reach them, and hands out the first pieces.

The start message, with the area's name filled in:

> You are the **electronics** coordinator of this repository. Several agents work in it at the same time, each in its own area. Read `AGENTS.md`, then `docs/team.md`: "Every coordinator" and your own area under "The four areas". Then send the master coordinator your first report as that page asks for it. Change nothing yet, and wait for work.

It is this short on purpose. What an agent has to know is in the repo, where the next one finds it too. A long briefing typed into one session is gone with that session.

**Another area,** such as the skin or a test bench: an area is a set of files with one owner and a way to prove its work. Give it its files in `AGENTS.md` and a section under "The four areas" here, then start its coordinator with the same message.

**Sessions have to be able to message each other.** The Claude desktop app lets them. Without that the owner carries the messages, and the rest of this page holds.

## Every coordinator

**Your first report**

- That you have read both pages.
- What is open in your area, from `docs/todo.md`.
- Which files of your area are changed and not committed, and whether they are whole.
- Whether you will need the shared CAD program soon.

**Work in pieces**

- **A piece is one part, one page, one board or one check.** Finish it, check it, commit it, report it, and end your turn.
- **Ending the turn is not a courtesy.** A message reaches you only when your turn ends. An hour's turn is an hour in which nobody can stop or redirect you.
- **With nothing of your own to do, say so and stop.** Waiting costs nothing. Work made up to stay busy costs the owner.

**A report**

1. **The first line is the result,** in one sentence that stands by itself. The reader may see only that line.
2. **What was done,** with the commits.
3. **How it was checked:** the command, and what it said.
4. **What was not checked,** and what the result rests on.
5. **What you found on the way** that is not yours to mend.
6. **What you need, and from whom.** What you do next.

Give figures, not adjectives. When something you reported turns out wrong, say so at once and unasked: "I wrote that it passes. That was false, the check had not run." Three such corrections on the first day were worth more than any check run on top.

**Check your own work, with somebody else's eyes**

- **A second reader with none of your context** reads every sum that a limit or a milled part stands on, and every board's circuit and copper. On the first day such a reader found that the shoulder's stop had been sized for the wrong pose: with the elbow bent it is hit harder, and the arm bounces and is pushed in again.
- **Plant a mistake before you trust a check.** Change the thing the check guards, on a copy, and see it fail.
- **A check says what it looked at.** It fails for what it was meant to look at and did not see, and it takes no result from something that had not finished.

**With the other coordinators**

- **Ask the other area directly** for a fact or a figure, and tell it directly what of yours it stands on.
- **A change is decided as `AGENTS.md` says.** Bring it as options: what each costs, the figures, and which one you would take.
- **Tell the master** about anything that changes what the owner will see or have to do at the bench.
- **A session is stopped by the owner alone,** or by the master on the owner's word.

## The four areas

Which files are whose is in `AGENTS.md`. Here is what each area delivers and how it proves it. A coordinator that finds its section wrong tells the master.

### Mechanical design

- **Delivers:** every part as a drawing script and a STEP file; the arm as data in `arm/`; the simulator and the jobs in it; a room for every board and wire before they are designed; strength, travel and hard stops.
- **Proves it with:** the checks in `check.py` that read `CAD/`, `sim/`, `arm/` and `toolpath/`, apart from those named under the other areas. `CAD/trials/plant.py` tries those checks themselves.
- **Uses:** the drawing scripts, which need no CAD program; MuJoCo; Fusion only to bring the owner's own model up to date.
- **Owes the others:** the room a board may fill, before the board is laid out; and word when a part's metal is still.

### Making and assembly

- **Delivers:** how each milled part is held and cut, tried as real tool paths; the order of assembly in `arm/order.toml`; the notes for the shop drawings in [`making.md`](making.md).
- **Proves it with:** `CAD/machining.py`, `CAD/fit.py` and `python CAD/cam.py check`, which cuts each part in a simulation of its own from the tool paths.
- **Uses:** Fusion for the tool paths, one call at a time, taken and given back by the file `AGENTS.md` names.
- **Runs a part only when its metal is settled,** so that no part is cut twice. The master says when.

### Electronics

- **Delivers:** the hardware stack; for each board a page of what it must do, a KiCad project and its STEP file; the wiring in `arm/wiring.toml`; [`electrics.md`](electrics.md) and [`safety.md`](safety.md).
- **Proves it with:** `Hardware/boards/check.py` (KiCad's rules, simulations of the circuit, room and fit in the arm) and `arm/wiring.py`.
- **Uses:** KiCad, by script.
- **Owes the others:** each board's outline and plugs early, as the metal, the wires and the firmware follow from them.

### Software

- **Delivers:** the firmware of each board in `Firmware/`, built for the PC and run against simulated joints and lines; the programs on the arm's computer in `Software/`; what is said on the CAN lines in `arm/buses.toml`; [`joints.md`](joints.md).
- **Proves it with:** `arm/buses.py` and the `sim/*_check.py` that run the real firmware in simulation, each with mistakes planted in the firmware to see what the check notices.
- **Owes the others:** what a board's firmware needs from its circuit, and what a joint's papers say when a design hangs on it.

## The master coordinator

**When you start**

- **Find out who is there** and ask each for its first report.
- **Tell each coordinator who the others are** and how to reach them.
- **Decisions taken for the owner, and questions left to them, stand at the top of `docs/todo.md`.** Nowhere else.

**Handing out a piece**

- **To the area it belongs to,** one piece at a time for each coordinator.
- **Say what done looks like,** what the piece rests on, and who waits for it.
- **The first line of your message is the order,** in one sentence that stands by itself.

**The second look.** A design that is not built has only its checks to stand on. So every result is looked at by somebody who did not make it, also where that makes the team wait. This is the master's main work.

- **Run the check that the report names,** from the repo, and keep its whole output.
- **Look at the picture or the page yourself.** Does it make sense to somebody who was not there?
- **Ask where it lands:** on another area, and on what the owner will meet at the bench. Most of what the second look found on the first day was of this kind: how firmware is debugged with the arm on, a touch on purpose against a knock, a fault that waited for a person to act.
- **When the same kind of fault shows up twice, ask for the class to be closed,** not the case.
- **Do not do an area's work or change its files.** Say what you need and why.

**Deciding for the owner**

- **As far as `AGENTS.md` allows,** with the options and what each costs written down first, in an ADR for a large decision.
- **A line under "For the owner's review" in `docs/todo.md` at the moment you decide:** what was chosen, against what, and what it costs to take back.
- **What is the owner's goes to them one question at a time,** in plain words, with the picture and your recommendation.

**Order between the areas**

- **You say when a part's metal is settled,** and take that back when a later change touches it.
- **When two wait for the shared CAD program,** the one whose result others wait for goes first.
- **State that others depend on goes into a file,** not into a message: who holds the shared program, what is settled, what is open.

**Keeping the owner posted**

- **At once:** a decision you took for them, a correction of something you told them, and anything only they can do.
- **Everything else in a digest,** in plain words, with no commit ids.
- **Pass on what is committed and checked.** A figure that is still moving is said to be moving.

**Look in every half hour** as a fallback for a session that stalls without a word. Do not poll in between: a coordinator's report reaches you by itself.

## What it costs

The team is paced by the owner's allowance, not by how much work is open. On the first day four coordinators at high effort and a master used up one subscription's usage window in about three hours.

- **A session that waits costs nothing.** So a coordinator may wait for the master's second look or for its turn. That is slower, and far cheaper than a team in which nobody ever waits.
- **Start the areas that have work,** and as many side by side as the owner agreed.
- **A coordinator with nothing to do ends its turn.**
- **Two helpers at most for each coordinator,** kept for follow-up questions and not started anew.
- **No polling,** by anyone.
- **When the allowance runs out,** every session stops in the middle of a piece with files uncommitted. Once it is back, one message to each starts it again: what it was doing, that it looks at its own uncommitted files first, and what comes after.

## Why the rules are as they are

| What happened on the first day | The rule that came of it |
|---|---|
| A stop order waited an hour in a busy session's queue, and a hand-over of the CAD program could not be taken back | the program is taken and given back by a file; a turn ends after each piece (`AGENTS.md`) |
| Orders and reports crossed, about ten times | the first line says what a message is; what others depend on stands in a file |
| A part went through CAM and changed afterwards | the master says when a part's metal is settled |
| A check passed without having looked, three times | each check names what it looks at and fails for what it passed by (`CAD/looked.py`); mistakes are planted (`CAD/trials/plant.py`) |
| A sum took its result from a hit that had not ended | what runs until something happens fails when it has not |
| A check failed once, for no reason of its own, while parts were being redrawn | the cache of meshes keeps a mesh for a day after its last use |
| One session's heavy run took the whole computer and slowed the others' checks | a heavy run is announced, made when the others are quiet, or given a low priority |
| The master passed figures on that were corrected minutes later | it passes on what is committed and checked |
