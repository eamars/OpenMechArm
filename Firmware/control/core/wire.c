#include "wire.h"

#include <string.h>

_Static_assert(WIRE_ROOM < 2 * 254, "what COBS adds is counted for this size");

static uint16_t crc(const uint8_t *bytes, int size) {
    uint16_t sum = 0xFFFF;
    for (int i = 0; i < size; i++) {
        sum ^= (uint16_t) (bytes[i] << 8);
        for (int bit = 0; bit < 8; bit++) {
            sum = (uint16_t) (sum & 0x8000 ? sum << 1 ^ 0x1021 : sum << 1);
        }
    }
    return sum;
}

int wire_pack(uint8_t *packed, uint8_t kind, const void *message, int size) {
    uint8_t plain[WIRE_ROOM];
    plain[0] = kind;
    memcpy(plain + 1, message, (size_t) size);
    uint16_t sum = crc(plain, 1 + size);
    plain[1 + size] = (uint8_t) sum;
    plain[2 + size] = (uint8_t) (sum >> 8);
    int code = 0, out = 1;
    for (int i = 0; i < 3 + size; i++) {
        if (plain[i] != 0) {
            packed[out++] = plain[i];
        }
        if (plain[i] == 0 || out - code == 255) {
            packed[code] = (uint8_t) (out - code);
            code = out++;
        }
    }
    packed[code] = (uint8_t) (out - code);
    packed[out++] = 0;
    return out;
}

static int unpacked(wire_in_t *in) {
    uint8_t *bytes = in->bytes;
    int at = 0, out = 0;
    while (at < in->size) {
        int code = bytes[at++];
        if (at + code - 1 > in->size) {
            return 0;
        }
        for (int i = 1; i < code; i++) {
            bytes[out++] = bytes[at++];
        }
        if (code < 255 && at < in->size) {
            bytes[out++] = 0;
        }
    }
    return out >= 3 && crc(bytes, out - 2) == (bytes[out - 2] | bytes[out - 1] << 8) ? out - 2 : 0;
}

int wire_take(wire_in_t *in, uint8_t byte) {
    if (byte != 0) {
        if (in->size < WIRE_ROOM) {
            in->bytes[in->size] = byte;
        }
        in->size += in->size <= WIRE_ROOM;                  // one too many says that it was no message of ours
        return 0;
    }
    int size = in->size > 0 && in->size <= WIRE_ROOM ? unpacked(in) : 0;
    in->size = 0;
    return size;
}
