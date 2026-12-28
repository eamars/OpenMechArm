"""Circuits that several boards have, each drawn the same way everywhere. p = the page; x, y = where it stands."""
def stub(p, u, pins, far=2):
    for pin, net in pins:
        x, y = u[pin]; d = far if pin[0] == "R" else -far; p.w((x, y), (x + d, y)); p.name(net, x + d, y, "left" if d < 0 else "right")

def processor(p, x, y, ref, diode, serial, left, right, free=()):
    """RP2350-Zero, its middle at x, y. left, right = ((pin, net), ...)"""
    u = p.part(ref, x, y, name=(-3.4, -9, ""), value=(1.2, -9, "")); t = y - 7
    p.up("+5V", x - 25, t); a, k = p.h(diode, x - 23, t, left="2"); p.w((x - 25, t), a); p.w(k, u["L1"]); p.flag(x - 17, t); p.name("5V_MOD", x - 14, t)
    p.gnd(*u["L2"], "left"); p.w(u["L3"], (x - 8, y - 5)); p.up("+3V3", x - 8, y - 5, "left"); stub(p, u, left + right)
    p.w(u["L9"], (x - 15, y + 1)); p.part(serial, x - 15, y + 1, 90, name=(-1.9, -.5, "right"), value=(-1.9, .5, "right")); p.name("SERIAL_TX", x - 13.5, y + 1); p.nc(*[u[i] for i in free])
    p.say("USB on the bench runs the module alone: the diode\nkeeps its 5 V from the rest of the board.", x - 30, y + 12.5)

def probe(p, x, y, plug, clock, data):
    """The debug probe's plug, its middle at x, y, on two spring pins that touch the module's pads from below: a module in sockets."""
    c = p.part(plug, x, y, name=(-1.2, -3.2, ""), value=(2.6, -3.2, "")); p.nc((x, y + 3)); p.gnd(x - 3, y, "left"); p.w((x - 3, y), (x - 2, y))
    for pin, ref, net, d in (("1", clock, "SWCLK", -1), ("3", data, "SWDIO", 1)):
        a = p.part(ref, x - 13, y + 2 * d, 180, name=(-.5, -1.2, ""), value=(-.5, 1.3, ""))["1"]; p.w(a, (x - 6, a[1]), (x - 6, y + d), c[pin]); p.name(net, *a)
    p.say("Two spring pins on the board touch the module's\ndebug pads. Probe only through a USB isolator.", x - 16, y - 5.5)

def motion(p, x, y, ref, beat, caps):
    """LSM6DSV16X, its middle at x, y."""
    u = p.part(ref, x, y, name=(-3.3, -6, ""), value=(1.2, -6, "")); r = x + 6
    stub(p, {"L" + k: v for k, v in u.items()}, (("L12", "CS"), ("L13", "SCK"), ("L14", "MOSI"), ("L1", "MISO"), ("L4", "MOTION_READY")))
    a, b = p.h(beat, x - 16.5, y + 1, words="above"); p.w(b, u["9"]); p.name("BEAT_IN", x - 12.5, y + 1); p.w(a, (x - 17.5, y + 1)); p.name("BEAT", x - 17.5, y + 1, "left")
    p.w(u["5"], (r, y - 3), (r, y - 4)); p.w(u["8"], (r, y - 4), (r, y - 11)); p.up("+3V3", r, y - 11)
    for i, c in enumerate(caps): a, b = p.v(c, r + 4 + 5 * i, y - 10); p.w((r, y - 10), a); p.gnd(*b)
    p.nc(u["10"], u["11"])
    for pin in "2367": p.w(u[pin], (r, u[pin][1]))
    p.w((r, y), (r, y + 4)); p.gnd(r, y + 4)

def can(p, x, y, ref, quiet, cap3, cap5):
    """TCAN1042HV, its middle at x, y. Gives where CAN high and low come out."""
    u = p.part(ref, x, y, name=(-3.3, -4, ""), value=(1.2, -4, "")); stub(p, {"L" + k: v for k, v in u.items()}, (("L1", "CAN_TX"), ("L4", "CAN_RX")))
    a, b = p.v(quiet, x - 14, y - 5); p.up("+3V3", *a); p.w(b, (x - 14, y), u["8"]); p.w((x - 14, y), (x - 16, y)); p.name("CAN_SILENT", x - 16, y, "left"); p.say("Silent until the\nfirmware pulls it low.", x - 21, y + 2)
    p.w(u["2"], (x - 6, y + 2), (x - 6, y + 3)); p.gnd(x - 6, y + 3)
    for pin, net, at, c in (("5", "+3V3", x + 7, cap3), ("3", "+5V", x + 14, cap5)): p.w(u[pin], (at, u[pin][1]), (at, y - 10)); p.up(net, at, y - 10); a, b = p.v(c, at + 3, y - 9); p.w((at, y - 9), a); p.gnd(*b)
    return u["7"], u["6"]

def supply(p, y, u, into, ron, boost, coil, ramp, out):
    """LM5164 to 5 V over the whole width of an A3 page; y = its input's line, which begins at x = 27. into, out = ((capacitor, x), ...); ramp = its resistor, the two capacitors, and the two of the divider."""
    n, u = u, p.part(u, 68, y + 3, name=(-3.3, -5, ""), value=(1, -5, "")); p.w((27, y), u["2"]); p.flag(27, y); p.name("VSUP", 54, y)
    for r, x in into: p.w((x, y), (x, y + 1)); a, b = p.v(r, x, y + 1); p.gnd(*b)
    p.w(u["3"], (61, y + 2), (61, y)); a, b = p.v(ron, 57, y + 6); p.w(u["4"], (57, y + 5), a); p.gnd(*b); p.name("RON", 58.5, y + 5); p.w(u["1"], (67, y + 9), (69, y + 9), u["9"]); p.gnd(68, y + 9); p.nc(u["6"])
    a, b = p.h(boost, 80, y - 4); p.w(u["7"], (77, y), (77, y - 4), a); p.name("BST", 74, y); p.w(b, (86, y - 4), (86, y + 2))
    a, b = p.h(coil, 95, y + 2); p.w(u["8"], a); p.name("SW", 78, y + 2); p.w(b, (146, y + 2), (146, y + 1)); p.flag(141, y + 2); p.up("+5V", 146, y + 1)
    r, c1, c2, top, low = ramp; a, b = p.h(r, 93, y + 6); p.w((90, y + 2), (90, y + 6), a); c, d = p.h(c1, 104, y + 6, left="2"); p.w(b, c); p.name("RAMP", 97, y + 6); p.w(d, (110, y + 6), (110, y + 2))
    a, b = p.v(c2, 100, y + 7); p.w((100, y + 6), a); p.w(u["5"], (77, y + 4), (77, y + 12), (118, y + 12)); p.w(b, (100, y + 12)); p.name("FB", 78, y + 12)
    a, b = p.v(top, 118, y + 5); p.w((118, y + 2), a); p.w(b, (118, y + 12)); a, b = p.v(low, 118, y + 13); p.w((118, y + 12), a); p.gnd(*b)
    for c, x in out: p.w((x, y + 2), (x, y + 3)); a, b = p.v(c, x, y + 3); p.gnd(*b)
    p.say(f"{r}, {c1} and {c2} give the converter the ripple it looks for at FB,\nas the capacitors behind the coil leave hardly any.", 78, y + 15)

def finish(old, to, pages, inner=None):
    import json
    for page, file in pages:
        odd = page.odd(); page.save(to / file); print(f"page {page.number}: {len(page.put_)} parts; hard to read: {len(odd)}"); print("".join(f"   {o}\n" for o in odd), end="")
    put = [r for page, _ in pages for r in page.put_]; print("not drawn:", sorted(set(old.parts) - set(put)) or "none", "| twice:", [r for r in put if put.count(r) > 1] or "none")
    f = next(to.glob("*.kicad_pro")); raw = f.read_bytes(); j = json.loads(raw); j.setdefault("schematic", {})["bus_aliases"] = inner or {}; new = (json.dumps(j, indent=2, ensure_ascii=False) + "\n").encode()
    f.write_bytes(new.replace(b"\n", b"\r\n") if b"\r\n" in raw else new)
