// What the power box says: whether the arm may be driven. By its safety relay's two quick contacts: when they open, the joints lose their power 0.43 s later whatever anybody does.
// And by "48 V is there". While the contacts say "stop" that has to be away, or the supply runs on unasked. After it the signal has to come, or a wire that is off would look like that for ever.
// Once it is "go" only the contacts count.
#pragma once
#include <stdbool.h>

#include "said.h"

extern box_t box;                               // BOX_GO, or why not

void box_start(void);
void box_cycle(void);                           // every cycle
