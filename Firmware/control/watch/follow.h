// The path as the computer has sent it to the watch as well, and where on it the leader can be by now.
#pragma once
#include <stdbool.h>
#include <stdint.h>

void follow_start(const int32_t *stands);           // the arm stands here; what there was of a path is forgotten
bool follow_add(const int32_t *point);              // the path's next point. false: no room for it yet

// The last targets of a line's joints, and the microseconds since the line was looked at before. false: they are not where the path is by now
bool follow_line(int line, const int32_t *target, uint32_t since);
bool follow_together(void);                          // whether the lines are at the same place of the path
