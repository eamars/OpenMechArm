#include "chip.h"
#include "hardware/gpio.h"
#include "hardware/spi.h"
#include "own.h"

#define SENSOR spi1
#define SPEED 8000000
#define AFTER 30                                    // ms from its power until it can be spoken to
#define MISSED 400                                  // ms without a sample, and it is set up anew
#define FINDS 4                                     // beats it needs until its samples are true
#define LOSES 60                                    // ms without a beat, and it has to find it again

enum { WIRES = 0x03, SAMPLES = 0x06, WHO = 0x0F, PUSH = 0x10, TURN = 0x11, COMMON = 0x12, EDGE = 0x13, TURN_RANGE = 0x15, PUSH_RANGE = 0x17, READY = 0x1E, VALUES = 0x22 };   // LSM6DSV16X
enum { IT_IS = 0x70, FOLLOWS = 0x30, NEAR_400 = 0x08 };         // follows the beat; of the rates it can keep to a beat, the one within a third of ours

static struct {
    enum { SLEEPS, STARTS_ANEW, LISTENS, RUNS } is;
    int waits, missed;
    int beats, since;                               // beats in a row, and ms since the last one
    int high;                                       // beats of a millisecond for which the beat's pin still is
} now;

static void selects(bool on) {
    gpio_put(PIN_MOTION_SELECT, !on);
}

static void tells(uint8_t where, uint8_t what) {
    uint8_t said[2] = {where, what};
    selects(true);
    spi_write_blocking(SENSOR, said, sizeof said);
    selects(false);
}

static void asks(uint8_t where, void *what, size_t size) {
    where |= 0x80;
    selects(true);
    spi_write_blocking(SENSOR, &where, 1);
    spi_read_blocking(SENSOR, 0, what, size);
    selects(false);
}

void motion_start(void) {
    spi_init(SENSOR, SPEED);
    spi_set_format(SENSOR, 8, SPI_CPOL_1, SPI_CPHA_1, SPI_MSB_FIRST);
    gpio_set_function(PIN_MOTION_CLOCK, GPIO_FUNC_SPI);
    gpio_set_function(PIN_MOTION_TO, GPIO_FUNC_SPI);
    gpio_set_function(PIN_MOTION_FROM, GPIO_FUNC_SPI);
    gpio_pull_up(PIN_MOTION_FROM);                  // a pull-down would leave it half-way up when nobody drives it: the chip's fault E9
    gpio_init(PIN_MOTION_SELECT);
    gpio_put(PIN_MOTION_SELECT, true);
    gpio_set_dir(PIN_MOTION_SELECT, GPIO_OUT);
    gpio_init(PIN_MOTION_BEAT);
    gpio_set_dir(PIN_MOTION_BEAT, GPIO_OUT);
    now.is = SLEEPS;
    now.waits = AFTER;
}

// It has to sleep while it is told to follow a beat, and gets its rate only once the beat is there (ST's AN5763, 3.3)
static void sets_up(void) {
    tells(WIRES, 0x01);                             // SPI alone
    tells(COMMON, 0x44);                            // both bytes of a value belong together; on to the next register by itself
    tells(SAMPLES, BEAT / 2);
    tells(PUSH, FOLLOWS);
    tells(TURN, FOLLOWS);
    tells(EDGE, 0x01);                              // the rising one
    tells(TURN_RANGE, 0x02);                        // 500 degrees a second
    tells(PUSH_RANGE, 0x03);                        // 16 g
}

void port_beat(void) {
    gpio_put(PIN_MOTION_BEAT, true);
    now.beats += now.beats < FINDS;
    now.since = 0;
    now.high = 2;                                   // so that it is so for 1 ms at the least. The sensor wants 5 µs
    if (now.is == LISTENS) {
        tells(PUSH, FOLLOWS | NEAR_400);
        tells(TURN, FOLLOWS | NEAR_400);
        now.is = RUNS;
        now.missed = 0;
        now.beats = 0;
    }
}

bool motion_go_on(int16_t turn[3], int16_t push[3]) {
    uint8_t said;
    int16_t values[6];
    if (now.high > 0 && --now.high == 0) {
        gpio_put(PIN_MOTION_BEAT, false);
    }
    if (++now.since > LOSES) {
        now.beats = 0;
        now.since = LOSES;
    }
    if (now.waits > 0 && --now.waits > 0) {
        return false;
    }
    switch (now.is) {
    case SLEEPS:
        asks(WHO, &said, 1);
        if (said == IT_IS) {
            tells(PUSH, 0);
            tells(TURN, 0);
            tells(COMMON, 0x01);                    // starts anew, as the chip may have done so without it. 0.15 ms
            now.is = STARTS_ANEW;
            now.waits = 2;
        } else {
            now.waits = AFTER;
        }
        return false;
    case STARTS_ANEW:
        sets_up();
        now.is = LISTENS;
        return false;
    case LISTENS:
        return false;
    case RUNS:
        break;
    }
    asks(READY, &said, 1);
    if ((said & 0x43) != 3) {                       // one of these is never set: a wire that nobody drives reads all ones
        if (++now.missed >= MISSED) {
            now.is = SLEEPS;
        }
        return false;
    }
    now.missed = 0;
    asks(VALUES, values, sizeof values);
    for (int i = 0; i < 3; i++) {
        turn[i] = values[i];
        push[i] = values[3 + i];
    }
    return now.beats == FINDS;
}
