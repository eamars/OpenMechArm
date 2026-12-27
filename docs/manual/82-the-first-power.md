# The first power

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there. Its pictures are of the model d751713988987e9331980363e24189ce -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## Hardware

| Name | Quantity |
| --- | --- |
| Wire ferrules with a plastic collar, mixed: 0.25, 0.5, 1, 1.5 and 2.5 mm² | 1 |

The plugs, contacts, lugs and sleeves at the cables' ends are on the list of [the cables' page](cables.md#hardware).

## Tools

- Multimeter with a beeper, for 230 V mains (CAT II or better)
- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Crimping tool for ferrules of 0.25 to 6 mm²
- Screwdrivers: slotted 3 mm, cross PH1 and PH2
- USB serial adapter, its signals at 3.3 V and switchable to 5 V, with TX, RX and GND on pins
- USB isolator, full speed (12 Mbit/s), that feeds 5 V and 200 mA or more to what hangs behind it
- Zero pin Ø4 x 60, needle roller, bearing steel

In the pictures each cable is a line in the colour of its signal, from a dot to a ring; a cable is named by where it goes. A ring or dot with a point in it leaves the picture there, through a joint. The lines are a map, not a measure: they show between which places a cable runs and round which side, side by side where they lie in one bundle, not in which order. Where a line is dashed, the cable is hidden there, behind or inside what is drawn. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits.

![What the colours mean](wire-colours.png)

### Step 82

Before the whole arm gets power for the first time, the trunk's two wires still off the power box, the forearm board's fuses in, nothing switched on. First by eye, board by board: red lies on every terminal marked +, black on every one marked -. On each of the three T boards the trunk's wire whose flag names that board as its end, not the tap's, lies on the + with 'in' beside it: the meter cannot tell this + from the other two. On the forearm board no screw is empty. Then the meter on its beeper. The empty plugs come off the free power sockets of J1, J2, J3, J4 and J6; J5 has none free and lies on the way to J6. + and - are moulded into each of these plugs: held beside its socket the way it sat, it says which pin is which. From the trunk's red to the plus of each socket it beeps, and from its black to the minus of each. Between plus and minus it may chirp once, as capacitors fill, but not go on. One that stays silent, or one that goes on between plus and minus: the trunk stays off the power box until the lug, the plug or the fuse behind it is found. The five empty plugs go back on, as those pins are live from now on. With our own boards then the three CAN lines, on ohms, all their plugs in. On the control board, at the legs behind each of the three sockets, seen with the plugs towards you: the left leg against the middle one shows about 60 Ω, 58 to 66, as each end of the line has its 120. About 120: one end is missing. That plug comes out and the same two legs once more: still 120, and it is the far end, its resistor, the fuse beside it or a plug on the way; nothing, and it is the board's own. Near 0: the two wires touch, or the tip touches both legs. Nothing at all: both ends are missing. The arm gets no power before all three are right.

### Step 83


Plugged in now, laid before:

- **earth, to the base plate** into the power box (green on "earth"); its other end is at the earth lug on the base plate.
- **trunk, to J1** into the power box (red on "48 V, plus", black on "48 V, return"); its other end is at the T board at J1.
- **safety line, to J1** into the power box (white on "safety line 1, plus", grey on "safety line 1, return", blue on "safety line 2, plus", purple on "safety line 2, return"); its other end is at J1.
- **power box's signals** into the power box (brown on "safety relay, contact 13-14", orange on "safety relay, contact 23-24", yellow on "48 V is there", black and grey on "signals, return"); its other end is at the control board.

The arm's wires onto the power box. Its main switch is off and its mains lead out of the box itself, as in step 1: with only the wall plug out there are still 230 V inside, from the UPS. The wires' bare ends go with the sleeve through the gland in the box's wall, and only then, inside, does each get its ferrule: 1.5 mm² the trunk's two, 0.5 mm² the earth, 0.25 mm² the thin ones, their strands folded back once. The two returns of the signals share a terminal: both go into one ferrule of 0.25 mm², not folded. Each thin wire keeps a small loop behind the gland, so that no pull reaches its terminal. Then each by its colour onto the terminal with its label. Now the meter, from each terminal to the far end of its wire: the trunk's two to a + and to a - on the T board at J1, the earth to bare metal of the base plate, the thin ones to their pins in J1's plugs and in the control board's, which come out for it once and go back in until they click: nothing later shows that one was left out. The five terminals that are one point beep to each other's wires as well; nothing else does. A wire that is silent, or that beeps to a wrong place, is put right before anything goes on. Last the earth: the mains lead into the box, its own plug in nothing, and from that plug's earth pin to the bare metal of the tool flange under 1 Ω. If it is more, no mains before the loose place is found: without this earth the first fault puts 230 V on the arm, and no fuse blows. Then the box is shut.

While a joint is on the bench lead the arm's own wires are off these terminals, now and later.

**Its wires are being redrawn:** see [the first page](README.md).

### Step 84

The arm's power comes on for the first time. No tool is on the arm. It lies stretched out level, as it was built, with a block of wood under the elbow and one under the wrist, just touching: a joint that was saved with its brake on manual would open it now, and this is the moment it would show. Two people, and nobody within 1.2 m of the base: one stands at the power box, which is that far away, the grip in one hand, the stop button in reach of the other. The computer's power brick is not in the UPS yet, so the computer and the control board have no power. The mains lead's plug into the UPS, the UPS on, the main switch on. The grip held in its middle, the reset pressed and let go: its lamp lights, and within two seconds the arm has its 48 V. On its brakes nothing moves. A joint that moves, something that smells, smokes or ticks: the button at once, then the main switch, and the mains lead out of the box. The arm's wires come off the terminals again, and the checks of the last two steps are done once more. If all is quiet for a minute, the second person goes round the arm and looks for a light at every joint, on the face with its sockets, J1's from below (the joints' user manual, page 47; its colour says nothing yet). Only these lights show the 48 V. The lamp hangs on the safety relay, and is lit with a blown fuse as well. A joint that stays dark: off, and its plug and tap are looked at. Then the button: the lamp goes out, and within three seconds the joints' lights as well. The same once more with the grip let go. After a stop five seconds pass before the reset. The grip is held in its middle for as long as the arm has power. Whoever works the computer holds it, in the other hand, and nobody else gives the arm a command: so the one who starts a move can stop it. From now on every day begins like this, before anything moves: the grip in its middle, the reset, the lamp is lit; the button pressed, and it goes out; the button let go, the reset, and it has to light again. If it stays dark, nothing is used until the reason is found: the lamp goes out even if only one of the button's two contacts opens, and only the refused reset shows that.

### Step 85

J1, J2 and J3 from stop to stop, by hand: the dummies as they are, real joints by two people, one at the arm, the other at the computer with the grip. The control board drives no joint that far, so the computer's brick stays out of the UPS, and it is the maker's program again, by the service lead in that joint's service socket, as in step 3. J1's is in its underside, J2's and J3's in the end that looks away from the arm's bars; the empty plug with the dot of paint marks it. While that plug comes out and the lead goes in, and again when they change back, the main switch is off and the joints' lights are out. The two blocks of wood away. For each move the program takes control (P01.00 to PC), the one at the arm takes hold with both hands, and only then the brake goes to manual (P01.10) and open (P01.11). At the end the brake is shut (P01.11) and back on automatic (P01.10), control back to CANopen, nothing saved, and only now do the hands let go. In this order, as the arm meets the bench in another. J3: the forearm, held at the wrist, about 4 kg there, from level straight up. J2: the upper arm, held at the elbow, up to 7.5 kg there, from level straight up; the forearm then lies level and points to the rear. On to J2's stop behind, back past upright and down to its stop in front, and upright again. Somewhat before it stands upright its pull changes sides: the hands that held it up now hold it back. J3: the forearm to its one stop and to the other. It passes the upper arm with 2.5 mm to spare and cuts like scissors: no finger on the edges of the two bars. Last J1, which turns level and falls nowhere. The one at the arm stands beside it, never under it. Watch the wires all the way: none may pull or rub.

Mind: [Turning a joint](rules.md#turning-a-joint).

### Step 86

Now every joint's zero, and not before: a joint that was past its travel is in doubt until its zero pin has been in again, and the control board lets no job run before it has had all six. No tool is on the arm. The dummies turn by hand. Real joints are moved by the arm's own page, opened on a laptop or tablet in the same network. The arm's computer has no screen, and nothing with an earth of its own is plugged into it, a monitor above all: the control board looks for such an earth and then lets nothing move. The computer's brick goes into the UPS first, which gives the control board its power too; then the arm's power as every day, the one at the page holding the grip. The page offers a joint's zero only if the joint itself shows less than 10° at its pin, as it does since it was told its zero at its first pin. The page says at each moment what comes next: switched on, the joint goes 5° or 1° at a time to where its pin goes in, nobody nearer than 1.2 m while it moves. No move is tried first here, as no zero is known yet: look before each one. Then the brakes on. Only on its brakes does a hand go to the arm: the pin goes in without force, all the way, or the joint is not there yet. Then 'It is in: this is zero' on the page; the joint keeps it with the power off. Now the pin comes out, before 'The pin is out, no tool is on: switch on' is pressed for the next joint, as the arm cannot feel that it is in. The page takes the joints in this order: J2, J1, J3, J4, J5, J6. For J2 the elbow is first turned until the forearm points up, or it goes into the bench. For J3 the arm lies stretched out level: that space has to be free. For J4 turn J5 45° aside, which the page does not ask for: its pin is not reached otherwise. Where the pins go in: J1's from above, beside the shoulder joint's body, through the bracket's foot into the top plate; J2's through shoulder bracket and upper arm; J3's through upper arm and forearm; J4's through end wall and wrist bracket 1; J5's through both wrist brackets; J6's through wrist bracket 2 and the flange.

**Not there yet:** The arm's own program moves only the simulated arm so far (docs/todo.md, 'The chip's own layer of all our programs'). Nor does anything open its page on the real arm yet. Real joints wait for both in this step and in the next; the dummies do not.

Mind: [At its zero](rules.md#at-its-zero).

### Step 87

Each joint slowly from limit to limit: real joints by the buttons of the same page, 20°, 5° or 1° at a time, by whoever holds the grip, the stop button in reach, nobody within 1.2 m. First the upper arm upright and the forearm level, on the page J2 at -90° and J3 at 90°: from there every joint reaches both its limits past the bench. The page shows each joint's angle and tries every move first, against the arm, its bench and the tool holders, and against nothing else that lies about. A step that would touch one of them or go past the limit is refused whole, so the last degrees go by 1°. The limits: J1 ±155°, J2 -110° to +3°, J3 ±150.5°, each a few degrees before its stop, so nothing is met. J4 and J6 ±170° and no further, as they have no stop and only the wires would end their way. J5 ±107°, as its two brackets meet at 111°, metal on metal. Dummies show no angle and are turned by hand: J1 to J3 to their stops, J5 until its brackets almost meet, J4 and J6 from their zero a little less than half a turn to each side, for which a line of tape across joint and output at the zero shows where half a turn would be. Watch the wires once more.
