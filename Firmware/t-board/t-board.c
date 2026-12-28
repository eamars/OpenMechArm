#include "t-board.h"

#include <stdlib.h>

#include "device.h"
#include "lines.h"

#define AGAIN_MS 10                         // between the two readings, which have to agree
#define MOST_MS 2000                        // and nothing measured by then: it cannot find out where it is

static struct {
    uint32_t number;
    int first;                              // what the first reading said, a board counted from 0
    uint32_t first_at;                      // 0: there was none yet
    bool decided;
} plug;

static struct {
    int16_t most;                           // A / 100, since it was said last
    uint8_t runs, lasted;                   // ms on end by CLAMP_AMPS above the mean: now, and the longest since then
} peak;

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
    peak.most = 0;
    peak.runs = peak.lasted = 0;
    lines_start(1);
    board_waits();
}

// The clamp's trial is over long before the mean of the amps shows anything. The board at the arm's foot says how long it was; a push that is not over yet counts on
static void look_at_the_peak(uint32_t ms, int16_t amps, int16_t mean) {
    peak.most = amps > peak.most ? amps : peak.most;
    peak.runs = amps - mean < CLAMP_AMPS ? 0 : peak.runs < UINT8_MAX ? peak.runs + 1 : UINT8_MAX;
    peak.lasted = peak.runs > peak.lasted ? peak.runs : peak.lasted;
    if (plug.decided && plug.first == CLAMP_BOARD && ms % (PEAK_EVERY * SYNC_MS) == 0) {
        peak_said_t says = {.most = peak.most, .lasted = peak.lasted};
        if (device_say(PEAK_SAID, &says, sizeof says)) {
            peak.most = amps;
            peak.lasted = peak.runs;
        }
    }
}

void t_board_tick(uint32_t ms, const senses_said_t *senses, int32_t millivolts, int32_t magnet, int16_t amps) {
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
    look_at_the_peak(ms, amps, senses->amps);
}
