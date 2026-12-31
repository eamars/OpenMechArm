# A cheap touch probe for the arm, from Taobao (looked up 2026-12-29)

- **Asked:** Which cheap touch probe from Taobao would do for the arm?
- **Came out:** Makino's MT25-2-PLus with two wires, some ¥690: closed at rest, 4 mm of give downwards. Its foot on the tool has to change, and the stylus may be 12 mm long at most. Which probe it will be stays open ([ADR-013](../README.md)).
- **When:** 2026-12-29
- **Subject:** Tools and their lock

By a researcher who took no part in the design, for the owner's wish in ADR-013, item 12. The master coordinator's own check of the first pick is at the end.

## Verdict

**Take:** Makino (牧野精控) **MT25-2-PLus, the two-wire one, about ¥690**: closed at rest, two wires, gives 4 mm downwards. It has no thin shank (Ø20 with an M22 thread) and needs a shorter stylus, so the probe's foot changes.
**Second:** the **V6 anti-roll probe, NPN-NC, about ¥308**: 6 mm shank, but it gives only 2 mm downwards and needs two wires soldered past its LED board.
**Before trusting the MT25-2:** ask that the 2-line version is a bare closed contact with no supply; measure with a meter that neither wire reaches the body.

No probe found meets all six needs as sold.

## The probes

| Listed as | Maker, model | Shop and link | RMB | 1 closed at rest, no supply | 2 two wires, off the body | 3 X, Y, Z | 4 Z give ≥ 3 mm | 5 round shank ≤ 12 | 6 length ≤ 90 | Repeatability claimed | Weight | Stylus thread |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 数控机床有线测头MT25-2-PLus | 牧野精控 MT25-2-PLus (2线) | 牧野精控 [item](https://item.taobao.com/item.htm?id=600638096549); also [this](https://item.taobao.com/item.htm?id=966746893086) from 牧野机床附件深圳 | 690 | **yes** (常闭, two wires only) | two wires: yes. Off body: **not said**, measure | yes (±X ±Y +Z) | **yes, 4 mm** (XY ±12.5°) | **no**: Ø20, thread M22×1.0; body Ø26 | **no as sold**: 71 + stylus 50. Yes with a stylus of 19 or less | 0.002 mm at 30–120 mm/min | not said | M4 |
| 新款V6防滚3D Touch Probe寻边器 (NPN-NC) | DIY个蛋 (DIY0), Model 6 / TP06 | DIY个蛋在线商店 [item](https://item.taobao.com/item.htm?id=607785943632); also 深圳市至成机电 [item](https://item.taobao.com/item.htm?id=689855879304) (¥350) | 308 | **no as sold** (5–24 V board). Probably yes after rewiring | **no as sold** (three wires). Off body: not said | yes (±X ±Y +Z) | **no, 2 mm** (XY ±4 mm) | yes, Ø6 | not said | < 0.01 mm at 50–200 mm/min | 40 g, 80 g with 2 m cable | not said |
| 牧野数控机床有线测头MT27-1mini | 牧野精控 MT27-1mini | 牧野精控2 [item](https://item.taobao.com/item.htm?id=1021696080040) | 650 | **not said** (常开常闭一体, rated DC 24 V, sold as 5-wire) | **not said** | yes (360°) | **not said** (15° only) | **no**: thread M27×1.0, body Ø27, no shank | body 42 + stylus 50 = 92; yes with a shorter stylus | 0.001 mm at 30–120 mm/min | not said | M4 |
| 3D触发式手动寻边器 CF-38 | CF-38 (shop's brand 至成) | 深圳市至成机电 [item](https://item.taobao.com/item.htm?id=703024289194) | 90 | **not said** (CR1632 cell and lamp; no cable) | **no**: no wires come out | yes (±X ±Y +Z) | **no, 2.5 mm** (XY ±20°) | yes, Ø8 × 23 | **no**: 23 + 40 + 35 = 98; yes with a shorter stylus or less shank | listed as "≥0.005" (sign surely wrong) | 116 g with stylus | M4 |

The "¥20 起" and "¥55 起" shown in search results are the price of a spare stylus or another option, not of the probe. Resellers list the MT25 family from about ¥84 to ¥1158; I did not open those.

## Where each figure comes from, and what is unconfirmed

**MT25-2-PLus**
- Spec table picture: repeatability, ±X ±Y +Z, XY ±12.5° and Z 4 mm, trigger force 1 N, contact rating DC 5–24 V and ≤ 20 mA, stainless body, IP68, 5 m cable, stylus can be removed. The table is headed MT25-PLus, the family.
- Wiring picture on the MT25-2 page: the "2线款" is drawn **常闭**, orange = NC signal in, brown = NC signal out, "only one pair of signal wires". No supply and no shield wire is listed for it.
- Dimension drawing (mm, ±0.5): body Ø26 × 38; above it a Ø20 section with M22×1.0 thread; cable stub Ø13 on top; 71 from the top of the stub to the body's lower face; stylus 50, rod Ø1.5, ball Ø2.
- Price: option picker of the first link.
- **Not confirmed:**
  - Force downwards (only one figure, 1 N).
  - Weight.
  - Whether either wire or the contacts touch the stainless body.
  - Whether the 2-line version has any electronics inside. Its 5-wire sister has a supply (red 24 V, white 0 V).
  - Whether nuts for the M22 thread come with it.
- **What changes in the arm:** the foot must grip Ø20 or take the M22 thread; the cable leaves upwards, into the tool plate's side; an M4 stylus of about 10–19 mm is needed to stay within 90; repeatability is claimed at 0.5–2 mm/s, so touch slowly.

**V6 / Model 6**
- Spec table picture on the 至成 page (model "V6版本 / TP06"): directions, repeatability, XY ±4 and Z 2 mm, 5–24 V, 2 m cable, weight, more than 3 million triggers.
- Exploded drawing on the DIY个蛋 page: 6 mm handle; a main circuit board; a separate "Beads PCB"; three gold-plated needles on beads with a spring. So the contact is the classic mechanical one behind an LED board.
- Wiring picture: red VCC 5–24 V, yellow output, black ground.
- **The rewiring is my inference, not on any page:** solder two wires to the bead board's chain, ahead of the main board, and leave the main board unused. Open it and check with a meter before relying on it.
- **On need 4:** the arm's design says it runs on 1.3 mm after a touch at 10 mm/s. 2 mm covers that with 0.7 mm to spare, less than the 3 mm the design asks for.
- **Not confirmed:** body diameter and lengths (a search result title says "40mm" for V5/V6, not opened), side exit of the cable, trigger force, stylus thread.

**MT27-1mini**
- Spec table and drawing pictures on its page: Ø27, length 42 without stylus, stylus 50, M27×1.0, cable out of the top, 1 N, about 10 million triggers, IP68.
- **Not confirmed:** whether its closed contact works without a supply; downward give. Worth asking in the same message as the MT25-2, because it is 29 mm shorter.

**CF-38**
- Drawing and parameter pictures on its page. It is a hand tool with its own lamp. Making it an arm probe means opening it, finding the contact and bringing two wires out. Nothing on the page shows the inside.

## Questions for the seller (牧野精控), ready to paste

1. MT25-2-PLus(2线)是不是纯机械常闭触点,不需要供电?内部有没有电路板?
2. 两根信号线和不锈钢外壳是否绝缘?
3. 3.3 V、几毫安的电流能不能可靠导通?
4. 整机重量多少?Z方向触发力多大?
5. 有没有10–15 mm长的M4测针?M22螺母是否附带?
6. MT27-1mini有没有2线常闭款?Z方向超程多少?

## Search words that worked

- `3D测头 常闭`
- `有线测头 常闭 超程 加工中心 3D寻边器` (this one found the Makino)
- `牧野精控 有线测头`
- `触发测头 两线 常闭 三维`

Poor: `硬线测头`, `奇度测头 有线` and `国产硬线测头 LP2` gave mostly dial-gauge styli. `TP20测头` gave Renishaw parts with placeholder prices.

## What I did not open, and how I looked

- Search and item pages were read and options clicked to see prices; nothing was put into a cart and no seller was contacted.
- No login wall, slide check or CAPTCHA appeared. One Taobao search failed once with a network error.
- hlt-cnc.com did not answer (timeout).
- 1688, AliExpress and JD item pages were not opened.
- Pioneer DLP25 was not looked up on Taobao; Qidu gave no probe in one search.
- Downloads: none (the `probe-dl` folder was not made).

## The master coordinator's check of the first pick (2026-12-29)

Read on the listing's own pictures and its option picker, not taken from the report:

- **The option "MT25-2-PLus(2线)" costs ¥690,** in stock, sent from Shenzhen.
- **Its row in the wiring picture is headed 常闭,** closed at rest, with two wires only: orange "NC signal in", brown "NC signal out", and the note that there is only this one pair, "one in, one out". No supply wire. The picture shows the same chip symbol in every row, so it does not prove that nothing is inside: the seller is asked.
- **The table, for the family:** repeats to 0.002 mm at 30 to 120 mm/min; feels ±X, ±Y and +Z; gives way 4 mm downwards and 12.5° sideways; 1 N; contact for 5 to 24 V and 20 mA at most; stainless; IP68; 5 m of cable; the stylus comes off.
- **The drawing (±0.5 mm):** a body Ø26 x 38; behind it a neck Ø20 x 28 with a thread M22 x 1.0 and a ring of 5 mm; behind that a stub Ø13 where the cable leaves along the axis; 71 from the stub's shoulder to the body's front. Stylus 50 with a rod of Ø1.5, a ball of Ø2 and a thread M4.

**How the length counts for the arm.** The master coordinator first reckoned that a stylus of about 30 mm keeps the tip where it is drawn, taking the neck to sit in the foot as a shank does. That was wrong. Mechanical tried it on the drawn arm ([its note](mechanical-room-and-heat.md)): behind the probe's 71 mm stands the pad board, and the cable has to turn there, so the foot is about 40 mm high and the stylus may be 12 mm at most. With 30 the tip would stand below the bench's top. The holder can rise by 5 mm under today's camera yoke, not more, as the tool's shoulder screws then touch the yoke; that allows a stylus of 17 mm. The maker's MT27-1mini is 29 mm shorter, so a stylus of 40 mm would fit; its page does not say whether it comes closed at rest on two wires, which is the question to its seller.

**What changes in the arm if it is this one:** the foot's bore, Ø20 or the thread in place of Ø7.3; the cable leaves backwards along the axis, towards the tool plate, so it needs a way through or a foot that stands off; the ball is Ø2 where Ø4 is drawn, which is the better one here: it goes into the base plate's reference holes of Ø4. The foot is the one drawing of v1 that waited for the probe.

**Still to hear or to measure:** that the two-wire kind is a bare contact; that neither wire reaches the body; that it switches at what the arm's input gives it; its weight.
