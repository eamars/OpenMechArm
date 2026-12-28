// Which program this is, told by the module's own light: it flashes FLASHES times, over and over, until the first frame on a CAN line shows that it is not alone. So a person sees what is on a loose
// module, and one that sits in its board disturbs nobody.
#include "chip.h"
#include "hardware/gpio.h"
#include "hardware/sync.h"
#include "pico/time.h"

#define SHINES 0x101010u                            // white, as such lights do not agree on the order of their colours. A 16th of what it can
#define ON 200                                      // ms
#define ONE 500                                     // from one flash to the next
#define PAUSE 1500

// A WS2812, at 150 MHz: 0.3 or 0.8 µs high, and at least 0.4 low. Only the high part has to be exact, so an interrupt waits for less than a microsecond
static void shows(uint32_t colour) {
    for (int bit = 23; bit >= 0; bit--) {
        bool one = colour >> bit & 1;
        uint32_t others = save_and_disable_interrupts();
        gpio_put(OWN_LIGHT, true);
        busy_wait_at_least_cycles(one ? 120 : 45);
        gpio_put(OWN_LIGHT, false);
        restore_interrupts(others);
        busy_wait_at_least_cycles(one ? 60 : 135);
    }
}

void who_go_on(void) {
    static enum { UNKNOWN, DARK, LIT } is;
    uint32_t at = to_ms_since_boot(get_absolute_time()) % (FLASHES * ONE + PAUSE);
    bool lit = !can_heard_any() && at < FLASHES * ONE && at % ONE < ON;
    if (is == UNKNOWN) {
        gpio_init(OWN_LIGHT);
        gpio_set_dir(OWN_LIGHT, GPIO_OUT);
    }
    if (is != (lit ? LIT : DARK)) {
        is = lit ? LIT : DARK;
        shows(lit ? SHINES : 0);
    }
}
