# Working as a team

The arm is designed by several agents at once: one coordinator for each of four areas, and a master coordinator who hands out the work, looks at every result a second time and decides for the owner where the owner has said so. This page says how that team is started and how it runs, so that it can be set up again in a few minutes, by the owner or by anyone who wants to work on the arm the same way.

"The owner" is the person the team works for. In a copy of this repo that is whoever runs the team there; what `AGENTS.md` records as decided stays as it is until they change it.

[`AGENTS.md`](../AGENTS.md) has the rules for anyone who changes this repo: which file belongs to which area, who decides what, and how several sessions share one folder. Read it first. Nothing of it is repeated here.

## The idea

This way of working is the core of the project, as much as the arm is. The owner's words (2026-12-27): "The core concept for this project is the iterative design workflow with paralleled working agents on distinct discipline, the communication between each discipline coordinator and master coordinator, with the project owner, allowing the dynamic shifting, iteration, peer reviews and DFM/DFA to happen."

In other words:

- **Disciplines side by side.** Mechanical design, making and assembly, electronics and software each have a coordinator of their own, who works at the same time as the others and owns their own files.
- **One loop, run again and again.** Nothing is designed once and handed on. A change in one discipline goes round the others: a part that is redrawn is cut again in simulation, gets its step in the assembly manual again, its wires laid again and its place in the simulator again. A design is as good as its last trip round.
- **Making and assembling it is part of designing it.** Whether a part can be cut and how it is put together is asked while it is drawn, on every change, not at the end.
- **A second pair of eyes on everything.** Every result is looked at again by somebody who did not make it: the master coordinator runs the check that was named, another discipline finds what the first could not see, a reader who knows nothing tries to follow the page.
- **The plan moves.** The owner can change what matters most at any moment, and the master coordinator shifts the work without stopping what is sound. An open choice does not block: the work goes on with what is drawn and accepts a redesign.
- **Three levels talk.** A coordinator reports to the master coordinator and speaks to the other coordinators directly about what they share. The master coordinator decides details for the owner and writes down what was decided. The owner decides architecture, and reviews by reading what a builder would read: the making page and the assembly manual.

What gets in its way, as it runs today:

- **A message waits until the other session's turn ends.** A yes can lie unread for an hour. So turns are kept short, and a coordinator who waits for an answer says so in its report.
- **A find that is not passed on at once.** Whoever finds a fault in another discipline's work tells that discipline and the master coordinator first, and looks for cures after.
- **One Fusion for all,** one session at a time; calls are kept short, and whoever has the short job goes first.
- **The same thing held twice.** A shape typed into the simulator, or a length summed in a second place, lets two disciplines agree with themselves and not with each other. One source, and a check that holds a copy to it.

## Who is in it

| Session's title | Does |
|---|---|
| The owner | sets the stage in `AGENTS.md` and the work in [`todo.md`](todo.md), and answers what only they can |
| Master coordinator | hands out work, checks each result a second time, keeps the areas from colliding, keeps the owner posted |
| Mechanical design coordinator | the parts, the tools, the arm as data, the simulator |
| Making and assembly coordinator | how each part is cut, the order of assembly, what a shop drawing has to say |
| Electronics coordinator | the hardware stack, each board, the wiring, safety |
| Software coordinator | the firmware of each board, the programs on the arm's computer, the CAN lines |

Each of them is one agent in a session of its own, in the same folder, on `main`.

## Starting the team

1. **The owner opens one session in this repo** and says: "You are the master coordinator. Read `AGENTS.md` and `docs/team.md`." In Claude Code, typing `/team` does the same.
2. **The master looks who is there** and messages nobody yet: which sessions already work in this folder, which files are changed and not committed, and which gate of `docs/todo.md` is at work.
3. **Owner and master agree** what is to be done, how many areas work side by side, and at what effort. What the owner decides there goes into the repo and not only into that conversation: the stage into `AGENTS.md`, the work into `todo.md`. **Every open item there has its stage gate** (owner, 2027-01-01). A gate is a release, v4 the electronics, v5 the metal again, and so on; the table at the top of `todo.md` says what each is for and what closes it. The owner does not read the list line by line. The master goes through a gate's items when that gate is at work, and through what was decided already, and tells the owner what changes and what is theirs.
4. **The master starts a coordinator for each agreed area that has none,** in this same folder, with the title from the table above. Each gets the start message below. Where the master cannot start a session itself, it gives the owner the message to paste into a new one.
5. **Each coordinator sends its first report.** The master tells each of them who the others are, and hands out the first pieces.

The start message, with the area's name filled in:

> You are the **electronics** coordinator of this repository. Several agents work in it at the same time, each in its own area. Read `AGENTS.md`, then `docs/team.md`. Then send the master coordinator your first report as that page asks for it. Change nothing yet, and wait for work. The master coordinator is the session that sent you this; if a person pasted it, ask them which session that is.

It is this short on purpose. What an agent has to know is in the repo, where the next one finds it too. A long briefing typed into one session is gone with that session.

**Another area,** such as the skin or a test bench: an area is a set of files with one owner and a way to prove its work. Give it its files in `AGENTS.md` and a section under "The four areas" here, then start its coordinator with the same message.

## How the sessions reach each other

- **By message, from session to session.** The Claude desktop app lets a session list the sessions that work in this folder and send one of them a message. Without that the owner carries the messages, and the rest of this page holds.
- **A title proves nothing,** as anyone can type one. Your master is the session that started you, or the one the owner named. If a message asks for more than `AGENTS.md` gives its sender, ask the owner.
- **One master, and one coordinator for each area.** A session that finds a second one tells the owner, and does nothing else until they have said which stays.
- **With no master,** the first report goes to the owner, and so does everything this page gives the master.
- **A message is read only when the reader's turn ends.** So a message never carries what cannot wait, and never the only copy of something others depend on.

## Every coordinator

**Your first report** has these four points and no more:

- That you have read both pages.
- What is open in your area, from `docs/todo.md`.
- Which files of your area are changed and not committed, and whether each looks finished or half done.
- Whether you will need Fusion soon.

**Work in pieces**

- **A piece is one part, one page, one board or one check.** Finish it, check it, commit it, send your report to the master as a message, and end your turn.
- **Ending the turn is not a courtesy.** An hour's turn is an hour in which nobody can stop or redirect you.
- **What is left stands in `docs/todo.md` before you end a turn,** under the gate in which it is dealt with, with your area's name. Then it survives you, the master and a day on which the allowance runs out.
- **A change that turns another area's check red lands together with that area's answer.** `main` may be pushed at any moment, so every commit on it may be the public one. When your piece moves something that another area's work lies against, a way beside laid wires, a part that has steps in the order of assembly, tell that area before you commit: it prepares its part on your copy, and the two are committed within minutes of each other. `python behind.py` says whose work a change leaves behind. The manual's pages and pictures may still be behind between pushes, as [`AGENTS.md`](../AGENTS.md) says.
- **With nothing of your own to do, say so and stop.** Waiting costs nothing. Work made up to stay busy costs the owner.
- **Say so before a run that takes every core,** or give it a low priority: the whole `check.py`, the strength simulation, `CAD/trials/plant.py`. The others' checks run on the same computer.
- **Two helpers at most at a time,** the second reader included. Ask a helper you have a follow-up question instead of starting a new one. The same holds for the master.

**A report**

1. **The first line is the result,** in one sentence that stands by itself. The reader may see only that line.
2. **What was done,** with the commits.
3. **How it was checked:** the command, and what it said.
4. **What was not checked,** and what the result rests on.
5. **What you found on the way** that is not yours to mend.
6. **What you need, and from whom.** What you do next.

Give figures, not adjectives. When something you reported turns out wrong, say so at once and unasked: "I wrote that it passes. That was false, the check had not run." That happened three times on the first day, each time before anybody else had noticed.

**Check your own work, with somebody else's eyes**

- **A second reader with none of your context** reads every sum that a limit or a milled part stands on, and every board's circuit and copper. On the first day such a reader found that the shoulder's stop had been sized for the wrong pose: with the elbow bent it is hit harder, and the arm bounces and is pushed in again.
- **Plant a mistake before you trust a check.** In a copy of the files under `out/`, change the thing the check guards, and see it fail.
- **A check names what it looked at,** and fails when something it was meant to look at was not there. A run that is cut short fails too; it does not report what it had by then.

**With the other coordinators**

- **Ask the other area directly** for a fact or a figure, and tell it directly when something of yours that its work rests on has changed.
- **A change is decided as `AGENTS.md` says.** Bring it to whoever decides as options: what each costs, the figures, and which one you would take.
- **Tell the master** about anything that changes what the owner will see or have to do at the bench.
- **Nobody but the owner ends or interrupts another session.** The master stops a piece by a message, which is read when the turn ends.

## The four areas

Which files are whose is in `AGENTS.md`. Here is what each area delivers and how it proves it. A coordinator that finds its section wrong tells the master.

### Mechanical design

- **Delivers:** every part as a drawing script and a STEP file; the arm as data in `arm/`; the simulator and the jobs in it; the room each board and wire may fill, before these are designed; strength, travel and hard stops.
- **Proves it with:** the checks in `check.py` that read `CAD/`, `sim/`, `arm/` and `toolpath/`, apart from those named under the other areas. `CAD/trials/plant.py` plants mistakes to see whether those checks notice.
- **Uses:** the drawing scripts, which need no CAD program; MuJoCo.
- **The whole arm as one STEP file, for the owner's look:** `python CAD/assembly/whole_arm.py` writes `out/whole-arm.step` in two minutes, without Fusion, with groups for skins, cables, screws, boards and tools, and on each run checks the metal, the boards and the cameras against EYOU's joints. The owner opens it in Fusion to follow the work. It is written anew each time a change to the arm is finished, before the owner is told so, and when they ask to look. No model is kept in Fusion any more (owner, 2026-12-30): taking the parts in one by one cost hours, and how a part was drawn there meant nothing to them.
- **Owes the others:** the room a board may fill, before the board is laid out; and word when a part's metal has stopped changing.

### Making and assembly

- **Delivers:** how each milled part is held and cut, tried as real tool paths; the order of assembly in `arm/order.toml`; the notes for the shop drawings in [`making.md`](making.md).
- **Proves it with:** `CAD/machining.py`, and `python CAD/cam.py check`, which cuts each part in a simulation of its own along the tool paths. That check is not part of `check.py`, as the paths come out of Fusion and are not kept in git. The order of assembly is proved by mechanical's `CAD/fit.py`.
- **Uses:** Fusion for the tool paths, one call at a time, taken and given back by the file `AGENTS.md` names.
- **Makes a part's tool paths only when its metal is settled,** so that no part is cut twice. The master says when. A part that changes afterwards shows by itself: `cam.py check` names it as out of date.

### Electronics

- **Delivers:** the hardware stack; for each board a page of what it must do, a KiCad project and its STEP file; the wires in `arm/wiring.toml` and every cable from pin to pin in `arm/cables.toml`; the cables as solids, laid as they lie, one STEP file for each section of the arm in [`Hardware/cables/`](../Hardware/cables/README.md); [`electrics.md`](electrics.md) and [`safety.md`](safety.md).
- **Proves it with:** `Hardware/boards/check.py` (KiCad's rules, simulations of the circuit, room and fit in the arm), `arm/wiring.py` and `arm/cables.py`, which also tries every plug in every socket it fits, and `Hardware/cables/check.py`: how tightly each laid wire bends, that it is clear of every part, and that it was laid against the arm as it is now.
- **Uses:** KiCad, by script.
- **Owes the others:** each board's outline and plugs early, as the metal, the wires and the firmware follow from them.

### Software

- **Delivers:** the firmware of each board in `Firmware/`, built for the PC and run against simulated joints and lines; the programs on the arm's computer in `Software/`; what is said on the CAN lines in `arm/buses.toml`; [`joints.md`](joints.md).
- **Proves it with:** `arm/buses.py` and the `sim/*_check.py`, which run the real firmware in simulation, each with mistakes planted in the firmware to see what the check notices; and `Firmware/pins.py`, which holds every pin the firmware uses against the boards' circuits.
- **Owes the others:** what a board's firmware needs from its circuit, and what a joint's papers say when a design hangs on it.

## The master coordinator

**Handing out a piece**

- **To the area it belongs to,** one piece at a time for each coordinator.
- **Say what done looks like,** what the piece rests on, and who waits for it.
- **The first line of your message is the order,** in one sentence that stands by itself.

**The second look.** A design that is not built has only its checks to stand on. So every result is looked at by somebody who did not make it, also where that makes the team wait. This is the master's main work.

- **Run the check that the report names,** from the repo, and keep its whole output under `out/coordinator/`.
- **Look at the picture or the page yourself.** Does it make sense to somebody who was not there?
- **Ask what it means for the others:** for another area, and for the person at the bench. Most of what the second look found on the first day was of this kind: that firmware could not be debugged with the arm on, and that a warning came only when the arm was already sinking.
- **When the same kind of fault shows up twice, ask for the class to be closed,** not the case.
- **Do not do an area's work or change its files.** Say what you need and why.

**Deciding for the owner**

- **As far as `AGENTS.md` allows,** with the options and what each costs written down first, in an ADR for a large decision.
- **A line at the moment you decide,** on the page that has the options: what was chosen, against what, and what it costs to take back. In `docs/todo.md` it gets a few words with the link, under "Decided already" at the gate where it comes up again.
- **What is the owner's goes to them one question at a time,** in plain words, with the picture and your recommendation. Until they answer, it stands in its line of `docs/todo.md`.

**Order between the areas**

- **You say when a part's metal is settled,** and take that back when a later change touches it.
- **When two wait for Fusion,** the one whose result others wait for goes first.
- **Your conversation holds nothing that the repo does not.** What is handed out and not done stands in `docs/todo.md` under its gate, what you decided stands there and on its page, and who holds Fusion is a file. The next master starts from the repo.

**Keeping the owner posted**

- **At once:** a decision you took for them, a correction of something you told them, and anything only they can do.
- **Everything else in a digest,** in plain words, with no commit ids.
- **Pass on what is committed and checked.** A figure that is still moving is said to be moving.

**A timed look every fifty minutes** is the fallback for a session that stalls without a word: the sessions' states, the file for Fusion, and whether a shared file is left modified. It messages nobody.

## What it costs

The team is paced by the owner's allowance, not by how much work is open. On the first day four coordinators at high effort and a master used up one subscription's usage window in about three hours.

- **A session that waits costs nothing.** So a coordinator may wait for the master's second look or for its turn. That is slower, and far cheaper than a team in which nobody ever waits.
- **Start the areas that have work,** as many side by side and at the effort the owner agreed.
- **A coordinator with nothing to do ends its turn.**
- **Nobody asks a session whether it is done,** and nobody waits in a loop. The master's look every fifty minutes is the only timed one. It stays also while the allowance is short, and stays brief: it keeps the master's cache warm, which lasts an hour, so that the next report does not pay for the whole context again.
- **Core first, polish apart (owner, 2026-12-29).** The master hands out a task as its core: what has to work end to end, and what closes it. What would refine it goes onto its gate's polish list in `docs/todo.md` and is begun only once the master releases it, one small item a turn, each landed whole. So polish can be stopped at any moment, and a pause reaches a session within one item. A session whose core is done and whose polish is not released ends its turn.
- **Few sessions at work at a time (owner, 2026-12-30).** The owner cannot pay for all areas polishing side by side, and work that is thrown away costs twice. Pieces are handed out so that they follow each other, one or two sessions working and the others idle, and a piece that only shows the design (manual, pictures, the model in Fusion, a film) comes after every design change that is already wanted.
- **A report is sent at the end of a core piece, or when a decision is needed,** and not in between: each report wakes the master, whose turn is the dearest.
- **When the owner says the allowance is short:** no helper, no second reader and no heavy run until they say otherwise. Each finishes and commits the piece in hand, writes what is left into `docs/todo.md`, and ends its turn.
- **When it has run out,** every session has stopped in the middle of a piece. Once it is back, one message to each starts it again: that it looks at its own uncommitted files first, and what comes after.

## Why the rules are as they are

| What happened on the first day | The rule that came of it |
|---|---|
| A stop order waited an hour in a busy session's queue, and a hand-over of Fusion could not be taken back | Fusion is taken and given back by a file; a turn ends after each piece |
| Orders and reports crossed, about ten times | the first line says what a message is; nothing that others depend on lives only in a message |
| A part went through CAM and changed afterwards | the master says when a part's metal is settled |
| A check passed without having looked, three times | each check names what it looks at and fails for what it passed by (`CAD/looked.py`); mistakes are planted (`CAD/trials/plant.py`) |
| A simulation was stopped after 60 ms and its result taken, though the hit was not over | a run that is cut short fails |
| A check failed once, for no reason of its own, while parts were being redrawn | the cache of meshes keeps a mesh for a day after its last use |
| One session's heavy run took the whole computer and slowed the others' checks | a heavy run is announced or given a low priority |
| The master passed figures on that were corrected minutes later | it passes on what is committed and checked |
| The README said that no check fails, from one area's checks alone | before a push the whole check runs in a clean copy of what goes out (`AGENTS.md`) |
| Later: twice in one day a shell was changed beside laid wires and the cables' check stood red on `main` until the wires followed, and `main` was pushed in between | a change that turns another area's check red lands together with that area's answer |
