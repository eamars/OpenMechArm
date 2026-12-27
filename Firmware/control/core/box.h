// What the power box says by its safety relay's two quick contacts: whether the arm may be driven. When they open, the joints lose their power 0.43 s later whatever anybody does.
#pragma once
#include <stdbool.h>

#include "said.h"

extern box_t box;                               // BOX_GO, or why not

void box_start(void);
void box_cycle(void);                           // every cycle
