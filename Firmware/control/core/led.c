#include "led.h"

#include <math.h>
#include <stdlib.h>
#include <string.h>

#include "described.h"
#include "rule.h"
#include "wrist.h"

#define RADIANS (6.283185307f / PULSES)
#define SECONDS (PERIOD_MS / 1000.0f)

static struct {
    led_t says;
    int silent, stood;                          // cycles since it last heard of the weight; and those it has stood to find out what it feels at rest
    int32_t holds[JOINTS];
    float rest[JOINTS];                         // N·m felt with nobody pushing
    float once[JOINTS], twice[JOINTS];          // what is felt, smoothed
    float left[JOINTS];                         // pulses of the way that no whole one has come of yet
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
        return beyond(now.twice[j], LED[j].dead);
    }
    float all = 0.0f;
    for (int k = 0; k < CARRIES; k++) {
        all += now.twice[k] * now.twice[k] / (LED[k].dead * LED[k].dead);
    }
    return all > 1.0f ? now.twice[j] * (1.0f - 1.0f / sqrtf(all)) : 0.0f;
}

// How far the joint would go in this cycle, pulses, when so much is felt. A wrist that holds the tool's direction gives way only where a push is more than its motor holds: it is not sent further ahead of where it is
static float gives_way(int j, float felt, int32_t target) {
    if (now.keeps && j >= CARRIES) {
        return within(beyond((float) (joints[j].angle - target), (float) LAG[j] / 8.0f), LED_STEP);
    }
    float speed = answers(j) / LED[j].drag + (LED[j].direct > 0.0f ? (felt - now.once[j]) / LED[j].direct : 0.0f);
    return within(speed * SECONDS / RADIANS, LED_STEP);
}

// At its limit it stops. One that was found past it may come back
static int32_t in_its_travel(int j, int32_t from, int32_t to) {
    int32_t low = from < JOINT[j].low ? from : JOINT[j].low, high = from > JOINT[j].high ? from : JOINT[j].high;
    return to < low ? low : to > high ? high : to;
}

// Where all joints go when those that give way go this part of their way. The part that would be slow enough for all of them
static float step(const int32_t *from, const float *way, float part, int32_t *to, direction_t *points) {
    for (int j = 0; j < (now.keeps ? CARRIES : JOINTS); j++) {
        to[j] = in_its_travel(j, from[j], from[j] + (int32_t) lroundf(now.left[j] + way[j] * part));
    }
    float turns = 0.0f;
    if (now.keeps) {
        float yields[JOINTS];
        for (int j = CARRIES; j < JOINTS; j++) {
            yields[j] = way[j] * part;
        }
        *points = now.points;
        wrist_yields(from, yields, points);
        wrist_follows(from, to, points);
        for (int j = CARRIES; j < JOINTS; j++) {
            turns = fmaxf(turns, fabsf((float) (to[j] - from[j])));
        }
    }
    float far = rule_goes(to);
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
        felt[j] = feels(j) - within(now.rest[j], LED[j].dead * LED_LEANED);
    }
    if (now.keeps) {
        wrist_shares(target, felt);
    }
    for (int j = 0; j < JOINTS; j++) {
        smooths(j, felt[j]);
    }
    for (int j = 0; j < JOINTS; j++) {
        way[j] = gives_way(j, felt[j], target[j]);
    }
    float part = step(target, way, 1.0f, to, &points);
    if (part < 1.0f) {
        step(target, way, part, to, &points);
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
