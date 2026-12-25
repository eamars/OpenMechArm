#include "forearm.h"

#include <string.h>

#define TOOL (BOARD[AT_TOOL].node)
#define SYNC 0x080

static struct {
    present_t present, seems;               // as it counts; and as it was read last
    int32_t ohms;                           // the reading that counts
    unsigned same;                          // ms it has seemed so
    bool read;                              // it has counted once: before that there is nothing to say
    enum { NOTHING_SAID, WANTS_IT_OFF, WANTS_IT_ON } wish;     // of the leader's. Until it has said something the 24 V stays as it was
    bool on, asked;                         // on: as the circuit says. asked: once for this wish, and not again: what was lost since does not come back by itself
    int passed;                             // frames of the tool's since the last sync
    at_the_tool_said_t said;
} now;

void forearm_start(uint32_t number) {
    memset(&now, 0, sizeof now);
    now.asked = true;                       // it does not know what was before: the leader has to say "off" before an "on" of its counts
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
    }
    if (now.on && is_for_the_tool(frame)) {
        port_tool_send(frame);              // no room: nobody takes them there, and the tool counts as silent soon
    }
}

// Only what a tool has to say, and not more of it than there is room for: whatever is wrong with a tool stays on its side
void forearm_tool_frame(const frame_t *frame) {
    int kind = frame->id & 0x780;
    bool its = (frame->id & 0x7F) == TOOL && (kind == 0x080 || kind == 0x180 || kind == 0x280 || kind == 0x380 || kind == 0x480 || kind == 0x580 || kind == 0x700);
    if (now.on && its && now.passed < TOOL_PASSES) {
        now.passed++;
        device_pass(frame);
    }
}

// ---- the mount
static present_t reads(int32_t ohms) {
    return ohms < PRESENT_METAL_BELOW ? PRESENT_METAL : ohms > PRESENT_OPEN_ABOVE ? PRESENT_NONE : ohms > PRESENT_RING_ABOVE ? PRESENT_LOOSE : PRESENT_SHUT;
}

void forearm_tick(uint32_t ms, const senses_said_t *senses, const mount_t *mount) {
    board_tick(ms, senses);
    present_t seems = reads(mount->ohms);
    now.same = seems == now.seems ? now.same + 1 : 0;
    now.seems = seems;
    if (now.same >= PRESENT_SETTLES_MS) {
        now.present = seems;
        now.ohms = mount->ohms;
        now.read = true;
    }
    bool was = now.on;
    now.on = mount->power;
    now.asked = now.asked || now.on;
    if (now.on && now.wish == WANTS_IT_OFF) {
        port_tool_power(false);
    } else if (!now.on && now.wish == WANTS_IT_ON && !now.asked && now.present == PRESENT_SHUT) {
        port_tool_power(true);
        now.asked = true;
    }
    if (was && !now.on) {
        port_tool_drop();                   // or the next tool would get it
    }
    at_the_tool_said_t says = {.present = (uint8_t) now.present, .power = now.on, .ohms = (uint16_t) (now.ohms / 10 < UINT16_MAX ? now.ohms / 10 : UINT16_MAX), .volts = mount->volts, .amps = mount->amps};
    if (now.read && (says.present != now.said.present || says.power != now.said.power || ms % (AT_THE_TOOL_EVERY * SYNC_MS) == 0)) {
        if (device_say(AT_THE_TOOL_SAID, &says, sizeof says)) {
            now.said = says;
        }
    }
}
