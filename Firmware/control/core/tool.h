// What is at the tool mount, whether it is the tool the computer plans for, and its 24 V.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "said.h"

typedef struct {
    tool_t state;
    uint8_t kind, told;                         // by its resistor; the one the computer plans for. 0 = none
} tool_is_t;

extern tool_is_t tool;

void tool_start(void);
void tool_cycle(void);                          // every cycle, after boards_cycle()
bool tool_fits(void);                           // what is on the arm is what the computer plans for, and firmly on
bool tool_tell(int kind);                       // the computer plans for this one from now on. false: another one is on, and it stays as it was
bool tool_power(bool on);                       // false: there is no tool that could have it
