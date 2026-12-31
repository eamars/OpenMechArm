"""The arm over HTTP, for a person's program or an agent that helps a person: see how it stands, set it up, switch it on, turn one joint slowly, have it take a tool and put it back, lead it out of a holder, stop it.

Run:  python Software/serve.py [--open] [--port 8765]        with the simulated arm. --open: and the page in the browser. Ctrl+C ends it
      python Software/serve.py --arm [--port 8765]           with the real one, on the arm's computer. How a person gets there: README.md, beside this file

A person finds a page there (page.html), drawn by picture.py. A program or an agent finds everything else: the guide (guide.md), the index of all paths, and the schema, made from the tables that
by_hand.py runs on. A GET changes nothing. A POST does one thing or refuses it with the reason. Nothing that is sent is dropped without a word.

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
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

if sys.platform.startswith("linux") and not os.environ.get("DISPLAY"):
    os.environ.setdefault("MUJOCO_GL", "egl")                   # the arm's pictures without a screen: MuJoCo reads this as it is loaded

import by_hand  # noqa: E402
import new_program  # noqa: E402
from link import own_mark  # noqa: E402
from steps import Stuck  # noqa: E402

GUIDE, PAGE = Path(__file__).with_name("guide.md"), Path(__file__).with_name("page.html")
PORT, HERE = 8765, "127.0.0.1"
V1 = "/api/v1"
ARM, LOG, INDEX, SCHEMA, ITS_GUIDE = f"{V1}/arm", f"{V1}/log", V1, f"{V1}/schema", f"{V1}/guide"
PICTURE, SIMULATED = f"{V1}/arm/picture", f"{V1}/simulated-arm"
BY_USB = {f"{V1}/programs/{name}": name for name in new_program.BY_USB}
LONGEST, MOST = 30, 4096                # s a read may wait; bytes of a body
KEPT = 200                              # entries of the log
ACTIONS = {f"{ARM}/{what.replace(' ', '-')}": what for what in by_hand.WHAT}
WHO = {"type": "string", "about": "who asks, for the log"}
ENTRY = {"number": "counted from 1 since this program began", "at": "this computer's time", "who": "who asked", "asked": "the path that was asked for", "with": "what was sent with it",
         "refused": "why it was not begun", "says": "the entry in a sentence, where it is worth one", "ended": "the path whose action has ended", "went_wrong": "why it went no further. Empty: it is done", "done": "what came of it", "arm": "the arm came to this state",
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
    PICTURE: ("the arm drawn as it says that it stands, a JPEG; J2 where gravity puts it as long as its zero is in doubt. With joint and by: in blue where it would stand after that step", {
        "view": {"type": "string", "choices": ["side", "above"], "about": "from its side, wherever its base is turned to, or from above, with the bench. Without it, from its side"},
        "joint": {"type": "string", "choices": by_hand.NAMES, "about": "which one would turn"},
        "by": {"type": "number", "unit": "degrees", "min": -180, "max": 180, "about": "how far, + or -"}}, None),
    **{path: (f"the control board's own new program, {name}, as a file to save: it goes in by USB, as Firmware/README.md says", {}, None) for path, name in BY_USB.items()},
    SIMULATED: ("only where the arm is a simulated one: the situations it can be put into, to try things. POST {\"situation\": ...} puts it there", {},
                {"now": "the one it was put into last", "being_made": "the one it is being put into. Empty: none", "situations": "each by name, with what it is"}),
}
CHOOSES = {"situation": {"type": "string", "needed": True, "about": "which one"}}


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
    example = {"set up": {}, "move": {"joint": "J1", "by": 5}, "switch on weak": {"tool_is_off": True}, "ask for pin": {"joint": "J4"}, "take zero": {"joint": "J2", "pin_is_in": True}, "open brake": {"joint": "J2", "somebody_holds_the_arm": True}, "zeros are ours": {"nobody_set_them": True}, "take tool": {"tool": "hotend"}, "lock switch set": {"by_its_gauge": True}}.get(ACTIONS[path], {})
    return {"method": "POST", "about": its.about, "takes": {**its.takes, "who": WHO}, "example": {**example, "who": "your name"}}


def described(path):
    if path in ACTIONS:
        return usage(path)
    about, query, reply = READS[path]
    return {"method": "GET", "about": about, **({"query": query} if query else {}), **({"reply": reply} if reply else {})}


class Server:
    """turn() lets time go on for the arm and its link, by a few milliseconds each time; run() calls it for ever. pause = s between two. refuses(what, how) = why the world the arm is in
    does not let that happen, or "": a simulated zero pin that does not go in. tools = those on the bench; programs = those for our boards that lie on this computer (new_program.here()). With `situations` the arm is a simulated one that can be put into each of them."""

    def __init__(self, link, turn, simulated, port=PORT, pause=0.003, refuses=lambda what, how: "", tools=None, programs=None, plate=None):
        self.simulated, self.pause = simulated, pause
        self.lock, self.log, self.count, self.ends = threading.RLock(), [], 0, False
        self.situations, self.situation, self._wanted, self._painter = {}, "", None, None
        self.takes(link, turn, refuses, tools, programs, plate)
        self.http = Http((HERE, port), Request)
        self.http.arm, self.port = self, self.http.server_address[1]

    def takes(self, link, turn, refuses=lambda what, how: "", tools=None, programs=None, plate=None):
        self.hand, self.turn, self.refuses, self._asked, self._was, self._look_at = by_hand.ByHand(link, tools, programs, plate), turn, refuses, None, link.state, ""

    def run(self):
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        try:
            while not self.ends:
                if self._wanted:                                # takes up to half a minute, in which whoever asks is told so
                    made = self.situations[self._wanted][1]()
                    with self.lock:
                        self.takes(*made)
                        self.log, self.situation, self._wanted = [], self._wanted, None
                        self._note(says=f"The simulated arm was put here: {self.situations[self.situation][0]}")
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
            self._note(ended=self._asked, went_wrong=self.hand.failed, done="" if self.hand.failed else self.hand.came, says=self.hand.failed or self.hand.came)
            self._asked = None
        if self.hand.link.look_at != self._look_at and not self.hand.busy:
            self._look_at = self.hand.link.look_at
            if self._look_at and self._look_at[1:] not in self.hand.failed:     # what went wrong may have said it already
                self._note(says=self._look_at)
        state = self.hand.link.state
        if state != self._was and not (state == "ready" and self.hand.busy):       # gravity has not been asked yet: a word on the shoulder's zero would be too early
            self._was = state
            link = self.hand.link
            self._note(arm=state, why=link.why, **({"says": f"The arm has stopped: {link.why}"} if state in ("stopped", "gone") and not link.asked_to_stop and not link.brake_is_shut else {}))

    # ---- what can be read
    def _there(self):
        if self._wanted:
            raise No(503, "not_there", f"the simulated arm is being put into another situation, {self._wanted}. That takes up to half a minute", SIMULATED)

    def simulation(self):
        return {"now": self.situation, "being_made": self._wanted or "", "situations": {name: about for name, (about, _) in self.situations.items()}}

    def picture(self, view="side", joint=None, by=0.0):
        self._there()
        with self.lock:
            try:
                pose = self.hand.pose(joint, by)
            except Stuck as why:
                raise No(409, "not_now", str(why), ARM) from None
            if self._painter is None:
                import picture
                self._painter = picture.Painter()
        return self._painter.draws(view, **pose)

    def state(self, wait=0.0):
        self._there()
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
    def put(self, situation, who="did not say"):
        if situation not in self.situations:
            raise No(400, "unknown_choice", f'there is no situation "{situation}"', SIMULATED, field="situation", choices=list(self.situations))
        self._wanted = situation
        return {"begun": SIMULATED, "then": f"GET {SIMULATED} says when it is there: being_made is empty then"}

    def act(self, path, how):
        self._there()
        with self.lock:
            what, who = ACTIONS[path], how.pop("who", "did not say")
            heard = self.hand.goes_on(what, **how)
            if heard:
                return {"begun": path, "doing": self.hand.doing, "then": heard}
            before, no = self._asked if self.hand.busy else None, self.hand.may(what)
            code = "not_now" if no else "refused"
            no = no or self.refuses(what, how) or self.hand.do(what, **how)
            says = f"Refused: {no}" if no else f"Stop, asked for by {who}" if what == "stop" else ""
            self._note(asked=path, who=who, **{"with": how}, **({"refused": no} if no else {}), **({"says": says} if says else {}))
            if no:
                raise No(409, code, no, ARM if code == "not_now" else f"{SCHEMA}?path={path}")
            if before:
                self._note(ended=before, went_wrong=f"cut short by {path}", done="")
            self._asked = path
            self.hand.tick()
            return {"begun": path, "doing": self.hand.doing, "then": f"GET {ARM}?wait={LONGEST} answers when it has ended: went_wrong or done says what came of it"}


class Http(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"                       # on Windows two programs could have the same port then, and nobody would know which one answers

    def handle_error(self, request, client_address):
        if not isinstance(sys.exception(), ConnectionError):    # a browser that has gone, or has closed what it no longer needs
            super().handle_error(request, client_address)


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
        status, said, self.unread = 200, None, True
        try:
            self._from_here()
            url = urlsplit(self.path)
            said = does(url.path.rstrip("/") or "/", dict(parse_qsl(url.query, keep_blank_values=True)))
        except No as no:
            status, said = no.status, no.body
            self.close_connection = True
            if self.unread and self.headers.get("Content-Length", "").isdigit():
                self.rfile.read(min(int(self.headers["Content-Length"]), MOST))         # a line that is closed with something unread on it takes the answer with it
        kind, body = "application/octet-stream" if urlsplit(self.path).path in BY_USB else "image/jpeg", said
        if not isinstance(said, bytes):
            text = said if isinstance(said, str) else json.dumps(said, ensure_ascii=False)
            kind = ("application/json" if not isinstance(said, str) else "text/html" if text.startswith("<!doctype html>") else "text/plain") + "; charset=utf-8"
            body = (text if text.endswith("\n") else text + "\n").encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if kind == "application/octet-stream":
            self.send_header("Content-Disposition", f'attachment; filename="{BY_USB[urlsplit(self.path).path]}"')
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
        if path == "/" and "text/html" in self.headers.get("Accept", ""):
            return PAGE.read_text(encoding="utf-8")             # a browser says that it wants that; anybody else gets the way in, in words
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
        if path == PICTURE:
            return arm.picture(**asks)
        if path in BY_USB:
            file = new_program.HERE / BY_USB[path]
            if not file.exists():
                raise No(404, "not_built", f"{file.name} does not lie on this computer yet: python Firmware/build.py chip makes it, and Software/README.md says how it gets here")
            return file.read_bytes()
        if path == SIMULATED:
            if not arm.situations:
                raise No(404, "not_simulated", "this arm cannot be put anywhere but by moving it")
            return arm.simulation()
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
        chooses = path == SIMULATED and self.server.arm.situations
        if path in READS and not chooses or path in ("/", "/llms.txt"):
            raise No(405, "wrong_method", f"{path} is only read: GET it")
        if path not in ACTIONS and not chooses:
            raise No(404, "not_found", f"there is no {path}. GET {INDEX} lists every path")
        see = SIMULATED if chooses else f"{SCHEMA}?path={path}"
        checked(query, {}, see, "parameter")
        try:
            size = int(self.headers.get("Content-Length", 0))
        except ValueError:
            size = MOST + 1
        if not 0 <= size <= MOST:
            raise No(413, "too_long", f"a body has {MOST} bytes at most", see)
        try:
            self.unread = False
            how = json.loads(self.rfile.read(size) or b"{}")
        except ValueError:
            how = None
        if not isinstance(how, dict):
            raise No(400, "not_json", 'the body has to be a JSON object, such as {"joint": "J1", "by": 5}', see)
        if chooses:
            return self.server.arm.put(**checked(how, {**CHOOSES, "who": WHO}, see, "field"))
        return self.server.arm.act(path, checked(how, usage(path)["takes"], see, "field"))


def simulated(port, pause=0.0005, paced=False, situations=None):
    """The server with a simulated arm behind it, at rest, that has just got its power. It can be put into other situations. paced: its seconds are no shorter than ours. situations: others than sim/situations.py has;
    it begins with the first."""
    from situations import SITUATIONS, to_the_pin
    situations = situations or SITUATIONS
    first = next(iter(situations))

    def made(name):
        there = situations[name].makes()
        arm, board = there.arm, there.board
        began = [time.monotonic() - arm.clock.now]

        def turn():
            ahead = arm.clock.now + began[0] - time.monotonic()
            if ahead < -0.1:
                began[0] -= ahead                               # it cannot keep up, and does not have to catch up either
            if not paced or ahead <= 0:
                arm.clock.run(0.005)

        def refuses(what, how):
            if what == "lock switch set" and how.get("by_its_gauge"):
                there.sets_switch()                             # whoever says so has done it
            if what != "take zero" or not how.get("pin_is_in"):
                return ""
            rest = to_the_pin(arm, how["joint"])
            return rest and f"the simulated pin does not go in yet: {how['joint']} really has {abs(rest):.{0 if abs(rest) > 5 else 1 if abs(rest) > 0.5 else 2}f}° to go, {server.hand.way(how['joint'], rest)}"
        return board.link, turn, refuses, there.names, getattr(there, "programs", None), there.plate
    link, turn, refuses, tools, _, plate = made(first)
    server = Server(link, turn, True, port, pause, refuses, tools, plate=plate)
    server.situations, server.situation = {name: (its.about, lambda name=name: made(name)) for name, its in situations.items()}, first
    return server


def real(port, wires, kept, pause=0.001, clock=time.monotonic):
    """The server with a real control board at the other end of two wires: wires.py. kept = the folder in which this computer remembers what it has read of the arm.
    Its bench is the one for a print: no program drives the gripper's motor yet."""
    from known_joints import KnownJoints
    from link import Link
    from lock_switch import LockSwitch
    from first_zeros import FirstZeros
    from magnet_marks import MagnetMarks
    from measured import Measured
    from plate import Plate
    from tool_change import PRINTING
    leader, watch = wires
    link = Link(leader.send, watch.send)
    kept.mkdir(parents=True, exist_ok=True)
    link.switch, link.known, link.marks = LockSwitch(kept / "lock-switch.json"), KnownJoints(kept / "joints.json"), MagnetMarks(kept / "marks.json")
    link.first_zeros, link.measured = FirstZeros(kept / "first-zeros.json"), Measured(kept / "measured.json")

    def turn():
        link.heard(leader.heard())
        link.heard_watch(watch.heard())
        link.leader.wire, link.watch.wire = leader.trouble, watch.trouble
        link.tick(clock())
    return Server(link, turn, False, port, pause, tools=PRINTING, programs=new_program.here(own_mark()), plate=Plate(kept / "plate.json"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("--port", type=int, default=PORT)
    ask.add_argument("--open", action="store_true", help="opens the page in the browser")
    ask.add_argument("--arm", action="store_true", help="the real arm, and not the simulated one")
    how = ask.parse_args()
    address = f"http://{HERE}:{how.port}"
    try:
        if how.arm:
            from wires import to_the_board
            try:
                wires = to_the_board(baud=by_hand.planner.TEXT["link"]["baud"])
            except OSError as why:
                raise SystemExit(f"{why}: leave out --arm") from None
            server = real(how.port, wires, Path.home() / ".local" / "state" / "openmecharm")
        else:
            server = simulated(how.port, paced=True)
    except OSError:
        raise SystemExit(f"Another program answers at {address} already, perhaps this one, started before. End it there with Ctrl+C, or choose another place: --port {how.port + 1}") from None
    print(f"The {'real' if how.arm else 'simulated'} arm is at {address}  (Ctrl+C ends it)", flush=True)
    if how.open:
        threading.Timer(1.0, webbrowser.open, [address]).start()
    try:
        server.run()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
