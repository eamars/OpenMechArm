"""The six voices, designed by the voice service from a description: makes those it does not have yet. Nobody's voice was copied. A voice designed anew is another one, so these stay with the service once they are liked.
python voice/six_voices.py"""
import json, os, urllib.request
SERVICE = os.environ.get("VOICE_SERVICE", "http://127.0.0.1:8192")
SAMPLE = "Right, let me have a look at that drawing. The hole is thirteen millimetres, and the plug is a little bigger than that. I think we should turn it round and try again."
SIX = {"oma-master": "A curious woman in her thirties, interviewer, clear middle register, neutral British accent, natural conversational pace, dry humour.",
       "oma-mechanical": "A man in his fifties, deliberate and calm, slightly gravelly low voice, speaks slowly as if pointing at a drawing with a pencil.",
       "oma-making": "A man in his forties, workshop foreman, brisk and pragmatic, bright tenor voice with crisp consonants, northern English accent, a little amused.",
       "oma-software": "A young man, light tenor voice, quiet, short phrases, settled flat delivery, neutral American accent.",
       "oma-electronics": "A young woman, clear higher register, observant and unfazed, precise, quick but never rushed, neutral American accent.",
       "oma-owner": "A man in his late thirties, deep warm baritone voice, relaxed and practical, speaks casually to friends, not an announcer."}
# The Mandarin version's six: what each is like, and the sentence it says first. The five agents follow how the girls who play them are heard on Bilibili, measured there on 2027-01-01 as the middle pitch of two uploads each:
# DeepSeek 308 and 353 Hz, Gemini 316 and 333, ChatGPT 240 and 261, Qwen 194 and 226. Claude was 293 and 308 there, and is calm and lower here (owner). Of six made from each description the one was kept that is nearest to that and least like the others.
MANDARIN = {
 "oma-zh-master": ("二十八岁的女性，中音，声音沉静、稳定、干净，语速适中，语调起伏小，认真、有教养，咬字清楚，标准普通话，像一位沉得住气的年轻主管在开会，不撒娇，不激动。", "你们先别急着往下做。这一步是谁测的，谁签的字？我看一下单子。好，都齐了，那我们接着来，下一件是什么？"),
 "oma-zh-mechanical": ("三十二岁的女性，成熟温柔的大姐姐，中音偏低，声音圆润有厚度，语速不快，从容稳重，标准普通话，让人安心。", "这张图我画的。孔在底面，深八十八毫米。你先别动，让我再算一遍。嗯，没问题，可以往下走了。"),
 "oma-zh-making": ("二十五岁的女性，声音清甜，气息感轻，高音明亮不尖，语调起伏大，调皮，像在跟熟人撒娇斗嘴，标准普通话。", "哎呀，你这图画得是挺好看，可是谁来加工呀？这个面，还得翻过来再夹一次。一次一份钱，你自己算算嘛。"),          # the second: the first was asked for as direct and with a northern accent, and sounded like a tomboy to the owner
 "oma-zh-software": ("二十五六岁的女性，声音轻而软，音量不大，语调平淡，慢条斯理，带一点江南口音，有点没睡醒的懒散。", "程序我写好了。你说它不动，那是因为你没给它上电。我先放在这儿，你试试看，不行再叫我。"),
 "oma-zh-electronics": ("二十五岁的女性，音调高，声音清脆鲜亮，元气十足，热情，语调起伏大，语速快，像精力旺盛的主持人，不幼态。", "板子是我画的，线也是我走的，保护我都给你备了两份。你要是还说它不安全，那你倒是说说，哪儿不安全？"),
 "oma-zh-owner": ("三十多岁的男性，声音浑厚温暖，中低音，松弛随意，像跟老朋友聊天，标准普通话，不是播音腔。", "行，这事儿我大概听明白了。咱们先别着急，你测一遍，测完换个人看，没问题再往下走。反正也不赶这一天两天的。"),
}
def call(path, body=None): return json.loads(urllib.request.urlopen(urllib.request.Request(SERVICE + path, data=body and json.dumps(body).encode(), headers={"Content-Type": "application/json"}), timeout=100).read())
if __name__ == "__main__":
    v = call("/project/voices"); have = {q["id"] for q in v.get("voices", v.get("data", []))}
    for name, (how, sample), lang in [(n, (h, SAMPLE), "en") for n, h in SIX.items()] + [(n, v, "zh") for n, v in MANDARIN.items()]:
        if name not in have: call("/project/voices", dict(voice_id=name, language=lang, design=dict(description=how, sample_text=sample, language=lang)))
        print(name, "is there" if name in have else "made")
