# The optional shoulder spring: an independent review

- **Asked:** Is the optional spring at the shoulder sound, and what should be made ready for it?
- **Came out:** Sound as a machine part, but only its one M8 thread is worth preparing. Both PHU20 try their own brakes first; the spring comes up again if both slip below 65 N·m. One fault: it spoils the shoulder's rear stop.
- **When:** 2026-12-31

*Written on 2026-12-31, at the owner's wish, by a reviewer who had no part in the design. The master coordinator checked it: the fall after a power cut, with all six joints in the sum, comes to 110 to 190 mm from standstill ([`fall.py`](fall.py)); the review has the shoulder alone, and at its upper end a brake that slides 15 % weaker than it holds. At the rear stop, run again, the kit meets the base's rubber ring at -117° and its metal at -119. Read again at the source: the brakes of 61 and 90 N·m, the insurers' 1.3, and how ABB and Universal Robots try their brakes. Not read again: the brake of 82, the costs, and the other arms.*

**Verdict: simplify it.** Keep the one M8 thread in the shoulder bracket and prepare nothing else of the spring now: no cut in the printed shell, no cover, no drawings, no software. When the two PHU20 joints arrive, let each test its own brake with its own motor, which costs nothing and takes about an hour.

**What would change my mind:** both brakes slip below 65 N·m at the output.

**(M)** measured or rated by a maker or institute, **(R)** reckoned by me, **(A)** assumed.

## 1. Is the problem real?

Yes, but probably smaller than feared.

**Load.** Stretched level with 2 kg in the gripper, gravity asks 50 N·m of the brake (R), as the project says. Empty it is 35, in the rest pose 12 to 16 (R).

**What such brakes hold,** in joints of the same size and gear ratio:

| Joint | Its brake, at the output |
|---|---|
| [Harmonic Drive SHA20A](https://www.electromate.com/media/assets/catalog-library/pdfs/harmonic-drive/harmoninc_sha_catalog.pdf) | 61 N·m (M) |
| [Harmonic Drive CHA-20A](https://innodrive.ru/upload/iblock/942/ulccwznaongz0x3bme1dkql231sx9i5h.pdf) | 82 N·m (M) |
| [Harmonic Drive CanisDrive-20A](https://harmonicdrive.de/fileadmin/Downloads/Produkte/Dokumentation_Vorgaengerversionen/Harmonic_Drive_CanisDrive-A_EN_1070431.pdf) | 90 N·m (M) |
| PHU20 in EYOU's own EC05 arm with 5 kg (`Hardware/vendor/manuals/ec-arm-manual-v1.1.md`) | has to hold 54 to 73 N·m (R) |

The last line is the best evidence: EYOU sells an arm that asks more of this brake than ours does, and says its brakes keep the pose without power. My guess for the PHU20 is 80 to 90 N·m (A): a margin of 1.6 to 1.8, not 1.2.

**Usual margin.** German accident insurers test a holding brake with [1.3 times its load](https://publikationen.dguv.de/widgets/pdf/download/article/4334) (M). Here that is 65 N·m.

**An overloaded friction brake slides, it does not let go.** If brake and friction hold 45 N·m together, the arm sinks only from below 26° above level, and presses with 18 N. At 35 N·m: 45° and 31 N (R). With nothing in the way the tool still reaches 0.6 to 1.7 m/s: not harmless.

**Other help.** The gear alone holds [5 N·m at most](https://www.electromate.com/media/assets/catalog-library/pdfs/harmonic-drive/harmonic_shf_shg_catalog.pdf) (M). Shorted motor windings would only slow the arm to 9 to 18° a second (R), and EYOU's papers offer no such function.

**The larger fall is a different one.** If the 48 V dies without warning, the brake bites 0.15 s late (M). Stretched out with 2 kg the tool then sinks 110 to 250 mm from standstill, 190 to 325 mm if it was going down (R, brakes of 61 to 90 N·m). `docs/safety.md` says 45 to 115, because its sum stops when the brake bites. A spring would make the first about 25 mm. That is its best argument, and the pages miss it. The owner has accepted this fall; if that changes, the spring is the right tool.

## 2. Is this spring a good answer?

Sound as a machine part, not finished as a system.

**It does not limit J2.** With the kit on, J2 still goes from +3 to -110°, 2 mm clear at the tightest place (R, simulator). At most 0.4 % of the places the tool can reach are lost, all 130 to 220 mm from the base's axis (R). The small range in the picture is the arm's own: its stops allow 113°. A FANUC LR Mate has 245° (M), EYOU's EC05 240° (M).

**It is in the way of more travel.** That could only come at the back, where the kit meets the base's skin at -114° (R).

**New fault: it spoils the rear stop.** In a runaway the rubber works from about -114 to -122°. The kit's gate hits the base's metal at -117°, with the rubber half used (R). The spring's page checked only to -110°. The gate needs about 10 mm off one corner.

**What it adds:** a chain under 500 N in the open, a place that pinches, 29 J to let out at each disassembly, a software term, a cut shell. The project's own DFMEA counts one alarming line made rarer and three new ones. Nobody has reckoned the spring's life.

## 3. Machining and cost

My estimates (A), no shop asked.

| Way | CNY | Owner's time | What it gives |
|---|---|---|---|
| M8 thread now | 0 to 20 | none | keeps the door open |
| **Joint tests its own brake** | **0** | **1 h for both** | **the answer, before an arm exists** |
| Same with lever and weights | 100 to 200 | half a day | the same answer |
| Test on the finished arm only | 0 | 1 to 2 h | the answer, but late |
| Parking rest or strap | 20 to 100 | 2 h | helps only when parked |
| 1 kg at full reach, not 2 | 0 | none | 42 N·m instead of 50 |
| **Spring kit** | **900 to 2,300** | **4 to 8 h** | leaves the brake 24 N·m |
| Gas spring | 700 to 1,900 | about the same | leaves 32 N·m, same brackets |
| Torsion spring | 500 to 1,500 | about the same | leaves 24 N·m, wires pass its coils |
| Counterweight, 10 kg | not priced | | swings into the bench |
| Larger joint, PHU25 | 3,700 to 4,200, and months | rebuild | a brake only 0.03 kg heavier |

| Part of the kit | How it is made | CNY |
|---|---|---|
| Block and pin | milled, turned | 205 to 470 |
| Gate with cheeks | milled | 250 to 500 |
| Three tabs for the tube | milled | 180 to 450 |
| Tube | bought, cut, drilled | 60 to 150 |
| Rod, plate, nut | turned | 80 to 200 |
| Spring | catalogue | 10 to 60 |
| Chain, four bearings with pins | catalogue | 30 to 85 |
| Screws, prints for the skin | catalogue, own printer | 25 to 45 |
| Shipping | | 100 to 300 |

**The thread** needs no new tool or clamping. It leaves 4.5 mm of metal to the edge: thin by the usual rule, but only the screw's own pull loads it. Low risk.

**The self-test,** joint on the bench, nothing on its output:

1. Brake open: read the friction.
2. Brake to manual and shut (0x2110 = 0, 0x2111 = 1), drive on in torque mode, speed limit low.
3. Raise the torque slowly to 0.64 N·m at the motor (757 thousandths of rated): 65 N·m at the output.
4. The motor's encoder stands still: passed. Set the brake back to automatic.

The stronger joint goes to J2; J1's brake carries no weight. By EYOU's user manual (p. 88) the brake can be shut with the drive on; nobody has tried it yet. ABB tests its robots [the same way](https://www.manualslib.com/manual/2131954/Abb-Omnicore.html?page=168). Expect about 10 % accuracy (A). The metal need not wait.

## 4. How do others do it?

"None" means none found in the maker's manual.

| Arm | Brakes | Spring or counterbalance | When power goes |
|---|---|---|---|
| **Large** | | | |
| [KUKA QUANTEC-2](https://res.cloudinary.com/reshape-prod/image/upload/v1707151125/products/documents/sheoo7fuf9qfcj8otvid.pdf) | yes, axes not listed | oil and gas cylinder at axis 2, to take load off it | brakes shut |
| [Stäubli TX200](https://www.manualslib.com/manual/3391561/Staubli-Tx-200-Series.html) | every joint | springs at axis 2 | brakes shut |
| [ABB IRB 1400](https://www.manualslib.com/manual/1256632/Abb-Irb-1400.html), 225 kg | every axis | two springs at axis 2 | brakes shut |
| **Small, 3 to 10 kg load** | | | |
| [Universal Robots UR5e](https://www.universal-robots.com/manuals/EN/PDF/SW5_19/user-manual-UR5e-PDF_online/710-965-00_UR5e_User_Manual_en_Global.pdf) | every joint | none | brakes shut |
| [KUKA AGILUS-2](https://www.robotbutikken.dk/wp-content/uploads/Spez_KR_AGILUS-2_en_V5.pdf) | every axis | none | brakes shut |
| [ABB IRB 120](https://library.e.abb.com/public/35c8d30aebad4d13b945a1943e354ac5/3HAC035728%20PM%20IRB%20120-en.pdf) | every axis | none | brakes shut |
| [FANUC LR Mate 200iD](https://haascnc.com/content/dam/haascnc/service/guides/online-manuals/haas-robot-package/fanuc-manuals/HRP-1-Mechanical-Unit-Operators-Manual.pdf) | every axis | none | brakes shut; from full speed and load J2 runs on for 43° |
| EYOU EC05 (manual in this repo) | every joint | none | brakes keep the pose |
| **Low cost, or without brakes** | | | |
| [UFACTORY Lite 6](https://static.generation-robots.com/media/ufactory-lite6-user-manual.pdf) | in the joints | none | keeps its pose, may sink a little |
| [Kinova Gen3](https://www.kinovarobotics.com/uploads/User-Guide-Gen3-R07.pdf) | none | none | falls, slowed by [its motors](https://kinovarobotics.com/de/ressourcen/gen3-faq) |
| [PAROL6](https://docs.source-robotics.com/PAROL-docs/latest/assets/PAROL6-manual.pdf) | none | none | falls; fold it before switching off |
| [Trossen X-series](https://docs.trossenrobotics.com/interbotix_xsarms_docs/ros_interface/ros1/quickstart.html) | not found | not found | collapses with its motors off; hold it by hand |

**A spring as a backup for the brake is not common at this size. I found none.** Large arms have springs to take load off motor and gear all day, and brakes besides. The others rely on:

- Brakes that shut by themselves, with margin.
- A stop button that brakes with the motors first, then cuts the power.
- A regular brake test. Some Universal Robots arms [check their brakes at every switch-off](https://www.universal-robots.com/manuals/EN/HTML/SW5_26/Content/prod-serv-man/UR20/serv-man-safe-brake.htm) and keep the motors on if one fails.
- Without brakes: folding or holding the arm before the power goes.

This arm has the brakes and the stop. The test is missing, and it is free.
