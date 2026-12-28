#include "place.h"

#include "chip.h"
#include "hardware/gpio.h"
#include "pico/time.h"

#define TELLS 4                                     // on both: 10 kΩ hold it up in the first processor's place, nothing in the watch's (Hardware/boards/control/README.md)

// The input stays off until its own pull-down has emptied the wire: the chip's fault E9 would hold it half-way up
bool place_is_first(void) {
    gpio_init(TELLS);
    gpio_set_input_enabled(TELLS, false);
    gpio_pull_down(TELLS);
    sleep_ms(5);
    gpio_set_input_enabled(TELLS, true);
    busy_wait_us(5);
    bool high = gpio_get(TELLS);
    gpio_disable_pulls(TELLS);
    return high;
}

void place_is_wrong(void) {
    for (;;) {
        who_go_on();
        program_lives();
    }
}
