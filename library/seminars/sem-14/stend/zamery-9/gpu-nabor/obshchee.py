#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Переносимый набор Замера 9: общая обвязка для всех движков.

Здесь нет ни одной модели — только то, что одинаково для всех: чтение текста,
имена выходных файлов (ТЕ ЖЕ, что на стенде, иначе числа не лягут в одну
таблицу), опрос видеопамяти, запись WAV, честный пропуск модели, которая не
влезла или не установилась.
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WAVDIR = os.path.join(HERE, "out", "wav")
PROGONOV = int(os.environ.get("PROGONOV", "3"))

# Опорный отрывок: настоящий человеческий русский голос, общественное достояние
# (LibriVox). Паспорт происхождения — opornyj_otryvok/proishozhdenie.json,
# ставится скриптом установки. Нужен только тем движкам, которые без образца
# не работают вовсе.
OPORNYJ_24K = os.path.join(HERE, "opornyj_otryvok", "opornyj_ru_muzh_24k.wav")
OPORNYJ_48K = os.path.join(HERE, "opornyj_otryvok", "opornyj_ru_muzh_48k.wav")


def frazy():
    with open(os.path.join(HERE, "frazy.json"), encoding="utf-8") as f:
        return json.load(f)["фразы"]


def imya(dvizhok, fraza_kluch, progon):
    """Имя файла — единственный договор между этим набором и сводной таблицей
    стенда. Менять нельзя: izmerit_vse.py разбирает движок/фразу/прогон именно
    из имени."""
    return f"{dvizhok}__{fraza_kluch}__p{progon}.wav"


def put_wav(dvizhok, fraza_kluch, progon):
    os.makedirs(WAVDIR, exist_ok=True)
    return os.path.join(WAVDIR, imya(dvizhok, fraza_kluch, progon))


def zapisat_wav(path, audio, sr):
    """audio — одномерный float32/float64 в диапазоне примерно [-1, 1]."""
    a = np.asarray(audio, dtype=np.float64).reshape(-1)
    pik = float(np.max(np.abs(a))) if a.size else 0.0
    if pik > 1.0:                      # некоторые модели отдают не нормированное
        a = a / pik
    pcm = (np.clip(a, -1.0, 1.0) * 32767).astype("<i2")
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(int(sr))
        wf.writeframes(pcm.tobytes())


# --- видеопамять ----------------------------------------------------------

def vram_vsego_gb():
    """Сколько видеопамяти есть всего, ГБ. None — видеокарты не видно."""
    try:
        import torch
        if torch.cuda.is_available():
            return round(torch.cuda.get_device_properties(0).total_memory / 1024**3, 2)
    except Exception:  # noqa: BLE001
        pass
    try:
        p = subprocess.run(["nvidia-smi", "--query-gpu=memory.total",
                            "--format=csv,noheader,nounits"],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           text=True, timeout=20)
        if p.returncode == 0 and p.stdout.strip():
            return round(float(p.stdout.strip().splitlines()[0]) / 1024, 2)
    except Exception:  # noqa: BLE001
        pass
    return None


def vram_zanyato_gb():
    try:
        import torch
        if torch.cuda.is_available():
            return round(torch.cuda.max_memory_allocated(0) / 1024**3, 2)
    except Exception:  # noqa: BLE001
        pass
    return None


def vram_sbros():
    try:
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            torch.cuda.reset_peak_memory_stats(0)
    except Exception:  # noqa: BLE001
        pass


def imya_karty():
    try:
        import torch
        if torch.cuda.is_available():
            return torch.cuda.get_device_name(0)
    except Exception:  # noqa: BLE001
        pass
    return None


# --- каркас движка --------------------------------------------------------

class Dvizhok:
    """Наследник обязан задать: kluch (имя в таблице), vram_gb (сколько просит,
    ЧИСЛО ИЗ ПЕРВОИСТОЧНИКА, не прикидка), nuzhen_obrazec (нужна ли опорная
    запись), и реализовать zagruzit() и sintez(tekst) -> (audio, sr)."""
    kluch = "безымянный"
    vram_gb = None
    nuzhen_obrazec = False
    istochnik_vram = ""
    licenziya_vesov = ""
    licenziya_vyvoda = ""
    emociya = ""

    def zagruzit(self):
        raise NotImplementedError

    def sintez(self, tekst):
        raise NotImplementedError

    def osvobodit(self):
        pass
