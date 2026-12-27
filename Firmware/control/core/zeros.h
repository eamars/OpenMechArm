// Whose zero is in doubt until its zero pin has shown it. Gravity tells it of two joints only (gravity.h). Any other that was found past its travel may have been turned in its seat by
// its stop, and nothing but its pin can tell. Nor does any other joint's sensor tell that its zero is not ours any more, as with a spare: so where each stood when it last spoke is remembered,
// and one that wakes elsewhere is in doubt. Both are kept with the power off.
#pragma once
#include "port.h"
#include "said.h"

void zeros_start(void);
bool zeros_cycle(bool look, bool driven, int *joint);   // look: the joints say where they stand. True: this joint has just been found past its travel, and was not in doubt before
void zeros_forget(int j);       // its zero is being taken, or a person doubts it: until its pin has shown it nobody knows it
void zeros_drive(void);         // the arm is about to be switched on: where the joints stood does not count any more
void zeros_shown(int j);        // its pin was in, and it says 0 since it started anew
zero_t zeros_say(int j);
bool zeros_doubt(int j);        // only what is remembered, without what gravity says
