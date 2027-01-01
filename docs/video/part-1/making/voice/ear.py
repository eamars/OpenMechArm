"""What a take is heard as: the recogniser, and the words of a sentence with its numbers written out."""
import difflib, os, pathlib, re, sys
os.environ["CUDA_DEVICE_ORDER"], os.environ["CUDA_VISIBLE_DEVICES"] = "PCI_BUS_ID", "0"          # the first card of the computer; without the order CUDA counts another one first
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import torch                                         # noqa: F401, E402   it brings the libraries that the recogniser needs
from faster_whisper import WhisperModel              # noqa: E402
from where import TALK, WORK, ZH                         # noqa: F401, E402
NUM = {"14": "fourteen", "102": "a hundred and two", "120": "a hundred and twenty", "20": "twenty", "13": "thirteen", "18": "eighteen", "100": "a hundred", "10": "ten", "12": "twelve", "2": "two", "4": "four", "5": "five", "1": "one", "3": "three", "45": "forty five", "500": "five hundred", "13.4": "thirteen point four", "96": "ninety six", "95": "ninety five", "56": "fifty six", "28": "twenty eight", "80": "eighty"}
def hanzi(q):
    """A number as the recogniser writes it, in characters."""
    d = "零一二三四五六七八九"; w, _, p = q.group(0).partition("."); n = int(w)
    if n == 2 and not p: return "两"
    s = d[n] if n < 10 else ((d[n // 10] if n > 19 else "") + "十" + (d[n % 10] if n % 10 else "")) if n < 100 else d[n // 100] + "百" + ("" if n % 100 == 0 else ("零" + d[n % 100]) if n % 100 < 10 else d[n % 100 // 10] + "十" + (d[n % 10] if n % 10 else "")) if n < 1000 else "".join(d[int(c)] for c in w)
    return s + ("点" + "".join(d[int(c)] for c in p) if p else "")
def parts(s): return re.findall(r"[\u4e00-\u9fff]|[A-Za-z]+", re.sub(r"\d+(\.\d+)?", hanzi, s))
def timed(said, words_):
    """Chinese: when each character of the line itself is said, found by sound among what was heard."""
    from pypinyin import lazy_pinyin; a = parts(said); h = [(c, s + (e - s) * k / len(q), s + (e - s) * (k + 1) / len(q)) for w, s, e in words_ for q in [parts(w)] for k, c in enumerate(q)]; py = lambda c: lazy_pinyin(c)[0].lower() if "\u4e00" <= c <= "\u9fff" else c.lower(); t = [None] * len(a)
    for i, j, n in difflib.SequenceMatcher(None, [py(c) for c in a], [py(c[0]) for c in h], autojunk=False).get_matching_blocks():
        for k in range(n): t[i + k] = h[j + k][1:]
    if not h: return []
    K = [(-1, (h[0][1],) * 2)] + [(i, v) for i, v in enumerate(t) if v] + [(len(a), (h[-1][2],) * 2)]          # what was heard otherwise lies evenly between its neighbours
    for (i, u), (j, v) in zip(K, K[1:]):
        for k in range(i + 1, j): f = (v[0] - u[1]) / (j - i - 1); t[k] = (u[1] + f * (k - i - 1), u[1] + f * (k - i))
    return [[c, round(float(s), 3), round(float(e), 3)] for c, (s, e) in zip(a, t)]
def words(s):
    if ZH: from pypinyin import lazy_pinyin, Style; return lazy_pinyin("".join(re.findall(r"[\u4e00-\u9fff]", re.sub(r"\d+(\.\d+)?", hanzi, s))), style=Style.TONE3, neutral_tone_with_five=True)          # by sound and tone: which character it writes for a sound does not count
    s = re.sub(r"\d+(\.\d+)?", lambda q: NUM.get(q.group(0), q.group(0)), s.lower().replace("one hundred", "a hundred").replace("-", " ").replace("’", "'")).replace("millimeters", "millimetres"); return re.findall(r"[a-z']+", s)
def right(said, heard): return difflib.SequenceMatcher(None, *((words(said), words(heard)) if ZH else ("".join(words(said)), "".join(words(heard))))).ratio()
def model(): return WhisperModel(str(TALK / "candidates/asr/faster-whisper-large-v3"), device="cuda", compute_type="float16")
