"""
Синтез Замера 4: Piper, по нормализованному (RUNorm, без +) тексту из out/norm.json.
Два голоса (CC0): denis — podcast_a + все главы аудиокниги; dmitri — podcast_b (второй
голос подкаста). Персистентный процесс на голос, засекаем время загрузки модели и
время синтеза каждого файла (для измерения шага 3 цепочки — ARCHITECTURE.md §7).
"""
import json
import os
import sys
import time
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
NORM = os.path.join(HERE, "out", "norm.json")
OUTDIR = os.path.join(HERE, "out", "synth")
TIMING = os.path.join(HERE, "out", "synth_timing.json")
PIPER_DIR = os.path.join(HERE, "..", "piper", "voices")

os.makedirs(OUTDIR, exist_ok=True)

# (файл текста, голос, выходное имя wav)
PLAN = [
    ("podcast_a_denis.txt", "denis", "podcast_a.wav"),
    ("podcast_b_dmitri.txt", "dmitri", "podcast_b.wav"),
    ("audiobook_ch1.txt", "denis", "audiobook_ch1.wav"),
    ("audiobook_ch2.txt", "denis", "audiobook_ch2.wav"),
    ("audiobook_ch3.txt", "denis", "audiobook_ch3.wav"),
    ("audiobook_ch4.txt", "denis", "audiobook_ch4.wav"),
]


def synth_one(voice_obj, text, out_path):
    audio_s = 0.0
    ta = time.time()
    with wave.open(out_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(voice_obj.config.sample_rate)
        for chunk in voice_obj.synthesize(text):
            wf.writeframes(chunk.audio_int16_bytes)
            audio_s += len(chunk.audio_int16_bytes) / 2 / voice_obj.config.sample_rate
    tb = time.time()
    return tb - ta, audio_s


def main():
    norm = json.load(open(NORM, encoding="utf-8"))
    from piper import PiperVoice

    voices = {}
    load_timing = {}
    timing = []
    if os.path.exists(TIMING):
        timing = json.load(open(TIMING, encoding="utf-8"))
    done = {t["файл_txt"] for t in timing}

    for fname, voice_name, out_name in PLAN:
        if fname in done:
            continue
        if voice_name not in voices:
            onnx = os.path.join(PIPER_DIR, f"ru_RU-{voice_name}-medium.onnx")
            cfg = os.path.join(PIPER_DIR, f"ru_RU-{voice_name}-medium.onnx.json")
            tl0 = time.time()
            voices[voice_name] = PiperVoice.load(onnx, config_path=cfg)
            tl1 = time.time()
            load_timing[voice_name] = round(tl1 - tl0, 3)
            print(f"ЗАГРУЗКА {voice_name}: {tl1-tl0:.3f} с", file=sys.stderr)

        text = norm[fname]["нормализованное"]
        out_path = os.path.join(OUTDIR, out_name)
        synth_s, audio_s = synth_one(voices[voice_name], text, out_path)
        rec = {
            "файл_txt": fname,
            "голос": voice_name,
            "файл_wav": os.path.relpath(out_path, HERE),
            "слов_нормализованных": norm[fname]["нормализованное_слов"],
            "синтез_с": round(synth_s, 4),
            "аудио_с": round(audio_s, 4),
            "rtf": round(synth_s / audio_s, 4) if audio_s else None,
        }
        timing.append(rec)
        with open(TIMING, "w", encoding="utf-8") as f:
            json.dump({"загрузка_модели_с": load_timing, "файлы": timing}, f, ensure_ascii=False, indent=1)
        print(f"{fname} ({voice_name}): синтез {synth_s:.3f} с, аудио {audio_s:.3f} с, RTF={rec['rtf']}", file=sys.stderr)

    print("ИТОГО готово:", len(timing), file=sys.stderr)


if __name__ == "__main__":
    main()
