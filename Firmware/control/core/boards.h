// Our own boards on CAN C: they are looked after whatever the arm does, also while the joints sleep.
#pragma once
#include <stdbool.h>

#include "frame.h"
#include "own.h"
#include "said.h"

typedef struct {
    board_t state;                          // silent, other or there
    uint16_t alarm;
    int16_t detail;
    bool struck;                            // it has called out a knock. Whoever has seen to it takes this back
    uint32_t kind, number, mark, program;   // who it is, what text its firmware was made from, and which program it runs, as it says. 0: it does not know
    senses_said_t senses;
    int warmth;                             // which of its temperature sensors give a value, one bit each
    at_the_tool_said_t at_the_tool;         // the forearm board alone says this
    bool at_the_tool_known;
    int16_t nozzle;                         // °C / 10 or NO_VALUE: a tool that heats says this
    int16_t felt[6];                        // turn, then push
    int16_t magnet;                         // mV, or NO_VALUE
    bool fresh;                             // since boards_felt() was last asked
} own_board_t;

extern own_board_t boards[OWN_BOARDS];

void boards_start(void);
void boards_cycle(unsigned cycle, look_t look, bool rests);     // every cycle: the numbered sync first, then whatever else there is to say. rests: the arm is on its brakes
bool boards_hear(const frame_t *frame);             // false: none of theirs
void boards_pictures(int every);                    // beats between two, 0 = none
void boards_power_the_tool(bool on);                // not before the forearm board has been heard: until then it keeps what it has
