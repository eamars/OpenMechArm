// What TinyUSB is built with: one serial port
#pragma once

#define CFG_TUSB_RHPORT0_MODE OPT_MODE_DEVICE
#define CFG_TUD_ENDPOINT0_SIZE 64
#define CFG_TUD_CDC 1
#define CFG_TUD_CDC_RX_BUFSIZE 512                  // full, and the computer waits
#define CFG_TUD_CDC_TX_BUFSIZE 512
