#include "device.h"

#include <string.h>

#include "own.h"

enum { NETWORK = 0x000, SYNC = 0x080, ANSWER = 0x580, QUESTION = 0x600, HEARTBEAT = 0x700 };
enum { STARTED = 0x00, WAITS = 0x7F, RUNS = 0x05, STOPPED = 0x04 };                                         // what the heartbeat says
#define QUEUE 16
enum { GO = 0x01, STAND = 0x02, BACK_TO_WAITING = 0x80, START_ANEW = 0x81, START_LINE_ANEW = 0x82 };         // what the leader says to all or to one

static struct {
    uint8_t node, state, kind;
    uint32_t number;
    uint32_t ms, said, leader;                              // now; its last heartbeat; the leader's last one
    bool heard;                                             // of the leader, ever
    uint16_t alarm;
    frame_t queue[QUEUE];                                   // a CAN controller has room for four, and a board may have more to say in one moment
    int first, count;
} now;

static void pump(void) {
    while (now.count > 0 && port_send(&now.queue[now.first])) {
        now.first = (now.first + 1) % QUEUE;
        now.count--;
    }
}

bool device_pass(const frame_t *frame) {
    if (now.count == QUEUE) {
        return false;
    }
    now.queue[(now.first + now.count++) % QUEUE] = *frame;
    pump();
    return true;
}

static bool say(uint16_t id, const void *what, int size) {
    frame_t frame = {.id = id, .size = (uint8_t) size};
    if (size > 0) {
        memcpy(frame.data, what, (size_t) size);
    }
    return device_pass(&frame);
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
    beat();
    now.state = WAITS;
}

void device_tick(uint32_t ms) {
    now.ms = ms;
    pump();
    if (!device_led()) {
        now.count = 0;                                      // the line is dead, or nobody leads: what waits would only be old when it is whole again
    }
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

// CANopen's SDO, the short form. There is nothing to write: a board that was made from the same text has the same numbers
static void question(const uint8_t *data) {
    uint32_t index = data[1] | (uint32_t) data[2] << 8, key = index << 8 | data[3], value;
    uint8_t answer[8] = {0x43, data[1], data[2], data[3]};
    bool known = true;
    switch (key) {
    case 0x100000: value = 0; break;                        // no profile of CiA's
    case 0x100100: value = now.alarm != 0; break;
    case 0x101800: value = 4; break;
    case 0x101801: value = 0; break;                        // no maker's number: we have none from CiA
    case 0x101802: value = now.kind; break;
    case 0x101803: value = OWN_MARK; break;
    case 0x101804: value = now.number; break;
    default: value = 0x06020000; known = false; break;      // no such thing here
    }
    if (known && data[0] != 0x40) {
        value = 0x06010002;                                 // can only be read
        known = false;
    }
    answer[0] = known ? 0x43 : 0x80;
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
    }
    return 0;
}
