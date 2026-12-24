// The PC in the chip's place: the simulated lines are Python's, and hand over two functions
#include "port.h"

static bool (*sends)(int line, int id, int size, const uint8_t *data);
static void (*drops)(int line);

void pc_lines(bool (*send)(int, int, int, const uint8_t *), void (*drop)(int)) {
    sends = send;
    drops = drop;
}

bool port_send(int line, const frame_t *frame) {
    return sends(line, frame->id, frame->size, frame->data);
}

void port_drop(int line) {
    drops(line);
}
