#include "place.h"

#include "chip.h"
#include "hardware/gpio.h"
#include "hardware/sync.h"
#include "pico/time.h"

#define TELLS 4                                     // on both: 10 kΩ hold it up in the first processor's place, nothing in the watch's (Hardware/boards/control/README.md)
#define LIGHT 16                                    // on the module, a WS2812
#define SHINES 0x101010u                            // white, as such lights do not agree on the order of their colours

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

static void shows(uint32_t colour) {
    uint32_t others = save_and_disable_interrupts();
    for (int bit = 23; bit >= 0; bit--) {           // at 150 MHz: 0.3 or 0.8 µs high, 1.2 in all
        bool one = colour >> bit & 1;
        gpio_put(LIGHT, true);
        busy_wait_at_least_cycles(one ? 120 : 45);
        gpio_put(LIGHT, false);
        busy_wait_at_least_cycles(one ? 60 : 135);
    }
    restore_interrupts(others);
}

void place_is_wrong(void) {
    gpio_init(LIGHT);
    gpio_set_dir(LIGHT, GPIO_OUT);
    for (unsigned k = 0;; k++) {
        shows(k / 5 % 2 ? 0 : SHINES);
        sleep_ms(50);
        program_lives();
    }
}
