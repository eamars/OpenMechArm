# EYOU RHU-14L-52: the wrist joint, from the maker's sheet and drawing

- Transcribed 2026-12-21 from two of EYOU's files (listed in [`vendor/README.md`](vendor/README.md)):
  the RHU spec sheet v1.47 (2026-08-11), sheet A, and the outline drawing
  `RHU-14L-52-X-XX-E&C-A02-2026.10.14.pdf` (two pages).
- The larger joints (PHU17, PHU20) and everything about control, protocol, power and faults are
  transcribed in OpenAutoTurret, `Hardware/HDP-001/eyou-phu-datasheets.md`. The same user manual
  and communication manual cover the RHU.
- Anything inferred rather than read is marked *(inferred)*.

## 1. Spec sheet A: RHU-14L-52

All torques and speeds at the output unless the row says "motor". The arm uses ratio **100**.

| Row (maker's label) | Ratio 50 | Ratio 80 | **Ratio 100** |
|---|---|---|---|
| Motor rated output power; rated / peak torque | 46 W; 0.11 / 0.33 N·m | | |
| Joint rated output power, life-limited | 15 W | 14 W | 11 W |
| Rated torque at 2000 rpm motor (输入2000rpm时额定扭矩) | 3.7 N·m | 5.4 | **5.4** |
| Average load torque (输出端平均负载扭矩) | 4.8 | 7.7 | **7.7** |
| Start-stop peak torque (输出端启停峰值扭矩) | 12 | 16 | **19** |
| Momentary max external torque | 24 | 35 | **35** |
| Backlash | ≤ 20″ | ≤ 20″ | ≤ 20″ |
| Rated speed, life-limited | 40 rpm | 25 | **20 rpm (120°/s)** |
| Peak speed | 99 rpm | 62.5 | **50 rpm (300°/s)** |
| Reflected inertia at the output (B) | 19275 kg·mm² | 49344 | **77100** |

| Row | RHU-14L-52 (all ratios) |
|---|---|
| Reducer | strain-wave |
| Brake | B or N |
| Size Ø × axial | **Ø52 × 61.1 mm** |
| Mass B / N | **0.397 / 0.382 kg** |
| Hollow bore | **8 mm** |
| Radial load; axial load (dynamic / static) | 1050 N; 1050 N |
| Allowable bending moment | **35 N·m** |
| Torsional stiffness | **5000 N·m/rad** |
| Reducer input inertia (B) | 7.71 kg·mm² |
| Voltage | 48 V rated, 24–48 V |
| Encoders | dual absolute: **motor side 17 bit**, output side 19 bit |
| Ports | power (DC in, DC out), CAN FD (in, out), EtherCAT (in, out), STO (1, 2) |
| Protocol; modes | EtherCAT / CANopen; PP, PV, PT, CSP, CSV and others |
| Temperature; housing rise; noise; life | −20 … 60 °C; ≤ 60 °C; ≤ 60 dB; > 8000 h |

For comparison, the next size up on the same sheet, **RHU-17L-60** at ratio 100: Ø60 × 66 mm,
0.538 / 0.521 kg, bore 10 mm, rated 16 N·m, average 27, peak 37, moment 50 N·m, stiffness 5000
N·m/rad, peak speed 40 rpm.

**RHU-14L-52-F** (force control, sheet 3): the same torques; Ø52 × 65 mm; an output bearing of only
370 N and 12 N·m; torque sensor range 18 N·m.

## 2. Outline drawing

The drawing's file name says A02; its title block says "RHU14 (Preview), A01".

**Body and length**
- Overall length **61.1 mm**: a body of 50 ± 0.5, then 9 ± 0.5 of output stage, then a centring
  step of 2 ± 0.3.
- Body Ø50 (0 / −0.1) and Ø51.8 (0 / −0.1); mounting diameter **Ø52 h7**.
- Bore **Ø8 (+0.1 / 0)**.

**Output (turning) side**
- Centring diameters **Ø32 h7** and **Ø42 h7**. Two places are marked 使用此处定位, "locate here".
- **8 × M3, 5 deep, on Ø27, in four pairs**: 36° between the two holes of a pair, the pairs every
  90°. (The drawing's note says 均布, "evenly spaced", but its own dimensions give 36° and 18°,
  and the 3D model agrees with the dimensions.)
- **Two Ø2 dowel pins** on the same circle, each 18° before the first hole of a pair. The drawing
  shows them as "2 × Ø2 (0 / −0.02)"; the 3D model shows they are pins (GB/T 119, 2 × 8), not
  holes. They stand 3 mm proud of the face the next part sits on. That part needs two Ø2 holes
  for them, and they fix its angle.
- The M3 holes and the pins are in the Ø32 centring boss, which stands 2 mm proud of the Ø42
  stage. The next part sits on the boss, 11.1 mm ahead of the housing ring's face.

**Fixed (housing) side**
- Front ring: **12 × M2.5, 5 deep, on Ø47**, every 30°. On the same circle, 15° from them, are
  **four more threaded holes that the drawing marks as not to be used** (4个螺纹孔不可使用), one
  every 90°, and the sunk heads of EYOU's own eight screws *(positions from the 3D model)*.
- Section D-D, from behind the ring: **8 × M3, 3.5 deep**, evenly spaced.

**Rear**
- Connectors on the rear face (CAN, EtherCAT, STO), a joint status LED, and the bore's opening.
- **Power is not a connector on the joint.** Two flying leads leave the rear (此处甩线): **22 AWG,
  300 (+35 / 0) mm** each, ending in an **XT30U-M** and an **XT30U-F** (power in and out
  *(inferred)*). An XT30U is 5.6 × 10.2 mm, with 9.4 and 10.7 mm housings.
- **The XT30U-F lead is drawn running through the joint's own bore** (page 2, and the 3D model):
  it leaves the rear, turns back, passes through the bore and comes out at the centre of the
  output face, towards the next joint. The XT30U-M lead leaves the rear directly.

## 3. What this means for the arm

- **How it mounts** *(inferred from the drawing; confirm in CAD against the 3D model)*: the link
  that holds the joint is a plate bolted onto the housing's front ring (M2.5 on Ø47), with a hole
  that the Ø42 output stage passes through. The body hangs free behind the plate. The next link
  bolts onto the output face (M3 on Ø27, located by Ø32 or Ø42 and the two dowels).
- **Room behind the joint:** the rear connectors and the two power leads need space to plug and
  bend. The layout allows about 30 mm; on the 3D model the plugs stand 2.8 mm out of the back and the leads about 9.
- **An XT30U does not pass through the Ø8 bore** (it is 10.2 mm wide). EYOU's drawing shows the
  power-out lead already through the bore, so the joint should arrive that way; any other wire
  that must go through is threaded bare and its connector fitted afterwards.
- **The leads are far longer than the wrist needs** (300 mm each, between plugs 20 to 150 mm
  apart). See [`docs/003-wrist-design.md`](../docs/003-wrist-design.md).
- **The power leads are 22 AWG.** That suits the wrist, where each lead carries only the wrist
  joints and the tool. It is one more reason the wrist is the last thing on the power chain.
- **Speed:** 120°/s rated and 300°/s peak at ratio 100. The base joints are slower (PHU20-101:
  120°/s rated, 186°/s peak), so the wrist is not the limit.
- **Firmware:** EYOU's folder carries one firmware for "RHU14–25 and PHU08" (V0.0.0.67D,
  2026-12-07) and another for "PHU11–40 and RHU32–40" (V0.0.0.66, 2026-10-21). What holds for the
  PHU's firmware is not proven for the RHU14L's.

## 4. Not stated

- Rated current.
- The brake's holding torque.
- Output encoder accuracy and repeatability.
- The types of the CAN, EtherCAT and STO plugs on the rear face. The 3D model's sockets have the size of **JST GH 1.25**, 3 and 4 pins
  ([maker's sheet](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf)); which of the two 4-pin pairs is STO is not marked. Asked in the order message.
