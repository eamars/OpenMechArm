#include "t-board.h"

#include <stdlib.h>

#include "lines.h"

#define AGAIN_MS 10                         // between the two readings, which have to agree
#define MOST_MS 2000                        // and nothing measured by then: it cannot find out where it is

static struct {
    uint32_t number;
    int first;                              // what the first reading said, a board counted from 0
    uint32_t first_at;                      // 0: there was none yet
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
    plug.first_at = 0;
    plug.decided = false;
    lines_start(1);
    board_waits();
}

void t_board_tick(uint32_t ms, const senses_said_t *senses, int32_t millivolts, int32_t magnet) {
    bool measured = ms >= PLUG_AFTER_MS && (millivolts >= 0 || ms >= MOST_MS);
    if (measured && plug.first_at == 0) {
        plug.first = says(millivolts);
        plug.first_at = ms;
    } else if (measured && !plug.decided && ms >= plug.first_at + AGAIN_MS) {
        int b = says(millivolts);
        plug.decided = true;
        board_start(b < OWN_BOARDS && b == plug.first ? BOARD[b].node : 0, KIND_T_BOARD, plug.number);
    }
    if (magnet >= 0) {
        board_magnet(magnet);
    }
    board_tick(ms, senses);
}
