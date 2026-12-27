#include "box.h"

#include <string.h>

#include "described.h"
#include "port.h"

#define STEADY (BOX_STEADY_MS / PERIOD_MS)

box_t box;

static struct {
    int stops, goes;                            // cycles in a row
    bool opened[2];                             // that contact has read "stop" since the last "go"
} now;

void box_start(void) {
    memset(&now, 0, sizeof now);
    box = BOX_STOP;
}

void box_cycle(void) {
    bool go[2] = {port_go(0), port_go(1)}, both = go[0] && go[1];
    now.goes = !both ? 0 : now.goes < STEADY ? now.goes + 1 : STEADY;
    now.stops = both ? 0 : now.stops < BOX_LOOKS ? now.stops + 1 : BOX_LOOKS;
    if (box == BOX_GO && now.stops < BOX_LOOKS) {
        return;
    }
    if (box == BOX_GO) {
        now.opened[0] = now.opened[1] = false;
    }
    for (int i = 0; i < 2; i++) {
        now.opened[i] = now.opened[i] || !go[i];
    }
    box = now.goes < STEADY ? BOX_STOP : now.opened[0] && now.opened[1] ? BOX_GO : BOX_NOT_SEEN;
}
