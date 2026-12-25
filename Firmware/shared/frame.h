// A classic CAN frame, as every program of ours passes it on
#pragma once
#include <stdint.h>

typedef struct {
    uint16_t id;
    uint8_t size;
    uint8_t data[8];
} frame_t;
