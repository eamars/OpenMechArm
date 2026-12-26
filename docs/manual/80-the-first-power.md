# The first power

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

## Tools

- Wire stripper for 0.08 to 2.5 mm², and a side cutter
- Crimping tool for ferrules of 0.25 to 6 mm²
- Screwdrivers: slotted 3 mm, cross PH1 and PH2
- Multimeter with a beeper, for 230 V mains (CAT II or better)

In the pictures each cable is a line in the colour of its signal, from a dot to a ring; a cable is named by where it goes. A ring or dot with a point in it leaves the picture there, through a joint. The lines are a map, not a measure: they show between which places a cable runs and round which side, side by side where they lie in one bundle, not in which order. Where a line is dashed, the cable is hidden there, behind or inside what is drawn. A joint has two sockets each for power, CAN and the safety line, and the two of a pair are joined inside: first and second only name their places in the picture. "Comes later" stands at what a later step fits, "connected later" at what is there already: until then the cable's end waits.

![What the colours mean](wire-colours.png)

### Step 80

Before the whole arm gets power for the first time, the trunk's two wires still off the power box, the forearm board's fuses in. The empty plugs come off the free power sockets of J1, J2, J3, J4 and J6, and the meter goes from the trunk's plus to the plus of each, from its minus to the minus of each; J5 lies on the way to J6. Between plus and minus it may chirp once, as capacitors fill, but not go on. On every board red lies on the three lugs marked +, black on the three marked -. The empty plugs go back on: those pins are live. With our own boards then the meter between the two wires of each of the three CAN lines. 60 Ω: both its ends are there. 120 Ω: a resistor or its fuse is missing at one end.

### Step 81


Plugged in now, laid before:

- **earth, to the base plate** into the power box (green on "earth"); its other end is at the earth lug on the base plate.
- **trunk, to J1** into the power box (red on "48 V, plus", black on "48 V, return"); its other end is at the T board at J1.
- **safety line, to J1** into the power box (white on "safety line 1, plus", grey on "safety line 1, return", blue on "safety line 2, plus", purple on "safety line 2, return"); its other end is at J1.
- **power box's signals** into the power box (brown on "safety relay, contact 13-14", orange on "safety relay, contact 23-24", yellow on "48 V is there", black and grey on "signals, return"); its other end is at the control board.

The arm's wires onto the power box, its mains plug out. Their bare ends go with the sleeve through the gland in the box's wall, and only then, inside, does each get its ferrule; the thin ones one of 0.25 mm², their strands folded back once. Each thin wire keeps a small loop behind the gland, so that no pull reaches its terminal. Then each by its colour onto the terminal with its label. After that, before the box is switched on, the meter from each terminal to its pin in J1's plugs and in the control board's, which come out for it once. Last the earth: the mains lead in the box, but not in the wall, and from the earth pin of its plug to the bare metal of the tool flange under 1 Ω. Without it the first fault puts 230 V on the arm, and no fuse blows.

While a joint is on the bench lead the arm's own wires are off these terminals, now and later.

### Step 82

J1, J2 and J3 from stop to stop, one after the other, by hand: with real joints that one's brake opened by command, somebody holding the arm. The control board drives no joint that far, so it is the maker's program again. Before the next joint this one's brake is shut and back on automatic, nothing saved. Watch the wires: none may pull or rub.

### Step 83

Now every joint's zero, and not before: a joint that was past its travel is in doubt until its zero pin has been in again. One after the other each is brought to where its pin goes in all the way. With real joints then, the arm on its brakes and the pin in, that joint is told to take its zero there; it keeps it with the power off. The pin comes out before the arm is switched on again. The control board lets no job run before it has had all six.

### Step 84

Each joint slowly from limit to limit, real ones under power, the dummies by hand: J4 and J6 to 170° and no further, as they have no stop and only the wires would end their way; J5 to 107°, as its two brackets meet at 111°, metal on metal. Watch the wires once more.
