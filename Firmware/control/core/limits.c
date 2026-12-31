#include "limits.h"

#include <stdlib.h>
#include <string.h>

#include "described.h"
#include "gravity.h"
#include "zeros.h"

static struct {
    struct {
        int32_t forth, back;                // mA, as it is told
        bool strong;                        // it is in front of where it may lift with all it has
        bool agrees;                        // it has said the same itself
        int without;                        // cycles it has not said the same
        int32_t asked_forth, asked_back;    // millionths; 0: nobody has asked for less
    } of[JOINTS];
    int lock;                               // cycles the lock's torque is still given
    lock_t way;                             // which of the two
} now;

void limits_start(void) {
    memset(&now, 0, sizeof now);
}

static bool same(int32_t says, int32_t told) {
    return abs(says - told) <= told / LIMIT_SAME_PART;
}

static int32_t least(int32_t rule, int32_t asked) {
    return asked > 0 && asked < rule ? asked : rule;
}

void limits_ask(int j, int32_t forth, int32_t back) {
    now.of[j].asked_forth = forth;
    now.of[j].asked_back = back;
}

void limits_cycle(bool on) {
    now.lock = !on || now.lock == 0 ? 0 : now.lock - 1;
    for (int j = 0; j < JOINTS; j++) {
        const push_about_t *may = &PUSH[j];
        bool heard = joints[j].seen && joints[j].missed <= MISSES, known = heard && (j != GRAVITY_JOINT || zeros_say(j) == ZERO_AGREES);
        if (!known || joints[j].angle < may->behind) {
            now.of[j].strong = false;
        } else if (joints[j].angle > may->front) {
            now.of[j].strong = true;
        }
        uint32_t lock = j != LOCK_JOINT || now.lock == 0 ? 0 : now.way == LOCK_SHUTS ? may->shut : may->lock;
        bool lifts = j == GRAVITY_JOINT && heard && gravity_level();
        int32_t back_rule = (int32_t) (lock ? lock : now.of[j].strong ? may->strong : lifts ? LIFT_BY_GRAVITY : may->back);
        int32_t forth = (int32_t) joints_share(j, (uint32_t) least((int32_t) (lock ? lock : may->forth), now.of[j].asked_forth));
        int32_t back = (int32_t) joints_share(j, (uint32_t) least(back_rule, now.of[j].asked_back));
        if (forth != now.of[j].forth || back != now.of[j].back) {
            now.of[j].forth = forth;
            now.of[j].back = back;
            now.of[j].agrees = false;       // `without` goes on: a joint that is told something new all the time has to say it all the same
        }
        now.of[j].without++;
        if (joints[j].said_limits) {
            joints[j].said_limits = false;
            now.of[j].agrees = same(joints[j].may_forth, forth) && same(joints[j].may_back, back);
            now.of[j].without = now.of[j].agrees ? 0 : now.of[j].without;
        }
    }
}

void limits_told(int j, int32_t *forth, int32_t *back) {
    *forth = now.of[j].forth;
    *back = now.of[j].back;
}

bool limits_in_force(void) {
    for (int j = 0; j < JOINTS; j++) {
        if (!now.of[j].agrees) {
            return false;
        }
    }
    return true;
}

int limits_wrong(void) {
    for (int j = 0; j < JOINTS; j++) {
        if (now.of[j].without > LIMIT_TOLD_MS / PERIOD_MS) {
            return j;
        }
    }
    return -1;
}

void limits_lock(lock_t way) {
    now.way = way;
    now.lock = way != LOCK_REST ? LOCK_FOR_MS / PERIOD_MS : 0;
}

lock_t limits_lock_way(void) {
    return now.way;
}

bool limits_locked(void) {
    return now.lock > 0 || !now.of[LOCK_JOINT].agrees;
}
