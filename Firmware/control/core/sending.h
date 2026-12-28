// A new program on its way from the computer to one of our boards, one board at a time, while the arm is on its brakes: arm/buses.toml, [program].
//
// The computer hands it over in pieces, each with its place in the program, and hears how much is here. From here it goes on in parts of six bytes, and the board says how much it has. So what is
// lost on either way is said again from there, and nothing of it needs an answer of its own.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "said.h"

void sending_start(void);
bool sending_begins(int board, uint32_t size, uint32_t check, uint32_t kind);       // false: another is on its way, or there is no such board
void sending_piece(int board, uint32_t at, const uint8_t *bytes, int count);        // from the computer
void sending_cycle(void);
void sending_answer(int board, const uint8_t *data);        // the board's, to what was said to PROGRAM_AT
bool sending_on(void);                                      // it is on its way to the board, or the board tries it and may start anew any moment: the arm has to stay on its brakes
bool sending_tell(program_message_t *out);                  // false: there was none since this program started
