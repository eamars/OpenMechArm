#include "forearm.h"

#include <stdlib.h>
#include <string.h>

#include "lines.h"

#define TOOL (BOARD[AT_TOOL].node)
#define SYNC 0x080
#define SAME 100                            // mV: a wire that reads further off than this reads another tool

static struct {
    present_t present, seems;               // as it counts; and as it was read last
    int32_t reads;                          // the reading that counts, mV
    unsigned same;                          // ms it has seemed so
    bool read;                              // it has counted once: before that there is nothing to say
    int32_t steady;                         // mV, and since when it has read this
    uint32_t steady_since;
    enum { NOTHING_SAID, WANTS_IT_OFF, WANTS_IT_ON } wish;     // of the leader's. Until it has said something the 24 V stay as they were
    power_t power;                          // the tool's 24 V
    bool asked, remembers;                  // asked: once for this wish, and not again: what was lost since does not come back by itself. remembers: "on", as the circuit says
    uint32_t asked_at, off_at;
    int passed;                             // frames of the tool's since the last sync
    at_the_tool_said_t said;
} now;

void forearm_start(uint32_t number) {
    memset(&now, 0, sizeof now);
    now.asked = true;                       // it does not know what was before: the leader has to say "off" before an "on" of its counts
    lines_start(2);
    board_start(BOARD[AT_FOREARM_BOARD].node, KIND_FOREARM_BOARD, number);
}

// ---- messages
static bool is_for_the_tool(const frame_t *frame) {
    int node = frame->id & 0x7F, kind = frame->id & 0x780;
    if (frame->id == 0x000) {
        return frame->size == 2 && (frame->data[1] == 0 || frame->data[1] == TOOL);
    }
    return frame->id == SYNC || frame->id == LOOK_SAID || frame->id == 0x700 + LEADER_NODE || (node == TOOL && (kind == 0x200 || kind == 0x300 || kind == 0x400 || kind == 0x500 || kind == 0x600));
}

void forearm_frame(const frame_t *frame) {
    board_frame(frame);
    if (frame->id == TOOL_POWER_SAID && frame->size == sizeof(tool_power_said_t)) {
        now.wish = frame->data[0] ? WANTS_IT_ON : WANTS_IT_OFF;
        now.asked = now.asked && now.wish == WANTS_IT_ON;
    }
    if (frame->id == SYNC) {
        now.passed = 0;
        if (lines_waiting(TOOL_LINE) > 2) {
            lines_drop(TOOL_LINE);          // nobody takes them there: a sync that waits would only come late
        }
    }
    if (now.power == POWER_ON && is_for_the_tool(frame)) {
        lines_say(TOOL_LINE, frame->id, frame->size, frame->data);
    }
}

// Only what a tool has to say, and not more of it than there is room for: whatever is wrong with a tool stays on its side
void forearm_tool_frame(const frame_t *frame) {
    lines_heard(TOOL_LINE);
    int kind = frame->id & 0x780;
    bool its = (frame->id & 0x7F) == TOOL && (kind == 0x080 || kind == 0x180 || kind == 0x280 || kind == 0x380 || kind == 0x480 || kind == 0x580 || kind == 0x700);
    if (now.power == POWER_ON && its && now.passed < TOOL_PASSES) {
        now.passed++;
        lines_say(OUR_LINE, frame->id, frame->size, frame->data);
    }
}

// ---- the mount
static void look_at_the_wire(uint32_t ms, int32_t reads) {
    present_t seems = reads < PRESENT_METAL ? PRESENT_IS_METAL : reads > PRESENT_NONE ? PRESENT_IS_NONE : reads > PRESENT_OPEN ? PRESENT_IS_LOOSE : PRESENT_IS_SHUT;
    now.same = seems == now.seems ? now.same + 1 : 0;
    now.seems = seems;
    if (now.same >= PRESENT_SETTLES_MS) {
        now.present = seems;
        now.reads = reads;
        now.read = true;
    }
    if (abs(reads - now.steady) > SAME) {
        now.steady = reads;
        now.steady_since = ms;
    }
}

// The circuit has the last word on the 24 V. This only asks, and finds out whether they came
static void look_at_the_power(uint32_t ms, const mount_t *mount) {
    if (now.remembers && !mount->power) {
        now.off_at = ms;
    }
    bool forgot = now.remembers && !mount->power;
    now.remembers = mount->power;
    if (mount->power && mount->volts >= TOOL_THERE) {
        now.power = POWER_ON;
        now.asked = true;
    } else if (now.power == POWER_ON || (now.power == POWER_COMING && now.asked && (forgot || ms - now.asked_at >= TOOL_COMES_MS))) {
        now.power = POWER_FAILED;
        lines_drop(TOOL_LINE);              // or the next tool would get what waits there
        port_tool_power(false);
    }
    if (now.power != POWER_ON && now.present != PRESENT_IS_SHUT) {
        now.power = POWER_OFF;              // it has a good reason
    }
    if (now.wish == WANTS_IT_OFF) {
        if (mount->power) {
            port_tool_power(false);
        }
        now.power = now.power == POWER_ON ? POWER_ON : POWER_OFF;
    } else if (now.wish == WANTS_IT_ON && !now.asked && now.present == PRESENT_IS_SHUT) {
        now.power = POWER_COMING;
        if (ms - now.steady_since >= TOOL_STEADY_MS && ms - now.off_at >= TOOL_OFF_FOR_MS) {
            port_tool_power(true);
            now.asked = true;
            now.asked_at = ms;
        }
    }
}

void forearm_tick(uint32_t ms, const senses_said_t *senses, const mount_t *mount) {
    board_tick(ms, senses);
    look_at_the_wire(ms, mount->reads);
    look_at_the_power(ms, mount);
    at_the_tool_said_t says = {.present = (uint8_t) now.present, .power = (uint8_t) now.power, .reads = (uint16_t) now.reads, .volts = mount->volts, .amps = mount->amps};
    if (now.read && (says.present != now.said.present || says.power != now.said.power || ms % (AT_THE_TOOL_EVERY * SYNC_MS) == 0)) {
        if (device_say(AT_THE_TOOL_SAID, &says, sizeof says)) {
            now.said = says;
        }
    }
}
