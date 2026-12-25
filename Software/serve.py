"""The arm over HTTP, for a person's program or an agent that helps a person: see how it stands, set it up, switch it on, turn one joint slowly, lead it out of a holder, stop it.

Run:  python Software/serve.py [--port 8765]        with the simulated arm, bare and at rest. Ctrl+C ends it

Whoever has the address finds everything else there: the guide (guide.md), the index of all paths, and the schema, made from the tables that by_hand.py runs on.
A GET changes nothing. A POST does one thing or refuses it with the reason. Nothing that is sent is dropped without a word.

It answers on this computer only, and to no web page from elsewhere that is open in a browser here (docs/developments_plans/ADR-002-software_stack).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

import by_hand

GUIDE = Path(__file__).with_name("guide.md")
PORT, HERE = 8765, "127.0.0.1"
V1 = "/api/v1"
ARM, LOG, INDEX, SCHEMA, ITS_GUIDE = f"{V1}/arm", f"{V1}/log", V1, f"{V1}/schema", f"{V1}/guide"
LONGEST, MOST = 30, 4096                # s a read may wait; bytes of a body
KEPT = 200                              # entries of the log
ACTIONS = {f"{ARM}/{what.replace(' ', '-')}": what for what in by_hand.WHAT}
WHO = {"type": "string", "about": "who asks, for the log"}
ENTRY = {"number": "counted from 1 since this program began", "at": "this computer's time", "who": "who asked", "asked": "the path that was asked for", "with": "what was sent with it",
         "refused": "why it was not begun", "ended": "the path whose action has ended", "went_wrong": "why it went no further. Empty: it is done", "done": "what came of it", "arm": "the arm came to this state",
         "why": "for what reason"}
READS = {                               # path: what it is, what may be asked behind a "?", what the reply holds
    INDEX: ("this index: every path with its method", {}, None),
    ITS_GUIDE: ("the guide: read it first", {}, None),
    SCHEMA: ("every action with what it takes, and every field of a reply", {"path": {"type": "string", "about": "one path of the index, for its part alone"}}, None),
    ARM: ("how the arm stands, what goes on, and what can be asked for now", {
        "wait": {"type": "number", "unit": "seconds", "min": 0, "max": LONGEST, "about": "the reply comes when nothing goes on any more, or after so long"}},
        {"simulated": "true: there is no real arm behind this", **by_hand.STATE}),
    LOG: ("what was asked for and by whom, how it ended, and each time the arm's state changed", {
        "after": {"type": "number", "min": 0, "about": "only the entries with a higher number"}},
        {"first": f"the oldest entry that is kept, of {KEPT} at most", "next": "the number the next one gets", "log": ENTRY}),
}


class No(Exception):
    """What was sent cannot be done. code and field are for a program, the message is for whoever reads."""

    def __init__(self, status, code, message, see=INDEX, **more):
        super().__init__(message)
        self.status, self.body = status, {"error": {"code": code, "message": message, **more, "see": see}}


def checked(sent, takes, see, kind):
    """What was sent, when all of it is known and of the right type. kind = "field" of a body, or "parameter" behind the "?"."""
    for name, value in sent.items():
        its = takes.get(name)
        if its is None:
            raise No(400, f"unknown_{kind}", f'there is no "{name}" here. ' + (f"There is: {', '.join(takes)}" if takes else "Nothing is taken"), see, field=name)
        if kind == "parameter" and its["type"] == "number":
            try:
                sent[name] = value = float(value)
            except ValueError:
                pass
        right = {"number": isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value), "string": isinstance(value, str), "boolean": isinstance(value, bool)}
        if not right[its["type"]]:
            raise No(400, "wrong_type", f"{name} has to be a {its['type']}", see, field=name)
        if "choices" in its and value not in its["choices"]:
            raise No(400, "unknown_choice", f'there is no {name} "{value}"', see, field=name, choices=its["choices"])
        if not its.get("min", value) <= value <= its.get("max", value):
            raise No(400, "out_of_range", f"{name} is {value:g}", see, field=name, **{k: its[k] for k in ("min", "max") if k in its})
    for name, its in takes.items():
        if its.get("needed") and name not in sent:
            raise No(400, "missing_field", f"{name} is needed: {its['about']}", see, field=name)
    return sent


def usage(path):
    """What an action takes, for its GET and for the schema."""
    its = by_hand.WHAT[ACTIONS[path]]
    example = {"set up": {}, "move": {"joint": "J1", "by": 5}, "switch on weak": {"tool_is_off": True}, "take zero": {"joint": "J2", "pin_is_in": True}}.get(ACTIONS[path], {})
    return {"method": "POST", "about": its.about, "takes": {**its.takes, "who": WHO}, "example": {**example, "who": "your name"}}


def described(path):
    if path in ACTIONS:
        return usage(path)
    about, query, reply = READS[path]
    return {"method": "GET", "about": about, **({"query": query} if query else {}), **({"reply": reply} if reply else {})}


class Server:
    """turn() lets time go on for the arm and its link, by a few milliseconds each time; run() calls it for ever. pause = s between two."""

    def __init__(self, link, turn, simulated, port=PORT, pause=0.003):
        self.hand, self.turn, self.simulated, self.pause = by_hand.ByHand(link), turn, simulated, pause
        self.lock, self.log, self.count, self.ends = threading.RLock(), [], 0, False
        self._asked, self._was = None, link.state
        self.http = Http((HERE, port), Request)
        self.http.arm, self.port = self, self.http.server_address[1]

    def run(self):
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        try:
            while not self.ends:
                with self.lock:
                    self.turn()
                    self.hand.tick()
                    self._notes()
                time.sleep(self.pause)                          # so that a request gets its turn
        finally:
            self.http.shutdown()
            self.http.server_close()

    # ---- the log
    def _note(self, **what):
        self.count += 1
        self.log = [*self.log, {"number": self.count, "at": datetime.now().astimezone().isoformat(timespec="seconds"), **what}][-KEPT:]

    def _notes(self):
        if self._asked and not self.hand.busy:
            self._note(ended=self._asked, went_wrong=self.hand.failed, done="" if self.hand.failed else self.hand.came)
            self._asked = None
        state = self.hand.link.state
        if state != self._was and not (state == "ready" and self.hand.busy):       # gravity has not been asked yet: a word on the shoulder's zero would be too early
            self._was = state
            self._note(arm=state, why=self.hand.link.why)

    # ---- what can be read
    def state(self, wait=0.0):
        until = time.monotonic() + wait
        while True:
            with self.lock:
                if not self.hand.busy or time.monotonic() >= until or self.ends:
                    its, paths = self.hand.state(), {what: path for path, what in ACTIONS.items()}
                    its["can_now"], its["not_now"] = [paths[what] for what in its["can_now"]], {paths[what]: why for what, why in its["not_now"].items()}
                    return {"simulated": self.simulated, **its}
            time.sleep(0.05)

    def entries(self, after=0):
        with self.lock:
            return {"first": self.log[0]["number"] if self.log else 1, "next": self.count + 1, "log": [e for e in self.log if e["number"] > after]}

    # ---- what can be asked for
    def act(self, path, how):
        with self.lock:
            what, who = ACTIONS[path], how.pop("who", "did not say")
            before, no = self._asked if self.hand.busy else None, self.hand.may(what)
            code = "not_now" if no else "refused"
            no = no or self.hand.do(what, **how)
            self._note(asked=path, who=who, **{"with": how}, **({"refused": no} if no else {}))
            if no:
                raise No(409, code, no, ARM if code == "not_now" else f"{SCHEMA}?path={path}")
            if before:
                self._note(ended=before, went_wrong=f"cut short by {path}", done="")
            self._asked = path
            self.hand.tick()
            return {"begun": path, "doing": self.hand.says, "then": f"GET {ARM}?wait={LONGEST} answers when it has ended: went_wrong or done says what came of it"}


class Http(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"                       # on Windows two programs could have the same port then, and nobody would know which one answers


class Request(BaseHTTPRequestHandler):
    protocol_version, timeout = "HTTP/1.1", 60
    server_version, sys_version = "OpenMechArm", ""

    def log_message(self, *_):
        """The log is what the arm was asked for, not each request."""

    def do_GET(self):
        self._answer(self._read)

    def do_POST(self):
        self._answer(self._act)

    def _other(self):
        self._answer(lambda *_: self._wrong_method())

    do_HEAD = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = _other

    def _wrong_method(self):
        raise No(405, "wrong_method", "a path takes GET or POST, as the index says")

    def _answer(self, does):
        status, said = 200, None
        try:
            self._from_here()
            url = urlsplit(self.path)
            said = does(url.path.rstrip("/") or "/", dict(parse_qsl(url.query, keep_blank_values=True)))
        except No as no:
            status, said = no.status, no.body
            self.close_connection = True                        # a body may be left that nobody has read
        text = said if isinstance(said, str) else json.dumps(said, ensure_ascii=False)
        body = (text if text.endswith("\n") else text + "\n").encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", ("text/plain" if isinstance(said, str) else "application/json") + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _from_here(self):
        """A page from elsewhere that is open in a browser on this computer could send requests here too: the browser says where it is from."""
        host, origin = self.headers.get("Host", ""), self.headers.get("Origin")
        if urlsplit("//" + host).hostname not in ("127.0.0.1", "localhost") or origin is not None and origin != f"http://{host}":
            raise No(403, "not_from_here", "the arm answers only on its own computer, and to no web page from elsewhere")

    def _read(self, path, query):
        arm = self.server.arm
        if path in ACTIONS:
            checked(query, {}, f"{SCHEMA}?path={path}", "parameter")
            return {"usage": {"path": path, **usage(path)}, "see": ITS_GUIDE}
        if path == "/":
            checked(query, {}, INDEX, "parameter")
            return (f"OpenMechArm, a robot arm with six joints{', simulated: there is no real arm behind this' if arm.simulated else ''}.\n\n"
                    f"An AI agent: read GET {ITS_GUIDE}, your guide, first.\nEvery path: GET {INDEX}. What each takes and answers: GET {SCHEMA}, or {SCHEMA}?path=<a path> for one.\n")
        path = ITS_GUIDE if path == "/llms.txt" else path
        if path not in READS:
            raise No(404, "not_found", f"there is no {path}. GET {INDEX} lists every path")
        asks = checked(query, READS[path][1], f"{SCHEMA}?path={path}", "parameter")
        if path == ARM:
            return arm.state(**asks)
        if path == LOG:
            return arm.entries(**asks)
        if path == ITS_GUIDE:
            return GUIDE.read_text(encoding="utf-8")
        if path == INDEX:
            return {"guide": ITS_GUIDE, "schema": SCHEMA, "simulated": arm.simulated, "paths": {p: f"{(d := described(p))['method']}: {d['about']}" for p in (*READS, *ACTIONS)}}
        if "path" not in asks:
            return {p: described(p) for p in (*READS, *ACTIONS)}
        its = "/" + asks["path"].strip("/")
        if its not in READS and its not in ACTIONS:
            raise No(404, "not_found", f"there is no {its}", field="path")
        return {its: described(its)}

    def _act(self, path, query):
        if path in READS or path in ("/", "/llms.txt"):
            raise No(405, "wrong_method", f"{path} is only read: GET it")
        if path not in ACTIONS:
            raise No(404, "not_found", f"there is no {path}. GET {INDEX} lists every path")
        see = f"{SCHEMA}?path={path}"
        checked(query, {}, see, "parameter")
        try:
            size = int(self.headers.get("Content-Length", 0))
        except ValueError:
            size = MOST + 1
        if not 0 <= size <= MOST:
            raise No(413, "too_long", f"a body has {MOST} bytes at most", see)
        try:
            how = json.loads(self.rfile.read(size) or b"{}")
        except ValueError:
            how = None
        if not isinstance(how, dict):
            raise No(400, "not_json", 'the body has to be a JSON object, such as {"joint": "J1", "by": 5}', see)
        return self.server.arm.act(path, checked(how, usage(path)["takes"], see, "field"))


def simulated(port, pause=0.003):
    """The server with a simulated arm behind it, bare and at rest, that has just got its power."""
    from bus_arm import Arm
    from control_board import Board
    from tool_change import REST_DEG
    arm = Arm(start=REST_DEG)
    board = Board(arm)
    arm.power(48.0)
    return Server(board.link, lambda: arm.clock.run(0.005), True, port, pause)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("--port", type=int, default=PORT)
    server = simulated(ask.parse_args().port)
    print(f"The simulated arm is at http://{HERE}:{server.port}  (Ctrl+C ends it)", flush=True)
    try:
        server.run()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
