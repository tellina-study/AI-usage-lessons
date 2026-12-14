"""
AudioSeal (Meta, MIT) на выпуске подкаста: встраивание водяного знака, обнаружение на
чистом файле, выживание после (а) перекодирования в mp3 128kbps, (б) повторного
двухпроходного loudnorm. 16кГц моно, ресэмплинг — ffmpeg.

Переписано без torchaudio.load/save (известная ловушка [#383-2]: torchaudio на этом
стенде тянет torchcodec, а тот линкуется на СИСТЕМНЫЕ shared-библиотеки ffmpeg
(libavutil.so.56), которых нет без root — наша статическая сборка ffmpeg не даёт .so).
WAV читается/пишется стандартным модулем `wave`, тензоры собираются вручную.
"""
import json
import os
import subprocess
import sys
import time
import wave as wavemod

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FF = os.path.join(HERE, "..", "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffmpeg")
OUT = os.path.join(HERE, "out")
VYPUSK = os.path.join(HERE, "vypusk")

timing = []


def ff(cmd, label):
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True)
    t1 = time.time()
    timing.append({"шаг": label, "время_с": round(t1 - t0, 3), "код": r.returncode})
    print(f"[{label}] код={r.returncode} время={t1-t0:.2f}с", file=sys.stderr)
    if r.returncode != 0:
        print(r.stderr[-1500:], file=sys.stderr)
    return r


def load_wav_mono16k(path):
    with wavemod.open(path, "rb") as wf:
        assert wf.getframerate() == 16000, f"{path}: ожидался 16000 Гц, получено {wf.getframerate()}"
        assert wf.getsampwidth() == 2, "ожидался 16-бит PCM"
        n = wf.getnframes()
        raw = wf.readframes(n)
        ch = wf.getnchannels()
    data = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        data = data.reshape(-1, ch).mean(axis=1)
    return data  # (T,) float32 в [-1, 1]


def save_wav_mono16k(path, data):
    data = np.clip(data, -1.0, 1.0)
    pcm = (data * 32767.0).astype("<i2")
    with wavemod.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(pcm.tobytes())


def main():
    import torch
    from audioseal import AudioSeal

    t0 = time.time()
    generator = AudioSeal.load_generator("audioseal_wm_16bits")
    detector = AudioSeal.load_detector("audioseal_detector_16bits")
    t1 = time.time()
    timing.append({"шаг": "загрузка generator+detector AudioSeal", "время_с": round(t1 - t0, 3)})
    print(f"AudioSeal загружен: {t1-t0:.3f} с", file=sys.stderr)

    src_mp3 = os.path.join(VYPUSK, "podkast-zamer4.mp3")
    wav16 = os.path.join(OUT, "seal_src_16k.wav")
    ff([FF, "-y", "-i", src_mp3, "-ar", "16000", "-ac", "1", wav16], "ресэмпл подкаста в 16к моно")

    data = load_wav_mono16k(wav16)
    wav_t = torch.from_numpy(data).unsqueeze(0).unsqueeze(0)  # (1,1,T)

    t0 = time.time()
    with torch.no_grad():
        watermark = generator.get_watermark(wav_t, sample_rate=16000)
        watermarked = wav_t + watermark
    t1 = time.time()
    timing.append({"шаг": "встраивание водяного знака", "время_с": round(t1 - t0, 3)})
    print(f"встраивание: {t1-t0:.3f} с", file=sys.stderr)

    wm_path = os.path.join(OUT, "seal_watermarked_16k.wav")
    save_wav_mono16k(wm_path, watermarked.squeeze(0).squeeze(0).numpy())

    def detect(path, label):
        d = load_wav_mono16k(path)
        w = torch.from_numpy(d).unsqueeze(0).unsqueeze(0)
        t0 = time.time()
        with torch.no_grad():
            result, message = detector.detect_watermark(w, sample_rate=16000)
        t1 = time.time()
        timing.append({"шаг": f"детекция: {label}", "время_с": round(t1 - t0, 3)})
        print(f"[детекция: {label}] score={float(result):.4f} время={t1-t0:.2f}с", file=sys.stderr)
        return float(result)

    report = {}
    report["detect_score_чистый_watermarked"] = detect(wm_path, "чистый watermarked")
    report["detect_score_без_знака_контроль"] = detect(wav16, "без знака (контроль)")

    wm_mp3 = os.path.join(OUT, "seal_watermarked.mp3")
    ff([FF, "-y", "-i", wm_path, "-c:a", "libmp3lame", "-b:a", "128k", wm_mp3], "перекодирование watermarked -> mp3 128k")
    wm_mp3_back = os.path.join(OUT, "seal_watermarked_mp3_back16k.wav")
    ff([FF, "-y", "-i", wm_mp3, "-ar", "16000", "-ac", "1", wm_mp3_back], "mp3 128k -> wav 16k обратно")
    report["detect_score_после_mp3_128k"] = detect(wm_mp3_back, "после mp3 128k")

    # более жёсткая проверка: mp3 64k (ниже типичного подкастового битрейта)
    wm_mp3_64 = os.path.join(OUT, "seal_watermarked_64k.mp3")
    ff([FF, "-y", "-i", wm_path, "-c:a", "libmp3lame", "-b:a", "64k", wm_mp3_64], "перекодирование watermarked -> mp3 64k (жёстче)")
    wm_mp3_64_back = os.path.join(OUT, "seal_watermarked_64k_back16k.wav")
    ff([FF, "-y", "-i", wm_mp3_64, "-ar", "16000", "-ac", "1", wm_mp3_64_back], "mp3 64k -> wav 16k обратно")
    report["detect_score_после_mp3_64k"] = detect(wm_mp3_64_back, "после mp3 64k")

    import re
    r1 = ff([FF, "-i", wm_path, "-af", "loudnorm=I=-16:TP=-1:LRA=11:print_format=json", "-f", "null", "-"],
            "loudnorm проход1 на watermarked")
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r1.stderr, re.S)
    meas = json.loads(m.group(0))
    wm_loudnorm = os.path.join(OUT, "seal_watermarked_loudnorm16k.wav")
    ff([FF, "-y", "-i", wm_path, "-af",
        (f"loudnorm=I=-16:TP=-1:LRA=11:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:"
         f"measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:linear=true"),
        "-ar", "16000", wm_loudnorm], "loudnorm проход2 на watermarked")
    report["detect_score_после_loudnorm"] = detect(wm_loudnorm, "после повторного loudnorm")

    report["детектор_модель"] = "audioseal_detector_16bits (Meta, MIT)"
    report["порог_обычно_используемый_в_демо_audioseal"] = 0.5
    report["интерпретация"] = (
        "result — средняя по времени вероятность присутствия знака по версии детектора AudioSeal "
        "(0..1). Выше порога ~0.5 — знак читается уверенно; падение после перекодирования/"
        "нормализации измеряет хрупкость практики, а не наше суждение о ней."
    )
    with open(os.path.join(OUT, "audioseal_report.json"), "w", encoding="utf-8") as f:
        json.dump({"результаты": report, "тайминг": timing}, f, ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False, indent=1), file=sys.stderr)


if __name__ == "__main__":
    main()
