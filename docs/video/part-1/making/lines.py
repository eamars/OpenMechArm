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
ACTED_ZH = [(.25, 0, 0, 0, 0, 0, .2, .1), (.45, 0, 0, 0, 0, 0, .1, .15), (0, .2, 0, .35, 0, 0, .25, 0), (0, 0, 0, .05, 0, 0, .5, 0), (0, .25, 0, .1, 0, 0, .25, 0), (0, 0, 0, 0, .15, .05, 0, .35), [(.1, 0, 0, 0, 0, 0, 0, .45), (0, 0, 0, 0, 0, 0, 0, .5), (0, 0, 0, 0, 0, 0, .05, .45), (.2, 0, 0, 0, 0, 0, .2, .2), (.3, 0, 0, 0, 0, 0, 0, .3)], [(.2, 0, 0, 0, 0, 0, .15, .3), (.25, 0, 0, 0, 0, 0, .1, .3)], (.6, 0, 0, 0, 0, 0, .2, 0), (0, 0, .1, .2, 0, .1, 0, .2), (.2, 0, 0, 0, 0, 0, .25, .2), (0, .4, .15, 0, .05, 0, .15, 0), (.4, 0, 0, 0, 0, 0, .05, .25)]
# The other Mandarin scenes: what the brackets say of a line. The owner's voice gets little surprise, for the same reason.
HOW_ZH = [("自豪|得意|高兴|来劲|乐在其中|积极|精神了|活过来|热心|有把握", (.45, 0, 0, 0, 0, 0, .1, .05)), ("乐呵呵|笑|乐了|看热闹|幸灾乐祸|有点坏|痛快|大方|舒坦", (.4, 0, 0, 0, 0, 0, .05, .15)), ("急|吓一跳|敏感|先抢话", (0, .25, 0, .2, 0, 0, .3, 0)), ("懵|不敢信|愣|纳闷", (.05, 0, 0, .05, 0, 0, .4, .1)),
          ("好奇|感兴趣|试探|追问|凑近|挑了挑眉|念头|想到|想起来|猜|学着用|琢磨|点子上|期待|还没完|往前想", (.2, 0, 0, 0, 0, 0, .25, .2)), ("担心|不放心|小心", (0, 0, .05, .3, 0, 0, .2, .1)), ("不好意思|老实交代|小声|蔫|泄气|自嘲|认|坦白|苦笑|躲开|受伤|越说越慢|累|若有所思", (.05, 0, .25, .05, 0, .2, .05, .1)),
          ("不服气", (0, .35, 0, 0, .1, 0, .1, .1)), ("平|严肃|干巴巴|直说|务实|慢慢地|稳|不慌不忙|一条一条|一笔一笔|实话|懒洋洋|当没听见|郑重", (.05, 0, 0, 0, .05, 0, 0, .45)), ("温和|和气|宽厚|随和|耐心|讲道理|客气|松|踏实|简单|深情|真心|对观众|长记性|理所当然|不意外|不奇怪", (.25, 0, 0, 0, 0, 0, 0, .35)), ("干脆|利落|快|马上|拿起笔", (.25, .1, 0, 0, 0, 0, .1, .1))]
def emo_zh(how, who):
    hit = [v for k, v in HOW_ZH if re.search(k, how)] or [(.2, 0, 0, 0, 0, 0, .05, .3)]; e = [round(sum(x) / len(hit), 3) for x in zip(*hit)]; e[6] = round(e[6] * (.4 if who == "owner" else 1), 3); return e
def breaths(text, hurry):
    """What the voice is given of a line, breath by breath, and how long is waited after each. The marks are for the eye (owner, 2027-01-01): a comma is passed over, as people do, who say one thought in one go, unless the script marks a breath there with "／". That is the first scene. From the second on a turn is written as it is said, in whole sentences with few commas, and the voice gets all of it in one take; only "／／" and "……" part it, and "／", here "‖", is where the thought turns: the voice is told nothing, and the little pause it mostly makes there by itself is kept. "……", which only Software has, is never read, it is a little break; "／／" waits for what the picture does."""
    out, marked = [], re.search("(?<!／)／(?!／)", text)
    for p in re.findall(r"[^／…]+(?:／+|…+|$)", text):
        t = p.rstrip("／…"); more = p[-1] != t[-1]
        if t[-1] in "。！？": out.append([t, (.5 if p.endswith("／／") else .08 if hurry else .15) * more])          # a sentence of its own
        elif p[-1] == "…": out.append([t + "，", .2])                                # the voice stays up, as it goes on
        else: out.append([t.rstrip("，：") + "，", 0])
    for k in range(len(out) - 2, -1, -1):                                            # a breath inside a sentence, and a word of one syllable, are said together with what follows
        if out[k][1] == 0 or len(out[k][0]) < 3: out[k:k + 2] = [[out[k][0] + "／" + out[k + 1][0], out[k + 1][1]]]
    return [((re.sub("，(?!／|$)", "", t) if marked else t).replace("／", ""), r) for t, r in out]
SCENES = range(1, 12)
def scene_zh(n):
    sc = re.split(r"^## (?=\d)", SCRIPT.read_text(encoding="utf-8"), flags=re.M)[n]; out = []
    for who, how, text in re.findall(rf"^\*\*({'|'.join(SEAT)})\*\*（([^）]+)）：(.+)$", sc, re.M): out += [dict(who=SEAT[who], how=how, text=t) for t in re.split(r"(?<=！)(?=是电)", text) if t]
    first = {} if n == 1 else {b["text"]: tuple(b["emo"]) for l in scene_zh(1) for b in l.get("breaths") or [l]}          # a line of the opening that comes again is its own take
    for l, e in zip(out, ACTED_ZH if n == 1 else [first.get(l["text"]) or emo_zh(l["how"], l["who"]) for l in out], strict=True):
        turns = re.sub("(?<!／)／(?!／)", "‖", l["text"]) if n > 1 else l["text"]; said = breaths(turns, "抢话" in l["how"]); l.update(text=l["text"].replace("／", ""), turns=turns.replace("／", "")); bare = lambda t: t.replace("‖", ""); e = e if isinstance(e[0], tuple) else [tuple(e)] * len(said); l["emo"] = list(e[0]); l["key"] = key(l)
        if [bare(t) for t, _ in said] != [l["text"]]: l["breaths"] = [dict(who=l["who"], how=l["how"], text=bare(t), turns=t, rest=r, emo=list(v)) for (t, r), v in zip(said, e, strict=True)]; [q.update(key=key(q)) for q in l["breaths"]]
    return out
READ_ZH = [("(?<![觉显写记熟])得(?=转|能|伸|多|留|我|有个|一直|靠人|换个人|把|先|跟着|问问|从这|重新|让它|用手|等手|算|给我|发|这么)", "<得|DEI3>"), ("转", "<转|ZHUAN4>"), ("倒", "<倒|DAO4>"), ("重(?=新)", "<重|CHONG2>"), ("数(?=一遍|了数)|(?<=数了)数", "<数|SHU3>"), ("弹(?=开)", "<弹|TAN2>"), ("卡(?=舌)", "<卡|QIA3>"), ("逮", "<逮|DAI3>"), ("薄", "<薄|BAO2>"), ("差", "<差|CHA4>"), ("挨", "<挨|AI1>"),
           ("空(?=跑|的)", "<空|KONG1>"), ("长(?=刀|的刀|的也|的才)", "<长|CHANG2>"), ("干(?=。|嘛|工程)", "<干|GAN4>"), ("OpenMechArm", "Open Meck Arm"), ("(?<=没)查", "<查|CHA2>"), ("焊(?=错|上|。)", "<焊|HAN4>"), ("(?<=^八)十", "<十|SHI2>"), ("齐(?=活)", "<齐|QI2>"), ("(?<=装)夹", "<夹|JIA1>"), ("防(?=？)", "<防|FANG2>"), ("驾(?=校)", "<驾|JIA4>"), ("簧", "<簧|HUANG2>"), ("3D ?", "三D"), ("DFMEA", "D F M E A"), ("RPN", "R P N"), ("[“”]", "")]
def say(text):
    """How a line is given to the voice: names as they are spoken, and the characters with two readings held to one, by the script's list."""
    if ZH:
        for a, b in READ_ZH: text = re.sub(a, b, text)
        return text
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
