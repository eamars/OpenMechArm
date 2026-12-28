#include "path.h"

#include <string.h>

#include "described.h"
#include "gravity.h"
#include "rule.h"
#include "zeros.h"

#define POINTS 256                          // half a second
#define ONE 65536                           // one point of the path
#define BRAKE (ONE / (2 * PATH_KEEP_CYCLES))    // how much slower from one cycle to the next: from full speed it takes PATH_KEEP_CYCLES points to a stand

static struct {
    int32_t point[POINTS][JOINTS];
    int first, count;                       // point[first] is where the arm has got to, or has just passed
    int32_t part, speed;                    // how far on from there; and how far in one cycle, ONE = as planned
    bool ends, runs, halts;                 // its last point is here; it has begun; it has to come to a stand
} path;

static int32_t *at(int n) {
    return path.point[(path.first + n) % POINTS];
}

void path_start(const int32_t *stands) {
    memset(&path, 0, sizeof path);
    memcpy(path.point[0], stands, sizeof path.point[0]);
    path.count = 1;
    rule_start(stands);
}

// Past a limit by what the joint says itself, and further out than it is: one that was found there may come back. While gravity doubts that the shoulder stands where it says, its limits
// count from nowhere: its zero pin may lie past one, and what guards its stops then is that it has no more torque than they stand, at any speed (limits.c). When only its pin is still to show
// where its zero is, that lies no further past the front one than gravity can be wrong
static bool past(int j, int32_t from, int32_t to) {
    if (zeros_from_anywhere(j) || (j == GRAVITY_JOINT && gravity_says(GRAVITY_JOINT) != ZERO_AGREES)) {
        return false;
    }
    int32_t high = JOINT[j].high + (j == GRAVITY_JOINT && zeros_doubt(j) ? GRAVITY_BESIDE : 0);
    return (to < JOINT[j].low && to < from) || (to > high && to > from);
}

path_answer_t path_add(const int32_t *point, float step, bool last, int *joint) {
    if (path.ends || path.halts) {
        return PATH_NOT_NOW;                // the one before has to come to its end first
    }
    if (path.count == POINTS) {
        return PATH_FULL;
    }
    for (int j = 0; j < JOINTS; j++) {
        int64_t way = (int64_t) point[j] - at(path.count - 1)[j];
        *joint = j;
        if (past(j, at(path.count - 1)[j], point[j])) {
            return PATH_PAST_A_LIMIT;
        }
        if (way > JOINT[j].step || way < -JOINT[j].step) {
            return PATH_TOO_FAST;
        }
    }
    *joint = -1;
    if (!rule_allows(point, step)) {
        return step == TOUCH_STEP ? PATH_TOO_FAST : PATH_UNTESTED;
    }
    memcpy(at(path.count++), point, sizeof path.point[0]);
    path.ends = last;
    return PATH_TAKEN;
}

int path_ahead(void) {
    return path.count - 1;
}

bool path_moves(void) {
    return path.speed > 0;
}

void path_halt(void) {
    path.halts = true;
}

void path_go_on(void) {
    path.halts = false;
}

void path_cycle(int32_t *target) {
    int64_t left = (int64_t) path_ahead() * ONE - path.part;
    if (path.halts) {
        path.speed -= BRAKE;
    } else if (!path.runs && (path.ends || path_ahead() >= 2 * PATH_KEEP_CYCLES)) {
        path.runs = true;
        path.speed = ONE;                   // a path begins from a stand by itself
    }
    if (path.runs && !path.ends && !path.halts) {
        int64_t needs = (int64_t) path.speed * path.speed / (2 * BRAKE) + path.speed;
        path.speed += needs >= left ? -BRAKE : BRAKE;
    } else if (path.runs && !path.halts) {
        path.speed += BRAKE;                // and comes to one by itself
    }
    path.speed = path.speed < 0 ? 0 : path.speed > ONE ? ONE : path.speed;
    path.part += path.speed < left ? path.speed : (int32_t) left;
    while (path.part >= ONE) {
        path.part -= ONE;
        path.first = (path.first + 1) % POINTS;
        path.count--;
    }
    for (int j = 0; j < JOINTS; j++) {
        int32_t from = at(0)[j], to = path.count > 1 ? at(1)[j] : from;
        target[j] = from + (int32_t) ((int64_t) (to - from) * path.part / ONE);
    }
    if (path.ends && path.count == 1) {
        path_start(target);
    }
}
