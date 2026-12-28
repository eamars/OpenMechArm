# Gripper's board

One, on the gripper's printed body beside its motor. It says on the tool's CAN line that this tool is the gripper, and it carries a motion sensor where the wrist matters most. Circuit and copper are drawn, and somebody who did not draw them has read both.

## What it does

- **It says who the tool is.** The [pad board](../pad-board/README.md)'s resistor says it too, also without power, and the two have to fit.
- **It measures the gripper's motion** 500 times a second, on the same beat as the other boards.
- **The motor's current is limited for the sake of the printed teeth.** They are drawn for 50 N on each jaw, which is 2.5 A in the motor; as delivered it would press with some 280 N. So every command brings 2.5 A as the most, and a register of the motor holds 3.9 A, 78 N, where the teeth are at what they may take (`[gripper_motor]` in [`arm/buses.toml`](../../../arm/buses.toml)). At the speed the jaws are held to, below, it then takes about 11 W (reckoned).
- **If that limit is not set,** a blocked jaw breaks teeth, and no part outside the motor is sure to stop it. The motor's converter limits only from 45 W, and the forearm board's switch lets go only at 4.0 to 5.2 A.
- **The motor does not run through it.** The board lives on the tool's 48 V. The motor stands 28 V at most, so the [supply board](../gripper-supply/README.md) across from this one makes 24 V for it. Its amperes stay out of this board, and with this board dead the motor still has its power and its line.

## Plug

One, JST GH with 4 pins, at the edge. It latches.

| Pin | Wire, 28 AWG | Hole in the pad board |
|---|---|---|
| 1 | 48 V | "+.1A", behind a fuse of 0.1 A that resets itself |
| 2 | zero | the small "-" beside it |
| 3 | CAN high | H |
| 4 | CAN low | L |

- **Looking into the socket with the board underneath,** the order from left to right is +, -, H, L. A plug wired backwards breaks nothing: the board is only silent.
- **The plug is listed for 50 V,** and its maker tests it with 500 for a minute. In a hard stop the line has 57.4 V for a moment. Accepted.
- **There is no fuse on this board:** it is on the pad board, where the thin wire begins.
- **There is no 120 Ω here,** as in no tool.
- **The motor's cable** comes with it: its XT30(2+2) goes into either of the motor's two sockets. At the other end its power wires go to the supply board's "motor 24 V", its CAN wires into the pad board's H and L. **Never its power onto the pad board's "+" and "-":** there are 48 V, and they kill the motor.

## Pins

The same as on the [T board](../t-board/README.md), so the firmware's code for CAN part and motion sensor serves both.

| Pin | For |
|---|---|
| GP2, GP3, GP4 | CAN: send, receive, silent (high is silent, and a resistor holds it there) |
| GP26, GP27, GP28, GP29 | motion sensor (SPI1): clock, data out, data in, select |
| GP15, GP9 | motion sensor: the beat it samples on; "a sample is ready" |
| GP14 | a test pad: text from the firmware (UART0, the pin's function 11) |

All others are free.

## What the software has to keep

- **The jaws close at 43 mm/s each at most,** the whole way in a second or more. The springs close them and the motor holds back, so it works as a generator: 1.4 J from fully open. Quicker than that it feeds its 24 V faster than it uses them itself. The converter takes nothing back: what is over ends in a diode on the supply board, which is there for the odd time and not for every closing.

## Room

- **48 x 26 x 1.6 mm, four layers of copper,** all parts on the outer side, none behind. The highest stands about 4 mm over the board.
- **Two M3 holes, 27 apart.** Two M3 x 10 go into the ribs of the body's tongue.
- **The motion sensor sits beside one of them.** The body is printed: its swinging is measured with it.
- **The USB socket looks towards the tool plate.** The first firmware goes in by it on the bench, later ones over CAN. With the arm's 48 V on, only through a USB isolator.
- Where it goes: [`place.toml`](place.toml).

## Putting it together

- **First the supply, then the module:** see "First try, on the bench". A splash of solder at the supply's small parts could otherwise put 48 V on the module.
- **Measure the motor once, unplugged:** ohms between CAN high and CAN low in its socket. Its manual does not say whether it has a 120 Ω of its own. If it has, the line would have three, one too many, and the one in the motor has to come off.

## First try, on the bench

**The module already has its [program](../../../Firmware/README.md#which-program-goes-into-which-module),** put in while it was loose. No computer is needed here. The bench supply goes on the board's 4-pin plug: plus on pin 1, zero on pin 2; 3 and 4 stay free. The board lies on wood. The names of the small parts are not printed on the board, so the picture shows where the meter goes: red tip on the red dot, black tip on the black one. It also shows to which side the module's USB socket points, and names those of its pins that are measured: once it is on, they are in the same places.

![Where the meter goes](first-try.png)

| | Do | Has to show |
|---|---|---|
| 1 | No power, the module not on yet. The beeper from plus to zero, and at 1 | no beep that stays |
| 2 | 30 V, limit 0.1 A | 0.01 A at most. At 1: 4.7 to 5.2 V |
| 3 | Off. The module soldered on, its USB socket up. 30 V again, limit 0.1 A | 0.01 to 0.05 A. On the module, from GND: 5V has 4.5 to 5.0 V, 3V3 has 3.2 to 3.4 V. Its light flashes **three times**, pauses, and so on without end: the gripper's program. Another number: off, this module belongs on another board |

**Off at once** when the supply sits at its limit for longer than a second, when a voltage is outside its figures, or when a part gets too hot to touch or smells. Then look for a splash of solder; nothing is tried a second time before it is found.

**Not tried here,** as it takes the forearm board on the other end of the tool's line: that it says "gripper" there, and that it feels motion. None of the programs has been on a module yet; what to see is written once one has.

## Done when

- `python Hardware/boards/check.py gripper-board` passes, and its STEP file sits in the arm's model.
- A reader who did not draw it has gone through circuit and copper with the data sheets.
