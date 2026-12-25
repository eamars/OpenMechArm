---
name: design-for-assembly
description: >
  The owner's rules for how the parts of a mechanical design are joined and located: screws, nuts,
  washers, pins, inserts and standoffs, and the machined or bought parts they hold. Few different
  parts in stock, standard socket head cap screws, nothing that can shake loose, and no reliance on
  a tight fit between a shop's hole and a shelf part (pressed dowels above all). Use it whenever
  you design a joint between two parts, choose or change a fastener, place or locate one part on
  another, write or review a hardware BOM, or prepare metal parts for a shop, in Fusion or
  elsewhere, even when the user only says "bolt this on", "add a pin here", "which screws do I
  need" or "check the BOM". For parts that are 3D printed, use design-for-3dp as well.
---

# Design for assembly

The person who builds this works at home with hand tools, buys small parts in packs, and waits
weeks for machined ones. A joint is good when it goes together the first time, stays together, and
adds as little as possible to what is already in the drawer.

These are the owner's rules with their reasons. Follow the reason where a case does not fit the
words. The numbers are engineering notes to size things by, not rules.

## Before you add a small part

Ask in this order, and stop at the first yes:

1. **Can the joint go away?** Two parts that are always fitted together may be one part.
2. **Can our own part do the job?** A step, a slot, a tapped hole or a changed thickness costs
   little in a part that is machined anyway. Drawn metal is not fixed: the owner would rather
   redraw it than stock another kind of screw, washer or pin. That is no reason to make a part of
   another sort: a laser-cut sheet does not become a machined plate to save two nuts.
3. **Does something already on the BOM do it?** Try the next length, or a stronger class of a
   smaller size: with enough thread, M3 in class 12.9 clamps about as hard as M4 in 8.8.
4. Only then add a new kind of part, and say why.

## Rules

### 1. Few different parts

Count kinds, not pieces. Every kind is one more thing to buy, store and mix up, and a pack of 50
bought for one place is waste. Look for the sizes and lengths used once or twice and design them
out. Washers count: use one only where it has a job you can name (a wide slot or hole under the head,
wood or plastic that the head would sink into), not out of habit.

### 2. Standard screws

The default is the socket head cap screw (ISO 4762, DIN 912). A low head, a countersunk head, a
shoulder screw, a captive screw or anything made to order needs a reason that survives the
question "could the part around it change instead?" Often a deeper recess or a thicker lug makes
the ordinary head fit. When some must stay, give the owner a list: what, where, why.

Special heads also cost strength. A low head has a smaller key and takes less torque, so it clamps
less than its neighbours. A countersunk head wedges a thin or plastic lug apart.

### 3. Nothing shakes loose

For every screw and nut, be able to say what keeps it from turning. If the answer is "it is tight",
that is not an answer.

- **A nut needs a reason.** A thread in the part is better: fewer loose parts, one tool, no second
  hand behind. A good reason is material that cannot hold a thread, such as wood, plastic or thin
  sheet: then the nut is right, not a workaround.
- **Every nut is a lock nut** (nylon insert, DIN 985). It is higher than a plain nut (M3 4.0
  mm against 2.4, M8 8.0 against 6.5), so check the screw's length and the room behind it. Nylon
  is good to about 120 °C.
- **A screw into metal gets medium thread glue** where it carries load, shakes, or cannot be seen
  or reached later. Write it into the assembly step, for our own joints as well as for those where
  a supplier asks for it. Keep liquid thread glue away from ABS and polycarbonate: it cracks them.
- **A screw that holds plastic is the one exception:** it may rely on being tight if it can be seen
  and tightened again, or if a loose one does no harm. Where it is hidden, or something depends on
  the part not moving (a camera), take it through to a lock nut.
- **Spring and toothed washers do not count as locking.** A toothed washer may still have a job,
  such as an earth contact.
- **Think of where a loose part would fall.** A nut inside a closed housing with live wires can
  short them, and nobody can hold it when the screw has to come out again. Look first for a screw
  place where the metal is thick enough; if there is none, a lock nut, fitted before the housing is
  closed.
- **Wood shrinks and plastic creeps,** so the clamping goes even when nothing turns. Bolt through
  wood to lock nuts or into a tapped metal strip, and tighten it again after the first weeks. In a
  strip, the thread glue goes on at that second tightening, as turning a glued screw breaks the
  glue. Do not pass a structural joint's clamping through plastic.

### 4. No reliance on a tight fit

Do not design in a fit that only works when a shop's hole and a shelf part both come out right,
above all a pressed pin. A Ø8 m6 pin in an N7 hole is 0.010 to 0.034 mm tight and needs roughly 2
to 7 kN to go 12 mm into aluminium; in a hole made H7 the same pin can fall out. Neither can be put
right at home.

First ask what the pin is for:

| Job | Instead of a pressed pin |
|---|---|
| Takes a side load (a stop, a key) | a screw in a tapped hole, its head pulled tight against the metal, sized in bending on its thread's core; or make the two parts one |
| Places one part on another | a step or ledge milled into our own part, with a gap we choose |
| Brings a part back to the same place | ask whether it has to come back. Often the place is measured, or the zero found again, after each fitting. If it must, say how closely, and push it against two milled ledges, or use sliding pins |
| Marks a reference point | a bored hole does the same |
| Helps hold a heavy part while it is screwed on | a ledge |

- **A thread holds but does not locate.** A screw has play in its hole (about 0.2 mm to each side
  for M3 in 3.4). A threaded standoff is fine for spacing; it does not place anything exactly.
- **Sliding pins are a smaller worry than pressed ones,** as a tight hole can be opened with a hand
  reamer. Keep them for tools and for places where repeating is worth it, and say how well it has
  to repeat.
- A bearing seat or a motor's centring ring still needs its fit, because the maker asks for it. Give
  it on the drawing, and put it in a part whose shop can measure it.

### 5. Printed parts are never a reference

A printed part can be placed by slots or two screws, but it never counts as being in an exact
place or as coming back to the same one. Do not put pins or exact holes for it into the metal. The
rest of the design has to cope: see "Fixing a printed part in place" in design-for-3dp.

## Checking a joint

- **Thread length:** about 1.5 diameters in aluminium, 1 in steel. Where the metal is thinner than
  that, find a thicker place or use a lock nut.
- **Screw length:** long enough for that thread, and short enough not to reach the bottom of its
  hole before it clamps. Count every washer and lug under the head.
- **Sizes in metal:** clearance holes M3 3.4, M4 4.5, M5 5.5, M6 6.6, M8 9.0 mm. Thread core, for
  bending: M3 2.39, M4 3.14, M5 4.02, M6 4.77, M8 6.47 mm.
- **Way in:** the screw, then a straight key, past everything already fitted at that step.
- **Strength after a change:** a removed pin or a smaller screw is checked by a sum against the
  real load, and the margin is stated.
- **What is lost:** say it plainly, for example "after this part has been off, its zero is found
  again".

## Reviewing a BOM

Go through every nut, washer, pin and special screw and find the joint it belongs to; the BOM alone
does not say what it is for. For each give the job, what keeps it in place, and keep, replace or
remove, with the reason. End with how many kinds there were and how many are left. Say what you
measured or calculated and what still has to be drawn. A review of an existing design is feedback:
change the design only once the owner has decided.
