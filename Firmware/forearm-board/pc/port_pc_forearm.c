// The PC in the chip's place for what only this board has: the tool's 24 V are Python's (sim/own_boards.py)
#include "forearm.h"

static void (*powers)(bool on);

void pc_forearm(void (*power)(bool)) {
    powers = power;
}

void port_tool_power(bool on) {
    powers(on);
}
