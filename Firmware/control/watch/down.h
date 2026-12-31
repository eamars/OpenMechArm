// The watch's own look whether the shoulder stands where its joint says, by what the boards on its two links feel of gravity. One that does not has to be brought to its zero pin, and its turning
// limits say nothing on the way. The leader looks for itself (Firmware/control/core/gravity.h): neither takes the other's word.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "frame.h"

void down_start(void);
void down_frame(const frame_t *frame);                  // from our own boards' line
void down_round(uint64_t clock, const int32_t angles[]);        // angles: where the joints up to GRAVITY_JOINT say they are, pulses
bool down_doubts(void);                                 // when it last looked. A little earlier than the leader does
