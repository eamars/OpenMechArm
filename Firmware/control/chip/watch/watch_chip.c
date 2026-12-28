// The chip under the watch. Nothing holds the pin up for long: between any two pieces of work it looks whether the next round is due.
#include "chip.h"
#include "hardware/adc.h"
#include "hardware/gpio.h"
#include "lines.h"
#include "pico/time.h"
#include "place.h"
#include "usb.h"
#include "watch.h"

#define ROUND_US 125                                // between two changes of the pin (Hardware/boards/control/watch.py). 0.5 ms now and then does no harm
#define OFF_AFTER_US 20000                          // so long without a high, and the computer is off: the pin is its serial line too, which is never low for longer than 3 µs while it is on
#define PIECE 64                                    // bytes of what the computer says. The last ones of a message bring on all its work: 0.2 ms

static const uint8_t HEAR[] = {PIN_CAN_A_HEAR, PIN_CAN_B_HEAR, PIN_CAN_C_HEAR}, SAYS_GO[] = {PIN_BOX_1, PIN_BOX_2};
static const uint8_t READS[] = {PIN_GATES, PIN_BOX_1, PIN_BOX_2, PIN_COMPUTER_ON, PIN_SUPPLY, PIN_LINES_5V}, SETS[] = {PIN_LIFE, PIN_SWING, PIN_RELAY, PIN_CONTACT, PIN_TRIAL};

void port_pin(bool high) {
    gpio_put(PIN_LIFE, high);
}

bool port_open(void) {
    return !gpio_get(PIN_GATES);
}

void port_swing(bool high) {
    gpio_put(PIN_SWING, high);
}

void port_join(bool on) {
    gpio_put(PIN_RELAY, on);
}

void port_contact(bool high) {
    gpio_put(PIN_CONTACT, high);
}

void port_trial(bool high) {
    gpio_put(PIN_TRIAL, high);
}

int port_point(void) {
    return adc_read();
}

bool port_go(int contact) {
    return !gpio_get(SAYS_GO[contact]);
}

static void begin(void) {
    if (place_is_first()) {
        place_is_wrong();
    }
    for (unsigned k = 0; k < sizeof READS; k++) {
        gpio_init(READS[k]);
        gpio_disable_pulls(READS[k]);
    }
    for (unsigned k = 0; k < sizeof SETS; k++) {
        gpio_init(SETS[k]);
        gpio_set_dir(SETS[k], GPIO_OUT);
    }
    adc_init();
    adc_gpio_init(PIN_POINT);
    adc_select_input(PIN_POINT - ADC_BASE_PIN);
    usb_start();
    for (int line = 0; line < LINES_MOST; line++) {
        can_open(line, HEAR[line], -1);
    }
    watch_start();
}

int main(void) {
    program_start();
    begin();
    uint64_t start = time_us_64(), next = start, high = 0;      // high: when the computer's pin was so last
    for (;;) {
        int line;
        frame_t frame;
        uint8_t bytes[PIECE];
        uint64_t now = time_us_64();
        if (now >= next) {
            watch_round(now - start);
            program_lives();
            next = now + ROUND_US;
        } else if (can_heard(&line, &frame)) {
            watch_frame(line, &frame);
        } else {
            high = gpio_get(PIN_COMPUTER_ON) ? now : high;
            usb_go_on(high > 0 && now - high < OFF_AFTER_US);
            who_go_on();
            int size = usb_heard(bytes, PIECE);
            if (size > 0) {
                watch_told(bytes, size);
            }
        }
    }
}
