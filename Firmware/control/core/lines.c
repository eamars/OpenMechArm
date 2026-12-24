#include "lines.h"

#include <string.h>

#include "described.h"

#define QUEUE 32

static struct {
    frame_t queue[QUEUE];
    int first, count;           // in the queue
    int given;                  // with the CAN controller
    int stuck;
} lines[LINES];

void lines_start(void) {
    memset(lines, 0, sizeof lines);
}

static void pump(int line) {
    while (lines[line].count > 0 && port_send(line, &lines[line].queue[lines[line].first])) {
        lines[line].first = (lines[line].first + 1) % QUEUE;
        lines[line].count--;
        lines[line].given++;
    }
}

bool lines_say(int line, uint16_t id, uint8_t size, const uint8_t *data) {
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

void lines_sent(int line) {
    if (lines[line].given > 0) {
        lines[line].given--;
    }
    lines[line].stuck = 0;
    pump(line);
}

int lines_waiting(int line) {
    return lines[line].count + lines[line].given;
}

int lines_stuck(int line) {
    return lines[line].stuck;
}

void lines_drop(int line) {
    port_drop(line);
    lines[line].count = lines[line].given = lines[line].stuck = 0;
}

void lines_cycle(void) {
    for (int line = 0; line < LINES; line++) {
        lines[line].stuck = lines_waiting(line) > 0 ? lines[line].stuck + 1 : 0;
    }
}
