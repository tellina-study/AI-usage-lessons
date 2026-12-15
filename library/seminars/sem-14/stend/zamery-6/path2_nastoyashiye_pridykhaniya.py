#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 6, Путь 2 (issue #383): настоящие записи вдоха/выдоха на CC0, вклеенные в
паузу Silero-речи — тот же приём, что уже дважды выигрывал у генерации в этом
курсе (настоящие CC0-слои окружения вместо синтетики, Замер 5 Дефект 2/3).

Проверяет:
  1. находятся ли вообще CC0 вдохи/выдохи — мужские и женские (сделано заранее,
     см. README §2, `real_sloi/proishozhdenie.json` — паспорт происхождения);
  2. склеивается ли это с голосом Silero так, чтобы обратная расшифровка не
     ломалась (whisper на итоговом файле, отдельный скрипт);
  3. совпадает ли тембр числом — спектральный центроид и F0 записи вздоха
     против того же голоса Silero, не «на слух».

Запуск: `python3 path2_nastoyashiye_pridykhaniya.py` из zamery-6.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STEND = os.path.normpath(os.path.join(HERE, ".."))
Z1 = os.path.join(STEND, "zamery-1")
Z5 = os.path.join(STEND, "zamery-5")
os.environ.setdefault("TORCH_HOME", os.path.join(Z1, "cache", "torch"))
os.environ.setdefault("HF_HOME", os.path.join(Z1, "cache", "hf"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(Z1, "cache", "xdg"))
sys.path.insert(0, HERE)
import numpy as np
import torch
import wave
import metrics  # noqa: E402

OUTDIR = os.path.join(HERE, "out", "path2_pridykhaniya")
os.makedirs(OUTDIR, exist_ok=True)
OUT_JSON = os.path.join(HERE, "out", "path2_pridykhaniya.json")
SAMPLE_RATE = 48000

# Голос Silero <-> пол CC0-записи вздоха (см. real_sloi/proishozhdenie.json)
PAIRS = [
    {"голос": "eugene", "пол": "мужской", "вздох_raw": os.path.join(HERE, "real_sloi", "raw", "sigh_male.mp3")},
    {"голос": "kseniya", "пол": "женский", "вздох_raw": os.path.join(HERE, "real_sloi", "raw", "sigh_female.mp3")},
]

PHRASE_1 = "Он остановился у двери и прислушался."
PHRASE_2 = "Здесь кто-нибудь есть?"
# Голос из Замера 5 (f0_golosa) — эталон тембра того же голоса на другой
# фразе, уже измеренный и сохранённый на диске (не пересинтезирован заново,
# чтобы не плодить второй источник истины для той же величины).
REF_VOICE_WAV = {
    "eugene": os.path.join(Z5, "out", "f0_golosa", "eugene.wav"),
    "kseniya": os.path.join(Z5, "out", "f0_golosa", "kseniya.wav"),
}


def synth(model, text, voice):
    audio = model.apply_tts(text=text, speaker=voice, sample_rate=SAMPLE_RATE,
                             put_accent=True, put_yo=True)
    return audio.numpy().astype(np.float32)


def write_wav(path, y, sr=SAMPLE_RATE):
    pcm16 = (y * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def main():
    model, _ = torch.hub.load(repo_or_dir="snakers4/silero-models", model="silero_tts",
                               language="ru", speaker="v3_1_ru", trust_repo=True)
    results = []
    for pair in PAIRS:
        voice = pair["голос"]
        name = f"{voice}_{pair['пол']}"
        y1 = synth(model, PHRASE_1, voice)
        y2 = synth(model, PHRASE_2, voice)
        p1 = os.path.join(OUTDIR, f"{name}_fraza1.wav")
        p2 = os.path.join(OUTDIR, f"{name}_fraza2.wav")
        write_wav(p1, y1)
        write_wav(p2, y2)

        sigh_raw = pair["вздох_raw"]
        sigh_wav = os.path.join(OUTDIR, f"{name}_vzdoh_raw.wav")
        metrics.to_wav_mono(sigh_raw, sigh_wav, sr=SAMPLE_RATE)
        # Обрезаем вздох до разумного фрагмента для вклейки в паузу персонажа —
        # первые 1.2 с самой записи (вступление вдоха/выдоха), не весь файл
        # (некоторые записи — многократные циклы дыхания на десятки секунд).
        sigh_trim = os.path.join(OUTDIR, f"{name}_vzdoh_trim.wav")
        metrics.run([metrics.FF, "-y", "-i", sigh_wav, "-t", "1.2", sigh_trim], f"trim {name}")

        final = os.path.join(OUTDIR, f"{name}_spliced_final.wav")
        # concat: фраза1 + 300ms тишины + вздох + 300ms тишины + фраза2
        silence = os.path.join(OUTDIR, "_silence_300ms.wav")
        if not os.path.exists(silence):
            metrics.run([metrics.FF, "-y", "-f", "lavfi", "-i",
                         f"anullsrc=r={SAMPLE_RATE}:cl=mono", "-t", "0.3", silence], "silence")
        listfile = os.path.join(OUTDIR, f"_{name}_concat.txt")
        with open(listfile, "w") as f:
            for seg in (p1, silence, sigh_trim, silence, p2):
                f.write(f"file '{os.path.abspath(seg)}'\n")
        metrics.run([metrics.FF, "-y", "-f", "concat", "-safe", "0", "-i", listfile,
                     "-ar", str(SAMPLE_RATE), "-ac", "1", final], f"concat {name}")

        sc_sigh = metrics.spectral_centroid_median(sigh_trim)
        sc_voice_ref = metrics.spectral_centroid_median(REF_VOICE_WAV[voice])
        f0_voice_ref = metrics.f0_stats(REF_VOICE_WAV[voice])
        f0_sigh = metrics.f0_stats(sigh_trim)

        rec = {
            "голос_silero": voice, "пол_вздоха": pair["пол"],
            "файл_вздоха_raw": os.path.relpath(sigh_raw, HERE),
            "файл_итог": os.path.relpath(final, HERE),
            "спектральный_центроид_вздоха_Hz": sc_sigh,
            "спектральный_центроид_голоса_Hz": sc_voice_ref,
            "разница_спектрального_центроида_Hz": (
                round(sc_sigh - sc_voice_ref, 1) if sc_sigh and sc_voice_ref else None),
            "разница_спектрального_центроида_%": (
                round(100 * (sc_sigh - sc_voice_ref) / sc_voice_ref, 1)
                if sc_sigh and sc_voice_ref else None),
            "F0_вздоха": f0_sigh,
            "F0_голоса_эталон": f0_voice_ref,
            "вывод_по_вокализации_вздоха": (
                "вздох НЕ вокализован (voiced_frames=0) — ожидаемо для шумового "
                "дыхания, сравнение F0 между вздохом и голосом в этом случае "
                "бессмысленно, сравнение идёт по спектральному центроиду"
                if f0_sigh["voiced_frames"] == 0 else
                "вздох частично вокализован — сравнение F0 тоже показательно"),
        }
        results.append(rec)
        print(f"{name}: Δцентроид={rec['разница_спектрального_центроида_Hz']} Hz "
              f"({rec['разница_спектрального_центроида_%']}%)", file=sys.stderr)
    metrics.save_json(OUT_JSON, results)


if __name__ == "__main__":
    main()
