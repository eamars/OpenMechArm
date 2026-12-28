// What every board of ours on CAN C has in common: a small CANopen device (CiA 301). It says that it is there, answers who it is, goes with the sync, and calls out
// when something is wrong. What it measures and what it does is the board's own. arm/buses.toml, [own], describes the line.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "frame.h"

#define OUR_LINE 0          // as lines.h counts them: the one all our boards sit on, or the tool's own for a tool

void device_start(uint8_t node, uint8_t kind, uint32_t number);     // kind: arm/buses.toml. number: its own, from the chip
void device_tick(uint32_t ms);                              // every millisecond, with the time since it started
int device_frame(const frame_t *frame);                     // every frame heard. The number of a sync, 1 to 240, or 0 when it was none
bool device_runs(void);                                     // the leader has started it: it may send its telegrams
bool device_led(void);                                      // it hears the leader, or has a moment ago
bool device_say(uint16_t said, const void *what, int size); // a telegram, by its ..._SAID. false: no room, it is lost
void device_alarm(uint16_t code, int16_t detail);           // 0 = it is over. The same one again says nothing
bool device_try(void);                                      // a new program has come: started on trial, arm/buses.toml, [program]. false: it is not whole, not for this kind of board, or this one is on trial itself

// What it needs from the chip, besides the line (lines.h)
void port_restart(void);
bool port_on_trial(void);                                   // this program was started to be tried and is not kept: whatever starts the board anew brings the old one back
void port_keep_program(void);                               // it is, from now on. Takes up to 0.4 s. The RP2350 stops its watchdog with this: it has to be set going again
uint8_t port_other_program(void);                           // for which kind of board the program in the other place was made. 0: there is none, or it is not whole
void port_try_program(void);                                // starts the board anew with that one, on trial
