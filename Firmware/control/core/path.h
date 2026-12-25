// The path the computer has sent ahead: one point for each cycle, every joint in pulses.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "said.h"

void path_start(const int32_t *stands);                     // forgets what it had; the next path begins where the arm stands
path_answer_t path_add(const int32_t *point, float step, bool last, int *joint);    // step: as rule.h has it. joint: which one it is about, when the point is refused
void path_cycle(int32_t *target);                           // where every joint goes next
int path_ahead(void);                                       // cycles of path in hand
bool path_moves(void);
void path_halt(void);                                       // it slows down along the path from now on, and takes no more of it, until path_start() or path_go_on()
void path_go_on(void);                          // after all, once it stands
