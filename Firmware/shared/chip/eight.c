#include "chip.h"
#include "hardware/gpio.h"
#include "hardware/i2c.h"
#include "pico/time.h"
#include "reads.h"

#ifdef PIN_EIGHT_DATA

#define EIGHT i2c0
#define ADDRESS 0x10
#define SPEED 400000
#define AFTER 6                                     // ms its reset takes, 5 at most, and as long after the power comes
#define MISSED 5                                    // ms without a whole answer, and the wires are set up anew
#define AGAIN 100                                   // ms until it is tried again when that did not help: on wires that hang each try holds the board up for 1 ms

enum { WRITE_ONE = 0x08 };                          // TLA2528: "single register write"
enum { GENERAL = 0x01, DATA = 0x02, SEQUENCE = 0x10, IN_TURN = 0x12 };       // its registers

static struct {
    uint8_t which;
    int inputs, waits, missed;
    enum { SLEEPS, STARTS_ANEW, READS_ON } is;
} now;

static bool tells(uint8_t where, uint8_t what) {
    uint8_t said[3] = {WRITE_ONE, where, what};
    return i2c_write_timeout_us(EIGHT, ADDRESS, said, sizeof said, false, 500) == sizeof said;
}

// The chip may have started anew in the middle of an answer. The part then holds the data low until it has got rid of its byte
static void frees_the_wires(void) {
    gpio_init(PIN_EIGHT_DATA);
    gpio_init(PIN_EIGHT_CLOCK);                     // both hang on resistors: low is driven, high is let go
    for (int k = 0; k < 9 && !gpio_get(PIN_EIGHT_DATA); k++) {
        gpio_set_dir(PIN_EIGHT_CLOCK, GPIO_OUT);
        busy_wait_us(3);
        gpio_set_dir(PIN_EIGHT_CLOCK, GPIO_IN);
        busy_wait_us(3);
    }
}

static void wakes(void) {
    frees_the_wires();
    i2c_init(EIGHT, SPEED);
    gpio_set_function(PIN_EIGHT_DATA, GPIO_FUNC_I2C);
    gpio_set_function(PIN_EIGHT_CLOCK, GPIO_FUNC_I2C);
    tells(GENERAL, 0x01);                           // it starts anew, as the chip may have done so without it. Whether it still says yes to that its paper leaves open
}

static bool sets_up(void) {
    bool well = tells(DATA, 0x10) && tells(IN_TURN, now.which) && tells(SEQUENCE, 0x01) && tells(SEQUENCE, 0x11);     // it says which input it was; these inputs; one after the other, by itself
    i2c_get_hw(EIGHT)->enable = 0;
    i2c_get_hw(EIGHT)->tar = ADDRESS;
    i2c_get_hw(EIGHT)->enable = 1;
    return well;
}

static void asks(void) {
    for (int k = 0; k < 2 * now.inputs; k++) {      // 16 at most: as many as the chip's I2C has room for
        i2c_get_hw(EIGHT)->data_cmd = I2C_IC_DATA_CMD_CMD_BITS | (k == 2 * now.inputs - 1 ? I2C_IC_DATA_CMD_STOP_BITS : 0);
    }
}

void eight_start(uint8_t which) {
    now.which = which;
    now.inputs = __builtin_popcount(which);
    reads_start();
    now.waits = AFTER;                              // the power may only just have come
}

// Two bytes for an input: twelve bits of it, and four that say which input it was
static bool takes(void) {
    uint16_t counts[READS] = {0};
    uint8_t seen = 0;
    if (i2c_get_read_available(EIGHT) != (size_t) (2 * now.inputs)) {
        return false;
    }
    for (int k = 0; k < now.inputs; k++) {
        uint16_t said = (uint16_t) ((i2c_get_hw(EIGHT)->data_cmd & 0xFF) << 8);
        said |= (uint16_t) (i2c_get_hw(EIGHT)->data_cmd & 0xFF);
        counts[said & (READS - 1)] = said >> 4;
        seen |= (uint8_t) (1u << (said & (READS - 1)));
    }
    if (seen != now.which) {
        return false;
    }
    reads_take(counts);
    return true;
}

void eight_go_on(void) {
    if (now.is == READS_ON && takes()) {
        now.missed = 0;
        asks();
        return;
    }
    reads_take(NULL);
    if (now.waits > 0 && --now.waits > 0) {
        return;
    }
    switch (now.is) {
    case SLEEPS:
        wakes();
        now.waits = AFTER;
        now.is = STARTS_ANEW;
        break;
    case STARTS_ANEW:
        if (sets_up()) {
            now.is = READS_ON;
            now.missed = 0;
            asks();
        } else {
            now.is = SLEEPS;
            now.waits = AGAIN;
        }
        break;
    case READS_ON:
        if (++now.missed >= MISSED) {
            now.is = SLEEPS;                        // it reads again 12 ms from now, before what it said last stops to count (reads.c)
        }
        break;
    }
}

#endif
