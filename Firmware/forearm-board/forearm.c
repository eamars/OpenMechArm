#include "forearm.h"

#include <stdlib.h>
#include <string.h>

#include "lines.h"

#define TOOL (BOARD[AT_TOOL].node)
#define SYNC 0x080
#define SAME 100                            // mV: a wire that reads further off than this reads another tool
#define BLIND_MS 300                        // so long everything stays as it is while nothing is measured: the measuring part needs 13 ms at the start, and to begin anew
#define NO_TOOL (-1)                        // what the wire reads belongs to none of ours
#define NOT_KNOWN (-2)

static struct {
    present_t present, seems;               // as it counts; and as it was read last
    int tool, seems_tool;                   // the same for which of our tools it is
    int probe;                              // which of them is a probe that is on, from when it was known until its ring was seen open
    int given;                              // the tool that the 48 V were given to
    int32_t reads;                          // the reading that counts, mV
    unsigned blind;                         // ms in a row in which nothing was measured
    unsigned same, beside;                  // ms it has seemed so; and has not read the tool that has the 48 V
    uint32_t touched_at;                    // when the probe last read as one that touches
    bool read;                              // it has counted once: before that there is nothing to say
    enum { NOBODY_KNOWS, A_TOOL, NOBODY } last;     // what was there before the ring was opened, or something else came in between
    bool opened, doubt;                     // the ring was seen open since; and a tool came or went without that
    int32_t steady;                         // mV, and since when it has read this
    uint32_t steady_since;
    enum { NOTHING_SAID, WANTS_IT_OFF, WANTS_IT_ON } wish;     // of the leader's. Until it has said something the 48 V stay as they were
    power_t power;                          // the tool's 48 V
    bool asked, remembers;                  // asked: once for this wish, and not again: what was lost since does not come back by itself. remembers: "on", as the circuit says
    unsigned low;                           // ms in a row in which the 48 V were not there
    unsigned stays;                         // readings in a row in which they were still there, or past the first switch, long after an "off"
    bool open;                              // the tool's line: what it says is passed on, and what is meant for it
    uint32_t asked_at, off_at;
    bool trying, tried, unsafe;             // whether the circuit refuses an "on" with no tool there: asked this very moment; tried since the last tool went; it did not refuse, or something else that keeps the 48 V off open contacts is broken
    uint32_t tried_at;
    int passed;                             // frames of the tool's since the last sync
    at_the_tool_said_t said;
} now;

void forearm_start(uint32_t number) {
    memset(&now, 0, sizeof now);
    now.tool = now.seems_tool = now.probe = NO_TOOL;
    now.given = NOT_KNOWN;
    now.asked = true;                       // it does not know what was before: the leader has to say "off" before an "on" of its counts
    lines_start(2);
    board_start(BOARD[AT_FOREARM_BOARD].node, KIND_FOREARM_BOARD, number);
}

// ---- messages
static bool is_for_the_tool(const frame_t *frame) {
    int node = frame->id & 0x7F, kind = frame->id & 0x780;
    if (frame->id == 0x000) {
        return frame->size == 2 && (frame->data[1] == 0 || frame->data[1] == TOOL);
    }
    return frame->id == SYNC || frame->id == LOOK_SAID || frame->id == 0x700 + LEADER_NODE || (node == TOOL && (kind == 0x200 || kind == 0x300 || kind == 0x400 || kind == 0x500 || kind == 0x600));
}

void forearm_frame(const frame_t *frame) {
    board_frame(frame);
    if (frame->id == TOOL_POWER_SAID && frame->size == sizeof(tool_power_said_t)) {
        now.wish = frame->data[0] ? WANTS_IT_ON : WANTS_IT_OFF;
        now.asked = now.asked && now.wish == WANTS_IT_ON;
    }
    if (frame->id == SYNC) {
        now.passed = 0;
        if (lines_waiting(TOOL_LINE) > 2) {
            lines_drop(TOOL_LINE);          // nobody takes them there: a sync that waits would only come late
        }
    }
    if (now.open && is_for_the_tool(frame)) {
        lines_say(TOOL_LINE, frame->id, frame->size, frame->data);
    }
}

// Only what a tool has to say, and not more of it than there is room for: whatever is wrong with a tool stays on its side
void forearm_tool_frame(const frame_t *frame) {
    lines_heard(TOOL_LINE);
    int kind = frame->id & 0x780;
    bool its = (frame->id & 0x7F) == TOOL && (kind == 0x080 || kind == 0x180 || kind == 0x280 || kind == 0x380 || kind == 0x480 || kind == 0x580 || kind == 0x700);
    if (now.open && its && now.passed < TOOL_PASSES) {
        now.passed++;
        lines_say(OUR_LINE, frame->id, frame->size, frame->data);
    }
}

// ---- the mount
static bool reads_as(int tool, int32_t reads) {
    return tool >= 0 && reads >= OUR_TOOL[tool].low && reads <= OUR_TOOL[tool].high;
}

// Only a tool that was known at rest is a probe. It touches from the first reading above PRESENT_OPENS, and until it has read something else for long enough
static bool touches(uint32_t ms, int32_t reads, present_t seems) {
    if (now.tool == NO_TOOL || OUR_TOOL[now.tool].touch_high < 0) {
        return false;
    }
    if (now.present == PRESENT_IS_SHUT && reads > PRESENT_OPENS) {
        now.present = PRESENT_IS_TOUCHES;
        now.touched_at = ms;
        now.reads = reads;
    } else if (now.present == PRESENT_IS_TOUCHES && reads >= OUR_TOOL[now.tool].touch_low && reads <= OUR_TOOL[now.tool].touch_high) {
        now.touched_at = ms;
    }
    return now.present == PRESENT_IS_TOUCHES && seems == PRESENT_IS_SHUT && ms - now.touched_at < PRESENT_KNOWN_MS;
}

// The input is held back by a filter: as a tool comes on or goes, the reading creeps past the ranges of others. So a tool counts only after a while, and is given up soon
static void look_at_the_wire(uint32_t ms, int32_t reads) {
    int tool = NO_TOOL;
    for (int k = 0; k < TOOLS; k++) {
        tool = reads_as(k, reads) ? k : tool;
    }
    present_t seems = reads < PRESENT_METAL ? PRESENT_IS_METAL : reads > PRESENT_NONE ? PRESENT_IS_NONE : reads > PRESENT_OPEN ? PRESENT_IS_LOOSE : PRESENT_IS_SHUT;
    bool touching = touches(ms, reads, seems);
    if (seems == PRESENT_IS_SHUT && now.probe != NO_TOOL && tool != now.probe) {     // no tool changes while its ring is shut: it is the probe's own contact that reads so
        seems = PRESENT_IS_WORN;
        tool = now.probe;
    }
    now.same = seems == now.seems && tool == now.seems_tool ? now.same + 1 : 0;
    now.seems = seems;
    now.seems_tool = tool;
    bool comes = tool != NO_TOOL || (seems == PRESENT_IS_SHUT && now.tool == NO_TOOL);
    if (!touching && now.same >= (comes ? PRESENT_KNOWN_MS : PRESENT_SETTLES_MS)) {
        now.present = seems;
        now.tool = tool;
        now.probe = seems == PRESENT_IS_LOOSE || seems == PRESENT_IS_NONE ? NO_TOOL : tool != NO_TOOL && OUR_TOOL[tool].touch_high >= 0 ? tool : now.probe;
        now.reads = reads;
        now.read = true;
    }
    if (abs(reads - now.steady) > SAME) {
        now.steady = reads;
        now.steady_since = ms;
    }
}

// No tool comes or goes without its ring being open. If the wire says otherwise, the ring's switch is stuck shut or the wire is broken, and it cannot be believed until it
// has said "open" again, which neither of the two can feign. The leader asks for no 48 V then
static void look_at_the_ring(void) {
    if (now.seems == PRESENT_IS_LOOSE && now.same >= PRESENT_OPENED_MS) {
        now.opened = true;
        now.doubt = false;
    }
    bool there = now.present == PRESENT_IS_SHUT || now.present == PRESENT_IS_TOUCHES || now.present == PRESENT_IS_WORN;
    if (now.read && (there || now.present == PRESENT_IS_NONE)) {
        now.doubt = now.doubt || (!now.opened && now.last == (there ? NOBODY : A_TOOL));
        now.last = there ? A_TOOL : NOBODY;
        now.opened = false;
    }
}

// It measures nothing any more, so it cannot say what is there. The circuit reads the wire by itself and goes on
static void cannot_tell(void) {
    now.present = PRESENT_IS_DOUBT;
    now.tool = NO_TOOL;
    now.same = 0;
    now.read = true;
}

// With no tool on, the circuit has to refuse an "on". The second switch needs far longer to begin than the moment this takes, so no 48 V appear if it does not
static void try_the_circuit(uint32_t ms, const mount_t *mount) {
    bool nobody = now.present == PRESENT_IS_NONE && mount->reads > PRESENT_NONE;       // also at this very moment: somebody may just be putting one on
    if (now.present != PRESENT_IS_NONE) {
        now.tried = false;
    }
    if (now.trying) {
        now.trying = false;
        now.unsafe = now.unsafe || (nobody && mount->power);
        port_tool_power(false);             // whatever it reads: what tells that the circuit remembers "on" may be broken too
    } else if (nobody && !now.unsafe && ms - now.steady_since >= TOOL_STEADY_MS && ms - now.off_at >= TOOL_OFF_FOR_MS && (!now.tried || ms - now.tried_at >= TOOL_TRIED_MS)) {
        now.trying = now.tried = true;
        now.tried_at = ms;
        port_tool_power(true);
    }
}

// Two switches keep them off, and two resistors empty the tool, before any contact can part. That a part of these is broken shows only now, with everything off
static void look_whether_all_is_off(uint32_t ms, const mount_t *mount) {
    if (mount->power || now.trying || ms - now.off_at < TOOL_EMPTIED_MS) {
        now.stays = 0;
    } else if (mount->anew) {
        now.stays = mount->volts > TOOL_EMPTY || mount->between > TOOL_EMPTY ? now.stays + 1 : 0;
        now.unsafe = now.unsafe || now.stays >= TOOL_GONE_MS;
    }
}

// The circuit keeps the 48 V off when no tool is there. This asks for them, finds out whether they came, and is the second guard: it reads the wire by a way of its own
static void look_at_the_power(uint32_t ms, const mount_t *mount, uint16_t line) {
    if (mount->power && now.read) {
        now.given = now.given == NOT_KNOWN ? now.tool : now.given;      // it has just started, and leaves them as they are
        now.beside = reads_as(now.given, mount->reads) ? 0 : now.beside + mount->anew;
        if (now.unsafe || now.beside >= PRESENT_SETTLES_MS) {
            port_tool_power(false);
        }
    }
    if (now.remembers && !mount->power) {
        now.off_at = ms;
    }
    bool forgot = now.remembers && !mount->power;
    now.remembers = mount->power;
    now.low = mount->volts >= TOOL_THERE ? 0 : now.low + (mount->anew && now.low < TOOL_GONE_MS);
    if (mount->power && now.low == 0) {
        now.power = POWER_ON;
        now.asked = true;
    } else if ((now.power == POWER_ON && (forgot || now.low >= TOOL_GONE_MS)) || (now.power == POWER_COMING && now.asked && (forgot || ms - now.asked_at >= TOOL_COMES_MS))) {
        now.power = POWER_FAILED;
        port_tool_power(false);
    }
    if (now.power != POWER_ON && now.present != PRESENT_IS_SHUT && now.present != PRESENT_IS_TOUCHES) {
        now.power = POWER_OFF;              // it has a good reason
    }
    if (now.unsafe) {
        now.power = POWER_UNSAFE;
        return;
    }
    if (now.wish == WANTS_IT_OFF) {
        if (mount->power) {
            port_tool_power(false);
        }
        now.power = now.power == POWER_ON ? POWER_ON : POWER_OFF;
    } else if (now.wish == WANTS_IT_ON && !now.asked && now.tool != NO_TOOL && OUR_TOOL[now.tool].fed == FED_MOUNT) {
        now.power = POWER_COMING;
        if (ms - now.steady_since >= TOOL_STEADY_MS && ms - now.off_at >= TOOL_OFF_FOR_MS && line < TOOL_MOST) {
            port_tool_power(true);
            now.asked = true;
            now.asked_at = ms;
            now.given = now.tool;
            now.beside = 0;
        }
    }
}

// A tool with a supply of its own may speak as soon as it is firmly on: this board does not know whether it has it
static void look_at_its_line(void) {
    bool open = now.power == POWER_ON || (now.present == PRESENT_IS_SHUT && !now.doubt && now.tool != NO_TOOL && OUR_TOOL[now.tool].fed == FED_TUBE);
    if (now.open && !open) {
        lines_drop(TOOL_LINE);              // or the next tool would get what waits there
    }
    now.open = open;
}

void forearm_tick(uint32_t ms, const senses_said_t *senses, const mount_t *mount) {
    board_tick(ms, senses);
    now.blind = mount->reads < 0 ? now.blind + 1 : 0;
    if (now.blind > 0 && now.trying) {
        now.trying = false;                 // it has just asked for an "on" that has to be refused, and does not see the answer
        port_tool_power(false);
    }
    if (now.blind > 0 && now.blind < BLIND_MS) {
        return;
    }
    if (now.blind > 0) {
        cannot_tell();
    } else {
        if (mount->anew) {
            look_at_the_wire(ms, mount->reads);
            look_at_the_ring();
        }
        try_the_circuit(ms, mount);
    }
    if (now.blind == 0) {
        look_whether_all_is_off(ms, mount);
    }
    look_at_the_power(ms, mount, senses->volts);
    look_at_its_line();
    bool doubt = now.doubt && now.present != PRESENT_IS_LOOSE && now.present != PRESENT_IS_METAL;       // those two say more
    at_the_tool_said_t says = {.present = (uint8_t) (doubt ? PRESENT_IS_DOUBT : now.present), .power = (uint8_t) now.power, .reads = (uint16_t) now.reads, .volts = mount->volts, .amps = mount->amps};
    if (now.read && (says.present != now.said.present || says.power != now.said.power || ms % (AT_THE_TOOL_EVERY * SYNC_MS) == 0)) {
        if (device_say(AT_THE_TOOL_SAID, &says, sizeof says)) {
            now.said = says;
        }
    }
}
