#include "device.h"

#include <string.h>

#include "arrives.h"
#include "lines.h"
#include "own.h"

enum { NETWORK = 0x000, SYNC = 0x080, ANSWER = 0x580, QUESTION = 0x600, HEARTBEAT = 0x700 };
enum { STARTED = 0x00, WAITS = 0x7F, RUNS = 0x05, STOPPED = 0x04 };                                         // what the heartbeat says
enum { GO = 0x01, STAND = 0x02, BACK_TO_WAITING = 0x80, START_ANEW = 0x81, START_LINE_ANEW = 0x82 };         // what the leader says to all or to one
enum { KEEP = 1, BEGIN, HAS, TRY, HOW, WHICH };                                                              // a new program: arm/buses.toml, [program]
enum { AS_EVER, ON_TRIAL, JUST_KEPT };
#define NOT_NOW 0x08000022
#define NOT_THAT 0x06090030
#define NOT_STORED 0x08000020

static struct {
    uint8_t node, state, kind;
    uint32_t number;
    uint32_t ms, said, leader;                              // now; its last heartbeat; the leader's last one
    bool heard;                                             // of the leader, ever
    bool kept;                                              // it was told to keep its program, since it started, and has
    bool leaves;                                            // it has said yes to a new program, and goes on for a moment only
    uint16_t alarm;
} now;

static bool say(uint16_t id, const void *what, int size) {
    return lines_say(OUR_LINE, id, (uint8_t) size, what);
}

static void beat(void) {
    say(HEARTBEAT + now.node, &now.state, 1);
    now.said = now.ms;
}

void device_start(uint8_t node, uint8_t kind, uint32_t number) {
    memset(&now, 0, sizeof now);
    now.node = node;
    now.kind = kind;
    now.number = number;
    now.state = STARTED;
    arrives_start();
    beat();
    now.state = WAITS;
}

void device_tick(uint32_t ms) {
    now.ms = ms;
    if (now.ms - now.said >= BOARD_HEARTBEAT_MS) {
        beat();
    }
}

bool device_runs(void) {
    return now.state == RUNS;
}

bool device_led(void) {
    return now.heard && now.ms - now.leader <= BOARD_SILENT_MS;
}

bool device_say(uint16_t said, const void *what, int size) {
    return now.state == RUNS && say(said + now.node, what, size);
}

void device_alarm(uint16_t code, int16_t detail) {
    if (code != now.alarm) {
        uint8_t data[8] = {(uint8_t) code, (uint8_t) (code >> 8), code != 0, (uint8_t) detail, (uint8_t) ((uint16_t) detail >> 8)};
        now.alarm = say(SYNC + now.node, data, sizeof data) ? code : now.alarm;     // no room: said again the next time
    }
}

static void order(uint8_t what) {
    if (what == GO) {
        now.state = RUNS;
        now.alarm = 0;                                      // a leader that says this knows of none: what is wrong is said again
    } else if (what == STAND) {
        now.state = STOPPED;
    } else if (what == BACK_TO_WAITING) {
        now.state = WAITS;
    } else if (what == START_ANEW || what == START_LINE_ANEW) {
        port_restart();
    }
}

// The leader means the board with this number, and no other that says it sits in the same place
static uint32_t keep(uint32_t number) {
    if (number != now.number) {
        return NOT_THAT;
    }
    if (port_on_trial()) {
        port_keep_program();
        now.kept = true;
    }
    return port_on_trial() ? NOT_STORED : 0;
}

// Writing goes for a new program only: a board that was made from the same text has the same numbers. Why not, or 0
static uint32_t takes(uint32_t what, uint32_t value) {
    if (what == KEEP) {
        return keep(value);
    }
    if (what == BEGIN) {
        return port_on_trial() ? NOT_NOW : now.kind == 0 || value >> 24 != now.kind || !arrives_begins(value & 0xFFFFFF) ? NOT_THAT : 0;
    }
    if (arrives_has() < 0) {
        return NOT_NOW;
    }
    if (!arrives_whole(value)) {
        return NOT_STORED;
    }
    port_try_program();
    now.leaves = true;
    return 0;
}

// CANopen's SDO, the short form
static void question(const uint8_t *data) {
    uint32_t key = data[1] << 8 | (uint32_t) data[2] << 16 | data[3], value = data[4] | (uint32_t) data[5] << 8 | (uint32_t) data[6] << 16 | (uint32_t) data[7] << 24, no = 0;
    uint32_t of_program = key >> 8 == PROGRAM_AT ? data[3] : 0;
    bool writes = data[0] == 0x23;
    if (writes && (of_program == KEEP || of_program == BEGIN || of_program == TRY)) {
        no = takes(of_program, value);
        value = 0;
    } else if (of_program == HOW && now.leaves) {
        no = NOT_NOW;                                       // the leader means the new one
    } else if (of_program == HAS && data[0] == 0x40) {
        value = (uint32_t) arrives_has();
        no = arrives_has() < 0 ? NOT_NOW : 0;
    } else {
        switch (key) {
        case 0x100000: value = 0; break;                    // no profile of CiA's
        case 0x100100: value = now.alarm != 0; break;
        case 0x101800: value = 4; break;
        case 0x101801: value = 0; break;                    // no maker's number: we have none from CiA
        case 0x101802: value = now.kind; break;
        case 0x101803: value = OWN_MARK; break;
        case 0x101804: value = now.number; break;
        case PROGRAM_AT << 8 | WHICH: value = port_program(); break;
        case PROGRAM_AT << 8 | HOW: value = port_on_trial() ? ON_TRIAL : now.kept ? JUST_KEPT : AS_EVER; break;
        default: no = 0x06020000; break;                    // no such thing here
        }
        no = no == 0 && data[0] != 0x40 ? 0x06010002 : no;  // can only be read
        writes = false;
    }
    uint8_t answer[8] = {no ? 0x80 : writes ? 0x60 : 0x43, data[1], data[2], data[3]};
    value = no ? no : value;
    for (int i = 0; i < 4; i++) {
        answer[4 + i] = (uint8_t) (value >> (8 * i));
    }
    say(ANSWER + now.node, answer, sizeof answer);
}

int device_frame(const frame_t *frame) {
    if (frame->id == SYNC) {
        return frame->size == 1 && now.state == RUNS ? frame->data[0] : 0;
    }
    if (frame->id == HEARTBEAT + LEADER_NODE) {
        now.heard = true;
        now.leader = now.ms;
    } else if (frame->id == NETWORK && frame->size == 2 && (frame->data[1] == 0 || frame->data[1] == now.node)) {
        order(frame->data[0]);
    } else if (frame->id == QUESTION + now.node && frame->size == 8 && now.state != STOPPED) {
        question(frame->data);
    } else if (frame->id == PROGRAM_PART + now.node) {
        arrives_part(frame);
    }
    return 0;
}
