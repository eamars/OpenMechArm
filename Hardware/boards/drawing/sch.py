"""KiCad's files as lists: parse() reads one, dump() writes it, kids() are the entries with a name."""
import re

def parse(text):
    tok = re.compile(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)')
    stack, cur = [], []
    for m in tok.finditer(text):
        if m.group(2) == "(": stack.append(cur); cur = []
        elif m.group(2) == ")": done = cur; cur = stack.pop(); cur.append(done)
        elif m.group(3) is not None: cur.append(m.group(3))
        else: cur.append(Q(m.group(1)))
    return cur[0]
class Q(str): pass
def dump(x, ind=0):
    if isinstance(x, list):
        if all(not isinstance(i, list) for i in x): return "(" + " ".join(dump(i) for i in x) + ")"
        return "(" + " ".join(dump(i) for i in x if not isinstance(i, list)) + "".join("\n" + "\t" * (ind + 1) + dump(i, ind + 1) for i in x if isinstance(i, list)) + "\n" + "\t" * ind + ")"
    return '"' + x + '"' if isinstance(x, Q) else str(x)
def kids(x, name): return [i for i in x if isinstance(i, list) and i and i[0] == name]
