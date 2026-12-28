// SK9822: a word of zeros, one word for each light, a word of zeros. The clock may pause at any time.
#include "board.h"
#include "chip.h"

#ifdef PIN_LIGHTS_DATA

#include "hardware/gpio.h"
#include "pico/time.h"

#define LIGHTS 8                                    // the most a board's supply is counted with

static struct {
    uint32_t wanted, shown;
    int next;                                       // word that goes out
    bool open;
} now;

static void opens(void) {
    for (int k = 0; k < 2; k++) {
        gpio_init(k ? PIN_LIGHTS_CLOCK : PIN_LIGHTS_DATA);
        gpio_set_dir(k ? PIN_LIGHTS_CLOCK : PIN_LIGHTS_DATA, GPIO_OUT);
    }
    now.shown = 0;
    now.next = LIGHTS + 2;
    now.open = true;
}

void port_lights(uint8_t red, uint8_t green, uint8_t blue, uint8_t bright) {
    now.wanted = 0xE0000000u | (uint32_t) bright << 24 | (uint32_t) blue << 16 | (uint32_t) green << 8 | red;
}

void lights_go_on(void) {
    if (!now.open) {
        opens();
    }
    if (now.next == LIGHTS + 2) {
        if (now.wanted == now.shown) {
            return;
        }
        now.shown = now.wanted;
        now.next = 0;
    }
    uint32_t word = now.next == 0 || now.next == LIGHTS + 1 ? 0 : now.shown;
    for (int bit = 31; bit >= 0; bit--) {           // about 24 µs
        gpio_put(PIN_LIGHTS_DATA, word >> bit & 1);
        busy_wait_at_least_cycles(35);
        gpio_put(PIN_LIGHTS_CLOCK, true);
        busy_wait_at_least_cycles(35);
        gpio_put(PIN_LIGHTS_CLOCK, false);
    }
    now.next++;
}

#else

void port_lights(uint8_t red, uint8_t green, uint8_t blue, uint8_t bright) {
    (void) red, (void) green, (void) blue, (void) bright;
}

void lights_go_on(void) {
}

#endif
