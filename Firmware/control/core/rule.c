#include "rule.h"

#include <math.h>
#include <string.h>

#include "described.h"

#define RADIANS (6.283185307f / PULSES)
#define SLACK 0.1f                                          // mm it may be ahead of the rule: whole pulses and single precision need some

enum { AT_ELBOW, AT_FACE, AT_TIP, WATCHED };

static struct {
    float tip[3];                                           // with all joints at 0
    float was[WATCHED][3];
    float over;                                             // mm it has gone more than the rule gave it so far
    float holder[3];                                        // where the tool face was when the arm was said to be at a holder
} rule;

// Turns p about a joint's axis
static void turn(float *p, int j, float c, float s) {
    const float *k = AXIS[j], *on = ON_AXIS[j];
    float v[3] = {p[0] - on[0], p[1] - on[1], p[2] - on[2]};
    float along = (k[0] * v[0] + k[1] * v[1] + k[2] * v[2]) * (1.0f - c);
    p[0] = on[0] + v[0] * c + (k[1] * v[2] - k[2] * v[1]) * s + k[0] * along;
    p[1] = on[1] + v[1] * c + (k[2] * v[0] - k[0] * v[2]) * s + k[1] * along;
    p[2] = on[2] + v[2] * c + (k[0] * v[1] - k[1] * v[0]) * s + k[2] * along;
}

static void where(const int32_t *point, float at[WATCHED][3]) {
    float c[JOINTS], s[JOINTS];
    for (int j = 0; j < JOINTS; j++) {
        c[j] = cosf((float) point[j] * RADIANS);
        s[j] = sinf((float) point[j] * RADIANS);
    }
    memcpy(at[AT_ELBOW], ELBOW, sizeof ELBOW);
    memcpy(at[AT_FACE], FACE, sizeof FACE);
    memcpy(at[AT_TIP], rule.tip, sizeof rule.tip);
    for (int j = JOINTS - 1; j >= 0; j--) {
        for (int w = j < ELBOW_MOVED_BY ? AT_ELBOW : AT_FACE; w < WATCHED; w++) {
            turn(at[w], j, c[j], s[j]);
        }
    }
}

void rule_tool(const int32_t *tip) {
    for (int i = 0; i < 3; i++) {
        rule.tip[i] = FACE[i];
        for (int k = 0; k < 3; k++) {
            rule.tip[i] += FACE_TURNED[i][k] * (float) tip[k] / 1000.0f;
        }
    }
}

void rule_start(const int32_t *stands) {
    where(stands, rule.was);
    rule.over = 0.0f;
}

static float apart(const float *a, const float *b) {
    float x = a[0] - b[0], y = a[1] - b[1], z = a[2] - b[2];
    return sqrtf(x * x + y * y + z * z);
}

static float furthest(float at[WATCHED][3]) {
    float most = 0.0f;
    for (int w = 0; w < WATCHED; w++) {
        most = fmaxf(most, apart(at[w], rule.was[w]));
    }
    return most;
}

float rule_goes(const int32_t *point) {
    float at[WATCHED][3];
    where(point, at);
    return furthest(at);
}

bool rule_allows(const int32_t *point, float step) {
    float at[WATCHED][3];
    where(point, at);
    float most = furthest(at);
    float over = step == ANY_STEP ? 0.0f : fmaxf(rule.over + most - step, 0.0f);
    if (over > SLACK) {
        return false;
    }
    rule.over = over;
    memcpy(rule.was, at, sizeof at);
    return true;
}

void rule_holder(const int32_t *stands) {
    float at[WATCHED][3];
    where(stands, at);
    memcpy(rule.holder, at[AT_FACE], sizeof rule.holder);
}

bool rule_at_holder(const int32_t *point) {
    float at[WATCHED][3];
    where(point, at);
    return apart(at[AT_FACE], rule.holder) <= HOLDER_NEAR;
}
