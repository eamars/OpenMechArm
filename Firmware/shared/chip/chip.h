// The RP2350 under our programs. Each file beside this one is one thing the chip does. Pins: pins.h, which Firmware/pins.py writes from Firmware/pins.toml.
//
// All code runs from memory, not from flash: can2040 has 7 µs to acknowledge a frame, and a board goes on hearing while it writes its flash.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "frame.h"
#include "pins.h"

// can.c: the CAN lines, by can2040. Every line takes one of the chip's three PIO blocks
void can_open(int line, int hears, int sends);          // the two pins. sends -1: it only listens
bool can_heard(int *line, frame_t *frame);              // the next frame of somebody else's, in the order they came
bool can_heard_any(void);                               // whether there has been one since the start
int can_sent(int line);                                 // how many of ours got through since the last call

// program.c: which program runs, and that it runs
void program_start(void);                               // first of all
void program_lives(void);                               // at least every 100 ms, or the chip starts anew. A program on trial has 16.7 s whatever it says: that is the chip's own
void program_waits(uint32_t ms);                        // now comes something that takes so long; 0: it is over
uint32_t program_number(void);                          // the chip's own, no other has it

// who.c: which program this is
void who_go_on(void);                                   // as often as there is time: the module's own light says it, until the first frame comes

// eight.c: the part with eight inputs that measure
void eight_start(uint8_t which);                        // one bit for each input that is used
void eight_go_on(void);                                 // every millisecond: hands the last readings to reads.h, and asks for the next. Waits for nothing

// motion.c: the motion sensor
void motion_start(void);
bool motion_go_on(int16_t turn[3], int16_t push[3]);    // every millisecond: whether there is a new sample

// lights.c
void lights_go_on(void);                                // as often as there is time: one light at a time goes out, so nothing has to wait for them
