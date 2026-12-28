# Control board: what it must do

What it rests on is decided in [ADR-001](../../../docs/developments_plans/ADR-001-hardware_stack/README.md). This board alone streams to all six joints, and a second processor on it watches the first: [ADR-003](../../../docs/developments_plans/ADR-003-who_controls_what/README.md).

One a machine, on the base plate behind the arm. It speaks to the joints 500 times a second, stops them on a fault, and gives the clock. Its firmware is `Firmware/control/`; what that does is [ADR-002](../../../docs/developments_plans/ADR-002-software_stack/README.md).

## What meets it

| Plug | Wires | Side |
|---|---|---|
| Its own supply, 8 pins: 1 and 2 zero, 7 and 8 plus, the rest empty | 9 to 20 V from the Jetson's power brick, branched off before the Jetson, so that a Jetson restart does not touch it | control |
| Jetson, to the watch | the second module's USB plug. The cable carries no 5 V. A cable tie through two holes in the board holds its plug down on a foam pad 5 mm thick, so that no common cable takes its place unnoticed | control |
| Jetson, to the first processor, 5 pins | serial, 3.3 V: send, receive, zero, and the Jetson's own 3.3 V, which feeds the part in between | control |
| Triggers, 6 pins | 1 a low camera, 2 its zero, 3 the other low camera, 4 its zero, 5 empty, 6 the mast's camera, whose zero is joined to pin 4's wire. Pin 5 stays empty. In a T board's socket for the CAN lines, which has 6 pins too, two of those lines fail and the two sides are joined, which the watch says; nothing burns. Open outputs that only pull down, for up to 5 V. They rest pulled down and let go for the pulse. The resistor that pulls up sits at the camera, on the camera's own voltage. Not isolated: both ends are on the control side | control |
| Lights, 4 pins, a smaller plug (JST SH) | 5 V, zero, clock, data | control |
| Debug probe, two plugs | clock, zero, data: one plug for the first processor, one for the watch | control |
| Power box, 7 pins | three signals of 24 V: the safety relay's two quick contacts, and "48 V is there". A fourth is free. With them the power side's zero | power |
| The watch's outputs, 12 pins | 1 and 2: joined while the watch permits the hot tool's 24 V. They switch the coil of a small relay in the power box, 24 V and 0.05 A at most, with a diode across it; never a contactor's coil. The box's 24 V go out on pin 1, through a diode that keeps 48 V out of that supply, and come back to the coil on pin 2. 11 and 12: joined for a moment by the clamp's trial, on the same pins as at the [clamp](../clamp/README.md). 3 to 10 empty | power |
| CAN A, B, C, 3 pins each | a pair each, to the arm. 120 Ω on this board for each | power |

- **Every plug latches but the lights' and the debug probe's,** and none of the arm's does harm in another's socket, here or on another board (`python arm/cables.py plugs`, once v2's plugs are in `arm/cables.toml`). So the supply has 8 pins, as nothing else has: with 2 it would fit a camera trigger's socket and burn the part behind it.
- **No 48 V comes to this board.**
- **It stands on plastic,** and no copper lies round its four holes: the base plate is earthed.
- **Nothing earthed is plugged in while the 48 V is on** (ADR-001, section 1). The watch looks for it, see "Are the two sides apart?". A debug probe goes through a USB isolator, see "Debugging".

## What it must stand

| Case | What has to happen |
|---|---|
| Any wire of the power side at 60 V against the control side, for good | nothing on the control side notices |
| A CAN wire touches 48 V | that line is dead, the other two go on, nothing on this board is broken, **and it may stay so for good:** the firmware stops sending on such a line, see "What both programs have to keep". So no protection diode that opens below 60 V, and 120 Ω for 2 W: while a joint goes on sending they get 0.9 W at first and about 0.45 W lastingly (estimate) |
| One wire of a CAN pair touches 48 V and the other the metal, in a crushed cable | the fuse beside that line's 120 Ω opens within 0.2 s, and the other two lines go on. Without it the resistor would burn, at 19 W. After such a repair, with the power off and all plugs in, 60 Ω between the two wires show that both ends of the line are there; 120 mean that a fuse has gone. The place for the tips: the two holes H and L beside that line's name on this board |
| A wire to the hot tool's contact touches zero or the metal | its fuse of 0.125 A opens and the tool stays cold. The board goes on. Before use the fuse F6 and the relay K2 are both changed: nobody says that K2 stands the half millisecond |
| One of the watch's output wires touches 48 V | nothing on this board is broken: its relays stand 400 V. **On the wire to the coil the tool may get its 24 V without the watch;** its own switches still hold, and the check before the next start finds it |
| The power side's zero wire breaks | CAN may fail, the joints stop by themselves. Nothing is broken |
| A signal wire from the power box breaks | reads as "stop" |
| One touches 24 or 48 V | nothing is broken, but it reads as "go". So the two quick contacts have to say the same: if they differ, it is "stop" |
| The firmware hangs, or the module restarts | all three transmit gates shut by themselves, and the hot tool's contact lets go. The chip's own watchdog runs before a gate is opened. Each program's main loop feeds it, and a module that hangs starts anew after 0.1 s |
| The Jetson is off and this board on, or the other way round | neither feeds the other through a signal pin. The watch starts its USB only once the Jetson's serial line shows that it is on |
| A common USB cable, with its 5 V | nothing is broken |
| Its supply plugged in live | nothing is broken |
| Its supply the wrong way round, by a wrongly made cable | nothing is broken. The board alone holds it back; with the Jetson connected it is a short through both zeros, past this board's own fuse. So a fuse of 2 A sits in the brick's plus wire, where the branch starts |
| The control side gets joined to earth or to the arm's metal | the watch says so within ten seconds, and the arm does not start |

## How it is built

- **Modules:** two Waveshare RP2350-Zero. Three CAN lines need the three PIO blocks of one, so no ESP32 fits here.
- **CAN:** three ISO1042, each with a gate on its transmit wire. Their 120 Ω are for 2 W, each with a fuse of 0.125 A beside it, which is not in the line itself.
- **Power side of the three:** one isolated, regulated converter from 5 to 5 V (VRB0505S-5WR3, 1 A). It wants 50 mA of load at least, more than three idle lines take, so two resistors take it. Both modules hear whether it gives its 5 V.
- **Gates:** one OR gate with three inputs a line (SN74LVC1G332): the data, the first processor's "no", the watch's "no". Pull-ups say "no" until told otherwise, the watch's too, beside the gates.
- **The watch's "yes"** is a pin that keeps changing, every 0.125 ms, by its main loop and never by a timer. Two capacitors, a double diode, a resistor and a Schmitt inverter turn it into "open". The two capacitors are C0G: others change too much with warmth. It opens within 1 ms and shuts 0.9 to 3.7 ms after the pin stops, at high or at low (`python Hardware/boards/control/watch.py`). One pause of 0.5 ms does no harm; every one that long would.
- **The hot tool's contact hangs on the same circuit once more,** on a pin of its own, and closes a relay switched by light (KAQY214A). So a watch that hangs lets it go within 5 ms, and without power it is open.
- **The clamp's trial:** each time the watch's pin goes up, a capacitor lights a second such relay for 22 to 66 ms. A pin that stays up or down does nothing. The clamp makes one push of it, however long it is.
- **Once shut, it stays shut until a person resets.** The watch reads back how the gates stand and falls silent when they shut without its wish. No part does this: a latch could stick unseen.
- **Signals:** optocouplers, each behind two resistors of 2.7 kΩ that stand 48 V for good and 60 for a moment. They take 4.3 mA, as the contacts of the safety relay want 4 at least to stay sure (its sheet). **Low at the pin means "go"**: the signal is there. No signal or a broken wire leaves it high, "stop". They are pulled up and not down because an RP2350 holds an input half-way up when only a resistor pulls it down (its published fault E9).
- **The gap:** no copper on any layer between the two sides, as wide as the isolating parts themselves. Only those parts, and the three resistors and the test's two of the check below, stand across it. The board's own rules keep the two sides 4.5 mm apart everywhere, which is what the optocouplers' pads leave, and the board says so in print.
- **5 V needed (sum):** each module 100 mA (assumed), converter 340 (three lines at their most and its own load, 80 % efficient), eight lights 288, the rest 30: 0.86 A. The supply part gives 2 A (AP63205). It stands being plugged in live, and the wrong way round (`python Hardware/boards/control/line.py`).
- **Serial line to the Jetson:** a TXU0202 lets go of both sides when either is off. It runs at 3 million baud: a bit takes 333 ns, and the part and its wires delay it by some 20. The Jetson's line rests high, so high at the watch's GP15 means that the Jetson is on, and only then does the watch start its USB. While the Jetson sends, that pin is low for moments, 3 µs at most: only 20 ms without a high mean that it is off.

## Are the two sides apart?

An earthed monitor on the Jetson, or a camera wire rubbed through to the metal, joins the control side to the arm. That alone harms nothing and shows nothing. The next fault, 48 V on a camera wire, then drives up to 19 A through that wire and the Jetson. So the watch looks for the first one, all the time (`python Hardware/boards/control/zeros.py`):

- **How:** a pin of the watch swings a point between 0.8 and 2.5 V, 2.5 s each. From it three resistors, 1.5 MΩ together, lead to the power side's zero. Sides apart: the whole swing is there. Joined: a quarter of it or more is missing. That is no tie: 60 V send 40 µA across.
- **Parts:** the watch's pin through 1 MΩ, 2 MΩ up and 2 MΩ down, 1 µF, a follower (TLV9001), three 499 kΩ of size 1206 across the gap; and for its test a relay switched by light (KAQY214A, 400 V) that joins the sides through two resistors of 100 kΩ in a row.
- **It sees** a join by the zero, the 3.3 V, the 5 V or the Jetson's supply, up to a poor contact of 6 MΩ, and in spite of the mains' hum that a power brick without an earth pin lets through.
- **It does not see** a join shorter than five seconds, two faults at the same moment, or a wire that touches metal without an earth wire of its own.
- **What follows:** before a start, no joint is switched on. While the arm moves, the watch tells the Jetson, which brings the arm to a stand; ten seconds later the watch shuts the gates in any case. A finding stays until a person sets the arm up again, even if the join goes away by itself: a wire that touches now and then must not stop and start the arm over and over. The screen says what to look for: something with an earth on the computer first, then a camera's wire.
- **It cannot hold back the 48 V:** a person switches that on in the power box. So the check runs as soon as the computer is on, before anyone gets there.

## Pins

All 20 at the module's edges are used, so there is none left for a wish. The watch has its own.

| Pin | For |
|---|---|
| GP0, GP1 | serial to the Jetson (UART0), 3 million baud |
| GP2, GP3, GP4 | CAN A: send, receive, gate |
| GP5, GP6, GP7 | CAN B: the same |
| GP8, GP14, GP15 | CAN C: the same |
| GP9 | the converter gives its 5 V: low |
| GP10 to GP13 | the four signals from the power box: low is "go" |
| GP26, GP27 | lights: clock, data (SPI1) |
| GP28, GP29 | trigger for the two low cameras; for the mast's |

Checked against the chip's datasheet: GP0/1 can be UART0, GP26/27 SPI1. Any pin can do CAN.

**The watch**

| Pin | For |
|---|---|
| its USB plug | the path, straight from the Jetson |
| GP2, GP5, GP8 | listens to CAN A, B, C, each through 1 kΩ, so that a dead watch cannot hold a line |
| GP4 | its sign of life |
| GP3 | reads how the gates stand |
| GP9 to GP12 | the converter's 5 V, and the three signals from the power box: low is "go" |
| GP15 | the Jetson is on: high, but for moments while it sends |
| GP6 | the hot tool's contact: closed while this pin keeps changing |
| GP7 | the clamp's trial: once for each time it goes up |
| GP13, GP14, GP26 | are the sides apart: swing, the test's relay, read |

It has no way to send on any line.

## First try, on the bench

**The two modules already have their [program](../../../Firmware/README.md#which-program-goes-into-which-module),** put in while they were loose. No computer is needed here. The bench supply goes on the board's own supply cable, whose other end is still bare: the two red wires, pins 7 and 8 of its plug, on plus, the two black ones, pins 1 and 2, on zero. No other plug is in, no Jetson, nothing of the arm. The board lies on wood. The meter's tips go into the holes with a ring; their names are printed beside them: three holes for the computer's side, under the board's name, and two for the arm's, beside the words "arm's side". The picture shows them, and names the pins of the two modules: once they are on, each has its pins in the same places.

![Where the meter goes](first-try.png)

| | Do | Has to show |
|---|---|---|
| 1 | No power, the modules not on yet. The beeper from plus to zero of the supply cable, from "0 V" to "5 V" and to "3.3 V", and on the arm's side from "0 V" to "5 V" | no beep that stays |
| 2 | The same, on ohms: from one "0 V" to the other | 1 MΩ or more: the two sides are apart |
| 3 | 12 V, limit 0.3 A | 0.03 to 0.07 A. "5 V" has 4.7 to 5.2 V. On the arm's side, from its own "0 V", "5 V" has 4.7 to 5.3 V |
| 4 | Off. The modules on. 12 V again, limit 0.3 A | under 0.2 A. "3.3 V" has 3.2 to 3.4 V. On the watch, from its pin GND: 3V3 has the same. The first module's light flashes **four times**, the watch's **five times**, each with a pause and without end. The other way round: off, they sit in each other's place |
| 5 | The same, black tip on GND of the module meant | first module, pin 9: under 0.5 V, the arm's side has its 5 V. Watch, pin 3: over 2.5 V, all three CAN lines are shut: the watch opens them only when the Jetson asks |
| 6 | Off. The power box's main switch off and its mains lead out of the box: then the cable of its signals onto its terminals, and into the board's socket "power box". The box shut and on, then the board | first module, pins 10, 11 and 12: over 2.5 V before the box's reset, under 0.5 V after it, over 2.5 V again once the stop button is pressed. Low means "go" |

**Off at once** when the supply sits at its limit for longer than a second, when a voltage is outside its figures, or when a part gets too hot to touch or smells. Then look for a splash of solder; nothing is tried a second time before it is found.

**Not tried here,** as it takes the Jetson: the six steps of "Tried at every start", for which a joint and the 48 V are needed too, both lines to the Jetson, the lights and the triggers. None of the programs has been on a module yet; what to see is written once one has.

## Debugging

- **With the arm on,** the probe's USB cable goes through an isolator, or the probe hangs on the Jetson and the computer comes in over the network. A bare probe on an earthed computer joins the two sides, and the watch stops the arm.
- **Two plugs beside the modules,** opening upwards, JST SH with 3 pins, as the Raspberry Pi Debug Probe has them. The probe's plug may also go into the lights' wider socket of the same kind, at the board's edge: its 5 V can cost the probe. The modules have their pads underneath, at the USB end. Three short straight wires are soldered to them first; they go into three holes of the board as the module goes down, and are soldered from below.
- **A breakpoint stops the arm.** Held in the first processor, the joints lose their heartbeat; held in the watch, the gates shut within 4 ms.

## What both programs have to keep

- **Before anything is driven, each program finds out in which module it runs,** as the two debug plugs are alike: GP4's own pull-down on and its input off for 5 ms, then its input on, and read. High: the first processor's place, where a resistor of 10 kΩ holds it up. Low: the watch's. In the wrong one the program does nothing but say so. The input is off meanwhile because of E9.
- **The first "go" since the board got its power counts only after both quick contacts have been seen at "stop".** One pin stuck at low would otherwise read as "go" for good, in both processors.
- **The chip's own pull resistors stay off** on GP9 to GP13 of both, on the first processor's GP1 and on the watch's GP15.
- **On a line where nothing is acknowledged for 100 ms, or where more frames were broken than whole in 100 ms, the first processor stops sending.** It drops the frames that wait and tries one frame a second, for 5 ms at most, until one is acknowledged or it hears another. It starts can2040 anew at every try, as that gives up no single frame. It goes on listening and acknowledging meanwhile, or nobody could find out that the line is well again. The computer shows which line it is, and that a broken wire does this, or one that touches 48 V.
  - Broken frames are can2040's `parse_error`, whole ones those sent and heard. Its `tx_attempt` does not serve: it also counts a frame that only let a more urgent one go first.
  - One exception: while the gates are tried at the start, for one second, it goes on sending whatever happens. The watch has to see that nothing comes through a shut gate.
  - Why: with a wire on 48 V it is the sending that heats. can2040 repeats a frame for ever. The CAN part would take up to 3.6 W and save itself only by switching off at 170 °C, again and again. With one try a second it takes 0.02 W on top of the 0.3 W that leak through it.
- **The watch permits the hot tool's 24 V as it opens the gates:** GP6 changes every 0.125 ms by its main loop, never by a timer. It stops it with the gates, whatever shuts them.
- **A relay that sticks shut shows only at the tool.** So before each start with a hot tool on, the watch holds GP6 still at high, then at low, and each time the tool has to fall silent and then report that it starts anew: its board lives on those 24 V and lasts some 30 to 50 ms without them. If it goes on speaking, the relay is stuck and it is not heated.
- **Between two trials of the clamp GP7 rests down for 0.3 s.** The base's T board says whether the clamp answered.
- **When the first processor has no 3.3 V,** the watch reads every signal as "go". The gates are shut then by themselves.

## Tried at every start

Before a joint is switched on, in this order. For steps 3 to 6 the first processor sends, on each line, a message that asks nothing of a joint. The 48 V has to be on: a message that nobody acknowledges is not heard by the watch either.

| Step | Done | Pass |
|---|---|---|
| 1 | the sides, as they are | the swing is 0.93 to 1.05 of the full one |
| 2 | the test's relay on, then off | under 0.93, then as in step 1 |
| 3 | the watch's pin stands still at high; the first processor says yes | shut within 4 ms by the read-back pin, and the watch hears nothing on A, B or C |
| 4 | the same, the pin still at low | the same |
| 5 | the watch says yes, the first processor says no | the watch hears nothing on A, B or C |
| 6 | both say yes | the read-back says open, and the watch hears the message on all three |

**Steps 1 and 2** take 15 s. They run when the board gets its power, and again when a person sets the arm up after a finding, not after every ordinary stop: the look every five seconds goes on anyway.

**Fail, in any step:** the gates stay shut, no joint is switched on, and the Jetson shows the step and the line. Nothing is tried again by itself; a person starts it anew.

## Copper

Four layers, all parts on top. The first inner layer is the two grounds, the second the supplies: 3.3 V, and on the arm's side its own 5 V. The 5 V reach the converter on the inner layer too, and the lights by a wide track. The holes are not filled, so the board's rules allow none in or at a small pad, where it would drink the solder. Small means under 1.3 mm.

By hand come only the two modules. The converter is on the maker's list like every other part, as on the forearm board. It goes in one way round only: seven pins in a row with a gap after the third, and the board has no hole where a turned one would need it. The modules stand on pin strips no wider than 2.54 mm, the strips' short ends down and the long ones cut off above: the ground runs through beneath them, a USB plug of any make clears the board, and the short row of pins lets each go in only one way round. **The first module stands 2.5 mm above the board, the watch 5.1,** on a second plastic strip: 13.5 mm in front of its USB stands the supply's socket, 4.3 mm high, and only so does a common straight plug pass over it, up to 12.4 mm wide, 6.5 thick and 35 long. For the second strip the pins are pulled out of a spare piece, and its plastic is slid over the long ends. These have to be 6 mm long: 2.5 are left above the module to solder. Its top is then 9.3 mm above the board, in a room of 30, and on the arm nothing stands above it.

## Room

120 x 75 mm, holes Ø3.4 at 112 x 67. Parts to 30 on top, 6 underneath. In `arm/bought.toml` it is the "control board". On the -y edge, where the trunk passes, stand the plugs of the arm's side: the watch's outputs, the power box, CAN A, B, C. Every second one opens upwards, so that a hand can reach each latch; for 10 mm behind those two nothing on the board is higher than 4.3 mm. On the +y edge stand those of the computer's side: supply, the watch's USB, the Jetson's serial line, triggers, lights. So no cable of one side crosses one of the other, and the arm's 48 V pass beside the arm's side of the board.

## Done when

- `python Hardware/boards/check.py control` passes, and its STEP file sits in the arm's model.
- Each case above has been gone through on the finished circuit, by simulation where volts move fast and by the datasheets otherwise.
- A reader who did not draw it has gone through circuit and copper with the datasheets.
- The firmware is built for exactly these pins.
