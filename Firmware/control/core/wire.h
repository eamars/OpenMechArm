// How a message is packed for the wire to the computer: its kind, its fields, a CRC-16, all of it as COBS with a 0 behind. arm/buses.toml describes it.
#pragma once
#include <stddef.h>
#include <stdint.h>

#include "said.h"

#define WIRE_ROOM ((int) (1 + sizeof(points_message_t) + 2 + 2))        // the longest message, packed

typedef struct {
    uint8_t bytes[WIRE_ROOM];
    int size;
} wire_in_t;

int wire_pack(uint8_t *packed, uint8_t kind, const void *message, int size);        // packed has WIRE_ROOM + 1 bytes. How many it takes

// One byte more has come. When it ends a message that is whole, how long that is: in->bytes then has its kind and its fields. Otherwise 0
int wire_take(wire_in_t *in, uint8_t byte);
