// The control board's one job: six joints do together what they are told, or stand on their brakes. docs/developments_plans/ADR-002-software_stack says why it is so.
//
// The chip's layer calls all of this from one task: control_cycle() every PERIOD_MS, control_frame() for each frame heard, control_sent() for each of ours
// that got through. Everything else is asked by the computer, through link.h. What the states and the reasons mean: arm/buses.toml, [says] and [why].
#pragma once
#include "path.h"
#include "port.h"
#include "said.h"

typedef struct {
    int32_t state, why, joint, detail;          // joint: counted from 0; -1 when it is about none. WHY_LINE: it is the line; WHY_KNOCK, WHY_HOT, WHY_NO_WARMTH, WHY_BOARD: it is one of our own boards. detail of WHY_TOOL: how the tool is
    int32_t ahead, moves;                       // points of path in hand; whether it follows them now
    int32_t led;                                // a led_t: whether it gives way to a hand
    int32_t strangers;                          // frames nobody should have sent
    int32_t left_out;                           // cycles a line had no room for
    int32_t box;                                // a box_t: what the power box says
    int32_t dead;                               // the lines on which nothing gets through, one bit each (Firmware/shared/lines.h)
    bool touched;                               // the path that ends at a touch has felt it; joint_is[].touched is where they stood
    int32_t cycle;                              // since it started; the sync on our own line carries it, from 1 to SYNC_NUMBERS and over again
    struct {
        int32_t angle, target;                  // pulses
        int32_t torque, status, fault, motor_warm, drive_warm;
        int32_t index, sub, wanted, found;      // the setting it was at when it failed
        int32_t touched;                        // pulses
        int32_t zero;                           // a zero_t: whether it stands where it says
        int32_t number, raw, turned;            // which joint it is, its raw zero, and by how much it stood elsewhere when it woke
    } joint_is[6];
} report_t;

void control_start(void);
void control_cycle(void);
void control_frame(int line, const frame_t *frame);
void control_sent(int line);

bool control_set_up(void);                      // from ASLEEP, READY or STOPPED: this is also how a fault is reset. false: not now, or the power box does not say "go"
bool control_zero(int j);                       // from READY only: this joint's zero pin is in, so where it stands is its zero from now on. It keeps that, starts anew and is set up again: some 4 s, SETTING_UP. false: not now
bool control_brake(int j, bool held);           // open while this is asked again and again; less than 0 shuts it at once. held: a person says that somebody holds the arm
bool control_ready(void);                       // set up, and on its brakes
bool control_stops(void);                       // joints are slowing down, and send current back into the 48 V
bool control_ours(int j, uint32_t number, int32_t raw);     // from READY only: a person says that this joint, turned without power or new to this board, still has its zero. false: it needs its pin
bool control_doubt(int j);                      // from READY only: a person wants this joint's zero pin to show again where its zero is. No job runs before that. false: not now
asked_t control_switch_on(bool weak);           // from READY only. ASKED_IN_DOUBT: gravity does not bear out where the shoulder says it stands, or a joint's zero pin has to show first where its zero is (zeros.h).
                                                // weak: a person wants it all the same
void control_stop(why_t why);                   // always
bool control_gates(bool yes);                   // no: nothing of this board reaches the lines. The watch tries this at every start. false: the arm is on
bool control_tool(const int32_t *tip, int kind);        // the tool the paths are for from now on, 0 = none, and where its tip is, for the speed rule. What is left of a path is
                                                        // forgotten. false: the arm moves, or another tool is on
bool control_at_holder(bool yes);               // yes: the arm stands at a tool's holder. Until the tool face is HOLDER_NEAR away its lock ring may be open, and no path counts as tested. false: the arm moves,
                                                // or a tool hangs on it with its ring open, and it is not near the place where this was said before
bool control_lock(int32_t way);                 // way: a lock_t. J6 gets the torque that opens the tool's lock, or that shuts it, for a while, and no other joint goes anywhere until it says that it is gone.
                                                // false: the arm moves, has a path in hand, or is at no holder
bool control_soon(bool yes);                    // the arm is about to move by itself: the lights say so until it does. false: it moves, or is not ready
bool control_lead(int32_t how);                 // how: a lead_t. From now on the arm gives way to a hand that pushes at the tool, until it is asked no more, or is not told its weight. false: it is not on, moves, is at a holder, or a joint may stand elsewhere than it says
void control_weights(const int32_t *holds);     // for that: led.h
bool control_limits(int j, int32_t forth, int32_t back);    // this joint pushes no harder than this from now on, until the arm is set up again: millionths of what its motor is rated for, 0 = as the rule has it.
                                                        // It never gets more than the rule gives. false: nothing is known of the joints yet
path_answer_t control_path(const int32_t *point, bool tested, bool last, until_t until, int *joint);     // the next point, one for each cycle. The first one is where the arm stands, or next to it
bool control_forget_path(void);                 // once the arm stands: the next path begins from here
void control_tell(report_t *report);
