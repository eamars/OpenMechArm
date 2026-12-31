#include "sides.h"

#include <stdbool.h>
#include <string.h>

#include "described.h"
#include "watch.h"

#define EACH (SIDES_EACH_MS * 1000u)
#define LOOK (SIDES_LOOK_MS * 1000u)
#define FULL 2048.0f                        // of 4096: with the sides apart the point swings half as far as the pin

static struct {
    enum { AS_THEY_ARE, JOINED_ON_PURPOSE, GOES_ON } step;
    sides_t found;
    bool blind;                             // a join made on purpose was not seen
    bool high;
    uint64_t began;
    uint32_t sum, count;                    // whole periods of the mains, so that its hum falls out of the mean
    float low;
} sides;

void sides_start(uint64_t now) {
    memset(&sides, 0, sizeof sides);
    sides.found = SIDES_BEING_TRIED;
    sides.began = now;
    port_swing(false);
    port_join(false);
}

static void swung(float share) {
    bool apart = share >= SIDES_LEAST && share <= SIDES_MOST;
    if (sides.step == JOINED_ON_PURPOSE) {
        port_join(false);
        sides.blind = apart;
        sides.step = GOES_ON;
    } else if (!apart) {
        sides.found = SIDES_JOINED;                         // until they are apart again: the plug is out
    } else if (sides.step == AS_THEY_ARE) {
        port_join(true);
        sides.step = JOINED_ON_PURPOSE;
    } else {
        sides.found = sides.blind ? SIDES_CANNOT_TELL : SIDES_APART;
    }
}

sides_t sides_round(uint64_t now) {
    uint64_t gone = now - sides.began;
    if (gone < EACH) {
        if (gone >= EACH - LOOK) {
            sides.sum += (uint32_t) port_point();
            sides.count++;
        }
        return sides.found;
    }
    float mean = sides.count > 0 ? (float) sides.sum / (float) sides.count : 0.0f;
    if (sides.high) {
        swung((mean - sides.low) / FULL);
    }
    sides.low = mean;
    sides.high = !sides.high;
    sides.sum = sides.count = 0;
    sides.began = now;
    port_swing(sides.high);
    return sides.found;
}
