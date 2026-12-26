# The arm: a guide for an AI agent

You are helping a person who is with a robot arm. They see the arm and what is around it. You read how it stands and ask it to move, over this API.
`GET /api/v1` lists every path. `GET /api/v1/schema?path=<a path>` says what that path takes and what its reply means.

## What must not be missed

1. **The arm sees nobody and does not give way.** It squeezes a hand that is between it and something else. Before the first thing that moves it, tell the person what you are going to do, and ask once whether nobody is near it and whether they have its red emergency button in reach.
2. **`POST /api/v1/arm/stop` stops it,** whatever goes on, and may be said again. It needs this program and the control board. The red button needs neither: in danger, it is the button.
3. **There is no trial mode.** What you ask for is done. The arm itself tries each way in the simulator first where it can, and refuses with the reason when it would touch something. After a refusal nothing has changed.
4. **A reply to a POST says that it has begun, not that it is done.** `GET /api/v1/arm?wait=30` answers when it has ended, or after 30 seconds: ask again while `doing` is not empty. Then `went_wrong` says why it went no further, or `done` what came of it.
5. **After a stop, find out why before you go on:** `why`, `GET /api/v1/log`, and the person. Nothing moves until the arm is switched on again.
6. **`look_at` is for the person,** when it is not empty: something to see to once the arm's power is off. It stops nothing. Tell them.

The person can open the same address in a browser: a page with the arm's picture and the same actions. What either of you does, both see.

`simulated` in `GET /api/v1/arm` says whether there is a real arm. If it is true nobody can be hurt; go on as you would with a real one, and tell the person.

## From power on to a move

`can_now` in `GET /api/v1/arm` lists what can be asked for now, `not_now` why the rest cannot.

1. `POST /api/v1/arm/switch-on`. The joints are set up first if they are not, which takes up to 20 seconds just after the power has come on. Then the arm holds itself. `POST /api/v1/arm/set-up` does the first half alone, for a look at how the arm stands.
2. `POST /api/v1/arm/move` with `{"joint": "J1", "by": 5, "who": "your name"}`. One joint, slowly. Every action takes `who`, for the log. Read `joints` for where they stand and how far they go.
3. When you are done, `POST /api/v1/arm/stop`: the arm rests on its brakes.

What the joints do. J1 turns the whole arm on its base, + to the left seen from behind it. J2, the shoulder, tips the upper arm: at -90 it points straight up, at 0 it lies level. J3 is the elbow: at 0 the forearm is in line with the upper arm. J4 turns the forearm round its own length, J5 bends the wrist, J6 turns the tool. Which way + and - take the arm depends on how the others stand: `plus` and `minus` of each joint say it. `GET /api/v1/arm/picture?joint=J3&by=5` draws the arm, and in blue where that step would take it.

## Take a tool and put it back

1. Once the arm is on, `POST /api/v1/arm/take-tool` with `{"tool": "hotend"}`. `tools` lists those on the bench. It takes up to a minute, at full speed away from the holder: nobody within 1.2 m. A tool that is on already goes into its own holder first.
2. `POST /api/v1/arm/put-tool-back` leaves the arm at its rest pose without one.
3. **When `lock_switch` is "out of place" the arm takes no tool.** Stop it, and ask the person to set the switch under the lock ring by its gauge. Once they say that this is done and its two screws are tight: `POST /api/v1/arm/lock-switch-set` with `{"by_its_gauge": true}`. That counts once the arm has taken a tool, so have it take one.

## Stopped in the middle of a tool change

The arm stands in a tool's holder, and may hang on to a tool by half. Do not move single joints there.

1. Ask the person whether anything is in the way. Near the holder the arm goes slowly, after that at full speed: nobody within 1.2 m.
2. `POST /api/v1/arm/lead-out`. The arm is set up and switched on for it, and it takes up to a minute.
3. It ends at the rest pose. A tool that is firmly on comes along; one that is not stays in its holder. `done` says which it was. Tell the person.

## A joint's zero is in doubt

`zero` says so, and names the joint: it may stand elsewhere than it says, and switching on as usual is refused. That joint has to be brought to where its zero pin goes in, its real 0. Only the person can see that, as the arm's own figures are what is wrong. For the shoulder, J2, it is the upper arm really level.

1. Ask the person to take the tool off, and to say so when it is off. A shoulder in doubt has half its torque, and with a tool on the arm sinks when stretched out.
2. `POST /api/v1/arm/switch-on-weak` with `{"tool_is_off": true}`.
3. Nothing is tried in the simulator now, so the arm goes 5 degrees at a time and no more, and the person has to look before each step.
4. **For J2 the elbow first.** With the upper arm level the forearm has to point up, or it goes into the bench: turn J3 to about 90 while the upper arm still stands up.
5. Ask which way and about how far the joint is from its pin. J2 + tips the upper arm down in front. Go by smaller steps at the end.
6. **Nobody puts a hand to the arm while it is on.** When it looks right, stop: the arm is on its brakes, and the person tries the pin. If it does not slide in, ask which way it is off, switch on weak again, and go a degree or less.
7. When the person says that the pin has gone in all the way: `POST /api/v1/arm/take-zero` with `{"joint": "J2", "pin_is_in": true}`. Where the joint stands is its zero from then on, for good, so name the right joint.
8. **The pin has to come out** before the arm is switched on. Ask, then switch on as usual.

## At the end

Leave the arm on its brakes, unless the person wants it on. Say what you did, how the arm stands, and what is left for them to do.
