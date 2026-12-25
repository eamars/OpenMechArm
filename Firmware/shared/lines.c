#include "lines.h"

#include <string.h>

#include "own.h"

#define QUEUE 32

static struct {
    frame_t queue[QUEUE];
    int first, count;           // in the queue
    int given;                  // with the CAN controller
    int stuck;
    uint32_t without;           // ms that something has waited and nothing was acknowledged
    uint32_t window, broken;    // when the frames were last counted, and how many had come to nothing by then
    uint32_t whole;             // since then
    bool dead, tries;
    uint32_t tried;             // when it last tried a frame on the dead line
} lines[LINES_MOST];

static int count;
static uint32_t now, goes_on, goes_on_since;      // ms, and from when

void lines_start(int count_) {
    memset(lines, 0, sizeof lines);
    count = count_;
    now = goes_on = 0;
    for (int line = 0; line < count; line++) {
        lines[line].broken = port_broken(line);
    }
}

static void pump(int line) {
    while (lines[line].count > 0 && port_send(line, &lines[line].queue[lines[line].first])) {
        lines[line].first = (lines[line].first + 1) % QUEUE;
        lines[line].count--;
        lines[line].given++;
    }
}

bool lines_say(int line, uint16_t id, uint8_t size, const uint8_t *data) {
    if (lines[line].dead) {
        if (lines[line].tries || now - lines[line].tried < DEAD_LINE_AGAIN_MS) {
            return false;
        }
        lines[line].tries = true;
        lines[line].tried = now;
    }
    if (lines[line].count == QUEUE) {
        return false;
    }
    frame_t *frame = &lines[line].queue[(lines[line].first + lines[line].count) % QUEUE];
    frame->id = id;
    frame->size = size;
    memset(frame->data, 0, sizeof frame->data);
    if (size > 0) {
        memcpy(frame->data, data, size);
    }
    lines[line].count++;
    pump(line);
    return true;
}

static void count_anew(int line) {
    lines[line].window = now;
    lines[line].broken = port_broken(line);
    lines[line].whole = 0;
}

static void is_well(int line) {
    lines[line].dead = lines[line].tries = false;
    lines[line].without = 0;
    count_anew(line);
}

void lines_sent(int line) {
    if (lines[line].given > 0) {
        lines[line].given--;
    }
    lines[line].stuck = 0;
    lines[line].without = 0;
    lines[line].whole++;
    if (lines[line].dead) {
        is_well(line);
    }
    pump(line);
}

void lines_heard(int line) {
    lines[line].whole++;
    if (lines[line].dead) {
        is_well(line);
    }
}

int lines_waiting(int line) {
    return lines[line].count + lines[line].given;
}

int lines_stuck(int line) {
    return lines[line].stuck;
}

bool lines_dead(int line) {
    return lines[line].dead;
}

void lines_drop(int line) {
    port_drop(line);
    lines[line].count = lines[line].given = lines[line].stuck = 0;
}

void lines_go_on(uint32_t ms) {
    goes_on = ms;
    goes_on_since = now;
    for (int line = 0; line < count; line++) {
        is_well(line);
    }
}

void lines_tick(uint32_t ms) {
    uint32_t since = ms - now;
    now = ms;
    if (goes_on > 0 && now - goes_on_since >= goes_on) {
        lines_go_on(0);
    }
    for (int line = 0; line < count; line++) {
        bool waits = lines_waiting(line) > 0;
        lines[line].stuck = waits ? lines[line].stuck + 1 : 0;
        if (lines[line].dead) {
            if (lines[line].tries && now + since - lines[line].tried > DEAD_LINE_TRIES_MS) {        // the next beat would be too late
                lines_drop(line);
                lines[line].tries = false;
            }
            continue;
        }
        if (goes_on > 0) {
            continue;
        }
        lines[line].without += waits ? since : 0;
        bool dead = lines[line].without >= DEAD_LINE_AFTER_MS;
        if (now - lines[line].window >= DEAD_LINE_AFTER_MS) {
            dead = dead || port_broken(line) - lines[line].broken > lines[line].whole;
            count_anew(line);
        }
        if (dead) {
            lines_drop(line);
            lines[line].dead = true;
            lines[line].tried = now;
        }
    }
}
