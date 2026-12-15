#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 9: рендер точки отсчёта на стенде — Silero v3_1_ru и Piper (4 русских
голоса), один и тот же текст `frazy.json`.

ПОВТОРНЫЙ ПРОГОН ДЕЛАЕТСЯ НАМЕРЕННО, даже для этих двух движков: Замер 6
измерил, что у бесплатных моделей шлюза один и тот же вход даёт разный выход,
и из этого следует требование показывать собственный шум движка. У Silero и
Piper он ожидается нулевым (Замер 5 §6 поймал побитово совпадающие файлы) —
но «ожидается» и «измерено» разные вещи, поэтому каждый вход синтезируется
дважды и сверяется sha256.

Запуск: python3 render_stend.py   (из каталога zamery-9)
"""
import json
import os
import sys
import time
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STEND = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import metriki  # noqa: E402

FRAZY = json.load(open(os.path.join(HERE, "frazy.json"), encoding="utf-8"))["фразы"]
OUT_WAV = os.path.join(HERE, "out", "wav")
OUT_JSON = os.path.join(HERE, "out", "render_stend.json")
os.makedirs(OUT_WAV, exist_ok=True)

SILERO_GOLOSA = ["eugene", "kseniya"]     # мужской (точка отсчёта Замера 6) + женский
PIPER_GOLOSA = ["ru_RU-denis-medium", "ru_RU-dmitri-medium",
                "ru_RU-irina-medium", "ru_RU-ruslan-medium"]
PROGONOV = 2                               # собственный шум движка


def zapisat_wav(path, audio_f32, sr):
    pcm = (np.clip(audio_f32, -1.0, 1.0) * 32767).astype("<i2")
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def render_silero(zapisi):
    import torch
    os.environ.setdefault("HF_HOME", os.path.join(STEND, "silero", "cache", "hf"))
    torch.hub.set_dir(os.path.join(STEND, "silero", "cache", "torchhub")
                      if os.path.isdir(os.path.join(STEND, "silero", "cache", "torchhub"))
                      else torch.hub.get_dir())
    t0 = time.time()
    model, _ = torch.hub.load(repo_or_dir="snakers4/silero-models", model="silero_tts",
                              language="ru", speaker="v3_1_ru", trust_repo=True)
    print(f"Silero загружен за {time.time()-t0:.1f} с", file=sys.stderr)
    sr = 48000
    for golos in SILERO_GOLOSA:
        for fr in FRAZY:
            for progon in range(1, PROGONOV + 1):
                name = f"silero_{golos}__{fr['ключ']}__p{progon}.wav"
                path = os.path.join(OUT_WAV, name)
                if os.path.exists(path):
                    print(f"skip {name}", file=sys.stderr)
                else:
                    ta = time.time()
                    audio = model.apply_tts(text=fr["текст"], speaker=golos, sample_rate=sr)
                    wall = time.time() - ta
                    zapisat_wav(path, audio.numpy(), sr)
                    print(f"{name}: {wall:.2f} с", file=sys.stderr)
                zapisi.append({"движок": "silero_v3_1_ru", "голос": golos,
                               "фраза": fr["ключ"], "прогон": progon,
                               "файл": os.path.relpath(path, HERE),
                               "sha256": metriki.sha256(path)})


def render_piper(zapisi):
    sys.path.insert(0, os.path.join(STEND, "piper"))
    from piper import PiperVoice
    for golos in PIPER_GOLOSA:
        onnx = os.path.join(STEND, "piper", "voices", golos + ".onnx")
        cfg = onnx + ".json"
        if not os.path.exists(onnx):
            print(f"НЕТ голоса {golos} — пропуск", file=sys.stderr)
            continue
        voice = PiperVoice.load(onnx, config_path=cfg)
        for fr in FRAZY:
            for progon in range(1, PROGONOV + 1):
                name = f"piper_{golos.replace('ru_RU-','').replace('-medium','')}__{fr['ключ']}__p{progon}.wav"
                path = os.path.join(OUT_WAV, name)
                if os.path.exists(path):
                    print(f"skip {name}", file=sys.stderr)
                else:
                    ta = time.time()
                    with wave.open(path, "wb") as wf:
                        wf.setnchannels(1)
                        wf.setsampwidth(2)
                        wf.setframerate(voice.config.sample_rate)
                        for chunk in voice.synthesize(fr["текст"]):
                            wf.writeframes(chunk.audio_int16_bytes)
                    print(f"{name}: {time.time()-ta:.2f} с", file=sys.stderr)
                zapisi.append({"движок": "piper", "голос": golos,
                               "фраза": fr["ключ"], "прогон": progon,
                               "файл": os.path.relpath(path, HERE),
                               "sha256": metriki.sha256(path)})


def main():
    zapisi = []
    try:
        render_silero(zapisi)
    except Exception as e:  # noqa: BLE001
        zapisi.append({"движок": "silero_v3_1_ru", "статус": "FAIL",
                       "ошибка": f"{type(e).__name__}: {e}"})
        print(f"SILERO FAIL: {e}", file=sys.stderr)
    try:
        render_piper(zapisi)
    except Exception as e:  # noqa: BLE001
        zapisi.append({"движок": "piper", "статус": "FAIL",
                       "ошибка": f"{type(e).__name__}: {e}"})
        print(f"PIPER FAIL: {e}", file=sys.stderr)
    metriki.save_json(OUT_JSON, zapisi)


if __name__ == "__main__":
    main()
