// Does the shoulder stand where its joint says? The motion sensors of the boards on its two links feel which way is down, and the angle between the two is the
// joint's. A joint with a wrong zero cannot know it by itself, and with one the torque limits would come too late: docs/developments_plans/ADR-005-shoulder_stop.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "said.h"

void gravity_start(void);
void gravity_felt(int board, const int16_t push[3]);    // each value a board sends
void gravity_cycle(void);                               // every cycle once the joints say where they stand
zero_t gravity_says(void);
bool gravity_waits(void);                               // not known yet, and it may still come
bool gravity_slipped(int *degrees);                     // it agreed before and does not any more: how far they are apart
