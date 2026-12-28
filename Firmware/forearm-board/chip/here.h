#include "forearm.h"

#define HERE_LINES 2
#define here_start forearm_start
#define here_frame(line, frame) ((line) == TOOL_LINE ? forearm_tool_frame(frame) : forearm_frame(frame))
#define HERE_OPENS
void here_opens(void);                              // what only this board has
void here_tick(uint32_t ms, const senses_said_t *senses);
