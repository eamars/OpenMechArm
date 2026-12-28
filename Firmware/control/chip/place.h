// In which of the control board's two modules a program runs. Both debug plugs are alike, so either program may have come into the wrong one.
#pragma once
#include <stdbool.h>

bool place_is_first(void);                          // the first processor's place, not the watch's. Takes 5 ms, before anything is driven
void place_is_wrong(void);                          // drives nothing, goes on flashing its number (who.c), and does not come back
