#include "tool.h"

#include "board.h"

void tool_start(uint8_t kind, uint32_t number) {
    board_start(BOARD[AT_TOOL].node, kind, number);
}
