"""
Пересъём состояния (б) для Piper БЕЗ знаков ударения RUAccent — находка координатора:
Piper не понимает знак `+`, читает его как слово «плюс» / ломает фонемизацию. Текст без
`+` — это поле `runorm` из out/norm.json (RUNorm уже применён, RUAccent — нет).
Пишет в out/b_piper_bez_plus/, не трогая исходный (испорченный) out/b_piper/.
"""
import json, os, sys, time, wave

HERE = os.path.dirname(os.path.abspath(__file__))
KORPUS = os.path.join(HERE, "korpus.json")
NORM = os.path.join(HERE, "out", "norm.json")
OUTDIR = os.path.join(HERE, "out", "b_piper_bez_plus")
TIMING = os.path.join(HERE, "out", "piper_bez_plus_timing.json")
os.makedirs(OUTDIR, exist_ok=True)

def main():
    corpus = json.load(open(KORPUS, encoding="utf-8"))
    norm = {r["номер"]: r for r in json.load(open(NORM, encoding="utf-8"))}
    from piper import PiperVoice
    voice = PiperVoice.load(
        os.path.join(HERE, "..", "piper", "voices", "ru_RU-denis-medium.onnx"),
        config_path=os.path.join(HERE, "..", "piper", "voices", "ru_RU-denis-medium.onnx.json"),
    )
    timing = json.load(open(TIMING, encoding="utf-8")) if os.path.exists(TIMING) else []
    done = {t["номер"] for t in timing}
    for entry in corpus:
        n = entry["номер"]
        if n in done:
            continue
        text = norm[n]["runorm"]  # RUNorm без RUAccent, без знака +
        assert "+" not in text
        out_path = os.path.join(OUTDIR, f"{n:03d}_b_norm_bez_plus.wav")
        ta = time.time()
        audio_s = 0.0
        with wave.open(out_path, "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(voice.config.sample_rate)
            for chunk in voice.synthesize(text):
                wf.writeframes(chunk.audio_int16_bytes)
                audio_s += len(chunk.audio_int16_bytes) / 2 / voice.config.sample_rate
        tb = time.time()
        rec = {"номер": n, "синтез_с": round(tb-ta,4), "аудио_с": round(audio_s,4),
               "rtf": round((tb-ta)/audio_s,4) if audio_s else None,
               "файл": os.path.relpath(out_path, HERE)}
        timing.append(rec)
        with open(TIMING, "w", encoding="utf-8") as f:
            json.dump(timing, f, ensure_ascii=False, indent=1)
        print(f"{n:03d}: синтез={tb-ta:.3f}с аудио={audio_s:.3f}с rtf={rec['rtf']}", file=sys.stderr)
    print(f"ИТОГО: {len(timing)}", file=sys.stderr)

if __name__ == "__main__":
    main()
