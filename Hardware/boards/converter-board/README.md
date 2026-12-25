# Converter's board

One, soldered onto the nine pins of the 48 to 24 V converter on the forearm (XP Power QSB30048S24, [its sheet](https://www.xppower.com/portals/0/pdfs/SF_QSB300.pdf)). It carries what the converter wants close by, and what keeps it off. The fuse, and the guard against plus and minus changed over, are on the [forearm board](../forearm-board/README.md). Circuit and copper are drawn; the copper has not been read by a second pair of eyes yet.

## What it does

- **Its wires are soldered to it on the bench,** and a cable tie through two holes takes the pull off them: two of 16 AWG with ring lugs for the 48 V, and one cable with the 6-pin plug: 24 V and its return on two wires of 18 AWG each, and one thin wire, "may run".
- **The converter is off by itself** and runs only while "may run" is high. So it is off when that wire breaks, and when the forearm board has no supply.
- **300 µF at 100 V before it, 660 µF at 50 V behind it.** Its maker asks for 220 each.
- **Two small capacitors,** one from its case, which is the forearm's metal, to the 48 V minus, and one from there to the 24 V return, so that its switching runs in a small circle and not through the arm. They pass no steady current: earth is still joined in the power box only.

## Room

- **58 x 61 mm, 1.6 thick, two layers of 35 µm.** A corner of 8.8 x 9.2 mm is left out at each of the converter's four screws, so it can be screwed down with the board on.
- **It lies flat on the converter's face,** held by the nine soldered pins alone. The copper under it is covered by solder mask only: nothing sharp may lie between the two.
- **The tall capacitors stand at the upper end,** because the elbow's wire clamp and the wrist's wires take the middle. They end about 3 mm under the forearm board; all else is lower than 3 mm.
- **The wires leave at the lower end.** On top all is plus, below all is minus; between the 48 V side and the 24 V side at least 0.6 mm stay free.

## Done when

- `python Hardware/boards/check.py converter-board` passes, and its STEP file sits in the arm's model.
- A reader who did not draw it has gone through circuit and copper with the data sheets.
