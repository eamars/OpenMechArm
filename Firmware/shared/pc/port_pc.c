// The PC in the chip's place: lines, sensor, lights, fan and camera are Python's (sim/own_boards.py)
#include "arrives.h"
#include "board.h"
#include "lines.h"

static bool (*sends)(int line, int id, int size, const uint8_t *data);
static void (*drops)(int line);
static unsigned (*broke)(int line);
static int (*does)(int what, int value);
static int (*writes)(int at, const uint8_t *page);

enum { RESTART, BEAT_EDGE, PICTURE, FAN, LIGHTS, ON_TRIAL, KEEP, TRY, WHICH };

static int fan, lights;                     // as Python last heard

void pc_board(bool (*send)(int, int, int, const uint8_t *), void (*drop)(int), unsigned (*broken)(int), int (*what)(int, int), int (*write)(int, const uint8_t *)) {
    sends = send;
    drops = drop;
    broke = broken;
    does = what;
    writes = write;
    fan = lights = -1;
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

void port_restart(void) {
    does(RESTART, 0);
}

uint32_t port_program(void) {
    return (uint32_t) does(WHICH, 0);
}

bool port_on_trial(void) {
    return does(ON_TRIAL, 0);
}

void port_keep_program(void) {
    does(KEEP, 0);
}

bool port_write_other(uint32_t at, const uint8_t page[PAGE]) {
    return writes((int) at, page);
}

void port_try_program(void) {
    does(TRY, 0);
}

void port_beat(void) {
    does(BEAT_EDGE, 0);
}

void port_picture(void) {
    does(PICTURE, 0);
}

void port_fan(bool on) {
    if (on != fan) {
        does(FAN, fan = on);
    }
}

void port_lights(uint8_t red, uint8_t green, uint8_t blue, uint8_t bright) {
    int shows = bright << 24 | red << 16 | green << 8 | blue;
    if (shows != lights) {
        does(LIGHTS, lights = shows);
    }
}
