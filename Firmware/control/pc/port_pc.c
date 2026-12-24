// The PC in the chip's place: the simulated lines and the computer are Python's, and hand over three functions
#include "port.h"

static bool (*sends)(int line, int id, int size, const uint8_t *data);
static void (*drops)(int line);
static bool (*says)(const uint8_t *bytes, int size);

void pc_lines(bool (*send)(int, int, int, const uint8_t *), void (*drop)(int), bool (*say)(const uint8_t *, int)) {
    sends = send;
    drops = drop;
    says = say;
}

bool port_send(int line, const frame_t *frame) {
    return sends(line, frame->id, frame->size, frame->data);
}

void port_drop(int line) {
    drops(line);
}

bool port_say(const uint8_t *bytes, int size) {
    return says(bytes, size);
}
