#include "follow.h"

#include <math.h>
#include <string.h>

#include "described.h"

#define POINTS 512                          // twice what the leader has room for
#define PERIOD_US (PERIOD_MS * 1000)
#define EXACT 2.0f                          // pulses: the leader counts in whole ones
#define SLACK (4 * PERIOD_US)               // a round may be late by this much and be made up for
#define APART 8                             // points between the two lines: a busy one leaves rounds out, and after 5 the leader stops by itself
#define NOT_HERE (-1)

// The leader says no more than its targets, and a path may stand still or come by the same place twice. So for each point it is kept whether the leader can
// be there, or on the way from there to the next: left = the time it would have in hand. One point further costs one cycle.
static struct {
    int32_t point[POINTS][JOINTS];
    int32_t left[JOINT_LINES][POINTS];
    int first, count;
} path;

static int slot(int n) {
    return (path.first + n) % POINTS;
}

void follow_start(const int32_t *stands) {
    path.first = 0;
    path.count = 1;
    memcpy(path.point[0], stands, sizeof path.point[0]);
    for (int line = 0; line < JOINT_LINES; line++) {
        path.left[line][0] = SLACK;
    }
}

bool follow_add(const int32_t *point) {
    if (path.count == POINTS) {
        return false;
    }
    int at = slot(path.count++);
    memcpy(path.point[at], point, sizeof path.point[0]);
    for (int line = 0; line < JOINT_LINES; line++) {
        path.left[line][at] = NOT_HERE;
    }
    return true;
}

// Whether all joints of this line have the same place between point n and the next
static bool fits(int line, int n, const int32_t *target) {
    const int32_t *from = path.point[slot(n)], *to = n + 1 < path.count ? path.point[slot(n + 1)] : from;
    float low = 0.0f, high = 1.0f;
    for (int j = 0; j < JOINTS; j++) {
        if (JOINT[j].line != line) {
            continue;
        }
        float way = (float) to[j] - (float) from[j], gone = (float) target[j] - (float) from[j];
        if (to[j] == from[j]) {
            if (fabsf(gone) > EXACT) {
                return false;
            }
            continue;
        }
        float a = (gone - EXACT) / way, b = (gone + EXACT) / way;
        low = fmaxf(low, fminf(a, b));
        high = fminf(high, fmaxf(a, b));
    }
    return low <= high;
}

bool follow_line(int line, const int32_t *target, uint32_t since) {
    int32_t best = NOT_HERE, gains = since > SLACK ? SLACK : (int32_t) (since + since / 64);      // the two clocks are not quite the same
    bool found = false;
    for (int n = 0; n < path.count; n++) {
        int32_t *left = &path.left[line][slot(n)];
        best = best >= PERIOD_US ? best - PERIOD_US : NOT_HERE;
        if (*left != NOT_HERE) {
            int32_t stays = *left + gains > SLACK ? SLACK : *left + gains;
            best = best > stays ? best : stays;
        }
        *left = best != NOT_HERE && fits(line, n, target) ? best : NOT_HERE;
        found |= *left != NOT_HERE;
    }
    return found;
}

static void drop_what_is_behind(void) {
    while (path.count > 1) {
        for (int line = 0; line < JOINT_LINES; line++) {
            if (path.left[line][path.first] != NOT_HERE) {
                return;
            }
        }
        path.first = slot(1);
        path.count--;
    }
}

// Where one line stands still for a while the other says where on the path that is
bool follow_together(void) {
    int first[JOINT_LINES], last[JOINT_LINES];
    for (int line = 0; line < JOINT_LINES; line++) {
        first[line] = last[line] = -1;
        for (int n = 0; n < path.count; n++) {
            if (path.left[line][slot(n)] != NOT_HERE) {
                first[line] = first[line] < 0 ? n : first[line];
                last[line] = n;
            }
        }
    }
    for (int line = 0; line < JOINT_LINES; line++) {
        bool found = false;
        for (int n = 0; n < path.count; n++) {
            int32_t *left = &path.left[line][slot(n)];
            for (int other = 0; other < JOINT_LINES; other++) {
                if (n < first[other] - APART || n > last[other] + APART) {
                    *left = NOT_HERE;
                }
            }
            found |= *left != NOT_HERE;
        }
        if (!found) {
            return false;
        }
    }
    drop_what_is_behind();
    return true;
}
