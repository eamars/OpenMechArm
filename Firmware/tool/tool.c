#include "tool.h"

#include "board.h"
#include "lines.h"

void tool_start(uint8_t kind, uint32_t number) {
    lines_start(1);
    board_start(BOARD[AT_TOOL].node, kind, number);
}
