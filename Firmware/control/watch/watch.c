#include "watch.h"

#include <stddef.h>
#include <stdlib.h>
#include <string.h>

#include "described.h"
#include "down.h"
#include "follow.h"
#include "own.h"
#include "rule.h"
#include "said.h"
#include "sides.h"
#include "turns.h"
#include "wire.h"

#define MS 1000u
#define PATIENCE (PATIENCE_MS * MS)
#define STANDS_FOR (5 * PERIOD_MS * MS)                     // no target changes for so long, and the arm stands
#define NEXT_TO (PULSES / 1800)                             // 0.2 degrees: a joint is switched on where it stands
#define SETTLES (10 * MS)                                   // the gates take 4 ms at most to shut
#define OPEN_FOR (BOX_LOOKS * PERIOD_MS * MS)               // a contact of the power box that reads "stop" for so long: by then the leader has seen it as well, or the watch would stop an arm that does nothing wrong
#define LISTENS (4 * HEARTBEAT_CYCLES * PERIOD_MS * MS)     // the leader's heartbeat would come several times
#define HEARTBEAT_SETTING 0x1016
#define RATED_CURRENT 0x2008
#define LIMITS_PATIENCE (LIMIT_TOLD_MS * MS + PATIENCE)     // the leader finds out for itself that a joint has other limits than it was told, or does not say
#define DOWN_PATIENCE (2 * GRAVITY_OVER_MS * MS + LIMITS_PATIENCE)      // it begins to look at another moment than the leader
#define MAY_LAG(j) (2 * (int64_t) LAG[j])                   // a joint itself allows LAG, counted from its smoothed way there, which comes later than the target
#define LED_LOOKS (50 * MS)                                 // over so long it reckons how fast the tool goes while it is led by hand
#define LED_SLACK 1.0f                                      // mm: a round may come late, and the two lines' targets do not come at once
#define NOBODY (-1)
#define NOT_YET UINT64_MAX

#define DRIVES(word) (((word) & 0x0F) == 0x0F)              // CiA 402: only this one switches a drive on
#define PREPARES(word) (((word) & 0x07) == 0x06)            // and only after this one
#define HAS_FAULT(status) (((status) & 0x08) != 0)

enum { STAYS_LOW, STAYS_HIGH, CHANGES, CHANGES_ALONE, WAYS };       // of the pin, while the gates are tried

static struct {
    uint64_t clock;                                         // us
    wire_in_t in;
    watch_t state;
    no_t no;
    int joint;                                              // which one it is about, or which line
    bool pin;
    struct {
        bool on;                                            // as the leader last told it
        bool told_to_watch, watches;                        // the leader's heartbeat
        bool counted, known;                                // since it last woke it is known which turn it counts in; and where it stood before
        int32_t turns;                                      // pulses to add to what it says, and to what it is told (turns.h)
        int32_t target, angle;
        int32_t was;                                        // its target at the beat before
        uint64_t moved, heard, fails, lags;                 // when its target last changed; its last answer; since when it has a fault, and is behind
        int32_t rated, forth, back;                         // mA: what its motor is rated for, and how hard it may push with its angle rising and falling. All by its own word
        uint64_t limits, strong, locks;                     // when it last said so; since when it may push harder than it ever should, and as hard as only the lock ring needs
    } joints[JOINTS];
    box_t box;                                              // what the power box's two quick contacts say
    uint64_t alike;                                         // since when they read as they do
    bool both, opened[2];                                   // whether that is "go"; and which of them has been open since it last was
    uint64_t looked[LINES], leader[LINES];                  // when the line's targets were last looked at; when the leader was last heard there
    uint64_t stop_by, shut_since, said;
    uint64_t trusted;                                       // since when GRAVITY_JOINT may push harder than it should as long as gravity has not borne out where it stands
    int32_t trusted_at;                                     // and where it stood then
    uint64_t knocked;                                       // when a board of ours felt a knock while the arm moved
    sides_t sides;                                          // is the control side joined to the arm
    uint64_t joined;                                        // since when it is
    bool wanted, may_ask, hot, feeds;                       // the hot tool's 24 V: the leader asks for them; and has said "off" since it last asked for a tool that is gone, or for another one; one is on and its ring shut; the pin
    uint64_t wanted_at, hot_at, spoke;                      // when that was heard last, and the tool itself
    contact_t contact;
    uint64_t rests;                                         // since when the pin stands still with such a tool on: first at high, then at low
    clamp_t clamp;                                          // how the one at the arm's foot stands
    uint64_t trial_from, peak_at;                           // since when it is being tried; when the T board there spoke last
    uint32_t trial_number;                                  // of the question that had it tried
    uint8_t lasted;                                         // ms: the longest push it has told of since
    int zero_of;                                            // the joint that may take a new zero, as the computer has said
    unsigned anywhere;                                      // one bit for each joint that counts from anywhere, as a person has said through the computer: it has no limits
    uint32_t tried_for;                                     // the number of the question that had this tried again
    int way;                                                // the gates are being tried like this
    uint64_t from, until;
    uint32_t trial;                                         // the number it was asked for with
    unsigned tried;                                         // one bit for each way that came out right
    uint32_t asked, path;
    asked_t answer;
    bool holds;
    int32_t next;
    bool led;                                               // a hand leads the arm, as the computer has said: there is no path it could be on
    uint64_t led_at;                                        // when it was last looked how fast it goes
} now;

void watch_start(void) {
    memset(&now, 0, sizeof now);
    now.no = NO_RESTARTED;
    now.joint = now.zero_of = NOBODY;
    now.stop_by = now.shut_since = now.joined = now.knocked = now.trusted = NOT_YET;
    down_start();
    for (int j = 0; j < JOINTS; j++) {
        now.joints[j].fails = now.joints[j].lags = now.joints[j].strong = now.joints[j].locks = NOT_YET;
    }
    sides_start(0);
}

// By itself, from pins of its own, and with the same rule as the leader (Firmware/control/core/box.h)
static void look_at_the_box(void) {
    bool go[2] = {port_go(0), port_go(1)}, both = go[0] && go[1];
    if (both != now.both) {
        now.both = both;
        now.alike = now.clock;
    }
    uint64_t since = now.clock - now.alike;
    if (now.box == BOX_GO && (both || since < OPEN_FOR)) {
        return;
    }
    if (now.box == BOX_GO) {
        now.opened[0] = now.opened[1] = false;
    }
    for (int i = 0; i < 2; i++) {
        now.opened[i] = now.opened[i] || !go[i];
    }
    now.box = !both || since < BOX_STEADY_MS * MS ? BOX_STOP : now.opened[0] && now.opened[1] ? BOX_GO : BOX_NOT_SEEN;
}

static bool any_on(void) {
    for (int j = 0; j < JOINTS; j++) {
        if (now.joints[j].on) {
            return true;
        }
    }
    return false;
}

// From now on nothing of the leader comes through, so nothing is known of what it wants either
static void shut(no_t no, int joint) {
    if (now.state == WATCH_SHUT) {
        return;
    }
    if (now.state == WATCH_TRYING) {
        now.asked = now.trial;
        now.answer = ASKED_NOT_NOW;
    }
    now.state = WATCH_SHUT;
    now.no = no;
    now.joint = joint;
    now.holds = now.led = false;
    now.tried = 0;
    now.stop_by = now.shut_since = now.joined = NOT_YET;
    for (int j = 0; j < JOINTS; j++) {
        now.joints[j].on = false;
    }
}

static bool stands(void) {
    for (int j = 0; j < JOINTS; j++) {
        if (now.clock - now.joints[j].moved < STANDS_FOR) {
            return false;
        }
    }
    return true;
}

static void targets(int32_t *target) {
    for (int j = 0; j < JOINTS; j++) {
        target[j] = now.joints[j].target;
    }
}

// ---- what is said on the lines
static uint32_t get(const uint8_t *from, int size) {
    uint32_t value = 0;
    for (int i = 0; i < size; i++) {
        value |= (uint32_t) from[i] << (8 * i);
    }
    return value;
}

static int64_t apart(int32_t a, int32_t b) {
    return llabs((int64_t) a - b);
}

static bool clamp_allows(void) {
    return now.clamp == CLAMP_GOOD || now.clamp == CLAMP_NOBODY_TO_TELL;
}

static void commanded(int j, const uint8_t *data) {
    uint32_t word = get(data + CONTROL_WORD_AT, 2);
    bool on = DRIVES(word) && now.state != WATCH_SHUT, before = now.joints[j].on;       // the gates take a moment to shut: what still comes through does not count
    int32_t target = (int32_t) get(data + TARGET_ANGLE_AT, 4) + now.joints[j].turns;
    if (target != now.joints[j].target) {
        now.joints[j].moved = now.clock;
    }
    if (on && !any_on()) {
        now.knocked = NOT_YET;                              // what was hit before does not count any more
        now.zero_of = NOBODY;
    }
    now.joints[j].target = target;
    now.joints[j].on = on;
    if (on && !before) {
        now.joints[j].was = target;
        int32_t stands[JOINTS];
        targets(stands);
        follow_start(stands);
        now.holds = false;
    } else if (before && !any_on()) {
        now.holds = now.led = false;
        now.clamp = CLAMP_NOT_TRIED;                        // each start has a trial of its own
        now.stop_by = NOT_YET;
    }
    if (!before && (on || PREPARES(word))) {
        if (!clamp_allows()) {
            shut(NO_CLAMP, j);
        } else if (now.sides != SIDES_APART) {
            shut(NO_JOINED, NOBODY);
        } else if (!now.joints[j].watches) {
            shut(NO_UNWATCHED, j);                          // it would not stop when the gates shut
        } else if (apart(target, now.joints[j].angle) > NEXT_TO) {
            shut(NO_ELSEWHERE, j);
        }
    }
}

static void answered(int j, const uint8_t *data) {
    int32_t says = (int32_t) get(data + ANGLE_AT, 4);
    if (!now.joints[j].counted) {
        bool known = now.joints[j].known;
        now.joints[j].turns = turns_to(says, known ? now.joints[j].angle : JOINT[j].low, known ? now.joints[j].angle : JOINT[j].high);
        now.joints[j].counted = now.joints[j].known = true;
    }
    now.joints[j].angle = says + now.joints[j].turns;
    now.joints[j].heard = now.clock;
    if (!HAS_FAULT(get(data + STATUS_WORD_AT, 2))) {
        now.joints[j].fails = NOT_YET;
    } else if (now.joints[j].fails == NOT_YET) {
        now.joints[j].fails = now.clock;
    }
    if (apart(now.joints[j].angle, now.joints[j].target) <= MAY_LAG(j)) {
        now.joints[j].lags = NOT_YET;
    } else if (now.joints[j].lags == NOT_YET) {
        now.joints[j].lags = now.clock;
    }
}

static bool more(int j, int32_t says, uint32_t share) {
    int64_t may = (int64_t) share * now.joints[j].rated / 1000000;
    return says > may + may / LIMIT_SAME_PART + 1;
}

// The shoulder may lift with a little more than the low limit while its zero is in doubt, as long as gravity says that the upper arm lies near level
static bool lifts_by_gravity(void) {
    return down_level() && !more(GRAVITY_JOINT, now.joints[GRAVITY_JOINT].back, LIFT_BY_GRAVITY);
}

static void since(uint64_t *when, bool so) {
    *when = !so ? NOT_YET : *when == NOT_YET ? now.clock : *when;
}

static void limits(int j, const uint8_t *data) {
    const push_about_t *may = &PUSH[j];
    int32_t forth = now.joints[j].forth = abs((int32_t) get(data + MAY_FORWARDS_AT, 4)), back = now.joints[j].back = abs((int32_t) get(data + MAY_BACKWARDS_AT, 4));
    bool over = more(j, forth, may->forth) || more(j, back, may->strong);
    now.joints[j].limits = now.clock;
    if (j == GRAVITY_JOINT) {
        now.trusted_at = now.trusted == NOT_YET ? now.joints[j].angle : now.trusted_at;
        since(&now.trusted, more(j, back, may->back) && !down_agrees() && !lifts_by_gravity());
    }
    since(&now.joints[j].locks, over && may->lock != 0);
    since(&now.joints[j].strong, over && (may->lock == 0 || more(j, forth, may->lock) || more(j, back, may->lock)));
}

static void written(int j, const uint8_t *data) {
    if (data[0] == 0x40) {
        return;                                             // it only asks
    }
    if (any_on()) {
        shut(NO_CHANGED, NOBODY);
    }
    uint32_t what = get(data + 1, 2);
    if (j != now.zero_of && ((what == MODE && data[4] != MODE_IN_USE) || what == KEEP_ALL)) {
        shut(NO_NEW_ZERO, j);                               // it would stand somewhere else than it says from then on, and nothing but its zero pin could tell
    }
    if (what == KEEP_ALL) {
        now.joints[j].known = false;                        // it counts from another zero when it wakes
    }
    if (what == HEARTBEAT_SETTING) {
        now.joints[j].watches = false;                      // until the joint has said that it took it
        now.joints[j].told_to_watch = data[3] == 1 && get(data + 4, 4) == HEARTBEAT_WATCH;
    }
}

// Past a limit by what the joint says itself, and further out than it was. When the shoulder's zero is in doubt that says nothing: then it has to be weak by its own word, which is what its
// stops stand. Not so for a joint of which a person has said that it counts from anywhere. In front it is weak only when the leader doubts it, for a reason that gravity may not know: its zero pin lies no further past the limit then than gravity can be wrong
static bool past_a_limit(int j, int32_t from, int32_t target) {
    if (now.anywhere >> j & 1 && j != GRAVITY_JOINT) {
        return false;
    }
    bool weak = j == GRAVITY_JOINT && now.joints[j].rated > 0 && !more(j, now.joints[j].forth, PUSH[j].forth) && (!more(j, now.joints[j].back, PUSH[j].back) || lifts_by_gravity());
    int32_t high = JOINT[j].high + (weak ? GRAVITY_WATCH_BESIDE : 0);
    return ((target < JOINT[j].low && target < from) || (target > high && target > from)) && !(weak && down_doubts());
}

// The hot tool has its 24 V only while the gates are open, the leader goes on asking for them and the forearm board goes on seeing such a tool with its ring shut. So neither a leader that
// hangs nor a tool that was taken off keeps them, and the next one gets them only when it is asked for anew. What the tool heats with is its own board's to guard
static bool sees_a_hot_one(void) {
    return now.hot && now.clock - now.hot_at < TUBE_HEARD_MS * MS;
}

static bool feeds_the_tool(void) {
    return now.state == WATCH_YES && now.wanted && sees_a_hot_one() && now.clock - now.wanted_at < TUBE_HEARD_MS * MS;
}

static void about_the_tool(const frame_t *frame) {
    if (frame->id == TOOL_POWER_SAID && frame->size == sizeof(tool_power_said_t)) {
        bool on = frame->data[0] != 0;
        now.may_ask = !on || (now.may_ask && now.hot);
        now.wanted = on && now.may_ask;
        now.wanted_at = now.clock;
    } else if (frame->id == AT_THE_TOOL_SAID + BOARD[AT_FOREARM_BOARD].node && frame->size == sizeof(at_the_tool_said_t)) {
        at_the_tool_said_t at;
        memcpy(&at, frame->data, sizeof at);
        now.hot = false;
        now.hot_at = now.clock;
        for (int k = 0; k < TOOLS; k++) {
            now.hot = now.hot || (OUR_TOOL[k].fed == FED_TUBE && at.present == PRESENT_IS_SHUT && at.reads >= OUR_TOOL[k].low && at.reads <= OUR_TOOL[k].high);
        }
        now.may_ask = now.may_ask && (now.hot || !now.wanted);
        now.wanted = now.wanted && now.hot;
    } else if (frame->id == SENSES_SAID + BOARD[AT_TOOL].node) {
        uint64_t rested = now.clock - now.rests;
        now.spoke = now.clock;
        if (now.contact == CONTACT_OFF && sees_a_hot_one() && (rested < TUBE_RESTS_MS * MS ? rested : rested - TUBE_RESTS_MS * MS) >= TUBE_SILENT_MS * MS) {
            now.contact = CONTACT_STUCK;
        }
    }
}

// ---- the clamp at the arm's foot. Tried each time before a joint is switched on, and never while one is: what comes of it refuses a start, and stops no arm that moves
static void clamp_round(void) {
    bool tries = now.clamp == CLAMP_BEING_TRIED;
    port_trial(tries && now.clock - now.trial_from < CLAMP_PULSE_MS * MS);
    if (!tries || now.clock - now.trial_from < CLAMP_JUDGED_MS * MS) {
        return;
    }
    now.clamp = now.peak_at < now.trial_from ? CLAMP_NOBODY_TO_TELL : now.lasted < CLAMP_LEAST_MS ? CLAMP_DEAD : now.lasted > CLAMP_MOST_MS ? CLAMP_STUCK_ON : CLAMP_GOOD;
    now.asked = now.trial_number;
    now.answer = now.clamp == CLAMP_GOOD || now.clamp == CLAMP_NOBODY_TO_TELL ? ASKED_DONE : ASKED_NOT_NOW;
}

// A contact that has stuck shows only at the tool, which goes on speaking. The pin's part before it may let either level through, so both are tried before each time the tool gets them
static void contact_round(void) {
    if (now.contact == CONTACT_STUCK && now.clock - now.spoke >= 2 * TUBE_RESTS_MS * MS) {
        now.contact = CONTACT_OFF;                          // somebody has pulled its plug, or mended it
        now.rests = now.clock;
    } else if (now.contact == CONTACT_ON ? !feeds_the_tool() : !sees_a_hot_one()) {
        now.contact = CONTACT_OFF;
        now.rests = now.clock;
    } else if (now.contact == CONTACT_OFF && feeds_the_tool() && now.clock - now.rests >= 2 * TUBE_RESTS_MS * MS) {
        now.contact = CONTACT_ON;
    }
    now.feeds = now.contact == CONTACT_ON ? !now.feeds : now.clock - now.rests < TUBE_RESTS_MS * MS;
    port_contact(now.feeds);
}

// Led by hand the arm goes where nobody has said before, but no faster than the leader may let it. Where the tool's tip is only the leader knows: this looks at the elbow and the tool face
static bool led_too_fast(const int32_t *target) {
    uint64_t since = now.clock - now.led_at;
    if (since < LED_LOOKS) {
        return false;
    }
    bool fast = rule_goes(target) > UNTESTED_STEP * (float) since / (PERIOD_MS * MS) + LED_SLACK;
    now.led_at = now.clock;
    rule_start(target);
    return fast;
}

// The leader's beat: what it told this line's joints since the one before counts from now on
static void beat(int line) {
    uint64_t since = now.clock - now.looked[line];
    now.looked[line] = now.clock;
    if (now.state != WATCH_YES || !any_on()) {
        return;
    }
    int32_t target[JOINTS];
    targets(target);
    for (int j = 0; j < JOINTS; j++) {
        if (JOINT[j].line == line && past_a_limit(j, now.joints[j].was, target[j])) {
            shut(NO_PAST_A_LIMIT, j);
            return;
        }
        now.joints[j].was = JOINT[j].line == line ? target[j] : now.joints[j].was;
    }
    if (now.led) {
        if (led_too_fast(target)) {
            shut(NO_LED_TOO_FAST, NOBODY);
        }
        return;
    }
    if (!follow_line(line, target, since > UINT32_MAX ? UINT32_MAX : (uint32_t) since) || !follow_together()) {
        shut(NO_OFF_THE_PATH, line);
    }
}

void watch_frame(int line, const frame_t *frame) {
    int j = NOBODY, kind = frame->id & 0x780, node = frame->id & 0x7F;
    for (int k = 0; k < JOINTS; k++) {
        if (JOINT[k].node == node) {
            j = k;
        }
    }
    if (frame->id == 0x000 || frame->id == 0x080 || kind == COMMAND_ID || kind == LIMITS_ID || kind == 0x600 || frame->id == 0x700 + OUR_NODE) {
        now.leader[line] = now.clock;
    }
    if (line == OWN_LINE) {
        down_frame(frame);
        about_the_tool(frame);
        if (frame->id == PEAK_SAID + BOARD[CLAMP_BOARD].node && frame->size == sizeof(peak_said_t) && now.clamp == CLAMP_BEING_TRIED) {
            now.lasted = frame->data[2] > now.lasted ? frame->data[2] : now.lasted;
            now.peak_at = now.clock;
        }
        if (kind == 0x080 && node != 0 && frame->size == 8 && get(frame->data, 2) == ALARM_KNOCK && now.knocked == NOT_YET && !now.led && !stands()) {
            now.knocked = now.clock;
        }
        return;
    }
    if (frame->id == 0x080) {
        beat(line);
    } else if (frame->id == 0x000) {
        if (any_on()) {
            shut(NO_CHANGED, NOBODY);
        }
    } else if (j == NOBODY) {
        return;
    } else if (kind == COMMAND_ID && frame->size >= COMMAND_SIZE) {
        commanded(j, frame->data);
    } else if (kind == ANSWER_ID && frame->size == ANSWER_SIZE) {
        answered(j, frame->data);
    } else if (kind == IN_FORCE_ID && frame->size == IN_FORCE_SIZE) {
        limits(j, frame->data);
    } else if (kind == 0x580 && frame->size == 8 && frame->data[0] == 0x43 && get(frame->data + 1, 2) == RATED_CURRENT) {
        now.joints[j].rated = (int32_t) get(frame->data + 4, 4);
    } else if (kind == 0x600 && frame->size == 8) {
        written(j, frame->data);
    } else if (kind == 0x580 && frame->size == 8 && frame->data[0] == 0x60 && get(frame->data + 1, 2) == HEARTBEAT_SETTING && frame->data[3] == 1) {
        now.joints[j].watches = now.joints[j].told_to_watch;
    } else if (kind == 0x700 && frame->size == 1 && frame->data[0] == 0) {
        now.joints[j].watches = now.joints[j].told_to_watch = now.joints[j].counted = false;    // it has started anew, and forgotten this
    }
}

// ---- what the computer says
static asked_t do_it(const ask_message_t *ask) {
    if (ask->what == ASK_STOP) {
        if (any_on() && now.stop_by == NOT_YET) {
            now.stop_by = now.clock + PATIENCE;             // the leader is asked as well, and does it more gently
        }
        return ASKED_DONE;
    }
    if (ask->mark != MARK) {
        return ASKED_OTHER_ARM;
    }
    if (ask->what == ASK_NOTHING) {
        return ASKED_DONE;
    }
    if (ask->what == ASK_ZERO) {
        int32_t joint;
        memcpy(&joint, ask->value, sizeof joint);
        if (any_on() || now.state != WATCH_YES || joint < 0 || joint >= JOINTS) {
            return ASKED_NOT_NOW;
        }
        now.zero_of = joint;
        now.anywhere &= ~(1u << joint);
        return ASKED_DONE;
    }
    if (ask->what == ASK_LEAD) {
        int32_t yes, stand[JOINTS];
        memcpy(&yes, ask->value, sizeof yes);
        if (now.state != WATCH_YES || (yes != 0 && (!any_on() || !stands()))) {
            return ASKED_NOT_NOW;
        }
        targets(stand);
        if (yes != 0) {
            rule_tool((const int32_t[3]) {0});
            rule_start(stand);
            now.led_at = now.clock;
        }
        now.led = yes != 0;
        now.holds = false;
        follow_start(stand);                                // the next path begins where it was led to
        return ASKED_DONE;
    }
    if (ask->what == ASK_NO_LIMITS) {
        int32_t joint;
        memcpy(&joint, ask->value, sizeof joint);
        if (any_on() || now.state != WATCH_YES || joint < 0 || joint >= JOINTS) {
            return ASKED_NOT_NOW;
        }
        now.anywhere |= 1u << joint;
        return ASKED_DONE;
    }
    if (ask->what != ASK_SET_UP) {
        return ASKED_UNKNOWN;
    }
    if (any_on() || now.tried != (1u << WAYS) - 1 || now.sides != SIDES_APART || now.box != BOX_GO) {
        return ASKED_NOT_NOW;
    }
    now.state = WATCH_YES;
    now.no = NO_NOTHING;
    now.joint = now.zero_of = NOBODY;
    now.anywhere = 0;
    now.tried = 0;                                          // the next time they are tried anew
    now.shut_since = NOT_YET;
    for (int j = 0; j < JOINTS; j++) {
        now.joints[j].watches = now.joints[j].told_to_watch = false;
    }
    return ASKED_DONE;
}

static void take_ask(const ask_message_t *ask) {
    if (now.clamp == CLAMP_BEING_TRIED && ask->number == now.trial_number) {
        return;
    }
    if (ask->number == now.asked || (now.state == WATCH_TRYING && ask->number == now.trial)) {
        return;
    }
    int32_t way;
    memcpy(&way, ask->value, sizeof way);
    bool gates = ask->what == ASK_GATES && ask->mark == MARK && way >= 0 && way < WAYS && !any_on();
    if (gates && now.sides != SIDES_APART) {
        if (now.sides != SIDES_BEING_TRIED && now.tried_for != ask->number) {
            now.sides = SIDES_BEING_TRIED;
            sides_start(now.clock);
        }
        now.tried_for = ask->number;
        if (now.sides == SIDES_BEING_TRIED) {
            return;                                         // the computer asks again until this is known
        }
        gates = false;
    }
    if (gates) {
        now.state = WATCH_TRYING;
        now.way = way;
        now.trial = ask->number;
        now.from = now.clock + SETTLES;
        now.until = now.from + LISTENS;
        return;                                             // the answer comes when it has listened
    }
    if (ask->what == ASK_CLAMP && ask->mark == MARK && now.state == WATCH_YES && !any_on() && now.box == BOX_GO) {
        now.trial_from = now.clock;
        now.trial_number = ask->number;
        now.clamp = CLAMP_BEING_TRIED;
        now.lasted = 0;
        return;                                             // the answer comes when the T board at the arm's foot has told what it saw
    }
    now.answer = (ask->what == ASK_GATES || ask->what == ASK_CLAMP) && ask->mark == MARK ? ASKED_NOT_NOW : do_it(ask);
    now.asked = ask->number;
}

// The leader gets no point that is not here first: the computer sees to that
static void take_points(const points_message_t *points) {
    if (points->path == 0 || now.state != WATCH_YES || !any_on() || now.led) {
        return;
    }
    if (points->path != now.path || !now.holds) {
        if (!stands()) {
            return;
        }
        int32_t from[JOINTS];
        targets(from);
        follow_start(from);
        now.path = points->path;
        now.holds = true;
        now.next = points->first;
    }
    for (int i = 0; i < points->count; i++) {
        int32_t number = points->first + i, point[JOINTS];
        if (number > now.next) {
            return;                                         // some before it were lost
        }
        memcpy(point, (const uint8_t *) points + offsetof(points_message_t, angle) + (size_t) i * sizeof point, sizeof point);
        if (number == now.next) {
            if (!follow_add(point)) {
                return;
            }
            now.next++;
        }
    }
}

void watch_told(const uint8_t *bytes, int size) {
    for (int i = 0; i < size; i++) {
        int body = wire_take(&now.in, bytes[i]) - 1;
        if (body == sizeof(ask_message_t) && now.in.bytes[0] == ASK_KIND) {
            ask_message_t ask;
            memcpy(&ask, now.in.bytes + 1, sizeof ask);
            take_ask(&ask);
        } else if (body >= (int) offsetof(points_message_t, angle) && now.in.bytes[0] == POINTS_KIND) {
            static points_message_t points;
            memcpy(&points, now.in.bytes + 1, (size_t) body);
            if (body == (int) (offsetof(points_message_t, angle) + points.count * JOINTS * sizeof(int32_t))) {
                take_points(&points);
            }
        }
    }
}

// ---- its own round
static void try_the_gates(void) {
    if (now.clock < now.from) {
        return;
    }
    if (now.way != CHANGES) {
        for (int line = 0; line < LINES; line++) {
            if (now.leader[line] >= now.from) {
                shut(NO_GATES_OPEN, line);
                return;
            }
        }
    }
    if (now.clock < now.until) {
        return;
    }
    if (port_open() != (now.way >= CHANGES)) {
        shut(now.way >= CHANGES ? NO_GATES_SHUT : NO_GATES_OPEN, NOBODY);
        return;
    }
    for (int line = 0; now.way == CHANGES && line < JOINT_LINES; line++) {      // the arm may go without our own boards
        if (now.leader[line] < now.from) {
            shut(NO_NOT_HEARD, line);
            return;
        }
    }
    now.tried |= 1u << now.way;
    now.state = WATCH_SHUT;
    now.asked = now.trial;
    now.answer = ASKED_DONE;
}

static bool too_long(uint64_t since) {
    return since != NOT_YET && now.clock - since > PATIENCE;
}

// Nobody knows how hard it may push; or it may lift with all it has although it stands too far back for that (docs/developments_plans/ADR-005-shoulder_stop); or it
// has the lock ring's torque and another joint is moved, which would twist a tool that is stuck off its balls, or has it for too long
static bool too_strong(int j) {
    const push_about_t *may = &PUSH[j];
    if (now.joints[j].rated <= 0 || now.clock - now.joints[j].limits > LIMITS_PATIENCE) {
        return true;
    }
    if (now.joints[j].angle < may->at_latest && more(j, now.joints[j].back, may->back) && !(j == GRAVITY_JOINT && lifts_by_gravity())) {
        return true;
    }
    uint64_t locks = now.joints[j].locks;
    for (int k = 0; locks != NOT_YET && k < JOINTS; k++) {
        if (k != j && now.joints[k].moved > locks) {
            return true;
        }
    }
    return (locks != NOT_YET && now.clock - locks > LOCK_FOR_MS * MS + LIMITS_PATIENCE) || (now.joints[j].strong != NOT_YET && now.clock - now.joints[j].strong > LIMITS_PATIENCE);
}

// The leader looks at gravity itself before it gives the shoulder all its torque, and does not move it until then
static bool in_doubt(void) {
    return now.trusted != NOT_YET && (now.clock - now.trusted > DOWN_PATIENCE || apart(now.joints[GRAVITY_JOINT].angle, now.trusted_at) > NEXT_TO);
}

static void look_at_the_joints(void) {
    for (int j = 0; j < JOINTS; j++) {
        if (too_long(now.joints[j].heard)) {
            shut(NO_SILENT, j);
        } else if (too_long(now.joints[j].fails)) {
            shut(NO_FAULT, j);
        } else if (too_long(now.joints[j].lags)) {
            shut(NO_LEFT_BEHIND, j);
        } else if (too_strong(j)) {
            shut(NO_TOO_STRONG, j);
        }
    }
    if (in_doubt()) {
        shut(NO_IN_DOUBT, GRAVITY_JOINT);
    }
    if (too_long(now.knocked)) {
        shut(NO_KNOCK, NOBODY);
    }
    if (now.box != BOX_GO && (now.stop_by == NOT_YET || now.stop_by > now.clock + BOX_PATIENCE_MS * MS)) {
        now.stop_by = now.clock + BOX_PATIENCE_MS * MS;     // the joints lose their power soon: the leader has less time for this than for any other stop
    }
    if (now.stop_by != NOT_YET && now.clock > now.stop_by) {
        shut(NO_ASKED, NOBODY);
    }
}

static void look_at_the_sides(void) {
    if (now.sides == SIDES_APART) {
        return;
    }
    if (now.joined == NOT_YET) {
        now.joined = now.clock;
    }
    if (now.clock - now.joined > (uint64_t) (any_on() ? JOINED_MS : JOINED_OFF_MS) * MS) {
        shut(NO_JOINED, NOBODY);
    }
}

static void say(void) {
    watch_message_t out = {.mark = MARK, .state = (uint8_t) now.state, .no = (uint8_t) now.no, .joint = (int8_t) now.joint, .asked = now.asked, .answer = (uint8_t) now.answer,
                            .path = now.path, .holds = now.holds, .next = now.next, .sides = (uint8_t) now.sides, .box = (uint8_t) now.box, .contact = (uint8_t) now.contact, .clamp = (uint8_t) now.clamp};
    uint8_t packed[WIRE_ROOM + 1];
    port_say(packed, wire_pack(packed, WATCH_KIND, &out, sizeof out));
}

void watch_round(uint64_t clock) {
    now.clock = clock;
    now.sides = sides_round(clock);
    look_at_the_box();
    int32_t angles[GRAVITY_JOINT + 1];
    for (int j = 0; j <= GRAVITY_JOINT; j++) {
        angles[j] = now.joints[j].angle;
    }
    down_round(clock, angles);
    if (now.state == WATCH_TRYING) {
        try_the_gates();
    } else if (now.state == WATCH_YES && any_on()) {
        look_at_the_joints();
    }
    if (now.state == WATCH_YES) {
        look_at_the_sides();
    }
    if (now.state == WATCH_YES) {
        if (port_open()) {
            now.shut_since = NOT_YET;
        } else if (now.shut_since == NOT_YET) {
            now.shut_since = now.clock;
        } else if (now.clock - now.shut_since > 2 * SETTLES) {     // before the joints count as silent, which they are because of this
            shut(NO_GATES_SHUT, NOBODY);
        }
    }
    if (now.state == WATCH_YES || (now.state == WATCH_TRYING && now.way >= CHANGES)) {
        now.pin = !now.pin;
    } else if (now.state == WATCH_TRYING) {
        now.pin = now.way == STAYS_HIGH;
    }
    port_pin(now.pin);
    contact_round();
    clamp_round();
    if (now.clock - now.said >= WATCH_SAYS_MS * MS) {
        now.said = now.clock;
        say();
    }
}
