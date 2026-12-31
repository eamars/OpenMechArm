#include "wrist.h"

#include <math.h>
#include <stdbool.h>
#include <string.h>

#include "described.h"

#define RADIANS (6.283185307f / PULSES)
#define STRAIGHT 0.17f                          // nearer than this to a straight wrist, some 10 degrees, it begins to give way: J4 and J6 would have to turn ever faster
#define SOFTENS 0.01f                           // and how much, when it is quite straight

// Turns v about a joint's axis as that stands with all joints at 0
static void turn(float *v, int j, float angle) {
    const float *k = AXIS[j];
    float c = cosf(angle), s = sinf(angle), along = (k[0] * v[0] + k[1] * v[1] + k[2] * v[2]) * (1.0f - c);
    float to[3] = {v[0] * c + (k[1] * v[2] - k[2] * v[1]) * s + k[0] * along, v[1] * c + (k[2] * v[0] - k[0] * v[2]) * s + k[1] * along, v[2] * c + (k[0] * v[1] - k[1] * v[0]) * s + k[2] * along};
    memcpy(v, to, sizeof to);
}

// Turns v as the joints before `joint` turn it
static void carried(float *v, int joint, const int32_t *stands) {
    for (int j = joint - 1; j >= 0; j--) {
        turn(v, j, (float) stands[j] * RADIANS);
    }
}

static void axes(const int32_t *stands, float axis[JOINTS][3]) {
    for (int j = 0; j < JOINTS; j++) {
        memcpy(axis[j], AXIS[j], sizeof axis[j]);
        carried(axis[j], j, stands);
    }
}

static void cross(const float *a, const float *b, float *out) {
    float v[3] = {a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]};
    memcpy(out, v, sizeof v);
}

static float dot(const float *a, const float *b) {
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
}

// x so that m times x is `by`. m is the same across its diagonal
static void solved(float m[3][3], const float *by, float *x) {
    float c[3][3];
    cross(m[1], m[2], c[0]);
    cross(m[2], m[0], c[1]);
    cross(m[0], m[1], c[2]);
    float all = dot(m[0], c[0]);
    for (int i = 0; i < 3; i++) {
        x[i] = (c[0][i] * by[0] + c[1][i] * by[1] + c[2][i] * by[2]) / all;
    }
}

// x so that the wrist, turning its joints by dot(axis, x), turns the tool by `by`, but for what it leaves out: that is x times what this returns
static float solves(float axis[JOINTS][3], const float *by, float *x) {
    float normal[3], m[3][3];
    cross(axis[CARRIES], axis[CARRIES + 1], normal);
    float near = dot(normal, axis[CARRIES + 2]) / STRAIGHT, left_out = near * near < 1.0f ? SOFTENS * (1.0f - near * near) : 0.0f;
    for (int i = 0; i < 3; i++) {
        for (int k = 0; k < 3; k++) {
            m[i][k] = i == k ? left_out : 0.0f;
            for (int j = CARRIES; j < JOINTS; j++) {
                m[i][k] += axis[j][i] * axis[j][k];
            }
        }
    }
    solved(m, by, x);
    return left_out;
}

void wrist_points(const int32_t *stands, direction_t *points) {
    for (int i = 0; i < 3; i++) {
        for (int k = 0; k < 3; k++) {
            points->is[i][k] = i == k ? 1.0f : 0.0f;
        }
        carried(points->is[i], JOINTS, stands);
    }
}

void wrist_shares(const int32_t *stands, float *felt) {
    float axis[JOINTS][3], turns[3] = {0}, x[3];
    axes(stands, axis);
    for (int i = 0; i < 3; i++) {
        for (int j = CARRIES; j < JOINTS; j++) {
            turns[i] += axis[j][i] * felt[j];
        }
    }
    solves(axis, turns, x);
    for (int j = 0; j < CARRIES; j++) {
        felt[j] -= dot(axis[j], x);
    }
}

void wrist_goes(const int32_t *stands, const float *answers, float *speed) {
    float axis[JOINTS][3], goes[CARRIES][3], m[3][3], past[3] = {0};             // goes: how the wrist's centre moves with each joint, mm for each rad. past: from the next joint's place to that centre, as the joints beyond turn it
    axes(stands, axis);
    for (int j = CARRIES - 1; j >= 0; j--) {
        float from[3];
        const float *next = j == CARRIES - 1 ? WRIST : ON_AXIS[j + 1];
        for (int i = 0; i < 3; i++) {
            from[i] = next[i] - ON_AXIS[j][i];
        }
        carried(from, j + 1, stands);
        for (int i = 0; i < 3; i++) {
            past[i] += from[i];
        }
        cross(axis[j], past, goes[j]);
    }
    for (int i = 0; i < CARRIES; i++) {
        for (int k = 0; k < CARRIES; k++) {
            m[i][k] = LED_DRAG * dot(goes[i], goes[k]) + (i == k ? LED_LEAST : 0.0f);
        }
    }
    solved(m, answers, speed);
}

// Turns the arrows by a small turn x, times `by`
static void turned(direction_t *points, const float *x, float by) {
    for (int i = 0; i < 3; i++) {
        float part[3];
        cross(x, points->is[i], part);
        for (int k = 0; k < 3; k++) {
            points->is[i][k] += part[k] * by;
        }
    }
}

void wrist_yields(const int32_t *stands, const float *way, direction_t *points) {
    float axis[JOINTS][3];
    axes(stands, axis);
    for (int j = CARRIES; j < JOINTS; j++) {
        turned(points, axis[j], way[j] * RADIANS);
    }
}

void wrist_follows(const int32_t *from, int32_t *to, direction_t *points) {
    float axis[JOINTS][3], back[3] = {0}, x[3];
    direction_t has;
    memcpy(to + CARRIES, from + CARRIES, (JOINTS - CARRIES) * sizeof *to);
    wrist_points(to, &has);
    axes(to, axis);
    for (int i = 0; i < 3; i++) {                                   // half the sum of these is the small turn from the one to the other
        float part[3];
        cross(has.is[i], points->is[i], part);
        for (int k = 0; k < 3; k++) {
            back[k] += part[k] / 2.0f;
        }
    }
    float left_out = solves(axis, back, x);
    bool ends = false;
    for (int j = CARRIES; j < JOINTS; j++) {
        int32_t wants = from[j] + (int32_t) lroundf(dot(axis[j], x) / RADIANS);
        int32_t low = from[j] < JOINT[j].low ? from[j] : JOINT[j].low, high = from[j] > JOINT[j].high ? from[j] : JOINT[j].high;
        to[j] = wants < low ? low : wants > high ? high : wants;
        ends = ends || to[j] != wants;
    }
    if (ends) {
        wrist_points(to, points);
        return;
    }
    turned(points, x, -left_out);                                   // that is given up for good, or the wrist would go on turning once the arm stands
}
