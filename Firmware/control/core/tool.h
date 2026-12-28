// What is at the tool mount, whether it is the tool the computer plans for, and its supply.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "own.h"
#include "said.h"

typedef struct {
    tool_t state;
    uint8_t kind, told;                         // by its resistor; the one the computer plans for. 0 = none
    bool touches;                               // it is a probe, and touches something
    power_t power;                              // its supply: of the 48 V at the mount the forearm board says it; one that is fed along its tube has it when its own board speaks
} tool_is_t;

extern tool_is_t tool;

void tool_start(void);
void tool_cycle(void);                          // every cycle, after boards_cycle()
bool tool_fits(void);                           // what is on the arm is what the computer plans for, and firmly on. One with a board of its own has said so itself since it came on
bool tool_looks_right(void);                    // the same by the wire alone: enough at its holder, where the place says which one it is
bool tool_ring_open(void);                      // or no tool is on: as it has to be at its holder for a moment
bool tool_hangs(void);                          // one may be there that nothing holds: its ring is open, or nobody can tell
bool tool_tell(int kind, bool at_holder);       // the computer plans for this one from now on. false: another one is on, or it has not said who it is, and all stays as it was. At its holder, one with its ring open counts as off
bool tool_power(bool on);                       // false: there is no tool that could have it
