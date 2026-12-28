#include "usb.h"

#include <string.h>

#include "pico/unique_id.h"
#include "port.h"
#include "tusb.h"

enum { TALKS, DATA, INTERFACES };
enum { LANGUAGE, MAKER, NAME, NUMBER, TEXTS };

static bool shown;

void usb_start(void) {
    const tusb_rhport_init_t how = {.role = TUSB_ROLE_DEVICE, .speed = TUSB_SPEED_FULL};
    tusb_init(0, &how);
    tud_disconnect();
}

void usb_go_on(bool computer_is_on) {
    if (computer_is_on != shown) {
        shown = computer_is_on;
        shown ? tud_connect() : tud_disconnect();
    }
    tud_task();
}

int usb_heard(uint8_t *bytes, int most) {
    return tud_cdc_available() > 0 ? (int) tud_cdc_read(bytes, (uint32_t) most) : 0;
}

bool port_say(const uint8_t *bytes, int size) {
    if (!tud_cdc_connected() || tud_cdc_write_available() < (uint32_t) size) {
        return false;
    }
    tud_cdc_write(bytes, (uint32_t) size);
    tud_cdc_write_flush();
    return true;
}

// ---- what TinyUSB asks: who this is
const uint8_t *tud_descriptor_device_cb(void) {
    static const tusb_desc_device_t DEVICE = {
        .bLength = sizeof(tusb_desc_device_t), .bDescriptorType = TUSB_DESC_DEVICE, .bcdUSB = 0x0200, .bDeviceClass = TUSB_CLASS_MISC, .bDeviceSubClass = MISC_SUBCLASS_COMMON,
        .bDeviceProtocol = MISC_PROTOCOL_IAD, .bMaxPacketSize0 = CFG_TUD_ENDPOINT0_SIZE, .idVendor = 0x2E8A, .idProduct = 0x0009,       // Raspberry Pi's for a serial port on an RP2350
        .bcdDevice = 0x0100, .iManufacturer = MAKER, .iProduct = NAME, .iSerialNumber = NUMBER, .bNumConfigurations = 1};
    return (const uint8_t *) &DEVICE;
}

const uint8_t *tud_descriptor_configuration_cb(uint8_t index) {
    static const uint8_t ALL[] = {TUD_CONFIG_DESCRIPTOR(1, INTERFACES, 0, TUD_CONFIG_DESC_LEN + TUD_CDC_DESC_LEN, 0, 100), TUD_CDC_DESCRIPTOR(TALKS, 0, 0x81, 8, 0x02, 0x82, 64)};
    (void) index;
    return ALL;
}

const uint16_t *tud_descriptor_string_cb(uint8_t index, uint16_t language) {
    static uint16_t text[1 + 32];
    char number[2 * PICO_UNIQUE_BOARD_ID_SIZE_BYTES + 1];
    const char *from = index == MAKER ? "OpenMechArm" : index == NAME ? "OpenMechArm watch" : number;
    int size = 1;
    (void) language;
    if (index >= TEXTS) {
        return NULL;
    }
    if (index == LANGUAGE) {
        text[1] = 0x0409;
    } else {
        pico_get_unique_board_id_string(number, sizeof number);
        for (size = 0; size < 32 && from[size]; size++) {
            text[1 + size] = (uint16_t) from[size];
        }
    }
    text[0] = (uint16_t) (TUSB_DESC_STRING << 8 | (2 * size + 2));
    return text;
}
