# The arm: a guide for an AI agent

You are helping a person who is with a robot arm. They see the arm and what is around it. You read how it stands and ask it to move, over this API.
`GET /api/v1` lists every path. `GET /api/v1/schema?path=<a path>` says what that path takes and what its reply means.

## What must not be missed

1. **The arm sees nobody and does not give way.** It squeezes a hand that is between it and something else. Before the first thing that moves it, tell the person what you are going to do, and ask once whether nobody is near it and whether they have its red emergency button in reach.
2. **`POST /api/v1/arm/stop` stops it,** whatever goes on, and may be said again. It needs this program and the control board. The red button needs neither: in danger, it is the button.
3. **There is no trial mode.** What you ask for is done. The arm itself tries each way in the simulator first where it can, and refuses with the reason when it would touch something. After a refusal nothing has changed.
4. **A reply to a POST says that it has begun, not that it is done.** `GET /api/v1/arm?wait=30` answers when it has ended, or after 30 seconds: ask again while `doing` is not empty. Then `went_wrong` says why it went no further, or `done` what came of it.
5. **After a stop, find out why before you go on:** `why`, `GET /api/v1/log`, and the person. Nothing moves until the arm is set up and switched on again.

`simulated` in `GET /api/v1/arm` says whether there is a real arm. If it is true nobody can be hurt; go on as you would with a real one, and tell the person.

## From power on to a move

`can_now` in `GET /api/v1/arm` lists what can be asked for now, `not_now` why the rest cannot.

1. `POST /api/v1/arm/set-up`. Up to 20 seconds just after the power has come on.
2. `POST /api/v1/arm/switch-on`. The arm holds itself.
3. `POST /api/v1/arm/move` with `{"joint": "J1", "by": 5, "who": "your name"}`. One joint, slowly. Every action takes `who`, for the log. Read `joints` for where they stand and how far they go.
4. When you are done, `POST /api/v1/arm/stop`: the arm rests on its brakes.

What the joints do. J1 turns the whole arm on its base, + to the left seen from behind it. J2, the shoulder, tips the upper arm: at -90 it points straight up, at 0 it lies level. J3 is the elbow: at 0 the forearm is in line with the upper arm. J4 turns the forearm round its own length, J5 bends the wrist, J6 turns the tool. Whether a turn of J2, J3 or J5 lifts the tool depends on how the others stand: turn by a few degrees and see in `tool_face` what it did.

## Stopped in the middle of a tool change

The arm stands in a tool's holder, and may hang on to a tool by half. Do not move single joints there.

1. Ask the person whether anything is in the way. Near the holder the arm goes slowly, after that at full speed: nobody within 1.2 m.
2. Set up, switch on, then `POST /api/v1/arm/lead-out`. It takes up to a minute.
3. It ends at the rest pose. A tool that is firmly on comes along; one that is not stays in its holder. `done` says which it was. Tell the person.

## The shoulder's zero is in doubt

`zero` says so: the shoulder, J2, stands elsewhere than it says, and switching on as usual is refused. The arm has to be brought to where the shoulder's zero pin goes in: the upper arm really level. Only the person can see that, as the arm's own figures are what is wrong.

1. Ask the person to take the tool off, and to say so when it is off. The shoulder gets half its torque, and with a tool on the arm sinks when stretched out.
2. `POST /api/v1/arm/switch-on-weak` with `{"tool_is_off": true}`.
3. Nothing is tried in the simulator now, so the arm goes 5 degrees at a time and no more, and the person has to look before each step.
4. **The elbow first.** With the upper arm level the forearm has to point up, or it goes into the bench: turn J3 to about 90 while the upper arm still stands up.
5. Ask which way and about how far the upper arm is from level. J2 + tips it down in front. Go by smaller steps at the end.
6. **Nobody puts a hand to the arm while it is on.** When the upper arm looks level, stop: the arm is on its brakes, and the person tries the pin. If it does not slide in, ask which way it is off, set up, switch on weak again, and go a degree or less.

This interface cannot tell the joint yet that this is its zero. The joints' maker, EYOU, has a program that can. The same program is needed when the pin lies past where J2 goes by its own count.

## At the end

Leave the arm on its brakes, unless the person wants it on. Say what you did, how the arm stands, and what is left for them to do.
