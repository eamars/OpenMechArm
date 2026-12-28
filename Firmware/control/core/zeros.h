// Whose zero is in doubt until its zero pin has shown it. Gravity tells it of two joints only (gravity.h). Any other that was found past its travel may have been turned in its seat by
// its stop, and nothing but its pin can tell. Nor does any other joint's sensor tell that its zero is not ours any more, as with a spare: so where each stood when it last spoke is remembered,
// and one that wakes elsewhere is in doubt. Both are kept with the power off. So is which joint it was whose pin was in, and its raw zero (arm/buses.toml, [own_data]): by those a joint that was only
// turned is known from another one, and, once a real joint has shown that its raw count can be trusted, from one whose zero was set anew.
#pragma once
#include "port.h"
#include "said.h"

void zeros_start(void);
bool zeros_cycle(bool look, bool driven, int *joint);   // look: the joints say where they stand. True: this joint has just been found past its travel, and was not in doubt before
void zeros_forget(int j);       // its zero is being taken, or a person doubts it: until its pin has shown it nobody knows it
void zeros_drive(void);         // the arm is about to be switched on: where the joints stood does not count any more
void zeros_shown(int j);        // its pin was in, and it says 0 since it started anew
bool zeros_ours(int j, uint32_t number, int32_t raw);       // a person says so of a joint that was turned, or that this board has never seen. False: it is another one, or its pin is needed

typedef struct {
    uint32_t number;            // which joint it is, 0: it does not tell
    int32_t raw;                // its raw zero, pulses within one turn
    int32_t turned;             // pulses: by how much it stood elsewhere. 0 again once the arm is on
} woke_t;

const woke_t *zeros_woke(int j);        // as it was when it was last held against what is remembered, so that this and zeros_say() always speak of the same joint
zero_t zeros_say(int j);
bool zeros_doubt(int j);        // only what is remembered, without what gravity says
bool zeros_from_anywhere(int j);        // it is another joint, or may be one, or its zero was set anew: what it says of its angle tells nothing, and nor do limits reckoned from that
