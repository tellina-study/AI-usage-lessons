"""
Вариант Б Замера 1: Piper, голос denis (CC0, публикуемый), на процессоре.
Прогоняет 100 предложений x 2 состояния текста (сырое / нормализованное RUNorm+RUAccent).
Возобновляемый: один .wav на (номер, состояние), пропуск готовых. Пишет лог времени на
каждое предложение в piper_timing.json (для RTF/цены).
"""
import json
import os
import sys
import time
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
KORPUS = os.path.join(HERE, "korpus.json")
NORM = os.path.join(HERE, "out", "norm.json")
OUTDIR = os.path.join(HERE, "out", "b_piper")
TIMING = os.path.join(HERE, "out", "piper_timing.json")
VOICE_ONNX = os.path.join(HERE, "..", "piper", "voices", "ru_RU-denis-medium.onnx")
VOICE_CFG = os.path.join(HERE, "..", "piper", "voices", "ru_RU-denis-medium.onnx.json")

os.makedirs(OUTDIR, exist_ok=True)


def main():
    corpus = json.load(open(KORPUS, encoding="utf-8"))
    norm = {r["номер"]: r for r in json.load(open(NORM, encoding="utf-8"))}

    from piper import PiperVoice
    t0 = time.time()
    voice = PiperVoice.load(VOICE_ONNX, config_path=VOICE_CFG)
    t1 = time.time()
    print(f"ЗАГРУЗКА МОДЕЛИ Piper: {t1-t0:.3f} с", file=sys.stderr)

    timing = []
    if os.path.exists(TIMING):
        timing = json.load(open(TIMING, encoding="utf-8"))
    done = {(t["номер"], t["состояние"]) for t in timing}

    for entry in corpus:
        n = entry["номер"]
        raw = entry["предложение"]
        normalized = norm[n]["нормализованное"]
        for state, text in (("a_raw", raw), ("b_norm", normalized)):
            if (n, state) in done:
                continue
            out_path = os.path.join(OUTDIR, f"{n:03d}_{state}.wav")
            ta = time.time()
            audio_s = 0.0
            with wave.open(out_path, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(voice.config.sample_rate)
                for chunk in voice.synthesize(text):
                    wf.writeframes(chunk.audio_int16_bytes)
                    audio_s += len(chunk.audio_int16_bytes) / 2 / voice.config.sample_rate
            tb = time.time()
            rec = {
                "номер": n, "состояние": state, "синтез_с": round(tb - ta, 4),
                "аудио_с": round(audio_s, 4), "rtf": round((tb - ta) / audio_s, 4) if audio_s else None,
                "файл": os.path.relpath(out_path, HERE),
            }
            timing.append(rec)
            with open(TIMING, "w", encoding="utf-8") as f:
                json.dump(timing, f, ensure_ascii=False, indent=1)
            print(f"{n:03d} {state}: {tb-ta:.3f} с синтез, {audio_s:.3f} с звука, RTF={rec['rtf']}", file=sys.stderr)

    print(f"ИТОГО записей: {len(timing)}", file=sys.stderr)


if __name__ == "__main__":
    main()
