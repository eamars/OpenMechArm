"""Can the arm be led by somebody who has nothing but its address? Everything here goes over HTTP (Software/serve.py), to the simulated arm.

Run:  python sim/serve_check.py       one line for each check; about a minute and a half

A weak arm goes to its shoulder's zero pin, takes its zero there, and an arm that was stopped in a tool's holder is led out of it, as in sim/limits_check.py and sim/change_check.py. The guide's
examples and the words it uses are held against what the arm really takes and says. And nothing that is wrong is taken, nor anything from elsewhere.
"""

from __future__ import annotations

import json
import re
import socket
import sys
import threading
import time
from http.client import HTTPConnection

import numpy as np

import change_check
import limits_check
import situations
from bus_check import standing
from control_board import build
from limits_check import SHOULDER, arm_model
import traced
from workers import side_by_side

import by_hand  # noqa: E402  (control_board knows where they are)
import serve  # noqa: E402

ARM = serve.ARM
MOST = 6000                     # bytes of the guide: whoever reads it pays for each
said = []


def say(good, line):
    said.append((bool(good), line))


class Client:
    """Somebody with the address and nothing else. The server runs beside it, as fast as the simulated arm goes: how far that gets between two requests is chance, and no verdict may hang on it.
    stands() = whether the arm's time stands still."""

    def __init__(self, server):
        self.server, self.stands, turn = server, lambda: False, server.turn
        server.turn = lambda: None if self.stands() else turn()
        self.runs = threading.Thread(target=server.run, daemon=True)
        self.runs.start()

    def sends(self, method, path, body=None, **headers):
        """The status and what came back, read if it is JSON."""
        line = HTTPConnection(serve.HERE, self.server.port, timeout=60)
        line.request(method, path, body if body is None or isinstance(body, str) else json.dumps(body), headers)
        reply = line.getresponse()
        got, kind = reply.read(), reply.getheader("Content-Type")
        line.close()
        return reply.status, got if kind.startswith("image/") else json.loads(got) if kind.startswith("application/json") else got.decode("utf-8")

    def arm(self, wait=0):
        return self.sends("GET", f"{ARM}?wait={wait}")[1]

    def ended(self):
        """The arm's state as soon as nothing goes on any more."""
        while (its := self.arm(30))["doing"]:
            pass
        return its

    def asks(self, what, **how):
        """Has it done and waits for the end: "" or why not."""
        status, got = self.sends("POST", f"{ARM}/{what}", how)
        return got["error"]["message"] if status != 200 else self.ended()["went_wrong"]

    def ends(self):
        self.server.ends = True
        self.runs.join(20)


def serves(arm, board):
    return Client(serve.Server(board.link, lambda: arm.clock.run(0.005), True, 0, 0.0005))


# ---- what is found at the address
def every_door_leads_in():
    client = Client(serve.simulated(0))
    sends = client.sends
    root, guide = sends("GET", "/"), sends("GET", serve.ITS_GUIDE)
    index, schema = sends("GET", serve.INDEX)[1], sends("GET", serve.SCHEMA)[1]
    say(root[0] == 200 and all(p in root[1] for p in (serve.ITS_GUIDE, serve.INDEX, serve.SCHEMA)) and "simulated" in root[1] and sends("GET", "/llms.txt") == guide,
        "the bare address names the guide, the index and the schema, and says that the arm is a simulated one")
    lost = [sends("GET", "/api"), sends("GET", "/api/v1/move"), sends("POST", "/api/v1/stop", {})]
    say(all(s == 404 and serve.INDEX in e["error"]["message"] for s, e in lost), f"a guessed path is answered with the way in: {lost[1][1]['error']['message']}")
    say(list(index["paths"]) == list(schema) and all(sends("GET", p)[0] == (409 if p == serve.PICTURE else 200) for p in index["paths"]) and all(sends("GET", f"{serve.SCHEMA}?path={p}")[1] == {p: schema[p]} for p in schema),
        f"each of the {len(schema)} paths of the index can be read, and has its part of the schema; the picture once the arm knows how it stands")
    state = client.arm()
    say(list(state) == list(schema[ARM]["reply"]) and set(state["can_now"]) | set(state["not_now"]) == set(serve.ACTIONS), "the arm's state has the fields that the schema describes, in its order, and says of each action whether it may be now")

    wrong = []
    for method, path, example in re.findall(r"`(GET|POST) (/api\S*?)`(?: with `(\{.*?\})`)?", guide[1]):
        path = path.split("?")[0]
        try:
            assert path in schema and schema[path]["method"] == method
            serve.checked(json.loads(example or "{}"), schema[path].get("takes", {}) if example else {}, "", "field")
        except (AssertionError, serve.No) as why:
            wrong.append(f"{method} {path} {example} {why}")
    names = set(re.findall(r"`([a-z_]+)`", guide[1]))
    wrong += sorted(names - set(state) - set(state["joints"]["J1"]) - {"who"})
    say(not wrong and len(names) > 5 and len(guide[1].encode("utf-8")) < MOST, f"every path, example and field that the guide names is there, and it is {len(guide[1].encode('utf-8'))} bytes long, {MOST} at most{'; not there: ' + ', '.join(wrong) if wrong else ''}")
    client.ends()


def nothing_wrong_is_taken():
    client = Client(serve.simulated(0))
    sends, move = client.sends, f"{ARM}/move"
    early = sends("POST", move, {"joint": "J1", "by": 5})
    say(early[0] == 409 and early[1]["error"]["code"] == "not_now" and "not switched on" in early[1]["error"]["message"], f"what cannot be now is refused with the reason: {early[1]['error']['message']}")
    began = client.asks("set-up")                               # the arm has had its power for a moment only, and its joints are not awake
    good = not began and not client.asks("switch-on")
    say(good, f"set up right after the power has come on, it waits for its joints{': ' + began if began else ''}")
    before = client.arm()["joints"]
    codes = {}
    for what, body, query in (("unknown_field", {"joint": "J1", "by": 5, "dry_run": True}, ""), ("unknown_parameter", {"joint": "J1", "by": 5}, "?dry_run=1"), ("wrong_type", {"joint": "J1", "by": "5"}, ""),
                              ("wrong_type", '{"joint": "J1", "by": NaN}', ""), ("wrong_type", {"joint": "J1", "by": True}, ""), ("unknown_choice", {"joint": "J7", "by": 5}, ""), ("missing_field", {"by": 5}, ""),
                              ("refused", {"joint": "J1"}, ""), ("refused", {"joint": "J1", "by": 5, "to": 5}, ""), ("refused", {"joint": "J2", "to": 0}, ""), ("refused", {"joint": "J1", "to": 170}, ""),
                              ("not_json", "joint=J1&by=5", ""), ("not_json", "[1]", "")):
        status, got = sends("POST", move + query, body)
        codes[f"{body}{query}"] = status >= 400 and got["error"]["code"] == what and got["error"]["see"].startswith("/api/")
    codes["wait"] = sends("GET", f"{ARM}?wait=99")[1]["error"]["max"] == serve.LONGEST
    codes["put"] = sends("PUT", move, {})[0] == sends("POST", ARM, {})[0] == 405
    elsewhere = [sends("POST", move, {"joint": "J1", "by": 5}, Origin="http://example.com"), sends("POST", move, {"joint": "J1", "by": 5}, Origin="null"), sends("POST", move, {"joint": "J1", "by": 5}, Host="example.com")]
    after = client.arm()["joints"]
    say(good and all(codes.values()) and before == after, f"{len(codes)} requests with something wrong in them are each refused by name, and the arm has not moved{'; not: ' + ', '.join(k for k, v in codes.items() if not v) if not all(codes.values()) else ''}")
    say([s for s, _ in elsewhere] == [403] * 3 and before == after, "a web page from elsewhere, open in a browser on the arm's computer, moves nothing")
    try:
        out = socket.gethostbyname(socket.gethostname())
        socket.create_connection((out, client.server.port), 2).close()
        reached = not out.startswith("127.")
    except OSError:
        reached = False
    say(not reached, "at the computer's address in the network nobody answers")
    client.ends()


def it_is_stopped():
    client = Client(serve.simulated(0))
    good = not client.asks("set-up", who="a check") and not client.asks("switch-on", who="a check")
    client.stands = lambda: client.server.hand.link.report["moves"]     # on its way, for as long as it takes to ask for the next two things
    status, begun = client.sends("POST", f"{ARM}/move", {"joint": "J1", "by": -60, "who": "a check"})
    held = []
    waits = threading.Thread(target=lambda: held.append(client.ended()))
    waits.start()
    while not (now := client.arm())["moves"] and now["doing"]:
        time.sleep(0.02)
    second = client.sends("POST", f"{ARM}/move", {"joint": "J2", "by": -5})
    stops = client.sends("POST", f"{ARM}/stop", {"who": "somebody else"})
    client.stands = lambda: False
    now = client.ended()
    waits.join()
    say(good and status == 200 and "turning J1" in begun["doing"] and second[0] == 409 and stops[0] == 200 and not now["went_wrong"] and now["arm"] == "stopped" and held and not held[0]["doing"],
        f"stopped on its way, while another one waits for the end of it: {now['arm']}, {now['why']}; what waited is answered")
    again = [client.asks("stop"), client.asks("stop")]
    log = client.sends("GET", serve.LOG)[1]
    last = [e for e in log["log"] if e.get("ended") == f"{ARM}/move"]
    numbers, asked = [e["number"] for e in log["log"]], [(e["who"], e["asked"]) for e in log["log"] if "asked" in e]
    fields = set(serve.ENTRY) >= {k for e in log["log"] for k in e}
    part = client.sends("GET", f"{serve.LOG}?after={numbers[-2]}")[1]["log"]
    early = [e for e in log["log"] if e.get("arm") == "ready" and e["why"]]
    say(again == ["", ""] and not early and numbers == list(range(1, log["next"])) and ("somebody else", f"{ARM}/stop") in asked and any("cut short" in e["went_wrong"] for e in last) and fields and part[:1] == log["log"][-1:],
        f"a stop may be said again; the log has {len(numbers)} entries without a gap and says who stopped it: {last[0]['went_wrong'] if last else 'nothing'}")
    client.ends()


# ---- the page
def the_page():
    """What it asks for, reads and says is there. How it looks, a person has to see: python Software/serve.py --open"""
    client = Client(serve.simulated(0))
    sends = client.sends
    status, page = sends("GET", "/", Accept="text/html,*/*;q=0.8")
    page = page[page.index("<body>"):]
    state, joint = set(by_hand.STATE), set(client.arm()["joints"]["J1"])
    asks = set(re.findall(r'data-do="([^"$]+)"', page)) | set(re.findall(r'press\("([^"]+)"', page))
    reads, of_joint = set(re.findall(r"\barm\??\.([a-z_]+)", page)), set(re.findall(r"\bjoint\.([a-z_]+)", page))
    wrong = sorted({a for a in asks if f"{ARM}/{a}" not in serve.ACTIONS} | reads - state | of_joint - joint | set(re.findall(r"by_hand|\bJSON-RPC\b|https?://", page)))
    say(status == 200 and len(asks) >= 5 and len(reads) > 10 and not wrong, f"a browser gets the page. The {len(asks)} things it asks for and the {len(reads | of_joint)} fields it reads are all there{': not ' + ', '.join(wrong) if wrong else ''}")
    early = sends("GET", serve.PICTURE)
    good = not client.asks("switch-on")
    ways = {name: (j["plus"], j["minus"]) for name, j in client.arm()["joints"].items()}
    before = client.arm()["tool_face"]
    good = good and not client.asks("move", joint="J3", by=6)
    after, says = client.arm()["tool_face"], client.arm()["done"]
    went = {"up": after["up"] - before["up"], "out": after["out"] - before["out"]}
    went = {**went, "down": -went["up"], "in": -went["out"]}[ways["J3"][0]]
    say(good and went > 10 and f"turned {ways['J3'][0]} by 6°" in says and ways["J1"] == by_hand.ROUND, f"at its rest pose, switched on with one request, the elbow takes the tool {went} mm {ways['J3'][0]}, as the word on it says")
    pictures = [sends("GET", f"{serve.PICTURE}{how}") for how in ("", "?joint=J1&by=20", "?view=above", "?view=above&joint=J1&by=20")]
    say(early[0] == 409 and [s for s, _ in pictures] == [200] * 4 and all(p[:2] == b"\xff\xd8" for _, p in pictures) and len({p for _, p in pictures}) == 4, "it is drawn from its side and from above, with and without a step in blue; not before it knows how it stands")
    known, no = sends("GET", serve.SIMULATED)[1]["situations"], sends("POST", serve.SIMULATED, {"situation": "on the moon"})
    begun = sends("POST", serve.SIMULATED, {"situation": "wrong zero"})
    meanwhile = sends("GET", ARM)
    while sends("GET", serve.SIMULATED)[1]["being_made"]:
        time.sleep(0.1)
    there, pin = client.arm(), client.asks("take-zero", joint="J2", pin_is_in=True)
    doubt = there["joints"]["J2"]["doubt"]
    say(set(known) == set(situations.SITUATIONS) and no[0] == 400 and begun[0] == 200 and meanwhile[0] in (200, 503) and doubt == "in doubt",
        f"the simulated arm can be put into {len(known)} situations. Asked at once, one with a wrong zero says of J2: {doubt or 'nothing'}")
    say("40° to go, down" in pin, f"its zero pin goes in only where a real one would: {pin}")
    client.ends()


# ---- what a person needs it for
def to_the_zero_pin():
    there = situations.with_a_wrong_zero(-25.0, (0.0, -60.0, 90.0, 0.0, 40.0, 0.0))
    arm, board = there.arm, there.board
    client = serves(arm, board)
    set_up = client.asks("set-up")
    zero, face = client.arm()["zero"], client.arm()["tool_face"]
    plain, alone, not_yet = client.asks("switch-on"), client.asks("switch-on-weak"), client.asks("switch-on-weak", tool_is_off=False)
    say(not set_up and "in doubt" in zero and face is None and "in doubt" in plain and "tool_is_off is needed" in alone and "a person at the arm" in not_yet and standing(arm),
        f"a shoulder that is 25 degrees out: not switched on as usual, nor weak without a person's word: {alone}")
    good, steps = not client.asks("switch-on-weak", tool_is_off=True), 0
    word, elbow = lambda: client.arm()["joints"]["J2"]["plus"], lambda: 1000 * float(arm.data.body("link3").xpos[2])
    was, first = elbow(), word()
    while good and steps < 40 and situations.to_the_pin(arm, "J2"):
        steps += 1
        good = not client.asks("move", joint="J2", by=round(float(np.clip(-arm.angles()[SHOULDER], -by_hand.BLIND, by_hand.BLIND)), 2))
    client.asks("stop")
    say(good and situations.to_the_pin(arm, "J2") == 0 and board.state == "stopped" and (first, word()) == ("out", "down") and was - elbow() > 100, f"weak, it goes to its zero pin over HTTP in {steps} moves, first {first} and then {word()} as it says, stands {abs(arm.angles()[SHOULDER]):.2f} degrees from it, and is put onto its brakes")
    alone = client.asks("take-zero", joint="J2")
    once = client.asks("take-zero", joint="J2", pin_is_in=True)
    went = client.asks("take-zero", joint="J2", pin_is_in=True, looked_again=True)
    says = client.arm()
    went = went or client.asks("switch-on")
    client.ends()
    say("pin_is_in is needed" in alone and "look again" in once and not went and not says["zero"] and "J2 stands at 0" in says["done"] and board.state == "on" and limits_check.about(limits_check.may(arm, SHOULDER)[0], limits_check.HIGH),
        f"on a person's word that the pin is in, given twice as the new zero is far from the last one, it takes its zero there, and is switched on as usual with all its torque. It says: {says['done']}{'; ' + went if went else ''}")


def out_of_a_holder():
    there = situations.taking()
    ring, client = there.ring, serves(there.arm, there.board)
    first = client.arm()
    began = there.arm.clock.now
    went = client.asks("lead-out")
    took, last = there.arm.clock.now - began, client.arm()
    client.ends()
    well = first["arm"] == "stopped" and not went and change_check.at_rest(there) and not change_check.fell(there) and last["arm"] == "on" and first["holder"] == "hotend" and not last["holder"] and last["at_rest"] and "stays in its holder" in last["done"]
    again, _, _ = change_check.go(there, "hotend")
    say(well and again.done and there.locked, f"stopped with the lock ring at {abs(ring):.0f} of 30 degrees: led out over HTTP in {took:.0f} s with nothing else asked for, and the next change goes well. It says: {last['done']}{'; ' + went if went else ''}{'; ' + again.failed if again.failed else ''}")


def takes_a_tool():
    """And puts it back, with nothing but what its state offers."""
    there = situations.at_rest()
    client = Client(serve.Server(there.board.link, lambda: there.arm.clock.run(0.005), True, 0, 0.0005, tools=there.names))
    offered = lambda what: f"{ARM}/{what}" in client.arm()["can_now"]
    early = offered("take-tool"), offered("put-tool-back")
    good = not client.asks("switch-on")
    none_on = offered("take-tool"), offered("put-tool-back")
    missing = client.asks("take-tool", tool="gripper")
    went = client.asks("take-tool", tool="hotend")
    on, held = client.arm(), there.locked and there.board.own.mount.name == "hotend"
    say(good and not went and held and on["done"].startswith("the hotend is on") and on["lock_switch"] == "right" and on["at_rest"] and early == (False, False) and none_on == (True, False) and offered("put-tool-back"),
        f"switched on, it takes the hotend: {on['done']}. Not offered before it is on, nor putting back before a tool is{'; ' + went if went else ''}")
    say("no gripper on this bench" in missing, f"a tool that is not there: {missing}")
    went = client.asks("take-tool", tool="touch probe")
    other = client.arm()
    swapped = there.name == "touch probe" and there.locked and there.high["hotend"] - 1 < 1000 * there.data.xpos[there.model.body("hotend").id][2] < there.high["hotend"] + 1
    back = client.asks("put-tool-back")
    last = client.arm()
    client.ends()
    say(not went and swapped and not back and not there.locked and last["at_rest"] and not last["tool_on"] and not offered_by(last, "put-tool-back"),
        f"the other one: the hotend goes into its holder first. {other['done']}. Then: {last['done']}{'; ' + (went or back) if went or back else ''}")


def offered_by(state, what):
    return f"{ARM}/{what}" in state["can_now"]


def sets_the_lock_switch():
    """The switch was set without its gauge. Whoever has only the address finds out, has a person set it, and proves it."""
    there = situations.with_a_wrong_switch()
    client = Client(serve.Server(there.board.link, lambda: there.arm.clock.run(0.005), True, 0, 0.0005, tools=there.names))
    good = not client.asks("switch-on")
    no = client.asks("take-tool", tool="hotend")
    after, twice, on = client.arm(), client.asks("take-tool", tool="hotend"), client.asks("lock-switch-set", by_its_gauge=True)
    says = [e["says"] for e in client.sends("GET", serve.LOG)[1]["log"] if "too far out" in e.get("says", "") and not e.get("refused")]
    say(good and "too far out" in no and after["lock_switch"] == "out of place" and after["at_rest"] and not there.locked and not offered_by(after, "take-tool") and "too far out" in twice and "brakes" in on and len(says) == 1,
        f"a lock switch set without its gauge: no tool is taken, nor offered again, and the log says it once. {no}")
    words = re.findall(r'"([^"]+)"', no)[-1:]
    say(bool(words) and f">{words[0]}</button>" in serve.PAGE.read_text(encoding="utf-8") and words[0] in by_hand.WHAT["lock switch set"].about,
        f"what it asks to be told then is on a button of the page, and in the description of the call: {words}")
    client.asks("stop")
    alone, unsure = client.asks("lock-switch-set"), client.asks("lock-switch-set", by_its_gauge=False)
    there.sets_switch()                                         # a person does
    went = client.asks("lock-switch-set", by_its_gauge=True)
    unread = client.arm()["lock_switch"]
    went = went or client.asks("switch-on") or client.asks("take-tool", tool="hotend")
    last = client.arm()
    client.ends()
    say("by_its_gauge is needed" in alone and "a person at the arm" in unsure and unread == "not read yet" and not went and there.locked and last["lock_switch"] == "right" and "The lock switch stands right" in last["done"],
        f"set, and only on a person's word, it counts once a tool was taken: {last['done']}{'; ' + went if went else ''}")


CHECKS = [every_door_leads_in, nothing_wrong_is_taken, it_is_stopped, the_page, to_the_zero_pin, out_of_a_holder, takes_a_tool, sets_the_lock_switch]


def found(k):
    said.clear()
    try:
        CHECKS[k]()
    except Exception as why:
        say(False, f"{CHECKS[k].__name__} did not get to its end: {why!r}")
    return list(said)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    chosen, bad = [k for k, c in enumerate(CHECKS) if not sys.argv[1:] or any(w in c.__name__ for w in sys.argv[1:])], 0
    arm_model.meshes.parts()
    for program in build.PROGRAMS:
        build.pc(program)
    with side_by_side(len(chosen)) as pool:
        for lines in pool.map(found, chosen):
            for good, line in lines:
                bad += not good
                print(("pass  " if good else "FAIL  ") + line, flush=True)
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    traced.run(main)
