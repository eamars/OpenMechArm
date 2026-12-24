// The control board's one job: six joints do together what they are told, or stand on their brakes. docs/developments_plans/ADR-002-software_stack says why it is so.
//
// The chip's layer calls all of this from one task: control_cycle() every PERIOD_MS, control_frame() for each frame heard, control_sent() for each of ours
// that got through. Everything else is asked by the computer.
#pragma once
#include "path.h"
#include "port.h"

typedef enum {
    ASLEEP,             // nothing is known of the joints
    SETTING_UP,         // each joint's settings are written and read back
    READY,              // all six are as they have to be, on their brakes, and say where they stand
    SWITCHING_ON,
    ON,                 // the drives hold the arm, and follow a path when there is one
    STOPPING,           // each joint slows down and shuts its brake
    STOPPED             // nothing moves until the joints are set up again, on purpose
} state_t;

typedef enum {
    WHY_NOTHING, WHY_ASKED,
    WHY_NO_ANSWER,      // a joint does not answer when it is set up
    WHY_REFUSED,        // it does not take a setting
    WHY_WRONG,          // it says it took the setting, and has another value
    WHY_FAULT,          // a joint reports a fault. detail: its code
    WHY_SILENT,         // a joint does not say any more where it stands
    WHY_LET_GO,         // a joint is no longer driven, without a fault. detail: its status word
    WHY_NOT_ON,         // a joint does not switch on. detail: its status word
    WHY_LINE            // nothing gets through on a line. joint: the line
} why_t;

typedef struct {
    int32_t state, why, joint, detail;          // joint: counted from 0; -1 when it is about none
    int32_t ahead, moves;                       // points of path in hand; whether it follows them now
    int32_t strangers;                          // frames nobody should have sent
    int32_t left_out;                           // cycles a line had no room for
    struct {
        int32_t angle, target;                  // pulses
        int32_t torque, status, fault, motor_warm, drive_warm, volts;
        int32_t index, sub, wanted, found;      // the setting it was at when it failed
    } joint_is[6];
} report_t;

void control_start(void);
void control_cycle(void);
void control_frame(int line, const frame_t *frame);
void control_sent(int line);

bool control_set_up(void);                      // from ASLEEP, READY or STOPPED: this is also how a fault is reset. false: not now
bool control_switch_on(void);                   // from READY only
void control_stop(void);                        // always
path_answer_t control_path(const int32_t *point, bool last, int *joint);    // the next point, one for each cycle. The first one is where the arm stands, or next to it
bool control_forget_path(void);                 // once the arm stands: the next path begins from here
void control_tell(report_t *report);
