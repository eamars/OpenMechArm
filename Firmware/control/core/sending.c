#include "sending.h"

#include <string.h>

#include "described.h"
#include "lines.h"
#include "own.h"

#define PART 6                                              // bytes in a frame, behind its number
#define PARTS 4                                             // in a cycle: a quarter of the line
#define AHEAD (120 * PART)                                  // bytes said and not yet heard of. The board has room for 256 frames while it empties 4 KB
#define ROOM 2048                                           // bytes from the computer, a power of 2
#define WAITING 8                                           // frames on the line, and no part is put behind them
#define EVERY(ms) ((ms) / PERIOD_MS)

enum { BEGIN = 2, HAS, TRY, HOW };                          // what PROGRAM_AT has, by its sub-index. 1 is "keep it": boards.c
enum { AS_EVER, ON_TRIAL, JUST_KEPT };                      // what HOW says
enum { NOT_NOW = 0x08000022 };                              // CANopen's: not in the state the device is in

static struct {
    program_t state;
    int board;
    uint32_t kind, size, check;
    uint32_t here, there, said;                             // bytes: from the computer; at the board; said to the board
    uint32_t looked;                                        // what had been said as the board was last asked how much it has
    unsigned waits, asks;                                   // cycles since something went on; until the board is asked again
    uint8_t bytes[ROOM];
} now;

void sending_start(void) {
    memset(&now, 0, sizeof now);
}

bool sending_on(void) {
    return now.state == PROGRAM_BEGINS || now.state == PROGRAM_COMES || now.state == PROGRAM_WHOLE || now.state == PROGRAM_TRIED;
}

static void becomes(program_t state) {
    now.state = state;
    now.waits = now.asks = 0;
}

bool sending_begins(int board, uint32_t size, uint32_t check, uint32_t kind) {
    if (sending_on() || board < 0 || board >= OWN_BOARDS || size == 0 || size > PROGRAM_MOST || kind > 0xFF) {
        return false;
    }
    sending_start();
    now.board = board;
    now.size = size;
    now.check = check;
    now.kind = kind;
    becomes(PROGRAM_BEGINS);
    return true;
}

void sending_piece(int board, uint32_t at, const uint8_t *bytes, int count) {
    if ((now.state != PROGRAM_BEGINS && now.state != PROGRAM_COMES) || board != now.board || at != now.here || count > (int) (now.size - now.here) || now.here + (uint32_t) count - now.there > ROOM) {
        return;
    }
    for (int k = 0; k < count; k++) {
        now.bytes[now.here++ % ROOM] = bytes[k];
    }
}

static void ask(uint8_t how, uint8_t what, uint32_t value) {
    uint8_t data[8] = {how, PROGRAM_AT & 0xFF, PROGRAM_AT >> 8, what};
    for (int i = 0; i < 4; i++) {
        data[4 + i] = (uint8_t) (value >> (8 * i));
    }
    lines_say(OWN_LINE, 0x600 + BOARD[now.board].node, sizeof data, data);
}

static void say_parts(void) {
    for (int n = 0; n < PARTS && lines_waiting(OWN_LINE) < WAITING; n++) {
        uint32_t size = now.here - now.said < PART ? now.here - now.said : PART;
        if (size == 0 || (size < PART && now.here < now.size) || now.said - now.there >= AHEAD) {
            return;
        }
        uint32_t number = now.said / PART;
        uint8_t data[8] = {(uint8_t) number, (uint8_t) (number >> 8)};
        for (uint32_t k = 0; k < size; k++) {
            data[2 + k] = now.bytes[(now.said + k) % ROOM];
        }
        if (!lines_say(OWN_LINE, PROGRAM_PART + BOARD[now.board].node, (uint8_t) (2 + size), data)) {
            return;
        }
        now.said += size;
    }
}

void sending_cycle(void) {
    if (!sending_on()) {
        return;
    }
    if (now.state == PROGRAM_COMES) {
        say_parts();
    }
    if (++now.waits > EVERY(now.state == PROGRAM_TRIED ? PROGRAM_TRIED_MS : PROGRAM_PATIENCE_MS)) {
        becomes(PROGRAM_SILENT);
    } else if (now.asks > 0) {
        now.asks--;
    } else if (now.state == PROGRAM_BEGINS) {
        now.asks = EVERY(100);
        ask(0x23, BEGIN, now.kind << 24 | now.size);
    } else if (now.state == PROGRAM_COMES) {
        now.asks = EVERY(500);                              // or when it has answered. Never two at a time: an answer would be taken for that to the later one
        now.looked = now.said;
        ask(0x40, HAS, 0);
    } else if (now.state == PROGRAM_WHOLE) {
        now.asks = EVERY(100);
        ask(0x23, TRY, now.check);
    } else {
        now.asks = EVERY(250);
        ask(0x40, HOW, 0);
    }
}

static void has(uint32_t bytes) {
    if (bytes > now.size) {                                 // -1: what it wrote does not read back the same, or it has started anew
        becomes(PROGRAM_BROKEN);
        return;
    }
    now.asks = EVERY(6);
    if (bytes > now.there) {
        now.there = bytes;
        now.waits = 0;
    }
    if (now.there < now.looked || now.said < now.there) {
        now.said = now.there;                               // a part was lost, and it left out the ones behind it
    }
    if (now.there == now.size) {
        becomes(PROGRAM_WHOLE);
    }
}

void sending_answer(int board, const uint8_t *data) {
    uint32_t value = data[4] | (uint32_t) data[5] << 8 | (uint32_t) data[6] << 16 | (uint32_t) data[7] << 24;
    bool no = data[0] == 0x80;
    if (board != now.board) {
        return;
    }
    if (now.state == PROGRAM_BEGINS && data[3] == BEGIN) {
        becomes(no ? PROGRAM_REFUSED : PROGRAM_COMES);
    } else if (now.state == PROGRAM_COMES && data[3] == HAS) {
        has(no ? UINT32_MAX : value);
    } else if (now.state == PROGRAM_WHOLE && data[3] == TRY) {
        becomes(no && value != NOT_NOW ? PROGRAM_BROKEN : PROGRAM_TRIED);       // not now: it has none any more, as it is trying it already and its yes was lost
    } else if (now.state == PROGRAM_TRIED && data[3] == HOW && !no && value != ON_TRIAL) {
        becomes(value == JUST_KEPT ? PROGRAM_KEPT : PROGRAM_WENT_BACK);
    }
}

bool sending_tell(program_message_t *out) {
    *out = (program_message_t) {.board = (uint8_t) now.board, .state = (uint8_t) now.state, .size = now.size, .here = now.here, .there = now.there};
    return now.state != PROGRAM_NONE;
}
