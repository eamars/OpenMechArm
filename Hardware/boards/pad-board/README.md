# Pad board

The tool's half of the [tool mount](../../../docs/mechanics.md): one round board in the back of every tool plate, with eleven bare gold pads for the pins of the [contact block](../contact-block/README.md). It is the same for every tool. Circuit and copper are drawn, and somebody who did not draw them has read both.

## What it does

- **Five pads of 4 mm and six of 3 mm.** A pin may miss the middle by 1 mm and more and still sit whole on its pad.
- **It names the tool** by the resistor from "tool present" to the return. A drop of solder on one of two bridges sets it:

| Bridge | The forearm board reads |
|---|---|
| none, as it comes | 47 kΩ: a plate nobody bridged. **It gets no 48 V,** by the forearm board's circuit |
| A | 4.7 kΩ |
| B | 2.2 kΩ |
| both, by mistake | 1.6 kΩ, which is no tool the arm knows |

- **A forgotten or cracked bridge leaves the tool dead** and harms nothing. A hot tool with a supply of its own stays without a bridge on purpose and says by CAN which it is. Which tool has which: `arm/buses.toml`.

- **The touch probe's contact takes the place of bridge B:** its two wires are soldered to the bridge's two halves, without closing it. At rest the contact is closed and the wire reads 2.2 kΩ; when the probe touches, or one of its wires breaks, it opens and reads 47 kΩ. So the probe needs a contact that is closed at rest, with no light or circuit of its own across it.
- **How good the probe's contact has to be: at most 1.2 kΩ when shut,** with every other part at its worst, if the program takes up to 0.85 V for "at rest", the middle between the two tools. It carries 0.8 mA at rest and sees 8.3 V when open. The wire shows a contact that ages:

  | In the shut contact | The forearm board's converter reads | What it looks like |
  |---|---|---|
  | nothing | 0.59 V | the probe, at rest |
  | 500 Ω | 0.69 V | the probe, at rest. Time to clean it |
  | 1.5 kΩ | 0.85 V | the probe, at rest, just so |
  | 2.4 to 4.3 kΩ | 0.97 to 1.19 V | the tool with bridge A |
  | 180 kΩ or more, or open | 2.49 to 2.70 V | a touch |
  | anything between these rows | 0.85 to 0.97, 1.19 to 2.49 V | no tool the arm knows |

  Reckoned from the usual values, not tried.
- **Neither of the probe's wires may be joined to its body.** The body sits in the arm's metal, and that must not meet the return ("E" and "-" in the table below) or the wire "tool present". A meter shows it before the wires are soldered on.
- **The probe's own cable, cut to about 0.15 m, serves for the pair.** Its jacket ends outside the plate's slot. A screen, if it has one, is cut off there, covered, and joined to nothing.
- **It ties the zero of the tool's CAN line to the return,** by 2 kΩ with 10 nF across it. The arm's side of that line is isolated, so this is the only place where the two meet. Some 0.2 mA flow there in work, 0.4 V (reckoned from the line's parts, which go on up to 30 V apart). **It stays on every tool:** should a hot tool lose its own way back, 12 mA go this way at 24 V. Should 48 V stay on "Z", the resistor takes 1.2 W for good, and is made for 2.
- **Without this board's resistor there is no 48 V.** So a bare tool plate, or a board with a cracked joint there, stays dead.

## Room

- **Ø39.6 mm, 1.0 thick, two layers of 35 µm.** It lies on the ledge in the tool plate's back, its pads 1.0 mm behind the plate's face, so that nothing lying flat touches them. Copper and parts stay inside the plate's opening of 31.5 mm; outside it the board covers the heads of the motor's screws.
- **Two printed lines at its edge show the slot** in the plate, so that it goes in the right way round.

## Putting it together

- **Before it is glued in:** the bridge, then the wires, from the tool's side, soldered on the side of the pads and cut to 0.8 mm there. A cable tie through its two holes takes the pull, head on the tool's side, at the hole beside "E": on the gripper an earth lug lies under the other one. They leave through the slot.
- **Then its first try, with a meter alone:** it needs neither power nor firmware, and a bridge of solder at the small holes would not show in use:

| From | To | Has to read |
|---|---|---|
| "+" | "+.1A" | 1.6 to 15 Ω. Zero: the fuse is bypassed |
| "Z" | "-" | 2 kΩ |
| "-" | "E" | no connection. Joined, the tool's current would find a way through the arm's metal |
| "+" | "-" and "E" | no short |
| the pad for "tool present", on the gold side: red in the picture | "-" | the resistor that names the tool: 47 kΩ with no bridge, 4.7 with bridge A, 2.2 with bridge B, 5 % more or less. The touch probe's board has its contact in place of bridge B: 2.2 at rest, 47 when it touches |

![The pad for "tool present", and one of the return](first-try.png)

- **A tool uses the wires it needs:** 48 V and its return twice each with 18 AWG, earth with 20 AWG to the lug on the plate, CAN high and low twice each.
- **A tool's own board gets four thin wires,** from the block of small holes in the middle: "+.1A", the "-" beside it, H and L. A fuse of 0.1 A sits behind that plus, as a thin wire would not stand the 5 A the forearm board lets through. It resets itself once the 48 V have been off, because nobody can change it on a board that is in its plate. It stands 72 V, and the line has 57.4 at most. It still carries 0.07 A at 60 °C and 0.055 at 85, which is the most it is made for ([Littelfuse 1206L010/72](https://datasheet.lcsc.com/datasheet/pdf/37626601feed40b36f75ec380e8ac883.pdf?productCode=C19630713)); a board like the gripper's takes about 0.02 (reckoned).
- **Z is not a return.** It is the zero of the CAN line, for a tool that needs it by a wire of its own.
- **Four dabs of elastic glue hold it, not epoxy,** so that a board with worn pads comes out again. The glue is ThreeBond 1530B, from -40 to 120 °C ([data sheet](https://conro.com/downloads/Manuals/ThreeBond-TB1530B-Black-Low-Odour-Adhesive-150ml-TDS.pdf)); the plate may come to 80, at worst 91.
  - **Where:** in the corner between the board's edge and the wall of the recess, evenly round it, each some 5 mm long. None under the board, none in the slot, none higher than the plate's face, none on the fuse beside "+.1A": liquids soak into such a fuse and change it ([Vishay](https://www.vishay.com/docs/29264/handlmount-smdpolypptc.pdf), for its own of this kind).
  - **How much it has to hold:** little. The spring pins press the board onto its ledge with some 12 N, and a pull at the wires does the same. Each dab holds about 20 N (reckoned).
  - **Then:** the board is pressed onto the ledge for five minutes and left for a day before the tool goes near the arm. The pads are wiped with isopropyl alcohol.
  - **Out again:** a thin blade through the four dabs. The board is lifted aside on its wires, and what sticks to the plate is scraped off.
- **Why this glue is safe beside the gold.** Silicone sheds light siloxanes, which settle on contacts nearby ([a silicone maker's patent against it](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/4935165)) and can keep a line from closing that carries as little as "tool present", 0.8 mA. This glue is no silicone, and it has neither solvent nor plasticizer that could creep out. ThreeBond lists it as [low in those siloxanes](https://www.threebond.co.jp/product/threebond_1530b/), which is not the same as free of them, and promises nothing about contacts there. So it also cures away from the arm, stays 4 mm off the pads, and the pins wipe the pads at every taking.

## Before it is ordered

- **Finish: hard gold on the eleven pads, 1.27 µm, and ENIG on the rest, from PCBWay.** Plain ENIG is too thin. The pins slide on the pads each time a tool is taken, and [Mill-Max](https://www.mill-max.com/sites/default/files/external/catalog/2021-02/004-022.pdf) asks for hard gold there, as on the fingers of a plug-in card.

| Finish | Gold | Five bare boards, without shipping (order forms, 2026-12-26) | |
|---|---|---|---|
| ENIG, JLCPCB | 0.025 or 0.05 µm | US$18.80 or 35.47 | through after some tens of takings. JLCPCB [has no hard gold](https://jlcpcb.com/blog/pcb-gold-plating-hard-gold-vs-enig) |
| **ENIG, and hard gold on the eleven pads, PCBWay** | 1.27 µm on the pads | US$48.82, the same as its plain ENIG. The form does not count the thickness, so the price after their review is higher | **decided.** Solder stays on ENIG, as thick gold makes it brittle |
| Hard gold all over, PCBWay | 0.13 µm | US$246.80, more for thicker gold | no: dearer, and everything would be soldered onto hard gold |

- **What to choose in PCBWay's form:** "Immersion gold + Selective Hard gold", gold 50 and nickel 120 µin, and "Leadless partially plated hard gold", which needs no extra copper. The areas are the drawing's layer `Hard_gold`, handed over with the others. It is part of the pads' footprints, so it moves with them.
- **How the pins slide:** in the last 0.3 mm of the way down the balls slide in between their rollers and draw the tool to the middle, with all pins pressed by then. So a pin slides as far as the tool lay off: 0.3 mm as a rule, 1 mm at a holder that stands 1 mm off. While J6 turns the ring it is a few hundredths, and nothing once the heads hold. From the simulated arm.
- **The long earth pin scrapes once more as a tool is put back:** the tool has dropped into its holder, the pin still touches by 0.3 mm, and J6 turns back, 0.6 to 0.9 mm under the pin. It presses with 0.5 N then, not 1.9. By the sum below that costs the earth pad 40 % more gold where the two tracks cross: 380 takings, not 540. No job ends by it, as the earth carries no current at work.
- **How long the gold lasts** does not hang on how far the pins slide, as each spot of the pad is passed once either way. Handbook wear gives 540 to 740 takings for 1.27 µm, and may be wrong by ten times. [One plater](https://advancedplatingtech.com/?p=4966) names 10,000 and more for over 1.27 µm, and only "moderate to good" for 0.76 to 1.27. So it is not shown for the 10,000 takings a tool may see.
- **What bare nickel does:** it grows a skin that insulates, and wants about 5 N to be a sure contact ([AMP](https://patents.google.com/patent/US4934968A/en)). The pins press with 1 to 2.

| Line | Bears in the contacts | Beyond that |
|---|---|---|
| "tool present" | some 1,000 Ω: the arm still reads the right tool | "no tool", the 48 V go off, and a job ends |
| CAN | about 20 Ω in each wire | the tool falls silent |
| 48 V | breaks through the skin by itself | the pins get warm: 0.3 W at 2.6 A and 0.05 Ω. Nobody is told |

- **The first hard gold board is looked at with a loupe** after 100, 300 and 1,000 takings: grey is nickel. It passes when there is none, and "tool present" reads as on the first day.

## Done when

- `python Hardware/boards/check.py pad-board` passes, and its STEP file sits in the arm's model.
- A reader who did not draw it has gone through circuit and copper with the data sheets.
