#include "down.h"

#include <math.h>
#include <stdlib.h>
#include <string.h>

#include "described.h"
#include "own.h"

#define LOOKS_FOR (GRAVITY_OVER_MS * 1000u)         // us
#define STANDS_STILL (PULSES / 1800)                // 0.2 degrees

typedef struct {
    float felt[3], first;                           // the sum, and the part of it that comes ahead of the rest
    float one;                                      // what so many values of 1 g give
    bool waits;                                     // for the rest
} side_t;

static struct {
    side_t of[2];
    uint64_t since;
    int32_t angle;
    bool agrees, close;
} now;

void down_start(void) {
    memset(&now, 0, sizeof now);
}

void down_frame(const frame_t *frame) {
    for (int k = 0; k < 2; k++) {
        side_t *it = &now.of[k];
        if ((frame->id & 0x7F) != BOARD[LEANS[k].board].node) {
            continue;
        }
        if ((frame->id & 0x780) == MOTION_SAID && frame->size == sizeof(motion_said_t)) {
            motion_said_t said;
            memcpy(&said, frame->data, sizeof said);
            it->first = said.push_x;
            it->waits = true;
        } else if ((frame->id & 0x780) == MOTION_REST_SAID && frame->size == sizeof(motion_rest_said_t) && it->waits) {
            motion_rest_said_t said;
            memcpy(&said, frame->data, sizeof said);
            it->felt[0] += it->first;
            it->felt[1] += said.push_yz[0];
            it->felt[2] += said.push_yz[1];
            it->one += ONE_G;
            it->waits = false;
        }
    }
}

// The one below, turned by the angle that the joint says, has to lie on the one above. What is left between the two is a cosine: no angle is worked out
static void look(void) {
    float up[2], side[2], long_[2];
    for (int k = 0; k < 2; k++) {
        const side_t *it = &now.of[k];
        up[k] = side[k] = 0.0f;
        for (int i = 0; i < 3; i++) {
            up[k] += LEANS[k].up[i] * it->felt[i];
            side[k] += LEANS[k].side[i] * it->felt[i];
        }
        long_[k] = sqrtf(up[k] * up[k] + side[k] * side[k]);
        if (long_[k] <= GRAVITY_ENOUGH * it->one) {
            return;                                 // it felt nothing, or too much of gravity lies along the joint's axis
        }
    }
    const float turn = 6.2831853f / PULSES, by = turn * (float) now.angle, c = cosf(by), s = sinf(by);
    float cosine = ((c * up[0] + s * side[0]) * up[1] + (c * side[0] - s * up[0]) * side[1]) / (long_[0] * long_[1]);
    now.agrees = cosine > cosf(GRAVITY_WATCH_AGREES * 6.2831853f / 360.0f);
    now.close = cosine > cosf(GRAVITY_WATCH_CLOSE * 6.2831853f / 360.0f);
}

void down_round(uint64_t clock, int32_t angle) {
    bool still = abs(angle - now.angle) <= STANDS_STILL;
    if (still && clock - now.since < LOOKS_FOR) {
        return;
    }
    if (still) {
        look();
    }
    memset(now.of, 0, sizeof now.of);
    now.since = clock;
    now.angle = angle;
}

bool down_agrees(void) {
    return now.agrees;
}

bool down_doubts(void) {
    return !now.close;
}
