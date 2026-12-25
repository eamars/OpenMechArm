# Converter's board

One, soldered onto the nine pins of the 48 to 24 V converter on the forearm (XP Power QSB30048S24, [its sheet](https://www.xppower.com/portals/0/pdfs/SF_QSB300.pdf)). It carries what the converter wants close by, and what keeps it off. The fuse, and the guard against plus and minus changed over, are on the [forearm board](../forearm-board/README.md). The circuit is drawn, the copper is not.

## What it does

- **Its wires are soldered to it on the bench,** each through a second hole that takes the pull: two of 16 AWG with ring lugs for the 48 V, and one cable with the 6-pin plug: 24 V and its return on two wires of 18 AWG each, and one thin wire, "may run".
- **The converter is off by itself** and runs only while "may run" is high. So it is off when that wire breaks, and when the forearm board has no supply.
- **300 µF at 100 V before it, 660 µF at 50 V behind it.** Its maker asks for 220 each.
- **Two small capacitors to its case,** which is the forearm's metal, so that its switching runs in a small circle and not through the arm. They pass no steady current: earth is still joined in the power box only.

## Room

The converter is screwed down first and its four screws stay in reach. Above it stand 17 mm to the forearm board, and the elbow's wire clamp takes the middle of that.

## Done when

- `python Hardware/boards/check.py converter-board` passes, and its STEP file sits in the arm's model.
- A reader who did not draw it has gone through circuit and copper with the data sheets.
