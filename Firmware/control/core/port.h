// What the core needs from the chip, or from the PC in its place, besides the lines (Firmware/shared/lines.h).
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "frame.h"

// Its own yes or no to the gates that let its frames out. The other yes is the watch's. At the start it is no
void port_gates(bool yes);

// One of the power box's two quick contacts, 0 or 1, as it reads at this moment. true: "go". A broken wire reads false
bool port_go(int contact);

// The power box's third signal, "48 V is there", as it reads at this moment. A broken wire reads false
bool port_supply(void);

// So many bytes that stay with the power off, all ones when nothing was ever kept. They come back as they were kept last, or as they were before that when the power went meanwhile, never a mix.
// Keeping them may take a few ms: it is asked for only while nothing is driven, some ten times an hour of use at most. Their place lies outside both places
// that firmware goes into, so that new firmware leaves it alone
void port_kept(void *to, int size);
void port_keep(const void *from, int size);

// Bytes to the computer. False when there is no room for all of them: then none go
bool port_say(const uint8_t *bytes, int size);
