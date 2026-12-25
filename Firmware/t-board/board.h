// The T board: it feels, lights and gives a camera its pulse. Nothing that moves or stops the arm hangs on it. Hardware/boards/t-board/README.md is what it has to do,
// arm/buses.toml, [own], what it says.
//
// The chip's layer calls all of this from one task.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "device.h"
#include "own.h"

void board_start(int32_t ohms);                             // of the resistor in its plug: none that is known, and it stays silent
void board_frame(const frame_t *frame);                     // every frame heard
void board_felt(const int16_t turn[3], const int16_t push[3]);      // every sample of the motion sensor, in its own counts
void board_tick(uint32_t ms, const senses_said_t *senses);  // every millisecond, with what its eight inputs say

// What it needs from the chip, besides device.h
void port_beat(void);                                       // the edge the motion sensor samples on
void port_picture(void);                                    // the camera's pulse
void port_fan(bool on);
void port_lights(uint8_t red, uint8_t green, uint8_t blue, uint8_t bright);     // bright: 0 to 31, as an SK9822 takes it. 31 = 20 mA for each colour
