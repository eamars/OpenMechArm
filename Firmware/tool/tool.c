#include "tool.h"

#include "board.h"
#include "lines.h"

static bool heats;

void tool_start(uint8_t kind, uint32_t number) {
    heats = false;
    for (int k = 0; k < TOOLS; k++) {
        heats = heats || (OUR_TOOL[k].kind == kind && OUR_TOOL[k].heats);
    }
    lines_start(1);
    board_start(BOARD[AT_TOOL].node, kind, number);
}

void tool_tick(uint32_t ms, const senses_said_t *senses, int16_t nozzle) {
    board_tick(ms, senses);
    if (heats && ms % (HEAT_EVERY * SYNC_MS) == 0) {
        const heat_said_t says = {.nozzle = nozzle};
        device_say(HEAT_SAID, &says, sizeof says);
    }
}
