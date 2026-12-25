// What the core needs from the chip, or from the PC in its place, besides the lines (Firmware/shared/lines.h).
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "frame.h"

// Its own yes or no to the gates that let its frames out. The other yes is the watch's. At the start it is no
void port_gates(bool yes);

// Bytes to the computer. False when there is no room for all of them: then none go
bool port_say(const uint8_t *bytes, int size);
