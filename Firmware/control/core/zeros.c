#include "zeros.h"

#include "described.h"
#include "gravity.h"
#include "joints.h"

// What is remembered, four bits for each joint. A memory that nobody has written to is all ones, and whatever is none of these counts as that
enum { SHOWN = 0x5, FOUND_PAST = 0xA, NEVER_SHOWN = 0xF };
#define BITS(j) (4 * (j))

_Static_assert(4 * JOINTS <= 32, "port_kept() has room for all joints");

static struct {
    uint32_t kept, is;                      // in the memory, and as it should be there
    int past[JOINTS];                       // cycles it has said that it stands past its travel
} now;

static uint32_t of(int j) {
    return now.is >> BITS(j) & 0xF;
}

static void put(int j, uint32_t what) {
    now.is = (now.is & ~(0xFu << BITS(j))) | what << BITS(j);
}

void zeros_start(void) {
    now.kept = now.is = port_kept();
    for (int j = 0; j < JOINTS; j++) {
        now.past[j] = 0;
    }
}

bool zeros_doubt(int j) {
    return of(j) != SHOWN;
}

zero_t zeros_say(int j) {
    zero_t down = j == GRAVITY_JOINT ? gravity_says() : ZERO_NOT_LOOKED_AT;
    return down == ZERO_IN_DOUBT || !zeros_doubt(j) ? down : of(j) == FOUND_PAST ? ZERO_PAST_ITS_TRAVEL : ZERO_NOT_SHOWN;
}

void zeros_forget(int j) {
    put(j, of(j) == FOUND_PAST ? FOUND_PAST : NEVER_SHOWN);
}

void zeros_shown(int j) {
    put(j, SHOWN);
}

bool zeros_cycle(bool look, bool driven, int *joint) {
    bool found = false;
    for (int j = 0; look && j < JOINTS; j++) {
        bool past = joints[j].seen && (joints[j].angle < JOINT[j].low - ZERO_PAST || joints[j].angle > JOINT[j].high + ZERO_PAST);
        now.past[j] = past ? now.past[j] + 1 : 0;
        if (now.past[j] == PAST_CYCLES && of(j) != FOUND_PAST) {
            found = !zeros_doubt(j) && (j != GRAVITY_JOINT || gravity_says() == ZERO_AGREES);
            *joint = found ? j : *joint;
            put(j, FOUND_PAST);
        }
    }
    if (now.is != now.kept && !driven) {
        port_keep(now.kept = now.is);
    }
    return found;
}
