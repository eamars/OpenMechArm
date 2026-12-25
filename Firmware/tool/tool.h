// What the boards of all tools have in common: the tool says who it is, and feels, on its own line behind the forearm board. What heats, turns or grips is each tool's own.
#pragma once
#include <stdint.h>

void tool_start(uint8_t kind, uint32_t number);             // kind: arm/buses.toml, [[tool]]
