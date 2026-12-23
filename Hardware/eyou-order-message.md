# Message to EYOU before the joint order

- Drafted 2026-12-21 for the owner to send. Vendor contact is the owner's.
- **EYOU is a working assumption, not a settled choice** (owner, 2026-12-22). No other maker does better
  on published figures; [`joint-comparison.md`](joint-comparison.md) §5 lists the answers here that would overturn that.
- **Closes when** EYOU's answers are written under each question below, and the order is placed or another maker is chosen.
- Why each question is asked: [`PROPOSAL.md`](../PROPOSAL.md) §6.1, and the study's §6 and
  HDP-001 §8.11 in OpenAutoTurret.

## The message (Chinese, to send)

```
您好，我准备用贵司关节模组搭一台 6 轴科研机械臂（负载 2 kg，臂展约 680 mm），想一次订齐 6 个关节，
总线用 CANopen。下单前想确认报价和几个技术问题：

一、报价和货期
  1. PHU20H-90，减速比 101，带抱闸        × 2
  2. PHU17H-80，减速比 101，带抱闸        × 1
  3. RHU14L-52，减速比 100，带抱闸        × 3
  请问各型号单价、现货还是需要排产、大概多久能发货？RHU14L 可以在淘宝店下单吗？
  另外想了解多买一个 RHU14L（带抱闸）作备件的价格。

二、技术问题
  1. 全闭环：目前出货的固件（PHU 和 RHU14L）是否都支持位置全闭环（0x221A = 2）？出货固件版本是多少？
  2. CANopen：是否使用经典 CAN 2.0 帧、1 Mbit/s？CSP 模式下支持的最小同步/插补周期是多少（0x60C2），
     2 ms 和 4 ms 可以吗？
  3. 抱闸：PHU20、PHU17、RHU14L 的抱闸在输出端的保持力矩分别是多少？
  4. 编码器：输出端编码器的绝对精度和重复精度是多少角秒？关节的重复定位精度是多少？
  5. 线束：用户手册装箱清单列了电源转接线、GHR-04V-S 调试线和 CAN 线各一根，STO 线是否也附带？能否多配几套？
     另外，RHU14L 的两根电源甩线（300 mm）能否按指定长度定制（例如 100 mm）？
     出货时 XT30U-F 那根线是否已按外形图穿过中空孔？
     末端的那个 RHU14L 不需要向后供电，能否不带 XT30U-F 那根电源输出线出货？
     PHU 后端并排的两个电源插座、两个 CAN 插座、两个 STO 插座，是否都是内部并联（可以一进一出串到下一个关节）？
     DC out 最多允许向下级关节输出多大电流（PHU 和 RHU14L）？
     RHU14L 后端有两对 4 针插座，STO 是否也是与 CAN 同一列的那一对（手册图中 PHU 如此）？
     电源负极（DC-）、CAN 收发器的地与关节金属外壳（E_GND）之间，内部是否相连？
  6. STO：出厂默认的 STO 模式（0x253B）是 0 还是 1？（用户手册写 0，通信手册写 1）
  7. 总线：按 CANopen 订货后，能否用上位机切换到 EtherCAT？
  8. 再生能量：6 个关节共用一台 48 V 开关电源（过压保护最低 55.2 V）。PD50 泄放模块在多少伏开始放电？一个是否够用？需要外接电阻吗？
  9. 资料：资料包里 RHU-14L-52 的外形图文件名是 A02（2026.10.14），图框写的是 A01 (Preview)，
     3D 模型是 A01（2026.4.7）。请确认目前出货的 RHU14L 外形和安装尺寸与这份外形图一致。
  10. 输出轴承：PHU20、PHU17、RHU14L 输出端交叉滚子轴承的抗倾覆（力矩）刚度分别是多少（N·m/rad）？
  11. 多圈计数：断电后多圈位置（0x2770）是否保持？关节断电时停在 ±180° 以外，重新上电能否读到正确的圈数？
  12. STO：STO 是由硬件直接切断电机驱动，还是经过固件处理？有没有安全认证？
  13. 安装螺钉：手册推荐 12.9 级、M3 2 N·m、M2.5 1.2 N·m。外圈和输出端的螺纹孔是钢还是铝，都适用这个力矩吗？
  14. 手动松闸：断电或故障时，如果需要用手把关节转开（例如夹到手），怎样松开抱闸？
  15. 电流：手册给出 RHU14L 额定 0.5 A。RHU14L、PHU17、PHU20 在 48 V 下的峰值电流分别是多少？
  16. 中空管：PHU 的中空过线管是否随输出端一起转动？PHU20 后端 Ø25 和 Ø81 圆周上的 M2 螺纹孔可以用来固定线夹或滑环支架吗？
  17. 输出轴承：PHU20 样本给出径向允许载荷 2826 N。机械限位发生一次性冲击时，瞬时径向载荷最大允许多少？
  18. 输出端安装：手册 3.3.2 说明输出法兰止口有两个作用：径向定位，以及把负载力矩传到交叉滚子轴承；
      并要求止口圆度、平面度 PHU 为 0.01、RHU14L 为 0.03，配合深度不小于止口的 3/5。
      如果 PHU20、PHU17 的输出端只靠端面贴合和螺钉锁紧，不做止口（装配时用定位芯轴对中，锁紧后取出），是否允许？
      额定和最大倾覆力矩是否仍然适用？这种情况下安装面的平面度要求是多少？
      RHU14L 输出端如果不做 Ø32 止口，只靠端面和两个 Ø2 定位销定位，可以吗？
  19. 静态功耗：关节使能、静止、不带负载时，PHU20、PHU17、RHU14L 在 48 V 下各消耗多少瓦？其中保持抱闸松开需要多少瓦？
  20. 温升：样本中的外壳温升 60 K 是在什么安装条件下测得的（散热板尺寸、环境温度）？

谢谢！
```

## What it asks, in English

**Quote and lead time** for six joints, all ratio 100/101, CANopen:

| # | Joint | Brake | Qty | Position on the arm |
|---|---|---|---|---|
| 1 | PHU20H-90 | yes | 2 | J1 base, J2 shoulder |
| 2 | PHU17H-80 | yes | 1 | J3 elbow |
| 3 | RHU14L-52 | yes | 3 | J4, J5, J6 wrist |

All six have a brake since the design review of 2026-12-22 ([`docs/007`](../docs/007-design-review.md) §2).

Also: in stock or built to order, how long until it ships, whether the RHU14L can be bought through
the Taobao shop, and the price of one spare RHU14L with brake.

**Technical questions:**

| # | Question | What the answer decides | Answer |
|---|---|---|---|
| 1 | Does shipped firmware support full closed loop (0x221A = 2) on PHU and RHU14L? Which version ships? | whether the tool position is free of gear wind-up | |
| 2 | Is CANopen in classic CAN 2.0 frames at 1 Mbit/s? Shortest cyclic period in CSP; are 2 ms and 4 ms accepted? | the bus hardware and the control rate | |
| 3 | Brake holding torque at the output, per joint type | whether the arm holds at full stretch with the power off | |
| 4 | Output encoder accuracy and repeatability in arcseconds; joint repeatability | whether 0.1 mm printing is reachable | |
| 5 | The manual's packing list has a power lead, a debug lead and a CAN lead: is a safety-line lead included too? Extra sets? Can the RHU14L's two 300 mm power leads be made to a chosen length (for example 100 mm)? Does the joint ship with the XT30U-F lead already through the bore, as drawn? Can the last one (J6) come without its power-out lead? Are the two power, the two CAN and the two STO sockets on the PHU each joined inside, so that lines can go in one and out of the other? How much current may DC out pass on? On the RHU14L, is STO the pair in line with CAN, as the manual draws it for the PHU? Are the power return, the CAN ground and the metal shell joined inside? | the wire list. J6's unused lead would stand in the middle of the tool. If the return is joined to the shell, the earth wire carries part of the current all the time | |
| 6 | Shipped default of the STO mode (0x253B): the user manual says 0, the communication manual 1 | the emergency-stop wiring | |
| 7 | Can a CANopen unit be switched to EtherCAT with the host tool? | keeps EtherCAT open for later | |
| 8 | At what voltage does the PD50 braking module start? Is one enough for six joints, and does it need the extra resistor? Our supply may shut down from 55.2 V | the power parts list | |
| 9 | The RHU-14L-52 drawing's file name says A02 (2026-10-14), its title block "A01 (Preview)", and the 3D model is A01 (2026-04-07). Do shipped units match this drawing's outline and mounting dimensions? (The model and the drawing agree with each other: checked in Fusion.) | whether the wrist CAD can trust them | |
| 10 | Tilt (moment) stiffness of the output bearing, per joint type, in N·m/rad | how far the base tilts under the arm, and whether the spare RU124 bearing is worth building in ([`docs/002-base-and-foundation.md`](../docs/002-base-and-foundation.md)) | |
| 11 | Is the multi-turn count (0x2770) kept with the power off? If a joint is switched off beyond ±180°, does it read the right turn when it comes back? | whether J1, J4 and J6 may turn further than ±170° | |
| 12 | Does STO cut the motor drive in hardware, or through the firmware? Is it certified? | how much the emergency stop may rely on it | |
| 13 | The manual recommends class 12.9, 2 N·m for M3 and 1.2 for M2.5. Are the threads steel or aluminium, ring and output side, and does that torque hold for both? | every screw into a joint | |
| 14 | With the power off or a fault, how is the brake released so that the joint can be turned by hand (a trapped hand)? | the rescue procedure, before the first run | |
| 15 | Peak current at 48 V of the RHU14L, PHU17 and PHU20 (the manual gives the RHU14L 0.5 A rated) | the wrist's fuse and wire, the supply | |
| 16 | Does the PHU's bore tube turn with the output? May the M2 threads on the PHU20's rear, on Ø25 and Ø81, hold a wire clamp or a slip ring's holder? | what turns the slip ring's inner half; where wires are held | |
| 17 | The sheet allows 2826 N sideways on the PHU20's output bearing. How much may a single knock against a hard stop reach? | whether the base's and shoulder's stops have room to spare | |
| 18 | The manual (§3.3.2) gives the register on the part screwed to an output two jobs: centring it, and passing the load moment to the output bearing. It asks for roundness and flatness of 0.01 mm (PHU) or 0.03 mm (RHU14L), and 3/5 of the register's depth. May a PHU20 or PHU17 output be mounted on a flat face alone, with no register, centred by a plug while the screws are tightened? Do the rated and peak tilting moments still hold then, and how flat must the face be? On the RHU14L, may the part sit on the Ø32 boss's face and the two Ø2 pins, with no recess round the boss? | whether the upper arm, the forearm, the wrist brackets and the tool flange can stay as drawn, or need a rim, a skimmed face or flatter plate ([`docs/012`](../docs/012-dfm-review.md) §4) | |
| 19 | What does each joint type draw at 48 V when enabled, standing still and holding nothing, and how much of that keeps the brake open? | how warm the arm gets ([`docs/017`](../docs/017-heat.md)): both figures are assumed there | |
| 20 | On what mounting is the sheets' 60 K housing temperature rise measured: size of the plate, temperature of the air? | whether the joints may be used up to their ratings on our brackets | |

## Owner's choices before sending

- **The turret's two joints** (PHU20H-90-101 without brake, PHU17H-80-101 with brake): the
  second is the same part as line 2; the first differs from line 1 only in its brake. Add them as
  lines of their own to ship everything together.
- Technical question 1 matters most for the wrist: the shared folder carries a separate firmware
  for RHU14–25 (V0.0.0.67D, 2026-12-07) from the PHU11–40 one (V0.0.0.66), so full closed loop on
  the PHU does not prove it on the RHU14L.
- **Questions 1 and 4 are conditions of the order, not just questions.** With the position loop on the
  motor's encoder, as the joints ship, the printing nozzle is off by 0.14 mm as a rule and the layer
  height wanders by more than half a layer; with the loop on the output encoder it is 0.09 mm, and then
  as true as that encoder ([`docs/014`](../docs/014-printing-loads-and-accuracy.md) §3). A "no" on 1 for
  the RHU14L, or an encoder error of tens of arc seconds, is a reason not to order yet. One that goes
  only once or twice round with the turn is less bad: measuring the arm takes it out
  ([`docs/020`](../docs/020-measuring-the-arm.md) §4). So a curve over the turn says more than one figure.
