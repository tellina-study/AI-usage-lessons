"""Минимальная проверка AudioSeal (3с) — вторая страховка на случай крайней загрузки
стенда: если даже 15с-прогон не успевает, этот даёт хотя бы факт embed+detect на чём-то."""
import json, os, subprocess, sys, time, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FF = os.path.join(HERE, "..", "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffmpeg")
OUT = os.path.join(HERE, "out")
VYPUSK = os.path.join(HERE, "vypusk")


def load_wav_mono16k(path):
    with wave.open(path, "rb") as wf:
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
    t_start = time.time()
    src_mp3 = os.path.join(VYPUSK, "podkast-zamer4.mp3")
    wav16 = os.path.join(OUT, "seal_mini_16k.wav")
    subprocess.run([FF, "-y", "-i", src_mp3, "-t", "3", "-ar", "16000", "-ac", "1", wav16],
                   capture_output=True)
    print(f"ресэмпл 3с: {time.time()-t_start:.2f}с", file=sys.stderr)

    import torch
    from audioseal import AudioSeal
    t0 = time.time()
    generator = AudioSeal.load_generator("audioseal_wm_16bits")
    detector = AudioSeal.load_detector("audioseal_detector_16bits")
    print(f"модели загружены: {time.time()-t0:.2f}с", file=sys.stderr)

    data = load_wav_mono16k(wav16)
    wav_t = torch.from_numpy(data).unsqueeze(0).unsqueeze(0)
    t0 = time.time()
    with torch.no_grad():
        watermark = generator.get_watermark(wav_t, sample_rate=16000)
        watermarked = wav_t + watermark
    t_embed = time.time() - t0
    print(f"встраивание (3с аудио): {t_embed:.2f}с", file=sys.stderr)

    wm_path = os.path.join(OUT, "seal_mini_wm.wav")
    save_wav_mono16k(wm_path, watermarked.squeeze(0).squeeze(0).numpy())

    t0 = time.time()
    with torch.no_grad():
        result, _ = detector.detect_watermark(watermarked, sample_rate=16000)
    t_detect = time.time() - t0
    score_clean = float(result)
    print(f"детекция чистого: {t_detect:.2f}с score={score_clean:.4f}", file=sys.stderr)

    # mp3 128k перекодирование и детекция
    wm_mp3 = os.path.join(OUT, "seal_mini.mp3")
    subprocess.run([FF, "-y", "-i", wm_path, "-c:a", "libmp3lame", "-b:a", "128k", wm_mp3], capture_output=True)
    wm_back = os.path.join(OUT, "seal_mini_back.wav")
    subprocess.run([FF, "-y", "-i", wm_mp3, "-ar", "16000", "-ac", "1", wm_back], capture_output=True)
    d2 = load_wav_mono16k(wm_back)
    w2 = torch.from_numpy(d2).unsqueeze(0).unsqueeze(0)
    t0 = time.time()
    with torch.no_grad():
        result2, _ = detector.detect_watermark(w2, sample_rate=16000)
    t_detect2 = time.time() - t0
    score_mp3 = float(result2)
    print(f"детекция после mp3 128k: {t_detect2:.2f}с score={score_mp3:.4f}", file=sys.stderr)

    report = {
        "длительность_пробы_с": 3,
        "время_встраивания_с": round(t_embed, 3),
        "detect_score_чистый": score_clean,
        "detect_score_после_mp3_128k": score_mp3,
        "время_всего_с": round(time.time() - t_start, 2),
        "примечание": "МИНИМАЛЬНЫЙ прогон (3с) — третья страховка под крайней загрузкой стенда; см. audioseal_quick_report.json (15с) и audioseal_report.json (полный 180с), если успели завершиться",
    }
    with open(os.path.join(OUT, "audioseal_mini_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False, indent=1), file=sys.stderr)


if __name__ == "__main__":
    main()
