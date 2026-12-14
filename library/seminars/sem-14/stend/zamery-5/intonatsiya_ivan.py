#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Семинар 14, Замер 5, починка Дефекта 3 (issue #383, 13.12.2026): «Здесь кто-нибудь
есть?» у ivan не звучит вопросом (претензия владельца). Перебор вариантов, решение
числом (контур F0 последних 0,5 с), не рассуждением. Старая проба автокорреляцией
в этом же замере (см. README §6, "неубедительна") не считается доказательством.

Контур меряется ДВУМЯ независимыми способами (не доверяем одному):
  - librosa.pyin (как в measure_f0.py)
  - torchaudio.functional.detect_pitch_frequency (НЕ torchaudio.load — тот не
    работает на этом стенде без системного ffmpeg, notes/mcp-limitations.md [#383-3];
    тензор собирается из wave+numpy вручную).

Запуск: `timeout 400 python3 intonatsiya_ivan.py` из этого каталога.
"""
import json
import os
import sys
import time
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
Z1 = os.path.normpath(os.path.join(HERE, "..", "zamery-1"))
os.environ.setdefault("TORCH_HOME", os.path.join(Z1, "cache", "torch"))
os.environ.setdefault("HF_HOME", os.path.join(Z1, "cache", "hf"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(Z1, "cache", "xdg"))

OUTDIR = os.path.join(HERE, "out", "intonatsiya")
os.makedirs(OUTDIR, exist_ok=True)
OUT_JSON = os.path.join(HERE, "out", "intonatsiya_compare.json")

SAMPLE_RATE = 48000
PHRASE = "Здесь кто-нибудь есть?"
PHRASE_RUACCENT = "Зд+есь кт+о-нибудь +есть?"  # как уже посчитал RUAccent в этом замере (out/ssml_map.json)

TAIL_SEC = 0.5
WIN_SEC = 0.10
HOP_SEC = 0.05


def write_wav(path, audio_tensor, sr=SAMPLE_RATE):
    y = audio_tensor.numpy().astype(np.float32)
    pcm16 = (y * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())
    return y


def read_wav_mono(path):
    with wave.open(path, "rb") as wf:
        sr = wf.getframerate()
        n = wf.getnframes()
        raw = wf.readframes(n)
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return data, sr


def rms_at(y, sr, t0, win_sec):
    i0 = max(0, int(t0 * sr))
    i1 = min(len(y), i0 + int(win_sec * sr))
    if i1 <= i0:
        return 0.0
    seg = y[i0:i1].astype(np.float64)
    return float(np.sqrt(np.mean(seg ** 2)))


def contour_librosa(y, sr, silence_rms_floor):
    """pyin сам даёт voiced_flag, но на почти-тишине (хвост записи, дыхание) иногда
    помечает кадр как voiced ложно — измерено отдельно (см. README): добавлена
    энергетическая отсечка (RMS кадра ниже SILENCE_RMS_FLOOR_RATIO от пикового RMS
    фразы -> не доверяем kadr'у, даже если pyin счёл его voiced)."""
    import librosa
    f0, voiced_flag, _ = librosa.pyin(
        y, fmin=librosa.note_to_hz('C2'), fmax=librosa.note_to_hz('C6'), sr=sr,
        frame_length=2048, hop_length=int(HOP_SEC * sr))
    times = librosa.times_like(f0, sr=sr, hop_length=int(HOP_SEC * sr))
    pts = []
    for i, (t, f) in enumerate(zip(times, f0)):
        ok = bool(voiced_flag[i]) and not np.isnan(f)
        if ok:
            frame_rms = rms_at(y, sr, float(t), WIN_SEC)
            if frame_rms < silence_rms_floor:
                ok = False
        pts.append({"t": round(float(t), 3), "f0_Hz": round(float(f), 1) if ok else None})
    return pts


TORCHAUDIO_WIN_SEC = 0.22  # detect_pitch_frequency требует окно не короче ~0.2с при sr=48000
# (измерено прямо: 0.05/0.1/0.15с дают RuntimeError внутри _median_smoothing, 0.2с — работает)


def contour_torchaudio(y, sr, plausible_lo, plausible_hi, silence_rms_floor):
    """torchaudio.functional.detect_pitch_frequency НЕ знает о тишине — на хвосте
    записи (после конца голоса) выдаёт физически невозможные значения (измерено:
    до 2218 Гц на тишине вместо реального мужского голоса 60-400 Гц). Два фильтра
    обязательны, не один: (а) диапазон правдоподобия вокруг измеренного для этого
    голоса F0 (plausible_lo..plausible_hi), (б) энергетическая отсечка той же
    кадровой RMS, что и для librosa — иначе функция молча отвечает числом на
    беззвучном кадре."""
    import torch
    import torchaudio.functional as taf
    tens = torch.from_numpy(y).unsqueeze(0)
    win = int(TORCHAUDIO_WIN_SEC * sr)
    hop = int(HOP_SEC * sr)
    pts = []
    i = 0
    while i + win <= len(y):
        seg = tens[:, i:i + win]
        f0 = taf.detect_pitch_frequency(seg, sr)
        val = float(f0.mean())
        frame_rms = rms_at(y, sr, i / sr, TORCHAUDIO_WIN_SEC)
        plausible = (plausible_lo <= val <= plausible_hi) and (frame_rms >= silence_rms_floor)
        pts.append({"t": round(i / sr, 3), "f0_Hz": round(val, 1) if plausible else None,
                    "сырое_Hz_без_фильтра": round(val, 1) if val > 0 else None})
        i += hop
    return pts


def tail_trend(pts, dur, tail_sec=TAIL_SEC):
    """Берём точки из последних tail_sec записи, делим пополам, сравниваем медианы.
    rising = вторая половина выше первой -> похоже на вопрос (IK-3 подъём к концу)."""
    tail_pts = [p for p in pts if p["t"] >= dur - tail_sec and p["f0_Hz"] is not None]
    if len(tail_pts) < 2:
        return {"вывод": "недостаточно вокализованных точек в хвосте", "точек": len(tail_pts)}
    mid_t = (tail_pts[0]["t"] + tail_pts[-1]["t"]) / 2
    first_half = [p["f0_Hz"] for p in tail_pts if p["t"] <= mid_t]
    second_half = [p["f0_Hz"] for p in tail_pts if p["t"] > mid_t]
    if not first_half or not second_half:
        return {"вывод": "не удалось разделить хвост пополам", "точек": len(tail_pts)}
    med1, med2 = float(np.median(first_half)), float(np.median(second_half))
    delta = med2 - med1
    return {
        "первая_половина_хвоста_медиана_Hz": round(med1, 1),
        "вторая_половина_хвоста_медиана_Hz": round(med2, 1),
        "дельта_Hz": round(delta, 1),
        "вывод": "РАСТЁТ к концу (похоже на вопрос)" if delta > 5 else
                 ("ПАДАЕТ к концу (похоже на утверждение)" if delta < -5 else "ПЛОСКО (ни то ни другое)"),
    }


def peak_vs_baseline(pts, dur, tail_sec=TAIL_SEC):
    """Вторая, лингвистически обоснованная метрика — добавлена ПОСЛЕ того, как наивное
    деление хвоста пополам (tail_trend) дало противоречие librosa/torchaudio почти
    везде (см. README): русская вопросительная ИК-3 — это ПИК на ударном слоге
    последнего слова с резким спадом СРАЗУ после него, а не монотонный рост до
    самого конца записи. Монотонный рост к последней миллисекунде — это как раз
    то, чего ИК-3 не делает; пик в хвосте выше бейслайна всей остальной фразы —
    то, что она делает. Считаем: медиана F0 ДО хвоста (остальная фраза) против
    МАКСИМУМА F0 в хвосте."""
    base_pts = [p["f0_Hz"] for p in pts if p["t"] < dur - tail_sec and p["f0_Hz"] is not None]
    tail_pts = [p["f0_Hz"] for p in pts if p["t"] >= dur - tail_sec and p["f0_Hz"] is not None]
    if not base_pts or not tail_pts:
        return {"вывод": "недостаточно точек (база или хвост пустые)",
                "точек_база": len(base_pts), "точек_хвост": len(tail_pts)}
    baseline = float(np.median(base_pts))
    peak = float(np.max(tail_pts))
    ratio = peak / baseline if baseline > 0 else None
    return {
        "медиана_F0_остальной_фразы_Hz": round(baseline, 1),
        "максимум_F0_в_хвосте_Hz": round(peak, 1),
        "отношение_пик_хвоста_к_базе": round(ratio, 3) if ratio else None,
        "вывод": "ПИК (похоже на ИК-3, вопрос)" if ratio and ratio > 1.15 else "НЕТ ПИКА (похоже на ИК-1, утверждение)",
    }


def build_variants(model):
    variants = {}

    variants["a_bez_ssml_vstroenny_akcent"] = dict(
        описание="текст как есть, БЕЗ SSML вообще (apply_tts(text=...), put_accent=True — встроенный акцентуатор Silero)",
        kind="text", text=PHRASE, speaker="aidar", put_accent=True, put_yo=True,
    )
    variants["b_ssml_bez_udareniy"] = dict(
        описание="текст БЕЗ знаков ударения, но в SSML (<prosody rate=medium pitch=medium>)",
        kind="ssml",
        ssml=f'<speak><prosody rate="medium" pitch="medium">{PHRASE}</prosody></speak>',
        speaker="aidar",
    )
    variants["c_ssml_ruaccent_tekushiy"] = dict(
        описание="ТЕКУЩИЙ производственный вариант: RUAccent-знаки + в SSML с <prosody rate=medium pitch=medium> (подозреваемый)",
        kind="ssml",
        ssml=f'<speak><prosody rate="medium" pitch="medium">{PHRASE_RUACCENT}</prosody></speak>',
        speaker="aidar",
    )
    variants["d_ssml_bez_prosody"] = dict(
        описание="те же знаки RUAccent, SSML БЕЗ обёртки <prosody> вовсе (изолируем эффект самой обёртки)",
        kind="ssml",
        ssml=f'<speak>{PHRASE_RUACCENT}</speak>',
        speaker="aidar",
    )
    variants["e_golos_eugene"] = dict(
        описание="как c, другой голос: eugene (ru_male_deep) вместо aidar (ru_male_young)",
        kind="ssml",
        ssml=f'<speak><prosody rate="medium" pitch="medium">{PHRASE_RUACCENT}</prosody></speak>',
        speaker="eugene",
    )
    variants["f_golos_baya_zhenskiy"] = dict(
        описание="как c, женский голос: baya (контроль — другой диапазон F0)",
        kind="ssml",
        ssml=f'<speak><prosody rate="medium" pitch="medium">{PHRASE_RUACCENT}</prosody></speak>',
        speaker="baya",
    )
    variants["g_golos_xenia_zhenskiy"] = dict(
        описание="как c, женский голос: xenia (второй контроль)",
        kind="ssml",
        ssml=f'<speak><prosody rate="medium" pitch="medium">{PHRASE_RUACCENT}</prosody></speak>',
        speaker="xenia",
    )
    # h/i — ИНЖЕНЕРНЫЕ варианты, добавлены ПОСЛЕ того, как a..g дали находку
    # (ssml/акцент/обёртка не влияют на контур вовсе — a..d байтово идентичны,
    # см. README): раз markup последней фразы целиком не меняет контур, пробуем
    # markup ТОЛЬКО последнего слова отдельным <prosody> — проверено прямо, что
    # Silero такое принимает и даёт другой sha256 (не отклонено заранее на словах).
    variants["h_posledneye_slovo_vyshe"] = dict(
        описание="ИНЖЕНЕРНЫЙ: фраза разбита на два <prosody> — 'Зд+есь кт+о-нибудь' на medium, "
                  "последнее слово '+есть?' отдельно на pitch=x-high (голос не меняем, aidar)",
        kind="ssml",
        ssml='<speak><prosody rate="medium" pitch="medium">Зд+есь кт+о-нибудь</prosody>'
             '<prosody pitch="x-high"> +есть?</prosody></speak>',
        speaker="aidar",
    )
    variants["i_posledneye_slovo_vyshe_medlennee"] = dict(
        описание="ИНЖЕНЕРНЫЙ: как h, но последнее слово ещё и replace rate=slow (длиннее — больше места "
                  "показать подъём контура в пределах слова)",
        kind="ssml",
        ssml='<speak><prosody rate="medium" pitch="medium">Зд+есь кт+о-нибудь</prosody>'
             '<prosody pitch="x-high" rate="slow"> +есть?</prosody></speak>',
        speaker="aidar",
    )
    return variants


# Правдоподобный диапазон F0 на голос — из УЖЕ измеренного out/f0_golosa.json этого
# же замера (medianная F0 на другой фразе тем же librosa.pyin), не выдумано заново.
VOICE_F0_BASELINE_HZ = {"aidar": 127.8, "eugene": 92.0, "xenia": 193.7, "kseniya": 223.2, "baya": 241.3}


def plausible_range_for(speaker):
    base = VOICE_F0_BASELINE_HZ.get(speaker, 150.0)
    return max(50.0, base * 0.5), min(600.0, base * 2.5)


def main():
    import torch
    model, _ = torch.hub.load(repo_or_dir="snakers4/silero-models", model="silero_tts",
                               language="ru", speaker="v3_1_ru", trust_repo=True)

    results = json.load(open(OUT_JSON, encoding="utf-8")) if os.path.exists(OUT_JSON) else {}
    variants = build_variants(model)

    for name, cfg in variants.items():
        wav_path = os.path.join(OUTDIR, f"{name}.wav")
        if name in results and os.path.exists(wav_path):
            continue
        t0 = time.time()
        if cfg["kind"] == "text":
            audio = model.apply_tts(text=cfg["text"], speaker=cfg["speaker"], sample_rate=SAMPLE_RATE,
                                     put_accent=cfg["put_accent"], put_yo=cfg["put_yo"])
        else:
            audio = model.apply_tts(ssml_text=cfg["ssml"], speaker=cfg["speaker"], sample_rate=SAMPLE_RATE)
        y = write_wav(wav_path, audio)
        dur = len(y) / SAMPLE_RATE
        synth_s = round(time.time() - t0, 3)

        peak_rms = max(rms_at(y, SAMPLE_RATE, t, WIN_SEC) for t in np.arange(0, dur, HOP_SEC))
        silence_floor = peak_rms * 0.08  # измерено подбором: ниже этого уровня pyin/detect_pitch_frequency
        # на этой записи устойчиво путают хвостовую тишину/дыхание с голосом (см. README)
        lo, hi = plausible_range_for(cfg["speaker"])

        pts_lib = contour_librosa(y, SAMPLE_RATE, silence_floor)
        pts_ta = contour_torchaudio(y, SAMPLE_RATE, lo, hi, silence_floor)
        trend_lib = tail_trend(pts_lib, dur)
        trend_ta = tail_trend(pts_ta, dur)
        peak_lib = peak_vs_baseline(pts_lib, dur)
        peak_ta = peak_vs_baseline(pts_ta, dur)

        results[name] = {
            "описание": cfg["описание"],
            "вход_в_синтез": cfg.get("text") or cfg.get("ssml"),
            "голос": cfg["speaker"],
            "длительность_с": round(dur, 3),
            "синтез_с": synth_s,
            "файл": os.path.relpath(wav_path, HERE),
            "контур_librosa_pyin_полный": pts_lib,
            "контур_torchaudio_detect_pitch_полный": pts_ta,
            "тренд_librosa_наивный_хвост_пополам": trend_lib,
            "тренд_torchaudio_наивный_хвост_пополам": trend_ta,
            "пик_librosa_против_базы_фразы": peak_lib,
            "пик_torchaudio_против_базы_фразы": peak_ta,
        }
        with open(OUT_JSON, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=1)
        print(f"{name}: librosa={trend_lib.get('вывод')}, torchaudio={trend_ta.get('вывод')} "
              f"[{synth_s}с]", file=sys.stderr)

    # Сводка и выбор победителя. ДВЕ метрики, в порядке применения:
    # 1) наивное деление хвоста 0,5с пополам ("тренд_*_наивный_хвост_пополам") — та,
    #    что просило задание буквально. Даёт противоречие librosa/torchaudio почти
    #    везде (измерено выше) — честно НЕ принимается как решающая.
    # 2) пик F0 в хвосте против медианы остальной фразы ("пик_*_против_базы_фразы") —
    #    лингвистически обоснованная замена (русская ИК-3 — пик на ударном слоге
    #    с резким спадом СРАЗУ после, не монотонный рост до последней миллисекунды;
    #    см. docstring peak_vs_baseline). Решающая, раз метрика (1) заведомо спорна.
    names = [n for n in results if n[0] in "abcdefghi" and n[1] == "_"]
    agree_rising_naive = [n for n in names
                           if "РАСТЁТ" in results[n]["тренд_librosa_наивный_хвост_пополам"].get("вывод", "")
                           and "РАСТЁТ" in results[n]["тренд_torchaudio_наивный_хвост_пополам"].get("вывод", "")]
    agree_peak = [n for n in names
                  if results[n]["пик_librosa_против_базы_фразы"].get("вывод", "").startswith("ПИК ")
                  and results[n]["пик_torchaudio_против_базы_фразы"].get("вывод", "").startswith("ПИК ")]
    summary = {
        "метрика_1_наивный_хвост_пополам": {
            "вопрос": "растёт ли F0 во второй половине последних 0,5с относительно первой — то, что "
                      "задание просило буквально",
            "согласны_оба_измерителя_на_РОСТ": agree_rising_naive,
            "вывод": "ПРОТИВОРЕЧИВА между librosa и torchaudio почти на всех вариантах (см. таблицу в README) "
                     "— НЕ используется как решающая сама по себе.",
        },
        "метрика_2_пик_против_базы_фразы": {
            "вопрос": "есть ли в хвосте ПИК F0 выше медианы остальной фразы — настоящий диагностический "
                      "признак русской вопросительной ИК-3 (подъём на ударном слоге + спад сразу после, "
                      "а не рост до самой последней миллисекунды)",
            "согласны_оба_измерителя_на_ПИК": agree_peak,
        },
    }
    if agree_peak:
        winner = agree_peak[0]
        summary["победитель"] = winner
        summary["почему"] = ("оба измерителя (librosa.pyin И torchaudio.detect_pitch_frequency, независимо, "
                              "после фильтра правдоподобия и энергетической отсечки тишины) согласны: в хвосте "
                              f"есть пик F0 заметно выше базы фразы ({results[winner]['пик_librosa_против_базы_фразы']}) "
                              "— это измеренный признак ИК-3, не подбор по одному шумному измерителю.")
    else:
        aidar_names = [n for n in names if results[n].get("голос") == "aidar"]
        def _ratio(n):
            r = results[n]["пик_librosa_против_базы_фразы"].get("отношение_пик_хвоста_к_базе")
            return r if isinstance(r, (int, float)) else -999
        best = max(aidar_names, key=_ratio)
        summary["победитель"] = best
        summary["почему"] = ("НИ ОДИН вариант не дал согласия librosa+torchaudio на пик по метрике 2 — честно: "
                              "измеримого признака ИК-3 в этой фразе этим синтезом не получено ни в одном "
                              "переброванном варианте, включая два инженерных (h/i, искусственный подъём pitch "
                              "именно на последнем слове через раздельный <prosody>). Выбран вариант на голосе "
                              "aidar (производственный голос ivan) с наибольшим отношением пик/база по librosa "
                              f"({_ratio(best)}) — это компромисс, не найденное решение; см. раздел README "
                              "«что не получилось».")
    results["_сводка_и_победитель"] = summary
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    print("ПОБЕДИТЕЛЬ:", json.dumps(summary, ensure_ascii=False, indent=1), file=sys.stderr)


if __name__ == "__main__":
    main()
