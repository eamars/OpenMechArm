// The speed rule of docs/safety.md: the tool goes no faster than UNTESTED_STEP a cycle on a path that nobody has tried in the simulator.
#pragma once
#include <stdbool.h>
#include <stdint.h>

void rule_start(const int32_t *stands);                     // the arm stands here
void rule_tool(const int32_t *tip);                         // where the tool's tip is, seen from the tool face, in thousandths of a millimetre
bool rule_allows(const int32_t *point, bool tested);        // the next point of the path. What it allows, it takes as gone
