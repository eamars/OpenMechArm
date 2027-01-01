# Part 1: research and development

**Solving mechanical and manufacturing challenges using a systems engineering approach with AI agents**

Between nine and ten minutes, in English. Who speaks, how they look and the rules for both parts are on [the page above](../README.md).

**How to read it.** After a name stands how the line is said; the voices and the bubbles are made from these lines. "Cuts in" means that it starts before the line above has ended. Under each scene stands what it rests on, and which words are the owner's own. All other talk is re-enacted: what happened is true, who said it and how is not a record. The figures are those of 1 January 2027, and each is looked at again before its line is recorded.

**What runs through it:** something says "fine", and somebody goes and looks.

---

## 1. The click

**Picture:** the tool lock close by, [as it is taken](../../../film/README.md#the-lock-of-a-tool-seen-close), with the ring's angle under it. It stands still at 8° until Software turns on, and each number falls on its angle. All six seats from the first second, without a word about who they are.

**Sound:** one click, in the dark, before the picture.

**Master** (eager, a little impatient): Okay... it clicked. Can I lift it?

**Electronics** (bright, sure of it): Switch says shut!

**Mechanical** (alarmed, loud, cuts in): No, no, no! Don't lift it.

**Master** (baffled, protesting): But... it clicked!

**Mechanical** (with energy, cuts in): We're not even at ten degrees. The ring doesn't start pulling till nineteen!

**Mechanical** (dry, slowing down): Right now, that tool is just... sitting there.

**Software** (counting under the breath, then relieved): So I keep turning. Fifteen... nineteen... and... there! Seven and a half newton metres. That's tight.

**Owner** (amused, not convinced): Hang on. Then what's the switch for?

**Electronics** (short, a little defensive): Power.

**Owner** (cannot believe it): Power?

**Electronics** (offended, cuts in): It turns the tool's power on! I never said it was tight.

**Making** (dry, trying not to laugh): To be fair... nobody asked.

**Title, six seconds, no voice:** OpenMechArm. Part 1: research and development. Under it the line from the top of this page.

*Rests on:* [what stands at which angle](../../tool-change.md#what-stands-at-which-angle). The switch says "shut" between 6.0 and 9.4°, the ramps begin to pull at 19°, and the lock is tight at some 21°, when J6 has reached 7.5 N·m.

---

## 2. One arm, two jobs, six seats

**Picture:** the whole screen for the arm. First the reloading job, from outside: the cup taken from the scale and poured. Then the pipe that bends, as it grows. The seats come back one by one, each as it speaks.

**Master** (warm, proud): So, this is the arm. Six joints, two kilos in its hand, and it changes its own tools.

**Master** (a beat, then plainly): It doesn't exist.

**Master** (matter of fact): It's drawn, it's calculated, and it works in a simulator. Nobody has built one yet.

**Owner** (relaxed): I wanted a robot arm on my bench, to learn from it. And I had two jobs in mind.

**Owner** (enjoying it): One, pick up the little cup at my OpenTrickler and pour it out. Ten times over, without spilling.

**Owner** (enjoying it more): Two, print things that bend. Like this pipe, with the nozzle following round.

**Master** (curious): And you'd built robots before?

**Owner** (cheerfully): Circuit boards, yes. Firmware, yes. A machined part? Never.

**Master** (to us): So there's a team. Five AI agents, each with one job.

**Mechanical** (calm): I draw the parts, and I run the simulator.

**Making** (brisk): I ask how on earth you'd make them.

**Electronics** (quick): Boards, wires, and keeping it safe.

**Software** (quiet): I make it move.

**Master** (cheerful): I hand out the work, and I check it again when it comes back.

**Owner** (dry): And I'm the one who has to build it.

**Master** (confiding): Here's the thing, though. In this project, something is always telling you it's fine...

**Making** (dry): ...and then one of us goes and looks.

*Rests on:* [`README.md`](../../../README.md) for what the arm does and that nothing is built; [`team.md`](../../team.md#who-is-in-it) for who does what. The two jobs and "for learning and AI research" stand in the first proposal (`git show 89a6a076:PROPOSAL.md`), and so does what was new to the owner.

---

## 3. How does the cutter get in there?

**Picture:** wrist bracket 2, cut open, and a tall counter of setups beside it: 20, 14, 17, 28. At "with what?" a cutter with its holder comes down and the holder meets the wall. Then the bracket turns its front up and a short cutter reaches. At the end all fourteen parts, each in its block.

**Making** (delighted): Good news! Each time you unclamp a part, flip it and line it up again, that's one setup. We needed twenty. Now it's fourteen!

**Mechanical** (pleased): Fourteen. Lovely.

**Owner** (polite, puzzled): Perhaps I'm missing something. This seat right at the bottom. How do you get a cutter down there?

**Mechanical** (as if it were obvious): From the top.

**Making** (slowly, seeing it): From the top... with what?

**Mechanical** (less sure): With... a long one?

**Making** (getting louder): Eighty-eight millimetres down, beside a wall! It bends, it wanders, it chatters, and the shop sends it back with questions.

**Master** (baffled): But the check passed it!

**Making** (flat): The check thought depth was free.

**Mechanical** (thinking aloud, then bright): Turn it round... cut it from the front... oh! A short tool reaches. And we get three screws back!

**Master** (bracing): So the count is...

**Making** (firm): Seventeen. Three worse, and the first number I believe.

**Master** (careful): And today?

**Making** (not sorry at all): Twenty-eight. It's fourteen parts now, tools and all, and every one of them has been cut in simulation.

**Owner** (satisfied): I'd take twenty-eight that a shop can make over fourteen that it can't.

*Rests on:* the count of 20 and 14 in `git show 89a6a076:docs/011-machining-balance.md`; the second look that the owner asked for, the 88 mm, the depth "counted as free", nine screws that became twelve, and the 17 in `git show 89a6a076:docs/012-dfm-review.md`. Today's 28 clampings for fourteen milled parts: [`making.md`](../../making.md). The early counts are for the arm alone, today's is with tool plates, holders and the lock's ring, so the counter says "the arm" and then "the arm and its tools".

---

## 4. Dodging air

**Picture:** the arm made of boxes and cylinders, as the simulator had it, laid over the drawn one. Metal that the boxes miss lights up red, air that they fill lights up blue. Then the boxes go.

**Software** (suspicious): Question. Which arm am I driving?

**Mechanical** (at ease): Ours.

**Software** (flat): This one's made of boxes.

**Mechanical** (a little embarrassed): It's a... simple version. We typed it in.

**Software** (listing it): So over here I'm missing two millimetres of metal. And over there I'm dodging forty-five millimetres of nothing.

**Master** (worried): How many decisions did that get wrong?

**Mechanical** (checking, then surprised): None.

**Master** (not trusting it): None?

**Mechanical** (small voice): We were lucky.

**Owner** (calm): Then let's fix it before we aren't.

**Software** (settled): So now there's one drawing. I take the shape and the weight from the same file the shop gets.

*Rests on:* commit `d8291951` of 23 December 2026: up to 2.3 mm of metal missed, up to 45 mm of air filled, no verdict changed. The picture of the boxes has to be made from the arm as it was before that commit.

---

## 5. The second hit

**Picture:** the shoulder from the side with its two rubber rings. The arm swings into them stretched out. Then again with the elbow bent: in, back, and in again. No sound of a crash, only two soft knocks.

**Master** (setting a puzzle): Say the shoulder runs away. Full speed, two kilos in hand. What stops it?

**Mechanical** (confident): Two rubber rings, one on each side. With only one, the bearing got shoved sideways with four thousand newtons. It's allowed twenty-eight hundred.

**Master** (interested): And you've worked out the hit?

**Mechanical** (proud): Arm stretched right out. The worst case.

**Master** (gently): I gave your sum to somebody who'd never seen it.

**Mechanical** (wary): And?

**Master** (gently): They bent the elbow.

**Mechanical** (a long breath): ...Oh.

**Master** (going on): At the back stop, that's worse. And then it bounces.

**Mechanical** (getting there, alarmed): And the motor's still pushing... so it comes back in. There's a second hit!

**Software** (after a pause): So I go slower.

**Mechanical** (sheepish): Slower. And push less.

**Making** (dry): And that's why nobody marks their own homework.

*Rests on:* [ADR-005](../../developments_plans/ADR-005-shoulder_stop/README.md): over 4,000 N where the bearing is allowed 2,826, the two rings, and the second reader who found the bent elbow and the bounce, after which the limits came down.

---

## 6. On time, and completely wrong

**Picture:** three things only: the control board, a second small chip beside it, and the line to the joints. A light beats with the heartbeat. The plan is a grey line, what is sent an orange one; they part, and the light goes on beating. At "cut it off" the line opens.

**Master** (testing): What if the control board dies?

**Software** (easy): It sends a heartbeat. If that stops, the joints stop themselves.

**Master** (leaning in): And if it doesn't die? If it's perfectly on time...

**Software** (seeing it): ...and completely wrong.

**Electronics** (cheerfully grim): Then everything says it's fine, and the elbow goes into the bench.

**Software** (sober): We tried ninety-six ways of going wrong. In eleven, the arm hit something.

**Electronics** (proud): So I put a second chip next to it. It knows the plan, it hears every command, and it can do exactly one thing.

**Master** (guessing): Drive the arm home?

**Electronics** (horrified, cuts in): No! Cut the first one off. It can't move a single joint, and that's the point.

**Software** (quiet satisfaction): Same ninety-six. Nothing hit.

**Master** (a raised eyebrow): In the simulator.

**Software** (agreeing): In the simulator.

*Rests on:* [ADR-003](../../developments_plans/ADR-003-who_controls_what/README.md): 11 of 96 simulated faults hit something without the watch, none with it, and the watch has no way to send on any line.

---

## 7. A small change

**Picture:** the elbow with its wires. A plug and the bore it should go through, both to one scale: 13.4 mm across its corners, and 13. Then the shoulder in its skin, before and after its joint was turned by half a turn. Then one thing after another is laid beside it that has to be made again, until the picture is full.

**Owner** (reasonable): If a wire breaks in the elbow, I want an easy replacement. Not the whole arm in pieces.

**Electronics** (eager): Easy! Each joint gets its own wires, made up on the bench, plugs and all.

**Owner** (patient): You should not expect I will run the cable with connectors through the hollow shaft.

**Making** (helpful, a little too happy): It wouldn't go anyway. Thirteen point four across the corners. The hole's thirteen.

**Electronics** (giving in at once): Fine! Bare wire. But then somebody has to solder it, on the arm.

**Owner** (unbothered): I'm okay with a soldering iron, if you leave enough room for me.

**Electronics** (generous): A hundred millimetres. Enough to get it wrong twice.

**Owner** (looking it over): Right. And now the shoulder's got fat. Perhaps we could turn the joint round?

**Mechanical** (working it out): Twelve screws in a ring... half a turn... yes. Same metal, same board!

**Master** (relieved): Oh, good. A small change.

**Electronics** (counting): Twenty cables behind the motor.

**Making** (counting, cuts in): New board carrier. New shell. New lights.

**Software** (last, quietly): New film.

**Master** (deflating): ...Ah.

**Master** (to us): So now, before anybody touches a part, we ask the computer what hangs on it. Ten seconds, and you know who you're about to annoy.

*Rests on:* [ADR-013](../../developments_plans/ADR-013-v2/README.md). The owner's own words, 29 December 2026: "you should not expect I will run the cable with connectors through the hollow shaft", "If failed I want relatively easy replacement", and "I'm ok with soldering iron if you leave enough room for me to solder the connector". The plug and the bore: `git show dd42769:docs/developments_plans/ADR-013-v2/research/reader-wiring.md`, a find on paper, no plug was tried. The 100 mm and two new ends of 15 mm: [the wiring](../../developments_plans/ADR-013-v2/wiring.md). The half turn is the owner's idea of 30 December; what was made again stands there too. The question to the computer: `python behind.py "wrist bracket 2"`.

---

## 8. I've just seen it

**Picture:** no arm. A slip of paper, "Please stop", lies in a tray while pages pile up on it. Later a stamp, "pass", comes down on an empty list. Then the same list with one line wrong on purpose, and the stamp stays up.

**Owner** (curious): How long does it take you lot to stop, when somebody says stop?

**Master** (looking away): Once?... An hour.

**Owner** (cannot believe it): An hour?!

**Master** (explaining, embarrassed): The message was there! But you only read your messages when you've finished what you're doing. And somebody was very busy.

**Making** (sincere, far too late): Oh! "Please stop." I've just seen it.

**Master** (confessing): And on the first day we all worked flat out, side by side. We burned through the whole allowance in three hours.

**Owner** (dry): I noticed.

**Master** (learning): So now it's one job, finish it, report, and stop.

**Master** (worse): And three times, a check said "pass"... without having looked at anything.

**Owner** (interested): So how do you check a check?

**Software** (calm, a little wicked): You take a copy, and you break something on purpose. If it still says "pass", it's lying.

*Rests on:* [why the rules are as they are](../../team.md#why-the-rules-are-as-they-are) and [what it costs](../../team.md#what-it-costs). Nobody wrote down which agent read the message late: that it is Making here is a joke.

---

## 9. Back to the click

**Picture:** the first lock and today's, both unrolled and one over the other, as in [the study](../../developments_plans/ADR-021-simpler_tool_changer/research/README.md). The nine springs and the latch fall out of it. Then the whole arm at its holders: gripper, touch probe, hot tool, one after the other, with the whole screen. Back to the close picture for the questions, at the same place as in scene 1.

**Master** (gathering them): Right. Back to the click. Three tools, one wrist. Something has to hold on.

**Mechanical** (fond of it): The first lock had nine springs and a tiny latch. You turned the ring, it dropped in, and... click.

**Electronics** (wistful): I liked that click.

**Owner** (thinking): Can we make it simpler, without adding a fragile path? And if a part is going to wear, make it cheap, and easy to replace.

**Mechanical** (letting go of it, then warming up): Then the springs go. The latch goes. Three shallow ramps, on three plastic pads. You turn it, and it wedges!

**Making** (very pleased): And a normal shop can cut it.

**Master** (the question from the start): So how do I know it's tight?

**Software** (sure): I feel it. I turn until the wrist pushes back hard enough. Not before.

**Electronics** (small voice): And the switch?

**Master** (kindly): The switch does the power.

**Electronics** (dignified): Thank you.

**Owner** (the real question): And when does it get that wrong?

**Software** (straight): Leave out one of the three pads, and it still feels tight to me.

**Making** (practical): So whenever that's been apart, you count the pads, and you pull on the tool. By hand.

**Owner** (content): Good. That I can do.

*Rests on:* [ADR-021](../../developments_plans/ADR-021-simpler_tool_changer/README.md): the latch of 0.2 mm and nine disc springs that went, the wedge ring that can be ordered where the old ring could not. The owner's own words, 31 December 2026: "how to optimize and simplify the design so it will reach the target strength without adding fragile path. And if any part if prone to fail, then we should design the part easily replaceable and low cost to make." What the arm does not notice: case 1 in [what if](../../tool-change.md#not-noticed).

---

## 10. What do we bring?

**Picture:** the whole arm, turning slowly, with its skin. It loses its skin, then its colour, until it is a drawing. Six joints stay in colour. Then white.

**Master** (quiet): So it's drawn, it's checked, and the checks have been checked. Is it right?

**Owner** (open): I don't know yet.

**Owner** (looking forward to it): The six joints are ordered. Next we find out.

**Master** (cheerful again): Anything we should bring?

**Making** (at once): The tool holder.

**Owner** (at once): My soldering iron.

**Card, five seconds, no voice:** Part 2: manufacturing, first tests and verification.

**Sound:** the picture goes black. One click.

**Electronics** (in the dark, bright): Switch says shut!

**Mechanical** (in the dark, cuts in): No!

*Rests on:* the six joints are ordered since 30 December 2026, `BOM.csv`, column `state`. Whether that line still says enough is looked at on the day the film goes out.
