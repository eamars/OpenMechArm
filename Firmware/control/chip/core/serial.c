// The serial line to the computer. Both ways without the program: what comes goes round in a ring, what goes waits in one.
#include "serial.h"

#include <string.h>

#include "chip.h"
#include "hardware/dma.h"
#include "hardware/gpio.h"
#include "hardware/uart.h"
#include "port.h"
#include "said.h"

#define LINE uart0
#define COMES 13                                    // bits: 8 KB. The computer sends up to 3 KB at once as a path begins
#define GOES 2048                                   // bytes: ten times what is said in one cycle

static uint8_t came[1 << COMES] __attribute__((aligned(1 << COMES)));
static uint8_t goes[GOES];
static uint32_t taken, put, gone, going;            // counted on for ever. going: with the DMA
static int hears, says;

void serial_start(void) {
    uart_init(LINE, SERIAL_BAUD);
    gpio_set_function(PIN_COMPUTER_SEND, GPIO_FUNC_UART);
    gpio_set_function(PIN_COMPUTER_HEAR, GPIO_FUNC_UART);
    gpio_disable_pulls(PIN_COMPUTER_HEAR);
    hears = dma_claim_unused_channel(true);
    says = dma_claim_unused_channel(true);
    dma_channel_config how = dma_channel_get_default_config((uint) hears);
    channel_config_set_transfer_data_size(&how, DMA_SIZE_8);
    channel_config_set_read_increment(&how, false);
    channel_config_set_write_increment(&how, true);
    channel_config_set_ring(&how, true, COMES);
    channel_config_set_dreq(&how, uart_get_dreq(LINE, false));
    dma_channel_configure((uint) hears, &how, came, &uart_get_hw(LINE)->dr, dma_encode_endless_transfer_count(), true);
    how = dma_channel_get_default_config((uint) says);
    channel_config_set_transfer_data_size(&how, DMA_SIZE_8);
    channel_config_set_read_increment(&how, true);
    channel_config_set_write_increment(&how, false);
    channel_config_set_dreq(&how, uart_get_dreq(LINE, true));
    dma_channel_configure((uint) says, &how, &uart_get_hw(LINE)->dr, goes, 0, false);
}

int serial_heard(const uint8_t **bytes, int most) {
    uint32_t to = dma_channel_hw_addr((uint) hears)->write_addr - (uint32_t) (uintptr_t) came, from = taken % sizeof came;
    int there = (int) ((to >= from ? to : sizeof came) - from);
    there = there < most ? there : most;
    *bytes = came + from;
    taken += (uint32_t) there;
    return there;
}

void serial_go_on(void) {
    if (dma_channel_is_busy((uint) says)) {
        return;
    }
    gone += going;
    uint32_t from = gone % GOES, waits = put - gone;
    going = waits < GOES - from ? waits : GOES - from;
    if (going > 0) {
        dma_channel_transfer_from_buffer_now((uint) says, goes + from, going);
    }
}

bool port_say(const uint8_t *bytes, int size) {
    if ((uint32_t) size > GOES - (put - gone)) {
        return false;
    }
    for (int k = 0; k < size; k++) {
        goes[put++ % GOES] = bytes[k];
    }
    serial_go_on();
    return true;
}
