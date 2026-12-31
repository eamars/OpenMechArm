#include "led.h"

#include <math.h>
#include <stdlib.h>
#include <string.h>

#include "described.h"
#include "rule.h"
#include "wrist.h"

#define RADIANS (6.283185307f / PULSES)
#define SECONDS (PERIOD_MS / 1000.0f)
#define TRIES 6
#define AHEAD(j) (LAG[j] / 8)                   // pulses that a joint's target may be ahead of it. At LAG its drive gives up

static struct {
    led_t says;
    int silent, stood;                          // cycles since it last heard of the weight; and those it has stood to find out what it feels at rest
    int32_t holds[JOINTS];
    float rest[JOINTS];                         // N·m felt with nobody pushing
    float once[JOINTS], twice[JOINTS];          // what is felt, smoothed
    float left[JOINTS];                         // pulses of the way that no whole one has come of yet
    float opened;                               // share of its answer that the arm gives: none while nobody pushes
    bool keeps;                                 // the tool keeps the direction it has: only the joints before the wrist give way
    direction_t points;
} now;

void led_start(bool keeps, const int32_t *stands) {
    memset(&now, 0, sizeof now);
    now.says = LED_RESTS;
    now.keeps = keeps;
    wrist_points(stands, &now.points);
}

void led_end(void) {
    now.says = LED_NO;
}

led_t led_says(void) {
    return now.says;
}

void led_weights(const int32_t *holds) {
    memcpy(now.holds, holds, sizeof now.holds);
    now.silent = 0;
}

static float within(float x, float most) {
    return x > most ? most : x < -most ? -most : x;
}

// N·m in the gear, by how far it is wound up: a spring that gets stiffer twice
static float gear_gives(int j) {
    float wound = fabsf((float) joints[j].wound * RADIANS);
    const float *k = LED[j].spring, *bend = LED[j].bends;
    float first = bend[0] / k[0], second = first + (bend[1] - bend[0]) / k[1];
    float gives = wound < first ? k[0] * wound : wound < second ? bend[0] + k[1] * (wound - first) : bend[1] + k[2] * (wound - second);
    return joints[j].wound < 0 ? -gives : gives;
}

// N·m with which somebody turns the joint towards a larger angle
static float feels(int j) {
    return (float) now.holds[j] / 1000.0f - gear_gives(j);
}

static void smooths(int j, float felt) {
    now.once[j] += (felt - now.once[j]) * SECONDS / LED[j].smooth;
    now.twice[j] += (now.once[j] - now.twice[j]) * SECONDS / LED[j].smooth;
}

static float beyond(float x, float most) {
    return x - within(x, most);
}

// N·m that a joint gives way to. A tool that keeps its direction goes as soon as the three joints together feel enough, though one of them alone would not: a push straight out hardly reaches the shoulder
static float answers(int j) {
    if (!now.keeps) {
        return beyond(now.twice[j], LED[j].dead) * now.opened;
    }
    float all = 0.0f;
    for (int k = 0; k < CARRIES; k++) {
        all += now.twice[k] * now.twice[k] / (LED[k].dead * LED[k].dead);
    }
    return all > 1.0f ? now.twice[j] * (1.0f - 1.0f / sqrtf(all)) * now.opened : 0.0f;
}

// Whether somebody pushes, or a joint only feels what it may by itself
static void opens(void) {
    bool pushed = false;
    for (int j = 0; j < (now.keeps ? CARRIES : JOINTS); j++) {
        pushed = pushed || fabsf(now.twice[j]) > LED[j].own;
    }
    now.opened = fmaxf(0.0f, fminf(1.0f, now.opened + (pushed ? SECONDS / LED_OPENS : -SECONDS / LED_SHUTS)));
}

// How far each joint would go in this cycle, pulses, when so much is felt. A tool that keeps its direction goes equally fast wherever it is pushed. A wrist that holds the tool's direction gives way only where a push is more than its motor holds: it is not sent further ahead of where it is
static void give_way(const float *felt, const int32_t *target, float *way) {
    float all[JOINTS], speed[JOINTS];
    for (int j = 0; j < JOINTS; j++) {
        all[j] = answers(j);
        speed[j] = all[j] / LED[j].drag;
    }
    if (now.keeps) {
        wrist_goes(target, all, speed);
    }
    for (int j = 0; j < JOINTS; j++) {
        speed[j] += LED[j].direct > 0.0f ? (felt[j] - now.once[j]) / LED[j].direct : 0.0f;
        way[j] = now.keeps && j >= CARRIES ? beyond((float) (joints[j].angle - target[j]), (float) AHEAD(j)) : speed[j] * SECONDS / RADIANS;
    }
}

static int32_t no_further(int32_t from, int32_t to, int32_t low, int32_t high) {
    low = from < low ? from : low;
    high = from > high ? from : high;
    return to < low ? low : to > high ? high : to;
}

// At its limit it stops, and it is not sent further ahead of where it is, as its motor may not be able to follow: with a weight on the stretched arm the elbow's cannot. One that was found past either may come back
static int32_t in_its_travel(int j, int32_t from, int32_t to) {
    to = no_further(from, to, joints[j].angle - AHEAD(j), joints[j].angle + AHEAD(j));
    return no_further(from, to, JOINT[j].low, JOINT[j].high);
}

// Where all joints go when those that give way go this part of their way. The part that would be slow enough for all of them
static float step(const int32_t *from, const float *way, float part, int32_t *to, direction_t *points) {
    for (int j = 0; j < (now.keeps ? CARRIES : JOINTS); j++) {
        to[j] = in_its_travel(j, from[j], from[j] + (int32_t) lroundf(now.left[j] + way[j] * part));
    }
    if (now.keeps) {
        float yields[JOINTS];
        for (int j = CARRIES; j < JOINTS; j++) {
            yields[j] = way[j] * part;
        }
        *points = now.points;
        wrist_yields(from, yields, points);
        wrist_follows(from, to, points);
    }
    float far = rule_goes(to), turns = 0.0f;
    for (int j = 0; j < JOINTS; j++) {
        turns = fmaxf(turns, fabsf((float) (to[j] - from[j])));
    }
    return part * fminf(far > UNTESTED_STEP ? UNTESTED_STEP / far : 1.0f, turns > LED_STEP ? LED_STEP / turns : 1.0f);      // all of them slower together, so the tool goes where it is pushed
}

void led_cycle(int32_t *target) {
    if (++now.silent > LED_SILENT_CYCLES) {
        led_end();
        return;
    }
    if (now.stood < LED_RESTS_CYCLES) {
        int counts = ++now.stood - LED_RESTS_CYCLES / 2;
        for (int j = 0; counts > 0 && j < JOINTS; j++) {
            now.rest[j] += (feels(j) - now.rest[j]) / (float) counts;
        }
        return;
    }
    now.says = LED_YES;
    float felt[JOINTS], way[JOINTS];
    int32_t to[JOINTS];
    direction_t points;
    for (int j = 0; j < JOINTS; j++) {
        felt[j] = feels(j) - within(beyond(now.rest[j], LED[j].own), LED[j].dead * LED_LEANED);
    }
    if (now.keeps) {
        for (int j = CARRIES; j < JOINTS; j++) {
            felt[j] = beyond(felt[j], now.opened > 0.0f ? LED[j].dead : LED[j].own);        // less than that is its own, which would send the joints before it off with nobody pushing
        }
        wrist_shares(target, felt);
    }
    for (int j = 0; j < JOINTS; j++) {
        smooths(j, felt[j]);
    }
    opens();
    give_way(felt, target, way);
    float part = 1.0f;
    for (int tries = 0; tries < TRIES; tries++) {
        float fits = step(target, way, part, to, &points);
        if (fits >= part) {
            break;
        }
        part = fits * 0.98f;                                // a joint that is held back changes what the others make of it, so that is looked at again
    }
    if (!rule_allows(to, UNTESTED_STEP)) {
        return;
    }
    for (int j = 0; j < JOINTS; j++) {
        now.left[j] = now.keeps && j >= CARRIES ? 0.0f : within(now.left[j] + way[j] * part - (float) (to[j] - target[j]), 1.0f);
        target[j] = to[j];
    }
    if (now.keeps) {
        now.points = points;
    }
}
