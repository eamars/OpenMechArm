// The PC in the chip's place: the simulated lines and the computer are Python's, and hand over seven functions
#include "lines.h"
#include "port.h"

static bool (*sends)(int line, int id, int size, const uint8_t *data);
static void (*drops)(int line);
static unsigned (*broke)(int line);
static bool (*says)(const uint8_t *bytes, int size);
static void (*gates)(bool yes);
static void (*kept)(void *to, int size);
static void (*keeps)(const void *from, int size);

void pc_lines(bool (*send)(int, int, int, const uint8_t *), void (*drop)(int), unsigned (*broken)(int), bool (*say)(const uint8_t *, int), void (*gate)(bool),
              void (*has_kept)(void *, int), void (*keep)(const void *, int)) {
    sends = send;
    drops = drop;
    broke = broken;
    says = say;
    gates = gate;
    kept = has_kept;
    keeps = keep;
}

bool port_send(int line, const frame_t *frame) {
    return sends(line, frame->id, frame->size, frame->data);
}

void port_drop(int line) {
    drops(line);
}

uint32_t port_broken(int line) {
    return broke(line);
}

bool port_say(const uint8_t *bytes, int size) {
    return says(bytes, size);
}

void port_gates(bool yes) {
    gates(yes);
}

void port_kept(void *to, int size) {
    kept(to, size);
}

void port_keep(const void *from, int size) {
    keeps(from, size);
}
