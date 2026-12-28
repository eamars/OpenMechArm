#include "arrives.h"

#include <string.h>

#include "own.h"

#define HEAD 2                                  // bytes in each frame that say which part it is, counted from 0
#define PART (8 - HEAD)

static struct {
    uint32_t size, has, crc;
    bool comes;
    uint8_t page[PAGE];
} now;

void arrives_start(void) {
    memset(&now, 0, sizeof now);
}

bool arrives_begins(uint32_t size) {
    arrives_start();
    now.size = size;
    now.crc = UINT32_MAX;
    now.comes = size > 0 && size <= PROGRAM_MOST;
    return now.comes;
}

static void check(void) {
    for (int k = 0; k < PAGE; k++) {
        now.crc ^= now.page[k];
        for (int bit = 0; bit < 8; bit++) {
            now.crc = now.crc >> 1 ^ (now.crc & 1 ? 0xEDB88320u : 0);
        }
    }
}

// A program is a whole number of pages long (Firmware/build.py), so there is no last piece of one
void arrives_part(const frame_t *frame) {
    uint32_t at = (frame->data[0] | (uint32_t) frame->data[1] << 8) * PART;
    if (!now.comes || frame->size <= HEAD || at != now.has) {
        return;
    }
    for (int k = HEAD; k < frame->size && now.comes && now.has < now.size; k++) {
        now.page[now.has % PAGE] = frame->data[k];
        now.has++;
        if (now.has % PAGE == 0) {
            now.comes = port_write_other(now.has - PAGE, now.page);
            check();
        }
    }
}

int32_t arrives_has(void) {
    return now.comes ? (int32_t) now.has : -1;
}

bool arrives_whole(uint32_t crc) {
    return now.comes && now.has == now.size && ~now.crc == crc;
}
