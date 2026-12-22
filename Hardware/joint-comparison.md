# Which maker's joints for the arm: a comparison

- Date: 2026-12-22. A study for the owner. Nothing is ordered, and this does not order anything.
- **Question:** is EYOU the best joint for this arm, or does another maker, or another kind of
  joint, do better?
- **Answer:** keep EYOU as the working choice. On what the makers publish, none beats it for this
  arm. Two are close enough to be the fallback: **Leadshine HJ2** first, **TI5** second. The
  low-ratio kind (Damiao, RobStride and the like) does not suit this arm.
- **How it was tested:** each maker's set of six was put into the project's own arm model in place
  of today's joints (§6). The figures are the makers' own; §7 says who read what, and from where.
- **Closes when** EYOU's answers to the drafted enquiry are in
  ([`eyou-order-message.md`](eyou-order-message.md)). §5 lists the answers that would overturn
  this.

## 1. What the arm asks of a joint

From the model, with 2 kg at the tool and every joint at 120°/s and 180°/s² at once:

| Joint | Holds still, worst pose | Peak when moving | Tilt on its own bearing | Cable bore today |
|---|---|---|---|---|
| Base | 0 N·m | 15 N·m | 45 N·m | 13 mm |
| Shoulder | 31 | 42 | 25 | 13 |
| Elbow | 12 | 18 | 11 | 10.8 |
| Wrist, each of three | up to 3.2 | up to 5.5 | up to 7.8 | 8 |

The arm's design also relies on three things in every joint:
- **a brake**, so the arm stays where it is when the power goes or the stop button is hit;
- **a hole through the joint**, because every wire runs through the joints (docs/010);
- **its own output bearing carrying the next section**, with no extra bearings.

## 2. Two kinds of joint: low ratio, or about 100 to 1

A low-ratio joint (a motor with a 6-to-1 up to 48-to-1 gearbox) can be pushed by hand and is cheap.
A 100-to-1 joint is stiff and has almost no play, but cannot be pushed by hand.

| | EYOU today (100 to 1) | Low-ratio sets (Damiao, RobStride, CubeMars, MyActuator RMD-X) |
|---|---|---|
| Brake | on all six | **none**, on any model of the four makers |
| Hole for cables | 13 / 10.8 / 8 mm | **none**, except CubeMars AKH (7 mm) and one MyActuator (8.6 mm) |
| Play at the tool, every joint's play added up | 0.16 mm | 4.7 and 5.6 mm for the two makers that publish it; Damiao and RobStride publish none |
| Shoulder's load when holding, of its rating | 61 % | 39 to 99 % (99 % is RobStride, on its rating for standing still) |
| Arm weight | 9.1 kg | 7.9 to 8.1 kg |
| Price for six | ¥7,225 for three, wrist joint unpriced | ¥5,191 (RobStride's list); about US$1,700 (Damiao) and US$2,447 (CubeMars) at overseas shops |

**Low ratio is out for this arm**, for three reasons that are about the arm, not the brand:
- **No brake.** The arm falls whenever power is cut. OpenArm, which is built on Damiao motors,
  warns in its safety guide that after an emergency stop "the load being held will fall rapidly".
- **No hole for the cables.** The wiring in docs/010 would have to become loops outside the arm.
- **Play of millimetres at the tool**, against 0.16 mm. One measured arm on such joints (ARMADA,
  CubeMars motors) repeats to 2.6 mm on average. Seeed claims under ±0.1 mm for its arm on
  RobStride motors, without saying how it was measured.

What the low-ratio kind would have bought, and why it is not needed here:
- **Leading the arm by hand.** Not needed. Demonstrations for training are recorded with a
  second, light arm moved by hand (GELLO does this for UR5, xArm and Franka arms, for under
  US$300 of parts) or with a headset. Docs/010 names both and leaves the choice open.
- **A softer hit.** It is hardly softer. With the base turning at 120°/s, today's arm hits a hand
  held against the bench with about 1,000 N. A joint with no rotor inertia at all, at half the
  weight, would still hit with about 700 N; the limit for a hand is 140 N. The arm's own weight
  and the payload do this, not the gears. Near a person the answer is a speed limit: about 17°/s
  today, 24°/s at best.
- **Lighter joints.** They barely unload the shoulder: 31 N·m becomes about 29.

If contact has to be felt later (collision detection, force-aware learning), EYOU sells the
shoulder and elbow sizes with a torque sensor built in, for ¥300 to 500 more each. They are 8 mm
longer and their bearings carry less (91 N·m against 141 on the size used at the base and
shoulder). That is a choice for after the first arm moves.

## 3. The makers of the 100-to-1 kind

They all build on the same four gear sizes, so their torque ratings are nearly the same, and each
one's set carries this arm. They differ in what follows.

| Maker | A braked joint in all three sizes? | Bores: base and shoulder / elbow / wrist | Wrist joint with brake: length, peak, weight | Bus | Publishes gear stiffness / bearing moment | Price |
|---|---|---|---|---|---|---|
| **EYOU** PHU, RHU | yes | 13 / 10.8 / 8 mm | 61 mm, 19 N·m, 0.40 kg | CANopen, EtherCAT | yes / yes | ¥2,475, ¥2,275 (its Taobao shop); wrist joint unpriced |
| **Leadshine** HJ2 | yes | 18 / 17 / 10 | 74 mm, 11 N·m, 0.38 kg | EtherCAT only | no / no | US$859, 799, 669 (its overseas store): US$4,524 for six |
| **TI5** CRA-RI (= Honpine HPJM-RE) | yes | 18 / 18 / 12 | 85.5 mm, 11 N·m, 0.46 kg | CAN and EtherCAT; CANopen only on the one-encoder version | no / standing still only | US$1,245 to 1,392 each (overseas resellers) |
| RealMan WHJ | yes | 9 / 9 / 8 | 64 mm, 0.43 kg; one torque figure (10 N·m), not said whether rated or peak | CAN FD, own protocol | no / no | about US$6,900 for six (overseas reseller) |
| ZeroErr eRob | **no**: its smallest is 0.83 kg | 18 / 18 / 18 | — | CANopen, EtherCAT | no / yes | about ¥8,000 each for the base size |
| Juxie R | **no**: no brake at wrist size | 12 / 12 / 8 | 54 mm, 16 N·m, 0.27 kg, no brake | EtherCAT, CANopen, CAN FD | no / no | not published |
| MyActuator RH | **no**: no brake at wrist size | 12 / 12 / 10 | 82 mm, 28 N·m, 0.78 kg, no brake | own CAN protocol, 0.01° steps | no / no | US$8,648 for six |
| Leaderdrive KAH | **no**: nothing below 1.5 kg | not published | — | not published | partly / yes | not published |
| Xianghan SJC | sizes yes; weight and length not found | 16 / 12 / 7 | Ø52, 19.5 N·m | EtherCAT, CANopen | no / no | not published |

A Taobao price and an overseas store price are not the same thing. For the one joint with both on
file (ZeroErr's base size) the overseas price is 1.4 to 2 times the price in China. No price in
China was found for Leadshine or TI5.

## 4. EYOU against the two fallbacks, in the model

| | EYOU | Leadshine HJ2 | TI5, slim bodies |
|---|---|---|---|
| Arm weight | 9.1 kg | 8.7 kg | 7.9 kg |
| Shoulder holding, of rated | 61 % | 60 % | 61 % |
| Elbow holding, of rated | 39 % | 39 % | 40 % |
| Wrist when moving, of peak | 29 % | 50 % | 50 % |
| Play at the tool, arm stretched, all joints added | 0.16 mm | 0.08 mm | 0.09 mm |
| Hit on a hand held against the bench, base at 120°/s | 1,008 N | 872 N | 907 N |
| Tool falls on a power cut, before the brakes hold: stretched / at work | 76 / 34 mm | 84 / 51 mm | 82 / 46 mm |
| Tool's give under a 10 N sideways push at work | 0.16 mm | cannot be worked out: gear stiffness not published | the same |

Reading it:
- **The lighter joints change nothing for the motors.** The weight they save sits at the base and
  shoulder, which no joint has to lift.
- **What the fallbacks have:** bigger holes for cables (18 mm against 13, and 10 or 12 mm against
  8 at the wrist), and half the play on paper.
- **What EYOU has:**
  - the lowest known price for the three big joints (¥7,225, against US$2,517 at Leadshine's
    overseas store);
  - the shortest and strongest wrist joint, which the wrist layout was drawn around (61 mm
    against 74 and 85.5 mm);
  - every figure the model needs, published: gear stiffness, bearing moment, rotor inertia;
  - CANopen, the same bus and the same joints as the turret project, so one piece of bus software
    and shared spares;
  - a torque-sensing version of the same joints, if wanted later.

## 5. What would overturn this

EYOU stays the working choice until one of these comes back from EYOU's answers:

| EYOU's answer | Then |
|---|---|
| The wrist joint (RHU-14L) costs much more than the big joints, or cannot be bought | price Leadshine's and TI5's wrist joints in China and compare the sets again |
| The wrist joint's firmware cannot close its position loop on the output encoder | the same |
| A brake holds less than its joint must hold (31, 12 and 3.2 N·m) | the same |
| The wires of docs/010 do not go through the 8 mm wrist bore with room to spare | Leadshine (10 mm) or TI5 (12 mm) at the wrist |

One more risk, which no answer removes: on 2026-12-20 EYOU's PHU listings showed 0 to 5 sales and
no reviews. It is a young product.

If a fallback is needed, **Leadshine first**: a firm price, a known maker of drives, bigger bores,
and the rotor figures published. Its cost is EtherCAT instead of CAN, which means different bus
wiring through the arm and new bus software. **TI5 second**: the biggest bores and the lightest
arm, but no CANopen on the two-encoder version, a wrist joint 24 mm longer than today's, and a
parameter table marked "for reference only". Leadshine's other line (RJ1) lists CANopen; its sizes
and prices were not read.

**Whichever maker wins, the model and its checks carry over.** All three use the same gear sizes
in bodies of 52, 80 and 90 mm. What would be redrawn is each bracket's bolt pattern and centring
step, and the wrist for a longer joint.

## 6. How the test was run

```
python Hardware/joint-comparison/compare.py                  every set
python Hardware/joint-comparison/compare.py "Leadshine HJ2"  one set
```

- The figures are in [`joint-comparison/candidates.toml`](joint-comparison/candidates.toml), with
  each maker's source above its entries. The sets of six are in
  [`joint-comparison/sets.toml`](joint-comparison/sets.toml).
- **Kept from today's arm:** every position, every part we make, each joint's outer shape.
  **Changed with a set:** each joint's weight, ratings, gear stiffness, rotor inertia, play and
  brake. So it answers "the same arm with other joints in it", not "the arm redrawn around them".
- A figure a maker does not publish is left out, and what depends on it prints as
  "not published". Nothing is estimated.
- With today's joints it prints the same loads as `python sim/dynamics.py loads`.
- The hit and the fall use the project's own simple models (sim/dynamics.py). The bearing's tilt
  stiffness is the same stand-in for every set, because no maker publishes one.

## 7. Who read what

**Read first hand for this study, 2026-12-22:**
- TI5's parameter table: [PDF](https://26813350.s21i.faiusr.com/61/ABUIABA9GAAg_LGbxQYonY_P_QU.pdf)
- Honpine's selection guide, the wrist joint's page and the bearing and brake table: [PDF](https://cdn.shopify.com/s/files/1/0673/6848/5000/files/HPJM-RE60-80-PRO__Honpine_Harmonic_Robot_Joint_Module.pdf)
- Leadshine's store, the HJ2 list and the pages of the three braked models used: [store](https://store.leadshine.com/collections/hj2-harmonic-integrated-actuators)
- OpenArm's safety guide: [page](https://docs.openarm.dev/overview/safety-guide)
- EYOU: the project's own transcriptions ([`eyou-rhu14l.md`](eyou-rhu14l.md), and OpenAutoTurret
  `Hardware/HDP-001/eyou-phu-datasheets.md` and `eyou-ph-phu-listings.md`).

**Read by a helper agent from the maker's own document, not re-read:**
- ZeroErr: [parameter table](https://www.zeroerr.cn/d/file/eRob系列关节模组的参数总表1.xlsx), [bearing moments](https://zeroerr.cn/issue/120.html)
- RealMan: [developer pages](https://develop.realman-robotics.com/en/joints/parameter/WHJ60/)
- Juxie: [catalogue](https://www.worldrobotconference.com/profile/robot/download/2026/07/21/20260721144628000483_20260721144628A042.pdf)
- MyActuator RH: [data sheet](https://doc.switch-science.com/media/files/b0e45997-7a2e-4aee-9057-2677b46b8319.pdf); RMD-X: [2025 catalogue](https://static1.squarespace.com/static/65098da04c5aa04f8f5ed336/t/687e92d71f42602362a7738c/1753125602005/MyActuator+2025+product+manual.pdf)
- Leaderdrive: [product page](https://www.leaderdrive.com/product/9.html)
- Xianghan: [catalogue](https://www.worldrobotconference.com/profile/robot/download/2026/07/23/20260723094042000344_20260723094042A194.pdf)
- Damiao: [2025 catalogue](https://www.worldrobotconference.com/profile/robot/download/2025/06/30/%E8%BE%BE%E5%A6%99%E7%A7%91%E6%8A%80DAMIAO%20-%202025%E5%B9%B4%E4%BA%A7%E5%93%81%E9%80%89%E5%9E%8B%E6%89%8B%E5%86%8C_20250630192546A441.pdf)
- RobStride: [spec sheet, 2026-12-08](https://raw.githubusercontent.com/RobStride/Product_Information/main/%E7%81%B5%E8%B6%B3%E6%97%B6%E4%BB%A3RS%E7%B3%BB%E5%88%97%E4%BA%A7%E5%93%81%E8%A7%84%E6%A0%BC%E4%BB%8B%E7%BB%8D(2026.12.08).pdf)
- CubeMars: its product pages at [cubemars.com](https://www.cubemars.com/)
- ARMADA's measured repeatability: [paper](https://arxiv.org/html/2502.16908). GELLO: [paper](https://arxiv.org/html/2309.13037v2)
- Seeed's arm on RobStride motors: [product page](https://www.seeedstudio.com/reBot-Arm-B601-RS-Assembled-Kit-with-Gripper-p-6865.html)

**Weakest figures:** reseller prices (TI5, RealMan, MyActuator, Damiao) came through search
results, and sites disagree by up to a factor of two. Juxie's bores were read off small drawings.

**Not published by anyone read:** the output bearing's tilt stiffness. **Published only by EYOU:**
gear stiffness per model. **Not published by EYOU:** the brake's holding torque and the output
encoder's accuracy; both are in the enquiry.
