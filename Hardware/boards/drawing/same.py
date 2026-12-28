"""Is the circuit the same? Every part with all it carries, and every net by its name and its pins, from KiCad's own net lists."""
from sch import kids, parse


def read(file):
    t = parse(file.read_text(encoding="utf-8")); one = lambda k, n: str(kids(k, n)[0][1]) if kids(k, n) and len(kids(k, n)[0]) > 1 else ""
    fields = lambda c: tuple(sorted((str(q[1][1]), str(q[2]) if len(q) > 2 else "") for g in kids(c, "fields") for q in kids(g, "field")))
    marks = lambda c: tuple(sorted(str(q[1][1]) for q in kids(c, "property") if str(q[1][1]) not in ("Sheetname", "Sheetfile")))         # "not fitted", "not in the parts list"
    parts = {one(c, "ref"): (one(c, "value"), one(c, "footprint"), one(c, "tstamps"), fields(c), str(kids(c, "libsource")[0][1:3]), marks(c)) for c in kids(kids(t, "components")[0], "comp")}
    return parts, {one(n, "name"): frozenset((one(q, "ref"), one(q, "pin")) for q in kids(n, "node")) for n in kids(kids(t, "nets")[0], "net")}


def differs(before, after):
    """What is not the same, in words; nothing when all is."""
    (a, n), (b, m) = read(before), read(after)
    return [f"part {r}: {[(x, y) for x, y in zip(a.get(r, ()), b.get(r, ())) if x != y] or 'only in one'}" for r in sorted(set(a) | set(b)) if a.get(r) != b.get(r)] + \
           [f"net {r}: before {sorted(n.get(r, []))}, after {sorted(m.get(r, []))}" for r in sorted(set(n) | set(m)) if n.get(r) != m.get(r)]
