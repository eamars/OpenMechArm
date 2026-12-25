#include "t-board.h"

#include "board.h"

void t_board_start(int32_t ohms, uint32_t number) {
    uint8_t node = 0;
    for (int b = 0; b < OWN_BOARDS; b++) {
        if (BOARD[b].ohms > 0 && ohms > BOARD[b].ohms / 5 * 4 && ohms < BOARD[b].ohms / 4 * 5) {
            node = BOARD[b].node;
        }
    }
    board_start(node, KIND_T_BOARD, number);
}
