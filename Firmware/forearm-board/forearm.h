// The forearm board: all that every board does (Firmware/shared/board.h), and what lies at the tool mount. It reads the wire "tool present", gives the tool its 24 V, and passes
// messages on between our line and the tool's own.
//
// That there is no 24 V without a tool whose ring is shut is the circuit's to see to. This program only asks for it. The circuit keeps what it has while the program starts anew, and
// never switches on again by itself.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "board.h"

typedef struct {
    int32_t ohms;                                           // of the wire "tool present"
    uint16_t volts;                                         // of the tool's 24 V, / 100
    int16_t amps;                                           // / 100
    bool power;                                             // whether they are on, as the circuit says
} mount_t;

void forearm_start(uint32_t number);
void forearm_frame(const frame_t *frame);                   // every frame heard on our line
void forearm_tool_frame(const frame_t *frame);              // every frame heard on the tool's line
void forearm_tick(uint32_t ms, const senses_said_t *senses, const mount_t *mount);      // every millisecond

// What it needs from the chip, besides board.h
bool port_tool_send(const frame_t *frame);
void port_tool_drop(void);                                  // what has not got through on the tool's line is forgotten
void port_tool_power(bool on);                               // asks the circuit once
