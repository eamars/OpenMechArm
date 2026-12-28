// A new program for this board, as it comes over the line: written into the other of the two places, page by page. arm/buses.toml, [program], says how it goes.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "frame.h"

void arrives_start(void);
bool arrives_begins(uint32_t size);             // from the beginning, whatever had come before
void arrives_part(const frame_t *frame);        // the next PART bytes. One that is not the next is left out: the leader hears how much is here, and says the rest again
int32_t arrives_has(void);                      // bytes, without a gap. -1: none is coming, or its place does not take it
bool arrives_whole(uint32_t check);             // all of it is there, and its CRC-32 is this

// What it needs from the chip: 256 bytes into the other place, `at` bytes from its beginning. The first of each 4 KB empties those, which takes up to 0.4 s. true: it reads back the same
#define PAGE 256
bool port_write_other(uint32_t at, const uint8_t page[PAGE]);
