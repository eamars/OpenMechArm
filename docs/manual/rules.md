# Rules

[All pages](README.md)

What holds at every step. Each step names those it needs most.

## Up and front

Up, down, front and rear are as the arm stands in its zero pose: stretched out forward, over the two reference holes. Left and right are those of somebody who stands behind it and looks the way it reaches.

## Places on the bench

Every hole in the bench top is measured from two edges of the base plate: from its rear edge, to the front of it or behind it, and from its side edge beside the touch probe's two posts straight across, towards the other side. [The bench from above](../pictures/bench.svg) shows them all with the same figures. There that side edge is the left one, as the drawing is made for a person who stands at the front and faces the arm. The base plate and each foot are the template for their own holes, and 3 mm off do no harm. Before drilling, look below: no hole may meet a beam of the bench's frame.

## Faces at a joint

Where one of our parts meets a joint, on its ring or on its output, both faces are wiped with alcohol right before they meet, every time: clean and dry, with no oil, no grease and no thread glue between them. At a hard stop friction alone keeps the joint in its seat, and with it its zero.

## Screws into a joint

Every screw that goes into a joint: class 12.9, medium thread glue on its end only, no more than stays in the thread, tightened crosswise in three rounds to 30 %, 60 % and all of its torque, 2 N·m for M3 (the joint maker's manual, 3.3). After the last round each head gets a dot of paint, and the dots are counted: every hole has its screw, as with one missing little is left in hand at a stop.

## The step's own bag

Each step's screws come out of that step's own bag (python CAD/fasteners.py kits). A screw one length too long stops at the end of the joint's thread before it clamps anything, and still feels tight; one too short holds by 2 or 3 mm. After the first round every head sits on its seat; where heads lie sunk in a recess, as on the wrist, a wrong one stands 1 mm higher than its neighbours.

## Turning a joint

A real joint turns only under power, its brake opened by command: with the power off the brake holds it where it is. While the arm is built, both are done with the joint maker's own program, one joint at a time through its service socket, as in the step of each joint's first power. Before the bench lead's power plug goes in, the joint's other power socket has its empty plug: its pins are bare and carry the 48 V too. The brake then stays open until it is told to shut: before J2's or J3's is opened the arm is propped or held, and nobody walks away. Each time it ends the same way: the brake shut (P01.11), then back to automatic (P01.10). NEVER SAVE while a brake is on manual: the joint would wake with its brake open each time the power comes on, and the arm would fall. The printed dummies of the trial build turn by hand.

## The ring on the earth wire

It shows for good whether the wires through J4 or J6 are twisted by a whole turn. A piece of shrink sleeve, 10 mm, a dark one, goes loose onto the green earth wire while that wire's end is still bare. The tie beside it is pulled tight on this wire above all, as the ring tells nothing if the wire rolls there. With the joint's zero pin in and the wires tied on both sides of it, the ring is pushed to where the wire leaves the back of the joint, 5 mm off it and clear of the tie, as a ring that touches the tie hardly turns, and shrunk on there. Then a stripe of paint along the ring, on the side that looks up as the arm lies stretched out. Later, after any repair for which these wires were out or the joint was off: the zero pin in, and the stripe has to look up again. Up to an eighth of a turn to either side is nothing. Further round than that, and the joint stands a whole turn off: the wires come off on one side and are laid once more. With the skin on, the forearm's deep shell comes off to see J4's, the shell of the wrist's second half to see J6's. From the first hold on, these two joints are turned only by the maker's program, by its jog buttons and by the few degrees a step asks for, and on the finished arm only by the arm's own page, which keeps them inside their travel.

## At its zero

The wires through a joint are clamped while it stands at its zero. That is where the zero pin, a loose steel pin of Ø4 x 60, goes by hand through the round hole in the part that holds the joint and on into the slot of the part on its output. The steps say when a joint is brought there: soon after the part on its output is screwed on, on the bench lead and the service lead, with the maker's program, turned slowly by its jog buttons until the slot stands behind the hole and the pin goes in without force. It is never turned with the pin in it. The first time, a real joint is told that this is its zero, as a new one may show any angle there: the brake shut and back on automatic, the pin in, P02.62 left at 35, a double click on P02.63, then Save; the pin out, the power off and on again, and now the program has to show about 0. This way is the maker's, from the joints' user manual, page 87; nobody has tried it on a real joint yet. A joint that was never told so cannot get its exact zero from the arm's own page later. At the end the pin is out, the brake shut and on automatic, the power off: the brake keeps the joint where it is. Before a hold is closed the pin goes in once more, as a check, and comes out again. J4 and J6 have no stop: their pin fits after a whole turn as well, and then the wires through them are twisted by that turn. So at these two the pin is in before the first wire goes through, with a flag of cloth tape stuck round its outer end, which keeps it from sliding out and is seen from afar, and [a ring on one wire](#the-ring-on-the-earth-wire) shows a turn too many ever after. On the finished arm J4's pin goes in only with J5 turned to about 30°, the wrist bent down: nearer to 0 J6 is in its way, further round the wires behind J6. On the finished arm the pins go in with the skin on, through round holes or past an edge. Only for J1's two pieces come off first, behind the base: the corner, then the large one. [How a zero is taken again](../zeroing.md) has a page of its own.

## Before it is hidden

A step that says something will be hidden is the last chance: pull each wire by hand, and measure with a meter from the earth lug to the bare metal and to the joint's housing, before going on: well under 1 Ω.

## The T board's plugs

With our own boards. Each plug's name is printed beside its socket. The plugs with 48 V are alike, and all of them are live: changed over they harm nothing, but then the board measures its current wrongly. So 'in' takes the wire that comes from the power box's side, '48 V on' the one that goes on, '48 V joint' the joint's. Each goes in one way only, plus at the end with the square corners, straight, until it is home, and never with the power on. 'CAN in' and 'CAN on' are alike, too, and are one line. No two of the other plugs have the same number of pins.

## Temperature sensors

With our own boards. One that is glued: the spot rubbed with fine paper and wiped clean, a drop of epoxy as large as a lentil over bead and spot, and cloth tape over its wire beside it, which stays on, so that no pull comes on the bead. The first of the shoulder is not glued to anything: it hangs free on its wires, as it feels the air. On a T board they share one 10-pin plug with the mark's sensor and with the resistor that tells the board which joint it serves: how large it is, and on which pins, [the page on cables](cables.md) says at that joint's sensors. A board with another one's plug speaks for the wrong joint.

## Crimping a GH contact

Strip 1.5 mm. The front wings close round the bare strands and carry the pull: pressed, they stand 0.50 to 0.54 mm high. The rear wings are pressed separately, and tighter than usual, as our wire is 0.05 mm thinner than the contact asks for: until they touch the insulation all round without cutting it. A good one has every strand inside the front wings, none cut off, and the insulation ends between the two pairs. A bad one is cut off and made anew, never pressed a second time: the wire is long enough for that. If a contact does not click into its housing, turn it over; do not force it, as it has a small tongue on one side only. The first three contacts go on scrap wire, and each has to hold 1 kg hanging from it, before one goes on a cable.

## Measuring a cable

Every cable made here is measured once both its ends are on, before they go in: the meter from each pin, lug or bare end to the one it belongs to. [The page on cables](cables.md) names them all, pin by pin. If one end had to go in first, as before a bore, it comes out again for that. A swapped pair shows nowhere else before the power is on. Once everything is in, each of our boards has a hole for the meter's tip at every voltage and at every CAN line, with its name beside it: so a line is followed from board to board with all plugs in.

## Twisting a pair

A twisted pair, for CAN and the cameras' USB: 6 turns in every 100 mm, 5 to 7 at any place, the same all along; snug here and loose there costs a camera part of its signal. Only the two wires of the pair, both cut 5 % longer than the pair is to be: [the page on cables](cables.md) gives both figures. One end of both between the vice's soft jaws, the other in the chuck of the cordless drill, pulled just straight, and the drill turned slowly. Thin Teflon springs back: a short piece first shows how many turns more it takes. Then let go, and count along a ruler at both ends and in the middle. The two wires touch all along, with no loop, above all where they bend. Only now it is cut to its length, as twisting makes it about 1 % shorter. At a plug no more is untwisted than its contacts need.

## Ends that wait

Wires whose other end is finished before its board or plug is there do not dangle meanwhile. They are laid together, and a strip of cloth tape goes round them and onto the metal beside, clear of all threads and faces that a part still sits on. It comes off again when the board comes.

## Sleeves in a bore

In each joint's bore the wrist camera's four thin wires turn beside the 48 V and might rub through: there, and only there, they wear a piece of thin Teflon sleeve, one at each of the six joints. Each piece of that line that goes through one of the first three has one, the wrist's has three. [The page on cables](cables.md) gives each one's length, 4 mm shorter than the way between the joint's two holds. Never longer: a hold that closes on a sleeve does not grip the wires in it. One piece is cut and tried first: the four have to slide through. Each lies in the middle, close to both holds. In the holds on both sides of each bore the wires lie bare. The four are the USB pair, white and orange, twisted, through the holds too, with red and black beside it, not twisted in. The pieces go on before the second end gets its contacts, as crimped ones do not pass: all four wires at once on a thread, their ends tied to it one behind the other.

## Gripping the wires

Beside a joint's bore each wire is gripped, the thin ones too: one that turns on past its hold bends where it turns, and breaks long before its time. So the wires lie bare in the round groove of a printed hold, its ends rubbed smooth before, and two cable ties pull them into it; on wrist bracket 1, where there is no depth for that, they lie in a row on a tongue, under three ties. Each tie is pulled as hard as if 3 to 5 kg hung on its end; its head lies beside the wires, not on them, and what is left over is cut off flush. An arch over flat wires holds nothing, it only guides. All that goes through a bore goes through the hold behind it, from the hold's far side: also a wire that comes from the joint's own second plug, from the board beside it or from an earth lug. It runs back beside the hold, round, and in with the others; straight from the plug into the bore nothing would hold it. Its length to cut counts that way.

## Power plugs

At a joint a tie holds the power plug's wire within 30 mm of it, or it may shake loose: the plug has a small nub that snaps, but its maker says nowhere how hard that holds. The gripper's motor has a plug without one. The steps name each tie. First the plug is pushed home, then the tie: snug, but not as hard as those in the holds, as most of these have nothing firm under the wires. Between tie and plug the wire stays a little slack. Then a gentle pull at the wire behind the tie: the plug must not move. On our own boards these plugs snap in and get no tie, but for the tool's on the forearm board, the only one without a nub. How a plug is soldered on, at the bench or at the arm: [Ends made at the arm](ends-made-at-the-arm.md).

## The pull test

At each hold on either side of a joint's bore, as soon as it is closed: every wire is pulled and turned gently by hand, one after the other. None may move in it. If one does, the ties are cut, or the hold is opened again, a turn of cloth tape goes round the wires there, and it is closed anew; on wrist bracket 1 only new ties, no tape, as J5 passes close over them. Teflon slowly gives way where it is pressed: after the first weeks the same test once more behind the elbow, behind J5, and on wrist bracket 1, where fingers and small pliers get to the ties with J5 turned 45°. There the test counts most: if a wire moves, a new tie goes on at once, with the wrist closed, pushed through under the tongue.

## 30 mm to spare

At nearly every plug and lug the wire is 30 mm longer than its way. What is over lies as one small bow between there and the first tie, where the pictures show it: not pulled straight as a tie is closed, not under a tie, and never pushed on into a joint's bore, where it would wear. At a joint's power plug the tie that holds it comes first, and the bow lies beyond that tie, so that nothing swings on the plug. If that end ever goes bad it is cut off and made anew, and the wire is still long enough, once. Where the trunk ends beside J1, J2 or J3 there are 100 mm and more between the last tie and the plug, as [that plug is soldered on at the arm](ends-made-at-the-arm.md): enough for two more tries. The few ends without any are named at their cables: there a bad end means a new wire.

## The pad board's glue

Four dabs of the elastic glue hold it, never epoxy: so a board with worn pads comes out again. Each dab is some 5 mm long and sits in the corner between the board's edge and the wall round it, the four evenly spaced. None goes under the board, into the slot, onto the pads or higher than the plate's face, and none onto the small fuse beside '+.1A', which it would spoil. The board is pressed onto its ledge for five minutes, and the tool stays away from the arm for a day. Then the pads are wiped with alcohol. To take the board out, a thin blade goes through the four dabs, and what sticks to the plate is scraped off.

## An earth lug

An earth lug takes one wire. On every link but the base two lie under the one screw: the lug of the wire that comes through the joint, crimped on only behind the bore, and the lug of the wire that goes on. On the base plate they are the power box's and the one that goes on. They lie one on the other in a V, the sleeves side by side: flat back to back, one sleeve would press on the metal and lift them. So a wire is changed without cutting the other. The meter from each of the two to the bare metal. If the bench test asks for a thin wire from pin 3 of a joint's CAN plug, it is crimped into the lug of the wire that comes, on the link that the joint is screwed to.
