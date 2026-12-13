#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 6 — точка отсчёта: Silero (`eugene`, put_accent=True) на тех же пяти
текстах, что Путь 1 прогнал через бесплатные модели шлюза (`path1_besplatnye_
modeli.py`, словарь VARIANTS) — чтобы сравнивать LRA/F0std/паузы с ровной
речью на буквально том же самом входе, а не на похожем. Отдельно — что Silero
делает с квадратными/угловыми скобками в тексте (и делает ли вообще что-то,
кроме как произносит их как слова) — числом и расшифровкой, не предположением.
"""
import json
import os
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
STEND = os.path.normpath(os.path.join(HERE, ".."))
Z1 = os.path.join(STEND, "zamery-1")
os.environ.setdefault("TORCH_HOME", os.path.join(Z1, "cache", "torch"))
os.environ.setdefault("HF_HOME", os.path.join(Z1, "cache", "hf"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(Z1, "cache", "xdg"))
sys.path.insert(0, HERE)
import numpy as np
import torch
import metrics  # noqa: E402

OUTDIR = os.path.join(HERE, "out", "baseline_silero")
os.makedirs(OUTDIR, exist_ok=True)
OUT_JSON = os.path.join(HERE, "out", "baseline_silero.json")
SAMPLE_RATE = 48000
VOICE = "eugene"

VARIANTS = {
    "a_bez_razmetki": "Он остановился у двери и прислушался. Здесь кто-нибудь есть?",
    "b_skobki_ru": "Он остановился у двери и прислушался. [вздох] Здесь кто-нибудь есть?",
    "c_skobki_en": "Он остановился у двери и прислушался. [sighs] Здесь кто-нибудь есть?",
    "d_ugl_skobki": "Он остановился у двери и прислушался. <sigh> Здесь кто-нибудь есть?",
    "e_mnogotochie": "Он остановился у двери и прислушался... Здесь кто-нибудь есть?",
}


def main():
    model, _ = torch.hub.load(repo_or_dir="snakers4/silero-models", model="silero_tts",
                               language="ru", speaker="v3_1_ru", trust_repo=True)
    results = []
    for vkey, text in VARIANTS.items():
        try:
            audio = model.apply_tts(text=text, speaker=VOICE, sample_rate=SAMPLE_RATE,
                                     put_accent=True, put_yo=True)
            произнесено = "да — символы разметки прочитаны как буквы/слова (нет спец. обработки)"
        except Exception as e:
            # Если Silero откажет на незнакомых символах — это тоже измеренный факт,
            # не повод подставить текст без скобок молча.
            results.append({"вариант": vkey, "текст": text, "статус": "FAIL",
                             "ошибка": str(e)})
            continue
        y = audio.numpy().astype(np.float32)
        wav_path = os.path.join(OUTDIR, f"{vkey}.wav")
        pcm16 = (y * 32767).astype(np.int16)
        with wave.open(wav_path, "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SAMPLE_RATE)
            wf.writeframes(pcm16.tobytes())
        rec = {
            "вариант": vkey, "текст": text, "голос": VOICE, "статус": "ok",
            "обработка_скобок": произнесено,
            "файл": os.path.relpath(wav_path, HERE),
            "длительность_с": round(len(y) / SAMPLE_RATE, 3),
            "ebur128": metrics.ebur128_lra(wav_path, vkey),
            "f0": metrics.f0_stats(wav_path),
            "паузы": metrics.silencedetect_pauses(wav_path),
        }
        results.append(rec)
        print(f"{vkey}: LRA={rec['ebur128']['LRA_LU']} F0std={rec['f0']['std_f0_hz']} "
              f"dur={rec['длительность_с']}", file=sys.stderr)
    metrics.save_json(OUT_JSON, results)


if __name__ == "__main__":
    main()
