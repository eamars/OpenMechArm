// The watch's own look whether the shoulder stands where its joint says, by what the boards on its two links feel of gravity. The leader looks for itself
// (Firmware/control/core/gravity.h): neither takes the other's word.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "frame.h"

void down_start(void);
void down_frame(const frame_t *frame);                  // from our own boards' line
void down_round(uint64_t clock, int32_t angle);         // angle: where GRAVITY_JOINT says it is, pulses
bool down_agrees(void);                                 // when it last looked
bool down_level(void);                                  // the upper arm lies near level by gravity alone, also while it moves
bool down_doubts(void);                                 // the leader may doubt it: a little earlier than this one does
