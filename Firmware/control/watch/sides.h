// Is the control side joined to the arm, by something with an earth on the computer or by a wire that has rubbed through?
// Hardware/boards/control/README.md, "Are the two sides apart?", says how the circuit shows it. It is said for a person: nothing stops for it.
#pragma once
#include <stdint.h>

#include "said.h"

void sides_start(uint64_t now);             // looks, joins them on purpose, looks again: 15 s. Then it goes on looking
sides_t sides_round(uint64_t now);          // every round. As it was found last
