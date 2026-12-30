#include "gravity.h"

#include <math.h>
#include <stdlib.h>
#include <string.h>

#include "described.h"

#define STILL (PULSES / 1800)               // 0.2 degrees: moved further, and what was felt so far does not count
#define DEGREES 57.29578f

// The first joint is held against gravity. The second is only looked at. Gravity is felt right as long as the boards stand still: those of the first are moved by the base joint alone, and that
// at full speed is one degree. The elbow's hang further out, and turn with the shoulder as well
static const struct {
    int joint, from;                        // from which joint on all have to stand still
} LOOKS[] = {{GRAVITY_JOINT, GRAVITY_JOINT}, {GRAVITY_ALSO, 0}};
#define LOOKED_AT (int) (sizeof LOOKS / sizeof LOOKS[0])

static struct {
    int waited;                             // cycles since gravity_start()
    struct {
        zero_t says;
        bool slipped;
        float apart;                        // degrees
        int cycles;                         // since the joints stand like this
        int32_t from[JOINTS];               // where they said they were then
        int32_t sum[2][3];
        int count[2];
    } of[LOOKED_AT];
    struct {                                // the first joint's boards once more, whether anything moves or not
        int32_t sum[2][3];
        int count[2], cycles;
        bool level;
    } runs;
} now;

void gravity_start(void) {
    memset(&now, 0, sizeof now);
    for (int n = 0; n < LOOKED_AT; n++) {
        now.of[n].says = ZERO_NOT_KNOWN;
    }
}

static void anew(int n) {
    now.of[n].cycles = 0;
    for (int j = LOOKS[n].from; j <= LOOKS[n].joint; j++) {
        now.of[n].from[j] = joints[j].angle;
    }
    memset(now.of[n].sum, 0, sizeof now.of[n].sum);
    memset(now.of[n].count, 0, sizeof now.of[n].count);
}

void gravity_felt(int board, const int16_t push[3]) {
    for (int n = 0; n < LOOKED_AT; n++) {
        for (int k = 0; k < 2; k++) {
            if (LEANS[2 * n + k].board == board) {
                for (int i = 0; i < 3; i++) {
                    now.of[n].sum[k][i] += push[i];
                }
                now.of[n].count[k]++;
                if (n == 0) {
                    for (int i = 0; i < 3; i++) {
                        now.runs.sum[k][i] += push[i];
                    }
                    now.runs.count[k]++;
                }
            }
        }
    }
}

// Which way up is for one of the two, degrees. False: it felt nothing, or too little of it lies across the joint's axis
static bool leans(int which, const int32_t sum[3], int count, float *lean) {
    float up = 0.0f, side = 0.0f, enough = GRAVITY_ENOUGH * (float) count * ONE_G;
    for (int i = 0; i < 3; i++) {
        up += LEANS[which].up[i] * (float) sum[i];
        side += LEANS[which].side[i] * (float) sum[i];
    }
    *lean = atan2f(side, up) * DEGREES;
    return count > 0 && up * up + side * side > enough * enough;
}

static void compare(int n) {
    float below, above;
    if (!leans(2 * n, now.of[n].sum[0], now.of[n].count[0], &below) || !leans(2 * n + 1, now.of[n].sum[1], now.of[n].count[1], &above)) {
        return;
    }
    now.of[n].apart = fabsf(remainderf(below - above - (float) now.of[n].from[LOOKS[n].joint] * 360.0f / PULSES, 360.0f));
    if (now.of[n].apart > GRAVITY_AGREES) {
        now.of[n].slipped = now.of[n].slipped || now.of[n].says == ZERO_AGREES;
        now.of[n].says = ZERO_IN_DOUBT;
    } else if (now.of[n].says == ZERO_NOT_KNOWN) {      // a doubt stays: or a job that waits would set off when somebody touches a loose board
        now.of[n].says = ZERO_AGREES;
    }
}

// It lags by as long as it sums, which is little at the speed of an arm in doubt
static void look_at_the_level(void) {
    float below, above;
    if (++now.runs.cycles < GRAVITY_OVER_MS / PERIOD_MS) {
        return;
    }
    bool felt = leans(0, now.runs.sum[0], now.runs.count[0], &below) && leans(1, now.runs.sum[1], now.runs.count[1], &above);
    memset(&now.runs, 0, sizeof now.runs);
    now.runs.level = felt && fabsf(remainderf(below - above, 360.0f)) < GRAVITY_LEVEL;
}

static bool stand(int n) {
    for (int j = LOOKS[n].from; j <= LOOKS[n].joint; j++) {
        if (!joints[j].seen || joints[j].missed > MISSES || abs(joints[j].angle - now.of[n].from[j]) > STILL) {
            return false;
        }
    }
    return true;
}

void gravity_cycle(void) {
    now.waited += now.waited < GRAVITY_WAIT_MS / PERIOD_MS;
    look_at_the_level();
    for (int n = 0; n < LOOKED_AT; n++) {
        if (!stand(n)) {
            anew(n);
        } else if (++now.of[n].cycles >= GRAVITY_OVER_MS / PERIOD_MS) {
            compare(n);
            anew(n);
        }
    }
}

zero_t gravity_says(int j) {
    if (j == GRAVITY_JOINT) {
        return now.of[0].says;
    }
    return j == GRAVITY_ALSO && now.of[1].says != ZERO_NOT_KNOWN ? now.of[1].says : ZERO_NOT_LOOKED_AT;
}

bool gravity_level(void) {
    return now.runs.level;
}

bool gravity_waits(void) {
    return (now.of[0].says == ZERO_NOT_KNOWN || now.of[1].says == ZERO_NOT_KNOWN) && now.waited < GRAVITY_WAIT_MS / PERIOD_MS;
}

int gravity_slipped(int *degrees) {
    for (int n = 0; n < LOOKED_AT; n++) {
        if (now.of[n].slipped) {
            *degrees = (int) lroundf(now.of[n].apart);
            return LOOKS[n].joint;
        }
    }
    return NOBODY;
}
