// What every board of ours on the arm and in the tools does: it feels, lights, cools itself and gives a camera its pulse. arm/buses.toml, [own], is what it says.
//
// The chip's layer calls all of this from one task, and lines_sent() (lines.h) whenever a frame is through.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "device.h"
#include "own.h"

void board_waits(void);                                     // it has just started, and does not know yet where it is
void board_start(uint8_t node, uint8_t kind, uint32_t number);      // node 0: it cannot find out where it is, stays silent and says so with its lights
void board_frame(const frame_t *frame);                     // every frame heard
void board_felt(const int16_t turn[3], const int16_t push[3]);      // every sample of the motion sensor, in its own counts
void board_magnet(int32_t millivolts);                      // of the sensor that a big joint's magnet passes, each reading. A board that never calls it says NO_VALUE
void board_tick(uint32_t ms, const senses_said_t *senses);  // every millisecond, with what its eight inputs say. A temperature sensor near an end of its range: NO_VALUE

// What it needs from the chip, besides device.h
void port_beat(void);                                       // the edge the motion sensor samples on
void port_picture(void);                                    // the camera's pulse
void port_fan(bool on);
void port_lights(uint8_t red, uint8_t green, uint8_t blue, uint8_t bright);     // bright: 0 to 31, as an SK9822 takes it. 31 = 20 mA for each colour
