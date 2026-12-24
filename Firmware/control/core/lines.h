// What waits to be said on each line. The CAN controller itself has room for four frames only, and never gives up on one.
#pragma once
#include "port.h"

void lines_start(void);
bool lines_say(int line, uint16_t id, uint8_t size, const uint8_t *data);   // false when nothing more fits: the line does not get rid of anything
void lines_sent(int line);          // one of ours is through
int lines_waiting(int line);        // frames that are not through yet
int lines_stuck(int line);          // cycles since the last one got through, while others wait
void lines_drop(int line);
void lines_cycle(void);
