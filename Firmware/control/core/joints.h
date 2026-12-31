// EYOU's joints: writing and reading their settings, and what they say of themselves.
#pragma once
#include "port.h"

typedef struct {
    uint8_t node, line;
    int32_t low, high;          // turning limits, pulses
    int32_t step;               // the furthest it may be sent in one cycle, pulses
} joint_about_t;

typedef struct {
    uint32_t forth, back;       // how hard it may push with its angle rising, and falling. This is what it wakes with
    uint32_t strong;            // falling, in front of `front`
    uint32_t lock, shut;        // while it opens the tool's lock, and while it shuts it. 0 = it never does
    int32_t front, behind;      // pulses: from `front` on it is given `strong`, and at `behind` it is taken back
    int32_t at_latest;          // and by here it has to be back
} push_about_t;

// CHECK: read back as well. SHARE: that, in millionths of the motor's rated current, which the joint is asked for. NEAR: only read, and it may be so far from 0. KEEP: written, and may take long. TELL: only read, for zeros.c, and it may refuse. PAUSE: nothing is said for so many ms
typedef enum { WRITE, CHECK, SHARE, NEAR, KEEP, TELL, PAUSE } how_t;

typedef struct {
    uint16_t index;
    uint8_t sub, size, how;
    uint32_t value;
} step_t;

typedef enum { SET_UP_RUNS, SET_UP_DONE, SET_UP_SILENT, SET_UP_REFUSED, SET_UP_WRONG } set_up_t;

typedef struct {
    set_up_t set_up;
    uint16_t index;             // the setting it is at, or the one it failed at
    uint8_t sub;
    uint32_t wanted, found;     // found: what was read back, or why it was refused
    bool seen;                  // it has said where it stands since it was last started
    int missed;                 // cycles since it last did
    uint16_t status, fault;
    int32_t angle;              // pulses, in the turn that its travel lies in
    int32_t went;               // since it said so before
    int32_t least, most;        // where it is looked for when it wakes (zeros.c)
    bool counted;               // since it last woke it has said where it stands, and it is known which turn it counts in
    bool anew;                  // that was just now, or it has just told of itself: zeros.c looks at it and takes this back
    int32_t turns;              // pulses, whole turns: its angle is so much more than it says itself (turns.h)
    int16_t torque;             // thousandths of what its motor is rated for
    int32_t motor_warm, drive_warm;     // °C
    int32_t wound;              // pulses by which the push in its gear winds it up: its motor's side less its angle
    uint32_t rated;             // mA, what its motor is rated for
    int32_t may_forth, may_back;        // mA: how hard it may push, as it says itself
    bool said_limits;           // just now
    bool woke;                  // it has started anew since it was last told to
    uint32_t number;            // which joint it is, made of its own four. 0: it does not tell
    int32_t raw;                // pulses within one turn: what its sensor counts less its angle
} joint_t;

extern joint_t joints[];

void joints_start(void);
void joints_set_up(void);       // begins with all of them at once
bool joints_set_up_runs(void);
void joints_take_zero(int j);   // where it stands on its brake is its zero, and it keeps that with all its settings as they are. Runs and ends as a set-up does
void joints_open_brake(int j);  // its drive is off. Both run and end as a set-up does, and a set-up shuts it as well
void joints_shut_brake(int j);
void joints_wake(int j);        // it starts anew, as if its power had gone and come
void joints_cycle(void);
bool joints_hear(const frame_t *frame);     // false: nothing a joint should have said
void joints_listen(void);       // from now on each has to say where it stands
uint32_t joints_share(int j, uint32_t millionths);          // of its motor's rated current, mA
