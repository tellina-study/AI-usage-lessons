#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 6, Путь 3 (issue #383): проверяет, меняет ли ОСМЫСЛЕННАЯ расстановка пауз
разной длины (короче на запятых, длиннее перед точками, ещё длиннее перед
важным словом) измеримые признаки живости против РОВНОЙ речи (одна и та же
длина паузы везде) — на одном и том же тексте/голосе Silero, разница только в
значениях `<break time>`.

Текст — пять клауз с запятыми и финальной важной фразой (специально построен
для этого замера, не выдернут из материала курса — здесь предмет пробы сама
расстановка пауз, не содержание).

Запуск: `python3 path3_pauza_kak_zhivost.py` из zamery-6.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STEND = os.path.normpath(os.path.join(HERE, ".."))
Z1 = os.path.join(STEND, "zamery-1")
os.environ.setdefault("TORCH_HOME", os.path.join(Z1, "cache", "torch"))
os.environ.setdefault("HF_HOME", os.path.join(Z1, "cache", "hf"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(Z1, "cache", "xdg"))
sys.path.insert(0, HERE)
import numpy as np
import torch
import wave
import metrics  # noqa: E402

OUTDIR = os.path.join(HERE, "out", "path3_pauzy")
os.makedirs(OUTDIR, exist_ok=True)
OUT_JSON = os.path.join(HERE, "out", "path3_pauza_kak_zhivost.json")
SAMPLE_RATE = 48000
VOICE = "eugene"

# Пять клауз одного и того же смысла, последняя — важная (по заданию
# "перед важным — длиннее").
CLAUSES = [
    "Мы прочитали все отчёты",
    "сверили цифры",
    "и честно говоря ничего нового не нашли",
    "но через час пришёл новый отчёт",
    "и в нём была ошибка в самом начале расчёта",
]

# Вариант А: ровная речь — одна и та же пауза после каждой клаузы.
FLAT_MS = [300, 300, 300, 300, 0]
# Вариант Б: осмысленная расстановка — короче на внутренних запятых
# (клаузы 1-2 внутри первого предложения), длиннее перед точкой (клауза 3->4
# граница предложений), и заметно длиннее перед важной последней клаузой.
MEANINGFUL_MS = [150, 200, 700, 900, 0]


def build_ssml(clauses, pauses_ms):
    body = "".join(f"{c}.<break time=\"{p}ms\"/> " if p else f"{c}."
                    for c, p in zip(clauses, pauses_ms))
    return f'<speak><prosody rate="medium" pitch="medium">{body}</prosody></speak>'


def write_wav(path, y, sr=SAMPLE_RATE):
    pcm16 = (y * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def main():
    model, _ = torch.hub.load(repo_or_dir="snakers4/silero-models", model="silero_tts",
                               language="ru", speaker="v3_1_ru", trust_repo=True)
    results = []
    for label, pauses in (("a_rovnaya_300ms_vezde", FLAT_MS),
                           ("b_osmyslennaya_korotkie_dlinnye", MEANINGFUL_MS)):
        ssml = build_ssml(CLAUSES, pauses)
        audio = model.apply_tts(ssml_text=ssml, speaker=VOICE, sample_rate=SAMPLE_RATE)
        y = audio.numpy().astype(np.float32)
        wav_path = os.path.join(OUTDIR, f"{label}.wav")
        write_wav(wav_path, y)
        rec = {
            "вариант": label,
            "паузы_заданные_мс": pauses,
            "ssml": ssml,
            "длительность_с": round(len(y) / SAMPLE_RATE, 3),
            "ebur128": metrics.ebur128_lra(wav_path, label),
            "f0": metrics.f0_stats(wav_path),
            "паузы_измеренные_silencedetect": metrics.silencedetect_pauses(wav_path, noise_db=-35, min_dur=0.05),
            "файл": os.path.relpath(wav_path, HERE),
        }
        results.append(rec)
        print(f"{label}: dur={rec['длительность_с']} LRA={rec['ebur128']['LRA_LU']} "
              f"F0std={rec['f0']['std_f0_hz']} паузы={rec['паузы_измеренные_silencedetect']['count']}",
              file=sys.stderr)
    metrics.save_json(OUT_JSON, results)


if __name__ == "__main__":
    main()
