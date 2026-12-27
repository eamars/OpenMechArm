# ADR-010: what follows from a design, and how it follows by itself

**Status:** open. Options with a recommendation; nothing is built.
**Closed when** a part names all that follows from it, one command brings what can follow, and a change planted in one part is found in each kind of made thing.

**What started it (owner, 2026-12-28):** "when one design is changed, I want agents to be able to track its downstream items, update the artifacts automatically if possible."

## The short answer

- **Our own records, written by the scripts as they run.** Whoever makes a picture, a page or a STEP file notes by itself what it read and what it wrote. Nobody keeps a list. Read backwards, the same notes answer "what follows from this part?".
- **`behind.py` stays the one place to ask.** It learns two more things: `python behind.py "wrist bracket 2"` names what is made from that part, and `python behind.py make` makes again what can be made without Fusion and without a look, and lists the rest.
- **The pictures stay in git, with 256 colours.** They look the same and weigh 37 % of what they do now.

## What is there, and what is not

`python behind.py` asks seven kinds of made things whether they still belong to the arm. Each area has a record of its own for that, and they are good: they know that a comment in a script changes no part. Four things are missing:

| Missing | How much of it |
|---|---|
| Pictures of the pages, which no check holds against the arm | 88: 73 in `docs/pictures`, 15 in the ADRs' folders. For 62 of them no script even names the file |
| The way forward, asked before a part is changed | everywhere |
| One command that makes again what is behind, in the right order | everywhere |
| The figures in the README and the pages | everywhere |

**It happens already.** Four pictures were made again as a trial, in 33 seconds. Three were the same. The fourth, `docs/pictures/lock-switch.png` on the [mechanics page](../../mechanics.md), shows the tool flange and the bridge of the lock's switch as they were until 27 December: both were redrawn seven hours after the picture was made, and nothing noticed.

## How the scripts note it themselves

Python tells a program of every file that is opened. So a small program runs the script, listens, and writes down which files of the repo were read, which were written, and the command. Tried on two scripts that make four pictures:

- **It finds all by itself:** each had read about 140 files, 73 of them STEP files, among them some that nobody would have put on a list.
- **STEP files are read by a library that Python does not hear.** That is at four places in the repo, and each gets one line.
- **It cannot get out of date:** a script that begins to read another file has itself changed, and it is in its own record.
- **It is too careful by itself.** Of the last 150 commits, 26 and 24 touched something that the two scripts had read, but only 5 a STEP file. Most would have been false alarms. Two things mend that. Where an area has its own finer mark, that one counts. Otherwise the picture is made again, 12 to 21 seconds, and when it looks the same, the old one stays and only the note is renewed.

## 1. Where the links come from

| | What it gives | What it costs |
|---|---|---|
| **A. Our own records, noted while the scripts run** (recommended) | nothing is kept by hand; the seven records there are stay in use; both ways can be asked | a small program of our own; the scripts that run inside Fusion need a line each to say what they wrote |
| B. [doit](https://pydoit.org/dependencies.html), a tool in Python for such work | the right order, and only what has changed is run | what each thing is made from is written down for each, some 90 times by hand, or taken from A's records after all. It knows nothing of Fusion or of a picture that wants a look |
| C. [DVC](https://dvc.org/doc/user-guide/pipelines/defining-pipelines), made for data and models | the same, and it can keep large files outside git | the same lists by hand; a store of its own beside git, and the pages on GitHub show no picture that lies there |

**A,** because the owner's wish is about the links, and B and C want exactly those from us. Should the order of making ever get hard, B can be put on top of A's records.

## 2. What `make` does by itself

1. Makes again what is behind and needs neither Fusion nor a look, the first things first: STEP files, then the simulator's shapes, then pictures and pages.
2. Lays each picture that changed to the eye beside its old one in `out/`, and names it. A script cannot tell whether a changed picture is still a good one.
3. Lists what needs Fusion, with the command: the model, the tool paths, the films, the pictures of the tool change.
4. Commits nothing. Each area runs it for its own things, `python behind.py make mechanical`; before a push the master coordinator runs it for all.

## 3. The figures in the pages

A figure in a sentence cannot be made again by a script. But 35 of our 43 pages name scripts to run, and their figures mostly come from those. So when something that script reads has changed, the page is listed under "read again", and not under "behind": it is a hint, and says so. Nothing more is planned; filling figures in by script would make the pages hard to write.

## 4. The made pictures in git

Git's store holds 461 MB. 217 of them are the assembly manual's pictures: 826 versions, made again 22 times. A full making adds some 27 MB. Leaving out those that did not change would save only 7 %, as a changed arm shows in most of them.

| | What it gives | What it costs |
|---|---|---|
| **a. PNG with 256 colours** (recommended) | 37 % of the weight; the names stay, and every page shows them as before | one line where the manual's pictures are written, which is making's |
| b. As it is | nothing to do | some 27 MB each time |
| c. [Git LFS](https://docs.github.com/billing/managing-billing-for-git-large-file-storage/about-billing-for-git-large-file-storage) | git's store stays small | a program that everybody who copies the repo has to have; GitHub gives 10 GB of downloads a month, then the pictures are blocked until the next |
| d. Pictures outside git, put up with each version | git's store stays small | between two versions the manual has none, or the wrong ones |

With it stays the rule there is: the manual is made again once before a push, not in between. What lies in the store already stays; to take it out would write the whole history anew.

## The order of building, if A is taken

1. The program that notes, and the pictures that Python makes. A picture without a note fails the check.
2. The question forward, for a part, a board or a cable.
3. `make`.
4. The makers in Fusion, a line each, as each is next used.
5. "Read again" for the pages.

Last, the proof: one part, one board and one cable are changed in a copy, and each kind of made thing says so.

## To decide

1. Our own records (A), or one of the tools?
2. The pictures with 256 colours?
3. Does each area run `make` for its own things, and the master coordinator for all before a push?
