"""
Замер 5, шаг подготовки: медианная F0 всех 6 голосов Silero на одной и той же
короткой фразе — чтобы не угадывать пол/тембр по имени, а измерить (см. задание).
"""
import json, os, sys, time, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
Z1 = os.path.join(HERE, "..", "zamery-1")
os.environ.setdefault("TORCH_HOME", os.path.join(Z1, "cache", "torch"))
os.environ.setdefault("HF_HOME", os.path.join(Z1, "cache", "hf"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(Z1, "cache", "xdg"))

import torch
import librosa

OUTDIR = os.path.join(HERE, "out", "f0_golosa")
os.makedirs(OUTDIR, exist_ok=True)
OUT = os.path.join(HERE, "out", "f0_golosa.json")

PHRASE = "Он вошёл в комнату, стараясь не шуметь."

def main():
    model, _ = torch.hub.load(repo_or_dir="snakers4/silero-models", model="silero_tts",
                               language="ru", speaker="v3_1_ru", trust_repo=True)
    sample_rate = 48000
    speakers = [s for s in model.speakers if s != "random"]
    results = []
    if os.path.exists(OUT):
        results = json.load(open(OUT, encoding="utf-8"))
    done = {r["голос"] for r in results}
    for sp in speakers:
        if sp in done:
            continue
        t0 = time.time()
        audio = model.apply_tts(text=PHRASE, speaker=sp, sample_rate=sample_rate, put_accent=True, put_yo=True)
        y = audio.numpy().astype(np.float32)
        wav_path = os.path.join(OUTDIR, f"{sp}.wav")
        pcm16 = (y * 32767).astype(np.int16)
        with wave.open(wav_path, "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sample_rate)
            wf.writeframes(pcm16.tobytes())
        f0, voiced_flag, voiced_probs = librosa.pyin(
            y, fmin=librosa.note_to_hz('C2'), fmax=librosa.note_to_hz('C6'), sr=sample_rate)
        f0_voiced = f0[voiced_flag]
        median_f0 = float(np.median(f0_voiced)) if len(f0_voiced) else None
        dur = len(y) / sample_rate
        rec = {
            "голос": sp,
            "фраза": PHRASE,
            "синтез_с": round(time.time() - t0, 3),
            "длительность_аудио_с": round(dur, 3),
            "медианная_F0_Hz": round(median_f0, 1) if median_f0 else None,
            "число_вокализованных_кадров": int(voiced_flag.sum()),
            "файл": os.path.relpath(wav_path, HERE),
        }
        results.append(rec)
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=1)
        print(f"{sp}: F0={rec['медианная_F0_Hz']} Hz, {rec['синтез_с']} с", file=sys.stderr)
    print("ИТОГО:", json.dumps(results, ensure_ascii=False, indent=1), file=sys.stderr)

if __name__ == "__main__":
    main()
