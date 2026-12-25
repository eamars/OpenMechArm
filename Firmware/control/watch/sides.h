// Is the control side joined to the arm, by something with an earth on the computer or by a wire that has rubbed through?
// Hardware/boards/control/README.md, "Are the two sides apart?", says how the circuit shows it.
#pragma once
#include <stdint.h>

#include "said.h"

void sides_start(uint64_t now);             // looks, joins them on purpose, looks again: 15 s. Then it goes on looking
sides_t sides_round(uint64_t now);          // every round. What it is once it is not "apart" it stays, until sides_start()
