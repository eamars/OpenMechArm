# Ends made at the arm: what they need, and what nobody has tried

- **Asked:** Which tools does the parts list lack for wire ends made at the arm, and what has nobody tried?
- **Came out:** Eight things, among them a heavy holder for soldering, marked spare plug halves and a release tool for 3.0 mm contacts. Not tried: whether a new 48 V wire follows the old one through J3's bore. The page goes once the list has them.
- **When:** 2026-12-29

By making and assembly, 2026-12-29. The words for the builder are the page "Ends made at the arm" in [`arm/order.toml`](../../../../arm/order.toml), which the manual takes from there. Here is what belongs to that page and stands nowhere else. This file goes once the parts list has the things below.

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

## Not tried yet

How each plug on the boards is held comes from electronics' search on the drawn arm; nobody has held one. Where the small plug's catch sits is from [JST's drawing](https://www.farnell.com/datasheets/5438.pdf); that pressing the ridge frees it is read from its shape, not from a word of theirs.

1. Whether a 48 V wire, bound to the old one, passes a full bore. J3 is the tightest of the three.
2. The Ø4 sleeve on 20 AWG wire, 1.8 mm thick: it holds on the cup, but may sit loose on the wire.
3. Which pieces of skin lie over each wire: the page of cables does not name them, and v2's skin is not drawn yet.

**Read once** by somebody who can solder and knows nothing of the arm; the finds are in the text.

**Sources:** the steps for the plug follow a dealer's manual for the [XT30U](https://www.rotorama.com/assets/docs/b44c1efac18d74bc06d6cbcc02bbcd47/45426-1/manual-xt30u-en.pdf): sleeves first, both sides tinned, + marked on the housing, quickly, a spare half to keep the pins straight, the meter before use. It names no temperature and no seconds. By that manual and [Amass's sheet](https://www.china-amass.net/uploads/XT30APW-M-SPEC.pdf) for the one on the board, a pair lasts 100 matings and is never pulled or plugged under power.
