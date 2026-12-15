import os, json, sys
os.environ.setdefault("HF_HOME", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache", "hf"))
from faster_whisper import WhisperModel
model = WhisperModel("small", device="cpu", compute_type="int8")
out = {}
OUT_PATH = "out/repeat_check_asr.json"
if os.path.exists(OUT_PATH):
    out = json.load(open(OUT_PATH, encoding="utf-8"))
for n in (1, 14, 71):
    if str(n) in out:
        continue
    texts = []
    for run in (1, 2):
        path = f"out/repeat/piper_{n:03d}_run{run}.wav"
        segs, info = model.transcribe(path, language="ru", beam_size=5)
        text = " ".join(s.text.strip() for s in segs)
        texts.append(text)
        print(n, run, text, file=sys.stderr)
    out[str(n)] = {"run1": texts[0], "run2": texts[1], "совпадает": texts[0] == texts[1]}
    json.dump(out, open(OUT_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("done", file=sys.stderr)
