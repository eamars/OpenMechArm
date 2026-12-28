# Clamp

The arm's joints send current back into the 48 V line when they brake. The braking module in the power box burns it off. This board does the same at the arm's foot, in case that module is dead or the trunk is unplugged: then the line would rise to 60 V, where every joint lets go. It works without any program.

One a machine, in the tray at the arm's foot, beside the [T board](../t-board/README.md) that feeds it.

## What meets it

| Where | Wires | |
|---|---|---|
| "48 V", + and - | two of 18 AWG, soldered, a tie through two holes round both | from the plug "48 V clamp" of the base's T board, so that this board's current passes that board's sensor |
| "resistor" | two of 18 AWG, soldered, a tie as well | to the resistor on the base plate. Either way round. Board and resistor come out together |
| "trial" | GH, 12 pins; 11 and 12 used, either way round | from the control board's plug "watch's outputs", the same pins |
| "fuse 3 A" | a MINI blade fuse in its holder | pulled and changed by hand from above |
| Holes for a meter's tip | "48 V", "0 V", "after the fuse", "12 V", "2.5 V" | |

**Which wire is the plus matters at "48 V".** Changed over, the transistor's own diode and the one across the resistor stand in a row and short the line. The fuse of 3 A opens at once, before the main one of 10; after that the transistor and that diode are changed as well. The first try below, with its limit of 0.1 A, finds it without harm.

## What it does

- **Above 56.2 to 57.4 V it switches 6.8 Ω across the line,** and off again some 2 V lower. The box's module begins at 54 V, so this one stays idle while that one works.
- **The trial, before each start:** the control board's watch closes a relay for some 50 ms, and that joins the two thin wires of plug "trial". The comparator gets one push over its threshold, whatever the relay does after. The resistor takes some 7 A for 4 to 8 ms.
- **What the T board at the base has to see:** more than 3 A for at least 3 ms, and not longer than 20. Nothing: the clamp or its fuse is dead. Longer: it is stuck on. In both cases the arm does not start.
- **Between two trials 0.3 s,** so that the push has gone.

## Its parts

| Part | Value | Why this |
|---|---|---|
| Resistor, beside the board on the base plate | 6.8 Ω, 5 %, aluminium case for 50 W | 470 W at 56.5 V; the hardest stop reckoned sends back 409. Two M3 at 1 N·m with thread glue, as every screw in metal here. No paste or pad under it, straight onto the bare plate: its sheet names no torque and no paste, and what it has to swallow within seconds goes into its own metal |
| Fuse, first in the plus | MINI blade, 3 A, 58 V (Littelfuse 0997003) | see below; one more of the kind that is in the arm already |
| Transistor | IPB033N10N5LF, 100 V | as on the forearm board |
| Diode across resistor and its wires | SS510 | takes what the wires hold when it switches off |
| Comparator | LM2903B, one half used | on the house list |
| Reference | 2.5 V, 0.5 % (LM4040C25) | new; nothing on the other boards gives 2.5 V |
| Divider | 100 kΩ and 110 kΩ over 10 kΩ, 0.1 %; 2.2 nF | sets 56.5 V |
| Back from the comparator's output | 4.7 kΩ and 619 kΩ | the 2 V between on and off |
| Its own 12 V | four of 4.7 kΩ, two and two; two Zener diodes 12 V side by side; 100 nF, **not more** | with one Zener alone, its breaking open could pass the trial, and the clamp would come on only at 62.5 V. With more than 100 nF the trial would pass on what is stored and miss a dead supply |
| Driver | PNP transistor, 22 kΩ before it, 10 kΩ from its base up, 10 kΩ from the output up; 100 Ω to the gate, 10 kΩ from it down | without its 12 V the clamp is off |
| Trial | 10 kΩ out, size 1206; back by 47 kΩ, 75 V, and 47 nF, 100 V, with 499 kΩ, 75 V, down | a wire on zero or on 48 V harms nothing, for good |

## The fuse

What it guards is the resistor. If the clamp sticks on, 6.4 to 7.6 A flow, and the main fuse of 10 A does not see that.

| Fuse | A stop from rated speed on this clamp alone, 6.4 A²s | Stuck on |
|---|---|---|
| **3 A, blade, 58 V direct** | 68 % of what melts it, or 87 % by the shortest times its sheet gives | open within 3.8 s at worst: 1.1 kJ, and the resistor stands that power for 4.2 s |
| 2 A, blade | melts | |
| 5 A, blade | 26 % | 7 A are 140 % of it: up to minutes |
| 2.5 A, quick, 5 x 20 mm | 68 % | within some 2 s, but its sheet names no direct voltage |
| 2 A, slow, 5 x 20 mm | 43 % | some 13 s: the resistor burns |

- **Such a stop is rare:** it takes a dead module in the box or an unplugged trunk. In normal work it is some 5 %. A fuse that got tired shows at the next trial.
- **The margin at "stuck on" is small, and both sides of it are the sheets' worst.** It is read between two points of each sheet.
- Sheets: [fuse](https://static.chipdip.ru/lib/602/DOC012602646.pdf), [resistor](https://www.vishay.com/docs/50013/rh.pdf), [the quick one](https://www.enika.cz/data/files/produkty/komponenty/jisteni/217.pdf).

## Tried in simulation

`python Hardware/boards/clamp/clamp.py` runs the circuit through the stops of `sim/supply.py`, with parts at the bad ends of their tolerances:

- **Stops from the set limits and from rated speed,** on this clamp alone, trunk in and out: 57.3 V at most.
- **48 V coming in within 1 µs, 1 ms and 30 ms:** it does not switch on.
- **Each part open, then shorted, each of the trial's wires on zero and on 48 V, 58 ways:** 15 still hold, 35 are found by the trial, 8 are stuck on, so the T board sees them and the fuse opens. None stays unnoticed.

**Not covered:** two faults at once, a value that drifts by more than its tolerance, and a stop from the joints' peak speed. That one brings 110 J, which the box's module does not hold alone either; there the joints let go at 60 V.

## How it is built

- **45 x 40 mm, two layers,** all parts on top, two M3 into the printed tray, in the middle of its short sides. The lower side is zero, but for a few thin tracks. One of them has 48 V from before the fuse, and it lies between the holes and the transistor: nothing of metal may touch the board from below.
- **The 8 A stay on short, wide copper on top:** in, fuse, resistor's wire, transistor. The way back goes down through 15 holes beside the transistor.
- **0.5 mm from the line's own 48 V to everything else,** pads, tracks and areas; the board check tries it. A trial wire that touches 48 V somewhere brings them nearer to others, but behind 10 kΩ or 47 kΩ and under solder mask.
- **By hand come only the four wires and the fuse.** The transistor's back is soldered down like any other part; it needs no more cooling, as it works for tenths of a second.
- **Highest is the fuse,** some 16.2 mm over the board by the sheets of holder and fuse; the board's STEP file has only the holder. It wants 25 mm free above the board to be pulled by hand. Below, the wires' ends come out, cut to 2 mm, and the pins of the fuse's holder. All of them may have 48 V.

## First try, on the bench

The resistor is soldered on and lies on metal or on a tile, the fuse is in, nothing at "trial". The bench supply goes on the two wires at "48 V", plus on "+".

![Where the meter goes](first-try.png)

| | Do | Has to show |
|---|---|---|
| 1 | No power. The beeper from "0 V" to "48 V", to "12 V" and to "2.5 V"; then from "48 V" to "after the fuse" | no beep that stays; at the fuse it beeps |
| 2 | 30 V, limit 0.1 A | 0.01 A at most. "48 V" and "after the fuse" have 30 V, "12 V" 11.2 to 12.6, "2.5 V" 2.48 to 2.52 |

**Off at once** when the supply sits at its limit: the transistor is on or dead, or plus and minus are changed over.

**Not tried here:** that it switches on. A bench supply does not reach 56 V, and the trial gives too short a push at 30 to be seen on a meter. The arm tries it before every start, and the T board says whether it answered.

## Done when

- `python Hardware/boards/check.py clamp` passes, and its STEP file sits in the arm's model.
- A reader who did not draw it has gone through circuit and copper with the makers' sheets.
