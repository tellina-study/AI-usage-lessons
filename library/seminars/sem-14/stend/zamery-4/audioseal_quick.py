"""Быстрая версия AudioSeal-проверки на КОРОТКОМ фрагменте (первые 15с подкаста) —
страховочный прогон на случай, если полный 180-секундный прогон (audioseal_check.py)
не успевает завершиться под текущей нагрузкой стенда. Та же методика, меньший объём."""
import json, os, subprocess, sys, time, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FF = os.path.join(HERE, "..", "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffmpeg")
OUT = os.path.join(HERE, "out")
VYPUSK = os.path.join(HERE, "vypusk")


def ffrun(cmd, label, timing):
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True)
    t1 = time.time()
    timing.append({"шаг": label, "время_с": round(t1 - t0, 3), "код": r.returncode})
    print(f"[{label}] код={r.returncode} время={t1-t0:.2f}с", file=sys.stderr)
    return r


def load_wav_mono16k(path):
    with wave.open(path, "rb") as wf:
        assert wf.getframerate() == 16000
        n = wf.getnframes()
        raw = wf.readframes(n)
        ch = wf.getnchannels()
    data = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        data = data.reshape(-1, ch).mean(axis=1)
    return data


def save_wav_mono16k(path, data):
    data = np.clip(data, -1.0, 1.0)
    pcm = (data * 32767.0).astype("<i2")
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(16000)
        wf.writeframes(pcm.tobytes())


def main():
    import torch
    from audioseal import AudioSeal

    timing = []
    t0 = time.time()
    generator = AudioSeal.load_generator("audioseal_wm_16bits")
    detector = AudioSeal.load_detector("audioseal_detector_16bits")
    t1 = time.time()
    timing.append({"шаг": "загрузка generator+detector", "время_с": round(t1 - t0, 3)})

    src_mp3 = os.path.join(VYPUSK, "podkast-zamer4.mp3")
    wav16 = os.path.join(OUT, "seal_quick_src_16k.wav")
    ffrun([FF, "-y", "-i", src_mp3, "-t", "15", "-ar", "16000", "-ac", "1", wav16], "обрезка 15с + ресэмпл 16к", timing)

    data = load_wav_mono16k(wav16)
    wav_t = torch.from_numpy(data).unsqueeze(0).unsqueeze(0)

    t0 = time.time()
    with torch.no_grad():
        watermark = generator.get_watermark(wav_t, sample_rate=16000)
        watermarked = wav_t + watermark
    t1 = time.time()
    timing.append({"шаг": "встраивание (15с)", "время_с": round(t1 - t0, 3)})

    wm_path = os.path.join(OUT, "seal_quick_watermarked.wav")
    save_wav_mono16k(wm_path, watermarked.squeeze(0).squeeze(0).numpy())

    def detect(path, label):
        d = load_wav_mono16k(path)
        w = torch.from_numpy(d).unsqueeze(0).unsqueeze(0)
        t0 = time.time()
        with torch.no_grad():
            result, _ = detector.detect_watermark(w, sample_rate=16000)
        t1 = time.time()
        timing.append({"шаг": f"детекция: {label}", "время_с": round(t1 - t0, 3)})
        return float(result)

    report = {}
    report["detect_score_чистый"] = detect(wm_path, "чистый")
    report["detect_score_контроль_без_знака"] = detect(wav16, "контроль")

    wm_mp3 = os.path.join(OUT, "seal_quick_wm.mp3")
    ffrun([FF, "-y", "-i", wm_path, "-c:a", "libmp3lame", "-b:a", "128k", wm_mp3], "mp3 128k", timing)
    wm_back = os.path.join(OUT, "seal_quick_wm_back.wav")
    ffrun([FF, "-y", "-i", wm_mp3, "-ar", "16000", "-ac", "1", wm_back], "mp3->wav", timing)
    report["detect_score_после_mp3_128k"] = detect(wm_back, "после mp3 128k")

    report["_примечание"] = "СТРАХОВОЧНЫЙ прогон на 15с фрагменте, не на полном выпуске — см. audioseal_report.json для полного 180с прогона, если он успел завершиться"
    with open(os.path.join(OUT, "audioseal_quick_report.json"), "w", encoding="utf-8") as f:
        json.dump({"результаты": report, "тайминг": timing}, f, ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False, indent=1), file=sys.stderr)


if __name__ == "__main__":
    main()
