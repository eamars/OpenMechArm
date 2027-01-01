"""Pictures that one scene takes from another: each drawn by the scene it comes from, without the speech boxes, at a moment named in that scene's own times. So none of them can be older than its scene.
python borrowed.py s03 s10 ..."""
import importlib, sys
import kit as K
from where import SHOTS
TAKEN = {"s03": {"scene-03-first": "0", "cutter-hits": 'T["hit"]'}, "s04": {"card-1": 'L[3]["start"] + .8'}, "s05": {"card-2": 'T["b2"] + .8'}, "s07": {"card-3": 'T["in2"] + .1', "card-4": 'L[8]["start"] + .75'}, "s09": {"card-5": 'L[7]["end"]'},
         "s10": {"card-6": 'T["run"] + .4', "lock-old": 'T["new"] - .2', "lock-new": 'T["new"] + 1', "lock-pad": 'T["out"] + 1.5'}}         # the cards are scene 11's seven slips, the locks stand beside its DFMEA
def draw(name):
    m = importlib.import_module(name); sc, L = m.Scene(), K.told_of(name)[1]; known = dict(T=m.times(L), L=L); K.people = lambda *a, **k: None
    for n, t in TAKEN[name].items():
        if n == "cutter-hits": type(sc).words = lambda *a, **k: None
        if n.startswith("lock"): K.note = K.slip = K.ring = K.label = type(sc).risk = lambda *a, **k: None          # of the locks nothing but the parts
        sc.frame(float(eval(t, known)), L).convert("RGB").save(SHOTS / f"{n}.png")
if __name__ == "__main__": [draw(n) for n in sys.argv[1:] or TAKEN]
