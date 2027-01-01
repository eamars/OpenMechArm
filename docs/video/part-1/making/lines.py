"""The script's own lines, with how each is said as the voice wants it. The script is the one source: a line that is changed there gets a new voice by itself.
python lines.py          names the lines that have no voice yet and writes them down for voice/record.py"""
import hashlib, json, re, sys
from where import SCRIPT, VOICES, WORK, ZH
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
# The Mandarin opening. Claude stays calm and DeepSeek laughs, as their viewers know them (owner, 2027-01-01); Electronics praises first, and then has to say it. Too much surprise lifts the owner's voice by half an octave, so he has little.
SEAT = {"总协调": "master", "机械": "mechanical", "工艺": "making", "软件": "software", "硬件": "electronics", "负责人": "owner"}
ACTED_ZH = [(.25, 0, 0, 0, 0, 0, .2, .1), (.45, 0, 0, 0, 0, 0, .1, .15), (0, .2, 0, .35, 0, 0, .25, 0), (0, 0, 0, .05, 0, 0, .5, 0), (0, .25, 0, .1, 0, 0, .25, 0), (0, 0, 0, 0, .15, .05, 0, .35), (.2, 0, 0, 0, 0, 0, .1, .3), (.25, 0, 0, 0, 0, 0, .1, .3), (.6, 0, 0, 0, 0, 0, .2, 0), (0, 0, .1, .2, 0, .1, 0, .2), (.2, 0, 0, 0, 0, 0, .25, .2), (0, .4, .15, 0, .05, 0, .15, 0), (.4, 0, 0, 0, 0, 0, .05, .25)]
# A line of several short sentences, each said in a breath of its own, and how long is waited after it. Said in one go the voice ran "接着转" into "十五" and paused where nothing was to wait for (owner: the phrasing sounds odd).
BREATHS = {"那我接着转。十五……十九……哎，吃上劲了。七点五牛米。行，这回是真锁紧了。": [("那我接着转。", .35, (.1, 0, 0, 0, 0, 0, 0, .45)), ("十五……", .5, (0, 0, 0, 0, 0, 0, 0, .5)), ("十九……", .4, (0, 0, 0, 0, 0, 0, .05, .45)),
    ("哎，吃上劲了。", .35, (.2, 0, 0, 0, 0, 0, .25, .15)), ("七点五牛米。", .4, (.1, 0, 0, 0, 0, 0, 0, .45)), ("行，这回是真锁紧了。", 0, (.3, 0, 0, 0, 0, 0, 0, .3))],
  "等会儿。那刚才，到底是什么到位了？": [("等会儿。", .4, (.2, 0, 0, 0, 0, 0, .15, .3)), ("那刚才，到底是什么到位了？", 0, (.25, 0, 0, 0, 0, 0, .1, .3))],
  "这才转了八度！得转到十九度，锁圈才开始往里收！": [("这才转了八度！", .2, (0, .25, 0, .1, 0, 0, .25, 0)), ("得转到十九度，锁圈才开始往里收！", 0, (0, .25, 0, .1, 0, 0, .25, 0))]}
SCENES = (1,) if ZH else range(1, 12)          # the Mandarin version has its first scene so far
def scene_zh(n):
    sc = re.split(r"^## (?=\d)", SCRIPT.read_text(encoding="utf-8"), flags=re.M)[n]; out = []
    for who, how, text in re.findall(rf"^\*\*({'|'.join(SEAT)})\*\*（([^）]+)）：(.+)$", sc, re.M): out += [dict(who=SEAT[who], how=how, text=t) for t in re.split(r"(?=……是电)", text) if t]
    for l, e in zip(out, ACTED_ZH, strict=True): l["emo"] = list(e); l["key"] = key(l); l["breaths"] = [dict(who=l["who"], how=l["how"], text=t, rest=r, emo=list(v)) for t, r, v in BREATHS.get(l["text"], [])]; [b.update(key=key(b)) for b in l["breaths"]]
    return out
def say(text):
    """How a line is given to the voice: names as they are spoken, and the characters with two readings held to one, by the script's list."""
    if ZH: return text.replace("得转", "<得|DEI3>转").replace("转", "<转|ZHUAN4>")
    return text.replace("OpenMechArm", "Open Meck Arm").replace("OpenTrickler", "Open Trickler").replace("DFMEA", "D F M E A").replace("RPN", "R P N")
def scene(n):
    if ZH: return scene_zh(n)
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
def every(): return [b for n in SCENES for l in scene(n) for b in l.get("breaths") or [l]]          # what is recorded
if __name__ == "__main__":
    K = kept(); want = [l for l in every() if l["key"] not in K]; (WORK / "voice/want.json").write_text(json.dumps([dict(l, say=say(l["text"])) for l in want])); [print(l["who"] + ":", l["text"]) for l in want]; print(len(want), "lines without a voice")
