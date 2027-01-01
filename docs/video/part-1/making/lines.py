"""The script's own lines, with how each is said as the voice wants it. The script is the one source: a line that is changed there gets a new voice by itself.
python lines.py          names the lines that have no voice yet and writes them down for voice/record.py"""
import hashlib, json, re, sys
from where import SCRIPT, VOICES, WORK
KEPT = VOICES / "voices.json"                 # one take a line, and when each of its words is said
WHO = "Master|Mechanical|Making|Software|Electronics|Owner"
# happy, angry, sad, afraid, disgusted, melancholic, surprised, calm
HOW = [("beaming|delighted|with pleasure|comes? alive|enjoying", (.5, 0, 0, 0, 0, 0, .15, 0)), ("proud|eager|cheerful|brightening|pleased|warm|bright|fond", (.45, 0, 0, 0, 0, 0, .1, .05)), ("amused|small smile|playing along|laugh", (.4, 0, 0, 0, 0, 0, .05, .1)),
       ("alarmed|horrified|sharp|cannot believe", (0, .25, 0, .3, 0, 0, .45, 0)), ("surprised|baffled|puzzled|late|seeing it", (.05, 0, 0, 0, 0, 0, .5, 0)), ("curious|interested|wanting to know|a new thought|an idea|raised eyebrow|innocently|testing|guessing|leaning|bending over|trying it out|real question", (.15, 0, 0, 0, 0, 0, .35, .1)),
       ("worried|careful|not trusting", (0, 0, .05, .35, 0, 0, .25, 0)), ("embarrassed|small voice|rueful|owning up|admitting|deflating|looking away|long breath|hurt|unhappy|shrugging", (0, 0, .3, .05, 0, .3, .1, 0)), ("defensive|offended", (0, .4, 0, 0, .15, 0, .15, 0)),
       ("dry|flat|serious|grim|wicked", (.08, 0, 0, 0, .12, .05, 0, .3)), ("thoughtful|thinking|learning|counting|tired|sober|adding|silence|remembering|working it out", (0, 0, .1, 0, 0, .25, .1, .2)), ("brisk|quick|at once|practical|firm", (.25, .1, 0, 0, 0, 0, .15, 0))]
CALM = (.2, 0, 0, 0, 0, 0, .05, .3)
def emo(how):
    hit = [v for k, v in HOW if re.search(k, how)]; return [round(sum(x) / len(hit), 3) for x in zip(*hit)] if hit else list(CALM)
def key(l): return hashlib.sha1(json.dumps([l["who"], l["text"], l["emo"]]).encode()).hexdigest()[:12]
# The opening is acted: how each of its lines is felt was set by ear and not by the words in its brackets. Mechanical says its two lines there in one breath.
ACTED = [(.35, 0, 0, 0, 0, 0, .25, 0), (.5, 0, 0, 0, 0, 0, .1, 0), (0, .2, 0, .35, 0, 0, .25, 0), (0, .1, 0, 0, 0, 0, .55, 0), (0, .3, 0, 0, 0, 0, .25, 0), (.35, 0, 0, 0, 0, 0, .2, .1), (.15, 0, 0, 0, 0, 0, .45, 0), (0, .25, 0, 0, .2, 0, 0, .1), (.1, 0, 0, 0, 0, 0, .65, 0), (0, .5, 0, 0, .15, 0, .1, 0), (.45, 0, 0, 0, 0, 0, 0, .2)]
def scene(n):
    s = SCRIPT.read_text(encoding="utf-8"); sc = re.split(r"^## (?=\d)", s, flags=re.M)[n]; out = []
    for who, how, text in re.findall(rf"^\*\*({WHO})\*\* \(([^)]+)\): (.+)$", sc, re.M): l = dict(who=who.lower(), how=how, text=text, emo=emo(how)); out.append(l)
    if n == 1: out[4]["text"] += " " + out.pop(5)["text"]; [l.update(emo=list(e)) for l, e in zip(out, ACTED, strict=True)]
    for l in out: l["key"] = key(l)
    return out
def kept(): return json.loads(KEPT.read_text(encoding="utf-8")) if KEPT.exists() else {}
def take(l):
    v = kept().get(l["key"])
    if not v: raise SystemExit(f"no voice yet for {l['who']}: {l['text']}\npython lines.py, then voice/record.py and voice/judge.py")
    return dict(v, file=str(VOICES / f"{l['key']}.flac"))
def every(): return [l for n in range(1, 12) for l in scene(n)]
if __name__ == "__main__":
    K = kept(); want = [l for l in every() if l["key"] not in K]; (WORK / "voice/want.json").write_text(json.dumps(want)); [print(l["who"] + ":", l["text"]) for l in want]; print(len(want), "lines without a voice")
