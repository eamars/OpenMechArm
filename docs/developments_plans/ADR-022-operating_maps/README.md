# ADR-022: operating maps: what the arm can do where, and for how long

- **Asked:** Can the arm know its own operating area, as a laboratory supply knows its own, and have its paths keep out of the bad parts of it?
- **Came out:** Yes: one question that can be asked of any moment of a path. What is quick to work out is worked out on the spot, what is slow or measured is looked up. The first slice is drawn, and it found a bad patch that nobody had seen.
- **When:** 2027-01-01
- **Subject:** Control and motion

**Status:** agreed with the owner in this shape (2027-01-02), and built with v6's software. So far there are the first slice and two trials, one for each thought the owner added: tables to make it faster, and the warmth told ahead by its trend. It asks nothing of the metal, the boards or what is recorded.

**What closes it:** the slicer and the planner ask the maps, a job's report says what they answered, and carrying 2 kg across the bench goes over the bad patch below by itself.

**What started it (owner, 2027-01-01):** "Rather than hard avoiding operating points, I'd consider a safety later in the software for which is planted in the slicer/tool path generation." A good laboratory supply has its ranges of voltage and current, its temperature, and a time for which it may run at a point. "Likewise, we can take the similar approach, having a N-dimensional space that determines the maximum load, operating time, failure probability etc for each point at each pose, like a lookup table or such, that when planning the path the safety layer should provide recommendation for the arm to avoid those operating points ahead of the time." And the same for "the accuracy map, torque map, avoidance map", for "both ahead of the time and in time prediction", for "both deterministic control, as well as the world model training".

## The first slice

![Four maps of the same places: how hard the motors work, how long the arm may hold still, how far the tool sinks, and what a gear gets if the power dies](maps.png)

2 kg in the gripper, which points straight down, at 1,167 places ([`maps.py`](maps.py), one minute). All of it is worked out from the drawn arm, nothing is measured.

- **Torque and time limit little there.** No motor works above its continuous rating. Nearer than some 43 cm the arm may hold still as long as it likes, at the far edge for about an hour.
- **It found what a few tries had missed.** If only the power dies, the brakes catch the arm in the air in 85 % of the places. In 6 % it lands too hard: **from 38 to 54 cm out and 4 to 10 cm above something hard, a gear gets up to 155 % of what it may get in a rare shock.** Higher up it is caught, lower down it has no speed yet. With the tool in line with the forearm it is up to 187 %, far out. The [DFMEA](../../dfmea.md) had tried a handful of poses and said 116.
- **Keeping out of it costs nothing:** carry the part 12 cm up and not 7.
- **Against two failures at once no path helps.** With the shoulder's brake dead as well, 84 % of the places that are 15 cm up or more are too high. There only a brake that is tried in time helps, and more rubber at the stops ([`todo.md`](../../todo.md)).

## One table for everything, or none?

| | A: one table | B: all worked out each time | C: one question, behind it whichever fits. **Taken** |
|---|---|---|---|
| Size | 17 billion poses, in steps of 5° for six joints, before load, speed and warmth | none | at most 4 million poses: turning J1 or J6 changes next to nothing, and load and speed need a few steps at most |
| One answer takes | 1 µs | 23 µs for the torque, 40 ms for a fall, 500 for a hard landing | 23 µs, or 1 out of a table |
| When the arm is redrawn | everything is made again | nothing to do | the tables are made again, in a night |
| Takes in what the real arm measures | yes | no | yes |

**A table is the faster way too, some 20 times for the torque** ([`table.py`](table.py)). In steps of 10° it takes 11 MB, and at the shoulder it is off by 0.25 N·m at the most, 0.5 % of its rating.

- **Before a job that counts.** A print tries the nozzle in 36 ways at each place: with 10,000 places that is 0.4 s and not 8.
- **While the arm moves it is not needed:** 0.2 s ahead are 100 poses.
- **For a fall it is the only way:** 1 µs in the place of 40 ms or more.

## What it answers

| | It says | It comes from |
|---|---|---|
| **Torque** | how much of its limit each motor needs, standing or moving | worked out |
| **Time** | how long the arm may go on | not the pose alone: how warm each motor is now, which the joints report, and the load that lies ahead (below) |
| **Accuracy** | how far off the tool will be | first the springs of gears and bearings, later what the touch probe measured on the real arm |
| **If something fails here** | how far the arm falls, and what that breaks | looked up |
| **Room** | how near the arm is to itself, to its limits, and to poses in which the wrist has to spin | [`trial.py`](../../../moves/trial.py) has a part of it |

## The warmth, told ahead

The owner: "Temperature is slow changing, so we may be able to predict the future temperature based on its trend." The trend is right as long as the load stays the same. When the load changes it is blind for some minutes, and just then it is asked. But the arm knows its path, so it knows the load that comes: a small heat model tells the warmth ahead from that, and what the joint reports sets the model right, as in a battery's gauge.

Tried in the simulator ([`warmth.py`](warmth.py)): an hour of light work, then 2 kg held stretched out. The model believes in a third more friction than the joint has. In truth the motor switches itself off after 28 minutes. What is said before:

| Asked | By the trend alone | By the model, set right by the warmth so far |
|---|---|---|
| as the arm stretches out | 165 minutes | 46 |
| 4 minutes later | 11 | 32 |
| 10 minutes later | 17 | 30 |
| 20 minutes later | 26 | 30 |

In the first minutes after a change the shorter answer counts, here the 12 minutes that the model says by itself.

## Where it is asked

1. **Before a job:** by the slicer and the planner. `choose()` in [`engine.py`](../../../moves/engine.py) already takes a cost for every posture, and picks the cheapest way; the maps become that cost. What no other posture helps is said in words, before the job starts: "40 s at 82 % of what the shoulder gives for good. 7 cm nearer it would be 70."
2. **Meanwhile:** the Jetson sends the path 0.2 s ahead, asks the same question of it, and slows down or says so. For the warmth 0.2 s are far too short: that is told for the rest of the job.
3. **Afterwards, for training:** every moment of a recording can be given its answers later, and better ones as the maps get better, as they follow from what is recorded anyway: angles, torques and warmth. So nothing is added to the recordings.

## What is left out, and why

- **How likely a failure is in each pose.** Nobody has that figure: EYOU publishes none, and the arm has not run yet. A number there would only look like knowledge. What follows if it fails just there, and how long the arm stays there, put the poses in order just as well. The likelihood joins them once the arm has counted what wears.
- **A safety function.** The maps advise. What keeps people safe is in the hardware ([`safety.md`](../../safety.md)), and the hard limits stay where they are, in the control board and in the trial.

## When

With the software in v6, just before the paths get better, as the engine will choose by it. First torque, time and the fall when the power dies; accuracy once the arm has measured itself; training in v9.
