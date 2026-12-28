#include "tool.h"

#define HERE_LINES 1
#define here_start(number) tool_start(TOOL_KIND, number)        // pins.h: Firmware/pins.toml says which tool it sits in
#define here_frame(line, frame) board_frame(frame)
#define here_tick(ms, senses) tool_tick(ms, senses, NO_VALUE)
