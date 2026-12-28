#include "zeros.h"

#include <stdlib.h>
#include <string.h>

#include "described.h"
#include "gravity.h"
#include "joints.h"

// What is remembered, four bits for each joint, of which at least two differ from one to the other. A memory that nobody has written to is all ones. Whatever is none of these counts as FORGOTTEN
enum { SHOWN = 0x5, FOUND_ELSEWHERE = 0x9, FOUND_PAST = 0xA, TURNED = 0xC, ANOTHER = 0x6, SET_ANEW = 0x3, FORGOTTEN = 0x0, NEVER_SEEN = 0xF };
#define BITS(j) (4 * (j))
#define DRIVEN 0x04                         // in the status word: its drive holds it, or slows it down (CiA 402)

_Static_assert(4 * JOINTS <= 32, "what is remembered has room for all joints");

typedef struct {
    uint32_t zeros;
    struct {
        int32_t at, beside;                 // pulses: where it stood when it last spoke, and how far beside that it may wake. Nothing is known when `beside` is not more than 0
    } stood[JOINTS];
    struct {
        uint32_t number;                    // which joint it was whose pin was in, 0 or all ones: it did not tell
        int32_t raw;                        // and its raw zero
    } its[JOINTS];
} memory_t;

static struct {
    memory_t kept, is;                      // in the memory, and as it should be there
    int past[JOINTS];                       // cycles it has said that it stands past its travel
    int still[JOINTS];                      // cycles it has stood on its brake
    woke_t woke[JOINTS];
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

bool zeros_from_anywhere(int j) {
    return of(j) == ANOTHER || of(j) == SET_ANEW || of(j) == FOUND_ELSEWHERE;
}

zero_t zeros_say(int j) {
    zero_t down = gravity_says(j);
    if (of(j) == ANOTHER) {
        return ZERO_ANOTHER_JOINT;              // that its count is off as well follows from it
    }
    if (down == ZERO_IN_DOUBT) {
        return down;
    }
    switch (of(j)) {
    case SHOWN: return down;
    case FOUND_PAST: return ZERO_PAST_ITS_TRAVEL;
    case FOUND_ELSEWHERE: return ZERO_ELSEWHERE;
    case TURNED: return ZERO_TURNED;
    case SET_ANEW: return ZERO_SET_ANEW;
    case NEVER_SEEN: return ZERO_NEW_BOARD;
    default: return ZERO_NOT_SHOWN;
    }
}

const woke_t *zeros_woke(int j) {
    return &now.woke[j];
}

void zeros_forget(int j) {
    put(j, of(j) == FOUND_PAST ? FOUND_PAST : FORGOTTEN);
    stood(j, 0, 0);
}

static void take_down(int j) {
    now.is.its[j].number = joints[j].number;
    now.is.its[j].raw = joints[j].raw;
}

void zeros_shown(int j) {
    put(j, SHOWN);
    take_down(j);
}

static bool same_zero(int32_t one, int32_t other) {
    int32_t apart = abs(one - other) % PULSES;
    return apart <= SAME_ZERO || PULSES - apart <= SAME_ZERO;
}

bool zeros_ours(int j, uint32_t number, int32_t raw) {
    const joint_t *its = &joints[j];
    bool may = (of(j) == TURNED || of(j) == NEVER_SEEN) && gravity_says(j) != ZERO_IN_DOUBT;
    if (!may || its->number == 0 || its->number != number || (RAW_SHOWN && !same_zero(its->raw, raw))) {
        return false;
    }
    zeros_shown(j);
    return true;
}

// If this board lost its power in the middle of a move, an old place would accuse six good joints
void zeros_drive(void) {
    for (int j = 0; j < JOINTS; j++) {
        stood(j, 0, 0);
        now.still[j] = now.woke[j].turned = 0;
    }
    keep();
}

// Each time it wakes, and each time it has told of itself
static void look_who_woke(int j) {
    const joint_t *its = &joints[j];
    uint32_t number = now.is.its[j].number;
    now.woke[j] = (woke_t) {.number = its->number, .raw = its->raw};
    if (of(j) != SHOWN && of(j) != TURNED) {
        return;
    }
    bool tells = its->number != 0 && number != 0 && number != UINT32_MAX;
    if (tells && its->number != number) {
        put(j, ANOTHER);
    } else if (tells && RAW_SHOWN && !same_zero(its->raw, now.is.its[j].raw)) {
        put(j, SET_ANEW);
    } else if (known(j) && abs(its->angle - now.is.stood[j].at) > now.is.stood[j].beside) {
        now.woke[j].turned = its->angle - now.is.stood[j].at;
        put(j, !tells ? FOUND_ELSEWHERE : RAW_SHOWN && !NO_STOP[j] ? SHOWN : TURNED);
    } else if (its->number != 0 && !tells && of(j) == SHOWN) {
        take_down(j);                       // it did not tell when its pin was in, and stands where it stood
    }
}

// Once it stands on its brake, or has fallen silent. Written anew only when that says more than what is there: the memory wears
static void write_down(int j) {
    const joint_t *its = &joints[j];
    if (of(j) == TURNED) {
        return;                             // from where it stood when its zero was sure one can tell how far it was turned
    }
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
            look_who_woke(j);
        }
        bool past = joints[j].seen && (joints[j].angle < JOINT[j].low - ZERO_PAST || joints[j].angle > JOINT[j].high + ZERO_PAST);
        now.past[j] = past ? now.past[j] + 1 : 0;
        if (now.past[j] == PAST_CYCLES && of(j) != FOUND_PAST && of(j) != ANOTHER) {         // another joint counts from anywhere: that is no more than what is known
            found = !zeros_doubt(j) && (j != GRAVITY_JOINT || gravity_says(j) == ZERO_AGREES);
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
