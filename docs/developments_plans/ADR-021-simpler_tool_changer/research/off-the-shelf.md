# What of the tool changer and its bench can be bought ready-made

- **Asked:** Which of the tool changer's parts, and of the posts, strips and plugs beside it, can be bought ready-made, and what does that save?
- **Came out:** None of the lock itself. Of 13 kinds of parts four are better bought: the tool holders' posts, the steel strips and both centring plugs. They cost some US$33 in the place of 194 at 嘉立创, the cheaper shop. No ready-made lock fits.
- **When:** 2026-12-31

How figures are marked: one with a link was read there on 31 December 2026. A link with * was seen only in a search engine's summary, as that page keeps programs out. (w) is worked out, (a) is assumed. One US dollar is ¥6.6621, as in [the study of the shops' prices](../../ADR-018-v3/shop-prices/README.md). Yuan prices at 嘉立创FA (jlcfa.com), 嘉立创's shop for machine parts, are with China's 13 % tax; those on Taobao are as shown. Freight to us is in none of them.

## The count

- **To be bought, 4 of 13 kinds, 11 of 32 pieces:** the steel strips as they are drawn, and the holders' posts and both centring plugs with a change in our drawing. **That saves some US$162 (w):** 33 in the place of 194 at 嘉立创, with the 13 % tax that most likely comes on top there. Without that tax it saves 139 (w), against JLC's price 222 (w).
- **Could be bought, 2 of 13:** the base posts and the touch probe's posts, for another 92 (w). They stay milled for now. The base's ends have to be square within 0.05 mm over the end and the touch probe's within 0.1 ([what each needs](../../ADR-018-v3/tight-sizes/README.md)), and the shop promises only their length.
- **Stay milled, 6 of 13:** tool flange, lock ring, pads, tool plate, holder's plate, holder's foot. The first five are the lock and what it touches.
- **Printed at home, 1 of 13:** the switch's bridge, as already proposed.

## Part by part

"Today" is all pieces together, US$: 嘉立创 with the 13 % (w), then JLC. "Saves" is against 嘉立创, the lower one; in brackets where it is not taken.

| Part, pieces | Today | Ready-made, and its price | What changes in our drawing | Saves | Verdict |
|---|---|---|---|---|---|
| **On the arm** | | | | | |
| Tool flange, 1 | 83 / 115 | none: one side fits J6, the other is the lock | - | - | stays milled |
| Lock ring, 1 | some 60, the study's estimate | none | - | - | stays milled |
| POM pads, 3 | no price yet | [POM washers](https://www.jlcfa.com/serial/2142358721392.html) are flat and have no hole under 5 mm. Ours need the 4° slope and an M2 | - | - | stay milled: 嘉立创 mills POM to 0.05 |
| Switch's bridge, 2 | 32 / 44 | printed at home | already in the proposal | not counted here | neither |
| **On every tool** | | | | | |
| Tool plate, 2 | 57 / 76 | none: a blank flange would still need every cut of ours | - | - | stays milled |
| **On the bench** | | | | | |
| Holder's plate, 3 | 117 / 150 | an 8 mm plate with four bought studs, some 40 less for all three (a) | 12 studs with 12 screws stand in the lock's way, and each can work loose | - | stays milled: cheaper, but worse |
| Holder's post, 4 | 85 / 98 | [round steel post](https://www.jlcfa.com/serial/1559729080013.html) Ø20 x 146, nickel-plated, with flats 17 across for a spanner: ¥25 to 30 each (a), some US$16 for four. One of 84 long costs ¥21.72 | M8 x 16 at both ends, as its threads are 16 deep. Its flats are 10 long in the place of 15 | **69** (a) | bought, drawing changes |
| Touch probe's post, 2 | 46 / 60 | [round steel post](https://www.jlcfa.com/serial/1559729080013.html) Ø20 x 84: ¥21.72 each, US$6.52 for two | its thread is only 16 deep: M8 x 16 at both ends, not M8 x 25 | (39) | stays milled for now: square ends are not promised |
| Holder's foot, 3 | 36 / 45 | the same profile, 30 x 60, 170 long, with five sunk holes: ¥17.16 each, US$7.73 for three | 30 high in the place of 12, so posts, mast, screws and the holes in the bench change with it | (28) | stays as drawn: too much changes for 28 dollars. The seller of the strips may be asked for it at the order, out of flat bar |
| **Elsewhere** | | | | | |
| Base post, 4 | 84 / 112 | [round steel post](https://www.jlcfa.com/serial/1559729080013.html) Ø35 x 98.5, nickel-plated, length to 0.05, flats 30 across: ¥50.62 each, US$30.39 for four | the four grooves in the base top go, and a spanner holds the post. M8 x 16 from below | (53) | stays milled for now: square ends are not promised |
| Steel strip, 5 | 65 / 88 | [flat bar 40 x 10, one metre](https://item.taobao.com/item.htm?id=973463309040), ¥34.80. The seller also cuts, drills and taps: ¥60 for all (a). US$14.23 together | none. 198 long, as four saw cuts come off the metre (w) | **51** | bought as drawn |
| Thick plug, 1 | 23 / 35 | [pin gauge](https://item.taobao.com/item.htm?id=657164761280) Ø12.97, ¥6.50, US$0.98 | the hole in the upper arm Ø13.0 +0.1 / 0 in the place of 13.5 | **22** | bought, drawing changes |
| Thin plug, 1 | 22 / 33 | the same, Ø10.77, ¥6.50, US$0.98 | the hole in forearm, both wrist brackets and flange Ø10.8 +0.1 / 0 in the place of 11.0 | **21** | bought, drawing changes |

**Screws:** none more. Bought base posts or touch probe's posts would need M8 x 16, one kind more.

## Before a drawing is changed

- **Pieces of the mast's profile do not do for the holders' posts.** They were the first choice here: ¥15.81 each, 3.5 times as stiff, and such an end lifts at 44 N·m where today's lifts at 19 and 13.6 come (w). But the arm measures itself by touching these four posts from eight sides, and takes each for a round bar ([`arm/measures.toml`](../../../../arm/measures.toml)). The profile has a slot in the middle of each side. Mechanical found that before it was drawn, so the posts stay round.
- **At the touch probe they do not fit.** The camera's plugs and their plate stand 1.5 mm from the round post there, wires 2.6, and a square one would cut into them (w). So that place keeps a round post.
- **The base posts, looked at a second time.** The grooves in the base top hold the milled ones, so that no post turns with its screw; with bought ones a spanner has to. Of the shop's sizes only Ø35 is as good as ours: its end lifts at 1.62 times the load of the joint's peak, today's at 1.57, one of Ø30 at 1.39 and one of Ø25 at 1.15 (w). It leaves 1.4 mm of air to the base joint, today it is 1.9 (w).
- **Why square ends matter there.** A slanting end leans its post. The arm stands on the four, its touch probe on the other two, and a new arm has to find its probe before anything on it has been measured. The shop also takes a drawing with the order. Whether it then holds 0.05 for the base's posts and 0.1 for the probe's is a question to a person there.
- **The pins centre as well as a turned plug.** They come in steps of 0.01 mm. EYOU's drawing gives the bore of the PHU14 as Ø10.8 +0.1 / 0, so a pin of 10.77 always goes in, and a part then sits at most 0.13 mm aside (w). For the PHU17's bore and the PHU20's no tolerance is named: three sizes side by side cost ¥19.50, and the largest that goes in is taken. A pin has no step that stops it and no thread to pull it out: a turn of tape does the first, and it stands out a little for the second. The wires go through the same holes, so their edges are rounded: ours may stand 0.13 mm into the way.
- **Mast and posts become one kind of part from one shop.** That also fills the open line of the mast in the parts list: 748 long, ends milled and tapped, ¥31.81.

## Ready-made locks

**Why none of them saves money:** J6 has its own bolts, and the tools have theirs. Each bought lock still needs a milled plate on both sides. So flange and tool plates do not go away, and the lock's price comes on top.

| What it is | Size, middle | Weight | Load its maker names | How it is worked | Comes back to | Price: arm's half, tool's half | Why not |
|---|---|---|---|---|---|---|---|
| [ATI MC-10](https://www.ati-ia.com/app_content/Documents/9620-20-B-MC-10%20Tool%20Changer.pdf), hand changer with a turned collar | Ø53 x 43.5, middle filled by a steel post | 381 g | 5 kg, 3.7 N·m of tilt | collar turned by its lobes, 2.3 to 2.8 N·m, until it clicks | 0.09 mm | only on request | below our 4.1 N·m, no room for contacts, nearly twice as high and heavy |
| [ATI MC-6](https://www.ati-ia.com/app_content/Documents/9620-20-B-MC-6%20Base%20Tool%20Changer.pdf), three sloped teeth turned onto three lugs, a disc spring under them | not read | 720 g | 2.3 kg, 13.6 N·m | a handle with a catch at both ends | not said | only on request | our own principle, 3.4 times as heavy |
| [DESTACO TC1](https://www.rg-group.com/store/images/document/DESTACO/TC1_Series_Manual_Tool_Changer_Flyer.pdf), slides on from the side and locks by itself | 25 high, middle open, no size given | 330 g | [10 kg](https://www.destaco.com/tc1-manual-tool-changers/product/TC1-050-T-00)*, [100 N·m](https://destaco.com/de/robotic-tooling/cobot-solutions/tc1-manual-tool-changers/productdetails.TC1-050-M-01.html) | a push button, which a finger on the holder could press (a) | 0.025 mm | only on request | the best of all here. But [its manual](https://s3.us-west-2.amazonaws.com/catsy.1004/DLT-T+Family+-+839.pdf) warns that overload or strong shaking may part it when its slot points down, and an arm points everywhere |
| PL mount of cinema cameras, as [an adapter](https://www.bhphotovideo.com/c/product/1457675-REG/slr_magic_slr_pl_ea_pl_to_e_mount.html)* | Ø90 x 44*, middle Ø54* | 250 g* | none. [ARRI](https://www.manualslib.com/manual/2754422/Arri-Alexa-35.html?page=93)* wants a support above 3 kg | ring with two tabs, by hand, no figure | not said | [US$275](https://www.adorama.com/bmcursamptpl.html)*, [430](https://www.adorama.com/ziims3pl100.html)* | nearly twice as high, no load named, dearer than ours |
| Canon EF mount [with a lock ring](https://www.adorama.com/mbefebt6.html)* | 91 x 89 x 30 | 207 g* | none | ring, by hand | not said | US$449*, not looked up | the price of one half |
| [Baader ClickLock](https://www.baader-planetarium.com/en/baader-2%22-clicklock-eyepiece-clamps.html/), clamps a telescope's eyepiece | [31 long](https://agenaastro.com/baader-2-clicklock-clamp-zeiss-m68-2956268.html)*, holds a tube of Ø50.8 | not said | none. It once lifted a whole large telescope, not to be copied | ring turned 20° by the fingertips | not said | from €82, a plain tube | nothing keeps the tool from turning in it. A second lock would have to |
| [Gremsy's round release](https://www.kopterworx.com/gremsy-circular-quick-release.html), for cameras under drones | 65 x 60 x 20, hollow | 70 g | none. It carries a camera mount of [up to 9.9 kg](https://docs.gremsy.com/gremsy-h-series/gremsy-h16/general)* (w) | not said, with a safety button | not said | €139 for a set | the lightest, but no load named and a whole set for every tool |
| [Storz fire hose coupling](https://tameson.com/pages/storz-couplings)*, size 52 | tabs 66 apart* | [330 g](https://ewm-sales.com/en/Industrial_and_craft_supplies/Technical_trade/Fittings_technology/Storz_couplings/Kuppl_STORZ_C_52_MCC--4000352500.html)* each half | 16 bar* | part of a turn, its rubber ring is the spring | loose by nature | not looked up | 660 g for the pair |

Looked at and left after one figure: a [hub for racing wheels](https://us.maxgaming.com/us/-142/simagic-quick-release-adapter)*, 467 g. [Freefly's drone release](https://store.freeflysystems.com/products/toad-in-the-hole-quick-release)*, US$330 and a lever. [Schmalz's bayonet](https://www.schmalz.com/en/vacuum-technology-for-automation/vacuum-components/mounting-elements/tooling-system-sxt/quick-change-robot-bayonets-sxt-qc-con-307260/)*, 4.2 kg. [Jubilee's lock](https://reach.dog/shop/filastruder/products/twist-lock-assembly-for-jubilee)*, US$9, but its bar goes through the middle, where our contacts are.

**What the MC-6 tells us:** a maker of robot tool changers sells our principle, and names 13.6 N·m for it. It adds two things against shaking loose: a flat at the end of each slope and a catch on the handle. Our ring has neither and hangs on friction alone.

## What could not be found out

- **The seller's price for cutting, drilling and tapping the strips.** It is given only on request, and nobody was asked. The ¥60 are assumed.
- **How square the ends of bought posts are.** The shop names only the length: ±0.2 for the round posts as a rule, ±0.05 for more money. For the holders' posts that does: their place is found with the probe, and a tool forgives 0.8°.
- **The pads' price,** as nothing was uploaded.
- **Whether a pin of 50 mm, the usual length (a), goes in past J6** when a new J4 is fitted. Today's plug of 37 does, one of 88 did not.
- **The way of the tools in and out past square posts,** and a holder that stands 1 mm off. Only tools at rest were measured. The project's checks run once the parts are drawn.
- **Prices of ATI and DESTACO,** and the number of the patent that ATI's page calls pending for the MC-6.
- **MISUMI and 怡合达.** MISUMI sells [the same kind of post](https://my.misumi-ec.com/vona2/detail/110310879929/), but its pages keep programs out. For 怡合达 a web search brought nothing.
- **Freight** from these shops to us.
