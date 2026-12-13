#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 6 (Семинар 14, Фаза 0, issue #383): общие измерители для всех четырёх путей
(бесплатные модели шлюза, настоящие придыхания, пауза-как-замена, Polly-расчёт).
Переиспользует приём zamery-5/scene_render.py (ebur128_measure через ffmpeg) и
zamery-5/measure_f0.py (librosa.pyin для F0), не копирует код построчно, а
оформляет общим модулем, т.к. он нужен во всех путях этого замера, а не в одном
файле, как было в Замере 5.

Все функции возвращают простые числа/списки — ничего не взвешивается и не
сводится в один «балл живости»: по заданию числа должны быть измеренными и
читаемыми из файла, не изобретёнными коэффициентами.
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STEND = os.path.normpath(os.path.join(HERE, ".."))
FF = os.path.join(STEND, "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffmpeg")
FFPROBE = os.path.join(STEND, "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffprobe")


def run(cmd, note=""):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        print(f"FFMPEG FAIL ({note}): {' '.join(cmd)}\n{p.stderr[-1500:]}", file=sys.stderr)
        raise RuntimeError(f"ffmpeg failed: {note}")
    return p.stdout, p.stderr


def to_wav_mono(src_path, dst_wav, sr=48000):
    """Любой вход (mp3/wav/что угодно, что понимает ffmpeg) -> PCM16 mono WAV
    заданной частоты. Нужно, чтобы считать librosa/ebur128 на одинаковой основе
    независимо от исходного формата (бесплатные модели шлюза отдают mp3)."""
    run([FF, "-y", "-i", src_path, "-ac", "1", "-ar", str(sr), dst_wav], f"to_wav {src_path}")
    return dst_wav


def read_wav_mono(path):
    with wave.open(path, "rb") as wf:
        sr = wf.getframerate()
        n = wf.getnframes()
        raw = wf.readframes(n)
        sw = wf.getsampwidth()
        nch = wf.getnchannels()
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if nch > 1:
        data = data.reshape(-1, nch).mean(axis=1)
    return data, sr


def duration_s(wav_path):
    y, sr = read_wav_mono(wav_path)
    return len(y) / sr


def ebur128_lra(wav_path, note=""):
    """LRA (loudness range) и integrated loudness по ffmpeg ebur128 filter —
    тот же приём, что zamery-5/scene_render.py ebur128_measure, но с числовым
    парсингом LRA (там было только текстовое поле), т.к. этому замеру нужно
    именно число LRA для сравнения вариантов."""
    _, err = run([FF, "-y", "-i", wav_path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                 f"ebur128 {note}")
    summary = err[err.rfind("Summary:"):] if "Summary:" in err else err
    lra, integrated, peak = None, None, None
    for line in summary.splitlines():
        s = line.strip()
        if s.startswith("LRA:"):
            try:
                lra = float(s.split(":", 1)[1].strip().split()[0])
            except (ValueError, IndexError):
                pass
        if s.startswith("I:"):
            try:
                integrated = float(s.split(":", 1)[1].strip().split()[0])
            except (ValueError, IndexError):
                pass
        if s.startswith("Peak:"):
            try:
                peak = float(s.split(":", 1)[1].strip().split()[0])
            except (ValueError, IndexError):
                pass
    return {"LRA_LU": lra, "integrated_LUFS": integrated, "peak_dBFS": peak,
            "raw_tail": summary[-400:]}


def f0_stats(wav_path, plausible_range=(60.0, 400.0)):
    """Медиана и стандартное отклонение F0 (Гц) по вокализованным кадрам —
    тот же librosa.pyin, что zamery-5/measure_f0.py, но дополнительно считает
    std (нужен для «живости» — разброс тона внутри реплики), которого в
    Замере 5 не было.

    **Предел метода, измеренный в этом замере (Путь 3):** на файлах с
    длинными паузами `pyin` иногда помечает кадр внутри тишины как
    «вокализованный» с частотой на потолке диапазона поиска (999,24 Гц у
    113/402 кадров одного из вариантов Пути 3 — ни один голос Silero не
    синтезирует выше 241 Гц, см. БАЗА-РАЗМЕТКИ §6) — это артефакт измерителя
    на границе тишины, не свойство голоса. `std_f0_hz` считается ОБА раза:
    сырым (все вокализованные кадры) и по кадрам внутри `plausible_range`
    (голосовой диапазон человека с запасом) — расхождение между ними само по
    себе сигнал, что сырое число в этом файле нельзя брать без проверки."""
    import librosa
    y, sr = read_wav_mono(wav_path)
    if len(y) < sr * 0.2:
        return {"median_f0_hz": None, "std_f0_hz": None, "std_f0_hz_robust": None,
                "voiced_frames": 0, "total_frames": 0, "выброс_кадров_вне_диапазона": 0}
    f0, voiced_flag, voiced_probs = librosa.pyin(
        y, fmin=librosa.note_to_hz("C2"), fmax=librosa.note_to_hz("C6"), sr=sr)
    f0_voiced = f0[voiced_flag]
    f0_voiced = f0_voiced[~np.isnan(f0_voiced)]
    lo, hi = plausible_range
    plausible = f0_voiced[(f0_voiced >= lo) & (f0_voiced <= hi)]
    n_outlier = int(len(f0_voiced) - len(plausible))
    return {
        "median_f0_hz": round(float(np.median(f0_voiced)), 1) if len(f0_voiced) else None,
        "std_f0_hz": round(float(np.std(f0_voiced)), 1) if len(f0_voiced) else None,
        "std_f0_hz_robust": round(float(np.std(plausible)), 1) if len(plausible) else None,
        "voiced_frames": int(voiced_flag.sum()),
        "total_frames": int(len(voiced_flag)),
        "выброс_кадров_вне_диапазона": n_outlier,
    }


def spectral_centroid_median(wav_path):
    import librosa
    y, sr = read_wav_mono(wav_path)
    if len(y) < sr * 0.05:
        return None
    sc = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
    return round(float(np.median(sc)), 1)


def silencedetect_pauses(wav_path, noise_db=-35, min_dur=0.08):
    """Список внутренних пауз (начало, конец, длительность) через ffmpeg
    silencedetect — тот же фильтр, что упомянут в БАЗЕ-РАЗМЕТКИ §3 (там
    использовался этот же подход для подсчёта межфразовых пауз в Замере 4)."""
    _, err = run([FF, "-y", "-i", wav_path, "-af",
                  f"silencedetect=noise={noise_db}dB:d={min_dur}", "-f", "null", "-"],
                 f"silencedetect {wav_path}")
    starts, ends = [], []
    for line in err.splitlines():
        s = line.strip()
        if "silence_start:" in s:
            try:
                starts.append(float(s.split("silence_start:")[1].strip().split()[0]))
            except (ValueError, IndexError):
                pass
        if "silence_end:" in s:
            try:
                ends.append(float(s.split("silence_end:")[1].split("|")[0].strip()))
            except (ValueError, IndexError):
                pass
    n = min(len(starts), len(ends))
    pauses = [round(ends[i] - starts[i], 3) for i in range(n)]
    return {"count": len(pauses), "durations_s": pauses,
            "mean_s": round(float(np.mean(pauses)), 3) if pauses else None}


def save_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    print(f"-> {path}", file=sys.stderr)
