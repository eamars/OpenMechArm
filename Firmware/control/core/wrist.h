// The wrist turns so that the tool points where it pointed while the first three joints move, for the arm led by hand (led.h). Where the wrist stands straight it cannot do that, nor at a joint's limit, nor against a push that its
// motors cannot hold: there the direction gives way, and the tool keeps the one it has then.
#pragma once
#include <stdint.h>

#define CARRIES 3                                                   // the joints before the wrist

typedef struct {
    float is[3][3];                                                 // three arrows that turn with the tool, in the bench's frame
} direction_t;

void wrist_points(const int32_t *stands, direction_t *points);      // where the tool points as the arm stands
void wrist_shares(const int32_t *stands, float *felt);              // what is felt in the first three joints then: what moves the tool without turning it. A hand that only turns the tool moves none of them
void wrist_goes(const int32_t *stands, const float *answers, float *speed);     // rad/s of the first three joints that take the wrist's centre where it is pushed, equally fast every way, for the N·m that they answer to
void wrist_yields(const int32_t *stands, const float *way, direction_t *points);        // the tool turns as the wrist's joints give way by themselves, pulses
void wrist_follows(const int32_t *from, int32_t *to, direction_t *points);      // `to` has the first three joints and gets the others; `points` is where the tool is to point, and does afterwards
