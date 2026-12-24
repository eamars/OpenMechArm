// What the core needs from the chip, or from the PC in its place. Everything that touches hardware is behind these three.
#pragma once
#include <stdbool.h>
#include <stdint.h>

typedef struct {
    uint16_t id;
    uint8_t size;
    uint8_t data[8];
} frame_t;

// Hands a frame to the line's CAN controller. False when it has no room; control_sent() says when there is some again
bool port_send(int line, const frame_t *frame);

// The CAN controller forgets every frame it has not got rid of
void port_drop(int line);

// Bytes to the computer. False when there is no room for all of them: then none go
bool port_say(const uint8_t *bytes, int size);
