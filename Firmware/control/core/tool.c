#include "tool.h"

#include <string.h>

#include "boards.h"
#include "described.h"

#define GIVES_UP 50                             // cycles, 0.1 s

tool_is_t tool;

static struct {
    bool heard;                                 // the forearm board has said how things are since it was last silent
    bool wants;                                 // the tool is to have its 24 V
    int without;                                // cycles they have been wanted, and the forearm board does nothing about it
    bool had, lost;                             // it had them; and they went without being asked to, which no path goes on with
} now;

void tool_start(void) {
    memset(&tool, 0, sizeof tool);
    memset(&now, 0, sizeof now);
}

static tool_t looks(const at_the_tool_said_t *at) {
    tool.kind = 0;
    if (boards[AT_FOREARM_BOARD].state != BOARD_THERE || !boards[AT_FOREARM_BOARD].at_the_tool_known) {
        return TOOL_UNSEEN;
    }
    if (at->present != PRESENT_IS_SHUT) {
        return at->present == PRESENT_IS_LOOSE ? TOOL_LOOSE : at->present == PRESENT_IS_METAL ? TOOL_METAL : TOOL_NONE;
    }
    for (int k = 0; k < TOOLS; k++) {
        if (at->reads >= OUR_TOOL[k].low && at->reads <= OUR_TOOL[k].high) {
            tool.kind = OUR_TOOL[k].kind;
            if (at->power != POWER_ON) {
                return at->power == POWER_COMING ? TOOL_COMING : TOOL_OFF;
            }
            if (!OUR_TOOL[k].speaks) {
                return TOOL_ON;
            }
            const own_board_t *its = &boards[AT_TOOL];
            return its->state == BOARD_SILENT ? TOOL_SILENT : its->state == BOARD_THERE && its->kind == tool.kind ? TOOL_ON : TOOL_OTHER;
        }
    }
    return TOOL_STRANGER;
}

void tool_cycle(void) {
    const at_the_tool_said_t *at = &boards[AT_FOREARM_BOARD].at_the_tool;
    tool.state = looks(at);
    if (tool.state == TOOL_UNSEEN) {
        now.heard = false;
    } else if (!now.heard) {
        now.heard = true;
        now.wants = at->power == POWER_ON || at->power == POWER_COMING;     // when this program starts anew the tool keeps what it has: a hot one needs its fan
    }
    now.lost = now.lost || (now.had && now.wants && at->power != POWER_ON);
    now.had = at->power == POWER_ON;
    now.without = now.wants && at->power == POWER_OFF ? now.without + 1 : 0;
    if (at->present != PRESENT_IS_SHUT || at->power == POWER_FAILED || now.without > GIVES_UP) {
        now.wants = false;                      // lost, or it never came: it has to be asked for anew
    }
    if (now.heard) {
        boards_power_the_tool(now.wants);
    }
}

bool tool_fits(void) {
    if (tool.told == 0) {
        return tool.state == TOOL_NONE || tool.state == TOOL_UNSEEN;        // the arm goes without the forearm board, as without any other
    }
    return tool.kind == tool.told && (tool.state == TOOL_ON || ((tool.state == TOOL_OFF || tool.state == TOOL_COMING) && !now.lost));
}

bool tool_tell(int kind) {
    uint8_t before = tool.told;
    tool.told = kind > 0 && kind <= UINT8_MAX ? (uint8_t) kind : 0;
    if (kind != tool.told || !tool_fits()) {
        tool.told = before;
        return false;
    }
    return true;
}

bool tool_power(bool on) {
    if (on && (tool.kind == 0 || boards[AT_FOREARM_BOARD].at_the_tool.power == POWER_UNSAFE)) {
        return false;
    }
    now.wants = on;
    now.lost = false;
    return true;
}
