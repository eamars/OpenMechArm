// The watch: a second processor beside the leader. It hears what the leader says to the joints and what they answer, knows the path from the computer, and holds
// the leader's gates open as long as all of it is right. It cannot say anything on the lines. docs/developments_plans/ADR-003-who_controls_what says why it is so.
//
// It shares with the leader the numbers of arm/, the packing of the computer's messages and the sum of where the tool is (rule.c), nothing else.
//
// The chip's main loop calls watch_round() every 0.125 ms, and watch_frame() and watch_told() between two of them with whatever has come in. The pin is changed
// only from there, never by a timer: when the loop stands still the gates have to shut.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "port.h"

void watch_start(void);
void watch_frame(int line, const frame_t *frame);           // every frame that came through
void watch_told(const uint8_t *bytes, int size);            // from the computer
void watch_round(uint64_t now);                             // microseconds since it started

// What it needs from the chip besides port_say()
void port_pin(bool high);                                   // its sign of life
bool port_open(void);                                       // how its side of the gates stands, read back
void port_swing(bool high);                                 // the pin that swings the point between the two sides
void port_join(bool on);                                    // the relay that joins the two sides, for the test
void port_contact(bool high);                               // the hot tool's 24 V: their contact in the power box is shut while this keeps changing
void port_trial(bool high);                                 // the clamp at the arm's foot makes one push of current each time this goes up
int port_point(void);                                       // where the point is: 0 to 4095, 4096 = as high as the pin
