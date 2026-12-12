"""Пересинтез audiobook_ch2 (после добавления абзаца вендоров — длина аудиокниги)."""
import json, os, sys, time, wave

HERE = os.path.dirname(os.path.abspath(__file__))
NORM = os.path.join(HERE, "out", "norm.json")
PIPER_DIR = os.path.join(HERE, "..", "piper", "voices")
OUTDIR = os.path.join(HERE, "out", "synth")

norm = json.load(open(NORM, encoding="utf-8"))
text = norm["audiobook_ch2.txt"]["нормализованное"]

from piper import PiperVoice
t0 = time.time()
voice = PiperVoice.load(os.path.join(PIPER_DIR, "ru_RU-denis-medium.onnx"),
                         config_path=os.path.join(PIPER_DIR, "ru_RU-denis-medium.onnx.json"))
t1 = time.time()
print(f"ЗАГРУЗКА denis: {t1-t0:.3f} с", file=sys.stderr)

out_path = os.path.join(OUTDIR, "audiobook_ch2.wav")
audio_s = 0.0
ta = time.time()
with wave.open(out_path, "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(voice.config.sample_rate)
    for chunk in voice.synthesize(text):
        wf.writeframes(chunk.audio_int16_bytes)
        audio_s += len(chunk.audio_int16_bytes) / 2 / voice.config.sample_rate
tb = time.time()
print(f"ch2 пересинтезирован: синтез {tb-ta:.3f} с, аудио {audio_s:.3f} с, RTF={ (tb-ta)/audio_s if audio_s else None }", file=sys.stderr)

timing_path = os.path.join(HERE, "out", "synth_timing.json")
timing = json.load(open(timing_path, encoding="utf-8"))
for rec in timing["файлы"]:
    if rec["файл_txt"] == "audiobook_ch2.txt":
        rec["слов_нормализованных"] = norm["audiobook_ch2.txt"]["нормализованное_слов"]
        rec["синтез_с"] = round(tb - ta, 4)
        rec["аудио_с"] = round(audio_s, 4)
        rec["rtf"] = round((tb - ta) / audio_s, 4) if audio_s else None
        rec["примечание"] = "пересинтез после добавления абзаца о тарифах вендоров (длина аудиокниги)"
json.dump(timing, open(timing_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("timing обновлён", file=sys.stderr)
