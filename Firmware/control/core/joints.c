#include "joints.h"

#include <stdlib.h>
#include <string.h>

#include "described.h"
#include "lines.h"

#define ANSWER_CYCLES 10        // how long a joint may take over a question
#define TRIES 3
#define RATED_CURRENT 0x2008
#define NO_JOINT (-1)

joint_t joints[JOINTS];

static struct {
    int step, tries, waited;
    enum { ASK_CURRENT, WRITING, READING } at;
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
    const step_t *step = &SET_UP[j][work[j].step];
    if (step->how != SHARE) {
        return step->size == 4 ? step->value : step->value & ((1u << (8 * step->size)) - 1);
    }
    return joints_share(j, step->value);
}

// CANopen's SDO, the short form: up to four bytes in one frame, one question at a time
static void ask(int j) {
    const step_t *step = &SET_UP[j][work[j].step];
    bool current = work[j].at == ASK_CURRENT;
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

static void next(int j) {
    work[j].tries = 0;
    if (++work[j].step == STEPS) {
        joints[j].set_up = SET_UP_DONE;
        return;
    }
    work[j].at = WRITING;
    ask(j);
}

static void answered(int j, const uint8_t *data) {
    if (joints[j].set_up != SET_UP_RUNS || get(data + 1, 2) != joints[j].index || data[3] != joints[j].sub) {
        return;
    }
    const step_t *step = &SET_UP[j][work[j].step];
    bool reading = work[j].at != WRITING;
    if (data[0] == 0x80) {
        joints[j].found = get(data + 4, 4);
        joints[j].set_up = SET_UP_REFUSED;
    } else if ((data[0] == 0x60) == reading) {
        return;                                 // a late answer to the question before
    } else if (work[j].at == ASK_CURRENT) {
        joints[j].rated = get(data + 4, 4);
        work[j].step = -1;
        next(j);
    } else if (!reading && step->how != WRITE) {
        work[j].at = READING;
        work[j].tries = 0;
        ask(j);
    } else if (reading && (joints[j].found = get(data + 4, step->size)) != wanted(j)) {
        joints[j].set_up = SET_UP_WRONG;
    } else {
        next(j);
    }
}

void joints_set_up(void) {
    for (int j = 0; j < JOINTS; j++) {
        memset(&work[j], 0, sizeof work[j]);
        joints[j].set_up = SET_UP_RUNS;
        joints[j].fault = 0;
        work[j].at = ASK_CURRENT;
        ask(j);
    }
}

bool joints_set_up_runs(void) {
    for (int j = 0; j < JOINTS; j++) {
        if (joints[j].set_up == SET_UP_RUNS) {
            return true;
        }
    }
    return false;
}

void joints_cycle(void) {
    for (int j = 0; j < JOINTS; j++) {
        joints[j].missed++;
        if (joints[j].set_up == SET_UP_RUNS && ++work[j].waited > ANSWER_CYCLES) {
            if (++work[j].tries == TRIES) {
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
        joints[j].angle = (int32_t) get(frame->data + ANGLE_AT, 4);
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
    } else if (kind == SUPPLY_ID && frame->size == SUPPLY_SIZE) {
        joints[j].volts = (int32_t) get(frame->data + LINE_VOLTAGE_AT, 4);
        uint16_t fault = (uint16_t) get(frame->data + FAULT_CODE_AT, 2);
        if (fault != 0) {                       // that it is over the joint says by itself
            joints[j].fault = fault;
        }
    } else {
        return kind == 0x700;
    }
    return true;
}
