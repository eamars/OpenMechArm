// The chip under the leader. A beat every PERIOD_MS, and in it: the cycle at once, then what the computer says, as much as is surely done before the next.
#include "chip.h"
#include "control.h"
#include "described.h"
#include "hardware/gpio.h"
#include "lines.h"
#include "link.h"
#include "pico/time.h"
#include "place.h"
#include "serial.h"

#define BEAT_US (PERIOD_MS * 1000)
#define PIECE 32                                    // bytes. The last ones of a message bring on all its work: ten points of path take 0.4 ms
#define PIECE_US 600                                // so long before the next beat no other piece is taken
#define MOST 256                                    // bytes in a beat: a whole message, ten points where one is used up

static const uint8_t NO[] = {PIN_CAN_A_NO, PIN_CAN_B_NO, PIN_CAN_C_NO}, HEAR[] = {PIN_CAN_A_HEAR, PIN_CAN_B_HEAR, PIN_CAN_C_HEAR}, SEND[] = {PIN_CAN_A_SEND, PIN_CAN_B_SEND, PIN_CAN_C_SEND};
static const uint8_t SAYS_GO[] = {PIN_BOX_1, PIN_BOX_2, PIN_SUPPLY}, READS[] = {PIN_BOX_1, PIN_BOX_2, PIN_SUPPLY, PIN_BOX_4, PIN_LINES_5V};
_Static_assert(sizeof NO == LINES, "one gate for each line");

void port_gates(bool yes) {
    for (int k = 0; k < LINES; k++) {
        gpio_put(NO[k], !yes);
    }
}

bool port_go(int contact) {
    return !gpio_get(SAYS_GO[contact]);
}

bool port_supply(void) {
    return !gpio_get(PIN_SUPPLY);
}

static void begin(void) {
    if (!place_is_first()) {
        place_is_wrong();
    }
    for (int k = 0; k < LINES; k++) {
        gpio_init(NO[k]);
        gpio_put(NO[k], true);
        gpio_set_dir(NO[k], GPIO_OUT);
    }
    for (unsigned k = 0; k < sizeof READS; k++) {
        gpio_init(READS[k]);
        gpio_disable_pulls(READS[k]);
    }
    serial_start();
    for (int line = 0; line < LINES; line++) {
        can_open(line, HEAR[line], SEND[line]);
    }
    control_start();
    link_start();
}

int main(void) {
    program_start();
    begin();
    int heard = 0;                                              // bytes in this beat
    for (uint64_t next = time_us_64() + BEAT_US;;) {
        int line;
        frame_t frame;
        uint64_t now = time_us_64();
        if (now >= next) {
            control_cycle();
            link_cycle();
            program_lives();
            heard = 0;
            next += BEAT_US;
            next = next > now ? next : now + BEAT_US;           // it was held up, by its flash. The joints do not want the missed beats all at once
        } else if (can_heard(&line, &frame)) {
            control_frame(line, &frame);
        } else if (heard < MOST && next - now > PIECE_US) {
            const uint8_t *bytes;
            int size = serial_heard(&bytes, PIECE);
            if (size > 0) {
                link_heard(bytes, size);
                heard += size;
            }
        }
        for (line = 0; line < LINES; line++) {
            for (int k = can_sent(line); k > 0; k--) {
                control_sent(line);
            }
        }
        serial_go_on();
        who_go_on();
    }
}
