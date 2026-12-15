"""
Проверка омографов через Silero (понимает знак `+`, в отличие от Piper — см. находку
координатора). Рендерит 14 предложений группы «омографы», оба состояния: (а) сырое —
Silero сама расставляет ударения встроенным акцентуатором; (б) нормализованное с явными
знаками `+` от RUAccent. Лицензия Silero (CC BY-NC-SA) не для публикации — здесь это
сравнение движков, не кандидат на выпуск.
"""
import json, os, sys, time, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("TORCH_HOME", os.path.join(HERE, "cache", "torch"))
os.environ.setdefault("HF_HOME", os.path.join(HERE, "cache", "hf"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(HERE, "cache", "xdg"))

import torch

KORPUS = os.path.join(HERE, "korpus.json")
NORM = os.path.join(HERE, "out", "norm.json")
OUTDIR = os.path.join(HERE, "out", "omografy_silero")
TIMING = os.path.join(HERE, "out", "omografy_silero_timing.json")

def main():
    corpus = json.load(open(KORPUS, encoding="utf-8"))
    norm = {r["номер"]: r for r in json.load(open(NORM, encoding="utf-8"))}
    homografy = [e for e in corpus if e["группа"] == "омографы"]

    model, _ = torch.hub.load(repo_or_dir="snakers4/silero-models", model="silero_tts",
                               language="ru", speaker="v3_1_ru", trust_repo=True)
    sample_rate = 48000

    timing = json.load(open(TIMING, encoding="utf-8")) if os.path.exists(TIMING) else []
    done = {(t["номер"], t["состояние"]) for t in timing}

    for entry in homografy:
        n = entry["номер"]
        raw = entry["предложение"]
        normalized = norm[n]["нормализованное"]
        for state, text in (("a_raw", raw), ("b_norm_plus", normalized)):
            if (n, state) in done:
                continue
            out_path = os.path.join(OUTDIR, f"{n:03d}_{state}.wav")
            ta = time.time()
            try:
                audio = model.apply_tts(text=text, speaker="xenia", sample_rate=sample_rate)
                pcm16 = (audio.numpy() * 32767).astype(np.int16)
                with wave.open(out_path, "wb") as wf:
                    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sample_rate)
                    wf.writeframes(pcm16.tobytes())
                dur = len(audio) / sample_rate
                err = None
            except Exception as e:  # noqa: BLE001
                dur, err = 0.0, str(e)
            tb = time.time()
            rec = {"номер": n, "состояние": state, "целевой_фрагмент": entry["целевой_фрагмент"],
                   "синтез_с": round(tb - ta, 3), "аудио_с": round(dur, 3), "ошибка": err,
                   "файл": os.path.relpath(out_path, HERE) if not err else None}
            timing.append(rec)
            with open(TIMING, "w", encoding="utf-8") as f:
                json.dump(timing, f, ensure_ascii=False, indent=1)
            print(f"{n:03d} {state}: {tb-ta:.2f}с err={err}", file=sys.stderr)
    print(f"ИТОГО: {len(timing)}", file=sys.stderr)

if __name__ == "__main__":
    main()
