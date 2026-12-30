#include "down.h"

#include <math.h>
#include <stdlib.h>
#include <string.h>

#include "described.h"
#include "own.h"

#define LOOKS_FOR (GRAVITY_OVER_MS * 1000u)         // us
#define STANDS_STILL (PULSES / 1800)                // 0.2 degrees
#define TURN 6.2831853f
#define NOT_FELT (-2.0f)

typedef struct {
    float felt[3], first;                           // the sum, and the part of it that comes ahead of the rest
    float one;                                      // what so many values of 1 g give
    bool waits;                                     // for the rest
} side_t;

static struct {
    side_t of[2], runs[2];                          // while the joint and those below it stand; and all the time
    uint64_t since, ran;
    int32_t angles[GRAVITY_JOINT + 1];
    bool agrees, close, level;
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
            const float felt[3] = {it->first, said.push_yz[0], said.push_yz[1]};
            for (int i = 0; i < 3; i++) {
                it->felt[i] += felt[i];
                now.runs[k].felt[i] += felt[i];
            }
            it->one += ONE_G;
            now.runs[k].one += ONE_G;
            it->waits = false;
        }
    }
}

// The one below, turned by so much, and the one above: the cosine of what is left between the two. No angle is worked out. NOT_FELT: nothing was felt, or too much of gravity lies along the joint's axis
static float between(const side_t of[2], float by) {
    float up[2], side[2], long_[2];
    for (int k = 0; k < 2; k++) {
        const side_t *it = &of[k];
        up[k] = side[k] = 0.0f;
        for (int i = 0; i < 3; i++) {
            up[k] += LEANS[k].up[i] * it->felt[i];
            side[k] += LEANS[k].side[i] * it->felt[i];
        }
        long_[k] = sqrtf(up[k] * up[k] + side[k] * side[k]);
        if (long_[k] <= GRAVITY_ENOUGH * it->one) {
            return NOT_FELT;
        }
    }
    const float c = cosf(by), s = sinf(by);
    return ((c * up[0] + s * side[0]) * up[1] + (c * side[0] - s * up[0]) * side[1]) / (long_[0] * long_[1]);
}

static bool nearer(float cosine, float degrees) {
    return cosine > cosf(degrees * TURN / 360.0f);
}

// The joint's own angle has to be what lies between the two
static void look(void) {
    float cosine = between(now.of, TURN / PULSES * (float) now.angles[GRAVITY_JOINT]);
    if (cosine != NOT_FELT) {
        now.agrees = nearer(cosine, GRAVITY_WATCH_AGREES);
        now.close = nearer(cosine, GRAVITY_WATCH_CLOSE);
    }
}

// Turned by a joint below, the two boards would feel more than gravity
void down_round(uint64_t clock, const int32_t angles[]) {
    if (clock - now.ran >= LOOKS_FOR) {
        now.level = nearer(between(now.runs, 0.0f), GRAVITY_WATCH_LEVEL);
        memset(now.runs, 0, sizeof now.runs);
        now.ran = clock;
    }
    bool still = true;
    for (int j = 0; j <= GRAVITY_JOINT; j++) {
        still = still && abs(angles[j] - now.angles[j]) <= STANDS_STILL;
    }
    if (still && clock - now.since < LOOKS_FOR) {
        return;
    }
    if (still) {
        look();
    }
    memset(now.of, 0, sizeof now.of);
    now.since = clock;
    memcpy(now.angles, angles, sizeof now.angles);
}

bool down_agrees(void) {
    return now.agrees;
}

bool down_level(void) {
    return now.level;
}

bool down_doubts(void) {
    return !now.close;
}
