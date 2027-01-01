"""Where everything lies. What is kept is this folder; what it makes goes to out/video/part-1, which git leaves out.
FILM=zh in the environment makes the Mandarin version, from its own script, in out/video/part-1/zh."""
import os, pathlib
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
ZH = os.environ.get("FILM") == "zh"
SCRIPT, CAST = HERE.parent / ("script.zh.md" if ZH else "script.md"), HERE.parents[1] / "cast"      # what is said, and the portraits of both parts
GIRLS = REPO / "out/video/part-1/cast-zh"            # the Mandarin version's five, which are not ours to keep in git: faces.py asks for them
OUT = REPO / "out/video/part-1" / ("zh" if ZH else "")      # the scenes and the film
FILM = OUT / ("openmecharm-part-1-zh.mp4" if ZH else "openmecharm-part-1.mp4")
VOICES = OUT / "voices"                              # the take chosen for each line: voice/record.py and voice/judge.py make them
WORK = OUT / "work"                                  # what is made on the way there
SHOTS = WORK / "parts"                               # pictures that one scene takes from another, in this film's language
KEEP = REPO / "out/video/part-1/work"                # the shapes, which both languages share
PARTS = KEEP / "parts"
JOBS = REPO / "out/software"                         # the simulated jobs and the lock's pictures, made by film/
TALK = pathlib.Path(os.environ.get("TEXT_TO_VOICE", REPO.parent / "text_to_voice"))      # the voice service, only for lines without a voice
def portrait(face): return (GIRLS if ZH and not face.startswith("owner") else CAST) / f"{face}.webp"
for f in (VOICES, PARTS, SHOTS, WORK / "voice/takes"): f.mkdir(parents=True, exist_ok=True)
