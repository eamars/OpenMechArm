# Converter's board

One, soldered onto the nine pins of the 48 to 24 V converter on the forearm (XP Power QSB30048S24, [its sheet](https://www.xppower.com/portals/0/pdfs/SF_QSB300.pdf)). It carries what the converter wants close by, and what keeps it off. The fuse, and the guard against plus and minus changed over, are on the [forearm board](../forearm-board/README.md). Circuit and copper are drawn, and somebody who did not draw them has read both.

## What it does

- **Its wires are soldered to it on the bench,** and a cable tie through two holes takes the pull off them: two of 16 AWG with ring lugs for the 48 V, and one cable with the 6-pin plug: 24 V and its return on two wires of 18 AWG each, and one thin wire, "may run".
- **The converter is off by itself** and runs only while "may run" is high. So it is off when that wire breaks, and when the forearm board has no supply.
- **272 µF at 100 V before it, 330 µF at 50 V behind it.** Its maker asks for 220 before it, and names no least figure behind this model. Before it stand four of 68 µF, JIERR JVJ100V68M10X10; behind it one polymer can. Without the four the long wire and the converter would set each other swinging; with them there is room to spare, by sum, also when they are worn.
- **Two small capacitors,** one from its case, which is the forearm's metal, to the 48 V minus, and one from there to the 24 V return, so that its switching runs in a small circle and not through the arm. They pass no steady current: earth is still joined in the power box only.

## Room

- **58 x 61 mm, 1.6 thick, two layers of 35 µm.** A corner of 8.8 x 9.2 mm is left out at each of the converter's four screws, so it can be screwed down with the board on.
- **It stands 1.5 mm over the converter's face,** held by the nine soldered pins alone. The gap is for the seven wires' soldered ends and the two cable ties, which stand out below: cut the ends to 1 mm. Two strips of 1.5 mm lie under the board while it is soldered on and are then drawn out, so nothing is left there to shake loose. The pins stand 4.6 mm out of the converter, so 1.5 mm of each come through.
- **The tall capacitors stand at the upper end,** because the elbow's wire clamp and the wrist's wires take the middle. The one for 24 V ends 1.2 mm under the forearm board, with the heat pad under the converter counted, and 0.7 mm if it comes out 0.5 mm taller, as such parts may; the four for 48 V are 2 mm lower. All else is lower than 3 mm.
- **The wires leave at the lower end.** On top all is plus, below all is minus; between the 48 V side and the 24 V side at least 0.6 mm stay free.

## Before it is ordered

- **The four 100 V capacitors** must be of this type, or one whose own sheet lists 68 µF at 100 V in this size: shops also offer 100 µF in it, which the maker's sheet does not have.

## On the bench

- **The first try is made together with the forearm board:** see [there](../forearm-board/README.md), "First try, on the bench, with the converter".
- **How warm the four get.** Together they stand 0.93 A of ripple at 105 °C. How much comes out of the converter its maker does not say, and it cannot be worked out without knowing the coil inside. So at 200 W their tops are measured: no more than 15 °C above the board beside them. Warmer, and they need company from types with less resistance.

## Done when

- `python Hardware/boards/check.py converter-board` passes, and its STEP file sits in the arm's model.
- A reader who did not draw it has gone through circuit and copper with the data sheets.
