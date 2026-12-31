// The arm led by a hand that pushes at the tool: docs/developments_plans/ADR-019-led_by_hand says why it goes like this. The drives stay in the mode they always work in, and each joint's target gives way
// to what its gear feels: how far the gear is wound up, less what the arm's weight winds it up by. That weight the computer reckons and sends, again and again. When it does not, the arm stands.
#pragma once
#include <stdbool.h>
#include <stdint.h>

#include "said.h"

void led_start(void);                           // the arm stands, and rule_start() has been told where. Nobody pushes yet
void led_end(void);
led_t led_says(void);                           // LED_NO: it is not led
void led_weights(const int32_t *holds);         // mN·m that each joint has to give to hold the arm where it stands, + with its angle rising
void led_cycle(int32_t *target);                // where every joint goes next. It may have ended with that
