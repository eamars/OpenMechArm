// The computer's end of the wire: takes its messages, and says every cycle how things stand. arm/buses.toml says what the messages are and why nothing is confirmed.
//
// The chip's layer calls link_heard() with whatever has come in, and link_cycle() after each control_cycle(), from the same task.
#pragma once
#include <stdint.h>

void link_start(void);
void link_heard(const uint8_t *bytes, int size);
void link_cycle(void);
