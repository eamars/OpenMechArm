// The speed rule of docs/safety.md: the tool goes no faster than UNTESTED_STEP a cycle on a path that nobody has tried in the simulator. And how far it is from a holder.
#pragma once
#define ANY_STEP 0.0f
#include <stdbool.h>
#include <stdint.h>

void rule_start(const int32_t *stands);                     // the arm stands here
void rule_tool(const int32_t *tip);                         // where the tool's tip is, seen from the tool face, in thousandths of a millimetre
bool rule_allows(const int32_t *point, float step);         // the next point of the path, mm a cycle at most, or ANY_STEP. What it allows, it takes as gone
float rule_goes(const int32_t *point);                      // mm that the fastest of its places would go from the last one that was allowed. Changes nothing
void rule_holder(const int32_t *stands);                    // the arm stands here, at a tool's holder
bool rule_at_holder(const int32_t *point);                  // whether the tool face is still near there
