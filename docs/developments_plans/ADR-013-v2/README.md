# ADR-013: what v2 is

**Status:** open. v1 was cut at commit bae1334 on 2026-12-28. On 2026-12-29 the owner said what goes into v2. This page holds their words, what follows from them, the order of work and what closes it. Nothing of v2 is drawn before its first piece, the wiring, is agreed.

**What closes it:** the film the owner asked for, in which the arm as v2 draws it takes its first zero and fetches the touch probe the new way; on that commit `python behind.py` names nothing and the whole check passes. That commit is v2's cut.

## The owner's words (2026-12-29)

1. **The metal:** "in v2 the metal is generally stable, it may subject to change if PHU-25 is decided, I'm still querying the availability. PHU-20 is still the priority." And: "any change require the change of metal, then so be it."
2. **The tool's power:** "I'm still learning towards letting the DCDC to go, and power to be supplied by DCDC converter or external PSU to the tool alone. Secondary changes, including the cable, shall be redone."
3. **The hot tool fed along its tube, sized for the Rapido:** "Yes, I will accept this. You may need to design the toolhead accordingly".
4. **The zeros and the probe:** "Yes, and I still want you to consider a robust solution to get the probe without crash." And: "I want a film that will include your proposal to grab the touch probe, as well as your initial zero after the v2 changes are done."
5. **The cameras:** "Cameras shall be adjusted accordingly based on the films you have made so far, and some camera position is bad proven by the firm already, I want the camera to be placed suitable for training like https://thinkworld-project.github.io/. The mast can also be placed behind the arm, for the future learnings. Other cameras shall be positions appropriately. This shall be done after the new skin (with DCDC removal) is redone."
6. **What v2 is for:** "Yes I'm aware the v2 will not reduce the wire. I intended to add the repairability, and modularity. The T board shall also consider the position of each connector, or screw terminals. Those connectors and terminals shall be designed accessible. Also with the removal of the DCDC, the thermal solution can be reconsidered."
7. **The safety line, and the order:** "Yes I think we should reduce the overengineered safety lines. Perhaps do the new electrical wiring first before planning the rest of the v2 changes?"

**Later the same day:**

8. **The printheads:** "For the hotend, prioritize on the smart orbiter v3.5 as direct extruder example, and rapido for the bowden setup. And your tool should support both."
9. **The lights:** "I'm ok with your proposal for the LED." That is one stiff board a side, with the skin that is drawn again.
10. **An easier zero:** "based on your previous zeroing research, I'd prefer a easier zero process in case the motor moves while powering down. Perhaps IMU based absolute reference to the gravity? Or hall effect sensor or even mechanical switch?"

**On 10, from ADR-012's record:** by EYOU's papers each joint has an absolute sensor on its output and needs no battery, so a link moved while the power is off is known again at the next start, and the arm already notices a joint that woke elsewhere than it stood; a bench has to bear that out. What no sensor in a joint sees is a link that slipped on its screws, up to 0.9°, and a zero taken without its pin. Gravity by the boards' motion sensors is in v2 as a check: about 1° against a remembered reading, at shoulder and elbow only, never at J1; that is too coarse to set a zero, which wants 0.2°. A hall or optical mark at each joint is exact once swept, and across the joint it would see a slipped link too, at the cost of six sensors, an input on each board and four more wires through the wrist. A switch or a stop is good to about 1°. The master coordinator's recommendation, put to the owner: no sensors at the joints; the fixed touch post of ADR-012's scheme C comes into v2, so that the arm finds its own zeros by touch and the pins are for the day after a repair.

## What follows from them

- **The wiring comes first, and the rest is planned from it.** The wiring says which boards there are and where their plugs sit, and that says what the metal and the skin have to leave room for. It is the owner's earlier rule, wiring before shape. The pass over the metal that v1 left open waits for it, so that each part changes once.
- **The safety line leaves the arm in the design,** as option 5 of [ADR-011](../ADR-011-fewer_wires/README.md): no line through a joint, and a second stop contactor in the power box, both tried at every reset. ADR-011 had waited for a joint on a bench; nothing is on a bench, so the design goes on with it and the wiring plan says what is redone if a joint will not run that way.
- **The T boards are opened too:** every plug and screw terminal is placed where it is reached.
- **The skin is drawn again,** as the converter leaves the forearm and the heat is reckoned anew. With a new skin the lights can become one stiff board a side, as ADR-011 recommends for the day the skin is next drawn.
- **The cameras follow the skin.** The places that the films showed to be bad change, and the mast may stand behind the arm.
- **The shoulder's motor stays the PHU20.** Nothing is drawn for a PHU25; if the owner decides for it, shoulder bracket and upper arm are drawn again.
- **v2 does not make the wires fewer by itself.** Its aim is repair and modules: what may fail comes off without opening the arm.

## The order of work

1. **The wiring, as a proposal with its options and criteria, before anything is drawn.** Electronics leads; mechanical gives the bores, the room and the heat; making and assembly gives reach and repair; software gives the stop and what the programs take over. The criteria: a repair without opening a link; modules that come off; every plug and terminal reached with fingers or a named tool, with the covers named that have to come off; what is lost when one part fails; heat. The owner reads it before step 2.
2. **The plan for the rest, from the wiring:** the metal (v1's open finds and what the wiring asks), the boards, the tools (the gripper's own converter; the hot tool for both printheads with its tube and wires), the skin, then the cameras, the programs, the zeros' check and the probe's fetch, and once at the end the pages, the manual, the making pages, the shop drawings and the model in Fusion.
3. **The film.**

## The cameras' reference

The project page the owner named shows no camera places, counts or settings. Its paper (arXiv 2610.37666) is to be read for the set-up when the cameras are planned.

## Not in v2

A slip ring, a new look, anything for trained models, software polish and security, a filament sensor, a load cell, a spare small joint. The list with its sources is in [`research/v2-candidates.md`](research/v2-candidates.md), written before the owner's answer; where it differs from this page, this page holds.

## Papers

- [`research/v2-candidates.md`](research/v2-candidates.md): every candidate from the record, with its source, by an independent researcher.
- [`research/coordinators-inputs.md`](research/coordinators-inputs.md): what software, making and electronics named from their areas.
- [`research/mechanical-on-tool-power.md`](research/mechanical-on-tool-power.md): mechanical's word on the tool's power, with electronics' corrections.
