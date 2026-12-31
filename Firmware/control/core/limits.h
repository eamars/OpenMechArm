// How hard each joint may push at this moment: a fixed rule by where it stands, from arm/arm.toml. Nobody can ask for more, but for what opens the tool's lock, and that
// is given for a while only; for less the computer can ask, as it does while the arm looks for its zeros. Each joint says itself which limits are in force. The shoulder counts as not known, and
// stays weak, until gravity has said the same as its joint (gravity.h). Only near level it may lift with a little more then, by gravity alone. docs/developments_plans/ADR-005-shoulder_stop says what they are for.
#pragma once
#include <stdbool.h>
#include <stdint.h>

void limits_start(void);
void limits_cycle(bool on);                 // every cycle once the joints say where they stand. on: the drives hold the arm
void limits_told(int j, int32_t *forth, int32_t *back);     // what joint j has to be told, mA
bool limits_in_force(void);                 // every joint has said the limits it was told
int limits_wrong(void);                     // the first joint that has not said them for too long, or -1
void limits_ask(int j, int32_t forth, int32_t back);        // no more than this from now on, in millionths of what its motor is rated for. 0: as the rule has it
typedef enum { LOCK_REST, LOCK_OPENS, LOCK_SHUTS, LOCK_WAYS } lock_t;
void limits_lock(lock_t way);               // what this needs of LOCK_JOINT, for LOCK_FOR_MS at most
bool limits_locked(void);                   // that joint has it, or has not said yet that it is gone
lock_t limits_lock_way(void);
