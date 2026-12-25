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
from concurrent.futures import ProcessPoolExecutor
from http.client import HTTPConnection

import numpy as np

import change_check
import limits_check
from bus_check import standing
from control_board import build
from limits_check import SHOULDER, arm_model
import traced

import by_hand  # noqa: E402  (control_board knows where they are)
import serve  # noqa: E402

ARM = serve.ARM
MOST = 6000                     # bytes of the guide: whoever reads it pays for each
said = []


def say(good, line):
    said.append((bool(good), line))


class Client:
    """Somebody with the address and nothing else. The server runs beside it, as fast as the simulated arm goes."""

    def __init__(self, server):
        self.server = server
        self.runs = threading.Thread(target=server.run, daemon=True)
        self.runs.start()

    def sends(self, method, path, body=None, **headers):
        """The status and what came back, read if it is JSON."""
        line = HTTPConnection(serve.HERE, self.server.port, timeout=60)
        line.request(method, path, body if body is None or isinstance(body, str) else json.dumps(body), headers)
        reply = line.getresponse()
        text = reply.read().decode("utf-8")
        line.close()
        return reply.status, json.loads(text) if reply.getheader("Content-Type").startswith("application/json") else text

    def arm(self, wait=0):
        return self.sends("GET", f"{ARM}?wait={wait}")[1]

    def asks(self, what, **how):
        """Has it done and waits for the end: "" or why not."""
        status, got = self.sends("POST", f"{ARM}/{what}", how)
        if status != 200:
            return got["error"]["message"]
        while (its := self.arm(30))["doing"]:
            pass
        return its["went_wrong"]

    def ends(self):
        self.server.ends = True
        self.runs.join(20)


def arm_in_doubt(zero, pose=(0.0, -60.0, 90.0, 0.0, 40.0, 0.0), pause=0.0005, port=0):
    """An arm whose shoulder says that it stands `zero` degrees in front of where it does, elbow up."""
    arm, board, _, _ = limits_check.person_at(zero, np.array(pose))
    return arm, board, serve.Server(board.link, lambda: arm.clock.run(0.005), True, port, pause)


def arm_in_a_holder(name="hotend", says="shutting the hotend's lock ring", after=1.1, pause=0.0005, port=0):
    """An arm that was stopped in the middle of taking a tool, its ring half turned."""
    there, since = change_check.ready(name), [None]

    def stop(change):
        since[0] = there.arm.clock.now if change.says == says and since[0] is None else since[0]
        if since[0] is not None and there.arm.clock.now - since[0] >= after and there.board.state == "on":
            there.board.stop()
    change_check.go(there, name, meanwhile=stop)
    there.arm.clock.run(1.0)
    return there, serve.Server(there.board.link, lambda: there.arm.clock.run(0.005), True, port, pause)


# ---- what is found at the address
def every_door_leads_in():
    client = Client(serve.simulated(0, 0.0005))
    sends = client.sends
    root, guide = sends("GET", "/"), sends("GET", serve.ITS_GUIDE)
    index, schema = sends("GET", serve.INDEX)[1], sends("GET", serve.SCHEMA)[1]
    say(root[0] == 200 and all(p in root[1] for p in (serve.ITS_GUIDE, serve.INDEX, serve.SCHEMA)) and "simulated" in root[1] and sends("GET", "/llms.txt") == guide,
        "the bare address names the guide, the index and the schema, and says that the arm is a simulated one")
    lost = [sends("GET", "/api"), sends("GET", "/api/v1/move"), sends("POST", "/api/v1/stop", {})]
    say(all(s == 404 and serve.INDEX in e["error"]["message"] for s, e in lost), f"a guessed path is answered with the way in: {lost[1][1]['error']['message']}")
    say(list(index["paths"]) == list(schema) and all(sends("GET", p)[0] == 200 for p in index["paths"]) and all(sends("GET", f"{serve.SCHEMA}?path={p}")[1] == {p: schema[p]} for p in schema),
        f"each of the {len(schema)} paths of the index can be read, and has its part of the schema")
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
    wrong += sorted(names - set(state) - {"who"})
    say(not wrong and len(names) > 5 and len(guide[1].encode("utf-8")) < MOST, f"every path, example and field that the guide names is there, and it is {len(guide[1].encode('utf-8'))} bytes long, {MOST} at most{'; not there: ' + ', '.join(wrong) if wrong else ''}")
    client.ends()


def nothing_wrong_is_taken():
    client = Client(serve.simulated(0, 0.0005))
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
    client = Client(serve.simulated(0, 0.0005))
    good = not client.asks("set-up", who="a check") and not client.asks("switch-on", who="a check")
    status, begun = client.sends("POST", f"{ARM}/move", {"joint": "J1", "by": -60, "who": "a check"})
    held = []
    waits = threading.Thread(target=lambda: held.append(client.arm(30)))
    waits.start()
    while not client.arm()["moves"]:
        time.sleep(0.02)
    second = client.sends("POST", f"{ARM}/move", {"joint": "J2", "by": -5})
    stopped = client.asks("stop", who="somebody else")
    waits.join(30)
    now = client.arm()
    say(good and status == 200 and "turning J1" in begun["doing"] and second[0] == 409 and not stopped and now["arm"] == "stopped" and held and not held[0]["doing"],
        f"stopped on its way, while another one waits for the end of it: {now['arm']}, {now['why']}; what waited is answered")
    again = [client.asks("stop"), client.asks("stop")]
    log = client.sends("GET", serve.LOG)[1]
    last = [e for e in log["log"] if e.get("ended") == f"{ARM}/move"]
    numbers, asked = [e["number"] for e in log["log"]], [(e["who"], e["asked"]) for e in log["log"] if "asked" in e]
    fields = set(serve.ENTRY) >= {k for e in log["log"] for k in e}
    part = client.sends("GET", f"{serve.LOG}?after={numbers[-2]}")[1]["log"]
    early = [e for e in log["log"] if e.get("arm") == "ready" and e["why"]]
    say(again == ["", ""] and not early and numbers == list(range(1, log["next"])) and ("somebody else", f"{ARM}/stop") in asked and any("cut short" in e["went_wrong"] for e in last) and fields and len(part) == 1,
        f"a stop may be said again; the log has {len(numbers)} entries without a gap and says who stopped it: {last[0]['went_wrong'] if last else 'nothing'}")
    client.ends()


# ---- what a person needs it for
def to_the_zero_pin():
    arm, board, server = arm_in_doubt(-25.0)
    client = Client(server)
    set_up = client.asks("set-up")
    zero, face = client.arm()["zero"], client.arm()["tool_face"]
    plain, alone, not_yet = client.asks("switch-on"), client.asks("switch-on-weak"), client.asks("switch-on-weak", tool_is_off=False)
    say(not set_up and "in doubt" in zero and face is None and "in doubt" in plain and "tool_is_off is needed" in alone and "a person at the arm" in not_yet and standing(arm),
        f"a shoulder that is 25 degrees out: not switched on as usual, nor weak without a person's word: {alone}")
    good, steps = not client.asks("switch-on-weak", tool_is_off=True), 0
    while good and steps < 40 and abs(arm.angles()[SHOULDER]) > 0.1:
        steps += 1
        good = not client.asks("move", joint="J2", by=round(float(np.clip(-arm.angles()[SHOULDER], -by_hand.BLIND, by_hand.BLIND)), 2))
    client.asks("stop")
    say(good and abs(arm.angles()[SHOULDER]) < 0.2 and board.state == "stopped", f"weak, it goes to its zero pin over HTTP in {steps} moves, stands {abs(arm.angles()[SHOULDER]):.2f} degrees from it, and is put onto its brakes")
    alone = client.asks("take-zero", joint="J2")
    went = client.asks("take-zero", joint="J2", pin_is_in=True)
    says = client.arm()
    went = went or client.asks("switch-on")
    client.ends()
    say("pin_is_in is needed" in alone and not went and not says["zero"] and "J2 stands at 0" in says["done"] and board.state == "on" and limits_check.about(limits_check.may(arm, SHOULDER)[0], limits_check.HIGH),
        f"on a person's word that the pin is in it takes its zero there, and is switched on as usual with all its torque. It says: {says['done']}{'; ' + went if went else ''}")


def out_of_a_holder():
    there, server = arm_in_a_holder()
    ring, client = there.ring, Client(server)
    first = client.arm()
    began = there.arm.clock.now
    went = client.asks("set-up") or client.asks("switch-on") or client.asks("lead-out")
    took, last = there.arm.clock.now - began, client.arm()
    client.ends()
    well = first["arm"] == "stopped" and not went and change_check.at_rest(there) and not change_check.fell(there) and last["arm"] == "on" and first["place"] == "in or over the hotend's holder" and last["place"] == "the rest pose" and "stays in its holder" in last["done"]
    again, _, _ = change_check.go(there, "hotend")
    say(well and again.done and there.locked, f"stopped with the lock ring at {abs(ring):.0f} of 30 degrees: led out over HTTP in {took:.0f} s, and the next change goes well. It says: {last['done']}{'; ' + went if went else ''}{'; ' + again.failed if again.failed else ''}")


CHECKS = [every_door_leads_in, nothing_wrong_is_taken, it_is_stopped, to_the_zero_pin, out_of_a_holder]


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
    with ProcessPoolExecutor(5) as pool:
        for lines in pool.map(found, chosen):
            for good, line in lines:
                bad += not good
                print(("pass  " if good else "FAIL  ") + line, flush=True)
    print("Verdict:", "FAIL" if bad else "pass")
    return 1 if bad else 0


if __name__ == "__main__":
    traced.run(main)
