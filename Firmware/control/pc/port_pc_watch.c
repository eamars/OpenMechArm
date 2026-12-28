// The PC in the place of the watch's chip: pin, gates and wire are Python's
#include "watch.h"

static void (*pins)(bool high);
static bool (*opens)(void);
static bool (*says)(const uint8_t *bytes, int size);
static void (*swings)(bool high);
static void (*joins)(bool on);
static int (*points)(void);
static bool (*goes)(int contact);
static void (*feeds)(bool high);
static void (*tries)(bool high);

void pc_watch(void (*pin)(bool), bool (*open)(void), bool (*say)(const uint8_t *, int), void (*swing)(bool), void (*join)(bool), int (*point)(void), bool (*go)(int), void (*contact)(bool), void (*trial)(bool)) {
    pins = pin;
    opens = open;
    says = say;
    swings = swing;
    joins = join;
    points = point;
    goes = go;
    feeds = contact;
    tries = trial;
}

void port_swing(bool high) {
    swings(high);
}

void port_join(bool on) {
    joins(on);
}

void port_contact(bool high) {
    feeds(high);
}

void port_trial(bool high) {
    tries(high);
}

bool port_go(int contact) {
    return goes(contact);
}

int port_point(void) {
    return points();
}

void port_pin(bool high) {
    pins(high);
}

bool port_open(void) {
    return opens();
}

bool port_say(const uint8_t *bytes, int size) {
    return says(bytes, size);
}
