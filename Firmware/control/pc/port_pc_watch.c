// The PC in the place of the watch's chip: pin, gates and wire are Python's
#include "watch.h"

static void (*pins)(bool high);
static bool (*opens)(void);
static bool (*says)(const uint8_t *bytes, int size);

void pc_watch(void (*pin)(bool), bool (*open)(void), bool (*say)(const uint8_t *, int)) {
    pins = pin;
    opens = open;
    says = say;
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
