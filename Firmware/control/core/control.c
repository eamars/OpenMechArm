#include "control.h"

#include <string.h>

#include "boards.h"
#include "described.h"
#include "gravity.h"
#include "joints.h"
#include "limits.h"
#include "lines.h"
#include "rule.h"
#include "tool.h"

#define STUCK_CYCLES 5                          // so long nothing gets through on a line, and it counts as broken
#define STEP_CYCLES 100                         // so long all joints may take for each step of switching on
#define NOBODY (-1)

// control words, and what the status word says to them (CiA 402)
enum { WORD_RESET = 0x80, WORD_SHUT_DOWN = 0x06, WORD_OFF = 0x07, WORD_ON = 0x0F };
#define STATUS_MASK 0x6F
#define IS_ON 0x27
#define IS_SLOWING_ON_A_FAULT(status) (((status) & 0x4F) == 0x0F)

static const struct {
    uint8_t word, mask, status;
} SWITCH_ON[] = {{WORD_RESET, 0x4F, 0x40}, {WORD_SHUT_DOWN, STATUS_MASK, 0x21}, {WORD_OFF, STATUS_MASK, 0x23}, {WORD_ON, STATUS_MASK, IS_ON}};
#define GATES_TRIED_MS 1000                     // the watch looks whether anything comes through gates that are shut: so there has to be something. A step of it takes some 50 ms
#define STEPS_ON (int) (sizeof SWITCH_ON / sizeof SWITCH_ON[0])

_Static_assert(JOINTS == 6, "report_t has room for six joints");
_Static_assert(LINES <= LINES_MOST, "lines.c has room for them");

static struct {
    state_t state;
    why_t why;
    int joint, detail;
    uint8_t word;                               // 0: the joints are told nothing
    int step, waited;                           // of switching on
    int32_t target[JOINTS];
    unsigned cycle;
    int strangers, left_out;
    bool counted[OWN_BOARDS];                   // the boards that have been there since the arm was switched on
    int warmth[OWN_BOARDS];                     // and their temperature sensors that have given a value since
    why_t halts;                                // the arm comes to a stand on its path because of this, and because of that board
    int halts_for, halts_detail;
} now;

void control_start(void) {
    memset(&now, 0, sizeof now);
    now.joint = NOBODY;
    lines_start(LINES);
    joints_start();
    gravity_start();
    limits_start();
    boards_start();
    tool_start();
    rule_tool((const int32_t[3]) {0});
    path_start(now.target);
    port_gates(true);
}

// The first reason stays. Before the drives are on there is nothing to slow down
static void stop(why_t why, int joint, int detail) {
    if (now.state == STOPPING || now.state == STOPPED) {
        return;
    }
    now.why = why;
    now.joint = joint;
    now.detail = detail;
    bool driven = now.state == SWITCHING_ON || now.state == ON;
    now.word = driven ? WORD_OFF : 0;
    now.state = driven ? STOPPING : STOPPED;
}

static void say_to_all(uint16_t id, uint8_t size, const uint8_t *data) {
    for (int line = 0; line < LINES; line++) {
        lines_say(line, id, size, data);
    }
}

static void put(uint8_t *to, int32_t value) {
    for (int i = 0; i < 4; i++) {
        to[i] = (uint8_t) ((uint32_t) value >> (8 * i));
    }
}

static void start_the_round(void) {
    const uint8_t start[2] = {0x01, 0x00};      // CANopen's NMT: every node goes operational
    for (int line = 0; line < LINES; line++) {
        if (line != OWN_LINE) {
            lines_say(line, 0x000, 2, start);
        }
    }
    joints_listen();
}

// Every cycle: the beat for all joints, and to each its word and its target
static void round_of_frames(void) {
    for (int line = 0; line < LINES; line++) {
        if (line == OWN_LINE) {
            continue;                           // boards.c looks after it
        }
        if (lines_waiting(line) > 2) {          // the last round is not through: this one would only come later still
            now.left_out++;
            continue;
        }
        lines_say(line, 0x080, 0, NULL);
        for (int j = 0; j < JOINTS; j++) {
            if (JOINT[j].line == line && (now.cycle + (unsigned) j) % LIMITS_EVERY == 0) {
                int32_t forth, back;
                uint8_t data[LIMITS_SIZE] = {0};
                limits_told(j, &forth, &back);
                put(data + MOST_FORWARDS_AT, forth);
                put(data + MOST_BACKWARDS_AT, back);
                lines_say(line, LIMITS_ID + JOINT[j].node, LIMITS_SIZE, data);
            }
        }
        for (int j = 0; now.word != 0 && j < JOINTS; j++) {
            if (JOINT[j].line == line) {
                uint8_t data[COMMAND_SIZE] = {0};
                data[CONTROL_WORD_AT] = now.word;
                put(data + TARGET_ANGLE_AT, now.target[j]);
                lines_say(line, COMMAND_ID + JOINT[j].node, COMMAND_SIZE, data);
            }
        }
    }
}

static void set_up_ends(void) {
    static const why_t WHY[] = {[SET_UP_SILENT] = WHY_NO_ANSWER, [SET_UP_REFUSED] = WHY_REFUSED, [SET_UP_WRONG] = WHY_WRONG};
    for (int j = 0; j < JOINTS; j++) {
        if (joints[j].set_up != SET_UP_DONE) {
            stop(WHY[joints[j].set_up], j, joints[j].index);
            return;
        }
    }
    now.state = LOOKING;
    start_the_round();
}

static void look_at_the_joints(void) {
    for (int j = 0; j < JOINTS; j++) {
        bool driven = now.state == ON || (now.state == SWITCHING_ON && now.step == STEPS_ON);
        if (joints[j].missed > MISSES && lines_stuck(JOINT[j].line) >= MISSES) {
            stop(WHY_LINE, JOINT[j].line, 0);           // it is not the joint: nothing of ours gets through there either
        } else if (joints[j].missed > MISSES) {
            stop(WHY_SILENT, j, 0);
        } else if (joints[j].fault && (driven || now.step > 1)) {
            stop(WHY_FAULT, j, joints[j].fault);
        } else if (driven && joints[j].seen && (joints[j].status & STATUS_MASK) != IS_ON) {
            stop(WHY_LET_GO, j, joints[j].status);
        }
    }
    if (limits_wrong() != NOBODY) {
        stop(WHY_LIMIT, limits_wrong(), 0);
    }
    int degrees;
    if (gravity_slipped(&degrees)) {
        stop(WHY_ZERO, GRAVITY_JOINT, degrees);
    }
}

// A knock stops the arm at once, when it moves: while it stands, it is a brake that opens, or somebody who touches it. A board that falls silent, is too hot, or
// cannot tell any more how warm it is, does not: the arm comes to a stand on its path first. What was missing already when it was switched on it goes without
static void look_at_the_boards(void) {
    for (int b = 0; b < OWN_BOARDS; b++) {
        if (boards[b].struck) {
            boards[b].struck = false;
            if (now.state == ON && path_moves()) {
                stop(WHY_KNOCK, b, boards[b].detail);
            }
        }
        bool there = boards[b].state == BOARD_THERE;
        int gone = there ? now.warmth[b] & ~boards[b].warmth : 0;
        now.warmth[b] |= there ? boards[b].warmth : 0;
        now.counted[b] = there || (now.counted[b] && b != AT_TOOL);     // a tool may lose its power on purpose: look_at_the_tool() knows
        if (now.halts != WHY_NOTHING) {
            continue;
        } else if (there && boards[b].alarm == ALARM_HOT) {
            now.halts = WHY_HOT;
            now.halts_for = b;
            now.halts_detail = boards[b].detail;
        } else if (gone) {
            now.halts = WHY_NO_WARMTH;
            now.halts_for = b;
            now.halts_detail = gone;
        } else if (now.counted[b] && !there) {
            now.halts = lines_dead(OWN_LINE) ? WHY_LINE : WHY_BOARD;
            now.halts_for = lines_dead(OWN_LINE) ? OWN_LINE : b;
            now.halts_detail = 0;
        }
    }
}

// A tool that comes loose, or is another one than the path was made for, brings the arm to a stand on its path as well. While the arm stands it may be changed, and
// while its lock ring is turned it has to come loose
static void look_at_the_tool(void) {
    if (!limits_locked() && now.state == ON && now.halts == WHY_NOTHING && path_moves() && !tool_fits()) {
        now.halts = WHY_TOOL;
        now.halts_for = NOBODY;
        now.halts_detail = tool.state;
    }
}

static void halt_further(void) {
    if (now.halts != WHY_NOTHING) {
        path_halt();
        if (now.halts == WHY_TOOL && !tool_fits()) {
            now.halts_detail = tool.state;                      // its 24 V go at once, and why they went is known a moment later
        }
        if (!path_moves()) {
            stop(now.halts, now.halts_for, now.halts_detail);
        }
    }
}

static void switch_on_further(void) {
    now.waited++;
    if (now.step == STEPS_ON) {                 // the drives are on, and the brakes open
        if (now.waited > BRAKE_OPENS_CYCLES + STEP_CYCLES / 2) {
            now.state = ON;
            path_start(now.target);
        }
        return;
    }
    for (int j = 0; j < JOINTS; j++) {
        if ((joints[j].status & SWITCH_ON[now.step].mask) != SWITCH_ON[now.step].status) {
            if (now.waited > STEP_CYCLES) {
                stop(joints[j].fault ? WHY_FAULT : WHY_NOT_ON, j, joints[j].fault ? joints[j].fault : joints[j].status);
            }
            return;
        }
    }
    if (!limits_in_force()) {
        return;                                 // look_at_the_joints() knows how long that may take
    }
    now.waited = 0;
    if (++now.step < STEPS_ON) {
        now.word = SWITCH_ON[now.step].word;
    }
}

static bool all_stand(void) {
    for (int j = 0; j < JOINTS; j++) {
        bool driven = (joints[j].status & STATUS_MASK) == IS_ON || IS_SLOWING_ON_A_FAULT(joints[j].status);
        if (driven && joints[j].missed <= MISSES) {
            return false;
        }
    }
    return true;
}

// What the lights of all boards show
static look_t look(void) {
    switch (now.state) {
    case ON:
        return path_moves() ? LOOK_MOVES : LOOK_STANDS;
    case SWITCHING_ON:
        return LOOK_STANDS;
    case STOPPING:
    case STOPPED:
        return now.why == WHY_ASKED ? LOOK_WAITS : LOOK_FAULT;
    default:
        return LOOK_RESTS;
    }
}

void control_cycle(void) {
    now.cycle++;
    lines_tick(now.cycle * PERIOD_MS);
    boards_cycle(now.cycle, look());
    tool_cycle();
    joints_cycle();
    for (int line = 0; line < LINES; line++) {
        bool stuck = lines_stuck(line) >= STUCK_CYCLES;
        if (stuck) {
            lines_drop(line);                   // or old targets would go out when it is whole again
        }
        if ((stuck || lines_dead(line)) && now.state != ASLEEP && now.state != SETTING_UP && line != OWN_LINE) {
            stop(WHY_LINE, line, 0);
        }
    }
    if (now.cycle % HEARTBEAT_CYCLES == 0) {
        const uint8_t operational = 0x05;
        say_to_all(0x700 + OUR_NODE, 1, &operational);
    }
    if (now.state != ASLEEP && now.state != SETTING_UP) {
        gravity_cycle();
        limits_cycle(now.state == ON);
    }
    switch (now.state) {
    case ASLEEP:
        return;
    case SETTING_UP:
        if (!joints_set_up_runs()) {
            set_up_ends();
        }
        return;
    case LOOKING:
    case READY:
        look_at_the_joints();
        if (now.state == LOOKING && !gravity_waits()) {
            now.state = READY;
        }
        break;
    case SWITCHING_ON:
        look_at_the_joints();
        look_at_the_boards();
        halt_further();
        if (now.state == SWITCHING_ON) {
            switch_on_further();
        }
        break;
    case ON:
        look_at_the_joints();
        look_at_the_boards();
        look_at_the_tool();
        halt_further();
        if (now.state == ON) {
            path_cycle(now.target);
        }
        break;
    case STOPPING:
        if (all_stand()) {
            now.state = STOPPED;
        }
        break;
    case STOPPED:
        break;
    }
    round_of_frames();
}

void control_frame(int line, const frame_t *frame) {
    lines_heard(line);
    if (!(line == OWN_LINE ? boards_hear(frame) : joints_hear(frame))) {
        now.strangers++;
    }
}

void control_sent(int line) {
    lines_sent(line);
}

bool control_set_up(void) {
    if (now.state != ASLEEP && now.state != READY && now.state != STOPPED) {
        return false;
    }
    now.state = SETTING_UP;
    now.why = WHY_NOTHING;
    now.joint = NOBODY;
    now.detail = now.step = now.word = 0;
    gravity_start();
    limits_start();
    joints_set_up();
    return true;
}

asked_t control_switch_on(bool weak) {
    if (now.state != READY) {
        return ASKED_NOT_NOW;
    }
    for (int j = 0; j < JOINTS; j++) {
        if (!joints[j].seen) {
            return ASKED_NOT_NOW;
        }
    }
    if (gravity_says() != ZERO_AGREES && !weak) {
        return ASKED_IN_DOUBT;                  // the shoulder would be too weak to hold the arm in every pose
    }
    for (int j = 0; j < JOINTS; j++) {
        now.target[j] = joints[j].angle;        // it is told to stand where it stands, or it would run to its last target
        joints[j].fault = 0;
    }
    for (int b = 0; b < OWN_BOARDS; b++) {
        now.counted[b] = boards[b].state == BOARD_THERE;
        now.warmth[b] = now.counted[b] ? boards[b].warmth : 0;
    }
    now.halts = WHY_NOTHING;
    now.state = SWITCHING_ON;
    now.step = now.waited = 0;
    now.word = SWITCH_ON[0].word;
    return ASKED_DONE;
}

void control_stop(why_t why) {
    stop(why, NOBODY, 0);
}

bool control_gates(bool yes) {
    if (now.state == SWITCHING_ON || now.state == ON || now.state == STOPPING) {
        return false;
    }
    port_gates(yes);
    lines_go_on(GATES_TRIED_MS);
    return true;
}

bool control_tool(const int32_t *tip, int kind) {
    if (path_moves() || !tool_tell(kind)) {
        return false;
    }
    rule_tool(tip);
    path_start(now.target);
    return true;
}

bool control_lock(bool yes) {
    if (yes && (now.state != ON || path_moves() || path_ahead() > 0)) {
        return false;
    }
    limits_lock(yes);
    return true;
}

path_answer_t control_path(const int32_t *point, bool tested, bool last, int *joint) {
    *joint = NOBODY;
    if (now.state != ON) {
        return PATH_NOT_NOW;
    }
    if (limits_locked()) {
        for (int j = 0; j < JOINTS; j++) {
            if (j != LOCK_JOINT && point[j] != now.target[j]) {
                return PATH_NOT_NOW;            // a tool that is stuck would be twisted off its balls: first the lock's joint has to say that it is weak again
            }
        }
        return path_add(point, tested, last, joint);
    }
    return tool_fits() ? path_add(point, tested, last, joint) : PATH_OTHER_TOOL;
}

bool control_forget_path(void) {
    if (now.state != ON || path_moves()) {
        return false;
    }
    path_start(now.target);
    return true;
}

void control_tell(report_t *report) {
    *report = (report_t) {.state = now.state, .why = now.why, .joint = now.joint, .detail = now.detail, .ahead = path_ahead(), .moves = path_moves(),
                          .strangers = now.strangers, .left_out = now.left_out, .cycle = (int32_t) now.cycle};
    for (int line = 0; line < LINES; line++) {
        report->dead |= lines_dead(line) << line;
    }
    for (int j = 0; j < JOINTS; j++) {
        report->joint_is[j].angle = joints[j].angle;
        report->joint_is[j].target = now.target[j];
        report->joint_is[j].torque = joints[j].torque;
        report->joint_is[j].status = joints[j].status;
        report->joint_is[j].fault = joints[j].fault;
        report->joint_is[j].motor_warm = joints[j].motor_warm;
        report->joint_is[j].drive_warm = joints[j].drive_warm;
        report->joint_is[j].volts = joints[j].volts;
        report->joint_is[j].index = joints[j].index;
        report->joint_is[j].sub = joints[j].sub;
        report->joint_is[j].wanted = (int32_t) joints[j].wanted;
        report->joint_is[j].found = (int32_t) joints[j].found;
        report->joint_is[j].zero = j == GRAVITY_JOINT ? gravity_says() : ZERO_NOT_LOOKED_AT;
    }
}
