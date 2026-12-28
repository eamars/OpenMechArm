#include "tool.h"

#include <string.h>

#include "boards.h"
#include "control.h"
#include "described.h"

#define GIVES_UP 50                             // cycles, 0.1 s
#define TUBE_COMES (TUBE_COMES_MS / PERIOD_MS)

tool_is_t tool;

static struct {
    bool heard;                                 // the forearm board has said how things are since it was last silent
    uint8_t wanted;                             // the kind of tool that is to have its supply, 0 = none. Not the next one that somebody puts on while nobody sees it
    fed_t fed;                                  // where it comes from. Only a tool that has one has a board of its own
    int asked;                                  // cycles it has been wanted and not there, of a tool that is fed along its tube;
    bool failed;                                // and it never came, or went and did not come back
    int without;                                // cycles they have been wanted, and the forearm board does nothing about it
    bool had, lost;                             // it had them; and they went without being asked to, which no path goes on with
    uint8_t answered;                           // its own board has said that it is this one, since the wire has read it. A worn contact makes another tool read like it
} now;

void tool_start(void) {
    memset(&tool, 0, sizeof tool);
    memset(&now, 0, sizeof now);
}

static bool is_shut(const at_the_tool_said_t *at) {
    return at->present == PRESENT_IS_SHUT || at->present == PRESENT_IS_TOUCHES || at->present == PRESENT_IS_WORN;
}

static bool wants(void) {
    return now.wanted != 0 && now.wanted == tool.kind;
}

static power_t power(const at_the_tool_said_t *at) {
    if (now.fed != FED_TUBE) {
        return (power_t) at->power;
    }
    now.failed = now.failed || now.asked >= TUBE_COMES;
    return boards[AT_TOOL].state != BOARD_SILENT ? POWER_ON : now.failed ? POWER_FAILED : wants() ? POWER_COMING : POWER_OFF;
}

static tool_t looks(const at_the_tool_said_t *at) {
    tool.kind = 0;
    tool.touches = false;
    now.fed = FED_NONE;
    tool.power = (power_t) at->power;
    if (boards[AT_FOREARM_BOARD].state != BOARD_THERE || !boards[AT_FOREARM_BOARD].at_the_tool_known) {
        return TOOL_UNSEEN;
    }
    if (!is_shut(at)) {
        return at->present == PRESENT_IS_DOUBT ? TOOL_DOUBT : at->present == PRESENT_IS_LOOSE ? TOOL_LOOSE : at->present == PRESENT_IS_METAL ? TOOL_METAL : TOOL_NONE;
    }
    for (int k = 0; k < TOOLS; k++) {
        bool touches = at->present == PRESENT_IS_TOUCHES, worn = at->present == PRESENT_IS_WORN;
        if (touches || worn ? OUR_TOOL[k].touch_high > 0 : at->reads >= OUR_TOOL[k].low && at->reads <= OUR_TOOL[k].high) {
            tool.kind = OUR_TOOL[k].kind;
            tool.touches = touches;
            now.fed = OUR_TOOL[k].fed;
            tool.power = power(at);
            if (now.fed == FED_NONE) {
                return worn ? TOOL_WORN : TOOL_ON;
            }
            if (tool.power != POWER_ON) {
                return tool.power == POWER_COMING ? TOOL_COMING : TOOL_OFF;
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
        now.wanted = tool.power == POWER_ON || tool.power == POWER_COMING ? tool.kind : 0;     // when this program starts anew the tool keeps what it has: a hot one needs its fan
    }
    now.answered = !is_shut(at) || tool.state == TOOL_UNSEEN || tool.state == TOOL_OTHER || tool.kind != now.answered ? 0 : now.answered;
    now.answered = now.fed != FED_NONE && tool.state == TOOL_ON ? tool.kind : now.answered;
    now.lost = now.lost || (now.had && wants() && tool.power != POWER_ON);
    now.had = tool.power == POWER_ON;
    now.asked = wants() && !now.had ? now.asked + 1 : 0;
    now.without = wants() && tool.power == POWER_OFF ? now.without + 1 : 0;
    now.failed = now.failed && is_shut(at);
    if (!is_shut(at) || tool.power == POWER_FAILED || now.without > GIVES_UP) {
        now.wanted = 0;                         // lost, or it never came: it has to be asked for anew
    }
    if (now.heard) {
        boards_power_the_tool(wants());
    }
}

bool tool_looks_right(void) {
    if (tool.told == 0) {
        return tool.state == TOOL_NONE || tool.state == TOOL_UNSEEN;        // the arm goes without the forearm board, as without any other
    }
    return tool.kind == tool.told && (tool.state == TOOL_ON || ((tool.state == TOOL_OFF || tool.state == TOOL_COMING) && !now.lost));
}

bool tool_fits(void) {
    return tool_looks_right() && (tool.told == 0 || now.fed == FED_NONE || now.answered == tool.told);
}

bool tool_ring_open(void) {
    return tool.state == TOOL_NONE || tool_hangs();
}

bool tool_hangs(void) {
    return tool.state == TOOL_LOOSE || tool.state == TOOL_DOUBT;
}

bool tool_tell(int kind, bool at_holder) {
    uint8_t before = tool.told;
    tool.told = kind > 0 && kind <= UINT8_MAX ? (uint8_t) kind : 0;
    if (kind != tool.told || !(tool_fits() || (at_holder && (tool_looks_right() || (kind == 0 && tool_ring_open()))))) {
        tool.told = before;
        return false;
    }
    return true;
}

bool tool_power(bool on) {
    if (on && (now.fed == FED_NONE || tool.power == POWER_UNSAFE || control_stops())) {
        return false;
    }
    now.wanted = on ? tool.kind : 0;
    now.lost = now.failed = false;
    now.asked = 0;
    return true;
}
