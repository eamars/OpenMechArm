#include "joints.h"

#include <stdlib.h>
#include <string.h>

#include "described.h"
#include "lines.h"
#include "turns.h"

#define ANSWER_CYCLES 10        // how long a joint may take over a question
#define KEEP_ANSWER_CYCLES (KEEP_MS / PERIOD_MS)
#define TRIES 3
#define RATED_CURRENT 0x2008
#define NO_JOINT (-1)
#define BRAKE_FOLLOWS 0x2110    // the drive; or else
#define BRAKE_SHUT 0x2111       // this says how it is

// EYOU's way to a new zero (communication manual, 4.7.4): in the mode for it, this bit rising in the control word makes 0 of where the joint stands. A fault would be in the way, so it is
// reset first; no word here switches a drive on. In the pause the watch may shut the gates, when nobody has asked it for this. The mode goes back before everything is kept, and what it says of its angle has the last word
static const step_t TAKE_ZERO[] = {
    {CONTROL_WORD, 0, 2, WRITE, 0x00}, {CONTROL_WORD, 0, 2, WRITE, 0x80}, {CONTROL_WORD, 0, 2, WRITE, 0x00},
    {MODE, 0, 1, CHECK, MODE_OF_THE_ZERO}, {0, 0, 0, PAUSE, WATCH_LOOKS_MS}, {CONTROL_WORD, 0, 2, WRITE, 0x10}, {ITS_ANGLE, 0, 4, NEAR, ZERO_NEAR},
    {CONTROL_WORD, 0, 2, WRITE, 0x00}, {MODE, 0, 1, CHECK, MODE_IN_USE}, {KEEP_ALL, 0, 1, KEEP, 1},
};

// EYOU's way to open a brake without the drive (communication manual, 0x2110 and 0x2111). On the way back it is told to shut before it follows the drive again
static const step_t OPEN_BRAKE[] = {{BRAKE_FOLLOWS, 0, 1, CHECK, 0}, {BRAKE_SHUT, 0, 1, CHECK, 0}};
static const step_t SHUT_BRAKE[] = {{BRAKE_SHUT, 0, 1, WRITE, 1}, {BRAKE_FOLLOWS, 0, 1, CHECK, 1}};

joint_t joints[JOINTS];

static struct {
    const step_t *steps;
    int count, step, tries, waited;
    uint32_t told[OWN_STEPS], tells;            // what it says of itself, and one bit for each that it has said
    enum { ASK_CURRENT, WRITING, READING, PAUSING } at;
} work[JOINTS];

void joints_start(void) {
    memset(joints, 0, sizeof joints);
    memset(work, 0, sizeof work);
    for (int j = 0; j < JOINTS; j++) {
        joints[j].set_up = SET_UP_SILENT;
    }
}

static uint32_t get(const uint8_t *from, int size) {
    uint32_t value = 0;
    for (int i = 0; i < size; i++) {
        value |= (uint32_t) from[i] << (8 * i);
    }
    return value;
}

uint32_t joints_share(int j, uint32_t millionths) {
    return (uint32_t) (((uint64_t) millionths * joints[j].rated + 500000) / 1000000);
}

static uint32_t wanted(int j) {
    const step_t *step = &work[j].steps[work[j].step];
    if (step->how != SHARE) {
        return step->size == 4 ? step->value : step->value & ((1u << (8 * step->size)) - 1);
    }
    return joints_share(j, step->value);
}

// CANopen's SDO, the short form: up to four bytes in one frame, one question at a time
static void ask(int j) {
    bool current = work[j].at == ASK_CURRENT;
    const step_t *step = &work[j].steps[current ? 0 : work[j].step];
    uint16_t index = current ? RATED_CURRENT : step->index;
    uint8_t sub = current ? 0 : step->sub;
    uint8_t data[8] = {0x40, (uint8_t) index, (uint8_t) (index >> 8), sub};
    joints[j].index = index;
    joints[j].sub = sub;
    if (work[j].at == WRITING) {
        uint32_t value = joints[j].wanted = wanted(j);
        data[0] = (uint8_t) (0x23 | (4 - step->size) << 2);
        for (int i = 0; i < step->size; i++) {
            data[4 + i] = (uint8_t) (value >> (8 * i));
        }
    }
    work[j].waited = 0;
    lines_say(JOINT[j].line, 0x600 + JOINT[j].node, 8, data);
}

// Its number from its four, the last two are its raw count and its angle. A memory that holds nothing says all ones, or 0
static void has_told(int j) {
    const uint32_t *told = work[j].told, all = RAW_SHOWN ? 0x3F : 0x0F;
    uint32_t number = 2166136261u, ones = told[0] & told[1] & told[2] & told[3], any = told[0] | told[1] | told[2] | told[3];
    for (int i = 0; i < 16; i++) {
        number = (number ^ (told[i / 4] >> 8 * (i % 4) & 0xFF)) * 16777619u;
    }
    bool good = (work[j].tells & all) == all && any != 0 && ones != UINT32_MAX;
    joints[j].number = !good ? 0 : number == 0 || number == UINT32_MAX ? 1 : number;
    joints[j].raw = (int32_t) ((told[4] - told[5]) % PULSES);
    joints[j].anew = joints[j].anew || joints[j].counted;
}

static void next(int j) {
    work[j].tries = 0;
    if (++work[j].step == work[j].count) {
        if (work[j].steps != SET_UP[j]) {
            if (work[j].steps == OWN_DATA) {
                has_told(j);
            }
            joints[j].set_up = SET_UP_DONE;
            return;
        }
        work[j].steps = OWN_DATA;
        work[j].count = OWN_STEPS;
        work[j].step = 0;
    }
    how_t how = work[j].steps[work[j].step].how;
    work[j].at = how == PAUSE ? PAUSING : how == NEAR || how == TELL ? READING : WRITING;
    work[j].waited = 0;
    if (how != PAUSE) {
        ask(j);
    }
}

static bool as_wanted(int j) {
    if (work[j].steps[work[j].step].how == TELL) {
        work[j].told[work[j].step] = joints[j].found;
        work[j].tells |= 1u << work[j].step;
        return true;
    }
    if (work[j].steps[work[j].step].how != NEAR) {
        return joints[j].found == wanted(j);
    }
    int32_t beside = abs((int32_t) joints[j].found) % PULSES;       // it may count this in another turn
    return beside <= (int32_t) wanted(j) || PULSES - beside <= (int32_t) wanted(j);
}

static void answered(int j, const uint8_t *data) {
    if (joints[j].set_up != SET_UP_RUNS || work[j].at == PAUSING || get(data + 1, 2) != joints[j].index || data[3] != joints[j].sub) {
        return;
    }
    const step_t *step = &work[j].steps[work[j].at == ASK_CURRENT ? 0 : work[j].step];
    bool reading = work[j].at != WRITING;
    if (data[0] == 0x80 && step->how == TELL) {
        next(j);
    } else if (data[0] == 0x80) {
        joints[j].found = get(data + 4, 4);
        joints[j].set_up = SET_UP_REFUSED;
    } else if ((data[0] == 0x60) == reading) {
        return;                                 // a late answer to the question before
    } else if (work[j].at == ASK_CURRENT) {
        joints[j].rated = get(data + 4, 4);
        work[j].step = -1;
        next(j);
    } else if (!reading && step->how != WRITE && step->how != KEEP) {
        work[j].at = READING;
        work[j].tries = 0;
        ask(j);
    } else {
        joints[j].found = reading ? get(data + 4, step->size) : 0;
        if (reading && !as_wanted(j)) {
            joints[j].set_up = SET_UP_WRONG;
        } else {
            next(j);
        }
    }
}

static void begin(int j, const step_t *steps, int count) {
    memset(&work[j], 0, sizeof work[j]);
    work[j].steps = steps;
    work[j].count = count;
    joints[j].set_up = SET_UP_RUNS;
    joints[j].fault = 0;
}

void joints_set_up(void) {
    for (int j = 0; j < JOINTS; j++) {
        begin(j, SET_UP[j], STEPS);
        work[j].at = ASK_CURRENT;
        ask(j);
    }
}

void joints_take_zero(int j) {
    begin(j, TAKE_ZERO, sizeof TAKE_ZERO / sizeof TAKE_ZERO[0]);
    work[j].step = -1;
    next(j);
}

void joints_open_brake(int j) {
    begin(j, OPEN_BRAKE, sizeof OPEN_BRAKE / sizeof OPEN_BRAKE[0]);
    work[j].step = -1;
    next(j);
}

void joints_shut_brake(int j) {
    begin(j, SHUT_BRAKE, sizeof SHUT_BRAKE / sizeof SHUT_BRAKE[0]);
    work[j].step = -1;
    next(j);
}

void joints_wake(int j) {
    const uint8_t anew[2] = {0x81, JOINT[j].node};      // CANopen's NMT, for this one alone
    joints[j].woke = false;
    lines_say(JOINT[j].line, 0x000, 2, anew);
}

bool joints_set_up_runs(void) {
    for (int j = 0; j < JOINTS; j++) {
        if (joints[j].set_up == SET_UP_RUNS) {
            return true;
        }
    }
    return false;
}

static int patience(int j) {
    const step_t *step = &work[j].steps[work[j].step];
    return work[j].at == PAUSING ? (int) step->value / PERIOD_MS : work[j].at == WRITING && step->how == KEEP ? KEEP_ANSWER_CYCLES : ANSWER_CYCLES;
}

void joints_cycle(void) {
    for (int j = 0; j < JOINTS; j++) {
        joints[j].missed++;
        if (joints[j].set_up == SET_UP_RUNS && ++work[j].waited > patience(j)) {
            if (work[j].at == PAUSING) {
                next(j);
            } else if (++work[j].tries == TRIES) {
                joints[j].set_up = SET_UP_SILENT;
            } else {
                ask(j);
            }
        }
    }
}

void joints_listen(void) {
    for (int j = 0; j < JOINTS; j++) {
        joints[j].seen = joints[j].said_limits = false;
        joints[j].missed = 0;
    }
}

bool joints_hear(const frame_t *frame) {
    int j = NO_JOINT, kind = frame->id & 0x780;
    for (int k = 0; k < JOINTS; k++) {
        if (JOINT[k].node == (frame->id & 0x7F)) {
            j = k;
        }
    }
    if (j == NO_JOINT) {
        return false;
    }
    if (kind == 0x580 && frame->size == 8) {
        answered(j, frame->data);
    } else if (kind == 0x080 && frame->size == 8) {
        joints[j].fault = (uint16_t) get(frame->data, 2);
    } else if (kind == ANSWER_ID && frame->size == ANSWER_SIZE) {
        joints[j].status = (uint16_t) get(frame->data + STATUS_WORD_AT, 2);
        int32_t says = (int32_t) get(frame->data + ANGLE_AT, 4);
        if (!joints[j].counted) {
            joints[j].turns = turns_to(says, joints[j].least, joints[j].most);
            joints[j].counted = joints[j].anew = true;
            joints[j].angle = says + joints[j].turns;
        }
        joints[j].went = says + joints[j].turns - joints[j].angle;
        joints[j].angle += joints[j].went;
        joints[j].torque = (int16_t) get(frame->data + TORQUE_AT, 2);
        joints[j].seen = true;
        joints[j].missed = 0;
    } else if (kind == IN_FORCE_ID && frame->size == IN_FORCE_SIZE) {
        joints[j].may_forth = abs((int32_t) get(frame->data + MAY_FORWARDS_AT, 4));
        joints[j].may_back = abs((int32_t) get(frame->data + MAY_BACKWARDS_AT, 4));
        joints[j].said_limits = true;
    } else if (kind == WARMTH_ID && frame->size == WARMTH_SIZE) {
        joints[j].motor_warm = (int32_t) get(frame->data + MOTOR_TEMPERATURE_AT, 4);
        joints[j].drive_warm = (int32_t) get(frame->data + DRIVE_TEMPERATURE_AT, 4);
    } else if (kind == WOUND_ID && frame->size == WOUND_SIZE) {
        int32_t beside = (int32_t) (get(frame->data + MOTOR_SIDE_AT, 4) + (uint32_t) joints[j].turns - (uint32_t) joints[j].angle) % PULSES;     // its angle came just before, from the same sync
        joints[j].wound = beside > PULSES / 2 ? beside - PULSES : beside < -PULSES / 2 ? beside + PULSES : beside;
        uint16_t fault = (uint16_t) get(frame->data + FAULT_CODE_AT, 2);
        if (fault != 0) {                       // that it is over the joint says by itself
            joints[j].fault = fault;
        }
    } else if (kind == 0x700) {
        bool woke = frame->size == 1 && frame->data[0] == 0;
        joints[j].woke = joints[j].woke || woke;
        joints[j].counted = joints[j].counted && !woke;
    } else {
        return false;
    }
    return true;
}
