// The T board, three alike at the arm's big joints. All it does is Firmware/shared/board.h's; what it has to do is in Hardware/boards/t-board/README.md
#pragma once
#include <stdint.h>

void t_board_start(int32_t ohms, uint32_t number);          // ohms: of the resistor in its plug, which says where it is
