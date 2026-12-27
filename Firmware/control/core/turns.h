// A joint knows where its output stands within one turn. Which turn it says when it wakes is in none of EYOU's papers: -20 degrees may be 340. No joint travels a whole turn, so only one of them
// lies in its travel. The control board and the watch each choose it for themselves, and only when a joint has just woken: from then on it counts on, and one that leaves its travel shows.
#pragma once
#include <stdint.h>

#include "described.h"

static inline int32_t turns_outside(int64_t angle, int32_t low, int32_t high) {
    return (int32_t) (angle < low ? low - angle : angle > high ? angle - high : 0);
}

// What has to be added to all that this joint says of its angle, and taken off all that it is told. Out of its travel either way, it is the nearer one: it stays past its travel
static inline int32_t turns_to_travel(int32_t says, int32_t low, int32_t high) {
    int32_t best = 0;
    for (int32_t turns = -2 * PULSES; turns <= 2 * PULSES; turns += PULSES) {
        if (turns_outside((int64_t) says + turns, low, high) < turns_outside((int64_t) says + best, low, high)) {
            best = turns;
        }
    }
    return best;
}
