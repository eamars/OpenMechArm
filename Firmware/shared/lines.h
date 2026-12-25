// What waits to be said on each CAN line, and when to say nothing. Every program of ours that sends does it through here.
//
// A CAN controller has room for four frames and never gives up on one. On a line where a wire touches 48 V, saying it again and again puts up to 3.6 W into the CAN part. So when for
// 100 ms nobody has acknowledged anything, or more frames were broken than whole, a program stops sending there. It listens and acknowledges all the same, and tries one frame a second, for
// 5 ms at most, until one is acknowledged, or it hears somebody else's. The figures: arm/buses.toml, "dead_line".
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "frame.h"

#define LINES_MOST 3

void lines_start(int count);
bool lines_say(int line, uint16_t id, uint8_t size, const uint8_t *data);   // false: nothing more fits, or the line is dead. It is lost then
void lines_sent(int line);          // one of ours is through
void lines_heard(int line);         // one of somebody else's is
int lines_waiting(int line);        // frames that are not through yet
int lines_stuck(int line);          // ticks since the last one got through, while others wait
bool lines_dead(int line);          // nothing is said on it now, but for the one try a second
void lines_drop(int line);
void lines_tick(uint32_t ms);       // at every beat of the program
void lines_go_on(uint32_t ms);      // for so long no line counts as dead, whatever becomes of the frames: the control board's gates are being tried, and that takes a leader that speaks

// What it needs from the chip
bool port_send(int line, const frame_t *frame);     // hands it to the line's CAN controller. False when that has no room; lines_sent() says when there is some again
void port_drop(int line);           // the CAN controller forgets every frame it has not got rid of. can2040 has to be set up anew for that
uint32_t port_broken(int line);     // frames that came to nothing so far, whoever sent them: can2040's parse_error, counted on when it is set up anew. Not its tx_attempt less tx_total: that counts
                                    // also when a frame has to let a more urgent one go first, and a busy line would look dead
