// The forearm board: all that every board does (Firmware/shared/board.h), and what lies at the tool mount. It reads the wire "tool present", gives the tool its 24 V, and passes
// messages on between our line and the tool's own.
//
// That there is no 24 V without a tool whose ring is shut is the circuit's to see to. This program asks for it, is a second guard beside the circuit, and tries now and then whether
// that one still refuses. The circuit keeps what it has while the program starts anew, begins with "off" when it has been without power, and never switches on again by itself.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "board.h"

#define TOOL_LINE 1                                         // as lines.h counts them

typedef struct {
    bool anew;                                              // measured since the last time. Each reading counts once: a single one may be wrong
    int32_t reads;                                          // the wire "tool present", mV. Less than 0: nothing is measured, none of all this
    uint16_t volts;                                         // of the tool's 24 V, / 100
    int16_t amps;                                           // / 100
    bool power;                                             // whether the circuit remembers "on"
} mount_t;

void forearm_start(uint32_t number);
void forearm_frame(const frame_t *frame);                   // every frame heard on our line
void forearm_tool_frame(const frame_t *frame);              // every frame heard on the tool's line
void forearm_tick(uint32_t ms, const senses_said_t *senses, const mount_t *mount);      // every millisecond

// What it needs from the chip, besides board.h
void port_tool_power(bool on);                               // asks the circuit once: a pulse on its "on" or its "off"
