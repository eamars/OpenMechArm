"""Takes of each line that lines.py found without a voice: record.py [how many, 5]. Runs in IndexTTS' own venv, candidates/indextts/.venv of the voice service."""
import os; os.environ["CUDA_DEVICE_ORDER"], os.environ["CUDA_VISIBLE_DEVICES"] = "PCI_BUS_ID", "0"          # the first card; without the order CUDA counts the other one first
import json, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from where import TALK, WORK; V = WORK / "voice"; C = TALK / "candidates/indextts"; sys.path.insert(0, str(C)); os.chdir(C)
import torch; from indextts.infer_v2_5 import IndexTTS2
t = IndexTTS2(cfg_path="checkpoints/config.yaml", model_dir="checkpoints", use_bf16=True)
for l in json.load(open(V / "want.json")):
    for k in range(1, 1 + int(sys.argv[1] if len(sys.argv) > 1 else 5)):
        f = V / "takes" / f"{l['key']}-{k}.wav"
        if f.exists(): continue
        torch.manual_seed(100 * k + 7); say = l["text"].replace("OpenMechArm", "Open Meck Arm").replace("OpenTrickler", "Open Trickler").replace("DFMEA", "D F M E A").replace("RPN", "R P N")
        t.infer(spk_audio_prompt=str(TALK / f"data/voices/oma-{l['who']}/reference.wav"), text=say, output_path=str(f), lang="EN", text_normalization=False, emo_vector=l["emo"])
    print("HAVE", l["key"], l["text"][:50], flush=True)
print("ALL RECORDED")
