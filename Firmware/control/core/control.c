#include "control.h"

#include <stdlib.h>
#include <string.h>

#include "boards.h"
#include "box.h"
#include "described.h"
#include "gravity.h"
#include "joints.h"
#include "led.h"
#include "limits.h"
#include "lines.h"
#include "rule.h"
#include "sending.h"
#include "tool.h"
#include "zeros.h"

#define STUCK_CYCLES 5                          // so long nothing gets through on a line, and it counts as broken
#define BRAKE_OPEN_CYCLES (BRAKE_OPEN_MS / PERIOD_MS)
#define STEP_CYCLES 100                         // so long all joints may take for each step of switching on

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
    bool soon;                                  // it is about to move by itself, and its lights say so
    bool at_holder, placed;                     // the arm is at a tool's holder, as the computer says; and it has said so once: where that was is kept, also over a stop
    until_t until;                              // what the path ends at
    int feels;                                  // cycles it has felt that
    bool touched, sure;                         // it is there; the arm has come to a stand since, and it still is. And where the joints stood when it was first felt
    int32_t touched_at[JOINTS];
    int32_t rests[JOINTS];                      // how hard they pushed as the path began
    enum { NO_ZERO, SETS_UP, TAKES, KEEPS, WAKES, SETS_UP_AGAIN } zero;     // how far a joint is with its new zero, while SETTING_UP; which one, and for how many cycles
    int zero_of, zero_for;
    int brake, left;                            // the joint whose brake a person has open, or NOBODY; cycles until it shuts unless they ask again
    int shuts;                                  // the one that has not said yet that it is shut again
} now;

// What is left of a path is forgotten, and the next one begins from here
static void new_path(void) {
    path_start(now.target);
    now.until = UNTIL_NOTHING;
    now.touched = now.sure = false;
}

void control_start(void) {
    memset(&now, 0, sizeof now);
    now.joint = now.shuts = NOBODY;
    lines_start(LINES);
    box_start();
    joints_start();
    gravity_start();
    zeros_start();
    limits_start();
    boards_start();
    sending_start();
    tool_start();
    led_end();
    rule_tool((const int32_t[3]) {0});
    path_start(now.target);
    port_gates(true);
    for (int j = 0; j < JOINTS; j++) {
        joints_shut_brake(j);                   // this program may have gone while a person had one open
    }
}

// The first reason stays. Before the drives are on there is nothing to slow down
static void stop(why_t why, int joint, int detail) {
    if (now.state == STOPPING || now.state == STOPPED) {
        return;
    }
    led_end();
    if (now.state == BRAKE_OPEN) {
        now.shuts = now.brake;
        joints_shut_brake(now.brake);
    }
    now.at_holder = false;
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
                put(data + TARGET_ANGLE_AT, now.target[j] - joints[j].turns);
                lines_say(line, COMMAND_ID + JOINT[j].node, COMMAND_SIZE, data);
            }
        }
    }
}

static int degrees(int32_t angle) {
    return (int) (((int64_t) angle * 720 / PULSES + (angle < 0 ? -1 : 1)) / 2);
}

static void to_the_zero(int step) {
    now.zero = step;
    now.zero_for = 0;
}

// Where the joint stands becomes its zero. It keeps all its settings together with that, and wakes with them until it is set up: so it is given them first, which are the weak ones. Then it starts
// anew, as nobody would know otherwise what it has really kept. True: it is through, and set up like the others
static bool zero_further(void) {
    now.zero_for++;
    switch (now.zero) {
    case SETS_UP:
        zeros_forget(now.zero_of);
        joints_take_zero(now.zero_of);
        to_the_zero(TAKES);
        return false;
    case TAKES:
        to_the_zero(KEEPS);
        return false;
    case KEEPS:
        if (now.zero_for * PERIOD_MS >= KEPT_AFTER_MS) {
            joints_wake(now.zero_of);
            to_the_zero(WAKES);
        }
        return false;
    case WAKES:
        if (joints[now.zero_of].woke) {
            joints_set_up();
            to_the_zero(SETS_UP_AGAIN);
        } else if (now.zero_for * PERIOD_MS > WAKES_WITHIN_MS) {
            stop(WHY_NO_ANSWER, now.zero_of, 0);
        }
        return false;
    default:
        return true;
    }
}

static void set_up_ends(void) {
    static const why_t WHY[] = {[SET_UP_SILENT] = WHY_NO_ANSWER, [SET_UP_REFUSED] = WHY_REFUSED, [SET_UP_WRONG] = WHY_WRONG};
    for (int j = 0; j < JOINTS; j++) {
        if (joints[j].set_up == SET_UP_WRONG && now.zero == TAKES && joints[j].index == ITS_ANGLE) {
            stop(WHY_ZERO_NOT_TAKEN, j, degrees((int32_t) joints[j].found));
            return;
        }
        if (joints[j].set_up != SET_UP_DONE) {
            stop(WHY[joints[j].set_up], j, joints[j].index);
            return;
        }
    }
    if (!zero_further()) {
        return;
    }
    now.shuts = NOBODY;                         // each brake follows its drive again
    now.state = LOOKING;
    start_the_round();
}

// Before the arm is ready: a joint that has just started anew with a new zero has to say 0
static void look_at_the_zero(void) {
    const joint_t *its = &joints[now.zero_of];
    if (now.zero == NO_ZERO) {
        now.state = READY;
    } else if (its->seen && abs(its->angle) <= ZERO_NEAR) {
        zeros_shown(now.zero_of);
        now.zero = NO_ZERO;
        now.state = READY;
    } else if (its->seen) {
        stop(WHY_ZERO_NOT_TAKEN, now.zero_of, degrees(its->angle));
    }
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
    int beside;
    int slipped = gravity_slipped(&beside);
    if (slipped != NOBODY) {
        stop(WHY_ZERO, slipped, beside);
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

// Along a path, or led by a hand
static bool goes(void) {
    return path_moves() || led_says() != LED_NO;
}

static bool tool_lets_go_on(void) {
    return tool_fits() || (now.at_holder && (tool_looks_right() || tool_ring_open()));
}

// A tool that comes loose, or is another one than the path was made for, brings the arm to a stand on its path as well. While the arm stands it may be changed, and
// while its lock ring is turned it has to come loose. At its holder it may be loose; one that hangs on is not carried away from there
static void look_at_the_tool(void) {
    now.at_holder = now.at_holder && rule_at_holder(now.target);
    if (!limits_locked() && now.state == ON && now.halts == WHY_NOTHING && goes() && !tool_lets_go_on()) {
        now.halts = WHY_TOOL;
        now.halts_for = NOBODY;
        now.halts_detail = tool.state;
    }
}

static bool feels_it(until_t until) {
    switch (until) {
    case UNTIL_RING:
        return abs(joints[LOCK_JOINT].torque) >= RING_END[limits_lock_way()];
    case UNTIL_PROBE:
        return tool.touches;
    case UNTIL_TOOL:
        for (int j = 0; j < JOINTS; j++) {
            if (IN_THE_WAY[j] != 0 && abs(joints[j].torque - now.rests[j]) >= IN_THE_WAY[j]) {
                return true;
            }
        }
        return tool.state != TOOL_NONE;
    case UNTIL_BEHIND:
        for (int j = 0; j < JOINTS; j++) {
            if (abs(now.target[j] - joints[j].angle) > LEFT_BEHIND) {
                return true;
            }
        }
        return false;
    default:
        return false;
    }
}

// A path that ends at a touch: the arm comes to a stand along it, and stays on. The probe's contact is taken at its first word, as each ms counts; when it is shut again as
// the arm stands, which has gone on pressing, it was none, and the search goes on
static void look_for_the_touch(void) {
    if (!now.touched) {
        now.feels = path_moves() && feels_it(now.until) ? now.feels + 1 : 0;
        now.touched = now.feels >= (now.until == UNTIL_PROBE || (now.until == UNTIL_TOOL && tool.state != TOOL_NONE) ? 1 : TOUCH_CYCLES);
        for (int j = 0; now.touched && j < JOINTS; j++) {
            now.touched_at[j] = joints[j].angle;
        }
    }
    if (now.touched && path_moves()) {
        path_halt();
    } else if (now.touched && !now.sure) {
        now.sure = now.until != UNTIL_PROBE || tool.touches;
        now.touched = now.sure;
        now.feels = 0;
        if (now.sure) {
            path_start(now.target);
        } else {
            path_go_on();
        }
    }
}

static void halt_further(void) {
    if (now.halts != WHY_NOTHING) {
        led_end();
        path_halt();
        if (now.halts == WHY_TOOL && !tool_fits()) {
            now.halts_detail = tool.state;                      // its supply goes at once, and why they went is known a moment later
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
            new_path();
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

// A joint that a person turns by hand is on nothing but that hand. Whatever ends this shuts the brake, and the arm has to be set up anew: it stands elsewhere
static void brake_further(void) {
    int j = now.brake;
    if (joints[j].missed > MISSES) {
        stop(WHY_SILENT, j, 0);
    } else if (joints[j].set_up != SET_UP_RUNS && joints[j].set_up != SET_UP_DONE) {
        stop(WHY_REFUSED, j, joints[j].index);
    } else if (--now.left <= 0) {
        stop(WHY_BRAKE, j, 0);
    }
}

static void shut_further(void) {
    if (joints[now.shuts].set_up == SET_UP_DONE) {
        now.why = now.why == WHY_BRAKE_STAYS_OPEN ? WHY_BRAKE : now.why;
        now.shuts = NOBODY;
    } else if (joints[now.shuts].set_up != SET_UP_RUNS) {
        if (box == BOX_GO) {
            now.why = WHY_BRAKE_STAYS_OPEN;
            now.joint = now.shuts;
        }
        joints_shut_brake(now.shuts);           // and so on, until it says so or has lost its power
    }
}

// What the lights of all boards show
static look_t look(void) {
    switch (now.state) {
    case ON:
        return goes() ? LOOK_MOVES : now.soon ? LOOK_SOON : LOOK_STANDS;
    case READY:
        return now.soon ? LOOK_SOON : LOOK_RESTS;
    case SWITCHING_ON:
        return now.soon ? LOOK_SOON : LOOK_STANDS;
    case BRAKE_OPEN:
        return LOOK_STANDS;
    case STOPPING:
    case STOPPED:
        return now.why == WHY_ASKED || now.why == WHY_POWER_BOX ? LOOK_WAITS : LOOK_FAULT;
    default:
        return LOOK_RESTS;
    }
}

void control_cycle(void) {
    now.cycle++;
    lines_tick(now.cycle * PERIOD_MS);
    box_cycle();
    if (box != BOX_GO && now.state != ASLEEP) {
        stop(WHY_POWER_BOX, NOBODY, 0);
    }
    boards_cycle(now.cycle, look(), now.state == ASLEEP || now.state == READY || now.state == STOPPED);
    sending_cycle();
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
    bool driven = now.state == SWITCHING_ON || now.state == ON || now.state == STOPPING;
    int past;
    if (zeros_cycle(now.state != ASLEEP && now.state != SETTING_UP, driven, &past) && driven) {
        stop(WHY_PAST_ITS_TRAVEL, past, degrees(joints[past].angle));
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
            look_at_the_zero();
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
        look_for_the_touch();
        halt_further();
        if (now.state == ON && led_says() != LED_NO) {
            led_cycle(now.target);
            if (led_says() == LED_NO) {
                new_path();
            }
        } else if (now.state == ON) {
            path_cycle(now.target);
            now.soon = now.soon && !path_moves();
        }
        break;
    case STOPPING:
        if (all_stand()) {
            now.state = STOPPED;
        }
        break;
    case STOPPED:
        if (now.shuts != NOBODY) {
            shut_further();
        }
        break;
    case BRAKE_OPEN:
        brake_further();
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
    if (box != BOX_GO || (now.state != ASLEEP && now.state != READY && now.state != STOPPED)) {
        return false;
    }
    now.state = SETTING_UP;
    now.why = WHY_NOTHING;
    now.joint = NOBODY;
    now.detail = now.step = now.word = 0;
    now.soon = false;
    now.zero = NO_ZERO;
    gravity_start();
    limits_start();
    joints_set_up();
    return true;
}

bool control_zero(int j) {
    if (now.state != READY || j < 0 || j >= JOINTS || !control_set_up()) {
        return false;
    }
    now.zero_of = j;
    to_the_zero(SETS_UP);
    return true;
}

bool control_brake(int j, bool held) {
    if (j < 0) {
        now.left = 0;
        return true;
    }
    if (now.state == BRAKE_OPEN && now.brake == j) {
        now.left = BRAKE_OPEN_CYCLES;
        return true;
    }
    if (box != BOX_GO || (now.state != READY && now.state != STOPPED) || now.shuts != NOBODY || sending_on() || j >= JOINTS || (FALLS[j] && !held) || joints[j].missed > MISSES) {
        return false;
    }
    now.state = BRAKE_OPEN;
    now.why = WHY_NOTHING;
    now.brake = now.joint = j;
    now.detail = 0;
    now.left = BRAKE_OPEN_CYCLES;
    joints_open_brake(j);
    return true;
}

bool control_ready(void) {
    return now.state == READY;
}

bool control_stops(void) {
    return now.state == STOPPING;
}

bool control_doubt(int j) {
    if (now.state != READY || j < 0 || j >= JOINTS) {
        return false;
    }
    zeros_forget(j);
    return true;
}

bool control_ours(int j, uint32_t number, int32_t raw) {
    return now.state == READY && j >= 0 && j < JOINTS && zeros_ours(j, number, raw);
}

asked_t control_switch_on(bool weak) {
    if (now.state != READY) {
        return ASKED_NOT_NOW;
    }
    bool doubt = gravity_says(GRAVITY_JOINT) != ZERO_AGREES;    // the shoulder would be too weak to hold the arm in every pose
    for (int j = 0; j < JOINTS; j++) {
        if (!joints[j].seen) {
            return ASKED_NOT_NOW;
        }
        doubt = doubt || zeros_doubt(j) || gravity_says(j) == ZERO_IN_DOUBT;
    }
    if (doubt && !weak) {
        return ASKED_IN_DOUBT;
    }
    for (int j = 0; j < JOINTS; j++) {
        now.target[j] = joints[j].angle;        // it is told to stand where it stands, or it would run to its last target
        joints[j].fault = 0;
    }
    for (int b = 0; b < OWN_BOARDS; b++) {
        now.counted[b] = boards[b].state == BOARD_THERE;
        now.warmth[b] = now.counted[b] ? boards[b].warmth : 0;
    }
    zeros_drive();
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
    if (goes() || !tool_tell(kind, now.at_holder)) {
        return false;
    }
    rule_tool(tip);
    new_path();
    return true;
}

bool control_at_holder(bool yes) {
    if (now.state != ON || goes()) {
        return false;
    }
    if (yes && !now.at_holder) {
        if (!tool_hangs() || !now.placed) {
            rule_holder(now.target);
        } else if (!rule_at_holder(now.target)) {
            return false;                       // said again and again, it would carry a tool with its ring open anywhere. After a stop it is still the holder of before
        }
        now.placed = true;
    }
    now.at_holder = yes;
    return true;
}

bool control_lock(int32_t way) {
    if (way < LOCK_REST || way >= LOCK_WAYS || (way != LOCK_REST && (now.state != ON || !now.at_holder || path_moves() || path_ahead() > 0))) {
        return false;
    }
    limits_lock((lock_t) way);
    return true;
}

bool control_soon(bool yes) {
    if ((now.state != READY && now.state != ON) || goes()) {
        return false;
    }
    now.soon = yes;
    return true;
}

bool control_lead(int32_t how) {
    if (how == LEAD_ENDS) {
        bool was = led_says() != LED_NO;
        led_end();
        if (was) {
            new_path();
        }
        return true;
    }
    bool sure = gravity_says(GRAVITY_JOINT) == ZERO_AGREES;
    for (int j = 0; j < JOINTS; j++) {
        sure = sure && !zeros_doubt(j) && gravity_says(j) != ZERO_IN_DOUBT;
    }
    if (now.state != ON || goes() || path_ahead() > 0 || now.halts != WHY_NOTHING || now.at_holder || limits_locked() || !tool_fits() || !sure || (how != LEAD_KEEPS && how != LEAD_FREE)) {
        return false;
    }
    new_path();
    led_start(how == LEAD_KEEPS, now.target);
    return true;
}

void control_weights(const int32_t *holds) {
    led_weights(holds);
}

bool control_limits(int j, int32_t forth, int32_t back) {
    if (now.state == ASLEEP || now.state == SETTING_UP || j < 0 || j >= JOINTS || forth < 0 || back < 0) {
        return false;
    }
    limits_ask(j, forth, back);
    return true;
}

path_answer_t control_path(const int32_t *point, bool tested, bool last, until_t until, int *joint) {
    float step = until == UNTIL_PROBE ? TOUCH_STEP : tested && !now.at_holder ? ANY_STEP : UNTESTED_STEP;
    *joint = NOBODY;
    if (now.state != ON || led_says() != LED_NO) {
        return PATH_NOT_NOW;
    }
    if (now.touched) {
        return now.sure ? PATH_TOUCHED : PATH_NOT_NOW;
    }
    if ((until == UNTIL_RING && !limits_locked()) || (until == UNTIL_TOOL && !now.at_holder)) {
        return PATH_NOT_AT_A_HOLDER;            // or no longer: the lock ring's torque goes by itself after a while
    }
    if (path_ahead() == 0 && !path_moves()) {
        for (int j = 0; j < JOINTS; j++) {
            now.rests[j] = joints[j].torque;
        }
        if (feels_it(until)) {
            return PATH_TOUCHES_ALREADY;        // its sign is stuck, or it stands against something: it would not notice when it gets there
        }
    }
    now.until = until;
    if (limits_locked()) {
        for (int j = 0; j < JOINTS; j++) {
            if (j != LOCK_JOINT && point[j] != now.target[j]) {
                return PATH_NOT_NOW;            // a tool that is stuck would be twisted off its balls: first the lock's joint has to say that it is weak again
            }
        }
        return path_add(point, step, last, joint);
    }
    return tool_lets_go_on() ? path_add(point, step, last, joint) : PATH_OTHER_TOOL;
}

bool control_forget_path(void) {
    if (now.state != ON || goes()) {
        return false;
    }
    new_path();
    return true;
}

void control_tell(report_t *report) {
    *report = (report_t) {.state = now.state, .why = now.why, .joint = now.joint, .detail = now.detail, .ahead = path_ahead(), .moves = now.state == ON && goes(), .led = led_says(),
                          .strangers = now.strangers, .left_out = now.left_out, .touched = now.sure, .cycle = (int32_t) now.cycle, .box = box};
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
        report->joint_is[j].index = joints[j].index;
        report->joint_is[j].sub = joints[j].sub;
        report->joint_is[j].wanted = (int32_t) joints[j].wanted;
        report->joint_is[j].found = (int32_t) joints[j].found;
        report->joint_is[j].touched = now.touched_at[j];
        report->joint_is[j].zero = zeros_say(j);
        report->joint_is[j].number = (int32_t) zeros_woke(j)->number;
        report->joint_is[j].raw = zeros_woke(j)->raw;
        report->joint_is[j].turned = zeros_woke(j)->turned;
    }
}
