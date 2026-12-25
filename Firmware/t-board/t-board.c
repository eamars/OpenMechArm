#include "t-board.h"

#include <stdlib.h>

#include "lines.h"

#define AGAIN_MS 10                         // between the two readings, which have to agree

static struct {
    uint32_t number;
    int first;                              // what the first reading said, a board counted from 0
    bool decided;
} plug;

static int says(int32_t millivolts) {
    for (int b = 0; b < OWN_BOARDS; b++) {
        if (BOARD[b].plug > 0 && abs(millivolts - BOARD[b].plug) <= PLUG_NEAR) {
            return b;
        }
    }
    return OWN_BOARDS;
}

void t_board_start(uint32_t number) {
    plug.number = number;
    plug.first = OWN_BOARDS;
    plug.decided = false;
    lines_start(1);
    board_waits();
}

void t_board_tick(uint32_t ms, const senses_said_t *senses, int32_t millivolts) {
    if (ms == PLUG_AFTER_MS) {
        plug.first = says(millivolts);
    } else if (ms >= PLUG_AFTER_MS + AGAIN_MS && !plug.decided) {
        int b = says(millivolts);
        plug.decided = true;
        board_start(b < OWN_BOARDS && b == plug.first ? BOARD[b].node : 0, KIND_T_BOARD, plug.number);
    }
    board_tick(ms, senses);
}
