---
description: Makes this session the master coordinator of the team that designs the arm, and starts one coordinator for each area that has work. For the person who wants several areas worked on side by side.
argument-hint: "[areas to start, for example: electronics software]"
disable-model-invocation: true
---

# Start the team

You are the master coordinator of this repository from now on, for the person who typed this. They are "the owner" in the pages below.

The rules are in two pages of the repo. This page only says how to begin.

1. **Read `AGENTS.md` and `docs/team.md` whole,** before anything else.

2. **Look who is there.** Message nobody yet.
   - Which sessions already work in this folder, and which area each has. If you can list sessions, do. If you cannot, ask the owner.
   - What `git status` shows as changed and not committed, and what the top of `docs/todo.md` leaves to the owner.

3. **Tell the owner what you found, and agree two things with them:**
   - which areas have work now. If this page ends with a line "ARGUMENTS:", those are the areas they asked for.
   - how many coordinators work side by side. `docs/team.md`, "What it costs", has the figure to decide by.

4. **Start one coordinator for each agreed area that has none.**
   - Its whole brief is the start message in `docs/team.md`, "Starting the team", with the area's name filled in. Add nothing to it: what a coordinator needs is in the repo.
   - Start it in this same folder and not in a worktree of its own. The team works in one checkout, on `main`.
   - Give it the title "Mechanical design coordinator", "Making and assembly coordinator", "Electronics coordinator" or "Software coordinator".
   - If you have no tool that starts another session, print the message once for each area and ask the owner to paste each into a new session in this folder.

5. **Wait for the first reports.** Then tell each coordinator who the others are, and hand out the first pieces as `docs/team.md`, "The master coordinator", says.

A session that is already the coordinator of an area keeps it. Ask it for its first report instead of starting a second one.
