#include <string.h>

#include "arrives.h"
#include "boot/picoboot_constants.h"
#include "chip.h"
#include "device.h"
#include "hardware/flash.h"
#include "hardware/gpio.h"
#include "hardware/regs/addressmap.h"
#include "hardware/watchdog.h"
#include "pico/bootrom.h"
#include "pico/time.h"
#include "pico/unique_id.h"
#include "places.h"

#define HANGS 100                                   // ms
#define SILENT_US 50                                // the CAN part takes up to 45 to fall silent
#define EMPTIES 1000                                // ms at the most, for 4 KB of flash
#define ANSWERS_US 10000                            // so long the "yes, I try it" has to get out

static bool on_trial;
static uint32_t other;                              // where the other place begins in the flash. 0: this program lies in neither of the two, as after loading it by a debug probe
static uint64_t tries_at;                           // when that one is started, 0 = never

// A program on trial leaves the chip's watchdog alone. The chip has set it going, 16.7 s before the old program comes back: fed here, it would never do so
static void watched(void) {
    if (!on_trial) {
        watchdog_enable(HANGS, true);
    }
}

void program_start(void) {
    boot_info_t how;
    bool known = rom_get_boot_info(&how);
    on_trial = known && (how.tbyb_and_update_info & BOOT_TBYB_AND_UPDATE_FLAG_BUY_PENDING);
    other = !known ? 0 : how.partition == 0 ? PLACE_SECOND : how.partition == 1 ? PLACE_FIRST : 0;
    watched();
}

static void falls_silent(void) {
#ifdef PIN_CAN_SILENT
    gpio_put(PIN_CAN_SILENT, true);                 // or its pin to send on, let go, would hold the line for a moment
    busy_wait_us(SILENT_US);
#endif
}

void program_lives(void) {
    if (tries_at > 0 && time_us_64() >= tries_at) {
        falls_silent();
        rom_reboot(REBOOT2_FLAG_REBOOT_TYPE_FLASH_UPDATE | REBOOT2_FLAG_REBOOT_TO_ARM | REBOOT2_FLAG_NO_RETURN_ON_SUCCESS, 1, XIP_BASE + other, 0);
        port_restart();                             // the chip would not
    }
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
    falls_silent();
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

// Read back past the cache, and past the shift the chip makes for a program in its second place
bool port_write_other(uint32_t at, const uint8_t page[PAGE]) {
    if (other == 0 || at + PAGE > PLACE_SIZE) {
        return false;
    }
    if (at % FLASH_SECTOR_SIZE == 0) {
        program_waits(EMPTIES);
        flash_range_erase(other + at, FLASH_SECTOR_SIZE);
        program_waits(0);
    }
    flash_range_program(other + at, page, PAGE);
    return memcmp((const uint8_t *) XIP_NOCACHE_NOALLOC_NOTRANSLATE_BASE + other + at, page, PAGE) == 0;
}

// Its mark says that it is to be tried (PICO_CRT0_IMAGE_TYPE_TBYB), so the chip starts it only this way, and only once
void port_try_program(void) {
    tries_at = time_us_64() + ANSWERS_US;
}
