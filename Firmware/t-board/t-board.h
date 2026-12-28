// The T board, three alike at the arm's big joints. It reads from its plug where it is, twice and not before its input has settled, and says nothing on the line until then.
// All else it does is Firmware/shared/board.h's; what it has to do is in Hardware/boards/t-board/README.md
#pragma once
#include <stdint.h>

#include "board.h"

void t_board_start(uint32_t number);
void t_board_tick(uint32_t ms, const senses_said_t *senses, int32_t millivolts, int32_t magnet, int16_t amps);      // every millisecond since the start. millivolts: of the input that reads the plug, less than 0 while nothing is measured
