#include "chip.h"
#include "hardware/gpio.h"
#include "here.h"
#include "pico/time.h"
#include "reads.h"

void here_opens(void) {
    gpio_init(PIN_TOOL_REMEMBERS);
    gpio_disable_pulls(PIN_TOOL_REMEMBERS);         // the circuit drives it, always
    gpio_init(PIN_TOOL_ON);
    gpio_init(PIN_TOOL_OFF);
    gpio_set_dir(PIN_TOOL_ON, GPIO_OUT);
    gpio_set_dir(PIN_TOOL_OFF, GPIO_OUT);
    can_open(TOOL_LINE, PIN_TOOL_CAN_HEAR, PIN_TOOL_CAN_SEND);
}

void port_tool_power(bool on) {
    uint pin = on ? PIN_TOOL_ON : PIN_TOOL_OFF;
    gpio_put(pin, true);
    busy_wait_us(20);                               // the circuit wants 10
    gpio_put(pin, false);
}

void here_tick(uint32_t ms, const senses_said_t *senses) {
    mount_t mount = {.anew = reads_anew(), .reads = reads_now(IN_PRESENT), .volts = reads_volts(reads_now(IN_TOOL_VOLTS), IN_TOOL_VOLTS_STAND_FOR),
                     .between = reads_volts(reads_now(IN_BETWEEN), IN_BETWEEN_STAND_FOR), .amps = reads_amps(reads_mean(IN_TOOL_AMPS)),
                     .power = gpio_get(PIN_TOOL_REMEMBERS)};
    forearm_tick(ms, senses, &mount);
}
