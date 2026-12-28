#include "chip.h"
#include "device.h"
#include "hardware/flash.h"
#include "hardware/gpio.h"
#include "hardware/watchdog.h"
#include "pico/bootrom.h"
#include "pico/time.h"
#include "pico/unique_id.h"

#define HANGS 100                                   // ms
#define SILENT_US 50                                // the CAN part takes up to 45 to fall silent

static bool on_trial;

// A program on trial leaves the chip's watchdog alone. The chip has set it going, 16.7 s before the old program comes back: fed here, it would never do so
static void watched(void) {
    if (!on_trial) {
        watchdog_enable(HANGS, true);
    }
}

void program_start(void) {
    boot_info_t how;
    on_trial = rom_get_boot_info(&how) && (how.tbyb_and_update_info & BOOT_TBYB_AND_UPDATE_FLAG_BUY_PENDING);
    watched();
}

void program_lives(void) {
    if (!on_trial) {
        watchdog_update();
    }
}

void program_waits(uint32_t ms) {
    if (!on_trial) {
        watchdog_enable(ms > 0 ? ms : HANGS, true);
    }
}

uint32_t program_number(void) {
    pico_unique_board_id_t its;
    uint32_t number = 0;
    pico_get_unique_board_id(&its);
    for (unsigned k = 0; k < sizeof its.id; k++) {
        number ^= (uint32_t) its.id[k] << (8 * (k % 4));
    }
    return number;
}

void port_restart(void) {
#ifdef PIN_CAN_SILENT
    gpio_put(PIN_CAN_SILENT, true);                 // or its pin to send on, let go, would hold the line for a moment
    busy_wait_us(SILENT_US);
#endif
    watchdog_reboot(0, 0, 0);
    for (;;) {
        tight_loop_contents();
    }
}

bool port_on_trial(void) {
    return on_trial;
}

// The chip's own function, called as it is: the library's way to it switches the interrupts off, and the board would be deaf meanwhile. It stops the watchdog
void port_keep_program(void) {
    static uint8_t room[FLASH_SECTOR_SIZE] __attribute__((aligned(4)));
    rom_explicit_buy_fn keeps = (rom_explicit_buy_fn) rom_func_lookup_inline(ROM_FUNC_EXPLICIT_BUY);
    if (keeps(room, sizeof room) != BOOTROM_OK) {
        port_restart();
    }
    on_trial = false;
    watched();
}

// The flash is not divided into two places yet, so no other program can be there. Firmware/README.md, "Which program goes into which module"
uint8_t port_other_program(void) {
    return 0;
}

void port_try_program(void) {
}
