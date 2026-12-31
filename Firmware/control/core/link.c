#include "link.h"

#include <stddef.h>
#include <string.h>

#include "boards.h"
#include "control.h"
#include "described.h"
#include "port.h"
#include "sending.h"
#include "tool.h"
#include "wire.h"

#define POINTS_AT offsetof(points_message_t, angle)
#define POINT ((int) sizeof(int32_t) * JOINTS)
#define BYTES_AT offsetof(piece_message_t, bytes)
#define TOUCH_TURN (JOINTS + OWN_BOARDS + 1)                // the joints, our own boards and the tool come before it
#define PROGRAM_TURN (TOUCH_TURN + 1)
#define ZERO_TURN (PROGRAM_TURN + 1)                        // each joint once more

_Static_assert(sizeof(report_message_t) <= sizeof(points_message_t) && sizeof(ask_message_t) <= sizeof(points_message_t) && sizeof(piece_message_t) <= sizeof(points_message_t), "WIRE_ROOM is for the biggest message");

static struct {
    wire_in_t in;
    uint32_t asked, path;
    asked_t answer;
    bool holds;                                             // the path is still in hand: `next` goes on with it
    int32_t reached, next;
    path_answer_t refused;
    int refused_joint, turn;                                // turn: which joint, which board or what else is said next
    unsigned silent;                                        // cycles without a word from the computer
    int why;                                                // as last said,
    tool_t tool;                                            // and what is at the tool mount
} now;

void link_start(void) {
    memset(&now, 0, sizeof now);
    now.reached = now.refused_joint = -1;
}

static void say(uint8_t kind, const void *message, int size) {
    uint8_t packed[WIRE_ROOM + 1];
    port_say(packed, wire_pack(packed, kind, message, size));       // no room: the next report says it all again
}

static asked_t do_it(const ask_message_t *ask) {
    if (ask->what == ASK_STOP) {
        control_stop(WHY_ASKED);
        return ASKED_DONE;
    }
    if (ask->mark != MARK) {
        return ASKED_OTHER_ARM;
    }
    int32_t value[4];
    memcpy(value, ask->value, sizeof value);
    switch (ask->what) {
    case ASK_NOTHING:
        return ASKED_DONE;
    case ASK_SET_UP:
        return control_set_up() ? ASKED_DONE : ASKED_NOT_NOW;
    case ASK_ZERO:
        return control_zero(value[0]) ? ASKED_DONE : ASKED_NOT_NOW;
    case ASK_BRAKE:
        return control_brake(value[0], value[1] != 0) ? ASKED_DONE : ASKED_NOT_NOW;
    case ASK_DOUBT:
        return control_doubt(value[0]) ? ASKED_DONE : ASKED_NOT_NOW;
    case ASK_OURS:
        return control_ours(value[0], (uint32_t) value[1], value[2]) ? ASKED_DONE : ASKED_NOT_NOW;
    case ASK_SWITCH_ON:
        return sending_on() ? ASKED_NOT_NOW : control_switch_on(false);
    case ASK_SWITCH_ON_WEAK:
        return sending_on() ? ASKED_NOT_NOW : control_switch_on(true);
    case ASK_PROGRAM:
        return control_ready() && sending_begins(value[0], (uint32_t) value[1], (uint32_t) value[2], (uint32_t) value[3]) ? ASKED_DONE : ASKED_NOT_NOW;
    case ASK_TOOL:
        if (!control_tool(value, value[3])) {
            return ASKED_NOT_NOW;
        }
        now.holds = false;
        return ASKED_DONE;
    case ASK_PICTURES:
        boards_pictures(value[0] < 0 || value[0] > 255 ? 0 : value[0]);
        return ASKED_DONE;
    case ASK_TOOL_POWER:
        return tool_power(value[0] != 0) ? ASKED_DONE : ASKED_NOT_NOW;
    case ASK_LOCK_TORQUE:
        return control_lock(value[0] != 0) ? ASKED_DONE : ASKED_NOT_NOW;
    case ASK_SOON:
        return control_soon(value[0] != 0) ? ASKED_DONE : ASKED_NOT_NOW;
    case ASK_LIMITS:
        return control_limits(value[0], value[1], value[2]) ? ASKED_DONE : ASKED_NOT_NOW;
    case ASK_LEAD:
        if (!control_lead(value[0] != 0)) {
            return ASKED_NOT_NOW;
        }
        now.holds = false;
        return ASKED_DONE;
    case ASK_AT_HOLDER:
        if (!control_at_holder(value[0] != 0)) {
            return ASKED_NOT_NOW;
        }
        now.holds = false;                                  // points that wait were let in by the other rule: whatever comes next begins anew
        return ASKED_DONE;
    case ASK_GATES:
        return control_gates(value[0] != 0) ? ASKED_DONE : ASKED_NOT_NOW;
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
        path_answer_t answer = control_path(point, points->tested, points->ends && i == count - 1, (until_t) points->until, &joint);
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
    uint8_t kind = now.in.bytes[0];
    if (kind == ASK_KIND && body == sizeof(ask_message_t)) {
        ask_message_t ask;
        memcpy(&ask, now.in.bytes + 1, sizeof ask);
        now.silent = 0;
        take_ask(&ask);
    } else if (kind == POINTS_KIND && body >= (int) POINTS_AT) {
        static points_message_t points;
        memcpy(&points, now.in.bytes + 1, (size_t) body);
        if (body == (int) POINTS_AT + points.count * POINT) {
            now.silent = 0;
            take_points(&points, points.count);
        }
    } else if (kind == WEIGHTS_KIND && body == sizeof(weights_message_t)) {
        weights_message_t weights;
        int32_t holds[JOINTS];
        memcpy(&weights, now.in.bytes + 1, sizeof weights);
        memcpy(holds, weights.holds, sizeof holds);
        now.silent = 0;
        if (weights.mark == MARK) {
            control_weights(holds);
        }
    } else if (kind == PIECE_KIND && body >= (int) BYTES_AT) {
        piece_message_t piece;
        memcpy(&piece, now.in.bytes + 1, (size_t) body);
        if (body == (int) BYTES_AT + piece.count) {
            now.silent = 0;
            sending_piece(piece.board, piece.at, piece.bytes, piece.count);
        }
    }
}

void link_heard(const uint8_t *bytes, int size) {
    for (int i = 0; i < size; i++) {
        take(wire_take(&now.in, bytes[i]));
    }
}

static void say_report(const report_t *arm) {
    report_message_t out = {.mark = MARK, .cycle = (uint32_t) arm->cycle, .state = (uint8_t) arm->state, .why = (uint8_t) arm->why, .joint = (int8_t) arm->joint, .detail = arm->detail,
                             .asked = now.asked, .answer = now.answer, .path = now.path, .holds = now.holds, .reached = now.reached, .next = now.next,
                             .moves = arm->moves != 0, .led = (uint8_t) arm->led, .refused = now.refused, .refused_joint = (int8_t) now.refused_joint, .dead = (uint8_t) arm->dead, .box = (uint8_t) arm->box};
    for (int j = 0; j < JOINTS; j++) {
        out.target[j] = arm->joint_is[j].target;
        out.angle[j] = arm->joint_is[j].angle;
        out.torque[j] = (int16_t) arm->joint_is[j].torque;
    }
    say(REPORT_KIND, &out, sizeof out);
}

static void say_joint(const report_t *arm, int j) {
    joint_message_t out = {.joint = (uint8_t) j, .status = (uint16_t) arm->joint_is[j].status, .fault = (uint16_t) arm->joint_is[j].fault, .motor_warm = arm->joint_is[j].motor_warm,
                            .drive_warm = arm->joint_is[j].drive_warm, .index = (uint16_t) arm->joint_is[j].index, .sub = (uint8_t) arm->joint_is[j].sub,
                            .wanted = (uint32_t) arm->joint_is[j].wanted, .found = (uint32_t) arm->joint_is[j].found};
    say(JOINT_KIND, &out, sizeof out);
}

static void say_zero(const report_t *arm, int j) {
    zero_message_t out = {.joint = (uint8_t) j, .zero = (uint8_t) arm->joint_is[j].zero, .number = (uint32_t) arm->joint_is[j].number, .raw = arm->joint_is[j].raw, .turned = arm->joint_is[j].turned};
    say(ZERO_KIND, &out, sizeof out);
}

static void say_board(int b) {
    board_message_t out = {.board = (uint8_t) b, .state = (uint8_t) boards[b].state, .alarm = boards[b].alarm, .detail = boards[b].detail, .volts = boards[b].senses.volts,
                            .amps = boards[b].senses.amps, .mark = boards[b].mark, .program = boards[b].program};
    memcpy(out.warm, boards[b].senses.warm, sizeof out.warm);
    say(BOARD_KIND, &out, sizeof out);
}

static void say_tool(void) {
    const own_board_t *its = &boards[AT_TOOL];
    const at_the_tool_said_t *at = &boards[AT_FOREARM_BOARD].at_the_tool;
    bool speaks = its->state != BOARD_SILENT;
    tool_message_t out = {.state = (uint8_t) tool.state, .kind = tool.kind, .said = speaks ? (uint8_t) its->kind : 0, .told = tool.told, .power = (uint8_t) tool.power, .number = speaks ? its->number : 0,
                           .reads = at->reads, .volts = at->volts, .amps = at->amps, .nozzle = its->nozzle};
    say(TOOL_KIND, &out, sizeof out);
    now.tool = tool.state;
}

static void say_touch(const report_t *arm) {
    touch_message_t out = {.path = now.path};
    for (int j = 0; j < JOINTS; j++) {
        out.touched[j] = arm->joint_is[j].touched;
    }
    if (arm->touched) {
        say(TOUCH_KIND, &out, sizeof out);
    }
}

static void say_program(void) {
    program_message_t out;
    if (sending_tell(&out)) {
        say(PROGRAM_KIND, &out, sizeof out);
    }
}

// The sensors' values go on together, half a round after the sync they belong to: by then all boards have said theirs
static void say_felt(uint32_t cycle) {
    if (cycle % SYNC_NUMBERS % MEAN != MEAN / 2) {
        return;
    }
    felt_message_t out = {.cycle = cycle - MEAN / 2 - 1};
    _Static_assert(sizeof out.felt == sizeof boards[0].felt * OWN_BOARDS, "a place for each board");
    for (int b = 0; b < OWN_BOARDS; b++) {
        out.magnet[b] = NO_VALUE;
        if (boards[b].fresh) {
            out.have |= (uint8_t) (1 << b);
            memcpy(&out.felt[6 * b], boards[b].felt, sizeof boards[b].felt);
            out.magnet[b] = boards[b].magnet;
            boards[b].fresh = false;
        }
    }
    if (out.have != 0) {
        say(FELT_KIND, &out, sizeof out);
    }
}

void link_cycle(void) {
    report_t arm;
    if (now.silent <= AWAY_CYCLES) {
        now.silent++;
    }
    control_tell(&arm);
    if (now.silent > AWAY_CYCLES && arm.state == ON && !arm.moves) {
        control_stop(WHY_COMPUTER);
        control_tell(&arm);
    }
    if (tool.state != now.tool) {
        now.turn = JOINTS + OWN_BOARDS;                     // the computer reads from the moment it hears of this how the switch under the lock ring stands
    }
    if (arm.state != ON) {
        now.holds = false;                                  // the joints have slowed down each for itself: the arm may stand beside its path
    } else if (now.holds && arm.touched) {
        now.turn = now.refused == PATH_TOUCHED ? now.turn : TOUCH_TURN;     // this is wanted now
        now.refused = PATH_TOUCHED;                         // what is left of the path nobody needs any more
    } else if (now.holds) {
        now.reached = now.next - 1 - arm.ahead;
    }
    if (arm.why != now.why && arm.why != WHY_LINE && arm.joint >= 0) {
        bool board = arm.why == WHY_KNOCK || arm.why == WHY_HOT || arm.why == WHY_NO_WARMTH || arm.why == WHY_BOARD, zero = arm.why == WHY_ZERO || arm.why == WHY_PAST_ITS_TRAVEL;
        now.turn = (board ? JOINTS : zero ? ZERO_TURN : 0) + arm.joint;      // what is wrong with it is wanted now
    }
    now.why = arm.why;
    say_report(&arm);
    if (now.turn < JOINTS) {
        say_joint(&arm, now.turn);
    } else if (now.turn < JOINTS + OWN_BOARDS) {
        say_board(now.turn - JOINTS);
    } else if (now.turn < TOUCH_TURN) {
        say_tool();
    } else if (now.turn < PROGRAM_TURN) {
        say_touch(&arm);
    } else if (now.turn >= ZERO_TURN) {
        say_zero(&arm, now.turn - ZERO_TURN);
    } else if (!sending_on()) {
        say_program();
    }
    if (sending_on()) {
        say_program();
    }
    now.turn = (now.turn + 1) % (ZERO_TURN + JOINTS);
    say_felt((uint32_t) arm.cycle);
}
