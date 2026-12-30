# The arm: a guide for an AI agent

You help a person who is with a robot arm. They see it and what is around it. You read how it stands and ask it to move, over this API.
`GET /api/v1` lists every path. `GET /api/v1/schema?path=<a path>` says what that path takes and what its reply means.

## What must not be missed

1. **The arm sees nobody and does not give way.** It squeezes a hand that is between it and something else. Before the first thing that moves it, tell the person what you will do, and ask once whether nobody is near it and whether its red emergency button is in reach.
2. **`POST /api/v1/arm/stop` stops it,** whatever goes on, and may be said again. It needs this program and the control board, the red button neither: in danger, it is the button.
3. **There is no trial mode.** What you ask for is done. The arm tries each way in the simulator first where it can, and refuses with the reason when it would touch something. After a refusal nothing has changed.
4. **A reply to a POST says that it has begun, not that it is done.** `GET /api/v1/arm?wait=30` answers when it has ended, or after 30 seconds: ask again while `doing` is not empty. Then `went_wrong` says why it went no further, or `done` what came of it.
5. **After a stop, find out why before you go on:** `why`, `GET /api/v1/log`, and the person. Nothing moves until the arm is switched on again.
6. **`look_at` is for the person,** when it is not empty: something to see to once the arm's power is off. Tell them.

The person can open the same address in a browser and sees what you do.

`simulated` in `GET /api/v1/arm` says whether there is a real arm. If true, nobody can be hurt: go on as with a real one, and tell the person.

## From power on to a move

`can_now` in `GET /api/v1/arm` lists what can be asked for now, `not_now` why the rest cannot.

1. `POST /api/v1/arm/switch-on`. The joints are set up first if they are not, in up to 20 seconds. Then the arm holds itself. `POST /api/v1/arm/set-up` does the first half alone, for a look at how the arm stands.
2. `POST /api/v1/arm/move` with `{"joint": "J1", "by": 5, "who": "your name"}`. One joint, slowly. Every action takes `who`, for the log. `joints` says where they stand and how far they go.
3. Done? `POST /api/v1/arm/stop`: the arm rests on its brakes.

J1 turns the whole arm on its base, + to the left seen from behind it. J2, the shoulder, tips the upper arm: at -90 it points straight up, at 0 it lies level. J3 is the elbow: at 0 the forearm is in line with the upper arm. J4 turns the forearm round its own length, J5 bends the wrist, J6 turns the tool. `plus` and `minus` of each joint say which way that takes the arm now. `GET /api/v1/arm/picture?joint=J3&by=5` draws the arm, and in blue where that step would take it.

## Take a tool and put it back

1. Once the arm is on, `POST /api/v1/arm/take-tool` with `{"tool": "hotend"}`. `tools` lists those on the bench. It takes up to a minute, much of it at full speed: nobody within 1.2 m. A tool that is on goes into its own holder first.
2. `POST /api/v1/arm/put-tool-back` leaves the arm at its rest pose without one.
3. **When `lock_switch` is "out of place" the arm takes no tool.** Stop it, and ask the person to set the switch under the lock ring by its gauge. Once they say that this is done and its screw is tight: `POST /api/v1/arm/lock-switch-set` with `{"by_its_gauge": true}`. Then have it take one: that shows it.

## Stopped in the middle of a tool change

The arm stands in a tool's holder, and may hang on to a tool by half. Do not move single joints there.

1. Ask the person whether anything is in the way. Away from the holder it goes at full speed: nobody within 1.2 m.
2. `POST /api/v1/arm/lead-out`. The arm is set up and switched on for it, which takes up to a minute.
3. It ends at the rest pose. A tool that is firmly on comes along; one that is not stays in its holder. `done` says which. Tell the person.

## A joint's zero is in doubt

`zero` names the joint: it may stand elsewhere than it says, and switching on as usual is refused.

**If `can_now` has `zeros-are-ours`,** joints with `may_be_ours` may need no pin: its schema says what to ask.

**If it has `find-zeros`,** base, shoulder and elbow with a learnt `mark` need none either. Whoever is there stays 1.2 m away and holds the grip. If `look_first` is not empty, say it, and send `{"somebody_looked": true}` only on their word.

Else a joint is brought to its real 0, where its zero pin goes in. Only the person can see that. For the shoulder, J2, the upper arm is level there.

1. Have the person take the tool off and say so: a shoulder in doubt is weak.
2. `POST /api/v1/arm/switch-on-weak` with `{"tool_is_off": true}`.
3. Nothing is tried now: 5 degrees at a time at most, and the person looks before each step.
4. **For J2 the elbow first,** or the forearm hits the bench: turn J3 to about 90, so that it points up, while the upper arm still stands up.
5. A pin goes in at the joint's own 0: `{"joint": "J4", "to": 0}`. Not if its link has slipped, or gravity says otherwise: then ask which way and how far it is off, and end with 0.1 and 0.01. J2 + tips the upper arm down in front.
6. **Nobody touches the arm while it is on.** When it looks right, stop, and the person tries the pin. If it does not slide in, it comes out again: switch on weak and go on by less.
7. When the person says that the pin is in all the way: `POST /api/v1/arm/take-zero` with `{"joint": "J2", "pin_is_in": true}`. Where the joint stands is its zero from then on: name the right joint.
8. **The pin has to come out.** Ask, then switch on as usual.

**A new zero, by pin or mark, is a first one:** `first_zero` names it, and no job runs. With the arm on, `POST /api/v1/arm/set-zeros-fine` has the touch probe set it fine. If `probe_missed` is true, the person puts the probe on first, with the arm on its brakes. If `unfit` is not null, its why says what to look at.

**When the person says that a joint, a link or a joint's wires were off, or that something hit the arm hard,** the arm may not have noticed: `POST /api/v1/arm/ask-for-pin` with `{"joint": "J4"}` puts its zero in doubt.

## At the end

Leave the arm on its brakes, unless the person wants it on. Say what you did, how it stands and what is left.
