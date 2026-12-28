#include "reads.h"

#include <math.h>
#include <string.h>

#include "own.h"
#include "pins.h"

#define MEANS 64                                    // readings: one alone is off by 0.1 A
#define LOST 20                                     // ms without an answer, and nothing it said counts any more

static struct {
    uint16_t last[READS];
    uint32_t sum[READS], mean[READS];               // a mean is kept as its sum
    int count, silent;
    bool any, known, anew;                          // a reading; a mean; a reading nobody has asked for yet
} now;

static int32_t millivolts(uint32_t counts, uint32_t of) {
    return (int32_t) ((counts * (uint64_t) EIGHT_FULL + of * 2048u) / (of * 4096u));
}

void reads_start(void) {
    memset(&now, 0, sizeof now);
}

void reads_take(const uint16_t counts[READS]) {
    if (!counts) {
        if (++now.silent >= LOST) {
            reads_start();
        }
        return;
    }
    now.silent = 0;
    now.any = now.anew = true;
    now.count++;
    for (int n = 0; n < READS; n++) {
        now.last[n] = counts[n];
        now.sum[n] += counts[n];
        if (now.count == MEANS) {
            now.mean[n] = now.sum[n];
            now.sum[n] = 0;
            now.known = true;
        }
    }
    now.count %= MEANS;
}

int32_t reads_now(int n) {
    return now.any ? millivolts(now.last[n], 1) : -1;
}

bool reads_anew(void) {
    bool anew = now.anew;
    now.anew = false;
    return anew;
}

int32_t reads_mean(int n) {
    return now.known ? millivolts(now.mean[n], MEANS) : -1;
}

int16_t reads_warm(int32_t millivolts) {
    if (millivolts < WARM_LEAST || millivolts > WARM_MOST) {
        return NO_VALUE;
    }
    float ohms = WARM_UP * (float) millivolts / (float) (EIGHT_FULL - millivolts);
    return (int16_t) lroundf(10.0f * (1.0f / (1.0f / 298.15f + logf(ohms / WARM_AT_25) / WARM_B) - 273.15f));
}

int16_t reads_amps(int32_t millivolts) {
    return millivolts < 0 ? 0 : (int16_t) lroundf(100.0f * (float) (millivolts - AMPS_NONE) / AMPS_AMPERE);
}

uint16_t reads_volts(int32_t millivolts, float stands_for) {
    return millivolts < 0 ? 0 : (uint16_t) lroundf((float) millivolts * stands_for / 10.0f);
}
