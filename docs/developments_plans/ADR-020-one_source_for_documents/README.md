# ADR-020: one source of truth for the documents

- **Asked:** How do the documents stay true when the design changes, and how is an old study found again?
- **Came out:** Five rules, such as one home for each subject. A figure links to its source, and `python behind.py` names it once the two differ. Decisions and studies are not kept true; an index made from their heads finds them by their question.
- **When:** 2026-12-31
- **Subject:** How we work

**Status:** decided, 2026-12-31, by the master coordinator for the owner, who reviews it. Built the same day: the comparison and the index ([`arm/pages.py`](../../../arm/pages.py)). The clean-up of the pages is left.
**Closed when** `python behind.py` names a figure on a page that is not what its source says any more, the index of decisions and studies is made by a command, and the clean-up of the pages has gone by the five rules below.

**What started it (owner, 2026-12-31):** "consider how to make the single source of truth for documents too, similar to your dependency tree, and our previous design for single sourced arm model, and single sourced motion generator/slicer."

## The short answer

**Five rules, and a small program for the one that a program can keep.**

1. **Each subject has one home.** The table of pages in the [README](../../../README.md) says which. Every other page links there in a few words and does not tell it again.
2. **What is open stands in [`todo.md`](../../todo.md) and nowhere else.** No page says "not yet" or "is being written".
3. **A figure that is told a second time, or that a person acts on, is a link to where it comes from:** a value in `arm/`, or the script that prints it. `behind.py` compares the two and names only the figures that are different now.
4. **Whoever writes what a program or a circuit does names the check that shows it.** If there is none, the sentence goes, or the check is written.
5. **Decisions and studies are not kept true.** They show what was known on their day. Each says at its head what was asked, what came out and when, and an index made from those heads finds it by its question.

## What went stale, counted

A review and its corrections found ten old or untrue things on the pages in one day, 2026-12-31. They say what a remedy has to do:

| What was wrong | How it came about | Which rule stops it |
|---|---|---|
| Three protections on the safety page that no program has | written before there was a program, and nobody asked what shows them | 4 |
| 24 V at the tool mount, where v2 has 48 | told on a page that is not its home | 1 |
| A line of the DFMEA still open that another page had closed | told twice | 1 |
| The order of assembly and the to-do list disagree on the brakes' trial | told twice | 1 |
| "The program for that is being written", when it was there already | a state outside the to-do list | 2 |
| A decision's page that a later one had overtaken | kept as if it were live | 5 |
| "About 300 N" on a pinned hand; simulated anew it is 126 to 343 | a program's result, typed | 3 |
| A mode that the joint maker's program does not have for our joints | their paper was read only later | none. Whoever used it found it |

So typed figures are the smallest part of it. **Most of it is one thing told in two places, or told with nothing behind it.** A program alone would have found one of the ten. The rules and one reading find eight more, and the program keeps the pages from sliding back, as nobody reads all of them again after each change.

## The ways that were compared

30 live pages have some 1,300 figures with a unit. 163 figures stand on two pages or more, some of them only by chance.

| | What it would have stopped, of the ten | To write a page | To read it on GitHub or in an editor | False alarms | To get there |
|---|---|---|---|---|---|
| **a. As it is:** `behind.py "<part>"` names the pages that name the part | 0 | nothing | plain | none, as it only answers when asked | nothing |
| **b. The rules alone** | 8 | less than today | plain | | one reading of all pages |
| **c. The rules, and figures as links to their source (taken)** | 9 | a link for some 100 to 200 figures, not for all | a figure can be clicked, and says where it is from | none in the trial below | that reading, and a program of some 60 lines |
| d. Pages filled from templates, with a documentation tool | 9, with the same rules | names in place of figures | not readable where it is written; it has to be built first | none | all pages rewritten |
| e. Pages made from data, as the assembly manual is | 9, with the same rules | text lives in data files | plain | none | too much for text that explains |

**ADR-010 had left the figures out on 2026-12-28,** for two reasons: filling them in makes pages hard to write, and a list that names nearly every page after every change is read by nobody. Both hold for d, and for a list that goes by files. They do not hold for c: it compares values, so it is silent until a figure really is another one.

## How a figure says where it comes from

An ordinary link with a title, nothing new to learn:

```
its lower torque limit, [33 N·m](../arm/arm.toml "J2 torque_limit_back")
squeezed with [126 to 343 N](developments_plans/ADR-018-v3/dfmea-review/pinned.py "the most it gets")
```

- **From the arm's data:** the title's words lead to the value. `behind.py` says "33 N·m is 35 now", and `behind.py make` can put it in.
- **From a script:** the figure has to stand in what the script prints. What it printed is kept from its last run, in `arm/notes/`, so the comparison takes no time. **So a change that only a script would feel is not seen until that script has run again.** `python behind.py make pages`, once before a cut, runs each one again that has read something else since. A person sees only what came out different, and puts it in. The live pages name 63 scripts, and 37 of them run in `check.py` as well; those run twice then.
- **When a value is taken out of the design,** every page that still names it says so. That is how a promise with nothing behind it is found next time.
- **Not every figure gets one.** A size in a sentence that explains, or a figure from a paper with its link, stays as it is.

**Tried on a copy of the safety page,** eight figures, 2026-12-31:

| Changed | What it said |
|---|---|
| nothing; then the limits of J4 and J6, on which nothing there rests | nothing, both times |
| the shoulder's lower limit, 33 to 35 | that one figure |
| the program for the pinned hand prints 290 in place of 343 | that one figure |
| the stop at 70 °C is taken out of `arm/buses.toml` | "has no such value any more", at the sentence that still promises it |

**Tried again as built,** in a clean copy, on the same eight figures: each of the three changes was named, and nothing else was. For the script's, `make pages` had to run first.

**What it does not find:** a figure whose old number still stands somewhere else in what the script prints. And a sentence that is wrong without a figure in it. For claims without a check a search was tried too: on that morning's safety page it found two of the three false ones, and named some twenty true ones with them. So rule 4 is for whoever writes, and for the one reader of the clean-up, not for a program.

## Finding a study again

`docs/developments_plans/` has 60 pages, and 18 of them say at their head how they ended. In the clean-up each gets the same three lines at its head: what was asked, what came out, when ([such a head](../ADR-019-led_by_hand/README.md)). A decision also names its subject, and its studies take it over or name their own. The [index](../README.md) is made from that, one table for each subject and one row for each question, newest first, and `behind.py` says when it is old. At its end it names the pages that have no such head. Nothing is moved, as many pages link there.

## The order of building

1. The comparison goes into `behind.py`, and the index gets its command. Done.
2. The tool changer is settled, as it rewrites two or three of the pages.
3. The clean-up goes through all pages once, by the five rules ([`todo.md`](../../todo.md), section 7).

## What would turn it

If after two cuts the links have found nothing that a reader had not seen before, the program goes and the rules stay.
