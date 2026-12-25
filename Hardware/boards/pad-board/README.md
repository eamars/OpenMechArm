# Pad board

The tool's half of the [tool mount](../../../docs/mechanics.md): one round board in the back of every tool plate, with eleven bare gold pads for the pins of the [contact block](../contact-block/README.md). It is the same for every tool. Circuit and copper are drawn, and somebody who did not draw them has read both.

## What it does

- **Five pads of 4 mm and six of 3 mm.** A pin may miss the middle by 1 mm and more and still sit whole on its pad.
- **It names the tool** by the resistor from "tool present" to the return. A drop of solder on one of two bridges sets it:

| Bridge | The forearm board reads |
|---|---|
| none, as it comes | 10 kΩ |
| A | 4.7 kΩ |
| B | 2.2 kΩ |
| both, by mistake | 1.8 kΩ, which is no tool: no 24 V |

- **No bridge must mean a tool that speaks on CAN.** A forgotten or cracked bridge reads the same, and then only the tool's own word tells the two apart. Which tool has which: `arm/buses.toml`.

- **It joins the zero of the tool's CAN line to the return,** by one part of 0 Ω. The arm's side of that line is isolated, so this is the only place where the two meet.
- **Without this board's resistor there is no 24 V.** So a bare tool plate, or a board with a cracked joint there, stays dead.

## Room

- **Ø39.6 mm, 1.0 thick, two layers of 35 µm.** Glued onto the ledge in the tool plate's back, its pads 1.0 mm behind the plate's face, so that nothing lying flat touches them. Copper and parts stay inside the plate's opening of 31.5 mm; outside it the board covers the heads of the motor's screws.
- **Two printed lines at its edge show the slot** in the plate, so that it is glued in the right way round.

## Putting it together

- **Before it is glued in:** the bridge, then the wires, from the tool's side, soldered on the side of the pads and cut to 0.8 mm there. A cable tie through its two holes takes the pull, head on the tool's side. They leave through the slot.
- **A tool uses the wires it needs:** 24 V and its return twice each with 18 AWG, earth with 20 AWG to the lug on the plate, CAN high and low. Z is for a tool that isolates its CAN line itself: then the 0 Ω part comes off.
- **The pads must stay clean:** no glue, no solder.

## Before it is ordered

- **Finish: gold over nickel (ENIG),** as the pins slide on it. The maker's default is tin.

## Done when

- `python Hardware/boards/check.py pad-board` passes, and its STEP file sits in the arm's model.
- A reader who did not draw it has gone through circuit and copper with the data sheets.
