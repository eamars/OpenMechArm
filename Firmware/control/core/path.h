// The path the computer has sent ahead: one point for each cycle, every joint in pulses.
#pragma once
#include <stdbool.h>
#include <stdint.h>

typedef enum { PATH_TAKEN, PATH_FULL, PATH_PAST_A_LIMIT, PATH_TOO_FAST, PATH_NOT_NOW } path_answer_t;

void path_start(const int32_t *stands);                     // forgets what it had; the next path begins where the arm stands
path_answer_t path_add(const int32_t *point, bool last, int *joint);     // joint: which one it is about, when the point is refused
void path_cycle(int32_t *target);                           // where every joint goes next
int path_ahead(void);                                       // cycles of path in hand
bool path_moves(void);
