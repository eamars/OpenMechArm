// The chip under a board of ours on the arm or in a tool. What only one of them has is in its own chip/ folder, behind here.h.
#include "board.h"
#include "chip.h"
#include "hardware/gpio.h"
#include "here.h"
#include "lines.h"
#include "pico/time.h"
#include "reads.h"
#include "sum.h"

#ifdef PIN_PICTURE

static int picture;                                 // milliseconds for which the camera's pin stays low yet, the one that has begun with them

void port_picture(void) {
    gpio_put(PIN_PICTURE, false);
    picture = 2;                                    // 1 ms at the least. The camera wants 0.1 (ADR-001, facts, "Our trigger output")
}

#else

void port_picture(void) {
}

#endif

void port_fan(bool on) {
#ifdef PIN_FAN
    gpio_put(PIN_FAN, on);
#else
    (void) on;
#endif
}

static void out(uint pin, bool rests) {
    gpio_init(pin);
    gpio_put(pin, rests);
    gpio_set_dir(pin, GPIO_OUT);
}

static senses_said_t senses(void) {
#ifdef PIN_EIGHT_DATA
    return (senses_said_t) {.warm = {reads_warm(reads_mean(IN_WARM_1)), reads_warm(reads_mean(IN_WARM_2))}, .volts = reads_volts(reads_mean(IN_VOLTS), IN_VOLTS_STAND_FOR),
                            .amps = reads_amps(reads_mean(IN_AMPS))};
#else
    return (senses_said_t) {.warm = {NO_VALUE, NO_VALUE}};
#endif
}

// Everything that is due every millisecond
static void beat(uint32_t from, uint32_t to) {
    int16_t turn[3], push[3];
#ifdef PIN_PICTURE
    if (picture > 0 && --picture == 0) {
        gpio_put(PIN_PICTURE, true);
    }
#endif
#ifdef PIN_EIGHT_DATA
    eight_go_on();
#endif
    if (motion_go_on(turn, push)) {
        board_felt(turn, push);
    }
    senses_said_t said = senses();
    while (from != to) {                            // each one, however late: the programs count on it
        here_tick(++from, &said);
    }
}

uint32_t port_program(void) {
    return PROGRAM_SUM;
}

int main(void) {
    program_start();
#ifdef PIN_FAN
    out(PIN_FAN, false);
#endif
#ifdef PIN_PICTURE
    out(PIN_PICTURE, true);
#endif
    out(PIN_CAN_SILENT, true);
#ifdef PIN_EIGHT_DATA
    eight_start(IN_ALL);
#endif
    motion_start();
    can_open(OUR_LINE, PIN_CAN_HEAR, PIN_CAN_SEND);
#ifdef HERE_OPENS
    here_opens();
#endif
    gpio_put(PIN_CAN_SILENT, false);
    busy_wait_us(50);                               // the CAN part takes up to 45, and the first word would come out as half a frame
    here_start(program_number());
    uint32_t since = to_ms_since_boot(get_absolute_time()), ms = 0;
    for (;;) {
        int line;
        frame_t frame;
        while (can_heard(&line, &frame)) {
            here_frame(line, &frame);
        }
        for (line = 0; line < HERE_LINES; line++) {
            for (int k = can_sent(line); k > 0; k--) {
                lines_sent(line);
            }
        }
        uint32_t now = to_ms_since_boot(get_absolute_time()) - since;
        if (now != ms) {
            beat(ms, now);
            ms = now;
            program_lives();
        } else {
            lights_go_on();                         // a frame waits for one of the two at the most
            who_go_on();
        }
    }
}
