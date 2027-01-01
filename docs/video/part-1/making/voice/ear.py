"""What a take is heard as: the recogniser, and the words of a sentence with its numbers written out."""
import difflib, os, pathlib, re, sys
os.environ["CUDA_DEVICE_ORDER"], os.environ["CUDA_VISIBLE_DEVICES"] = "PCI_BUS_ID", "0"          # the first card of the computer; without the order CUDA counts another one first
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import torch                                         # noqa: F401, E402   it brings the libraries that the recogniser needs
from faster_whisper import WhisperModel              # noqa: E402
from where import TALK, WORK, ZH                         # noqa: F401, E402
NUM = {"14": "fourteen", "102": "a hundred and two", "120": "a hundred and twenty", "20": "twenty", "13": "thirteen", "18": "eighteen", "100": "a hundred", "10": "ten", "12": "twelve", "2": "two", "4": "four", "5": "five", "1": "one", "3": "three", "45": "forty five", "500": "five hundred", "13.4": "thirteen point four", "96": "ninety six", "95": "ninety five", "56": "fifty six", "28": "twenty eight", "80": "eighty"}
ZAHL = {"7.5": "七点五", "15": "十五", "19": "十九", "8": "八"}
def words(s):
    if ZH: from pypinyin import lazy_pinyin, Style; return lazy_pinyin("".join(re.findall(r"[\u4e00-\u9fff]", re.sub(r"\d+(\.\d+)?", lambda q: ZAHL.get(q.group(0), q.group(0)), s))), style=Style.TONE3, neutral_tone_with_five=True)          # by sound and tone: which character it writes for a sound does not count
    s = re.sub(r"\d+(\.\d+)?", lambda q: NUM.get(q.group(0), q.group(0)), s.lower().replace("one hundred", "a hundred").replace("-", " ").replace("’", "'")).replace("millimeters", "millimetres"); return re.findall(r"[a-z']+", s)
def right(said, heard): return difflib.SequenceMatcher(None, *((words(said), words(heard)) if ZH else ("".join(words(said)), "".join(words(heard))))).ratio()
def model(): return WhisperModel(str(TALK / "candidates/asr/faster-whisper-large-v3"), device="cuda", compute_type="float16")
