# Ends made at the arm

<!-- written by CAD/manual.py from [arm/order.toml](../../arm/order.toml): change it there -->

[All pages](README.md) · [Rules](rules.md) · [Cables](cables.md)

Three ends are made at the arm and not at the bench: the 48 V plug behind J1, behind J2 and behind J3, as no plug goes through a bore. J5's and J6's are soldered on the same way, with the wrist on the bench. The same page serves later, when an end has gone bad or a wire through one of the first three joints is broken. A bad wire in the wrist is another job: [the wrist comes off](mending-the-wrist.md) and is mended on the bench.

Nobody has done any of this on a real arm yet. The figures for heat, seconds and force are a guess: first a try on a piece of scrap wire.

**At hand for a plug:** the soldering iron on its stand, the heavy holder with its two clamps, two spare plug halves that are marked and never go onto the arm, shrink sleeve and hot air, the cotton cloth, the meter. **For a new wire, too:** the polyester thread, the polyimide tape, and the nylon line if the old wire is broken. **For a contact of a 3.0 mm plug,** behind J6 or at the wrist camera's wires, the release tool.

## On the finished arm, first

While the arm is still being built none of this is needed: go on with [the plug](#a-48-v-plug-soldered-on).

1. **Find the wire** on [the page of cables](cables.md): the two boards it joins, its length and its ties.
2. **Only for a new wire: the joint it goes through is turned to its zero,** while there is power. The joint itself still has it, as its own wires do not pass its own bore. If the arm's page refuses to move because of the fault, [the joint maker's program](rules.md#turning-a-joint) does it.
3. **No power:** the stop button pressed, the main switch off, the mains lead out of the box, the lights at the joints out. The computer shut down and its brick out of the battery supply, as the wrist camera's wires get theirs from there.
4. **The skin off** over both boards.
5. **The meter on both boards,** from the hole "48 V" to the hole "0 V": under 1 V, or wait.
6. **A photo** of the wires as they lie.
7. **Both ends of the wire unplugged,** [as below](#plugs-out-and-in). A wire that is still plugged in at its far end leads any slip of the iron into that board.

**If a plug got hot,** look at the half on the board, too. Brown or bent plastic, or dark pins: that board is changed as well, or the new plug gets hot again. If the two halves have melted together, the wires are cut behind the plug and the board goes to the bench with it. Then look for the cause: a joint of solder that is dull or cracked, a plug that was not home, a missing tie.

## Plugs out and in

- **By the housing, never by the wires.** A plug that lies on the board is held over and under, one that stands up by its two long sides. Fingertips get to every plug on the boards but three, with all its neighbours in.
- **The three want the slim long-nose pliers:** the joint's CAN at the base, and "CAN in" and the sensors' on the forearm board. They hold the housing over and under, no harder than needed.
- **Of a small plug only about 3 mm stand out of its socket.** So first look which part is the housing and which the socket. Its catch is a tongue on one long side, with a ridge across it where the wires go in. Held as above, one finger or jaw is on that ridge. Pressing it should free the plug, which is tried on a spare plug and socket first.
- **A 48 V plug on a board holds by itself** and wants a firm pull, straight out. It is never pulled or plugged with the power on.
- Two small plugs may look alike and stand on different edges. Before several come out at once, each gets a flag of cloth tape with its name.

## A 48 V plug soldered on

1. **The wires are through the bore and gripped:** the hold behind the bore is closed, the pull test done. At J1, J2 and J3 there are 100 mm or more beyond the last tie.
2. **Bring the end out** towards you, clear of board and metal. If it lies in its loop already, cut the loop's tie, the cutter's flat side on the wires. The dry cotton cloth, folded twice, over the board and the printed parts. The alcohol is out of reach: it burns.
3. **An old plug first comes off:** cut close behind its sleeves, both wires to the same length. The strands have to be bright; dark or stiff ones are cut back further. **Less than 70 mm left beyond the last tie, or less than 130 for the shoulder's '48 V in', which lies further off: a new wire goes in instead,** as below.
4. **A sleeve on each wire now,** 12 mm of Ø4 shrink tube, pushed 25 mm back. Afterwards none goes on.
5. **The new plug onto a spare half,** and the spare half into a clamp. It keeps the pins straight while the plastic is hot, and nothing else is connected to it.
6. **Bare 3 mm,** the length of the plug's cups. Twist the strands and tin them thinly, so that they still go in. Tin the cups.
7. **Red to the cup beside the + on the housing, black to the other.** The iron at 350 to 380 °C lies on the cup, not on the wire, for 3 seconds at most. If the solder has not run by then: iron off, let it cool for a minute, again.
8. **Hold still** until the solder is hard. A firm pull on each wire.
9. **Push the sleeves over the cups** and shrink them, the hot air pointing away from the arm: it softens the printed parts. No metal shows.
10. **The meter, with the spare half still on:** the next section.

## The meter before the first plugging

The plug cannot go in the wrong way round, but it can be soldered the wrong way round, and then plus and minus meet the boards changed over, which they may not survive. Both ends of the wire are still unplugged, with a spare half on each. The meter goes on the bare cups of the two spare halves. First it touches the arm's metal in two places: it has to beep, or the last line of the table tells nothing.

| From | To | It has to |
| --- | --- | --- |
| + at one end | + at the other | beep |
| - at one end | - at the other | beep |
| + | - | stay silent |
| + and -, one after the other | bare metal of the arm | stay silent |

If one is wrong, the plug is cut off and a new one soldered on. If all are right:

1. The spare halves off, both plugs in, pushed until they are home.
2. **On the boards' holes for the meter:** "48 V" of this board to "48 V" of the next beeps, and so does "0 V" to "0 V". From "48 V" to "0 V" a beep that dies away is the boards filling up; one that stays is a short.
3. Then the loop and its tie.

## The spare wire and its tie

- **The pair lies flat on the link beside its board:** it runs on past its plug, turns back in a wide curve and comes to the plug from the other side. The loop is about 45 mm wide and 30 long. The curve is never tighter than a finger is thick. Only the trunk from the base has no loop at the shoulder: it goes up in front of the joint in one wide bow, tied to the CAN pairs beside it.
- **One tie holds it,** within 30 mm of the plug, over both legs of the loop. It keeps the loop flat and the plug from being shaken. Snug, not hard: the wires are not to be squeezed. The pull is taken by the hold before the loop.
- **Never** into the bore, over the board, or under a screw.
- **Each new end takes 15 mm** and makes the loop shorter. The length is enough for two.
- **None at J6:** its plug fits the gripper's motor, and 48 V kill that. Its wire is too short to reach it, and stays so.

## A new wire drawn in by the old one

For J1, J2 and J3. Nobody has tried whether the new wire follows; J3 is tried first.

1. The new pair is made and measured at the bench, contacts on both ends, to the length on the page of cables.
2. **The zero pin goes in:** the joint stands at its zero since before the power went off. Every tie along the old pair is cut, at the holds on both sides of the bore and elsewhere. All wires in these two holds are loose now; only the old pair is moved.
3. **The old pair's contacts out of their housings,** at both ends, with a thin needle. The other wires stay in. Write down which pin each colour came from.
4. **Try each of the two wires by itself,** to and fro by a few millimetres. One whose far end moves with it is whole enough to draw. If one of them does not, the other draws alone, and the broken one is taken out at both ends afterwards. If neither does, both are taken out, and the nylon line goes through from one side, its end rounded with a flame away from the arm, slowly and turned a little, so that it slides along the other wires and not between them. Then the line is the old wire in what follows.
5. **Join them on the side where there is more room.** Cut the old contacts off there. Lay old and new side by side for 40 mm, the new contacts against the old wire. Bind them with the thread before and behind the contacts, then one layer of the polyimide tape over all of it, no thicker than 5 mm in all.
6. **One hand draws at the far side, the other feeds in straight.** Never harder than a full one-litre bottle weighs. If it sticks: back a little, turn, again.
7. Tape and thread off. A look at each contact: straight, its small tongue standing out. Then into the housings by your notes, until each clicks.
8. **The meter, before the housings are plugged in:** each colour from its pin at one end to its pin at the other has to beep. Each of the two against the other, against every other pin of its housing and against bare metal has to stay silent.
9. **Both holds closed again with new ties,** and [the pull test](rules.md#the-pull-test) for every wire in them, as all were loose. The zero pin out. The other ties as on the photo.

What is different for the others:

- **The 48 V pair** goes bare, one wire after the other. Old and new are bared for 15 mm, the strands pushed into each other and taped. Then a plug is soldered on as above.
- **The earth wire** goes in with one lug on, the bare end first. The second lug is crimped on behind the bore. The meter: from lug to lug it beeps.
- **The wrist camera's four** go together, in their thin sleeve.

## Until the arm runs again

1. Every plug is in and every tie on, by the photo. Nothing lies on the boards, no pin sticks in a joint.
2. **First power with the skin still off** and nobody touching the arm: the brick into the battery supply, the mains lead, the main switch, the stop button turned out. The meter on both boards, from "48 V" to "0 V": 48 V, with the plus on "48 V". If not, off at once.
3. **All six joints answer** on the arm's page. If one does not, power off, and the housings opened last are looked at first.
4. The joint whose wires were changed goes slowly from limit to limit, the grip in hand, and somebody watches the wires at both holds: none pulls, none rubs.
5. Power off, as above, and the skin on. After a new 48 V plug it comes off once more after the first hour of work: the plug is felt by hand, without power, and is no more than warm.
