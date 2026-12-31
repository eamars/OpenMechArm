# Printing in curved layers

`toolpath/generate.py` takes any part as STL or STEP and writes a printing path for this arm: walls, skins, infill, the ways between them, and the angles
of all six joints with their times. It knows nothing about any one part. The toolhead, the arm, the plate and obstacles are inputs.

## Why curved, and when not

A tilting nozzle is known for printing overhangs without supports. For the Benchy that is not where the gain is: printed flat, only about 190 mm² of it hang over
by more than 45°. The gain is on top: about 980 mm² of deck and roof slope gently, and flat layers turn them into steps. So the layers follow gentle tops, and lean
towards overhangs where that costs nothing else. A part with neither gets flat layers.

## How a path is made

1. **The room to lean is measured first,** with the toolhead that is mounted, over the plate. Layers never ask for more than that.
2. **The layers are the levels of one smooth field inside the part.** It follows tops up to 30° steep, keeps each layer between 0.1 and 0.3 mm thick where it can, and
   never leans more than there is room for. The first 13 mm are flat.
3. **Each layer is filled like in any slicer,** seen from above, then lifted onto its surface. The plastic follows from the true thickness at each point.
4. **The arm's motion is one choice over the whole path.** A nozzle can turn about itself without changing the print. That free turn is the first way round anything in the
   way; a small lean off square is the second. If the wrist has to be held another way, the arm lifts off, goes through free air and comes back.
5. **Every point is tried in the simulator** with the arm, its printed skin, the toolhead, the plate, the obstacles and the print as it has grown by then. Points are added where
   the joints turn fast, so that the nozzle stays within 0.02 mm of its line between two points.

**If something is in the way,** the layers are flattened there and the part is sliced again. What is still blocked is left out, and the report says where, how much and because of what.

## A pipe that bends until it lies level

`toolpath/pipe.py` prints what the sheets above cannot: a pipe that stands upright at its foot and lies level at its end. Its layers lie square to the pipe's middle line, so
they fan out round the bend, and the nozzle leans further with each of them, from straight down to level. [`toolpath/pipe.toml`](../toolpath/pipe.toml) has the pipe.

- **How far a pipe can bend** follows from the layers: thin on the inside of the bend, thick on the outside, and the line can be 0.1 to 0.3 mm thick. A 40 mm pipe can bend at a radius
  of 40 mm or more; ours has 45 and layers of 0.11 to 0.29 mm.
- **Every layer is flat in its own plane,** so the arm holds the tool still while it goes round and only turns it from layer to layer. The nozzle's free turn about itself is
  chosen over all layers, as above, and changes by 20° over the whole pipe.
- **Where it can stand:** `python toolpath/pipe.py where` tries 200 places on the plate and ways to bend. 74 of them work, best when the pipe bends away to the side. Its foot has to be on the plate,
  its end may hang beside it.
- **Every point is tried** with the whole bench: the arm in its skin with the camera on its wrist, the tools' holders, and the pipe as far as it stands by then. Apart from the nozzle nothing comes
  nearer to the pipe than 2.2 mm, and that is the heater's end over the layer.
- **At its end the nozzle lies level beside the pipe,** so it goes straight back first, then up, and only then away.

The pipe takes 147 m of line and, at the speeds of [`settings.toml`](../toolpath/settings.toml), 54 minutes. It has walls and nothing else: no infill, no support, no screwed ends.

## What it does not do

- Build sideways. A layer has one height over each place, so a part cannot grow outwards from a wall. For a bent pipe there is a slicer of its own, [above](#a-pipe-that-bends-until-it-lies-level).
- Make supports. What begins in the air is reported.
- Know plastic. Speeds, widths and thicknesses are settings, not measured on a print. Nothing has been printed yet.
- Write G-code or drive the arm. The path is a table: `path.csv`, and `path.npz` for programs.

## Where the ideas come from

- [S³-Slicer](https://dl.acm.org/doi/abs/10.1145/3550454.3555516) (2022): one goal for each place, limits on the thickness of a layer. It looks at collisions only at the end.
- [Neural Slicer](https://arxiv.org/html/2404.15061v1) (2024): shows that slicing a bent copy of the part does not keep its promises when bent back. So the field here is solved in the real part.
- [S4 Slicer](https://github.com/jyjblrd/S4_Slicer): leans only outwards from the middle, room for the toolhead typed in by hand. Read, not used; its licence is GPL.
- [Motion planning for multi-axis printing](https://arxiv.org/html/2103.00273v2) (2021): choose the poses as a shortest way through all that are free. Here the nozzle's free turn is added.
