// Do the shoulder and the elbow stand where their joints say? The motion sensors of the boards on its two links feel which way is down, and the angle between the two is the
// joint's. A joint with a wrong zero cannot know it by itself, and with one at the shoulder the torque limits would come too late: docs/developments_plans/ADR-005-shoulder_stop.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "said.h"

#define NOBODY (-1)                                     // no joint

void gravity_start(void);
void gravity_felt(int board, const int16_t push[3]);    // each value a board sends
void gravity_cycle(void);                               // every cycle once the joints say where they stand
zero_t gravity_says(int j);                             // ZERO_NOT_LOOKED_AT for the joints that it cannot tell, and for the elbow as long as nothing was felt
bool gravity_level(void);                               // the upper arm lies near level by gravity alone, whatever its joint says. Also while it moves
bool gravity_waits(void);                               // not known yet, and it may still come
int gravity_slipped(int *degrees);                      // which joint agreed before and does not any more, and how far they are apart. NOBODY: none
