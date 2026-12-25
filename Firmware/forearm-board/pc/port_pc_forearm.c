// The PC in the chip's place for what only this board has: the tool's line and its 24 V are Python's (sim/own_boards.py)
#include "forearm.h"

static bool (*sends)(int id, int size, const uint8_t *data);
static void (*drops)(void);
static void (*powers)(bool on);

void pc_forearm(bool (*send)(int, int, const uint8_t *), void (*drop)(void), void (*power)(bool)) {
    sends = send;
    drops = drop;
    powers = power;
}

bool port_tool_send(const frame_t *frame) {
    return sends(frame->id, frame->size, frame->data);
}

void port_tool_drop(void) {
    drops();
}

void port_tool_power(bool on) {
    powers(on);
}
