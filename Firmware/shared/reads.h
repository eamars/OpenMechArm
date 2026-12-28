// What the part with the eight inputs measures, as values. How a volt there is meant is in Firmware/pins.toml, "eight".
#pragma once
#include <stdbool.h>
#include <stdint.h>

#define READS 8

void reads_start(void);
void reads_take(const uint16_t counts[READS]);      // every millisecond, 12 bits each. NULL: the part does not answer
int32_t reads_now(int n);                           // mV at that input, the last reading. -1 when there is none
bool reads_anew(void);                              // whether there has been a reading since this was asked last. Whoever counts readings asks: one alone may be wrong
int32_t reads_mean(int n);                          // the mean of the last whole 64 readings. -1 when there is none

// of a mean. Without one: no temperature, nothing flows, no volts
int16_t reads_warm(int32_t millivolts);             // °C / 10, or NO_VALUE when the sensor is broken or shorted
int16_t reads_amps(int32_t millivolts);             // A / 100
uint16_t reads_volts(int32_t millivolts, float stands_for);     // V / 100. stands_for: volts for one at the input
