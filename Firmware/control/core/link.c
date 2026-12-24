#include "link.h"

#include <stddef.h>
#include <string.h>

#include "control.h"
#include "described.h"
#include "port.h"

#define BIGGEST ((int) sizeof(points_message_t))
#define ROOM (1 + BIGGEST + 2 + 2)                          // its kind, the message, the CRC, and what COBS adds
#define POINTS_AT offsetof(points_message_t, angle)
#define POINT ((int) sizeof(int32_t) * JOINTS)

_Static_assert(sizeof(report_message_t) <= sizeof(points_message_t) && sizeof(ask_message_t) <= sizeof(points_message_t), "ROOM is for the biggest message");
_Static_assert(ROOM < 2 * 254, "what COBS adds is counted for this size");

static struct {
    uint8_t in[ROOM];
    int size;
    uint32_t cycle, asked, path;
    asked_t answer;
    bool holds;                                             // the path is still in hand: `next` goes on with it
    int32_t reached, next;
    path_answer_t refused;
    int refused_joint, turn;
    unsigned silent;                                        // cycles without a word from the computer
    int why;                                                // as last said
} now;

void link_start(void) {
    memset(&now, 0, sizeof now);
    now.reached = now.refused_joint = -1;
}

static uint16_t crc(const uint8_t *bytes, int size) {
    uint16_t sum = 0xFFFF;
    for (int i = 0; i < size; i++) {
        sum ^= (uint16_t) (bytes[i] << 8);
        for (int bit = 0; bit < 8; bit++) {
            sum = (uint16_t) (sum & 0x8000 ? sum << 1 ^ 0x1021 : sum << 1);
        }
    }
    return sum;
}

static void say(uint8_t kind, const void *message, int size) {
    uint8_t plain[ROOM], packed[ROOM + 1];
    plain[0] = kind;
    memcpy(plain + 1, message, (size_t) size);
    uint16_t sum = crc(plain, 1 + size);
    plain[1 + size] = (uint8_t) sum;
    plain[2 + size] = (uint8_t) (sum >> 8);
    int code = 0, out = 1;
    for (int i = 0; i < 3 + size; i++) {
        if (plain[i] != 0) {
            packed[out++] = plain[i];
        }
        if (plain[i] == 0 || out - code == 255) {
            packed[code] = (uint8_t) (out - code);
            code = out++;
        }
    }
    packed[code] = (uint8_t) (out - code);
    packed[out++] = 0;
    port_say(packed, out);                                  // no room: the next report says it all again
}

// The packed bytes in now.in become the message. Its size, or 0 when they are none
static int unpacked(void) {
    int in = 0, out = 0;
    while (in < now.size) {
        int code = now.in[in++];
        if (in + code - 1 > now.size) {
            return 0;
        }
        for (int i = 1; i < code; i++) {
            now.in[out++] = now.in[in++];
        }
        if (code < 255 && in < now.size) {
            now.in[out++] = 0;
        }
    }
    return out >= 3 && crc(now.in, out - 2) == (now.in[out - 2] | now.in[out - 1] << 8) ? out - 2 : 0;
}

static asked_t do_it(const ask_message_t *ask) {
    if (ask->what == ASK_STOP) {
        control_stop(WHY_ASKED);
        return ASKED_DONE;
    }
    if (ask->mark != MARK) {
        return ASKED_OTHER_ARM;
    }
    int32_t value[3];
    memcpy(value, ask->value, sizeof value);
    switch (ask->what) {
    case ASK_NOTHING:
        return ASKED_DONE;
    case ASK_SET_UP:
        return control_set_up() ? ASKED_DONE : ASKED_NOT_NOW;
    case ASK_SWITCH_ON:
        return control_switch_on() ? ASKED_DONE : ASKED_NOT_NOW;
    case ASK_TOOL:
        if (!control_tool(value)) {
            return ASKED_NOT_NOW;
        }
        now.holds = false;
        return ASKED_DONE;
    default:
        return ASKED_UNKNOWN;
    }
}

static void take_ask(const ask_message_t *ask) {
    if (ask->number != now.asked) {
        now.answer = do_it(ask);
        now.asked = ask->number;
    }
}

static void take_points(const points_message_t *points, int count) {
    if (points->path == 0) {
        return;
    }
    if (points->path != now.path || !now.holds) {
        if (!control_forget_path()) {
            return;                                         // the arm still moves, or is not on: the computer says it again
        }
        now.path = points->path;
        now.holds = true;
        now.next = points->first;
        now.refused = PATH_TAKEN;
        now.refused_joint = -1;
    }
    for (int i = 0; i < count && now.refused == PATH_TAKEN; i++) {
        int32_t number = points->first + i, point[JOINTS];
        if (number > now.next) {
            return;                                         // some before it were lost
        }
        if (number < now.next) {
            continue;
        }
        int joint;
        memcpy(point, (const uint8_t *) points + POINTS_AT + i * POINT, sizeof point);
        path_answer_t answer = control_path(point, points->tested, points->ends && i == count - 1, &joint);
        if (answer == PATH_TAKEN) {
            now.next++;
        } else if (answer == PATH_FULL || answer == PATH_NOT_NOW) {
            return;
        } else {
            now.refused = answer;
            now.refused_joint = joint;
        }
    }
}

static void take(int size) {
    if (size < 1) {
        return;
    }
    int body = size - 1;
    uint8_t kind = now.in[0];
    if (kind == ASK_KIND && body == sizeof(ask_message_t)) {
        ask_message_t ask;
        memcpy(&ask, now.in + 1, sizeof ask);
        now.silent = 0;
        take_ask(&ask);
    } else if (kind == POINTS_KIND && body >= (int) POINTS_AT) {
        static points_message_t points;
        memcpy(&points, now.in + 1, (size_t) body);
        if (body == (int) POINTS_AT + points.count * POINT) {
            now.silent = 0;
            take_points(&points, points.count);
        }
    }
}

void link_heard(const uint8_t *bytes, int size) {
    for (int i = 0; i < size; i++) {
        if (bytes[i] != 0) {
            if (now.size < ROOM) {
                now.in[now.size] = bytes[i];
            }
            now.size += now.size <= ROOM;                   // one too many says that it was no message of ours
        } else {
            if (now.size > 0 && now.size <= ROOM) {
                take(unpacked());
            }
            now.size = 0;
        }
    }
}

static void say_report(const report_t *arm) {
    report_message_t out = {.mark = MARK, .cycle = now.cycle, .state = (uint8_t) arm->state, .why = (uint8_t) arm->why, .joint = (int8_t) arm->joint, .detail = arm->detail,
                             .asked = now.asked, .answer = now.answer, .path = now.path, .holds = now.holds, .reached = now.reached, .next = now.next,
                             .moves = arm->moves != 0, .refused = now.refused, .refused_joint = (int8_t) now.refused_joint};
    for (int j = 0; j < JOINTS; j++) {
        out.target[j] = arm->joint_is[j].target;
        out.angle[j] = arm->joint_is[j].angle;
        out.torque[j] = (int16_t) arm->joint_is[j].torque;
    }
    say(REPORT_KIND, &out, sizeof out);
}

static void say_joint(const report_t *arm, int j) {
    joint_message_t out = {.joint = (uint8_t) j, .status = (uint16_t) arm->joint_is[j].status, .fault = (uint16_t) arm->joint_is[j].fault, .motor_warm = arm->joint_is[j].motor_warm,
                            .drive_warm = arm->joint_is[j].drive_warm, .volts = arm->joint_is[j].volts, .index = (uint16_t) arm->joint_is[j].index, .sub = (uint8_t) arm->joint_is[j].sub,
                            .wanted = (uint32_t) arm->joint_is[j].wanted, .found = (uint32_t) arm->joint_is[j].found};
    say(JOINT_KIND, &out, sizeof out);
}

void link_cycle(void) {
    report_t arm;
    now.cycle++;
    if (now.silent <= AWAY_CYCLES) {
        now.silent++;
    }
    control_tell(&arm);
    if (now.silent > AWAY_CYCLES && arm.state == ON && !arm.moves) {
        control_stop(WHY_COMPUTER);
        control_tell(&arm);
    }
    if (arm.state != ON) {
        now.holds = false;                                  // the joints have slowed down each for itself: the arm may stand beside its path
    } else if (now.holds) {
        now.reached = now.next - 1 - arm.ahead;
    }
    if (arm.why != now.why && arm.why != WHY_LINE && arm.joint >= 0) {
        now.turn = arm.joint;                               // what is wrong with it is wanted now
    }
    now.why = arm.why;
    say_report(&arm);
    say_joint(&arm, now.turn);
    now.turn = (now.turn + 1) % JOINTS;
}
