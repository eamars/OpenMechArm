# The first fetch of the probe: software's proposal

- **Asked:** How does the arm fetch its touch probe without a crash when a zero may be wrong?
- **Came out:** Behind three guards: a halt 200 mm above the probe, which is clear in 226 simulated cases of wrong zeros; a camera's look at dots on the holder; and a slow way down that stops on a touch. Built without the dots ([zeroing](../../../zeroing.md)).
- **When:** 2026-12-29
- **Subject:** Zeros and accuracy

By software, 2026-12-29, for the owner's wish: "I still want you to consider a robust solution to get the probe without crash", and for the film that closes v2. A proposal, not code. It builds on ADR-012. No new board, wire or metal; three dots on the probe holder's plate.

**The idea:** the arm goes no nearer than what it has already proved.

## Step by step

1. **To 200 mm over the probe.** Tried in the simulator on the drawn arm: 226 cases of wrong zeros, among them all six joints at their worst unseen error at once, with the flange up to 119 mm off. Nothing touches, there or on the way from rest. At 150 mm it touches in 8. From any other start the path is tried with the wrong zeros in it too.
2. **First look:** the wrist camera compares the dots with its picture from a good day. No dots, or far off: it stops there.
3. **To 100 mm, second look.** By sum both looks together tell the landing place to about 0.3 mm (one sigma); one alone only to 0.8 to 1.5 mm. More than 0.8 mm off: no fetch. The page names the doubt and asks for pins. The holder forgives 1 mm, its mouths 1.75 mm.
4. **Down slowly, feeling the whole way,** not only the last millimetres as today. A touch stops it at about 50 N by sum, plus the stopping. The arm's own weight changes that reading by 4 N·m over this way; the limit is 10 N·m. So today's firmware should do; not tried yet.
5. **The tool's wire says the probe is there,** the ring shuts, then the probe looks at the base plate as decided.

The camera only says yes or no. It never steers: an arm that needs correcting has a wrong zero for every later job too. A knocked camera reads like a wrong zero: it refuses.

## The good picture

It comes from the seat, not from the drawing. After all six pins, the first fetch is led by a person at the page, by step 4. Once the flange sits in the probe, the arm is where the holder is; it goes back up and takes both pictures. Before that the looks are held against the drawing. With the camera's bracket 1 degree askew that still finds a "this is zero" pressed without its pin from about 1 degree on, at J6 from about 4.

## The film, about 2 minutes

The six pins; the led first fetch and its two pictures; next morning's fetch with the camera's picture inset; then a shoulder link slipped by 0.6 degrees: the dots stand beside their places, the arm stops at 100 mm and asks for the pin; pin, look, fetch.

## What it needs, and what is not proved

- **Needs:** the dots, from mechanical; and whoever moves the wrist camera in v2 keeps this view.
- **Not proved:** whether the lens is sharp at 100 to 200 mm, and finding the dots in a real picture. If not: ADR-012's touch post, for which the control board keeps its free input.

## The master coordinator's reading

Taken as v2's way, as three guards behind one another: a distance that is proved safe for every zero error that can go unseen, a look at the very place the flange will land, and a descent that stops on a touch. Two things are asked before it is called robust: mechanical reckons what a touch of 50 N does to the probe in its holder and to the holder's mouth; and the look gets a second, different witness beside the camera where one is free, gravity at shoulder and elbow as ADR-012 has it. The touch post stays the way back if a real lens disappoints.
