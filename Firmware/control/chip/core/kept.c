// What stays with the power off (port.h): near the end of the flash, outside of what new programs go into. Its last 4 KB stay unused: a program that comes by USB brings a block for them, against the
// chip's fault E10.
//
// Each time it goes onto a page of its own, with a number and a check, and the latest whole one counts. So a power cut leaves the one before. 256 pages one after the other: at ten an hour the flash
// lasts longer than the arm. Emptying 4 KB takes up to 0.4 s and is done at the start, for all but the pages in use.
#include <string.h>

#include "chip.h"
#include "hardware/flash.h"
#include "hardware/regs/addressmap.h"
#include "port.h"

#define SECTORS 16
#define A_SECTOR ((int) (FLASH_SECTOR_SIZE / FLASH_PAGE_SIZE))   // pages
#define PAGES (SECTORS * A_SECTOR)
#define PLACE (PICO_FLASH_SIZE_BYTES - (SECTORS + 1) * FLASH_SECTOR_SIZE)
#define EMPTIES 1000                                            // ms, at the most
#define TRIES 4

typedef struct {
    uint32_t number, size, check;
    uint8_t bytes[FLASH_PAGE_SIZE - 12];
} page_t;

_Static_assert(sizeof(page_t) == FLASH_PAGE_SIZE, "one page each");

static int last;                                    // page
static uint32_t number;                             // of the last one, 0 when there is none

// As it lies in the flash: past the cache, and past the shift the chip makes for a program in its second place
static const page_t *page(int k) {
    return (const page_t *) (XIP_NOCACHE_NOALLOC_NOTRANSLATE_BASE + PLACE) + k;
}

static uint32_t check(const page_t *its) {          // CRC-32
    uint32_t crc = ~its->number ^ its->size;
    for (uint32_t k = 0; k < its->size; k++) {
        crc ^= its->bytes[k];
        for (int bit = 0; bit < 8; bit++) {
            crc = crc >> 1 ^ (crc & 1 ? 0xEDB88320u : 0);
        }
    }
    return ~crc;
}

static bool whole(const page_t *its) {
    return its->number != 0 && its->number != UINT32_MAX && its->size <= sizeof its->bytes && its->check == check(its);
}

static bool empty(int k, int pages) {
    const uint32_t *word = (const uint32_t *) page(k), *end = (const uint32_t *) page(k + pages);
    while (word < end && *word == UINT32_MAX) {
        word++;
    }
    return word == end;
}

static void empties(int k) {
    program_waits(EMPTIES);
    flash_range_erase(PLACE + (uint32_t) (k / A_SECTOR) * FLASH_SECTOR_SIZE, FLASH_SECTOR_SIZE);
    program_waits(0);
}

void port_kept(void *to, int size) {
    last = PAGES - 1;
    number = 0;
    for (int k = 0; k < PAGES; k++) {
        if (whole(page(k)) && page(k)->number > number) {
            number = page(k)->number;
            last = k;
        }
    }
    memset(to, 0xFF, (size_t) size);
    if (number > 0 && page(last)->size == (uint32_t) size) {
        memcpy(to, page(last)->bytes, (size_t) size);
    }
    for (int k = 0; k < PAGES; k += A_SECTOR) {
        if ((number == 0 || k / A_SECTOR != last / A_SECTOR) && !empty(k, A_SECTOR)) {
            empties(k);
        }
    }
}

void port_keep(const void *from, int size) {
    static page_t next;
    if (size > (int) sizeof next.bytes) {
        return;
    }
    memset(&next, 0xFF, sizeof next);
    next.number = ++number;
    next.size = (uint32_t) size;
    memcpy(next.bytes, from, (size_t) size);
    next.check = check(&next);
    for (int k = 0; k < TRIES; k++) {
        last = (last + 1) % PAGES;
        if (!empty(last, 1)) {
            if (last % A_SECTOR != 0) {
                continue;                           // a power cut or a worn page has left something there
            }
            empties(last);                          // only after 240 of them without a start in between
        }
        flash_range_program(PLACE + (uint32_t) last * FLASH_PAGE_SIZE, (const uint8_t *) &next, FLASH_PAGE_SIZE);
        if (memcmp(page(last), &next, sizeof next) == 0) {
            return;
        }
    }
}
