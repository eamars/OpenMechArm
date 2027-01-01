---
name: design-for-cnc
description: >
  How to design CNC-milled aluminium parts that are light, stiff and good to look at without being
  expensive, for prototype quantities from an online shop (JLCCNC, PCBWay) on a 3-axis machine.
  Covers which work belongs to a metal skeleton and which to a 3D printed skin, hollowing a part without making it floppy (lid, ribs, pocket
  depth, wall sizes), what the shop's price follows (clampings, deep narrow pockets, small radii,
  tolerances), what makes a milled part look refined or crude, and how to dimension the 2D drawing
  so that a shop takes it. Use it whenever you design, change, review or draw up a milled part: brackets,
  links, plates, motor and bearing housings, flanges, in Fusion or elsewhere, even when the user
  only says "make it lighter", "it looks ugly", "is this expensive to machine" or "send this to
  JLC". For the screws and pins that join the parts, use design-for-assembly as well; for 3D
  printed parts, design-for-3dp.
---

# Design for CNC

For one to five pieces of a part, milled from 6061 plate on a 3-axis machine, ordered online. The
supplier's tables, the measurements behind the numbers, other machines worth looking at and all
sources are in [reference.md](reference.md).

How far to trust it: weights and stiffness are computed (finite elements), minutes are estimated,
limits come from the shops' guides, none of it was measured on a real part. What is said about the 2D
drawing comes from a shop's answer to a real order. What is said about looks is a
judgement from pictures of about eight robot arms: offer it to the owner, do not prove it to them.

"Deep" and "tall" always mean along the cutter, whichever way the part stands in use.

## Design in this order

Most ugly and most dear parts come from starting at step 4.

1. **What governs?** Find out what the machine lacks before shaping metal: strength, stiffness, or
   weight, and where. In a small robot arm the metal was over three times stronger than needed; what
   gave was the gears (79 % of the tool's movement when pushed up or down) and the metal (58 % when
   pushed sideways). Stiffening metal where a gear gives, or shaving weight near the base, buys
   nothing.
2. **The form of the whole.** Decide how the parts look together, above all how the metal meets each
   motor and bearing. This sets the block sizes and clampings, so it cannot be added later.
3. **Which way up.** Choose the side the cutter comes from, and try to do everything from there.
4. **Hollow it.**
5. **Radii, holes, bevel.** One set of sizes for all parts of the machine.
6. **Check** against the list at the end.

## Metal skeleton, printed skin

The owner's way to build a machine: milled metal is the skeleton, printed parts are the skin, and the
two are designed together so that each spares the other work.

| | Metal skeleton | Printed skin |
|---|---|---|
| Does | carries every load, places every joint, stops and screws | gives the shape, takes in motors, wires, boards and holes, keeps fingers out |
| Is judged | bare. All skins off, their weight left on | by the eye, by its clearance to what moves, by how it prints |
| Changes | rarely: weeks of waiting | as often as you like |

- **The skin is dead weight in every sum.** Never let a strength or stiffness figure lean on it. Printed ABS
  is about 38 times softer than aluminium; on a real arm link a printed shell won back less than half of what an
  open metal box had lost.
- **So the metal may be plain.** Where a skin will cover it, leave out bevels, borders and curves made for the
  eye. Spend on form only where metal stays in view.
- **No thin sheet as structure.** A 2 mm lid that closes a box is stiff on paper, but it hangs on many small
  screws and lies over the wires. The owner is wary of thin aluminium. With a skin around,
  the metal need not be as wide as the finished shape: make it a narrow solid bone.
- **Leave room for the skin from the start:** its wall, air to what it covers, the wires beside the bone,
  and threads of its own in the metal. A skin never sits clamped in a metal joint.
- **Reserve its outline early.** Fix the space the skin may fill, check that against everything that moves,
  and the metal can be ordered before the skin has its final shape.

## Light and stiff

![Six ways to make one link](pictures/light-and-stiff.png)

One link, 300 mm between its joints and 30 mm thick. "Gives" is how far a tool moves when pushed
sideways with 10 N, which bends and twists the link. Minutes are cutting time, good for comparing
shapes only.

- **An open pocket twists.** Against the solid block it keeps about half the stiffness in upright
  bending and a fourteenth in twisting.
- **A narrow solid bone** (F) needs no pocket and no lid. At 52 mm wide instead of 96 it gave less than the
  box with a lid (E), for 0.3 kg more. It is weaker upright: 24 µm against 10 under the same push, so check
  both directions. Give it round ends as large as the joints need and wide fillets into them.
- **A box with a lid** is the lightest, and only worth it where grams count and the lid is a real part:
  3 mm or more, screws at an even pitch of about 40 mm, tight, on bare flat metal.
- **One deep pocket from one side.** Pockets from both sides leave a thin web in the middle. At the
  same weight as pocket and lid that gave three times as much, and it needs a second clamping.
- **Ribs are the last thing to try, not the first.** In the open link they took off a tenth of the
  give for nine more minutes. Under a lid, the same weight put into rim and floor beat them.
- **Leave metal where the forces go in.** A floor of 10 mm instead of 5 just under a bolted joint
  took a sixth off the give for 60 g. Keep full thickness round bolt circles and bearing seats, and
  let the side walls run close past them.
- **Depth is cheap stiffness.** A plate's stiffness goes with the cube of its thickness. A deeper,
  thinner-walled part beats a shallow, thick one, as long as the cutter still reaches.
- **Width is where weight can go.** 96 mm narrowed to 84 saved a tenth of the weight and
  lost no stiffness, because the walls then stand closer to the bolts.
- **Start with** walls of 7 to 10 mm where screws go in, 4 to 5 mm of floor, and other walls a tenth
  as thick as they are tall, never under 3 mm. Then change one size at a time and compare.
- **Lightening holes** save grams and add tools. Leave them out.

## Not expensive

For a few pieces the price follows, roughly in this order: clampings, the size of the block, small or
long cutters, the number of tools and holes, tight tolerances. Cutting metal away with a big cutter
takes little time, but the whole block is paid for.

- **Count the clampings.** Every side that a cutter or drill comes from is one, holes included. A part
  held in a vice takes two, as what the vice held comes off from the other side. One is enough only
  for a flat plate as thick as the plate on sale, screwed down through its own holes while its outline
  is cut. A third needs a written reason, and is a sign to split the part or change it.
- **Give the block 3 mm or more below the part for the vice.** Cut a seat last, with the part lying on
  a face milled together with the faces the seat has to be true to.
- **Inside corners as large as you can.** The shop's smallest radius (about depth/10 + 0.5 mm, table in
  reference.md) is the limit of its longest cutter, not a target. Down to 30 mm deep, aim for a third of the
  depth: R8 or 9 in a 26 mm pocket costs 3 g. Deeper, take the largest cutter the shape has room for
  that still reaches. Draw the corner a little larger than the cutter, so it can roll through.
- **Outside edges get a bevel, not a rounding.** A bevel is one pass. A rounded edge is a ball cutter
  going back and forth. Upright corners seen from above may be as round as you like, free.
- **Fit the plate that is sold.** A 30 mm part comes out of 35 mm plate, a 27 mm one out of 30. Or
  keep the plate's own face where nothing locates on it, and say so on the drawing.
- **Few hole sizes.** Each is a drill, each thread a tap. Threads no deeper than three diameters, and
  half a diameter of plain hole left at the bottom.
- **Tolerance only where parts meet.** Unmarked sizes come as ISO 2768-m: ±0.3 mm between 30 and
  120 mm, ±0.5 up to 400. Mark seats and what locates; leave everything else alone.
- **Make parts alike.** The same part twice, or a left that is also a right, is cheaper than two.

## Brackets and housings

Not tried out like the link above; this is what three brackets of a robot arm taught.

- **Two faces at right angles, each with holes, are two clampings.** Get everything else into those
  two: outline, pocket, seats, bevel. A counterbore on a third face is a third clamping.
- **One block or bolted plates?** From one block those brackets kept 14 % of the metal, and still
  won: bolted plates came out heavier, or weak where a thin edge had to carry bending. Split a part when
  that saves a clamping or a much thicker block and the joint has a wide flat face to sit on.
- **Tie the wall to the foot** with cheeks at the sides. A bare L bends in its corner. Where a
  cradle has to stay open for a motor, let its end wall and its floor both join the cheeks.
- **Think of how it is held.** The vice needs two parallel sides; or the part is screwed down through
  its own holes and the outline is cut last.
- **Deep walls bend the cutter.** One standing out twice as far bends eight times as much, so no
  seat and no small hole at the bottom of a deep well.
- **Can a key reach every screw** with the neighbours in place? Draw the key.

## Good to look at

This is for metal that stays in view. Under a skin the same first four points are the skin's work: it
takes in the motors, gives all links one family of shapes, and hides the holes.

![One link refined step by step](pictures/looks-step-by-step.png)

A part made only from its functions looks like a leftover: each hole, step and cut-off corner is
where one screw or wire wanted it. In order of how much they change what you see:

1. **The metal takes in the round things.** On good arms the joint is a round volume of the arm's own
   metal and the link grows out of it. On crude ones a bare motor hangs on a plate. This is the one
   step in the picture (E) that you notice from across the room, and the dear one: cut from one block
   it took 21 more minutes and 5 kg more plate for 0.2 kg of part. A deeper link, or a turned ring made
   on its own, starts from far less. Check that the screws behind it can still be reached. Arms can be
   offset and one-sided and still look like one body.
2. **One family of shapes.** The same end shape, corner radius and bevel on every part of the machine.
   Outlines made of circles about the axes and straight lines that touch them. No ears, no single
   clipped corner, no square plate beside a round one.
3. **Holes in order.** Even circles about an axis, or a line at one distance from the edge. Odd holes
   (stops, spare threads, clamps) go inside a pocket or on the far side, or get designed away.
4. **Depth in proportion.** A thin plate beside a long motor looks flimsy however stiff it is.
5. **A width that changes with the load,** widest at the loaded end. Constant width reads as bar
   stock.
6. **Lids let in,** with an even rim of metal round them. A lid as large as the face looks like a
   sandwich. It costs one more step in the same clamping. The box gets shallower by the lid's
   thickness unless the part grows by as much.
7. **One bevel you can see,** 1 to 1.5 mm, the same on every outer edge a clamping already reaches. The
   shop's own 0.2 mm reads as sharp. An edge on the far side alone is not worth turning the part over
   for: keep that side out of sight.

The last three (B to D in the picture) cost a few minutes at most, and they do not rescue a poor form.
Get the first four right.

Leave out what only decorates: truss cut-outs, grooves without a job, curved faces. Curved faces are
also the slowest thing to mill.

**As machined is a finish.** Even, parallel cutter lines look intended; hand-rubbed patches do not.
JLCCNC promises a part without tool marks only when blasted and anodised, and that coating closes
every seat a little.

## When the owner says a part is ugly

Say in words what you think is wrong, with a picture of the present part and one good example, and
get a yes before drawing anything. A redraw of the wrong reading wastes a round. If the fix adds a
clamping, a larger block or a moved joint, bring it as a choice with its price.

## What the shop needs

- A STEP file and a 2D drawing (PDF, DWG or DXF) with the same name. Shape comes from the 3D file. Threads,
  tolerances and roughness come from the drawing. What is chosen on the order page beats both.
- Threaded holes at drill size in the 3D file (M3: 2.5 mm), the thread given at the hole on the drawing.
- Seats: H7 for a hole that centres a bearing or a motor's ring and still slides on. Two seats on one
  part: say how square or parallel they must be to each other (0.05 mm over the seat served a robot arm).
  That is worth more than any single tight size. Screw patterns are measured from their seat.

## The 2D drawing

The shop works from the lines, not from the words. A sheet that gave its holes letters, and their
sizes, threads and places in tables and notes, came back from JLCCNC: a drawing that relies on text
alone cannot be used for machining. The sample sent along, the link of a robot, has no table,
no letters and not one sentence. So:

- **What the shop has to hit is drawn where it is.** A size stands on its dimension line, a hole's
  data at the end of a line that points at the hole.
- **Plain views of every side that is worked,** at one scale and in line with each other, so that each
  hole is seen from the side it is drilled from. A cut for what lies inside, an enlarged view where
  lines get too close. Rather one more sheet than a crowded one.
- **Equal holes share one line:** how many, what, how deep. A thread is `4 × M3×0.5 ↧7.5`, and under it
  the drilled hole, `Ø2.5 ↧9`. A screw's hole with a seat for its head is `12 × Ø3.4 THRU`, and under
  it `⌴ Ø6.5 ↧2`.
- **Places have dimension lines too,** from a centre line or an edge that can be measured from: the
  pitch of a pattern both ways, or its circle with diameter and angle. Where many single holes lie on
  one face, running sizes from one zero (ordinate dimensions: standard, though not in the sample).
- **A tolerance stands behind its own size,** upper limit and lower: `Ø57 0/-0.05`. The same for a radius
  or a depth. Flatness, squareness and place go into their frames, on a line to the face or the hole.
- **A centre line through every bore,** a cross in every hole.
- **Notes only for what no line can show,** a few words each: material, finish, general tolerance,
  class of the threads, edges broken, "Do Not Polish" for an even machined look. A face that stays as
  supplied or free of coating, and an edge that must stay sharp, are marked on that face and edge.
- **It need not repeat the shape.** The sample leaves that to the 3D file and gives threads, tolerances
  and the places that matter. Add the three overall sizes: they show at once that the file came through
  at the right scale.

**Try the first sheet of its kind on a stranger.** Give the pages, and nothing else, to somebody who has
never seen the part, and let them build it in CAD; then lay the result over the 3D file. A missing size
shows as a difference. Worth as much is what made them stop. At the first sheet drawn by these rules no
size was missing, but: a line of a datum that ended beside its face and not on it, a hole placed twice
with two tolerances, a bevel that only the drawing had and the 3D file had not, no word on inside corners
without a radius. Once for a kind of sheet is enough, not for every part.

## Before you call it done

- Every clamping has a reason, and so has every corner cut with a smaller tool than would fit.
- Strength and stiffness hold with every skin off and its weight still on.
- A long part does not twist as an open channel, and no thin sheet is needed to stop it.
- Every screw can be reached, in the order the thing is put together.
- Lay all parts of the machine side by side in one picture. Same radii, same bevel, same end shapes?
- Look at each visible face: can you say why each hole is where it is, and does it look so?
- Weight and give compared with the version before, not guessed.
- Cover the notes on the drawing with your hand. Can every thread, every tight size and every hole's
  place still be made and measured?
- Nothing pointed where a hand can meet it.
