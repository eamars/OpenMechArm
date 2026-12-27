#include "zeros.h"

#include <stdlib.h>
#include <string.h>

#include "described.h"
#include "gravity.h"
#include "joints.h"

// What is remembered, four bits for each joint. A memory that nobody has written to is all ones, and whatever is none of these counts as that
enum { SHOWN = 0x5, FOUND_ELSEWHERE = 0x9, FOUND_PAST = 0xA, NEVER_SHOWN = 0xF };
#define BITS(j) (4 * (j))
#define DRIVEN 0x04                         // in the status word: its drive holds it, or slows it down (CiA 402)

_Static_assert(4 * JOINTS <= 32, "what is remembered has room for all joints");

typedef struct {
    uint32_t zeros;
    struct {
        int32_t at, beside;                 // pulses: where it stood when it last spoke, and how far beside that it may wake. Nothing is known when `beside` is not more than 0
    } stood[JOINTS];
} memory_t;

static struct {
    memory_t kept, is;                      // in the memory, and as it should be there
    int past[JOINTS];                       // cycles it has said that it stands past its travel
    int still[JOINTS];                      // cycles it has stood on its brake
} now;

static uint32_t of(int j) {
    return now.is.zeros >> BITS(j) & 0xF;
}

static void put(int j, uint32_t what) {
    now.is.zeros = (now.is.zeros & ~(0xFu << BITS(j))) | what << BITS(j);
}

static void keep(void) {
    if (memcmp(&now.is, &now.kept, sizeof now.is) != 0) {
        now.kept = now.is;
        port_keep(&now.kept, sizeof now.kept);
    }
}

static bool known(int j) {
    return now.is.stood[j].beside > 0;
}

static void stood(int j, int32_t at, int32_t beside) {
    now.is.stood[j].at = at;
    now.is.stood[j].beside = beside;
    joints[j].least = beside > 0 ? at : JOINT[j].low;
    joints[j].most = beside > 0 ? at : JOINT[j].high;
}

void zeros_start(void) {
    memset(&now, 0, sizeof now);
    port_kept(&now.kept, sizeof now.kept);
    now.is = now.kept;
    for (int j = 0; j < JOINTS; j++) {
        stood(j, now.is.stood[j].at, now.is.stood[j].beside);
    }
}

bool zeros_doubt(int j) {
    return of(j) != SHOWN;
}

zero_t zeros_say(int j) {
    zero_t down = j == GRAVITY_JOINT ? gravity_says() : ZERO_NOT_LOOKED_AT;
    return down == ZERO_IN_DOUBT || !zeros_doubt(j) ? down : of(j) == FOUND_PAST ? ZERO_PAST_ITS_TRAVEL : of(j) == FOUND_ELSEWHERE ? ZERO_ELSEWHERE : ZERO_NOT_SHOWN;
}

void zeros_forget(int j) {
    put(j, of(j) == FOUND_PAST ? FOUND_PAST : NEVER_SHOWN);
    stood(j, 0, 0);
}

void zeros_shown(int j) {
    put(j, SHOWN);
}

// If this board lost its power in the middle of a move, an old place would accuse six good joints
void zeros_drive(void) {
    for (int j = 0; j < JOINTS; j++) {
        stood(j, 0, 0);
        now.still[j] = 0;
    }
    keep();
}

static void look_where_it_woke(int j) {
    if (known(j) && abs(joints[j].angle - now.is.stood[j].at) > now.is.stood[j].beside && !zeros_doubt(j)) {
        put(j, FOUND_ELSEWHERE);
    }
}

// Once it stands on its brake, or has fallen silent. Written anew only when that says more than what is there: the memory wears
static void write_down(int j) {
    const joint_t *its = &joints[j];
    bool silent = its->missed > MISSES, braked = !silent && !(its->status & DRIVEN);
    now.still[j] = silent ? now.still[j] : braked && abs(its->went) <= STOOD_BRAKED / 100 ? now.still[j] + (now.still[j] < STILL_CYCLES) : 0;
    bool stands = now.still[j] >= STILL_CYCLES;
    if (!stands && !silent) {
        return;
    }
    int32_t beside = stands ? STOOD_BRAKED : STOOD_DRIVEN + abs(its->went) * GOES_ON_CYCLES;
    if (!known(j) || beside < now.is.stood[j].beside || (!silent && abs(its->angle - now.is.stood[j].at) > STOOD_BRAKED / 2)) {
        stood(j, its->angle, beside);
    }
}

bool zeros_cycle(bool look, bool driven, int *joint) {
    bool found = false;
    for (int j = 0; look && j < JOINTS; j++) {
        if (joints[j].anew) {
            joints[j].anew = false;
            look_where_it_woke(j);
        }
        bool past = joints[j].seen && (joints[j].angle < JOINT[j].low - ZERO_PAST || joints[j].angle > JOINT[j].high + ZERO_PAST);
        now.past[j] = past ? now.past[j] + 1 : 0;
        if (now.past[j] == PAST_CYCLES && of(j) != FOUND_PAST) {
            found = !zeros_doubt(j) && (j != GRAVITY_JOINT || gravity_says() == ZERO_AGREES);
            *joint = found ? j : *joint;
            put(j, FOUND_PAST);
        }
        if (!driven && joints[j].counted) {
            write_down(j);
        }
    }
    if (!driven) {
        keep();
    }
    return found;
}
