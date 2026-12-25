#include "gravity.h"

#include <math.h>
#include <stdlib.h>
#include <string.h>

#include "described.h"

#define STILL (PULSES / 1800)               // 0.2 degrees: moved further, and what was felt so far does not count
#define DEGREES 57.29578f

static struct {
    zero_t says;
    bool slipped;
    float apart;                            // degrees
    int waited, cycles;                     // since gravity_start(), and since the joint stands like this
    int32_t from;                           // where the joint said it was then
    int32_t sum[2][3];
    int count[2];
} now;

void gravity_start(void) {
    memset(&now, 0, sizeof now);
    now.says = ZERO_NOT_KNOWN;
}

static void anew(void) {
    now.cycles = 0;
    now.from = joints[GRAVITY_JOINT].angle;
    memset(now.sum, 0, sizeof now.sum);
    memset(now.count, 0, sizeof now.count);
}

void gravity_felt(int board, const int16_t push[3]) {
    for (int k = 0; k < 2; k++) {
        if (LEANS[k].board == board) {
            for (int i = 0; i < 3; i++) {
                now.sum[k][i] += push[i];
            }
            now.count[k]++;
        }
    }
}

// Which way up is for one of the two, degrees. False: it felt nothing, or too little of it lies across the joint's axis
static bool leans(int k, float *lean) {
    float up = 0.0f, side = 0.0f, enough = GRAVITY_ENOUGH * (float) now.count[k] * ONE_G;
    for (int i = 0; i < 3; i++) {
        up += LEANS[k].up[i] * (float) now.sum[k][i];
        side += LEANS[k].side[i] * (float) now.sum[k][i];
    }
    *lean = atan2f(side, up) * DEGREES;
    return now.count[k] > 0 && up * up + side * side > enough * enough;
}

static void compare(void) {
    float below, above;
    if (!leans(0, &below) || !leans(1, &above)) {
        return;
    }
    now.apart = fabsf(remainderf(below - above - (float) now.from * 360.0f / PULSES, 360.0f));
    if (now.apart > GRAVITY_AGREES) {
        now.slipped = now.slipped || now.says == ZERO_AGREES;
        now.says = ZERO_IN_DOUBT;
    } else if (now.says == ZERO_NOT_KNOWN) {        // a doubt stays: or a job that waits would set off when somebody touches a loose board
        now.says = ZERO_AGREES;
    }
}

// The other joints may move meanwhile: only the base joint moves these boards too, and at full speed that is one degree
void gravity_cycle(void) {
    const joint_t *its = &joints[GRAVITY_JOINT];
    now.waited += now.waited < GRAVITY_WAIT_MS / PERIOD_MS;
    if (!its->seen || its->missed > MISSES || abs(its->angle - now.from) > STILL) {
        anew();
    } else if (++now.cycles >= GRAVITY_OVER_MS / PERIOD_MS) {
        compare();
        anew();
    }
}

zero_t gravity_says(void) {
    return now.says;
}

bool gravity_waits(void) {
    return now.says == ZERO_NOT_KNOWN && now.waited < GRAVITY_WAIT_MS / PERIOD_MS;
}

bool gravity_slipped(int *degrees) {
    *degrees = (int) lroundf(now.apart);
    return now.slipped;
}
