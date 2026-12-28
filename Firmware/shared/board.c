#include "board.h"

#include <math.h>
#include <stdlib.h>
#include <string.h>

#include "lines.h"

#define FULL_BRIGHT 15                      // of 31: 10 mA for each colour, what the board's fuse and supply are counted with
#define FOLLOWS 16                          // samples: how fast it takes a new push for the usual one. 30 ms
#define KNOCK_IN 4                          // samples
#define KNOCK_LASTS 200                     // ms until the next one counts as another
#define COOLER 30                           // °C / 10 less, and it is no longer too warm

static struct {
    bool known, waits;
    uint32_t ms, breath;                    // now; when the lights' two seconds last began
    int32_t turn[3], push[3];               // the samples since the last value sent
    int count;
    int32_t magnet;                         // mV, the readings since then
    int magnets;
    int32_t usual[3];                       // times FOLLOWS
    int32_t off[KNOCK_IN][3];               // how far the last samples were off the usual push
    int last;
    bool settled, hot, fan, struck;
    uint32_t knocked;
    int16_t how_hard;                       // mm/s
    look_said_t look;
    bool was_led;                           // since it started
    int until_picture;                      // beats
} now;

void board_waits(void) {
    memset(&now, 0, sizeof now);
    now.look.look = LOOK_RESTS;
    now.waits = true;
}

void board_start(uint8_t node, uint8_t kind, uint32_t number) {
    memset(&now, 0, sizeof now);
    now.look.look = LOOK_RESTS;
    now.known = node != 0;
    if (now.known) {
        device_start(node, kind, number);
    }
}

static void say_what_it_felt(void) {
    if (now.count == 0) {
        return;                             // the sensor says nothing: no value is better than an old one
    }
    motion_said_t first;
    motion_rest_said_t rest;
    int16_t push[3];
    for (int i = 0; i < 3; i++) {
        first.turn[i] = (int16_t) (now.turn[i] / now.count);
        push[i] = (int16_t) (now.push[i] / now.count);
        now.turn[i] = now.push[i] = 0;
    }
    first.push_x = push[0];
    rest.push_yz[0] = push[1];
    rest.push_yz[1] = push[2];
    rest.magnet = now.magnets > 0 ? (int16_t) (now.magnet / now.magnets) : NO_VALUE;
    now.count = now.magnets = 0;
    now.magnet = 0;
    device_say(MOTION_SAID, &first, sizeof first);
    device_say(MOTION_REST_SAID, &rest, sizeof rest);
}

static void beat(void) {
    port_beat();
    if (now.until_picture > 0 && --now.until_picture == 0) {
        now.until_picture = now.look.every;
        port_picture();
    }
}

void board_frame(const frame_t *frame) {
    lines_heard(OUR_LINE);
    if (!now.known) {
        return;
    }
    int sync = device_frame(frame);
    if (sync % MEAN == 0 && sync > 0) {
        say_what_it_felt();
    }
    if (sync % BEAT == 0 && sync > 0) {
        beat();
    }
    if (frame->id == LOOK_SAID && frame->size == sizeof now.look) {
        memcpy(&now.look, frame->data, sizeof now.look);
        now.was_led = true;
        now.until_picture = now.look.every > 0 ? now.look.next : 0;
        now.breath = now.ms - now.look.phase * 10u;
    }
}

// A knock is speed lost in a moment, not a high push: a hard thing pushes as hard when it is touched slowly, but there is little speed to lose
void board_felt(const int16_t turn[3], const int16_t push[3]) {
    int64_t away = 0;
    now.last = (now.last + 1) % KNOCK_IN;
    for (int i = 0; i < 3; i++) {
        now.turn[i] += turn[i];
        now.push[i] += push[i];
        now.usual[i] = now.settled ? now.usual[i] : push[i] * FOLLOWS;
        int32_t *off = &now.off[now.last][i], lost = 0;
        *off = push[i] - now.usual[i] / FOLLOWS;
        now.usual[i] += *off;
        for (int k = 0; k < KNOCK_IN; k++) {
            lost += now.off[k][i];
        }
        away += (int64_t) lost * lost;
    }
    now.settled = true;
    now.count++;
    if (away > (int64_t) KNOCK * KNOCK && !now.struck) {
        now.struck = true;
        now.knocked = now.ms;
        now.how_hard = (int16_t) fminf(sqrtf((float) away) * KNOCK_UNIT, INT16_MAX);
        device_alarm(ALARM_KNOCK, now.how_hard);
    }
}

void board_magnet(int32_t millivolts) {
    if (now.count > 0) {                    // the same time as the samples of the motion sensor, which the leader gets it with
        now.magnet += millivolts;
        now.magnets++;
    }
}

// What the lights show: the leader's wish, or by itself that it has lost the leader, or does not know where it is
static void light(void) {
    int look = now.waits ? LOOK_RESTS : !now.known ? LOOK_FAULT : device_led() && now.look.look < LOOKS ? now.look.look : now.was_led ? LOOK_ALONE : LOOK_RESTS, share = 100;
    uint32_t in = (now.ms - now.breath) % 2000;
    if (LOOK[look].how == BLINKS) {
        share = in % 1000 < 500 ? 100 : 0;
    } else if (LOOK[look].how == BREATHES) {
        share = 10 + 90 * abs((int) in - 1000) / 1000;
    }
    port_lights(LOOK[look].red, LOOK[look].green, LOOK[look].blue, (uint8_t) ((FULL_BRIGHT * BRIGHT * share + 5000) / 10000));
}

void board_tick(uint32_t ms, const senses_said_t *senses) {
    now.ms = ms;
    lines_tick(ms);
    int warmest = senses->warm[0] > senses->warm[1] ? senses->warm[0] : senses->warm[1];        // one without a value is below all others
    now.fan = senses->warm[0] == NO_VALUE || senses->warm[1] == NO_VALUE || warmest >= FAN_FROM || (now.fan && warmest > FAN_FROM - COOLER);
    port_fan(now.fan);
    light();
    if (!now.known) {
        return;
    }
    device_tick(ms);
    now.hot = warmest >= HOT || (now.hot && warmest > HOT - COOLER);
    now.struck = now.struck && ms - now.knocked < KNOCK_LASTS;
    if (now.struck) {
        device_alarm(ALARM_KNOCK, now.how_hard);            // it goes before the heat, and is said again if the line had no room for it
    } else {
        device_alarm(now.hot ? ALARM_HOT : 0, (int16_t) warmest);
    }
    if (ms % (SENSES_EVERY * SYNC_MS) == 0) {
        device_say(SENSES_SAID, senses, sizeof *senses);
    }
}
