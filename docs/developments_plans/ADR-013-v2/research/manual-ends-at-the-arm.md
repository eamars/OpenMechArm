# Ends made at the arm: the manual's words, drafted

By making and assembly, 2026-12-29. **A draft for piece 10 of v2's plan.** It waits until the cables are laid, then goes into `arm/order.toml` as a page of the manual, and this file goes. Lengths and ties follow [`wiring.md`](../wiring.md) and [`ends-made-on-the-arm.md`](ends-made-on-the-arm.md). Nobody has done any of this on a real arm. [g] is making's guess, to be tried on scrap wire first.

---

## The page for the manual

Three ends are made at the arm and not at the bench: the 48 V plug behind J1, behind J2 and behind J3, as no plug goes through a bore. The same page serves later, when an end has gone bad or a wire through one of these three joints is broken. A bad wire in the wrist is another job: [the wrist comes off](../../../manual/mending-the-wrist.md) and is mended on the bench.

### Before you start

On an arm that is still being built, begin at point 4.

1. **Find the wire** on [the page of cables](../../../manual/cables.md): the two boards it joins, its length, its ties, and the pieces of skin over them.
2. **Only for a new wire: the joint it goes through is turned to its zero,** while there is power. The joint itself still has it, as its own wires do not pass its own bore. If the arm's page refuses to move because of the fault, [the joint maker's program](../../../manual/rules.md#turning-a-joint) does it.
3. **No power:** the stop button pressed, the main switch off, the mains lead out of the box, the lights at the joints out. The computer shut down and its brick out of the battery supply, as the cameras' wires get theirs from there.
4. The skin off over both boards.
5. **The meter on both boards' marked pads, + to -:** under 1 V, or wait.
6. A photo of the wires as they lie.
7. **Both ends of the wire unplugged,** [as below](#plugs-out-and-in). A wire that is still plugged in at its far end leads any slip of the iron into that board.

**If a plug got hot,** look at the half on the board, too. Brown or bent plastic, or dark pins: that board is changed as well, or the new plug gets hot again. If the two halves have melted together, the wires are cut behind the plug and the board goes to the bench with it. Then look for the cause: a joint of solder that is dull or cracked, a plug that was not home, a missing tie.

### Plugs out and in

- **By the housing, never by the wires.** A plug that lies on the board is held over and under, one that stands up by its two long sides. Fingertips get to every plug on the boards but one, with all its neighbours in.
- **That one is J1's CAN plug at the base:** a camera's post stands before it. The slim long-nose pliers hold it, over and under, no harder than needed.
- **Of a small plug only about 3 mm stand out of its socket.** So first look which part is the housing and which the socket. Its catch is a tongue on one long side, with a ridge across it where the wires go in: on a plug that lies it looks up, on one that stands away from the soldered legs of its socket. Held as above, one finger or jaw is on that ridge. Pressing it should free the plug, which is tried on a spare plug and socket first.
- **A 48 V plug holds by itself** and wants a firm pull, straight out. It is never pulled or plugged with the power on.
- Two small plugs may look alike and stand on different edges. Before several come out at once, each gets a flag of cloth tape with its name.

### A 48 V plug soldered on

Try it first on a piece of the same wire.

1. **The wires are through the bore and gripped:** the hold behind the bore is closed, the pull test done. Beyond its last tie the pair is 100 mm long.
2. **Bring the end out** towards you, clear of the board and the metal. If it lies in its loop already, cut the loop's tie, the cutter's flat side on the wires. A dry cotton cloth, folded twice, over the board and the printed parts. The alcohol is out of reach: it burns.
3. **An old plug first comes off:** cut close behind its sleeves, both wires to the same length. The strands have to be bright; dark or stiff ones are cut back further. **Less than 70 mm left beyond the last tie: a new wire goes in instead,** as below.
4. **A sleeve on each wire now,** 12 mm of Ø4 shrink tube, pushed 25 mm back [g]. Afterwards none goes on.
5. **The new plug onto a spare half,** and the spare half into the clamp of the holder. It keeps the pins straight while the plastic is hot, and nothing else is connected to it.
6. **Bare 3 mm,** the length of the plug's cups. Twist the strands and tin them thinly, so that they still go in. Tin the cups.
7. **Red to the cup beside the + on the housing, black to the other.** The iron at 350 to 380 °C [g] lies on the cup, not on the wire, for 3 seconds at most [g]. If the solder has not run by then: iron off, let it cool for a minute, again.
8. Hold still until the solder is hard. A firm pull on each wire.
9. **Push the sleeves over the cups** and shrink them, the hot air pointing away from the arm: it softens the printed parts. No metal shows.
10. **The meter, with the spare half still on:** the next section.

### The meter before the first plugging

The plug cannot go in the wrong way round, but it can be soldered the wrong way round, and then plus and minus meet the boards changed over, which they may not survive. Both ends of the wire are still unplugged, with a spare half on each. The meter goes on the bare cups of the two spare halves. First it touches the arm's metal in two places: it has to beep, or the last line of the table tells nothing.

| From | To | It has to |
|---|---|---|
| + at one end | + at the other | beep |
| - at one end | - at the other | beep |
| + | - | stay silent |
| + and -, one after the other | bare metal of the arm | stay silent |

If one is wrong, the plug is cut off and a new one soldered on. If all are right:

1. The spare halves off, both plugs in, pushed until they are home.
2. **On the boards' marked pads:** + of this board to + of the next beeps, and so does - to -. From + to - a beep that dies away is the boards filling up; one that stays is a short.
3. Then the loop and its tie.

### The spare wire and its tie

- **The pair lies flat on the link beside its board:** it runs on past its plug, turns back in a wide curve and comes to the plug from the other side. The loop is about 45 mm wide and 30 long. The curve is never tighter than a finger is thick.
- **One tie holds it,** within 30 mm of the plug, over both legs of the loop. It keeps the loop flat and the plug from being shaken. Snug, not hard: the wires are not to be squeezed. The pull is taken by the hold before the loop.
- **Never** into the bore, over the board, or under a screw.
- **Each new end takes 15 mm** and makes the loop shorter. The length is enough for two.
- **None behind J6:** that plug fits the gripper's motor, and 48 V kill it. Its wire is too short to reach it, and stays so. Its spare lies before its last tie.

### A new wire drawn in by the old one

For J1, J2 and J3. Nobody has tried whether the new wire follows; J3 is tried first.

1. The new pair is made and measured at the bench, contacts on both ends, to the length on the page of cables.
2. **The zero pin goes in:** the joint stands at its zero since before the power went off. Every tie along the old pair is cut, at the holds on both sides of the bore and elsewhere. All wires in these two holds are loose now; only the old pair is moved.
3. **The old pair's contacts out of their housings,** at both ends, with a thin needle. The other wires stay in. Write down which pin each colour came from.
4. **Try each of the two wires by itself,** to and fro by a few millimetres. One whose far end moves with it is whole enough to draw. If one of them does not, the other draws alone, and the broken one is taken out at both ends afterwards. If neither does, both are taken out, and a stiff nylon line goes through from one side, its end rounded with a flame away from the arm, slowly and turned a little, so that it slides along the other wires and not between them. Then the line is the old wire in what follows.
5. **Join them on the side where there is more room.** Cut the old contacts off there. Lay old and new side by side for 40 mm, the new contacts against the old wire. Bind them with thread before and behind the contacts, then one layer of thin smooth tape over all of it, no thicker than 5 mm in all [g].
6. **One hand draws at the far side, the other feeds in straight.** Never harder than a full one-litre bottle weighs. If it sticks: back a little, turn, again.
7. Tape and thread off. A look at each contact: straight, its small tongue standing out. Then into the housings by your notes, until each clicks.
8. **The meter, before the housings are plugged in:** each colour from its pin at one end to its pin at the other has to beep. Each of the two against the other, against every other pin of its housing and against bare metal has to stay silent.
9. **Both holds closed again with new ties,** and [the pull test](../../../manual/rules.md#the-pull-test) for every wire in them, as all were loose. The zero pin out. The other ties as on the photo.

What is different for the others:

- **The 48 V pair** goes bare, one wire after the other. Old and new are bared for 15 mm, the strands pushed into each other and taped. Then a plug is soldered on as above.
- **The earth wire** goes in with one lug on, the bare end first. The second lug is crimped on behind the bore. The meter: from lug to lug it beeps.
- **A camera's four** go together, in their thin sleeve.

### Until the arm runs again

1. Every plug is in and every tie on, by the photo. Nothing lies on the boards, no pin sticks in a joint.
2. **First power with the skin still off** and nobody touching the arm: the brick into the battery supply, the mains lead, the main switch, the stop button turned out. The meter on both boards' pads: 48 V, with + on +. If not, off at once.
3. **All six joints answer** on the arm's page. If one does not, power off, and the housings opened last are looked at first.
4. The joint whose wires were changed goes slowly from limit to limit, the grip in hand, and somebody watches the wires at both holds: none pulls, none rubs.
5. Power off, as above, and the skin on. After a new 48 V plug it comes off once more after the first hour of work: the plug is felt by hand, without power, and is no more than warm.

---

## Rules that change with it

| Rule in `arm/order.toml` today | In v2 |
|---|---|
| Power plugs | "has no latch" goes for the boards' plugs: by the maker's drawing they snap, though no paper says so in words; the tie within 30 mm stays; J2 and J4 no longer are exceptions, as their lugs are gone; the soldering points to the new page |
| 30 mm to spare | stays for the thin wires; the 48 V pairs have the loop |
| The T board's lugs | goes, as no 48 V lug is left |
| An earth lug | one wire in a sleeve, if the meter does not ask for the six thin ones |
| The ring on the earth wire | stays, with two changes. **Its limit is an eighth of a turn from the top to either side, no longer a quarter;** at the side or below, the joint stands a whole turn off. By software's sum on v1's wires a whole turn brings the stripe 129° round at J4 and 106° at J6, so this leaves about 60° on the wrong side and 45° for a stripe painted a little off. The arm's page says the same. **And the reason for its place:** 5 mm off the joint's back and clear of the tie, as a ring pushed against the tie hardly turns. `arm/buses.py` makes the sum on every new laying of the cables and fails if the stripe no longer tells |
| At its zero, The pull test, Measuring a cable, Crimping a GH contact | stay |

## What it adds to the parts list

The slim pliers (`BLD-PLIERS`) stay: on v2's boards for J1's CAN plug at the base, and for what v1 needs them for and v2 keeps.

| Thing | For | Today |
|---|---|---|
| Holder with a heavy foot, two clamps on bendable arms of 300 mm or longer | holds the spare half while a plug is soldered beside the arm | not on the list |
| Two spare halves, Amass XT30U-M, marked, for soldering and measuring only | keep the pins straight; give the meter bare cups | the kind comes with the tool's pair, two more |
| Dry cotton cloth, about 300 x 300 mm | over the board and the prints; a synthetic one melts | the list has lint-free cloth only |
| Thin smooth tape, polyimide, 6 to 10 mm wide | over the joint that goes through a bore; cloth tape is thick and rough | not on the list |
| Strong polyester thread | binds new to old; v1's Teflon sleeves are drawn on with a thread, too | not on the list, v1's included |
| Nylon line, Ø1 to 1.5 mm, 1 m | the way in when the old wire is broken | not on the list |
| Release tool for 3.0 mm contacts, [Molex 11-03-0043](https://uk.rs-online.com/web/p/insertion-extraction-tools/2333071) or one like it | cameras' plugs, the one behind J6 | the list has the one for 4.2 mm |
| A stand and a lead of 2 m or more for the iron | it is used at the arm, not at the bench | not named |

**What may leave it:** the crimping tool and the release tool for 4.2 mm contacts, as both 4.2 mm plugs of the forearm board go. Electronics says whether any other is left.

## Open until the cables are laid

How each plug on the boards is held comes from electronics' search on the drawn arm (`boards.toml`, 45 plugs); nobody has held one. Where the small plug's catch sits is from [JST's drawing](https://www.farnell.com/datasheets/5438.pdf); that pressing the ridge frees it is read from its shape, not from a word of theirs.

1. Which side of J1, J2 and J3 gets the plug at the arm, and which the bench. It decides which skin comes off.
2. Whether one tie can hold both the loop and the plug at each of the four places. The wiring page asks for a tie at the loop and one within 30 mm of the plug.
3. Whether a 48 V wire, bound to the old one, passes a full bore. J3 is the tightest of the three, 10.8 mm wide.
4. The Ø4 sleeve on 20 AWG wire, 1.8 mm thick: it holds on the cup, but may sit loose on the wire.
5. The two boards and the skin over them for each wire, which the page of cables does not name today.

**Read once** by somebody who can solder and knows nothing of the arm; the finds are in the text.

**Sources:** the steps for the plug follow a dealer's manual for the [XT30U](https://www.rotorama.com/assets/docs/b44c1efac18d74bc06d6cbcc02bbcd47/45426-1/manual-xt30u-en.pdf): sleeves first, both sides tinned, + marked on the housing, quickly, a spare half to keep the pins straight, the meter before use. It names no temperature and no seconds. By that manual and [Amass's sheet](https://www.china-amass.net/uploads/XT30APW-M-SPEC.pdf) for the one on the board, a pair lasts 100 matings and is never pulled or plugged under power.
