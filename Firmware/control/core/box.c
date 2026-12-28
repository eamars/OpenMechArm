#include "box.h"

#include <string.h>

#include "described.h"
#include "port.h"

#define STEADY (BOX_STEADY_MS / PERIOD_MS)

box_t box;

static struct {
    int stops, goes, there, away;               // cycles in a row: the contacts, and the 48 V
    bool opened[2];                             // that contact has read "stop" since the last "go"
    bool unasked;                               // the 48 V were there in the last moment in which the contacts said "stop"
} now;

void box_start(void) {
    memset(&now, 0, sizeof now);
    box = BOX_STOP;
}

static int longer(int cycles) {
    return cycles < STEADY ? cycles + 1 : STEADY;
}

void box_cycle(void) {
    bool go[2] = {port_go(0), port_go(1)}, both = go[0] && go[1];
    now.goes = both ? longer(now.goes) : 0;
    bool there = port_supply();
    now.there = there ? longer(now.there) : 0;
    now.away = there ? 0 : longer(now.away);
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
    if (!both) {
        now.unasked = now.away < STEADY;
    }
    box = now.goes < STEADY                     ? BOX_STOP
          : !now.opened[0] || !now.opened[1]    ? BOX_NOT_SEEN
          : now.unasked                         ? BOX_STILL_ON
          : now.there < STEADY                  ? BOX_NO_48_V
                                                : BOX_GO;
}
