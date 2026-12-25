// The PC in the chip's place: the simulated lines and the computer are Python's, and hand over four functions
#include "port.h"

static bool (*sends)(int line, int id, int size, const uint8_t *data);
static void (*drops)(int line);
static bool (*says)(const uint8_t *bytes, int size);
static void (*gates)(bool yes);

void pc_lines(bool (*send)(int, int, int, const uint8_t *), void (*drop)(int), bool (*say)(const uint8_t *, int), void (*gate)(bool)) {
    sends = send;
    drops = drop;
    says = say;
    gates = gate;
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

void port_gates(bool yes) {
    gates(yes);
}
