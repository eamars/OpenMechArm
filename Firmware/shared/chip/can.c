#include "can2040.h"

#include <string.h>

#include "chip.h"
#include "hardware/clocks.h"
#include "hardware/irq.h"
#include "hardware/pio.h"
#include "lines.h"

#define BITS 1000000
#define ROOM 256                                        // frames, a power of 2: 25 ms of a full line

static struct {
    struct can2040 can;
    int hears, sends;
    uint32_t broken;                                    // before it was last set up anew
    volatile uint32_t sent;
    uint32_t told;
} lines[LINES_MOST];

static struct {
    frame_t frame;
    uint8_t line;
} heard[ROOM];
static volatile uint32_t in, out;
static volatile bool any;

static void comes(struct can2040 *can, uint32_t what, struct can2040_msg *msg) {
    int line = (int) can->pio_num;
    any = any || what == CAN2040_NOTIFY_RX;
    if (what == CAN2040_NOTIFY_TX) {
        lines[line].sent++;
    } else if (what == CAN2040_NOTIFY_RX && !(msg->id & (CAN2040_ID_EFF | CAN2040_ID_RTR)) && in - out < ROOM) {
        frame_t *frame = &heard[in % ROOM].frame;
        frame->id = (uint16_t) msg->id;
        frame->size = msg->dlc < 8 ? (uint8_t) msg->dlc : 8;
        memcpy(frame->data, msg->data, sizeof frame->data);
        heard[in % ROOM].line = (uint8_t) line;
        in = in + 1;
    }
}

static void line_0(void) { can2040_pio_irq_handler(&lines[0].can); }
static void line_1(void) { can2040_pio_irq_handler(&lines[1].can); }
static void line_2(void) { can2040_pio_irq_handler(&lines[2].can); }

static void begin(int line) {
    can2040_setup(&lines[line].can, (uint32_t) line);
    can2040_callback_config(&lines[line].can, comes);
    can2040_start(&lines[line].can, clock_get_hz(clk_sys), BITS, lines[line].hears, lines[line].sends);
}

void can_open(int line, int hears, int sends) {
    static const irq_handler_t HANDLER[LINES_MOST] = {line_0, line_1, line_2};
    uint irq = PIO_IRQ_NUM(PIO_INSTANCE(line), 0);
    lines[line].hears = hears;
    lines[line].sends = sends;
    irq_set_exclusive_handler(irq, HANDLER[line]);
    irq_set_priority(irq, PICO_HIGHEST_IRQ_PRIORITY);
    begin(line);
    irq_set_enabled(irq, true);
}

bool can_heard(int *line, frame_t *frame) {
    if (in == out) {
        return false;
    }
    *line = heard[out % ROOM].line;
    *frame = heard[out % ROOM].frame;
    __compiler_memory_barrier();
    out = out + 1;
    return true;
}

bool can_heard_any(void) {
    return any;
}

int can_sent(int line) {
    uint32_t sent = lines[line].sent;
    int fresh = (int) (sent - lines[line].told);
    lines[line].told = sent;
    return fresh;
}

bool port_send(int line, const frame_t *frame) {
    struct can2040_msg msg = {.id = frame->id, .dlc = frame->size};
    memcpy(msg.data, frame->data, sizeof msg.data);
    return can2040_transmit(&lines[line].can, &msg) == 0;
}

uint32_t port_broken(int line) {
    struct can2040_stats stats;
    can2040_get_statistics(&lines[line].can, &stats);
    return lines[line].broken + stats.parse_error;
}

void port_drop(int line) {
    lines[line].broken = port_broken(line);
    can2040_stop(&lines[line].can);
    begin(line);
    lines[line].told = lines[line].sent;
}
