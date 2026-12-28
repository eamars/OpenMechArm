// The watch's own way to the computer: a serial port on USB
#pragma once
#include <stdbool.h>
#include <stdint.h>

void usb_start(void);
void usb_go_on(bool computer_is_on);                // as often as there is time. While the computer is off nothing of this board feeds it through the USB wires
int usb_heard(uint8_t *bytes, int most);
