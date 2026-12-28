#pragma once
#include <stdint.h>

void serial_start(void);
int serial_heard(const uint8_t **bytes, int most);  // what has come in, a piece of it at a time. It has to be used before the next call
void serial_go_on(void);                            // as often as there is time
