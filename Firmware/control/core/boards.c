#include "boards.h"

#include <string.h>

#include "described.h"
#include "gravity.h"
#include "lines.h"
#include "sending.h"

#define ASKS_EVERY (100 / PERIOD_MS)        // cycles between two questions who a board is
#define GOOD (PROGRAM_GOOD_MS / PERIOD_MS)
#define WHO 0x1018
enum { KIND = 2, MADE_FROM = 3, NUMBER = 4 };
enum { WHICH = 6 };                         // of PROGRAM_AT

own_board_t boards[OWN_BOARDS];

static struct {
    unsigned silent[OWN_BOARDS], asks[OWN_BOARDS];      // cycles since it was last heard; until it is asked
    unsigned good[OWN_BOARDS];                          // cycles it has been there without a break, up to GOOD
    bool kept[OWN_BOARDS];                              // it has said since then that its program is kept
    int every, next;                                    // beats between pictures, and until the next one
    look_said_t said;
    enum { UNKNOWN, TOOL_OFF_WANTED, TOOL_ON_WANTED } power, power_said;
} now;

// What it said last is worth nothing when it is silent, has started anew or is another tool: until it says so again, nobody knows how warm it is
static void forget(int b) {
    boards[b].at_the_tool_known = false;
    boards[b].senses.warm[0] = boards[b].senses.warm[1] = boards[b].nozzle = NO_VALUE;
}

void boards_start(void) {
    memset(boards, 0, sizeof boards);
    memset(&now, 0, sizeof now);
    for (int b = 0; b < OWN_BOARDS; b++) {
        forget(b);
        now.silent[b] = BOARD_SILENT_MS / PERIOD_MS;
    }
}

void boards_pictures(int every) {
    now.every = every;
    now.next = every > 0 ? 1 : 0;
}

void boards_power_the_tool(bool on) {
    now.power = on ? TOOL_ON_WANTED : TOOL_OFF_WANTED;
}

static void ask(int b, uint16_t index, uint8_t what) {
    const uint8_t data[8] = {0x40, (uint8_t) index, (uint8_t) (index >> 8), what};
    lines_say(OWN_LINE, 0x600 + BOARD[b].node, 8, data);
}

static void tell_to_keep(int b) {
    uint8_t data[8] = {0x23, PROGRAM_AT & 0xFF, PROGRAM_AT >> 8, 1};
    for (int i = 0; i < 4; i++) {
        data[4 + i] = (uint8_t) (boards[b].number >> (8 * i));
    }
    lines_say(OWN_LINE, 0x600 + BOARD[b].node, 8, data);
}

static void say_the_look(unsigned cycle, look_t look) {
    look_said_t out = {.look = (uint8_t) look, .every = (uint8_t) now.every, .next = (uint8_t) now.next, .phase = (uint8_t) (cycle * PERIOD_MS / 10 % 200)};
    bool same = out.look == now.said.look && out.every == now.said.every;
    if (cycle % BEAT == BEAT / 2 && (!same || cycle % LOOK_EVERY < BEAT)) {     // between two beats, so that "next" means the same to all
        if (lines_say(OWN_LINE, LOOK_SAID, sizeof out, (const uint8_t *) &out)) {
            now.said = out;
        }
    }
}

void boards_cycle(unsigned cycle, look_t look, bool rests) {
    for (int b = 0; b < OWN_BOARDS; b++) {
        if (now.silent[b] < BOARD_SILENT_MS / PERIOD_MS) {
            now.silent[b]++;
        } else {
            boards[b].state = BOARD_SILENT;
            forget(b);
        }
    }
    unsigned sync = cycle % SYNC_NUMBERS + 1;
    if (sync % BEAT == 0 && now.every > 0) {
        now.next = now.next > 1 ? now.next - 1 : now.every;
    }
    if (lines_waiting(OWN_LINE) > 2) {
        return;                                         // the line is dead or full: a sync that waits would only be late
    }
    const uint8_t number = (uint8_t) sync;
    lines_say(OWN_LINE, 0x080, 1, &number);
    say_the_look(cycle, look);
    if (now.power != UNKNOWN && (now.power != now.power_said || cycle % TOOL_POWER_EVERY == BEAT)) {
        const tool_power_said_t out = {.on = now.power == TOOL_ON_WANTED};
        now.power_said = lines_say(OWN_LINE, TOOL_POWER_SAID, sizeof out, (const uint8_t *) &out) ? now.power : UNKNOWN;
    }
    for (int b = 0; b < OWN_BOARDS; b++) {
        bool heard = now.silent[b] < BOARD_SILENT_MS / PERIOD_MS;
        if (heard && boards[b].state != BOARD_THERE && now.asks[b]-- == 0) {
            now.asks[b] = ASKS_EVERY;
            ask(b, WHO, KIND);
        }
        if (boards[b].state != BOARD_THERE) {
            now.good[b] = 0;
            now.kept[b] = false;
        } else if (now.good[b] < GOOD) {
            now.good[b]++;
        } else if (rests && !now.kept[b]) {
            now.good[b] -= PROGRAM_AGAIN_MS / PERIOD_MS;
            tell_to_keep(b);
        }
    }
}

static uint32_t get(const uint8_t *from, int size) {
    uint32_t value = 0;
    for (int i = 0; i < size; i++) {
        value |= (uint32_t) from[i] << (8 * i);
    }
    return value;
}

static void is_alive(int b, uint8_t how) {
    now.silent[b] = 0;
    if (how != 0x05 && boards[b].state == BOARD_THERE) {
        boards[b].state = BOARD_SILENT;                 // it has started anew
        forget(b);
        now.asks[b] = 0;
    }
}

static void says_who(int b, const uint8_t *data) {
    if (get(data + 1, 2) == PROGRAM_AT && data[3] == WHICH) {
        boards[b].program = data[0] == 0x43 ? get(data + 4, 4) : 0;
        ask(b, WHO, MADE_FROM);
        return;
    }
    if (get(data + 1, 2) == PROGRAM_AT) {
        now.kept[b] = now.kept[b] || (data[0] == 0x60 && data[3] == 1);
        sending_answer(b, data);
        return;
    }
    if (data[0] != 0x43 || get(data + 1, 2) != WHO) {
        return;
    }
    uint32_t value = get(data + 4, 4);
    if (data[3] == KIND) {
        boards[b].kind = value;
        ask(b, WHO, NUMBER);
        return;
    }
    if (data[3] == NUMBER) {
        boards[b].number = value;
        ask(b, PROGRAM_AT, WHICH);
        return;
    }
    if (data[3] != MADE_FROM) {
        return;
    }
    boards[b].mark = value;
    boards[b].state = boards[b].mark == OWN_MARK ? BOARD_THERE : BOARD_OTHER;
    if (boards[b].state == BOARD_THERE) {
        boards[b].alarm = 0;                            // it says it again when it is started
        const uint8_t start[2] = {0x01, BOARD[b].node};
        lines_say(OWN_LINE, 0x000, 2, start);
        now.said.look = LOOKS;                          // and it is told the look at the next beat
    }
}

bool boards_hear(const frame_t *frame) {
    int b = -1, kind = frame->id & 0x780;
    for (int k = 0; k < OWN_BOARDS; k++) {
        if (BOARD[k].node == (frame->id & 0x7F)) {
            b = k;
        }
    }
    if (b < 0) {
        return false;
    }
    if (kind == 0x700 && frame->size == 1) {
        is_alive(b, frame->data[0]);
    } else if (kind == 0x580 && frame->size == 8) {
        says_who(b, frame->data);
    } else if (kind == 0x080 && frame->size == 8) {
        boards[b].alarm = (uint16_t) get(frame->data, 2);
        boards[b].detail = (int16_t) get(frame->data + 3, 2);
        boards[b].struck = boards[b].struck || boards[b].alarm == ALARM_KNOCK;
    } else if (kind == MOTION_SAID && frame->size == sizeof(motion_said_t)) {
        memcpy(boards[b].felt, frame->data, sizeof(motion_said_t));
    } else if (kind == MOTION_REST_SAID && frame->size == sizeof(motion_rest_said_t)) {
        motion_rest_said_t said;
        memcpy(&said, frame->data, sizeof said);
        boards[b].felt[4] = said.push_yz[0];
        boards[b].felt[5] = said.push_yz[1];
        boards[b].magnet = said.magnet;
        boards[b].fresh = true;                         // it comes second
        gravity_felt(b, &boards[b].felt[3]);
    } else if (kind == SENSES_SAID && frame->size == sizeof(senses_said_t)) {
        memcpy(&boards[b].senses, frame->data, sizeof(senses_said_t));
        boards[b].warmth = (boards[b].senses.warm[0] != NO_VALUE) | (boards[b].senses.warm[1] != NO_VALUE) << 1;
    } else if (kind == AT_THE_TOOL_SAID && b == AT_FOREARM_BOARD && frame->size == sizeof(at_the_tool_said_t)) {
        memcpy(&boards[b].at_the_tool, frame->data, sizeof(at_the_tool_said_t));
        boards[b].at_the_tool_known = true;
    } else if (kind == PEAK_SAID && b == CLAMP_BOARD && frame->size == sizeof(peak_said_t)) {
        return true;                                    // for the watch, which tries the clamp
    } else if (kind == HEAT_SAID && b == AT_TOOL && frame->size == sizeof(heat_said_t)) {
        boards[b].nozzle = (int16_t) get(frame->data, 2);
    } else {
        return false;
    }
    return true;
}
