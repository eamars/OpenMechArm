# The arm's own computer

What runs beside the arm: it makes the paths, tries them, sends them to the control board, and serves the arm's page. Why it is built this way is in [ADR-002](../docs/developments_plans/ADR-002-software_stack/README.md).

**To try it without an arm,** on any computer: `python Software/serve.py --open`.

## The page of the real arm

**From a laptop, in one line.** It starts the program on the arm's computer and brings the page to the laptop:

```
ssh -t -L 8765:127.0.0.1:8765 <name>@<the arm's computer> "cd OpenMechArm && .venv/bin/python Software/serve.py --arm"
```

Then open `http://127.0.0.1:8765` in the laptop's browser. Ctrl+C ends it.

- **Why from a laptop:** while the 48 V is on, nothing earthed may hang on the arm's computer, so no monitor either. The control board looks for that and does not let the arm start.
- **Why by ssh:** the program answers on its own computer only. So nobody moves the arm who cannot log in there.
- **When the network goes,** the page and its Stop go with it, and the arm finishes what it is doing before it stands. The emergency stop and the grip need no network: who moves the arm has them in hand.
- **What it offers:** the bench for a print, with the hotend and the touch probe.

## New programs for the arm's boards

Make them where the chip's tools are installed (`python Firmware/build.py chip`, [what it needs](../Firmware/README.md)), from the same state of this repository that the arm's computer has. Then copy them there, and start the page again:

```
scp out/software/firmware/chip/*.new out/software/firmware/chip/control*.uf2 <name>@<the arm's computer>:OpenMechArm/out/software/firmware/chip/
```

The page then says how many boards run other programs than these, and has a button that gives them theirs. It takes no file that was made from another `arm/buses.toml` than its own.

## Once, on the arm's computer

1. Python 3.12 or newer, and this repository in `OpenMechArm`.
2. In that folder: `python3 -m venv .venv`, then `.venv/bin/pip install -r Software/requirements.txt`. The repository's own list has more, for the drawings and the strength sums; part of that does not exist for this computer's processor.
3. The user has to be in the group that owns the serial line, mostly `dialout`.
4. No login may sit on the serial line. `systemctl status nvgetty` says whether NVIDIA's own does; `sudo systemctl disable --now nvgetty` ends that.
5. `.venv/bin/python Software/wires.py` listens for ten seconds and says what comes on each of the two wires. It sends nothing.

6. `mkdir -p out/software/firmware/chip`, for the boards' programs.

The first start takes a few minutes, as the simulator's shapes are made from the drawings.

## What has been tried

The program for the real arm has led the simulated one, with nothing between them but the two wires' bytes: `python sim/real_check.py`. The same on a Linux PC, over two serial devices without wires, with nothing installed but the list above.

**Not tried, as there is no arm yet:** the arm's computer itself, its serial line at 3 million baud, and that line's name. With JetPack 6 pins 8 and 10 are `/dev/ttyTHS1`; NVIDIA says that [the number may change from one release to the next](https://forums.developer.nvidia.com/t/how-to-access-uart1-on-expansion-pins-8-10/328934). Then `LEADER` in [`wires.py`](wires.py) follows it.
