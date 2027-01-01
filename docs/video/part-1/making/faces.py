"""The faces as they were asked of the image service on this computer (Qwen-Image 2.1), so that another one comes out in the same hand. The chosen ones lie in docs/video/cast; what this makes goes to out/, to be looked at. Count the hands.
python faces.py software            a portrait          python faces.py owner-2 20 21 22     a second face, by editing the first; the numbers are seeds
python faces.py mandarin            the five of the Mandarin version          python faces.py mandarin making-behind     one of them from behind"""
import json, os, pathlib, sys, time, urllib.request, uuid
from where import CAST, GIRLS, WORK
SERVICE = os.environ.get("IMAGE_SERVICE", "http://127.0.0.1:8191")
STYLE = "Character portrait for a technical film, head and shoulders, centred, facing the viewer, slightly turned. Clean flat vector-like illustration with crisp dark outlines and simple two-tone cel shading, like a shaded CAD model with drawn edges. Warm off-white metal body panels with small screws and panel seams. Plain pure white background, no text, no letters, no logo, no shadow on the background. "
FIRST = {
 "master": "A small friendly robot, the coordinator of a design team. Its head is a rounded off-white monitor with two big round curious orange glowing eyes and a small orange speaker grille as its mouth. It wears a slim headset with a microphone and holds a clipboard. Accent colour bright orange.",
 "mechanical": "An old, calm robot, a mechanical designer. Its head is a heavy off-white machined block with rounded corners and two round brass-rimmed lens eyes glowing blue, a small blue speaker grille as its mouth, a carpenter's pencil behind its ear. It holds a steel vernier caliper. Accent colour deep blue.",
 "making": "A stocky, practical robot, a workshop foreman. Its head is shaped like a machine vice with two steel jaws, wearing a yellow hard hat, two small amused yellow glowing eyes and a small yellow speaker grille as its mouth. It holds up a shiny end mill cutter. Accent colour safety yellow.",
 "electronics": "A slim, alert robot, an electronics designer. Its head is a green circuit board with gold traces and chips in an off-white frame, two bright green round LED eyes and a small green speaker grille as its mouth, a short antenna. It holds a tiny lever microswitch between two fingers. Accent colour circuit green.",
 "software": "A quiet, relaxed robot, a programmer. Its head is a small old cathode ray computer terminal with a dark screen that shows two simple glowing purple eyes and a small purple waveform line as its mouth. It wears a purple hooded sweatshirt with the hood down. Accent colour violet.",
 "owner": "A human hobby engineer, the only person in the team, adult, friendly half smile, wearing a grey workshop apron, a dark cap and a head-worn magnifier visor with dark lenses that covers the eyes. Holds a soldering iron with a thin wisp of smoke. Simple, generic cartoon face. Accent colour red.",
}
KEEP = " Keep the same character, the same drawing style, colours, framing and the plain white background. No text."
SECOND = {
 "mechanical": "The robot is alarmed: it leans forward and holds its free hand up with the open palm towards the viewer as a stop sign, and its blue lens eyes are wide open.",
 "owner": "Change only the face: the man now looks puzzled and amused, one eyebrow raised high above the goggles, the mouth slightly open as he asks a question. Everything else stays exactly as it is: he has two arms, one hand holds the soldering iron, the other arm hangs down at his side with no hand visible. Do not add any hand or arm.",
 "master": "The robot is baffled: its head is tilted to the side, and one orange eye is larger than the other. It lowers the clipboard away out of the picture: there is no clipboard any more. One hand scratches the side of its head, the other arm hangs straight down at its side. The robot has exactly two arms and two hands.",
 "electronics": "The robot is offended: it tilts its head back a little, and the upper halves of its round green eyes are covered by dark eyelids, a sceptical look. Everything else stays exactly as it is: two arms, one hand holds up the tiny switch, the other arm hangs down. Do not add any hand or arm.",
}
BEHIND = "Flat vector-like illustration with crisp dark outlines and simple two-tone cel shading, like a shaded CAD model with drawn edges. Plain pure white background, no text, no letters, no logo. Seen from behind: a stocky workshop robot with warm off-white metal body panels, small screws and panel seams, wearing a yellow hard hat, stands with its back to the viewer, bent over a wooden workbench. It is completely absorbed in its work and turns a big hand crank of a small steel bench vice with one robot hand. Only the back of the yellow helmet, the back and the shoulders are visible, no face. Full upper body, centred."
# The Mandarin version's five, by the routes the service has for the girls that Chinese readers know these AI models as: a first picture, then it is corrected by editing. Grown women in work clothes, each with the tool of her trade.
# The designs are fan art for non-commercial use. So the pictures stay in out/video/part-1/cast-zh and are not part of this repository.
ASK = ("masterpiece, best quality, {}, 1girl, solo, adult, mature female, adult woman in her late twenties, ", ", fully clothed, modest, upper body, head and shoulders portrait, facing viewer, centered, flat color, clean lineart, simple background, plain white background, no text")
SAME = " Everything else stays exactly the same: her face, hair, clothes, pose, the drawing style and the plain white background. She has exactly the hands that are visible now, each with five fingers. No text."
LIKE = " Everything else stays the same: her face, hair, the drawing style and the plain white background. She has exactly the hands that are visible now, each with five fingers. No text."
ROOM = " The camera is a little further away: her whole head with both ears or horns and all of her hair fits into the picture, with a wide empty white margin above, left and right."
MANDARIN = {
 "master": (("claude", "claude", "orange hair, very long hair, orange eyes, orange flower in hair, black hair bow, white collared blouse, white capelet, black vest, gold chain, wearing a slim headset with microphone, holding a clipboard with a checklist, eager smile, raised eyebrows, curious", 12),
   ("The clipboard and the headset stay." + ROOM + LIKE, 32)),
 "mechanical": (("chatgpt", "chatgpt dragon girl", "white hair, long hair, white dragon horns, pointy ears, purple eyes, white rose hair ornament, green work jacket, closed jacket, zipped up, white shirt collar, holding up a small green circuit board, lively, proud open mouth smile, electronics engineer", 24),
   ("She wears a closed green work jacket with a stand-up collar, zipped up to the neck, long sleeves, covering shoulders and chest completely. In her hand she holds up a small green circuit board with a few black chips on it. Remove the little lines next to her hand." + ROOM + LIKE, 31),
   ("Her closed work jacket is navy blue now. Replace the small green thing in her hand with a steel digital vernier caliper, held upright: a long flat steel ruler with two pairs of measuring jaws at the top and a small grey sliding display. Her expression is calm and experienced, with a small closed-mouth smile." + LIKE, 52)),
 "making": (("deepseek-whale", "deepseek_whale_girl_zipzippipe", "blue hair, very long hair, gradient blue hair, whale fin ears, blue eyes, yellow safety helmet, yellow hard hat, orange work jacket, closed jacket, high visibility stripes, work gloves, holding a metal drill bit, smirk, confident grin, workshop foreman", 23),
   ("Replace the tool in her gloved hand with a solid carbide end mill: a slim straight steel cylinder about as thick as a finger, the lower half a smooth shank held in her hand, the upper half with sharp spiral flutes winding around it, pointing up. Remove all letters and badges from her jacket. Her eyes are open, with a confident smirk." + ROOM + LIKE, 31)),
 "software": (("qwen", "qwen \\(girl\\)", "purple hair, blue hair, very long hair, wavy hair, side braid, purple eyes, half-closed eyes, sleepy deadpan expression, closed mouth, oversized purple hoodie, headphones around neck, holding an open laptop, programmer", 12),
   ("Remove the emblem from the lid of the laptop so that the lid is plain grey metal without any logo, and remove the emblems from the headphones so that they are plain purple." + SAME, 6),
   ("The laptop and the headphones stay." + ROOM + LIKE, 33)),
 "electronics": (("gemini", "gemini_ai", "blue hair, purple hair, gradient hair, long hair, double hair bun, ahoge, cat ears, animal ear fluff, heterochromia, red right eye, golden left eye, star-shaped hair ornament, green work jacket, closed jacket, white shirt, holding up a small green circuit board, lively, fang, proud open mouth smile, electronics engineer", 12),
   ("Her jacket is closed with the zip pulled up to the collar. Her mouth and face stay the same." + SAME, 5),
   ("The small green circuit board in her hand stays." + ROOM + LIKE, 51)),
}
# scene 9: she has her back to the message, and her rice beside her
BACK = (("masterpiece, best quality, deepseek_whale_girl_zipzippipe, 1girl, solo, adult, mature female, adult woman in her late twenties, from behind, back turned to viewer, facing away, face not visible, blue hair, very long hair, gradient blue hair, whale fin ears, yellow safety helmet, yellow hard hat, orange work jacket, high visibility stripes, standing at a wooden workbench, bent over her work, small steel bench vice, one bowl of white rice on the workbench, "
        "fully clothed, modest, upper body, centered, flat color, clean lineart, simple background, plain white background, no text"),
        "Remove the small black label with the letters from the back of the yellow helmet, so that the helmet and its green band are plain there. Remove the two small dark marks in the empty space on the left, above her ear. Everything else stays exactly the same: her hair, the helmet, the orange jacket, the bowl of rice, the workbench, her pose, the drawing style. The background is plain pure white. No text.")
# second faces of theirs, by editing the first
MOODS = {
 "master-2": ("Change only the face and the head: she is baffled now. Her head is tilted a little to the side, her eyebrows are raised, her eyes are wide open and her mouth is a small open oval." + LIKE, 62),
 "mechanical-2": ("Change only the face: she is alarmed now and calls out a warning. Her eyes are wide open, her eyebrows are raised, and her mouth is open as she shouts." + LIKE, 62),
 "electronics-2": ("Change only the face and the ears: she is offended now. Her cat ears are turned down to the sides, her eyebrows are drawn together, she looks away to the side, and her mouth is a small pout with puffed cheeks." + LIKE, 62),
}
def call(path, body=None, kind="application/json"):
    return urllib.request.urlopen(urllib.request.Request(SERVICE + path if path.startswith("/") else path, data=body, headers={"Content-Type": kind}), timeout=60).read()
def sent(picture):
    from PIL import Image; import io; b = io.BytesIO(); Image.open(picture).save(b, "PNG"); k = uuid.uuid4().hex
    return json.loads(call("/upload/image", f'--{k}\r\nContent-Disposition: form-data; name="image"; filename="face-{k[:8]}.png"\r\nContent-Type: image/png\r\n\r\n'.encode() + b.getvalue() + f"\r\n--{k}--\r\n".encode(), f"multipart/form-data; boundary={k}"))["name"]
def job(flow, **p): return json.loads(call("/project/generate", json.dumps(dict(workflow=flow, client_id="film", parameters=p)).encode()))["job_url"]
def wait(url, f):
    for _ in range(180):
        j = json.loads(call(url))
        if j["state"] == "succeeded": f.write_bytes(call(j["outputs"][0]["url"])); return f
        if j["state"] == "failed": sys.exit(f"{f.name}: {j.get('error')}")
        time.sleep(1)
    sys.exit(f"{f.name}: not ready after three minutes")
def mandarin(name):
    f = WORK / f"zh-{name}.png"
    if name == "making-behind": wait(job("deepseek-whale-girl-anima-turbo", prompt=BACK[0], seed=23, width=1024, height=1024), f); return wait(job("qwen-image-2.1-edit", prompt=BACK[1], input_image=sent(f), seed=31), f)
    if name in MOODS: return wait(job("qwen-image-2.1-edit", prompt=MOODS[name][0], input_image=sent(GIRLS / f"{name[:-2]}.webp"), seed=MOODS[name][1]), f)
    (flow, word, text, seed), *edits = MANDARIN[name]; wait(job(f"{flow}-girl-anima-turbo", prompt=ASK[0].format(word) + text + ASK[1], seed=seed, width=1024, height=1024), f)
    for text, seed in edits: wait(job("qwen-image-2.1-edit", prompt=text, input_image=sent(f), seed=seed), f)
    return f
def ask(name, seed):
    if name.endswith("-2"): return job("qwen-image-2.1-edit", seed=seed, prompt=SECOND[name[:-2]] + KEEP, input_image=sent(CAST / f"{name[:-2]}.webp"))
    return job("qwen-image-2.1-t2i", seed=seed, width=1024, height=1024, prompt=BEHIND if name == "making-behind" else STYLE + FIRST[name])
if __name__ == "__main__":
    name, *seeds = sys.argv[1:]
    if name == "mandarin": [print(mandarin(n)) for n in seeds or [*MANDARIN, *MOODS]]
    else: [print(wait(u, WORK / f"{name}-{s}.png")) for s, u in [(s, ask(name, int(s))) for s in seeds or ["12" if name == "making-behind" else "41"]]]
