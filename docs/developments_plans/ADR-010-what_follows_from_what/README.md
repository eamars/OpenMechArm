# ADR-010: what follows from a design, and how it follows by itself

- **Asked:** How does one find out what has to be made again after a part of the arm has changed?
- **Came out:** `python behind.py "<part>"` names it in ten seconds, and `behind.py make` makes again what needs neither Fusion nor a look. The scripts note by themselves what they read and wrote, so nobody keeps a list. The figures on the pages came later: [ADR-020](../ADR-020-one_source_for_documents/README.md).
- **When:** 2026-12-28
- **Subject:** How we work

**Status:** closed, 2026-12-28. Decided by the master coordinator: our own records, pictures with 256 colours, and each area makes its own things again. Before a push the master coordinator runs `python behind.py` with the whole check; git prints nothing by itself. Built and tried on three real changes: steps 1 to 4 below. Step 5 is left out, for the reason given there.
**What closed it:** a part names all that follows from it, one command brings what can follow, and a change planted in one part is found in each kind of made thing.

**What started it (owner, 2026-12-28):** "when one design is changed, I want agents to be able to track its downstream items, update the artifacts automatically if possible."

## The short answer

- **Our own records, written by the scripts as they run.** Whoever makes a picture, a page or a STEP file notes by itself what it read and what it wrote. Nobody keeps a list. Read backwards, the same notes answer "what follows from this part?".
- **`behind.py` stays the one place to ask.** It learns two more things: `python behind.py "wrist bracket 2"` names what is made from that part, and `python behind.py make` makes again what can be made without Fusion and without a look, and lists the rest.
- **The pictures stay in git, with 256 colours.** They look the same and weigh about a third of what they do now.

## What is there, and what is not

`python behind.py` asks seven kinds of made things whether they still belong to the arm. Each area has a record of its own for that, and they are good: they know that a comment in a script changes no part. Four things are missing:

| Missing | How much of it |
|---|---|
| Pictures of the pages, which no check holds against the arm | 88: 73 in `docs/pictures`, 15 in the ADRs' folders. For 62 of them no script even names the file |
| The way forward, asked before a part is changed | everywhere |
| One command that makes again what is behind, in the right order | everywhere |
| The figures in the README and the pages | everywhere |

**It happens already.** Four pictures were made again as a trial, in 33 seconds. Three had changed so little that one has to look for it. The fourth, `docs/pictures/lock-switch.png` on the [mechanics page](../../mechanics.md), shows the tool flange and the bridge of the lock's switch as they were until 27 December: both were redrawn seven hours after the picture was made, and nothing noticed.

## How the scripts note it themselves

Python tells a program of every file that is opened. So a small program runs the script, listens, and writes down which files of the repo were read, which were written, and the command. Tried on two scripts that make four pictures:

- **It finds all by itself:** each had read about 140 files, 73 of them STEP files, among them some that nobody would have put on a list.
- **STEP files are read by a library that Python does not hear.** That is at four places in the repo, and each gets one line.
- **It cannot get out of date:** a script that begins to read another file has itself changed, and it is in its own record.
- **It is too careful by itself.** Of the last 150 commits, 26 and 24 touched something that the two scripts had read, but only 5 a STEP file. Most would have been false alarms. Two things mend that. Where an area has its own finer mark, that one counts. Otherwise the picture is made again, 12 to 21 seconds, and when it looks the same, the old one stays and only the note is renewed.

## What an agent types, and what it reads back

Before it changes a part, a board or a cable, by the name everybody uses: `python behind.py "wrist bracket 2"`. It reads back where the part is changed, and each thing that follows, with the command and the area whose it is, in five groups:

| Group | What stands there for wrist bracket 2 |
|---|---|
| By a command | its STEP file; the STEP files of all screws and bought parts; its shop drawing, once it has one; the assembly manual, with the step that fits it and how many pictures show it |
| In Fusion | its tool paths and then its page for the shop; the file of the arm's model that it stands in |
| By a person or an agent who looks | the 13 laid cables that lie against it, by name; the three pages that name it |
| Pictures that may not show it | those whose script reads the whole arm |
| Pictures that no script has noted | two, and the diagrams drawn by hand |

The first three are what is made from this part. They are kept short and have to be true. The fourth may be long: it costs a minute to make them all again, and one that looks the same stays as it is.

**No area's rules are written down a second time.** `arm/follows.py` changes the part's file in its own memory only, and asks each area's own mark whether it is another one now. What answers yes follows. Three areas have no such mark, and are asked in their own way: the assembly manual which steps place the part and which pictures show it, the laid cables which of them have nothing nearer beside them, and the model which of its files holds it.

**How long it takes:** ten seconds. When the arm's data has changed since it was last asked, all but the manual's line comes after half a minute, and that line after two.

Without a name `behind.py` says what is behind, as before.

## What cannot follow by a command, and why

| What | Why not |
|---|---|
| The arm's model in Fusion, the films, the pictures of the tool change | Fusion draws them. It is one program for all sessions, and has to be taken and given back; a film takes it for an hour and more |
| Tool paths, and what comes after them: the simulated cut, the part's page for the shop | only Fusion makes the paths. How a changed part is held and cut is a judgement besides |
| The verdict on a printed part | its checker runs in Fusion |
| Cables whose way has changed | the script lays them, but does not always lay them well: electronics looks |
| A board, when a plug or a hole has to move | its tracks are a design of their own |
| Whether a picture that changed is still a good one | a part may have moved in front of what the picture is to show |
| Sentences and the figures in them | see "The figures in the pages" |

**By a command, without a look:** the STEP files of our own parts, the simulator's shapes, the parts list's check, and every page and picture that came out the same to the eye. **By a command, then a look at what changed:** the assembly manual and the pages' pictures that Python draws.

## Where the notes lie

In `arm/notes`, in git, one file for each run, all in one form: what was run, each file that it wrote and each that it read, with a mark by which a change is seen. A comment or a line end changes no mark. So a clean copy answers both questions, in a quarter of a second.

`python arm/noted.py <script> <its words>` runs a script and notes it. `python arm/noted.py` alone checks that every picture on the pages has its maker, and is the one that was made then.

**The 89 pictures:**

| | How many |
|---|---|
| Noted by the script that makes them. The README's picture of the arm, the skin's nine, the tool mount and the tool holder had none and got one | 24 |
| Drawn in Fusion, names and figures added by `film/lock.py` and `film/what_if.py`, noted through all their steps | 45 |
| Of a decision: the ADRs' own pictures. They show the arm as it was then, and stay so | 15 |
| Drawn by hand: the diagrams of the power and of the boards' budgets | 3 |
| Without a script in the repo: the touch probe and the gripper | 2 |

The last three kinds stand in `arm/notes/others.toml`, each with its reason. Nobody is told when the parts in the last two change, until each has a script.

## 1. Where the links come from

| | What it gives | What it costs |
|---|---|---|
| **A. Our own records, noted while the scripts run** (taken) | nothing is kept by hand; the seven records there are stay in use; both ways can be asked | a small program of our own; the scripts that run inside Fusion need a line each to say what they wrote |
| B. [doit](https://pydoit.org/dependencies.html), a tool in Python for such work | the right order, and only what has changed is run | what each thing is made from is written down for each, some 90 times by hand, or taken from A's records after all. It knows nothing of Fusion or of a picture that wants a look |
| C. [DVC](https://dvc.org/doc/user-guide/pipelines/defining-pipelines), made for data and models | the same, and it can keep large files outside git | the same lists by hand; a store of its own beside git, and the pages on GitHub show no picture that lies there |

**A,** because the owner's wish is about the links, and B and C want exactly those from us. Should the order of making ever get hard, B can be put on top of A's records.

## 2. What `make` does by itself

1. Makes again what is behind and needs neither Fusion nor a look, the first things first: STEP files, then the simulator's shapes and the pages for the shop, then pictures. A shop's page whose tool paths are not of the part any more is refused, with the reason.
2. Lays each picture that changed to the eye beside its old one in `out/`, and names it. A script cannot tell whether a changed picture is still a good one.
3. Then says what is left, of all areas: what needs Fusion, the manual, cables to be laid again.
4. Commits nothing. Each area runs it for its own things, `python behind.py make mechanical`. What follows in seconds lands with the change that left it behind; what belongs to another area is listed for that area. Nothing waits for a push, as the owner pushes when they like; only the manual is made once before one.

**Tried on a real change** in a copy: wrist bracket 2 was made 1 mm shorter in `CAD/dims.py`. One command drew it, wrote the screws' files anew and ran the scripts of all pictures, and every picture that looked the same stayed. What was left was what `behind.py "wrist bracket 2"` had foretold: the model's file, the tool paths, the page for the shop, the manual, and two of the 13 cables it had named. Nothing else came up.

## 3. The figures in the pages

A figure in a sentence cannot be made again by a script. But 35 of our 43 pages name scripts to run, and their figures mostly come from those. So the question for one part names the pages in which it stands, as "read them again". Nothing more is planned; filling figures in by script would make the pages hard to write.

## 4. The made pictures in git

Git's store holds 461 MB. 217 of them are the assembly manual's pictures: 826 versions, made again 22 times. A full making adds some 27 MB. Leaving out those that did not change would save only 7 %, as a changed arm shows in most of them.

| | What it gives | What it costs |
|---|---|---|
| **a. PNG with 256 colours** (taken) | about a third of the weight; the names stay, and every page shows them as before | one line where the manual's pictures are written, which is making's |
| b. As it is | nothing to do | some 27 MB each time |
| c. [Git LFS](https://docs.github.com/billing/managing-billing-for-git-large-file-storage/about-billing-for-git-large-file-storage) | git's store stays small | a program that everybody who copies the repo has to have; GitHub gives 10 GB of downloads a month, then the pictures are blocked until the next |
| d. Pictures outside git, put up with each version | git's store stays small | between two versions the manual has none, or the wrong ones |

How the 256 colours are chosen matters. Pillow's own way turned small coloured things another colour, up to 18,000 points in one picture; without mixing them point by point, soft light on a table broke into rings. `light` in `arm/noted.py` does both, and the manual's script can use the same.

With it stays the rule there is: the manual is made again once before a push, not in between. What lies in the store already stays; to take it out would write the whole history anew.

## The order of building

1. The program that notes, and the pictures that Python makes. A picture without a note fails the check. **Built.**
2. The question forward, for a part, a board or a cable. **Built.**
3. `make`. **Built.**
4. The pictures that Fusion draws. **Built.** They come about in three steps with files in `out/` between them: the simulated arm, the scene, and Fusion's own drawing. Each step keeps what it was made from, and the next takes it over.
   - **Fusion is only needed when something changed that it draws.** A block that is the same as before keeps its file. On the day it was built the T board changed after the drawings: all 45 pictures followed in 13 minutes on a full machine, without Fusion.
   - **They have a row of their own,** to be settled once before a push, as the manual. The simulated arm reads over 200 files, so nearly every change leaves them behind by name, and hardly one can be seen in them.
   - **A mark says no more than it can:** steps that have read two different states of one file are not noted, and drawings of an older block are refused.
   - The model, the tool paths and the prints' verdicts had marks of their own already. Films are not kept in git.
5. "Read again" for the pages. **Left out.** Nearly every script reads `CAD/dims.py`, so after each change the list would name nearly every page, and nobody would read it. Asked for one part, `behind.py` names the pages in which that part stands: that list is short.

Last, the proof: one part, one board and one cable are changed in a copy, and each kind of made thing says so. **Done:**

| Changed for real | What was behind then | Had the question named it before? |
|---|---|---|
| wrist bracket 2, 1 mm shorter | STEP files, the model's file, tool paths, the page for the shop, the manual, 2 laid cables | all of it |
| the T board, by its new layout with sockets | STEP files, the model's file, the manual, 6 laid cables | all of it, but one cable was hidden behind "and 15 more". The lists give every name now |
| the drawn way of the tap to J1, 1.5 mm aside | the cable as it is laid, 21 STEP files, the pictures that Python makes | only the cable. The question looked for a cable in `arm/cables.toml` alone, and its way is in `arm/bought.toml` with the bought parts. It looks in both now, and names all of it |

What the question names is more than what a change then leaves behind: it cannot know how far the change goes. Wrist bracket 2 had 13 cables named, and 2 had to be laid again.
