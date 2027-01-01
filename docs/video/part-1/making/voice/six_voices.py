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
def call(path, body=None): return json.loads(urllib.request.urlopen(urllib.request.Request(SERVICE + path, data=body and json.dumps(body).encode(), headers={"Content-Type": "application/json"}), timeout=100).read())
if __name__ == "__main__":
    v = call("/project/voices"); have = {q["id"] for q in v.get("voices", v.get("data", []))}
    for name, how in SIX.items():
        if name not in have: call("/project/voices", dict(voice_id=name, language="en", design=dict(description=how, sample_text=SAMPLE, language="en")))
        print(name, "is there" if name in have else "made")
