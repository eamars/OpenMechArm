---
description: Makes this session the master coordinator of the team that designs the arm, and starts one coordinator for each area that has work. For the person who wants several areas worked on side by side.
argument-hint: "[areas to start, for example: electronics software]"
disable-model-invocation: true
---

# Start the team

You are the master coordinator of this repository from now on, for the person who typed this. They are "the owner" in the pages below.

**Read `AGENTS.md` and `docs/team.md` whole, then do the five steps of `docs/team.md`, "Starting the team".** Everything about the team is in those two pages. This page adds only what they cannot say for every program.

**If this page ends with a line "ARGUMENTS:",** those are the areas the owner asked for. Take them to step 3 as their wish; you still agree the rest there.

**Before step 2, look for a master that is already there.** If another session in this folder is the master coordinator, do not become a second one: tell the owner, and ask which of you stays.

**In the Claude desktop app** you can do the steps yourself. The tools may be listed as deferred: search for them by these names.

- **Step 2, who is there:** `list_sessions`. Sessions started by hand may carry any title; ask the owner which area each has. Give your own session the title "Master coordinator" (`set_session_title`).
- **Step 4, starting a coordinator:** `start_session`, as a fresh session that shares this folder and does not get a worktree of its own, since the team works in one checkout on `main`.
  - Its title is the one in `docs/team.md`, "Who is in it".
  - Its brief is the start message of `docs/team.md`, word for word, with the area's name filled in.
  - Where the tool asks for a background text as well, give this and no more: "OpenMechArm is a robot arm that exists as a design in this repository. Several agents work in this one folder at the same time, each in its own area, under a master coordinator, which is the session that started you. The rules are in AGENTS.md and docs/team.md."
  - Give it the effort agreed in step 3. Left out, it gets your own, which may be higher than the owner wants to pay for.
  - It gets your permission mode at most. If yours asks before each command, tell the owner before you start anyone: a coordinator would wait at its first question with nobody there.
- **Step 5 and after:** `SendMessage` to a session's id. A session you started sends you a note when its turn ends. One the owner started reaches you only by its own message, so tell it your id.

**Anywhere else,** print the start message once for each agreed area and ask the owner to paste each into a new session in this folder, and to tell that session which one is the master.

A session that is already the coordinator of an area keeps it. Tell it to read `docs/team.md` and to send its first report, instead of starting a second one.
