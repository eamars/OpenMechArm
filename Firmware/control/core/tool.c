#include "tool.h"

#include <string.h>

#include "boards.h"
#include "described.h"

tool_is_t tool;

static struct {
    bool heard;                                 // the forearm board has said how things are since it was last silent
    bool wants;                                 // the tool is to have its 24 V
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
    if (at->present != PRESENT_SHUT) {
        return at->present == PRESENT_LOOSE ? TOOL_LOOSE : at->present == PRESENT_METAL ? TOOL_METAL : TOOL_NONE;
    }
    int32_t ohms = at->ohms * 10;
    for (int k = 0; k < TOOLS; k++) {
        if (ohms > OUR_TOOL[k].ohms / 5 * 4 && ohms < OUR_TOOL[k].ohms / 4 * 5) {
            tool.kind = OUR_TOOL[k].kind;
            if (!at->power) {
                return TOOL_OFF;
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
        now.wants = at->power != 0;             // when this program starts anew the tool keeps what it has: a hot one needs its fan
    } else if (at->present != PRESENT_SHUT) {
        now.wants = false;
    }
    if (now.heard) {
        boards_power_the_tool(now.wants);
    }
}

bool tool_fits(void) {
    if (tool.told == 0) {
        return tool.state == TOOL_NONE || tool.state == TOOL_UNSEEN;        // the arm goes without the forearm board, as without any other
    }
    return tool.kind == tool.told && (tool.state == TOOL_OFF || tool.state == TOOL_ON);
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
    if (on && tool.kind == 0) {
        return false;
    }
    now.wants = on;
    return true;
}
