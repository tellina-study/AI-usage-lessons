#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Семинар 14, Фаза 0, Замер 7 (issue #383). РЕНДЕРЕР ВЫПУСКА: партитура v2
(`FORMAT-PARTITURY-v2.md`, уровень выпуска — `oformlenie` / `mix` / `scenes`) ->
один готовый аудиофайл с оформлением + приёмка числом.

Предшественник — `zamery-5/scene_render.py` (рендерер ОДНОЙ сцены). Оттуда взяты
рабочие приёмы, не переписанные заново по-своему: загрузка Silero через
torch.hub с TORCH_HOME стенда, синтез через `ssml_text`, точный `speed` фильтром
`atempo` ПОСЛЕ синтеза (Дефект 4), панорама законом равной мощности (Дефект 5),
приглушение фона статичным гейном ДО `sidechaincompress` (Дефект 1), измерения
через `ebur128`/`astats`/`silencedetect`, обратная расшифровка faster-whisper с
`HF_HOME` стенда (notes/mcp-limitations.md [#383-7]) и пределом времени на файл
([#383-4]).

Шесть дефектов Замера 5 здесь НЕ повторяются, и вот чем именно:
  Д1 фон громче речи     -> уровень подложки выставляется ИЗМЕРЕНИЕМ в настоящей
                            паузе речи и подгоняется циклом до `bg_below_speech_db`;
                            `sidechaincompress` — второй слой, не единственный.
  Д2 синтетический шум   -> оформление берётся ТОЛЬКО из настоящих записей
                            `oformlenie/prepared/*` (паспорт — oformlenie/proishozhdenie.json);
                            файла нет на диске -> отказ, не подмена шумом.
  Д3 слой взят из глухого места -> подложка берётся целиком и зацикливается;
                            уровень проверяется измерением, а не предположением.
  Д4 speed ступенью      -> `atempo`, точным множителем (см. _primenit_speed).
  Д5 сцена осталась моно -> `pan` на элемент, закон равной мощности; итог 2 канала.
  Д6 шёпот громкостью / принудительный сдвиг тона -> `emotion` НЕ исполняется вовсе
                            (пометка для человека), `pitch_semitones` исполняется
                            только в пределах ±2, вне — отказ.

Запуск (из этого каталога):
    timeout 3600 python3 release_render.py proba_partitura.json
    timeout 3600 python3 release_render.py proba_partitura.json --zanovo etap3

Этапы, каждый пишет чек-пойнт в out/ и пропускает уже готовое:
  etap0 -> out/00_proverka.json   разбор партитуры, отказы по полям, наличие файлов
  etap1 -> out/01_rech.json       синтез речи (сменный движок) + speed/pitch/gain/pan
  etap2 -> out/02_timeline.json   тайм-лайн сцен, окна речи и НАСТОЯЩИХ пауз, счёт вдохов
  etap3 -> out/03_sceny.json      сцена = речь + подложка (статичный гейн + дакинг)
  etap4 -> out/04_sborka.json     заставка/отбивки/концовка, кроссфейды, карта смещений
  etap5 -> out/05_master.json     мастеринг в target_lufs (loudnorm, две прохода)
  etap6 -> out/priyomka.json      ПРИЁМКА ЧИСЛОМ (+ out/06_asr.json — сырой ответ ASR)
"""
import difflib
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
Z7 = os.path.normpath(os.path.join(HERE, ".."))
STEND = os.path.normpath(os.path.join(Z7, ".."))
Z1 = os.path.join(STEND, "zamery-1")

# Кэши стенда — иначе torch/HF молча качают заново (notes/mcp-limitations.md [#383-7]).
os.environ.setdefault("TORCH_HOME", os.path.join(Z1, "cache", "torch"))
os.environ.setdefault("HF_HOME", os.path.join(Z1, "cache", "hf"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(Z1, "cache", "xdg"))

FF = os.path.join(STEND, "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffmpeg")
FFPROBE = os.path.join(STEND, "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffprobe")

OUT = os.path.join(HERE, "out")
D_RECH = os.path.join(OUT, "rech")
D_SCENY = os.path.join(OUT, "sceny")
D_SBORKA = os.path.join(OUT, "sborka")
D_MASTER = os.path.join(OUT, "master")
D_KLIPY = os.path.join(OUT, "klipy")
for _d in (OUT, D_RECH, D_SCENY, D_SBORKA, D_MASTER, D_KLIPY):
    os.makedirs(_d, exist_ok=True)

SR = 48000

# --- НАШИ инженерные константы (НЕ поля партитуры, названы явно) -------------
BED_FADE_SEC = 1.0          # fade in/out подложки внутри сцены
PAUSE_MIN_SEC = 0.40        # короче этого окно паузы не считается настоящей паузой
PAUSE_EDGE_SEC = 0.10       # отступ от конца/начала соседней реплики внутри окна паузы
BED_TOLERANCE_DB = 1.0      # допуск цикла выставления уровня подложки
BED_MAX_ITER = 4            # больше кругов выставления уровня не делаем
PITCH_LIMIT_SEMITONES = 2.0  # предел из FORMAT-PARTITURY-v2.md (Дефект 6)
LUFS_TOLERANCE = 1.0        # допуск приёмки по интегральной громкости, LU
GAP_TOLERANCE_DB = 3.0      # допуск приёмки по зазору фон/речь, дБ
ASR_MIN_RATIO = 0.80        # ниже этой доли совпадения расшифровка считается расхождением
IR_DIR = os.path.join(STEND, "oformlenie", "ir")  # импульсные характеристики для afir

ENGINES_KNOWN = ("silero", "piper", "polly")  # + "gateway:<модель>"
ENGINES_CONNECTED = ("silero",)


class OtkazRenderera(RuntimeError):
    """Явный отказ рендерера: внятное сообщение вместо тихой подмены."""


# ---------------------------------------------------------------------------
# Общие приёмы (из zamery-5/scene_render.py, не переписаны по-своему)

def run(cmd, note=""):
    t0 = time.time()
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    dt = time.time() - t0
    if p.returncode != 0:
        print(f"FFMPEG FAIL ({note}) [{dt:.2f}s]: {' '.join(cmd)}\n{p.stderr[-2500:]}", file=sys.stderr)
        raise OtkazRenderera(f"ffmpeg не справился: {note}")
    print(f"  ffmpeg ok ({note}) [{dt:.2f}s]", file=sys.stderr)
    return p.stdout, p.stderr


def probe_duration(path):
    out, _ = run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                  "-of", "default=nw=1:nk=1", path], f"длительность {os.path.basename(path)}")
    try:
        return float(out.strip().splitlines()[0])
    except (ValueError, IndexError):
        return None


def probe_channels(path):
    out, _ = run([FFPROBE, "-v", "error", "-select_streams", "a:0", "-show_entries",
                  "stream=channels", "-of", "default=nw=1:nk=1", path],
                 f"каналы {os.path.basename(path)}")
    try:
        return int(out.strip().splitlines()[0])
    except (ValueError, IndexError):
        return None


def ebur128(path, note=""):
    """Интегральная громкость / LRA / истинный пик — числами, из сводки ebur128."""
    _, err = run([FF, "-y", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                 f"ebur128 {note or os.path.basename(path)}")
    tail = err[err.rfind("Summary:"):] if "Summary:" in err else err
    def grab(pat):
        m = re.search(pat, tail)
        return float(m.group(1)) if m else None
    return {
        "I_LUFS": grab(r"I:\s*(-?\d+\.?\d*)\s*LUFS"),
        "LRA_LU": grab(r"LRA:\s*(-?\d+\.?\d*)\s*LU"),
        "pik_dBFS": grab(r"Peak:\s*(-?\d+\.?\d*)\s*dBFS"),
    }


def astats_peak(path):
    """Пиковый и среднеквадратичный уровень по каналам — astats (та же пара измерений,
    что в Замере 5). Возвращает максимум по каналам, в дБФС."""
    _, err = run([FF, "-y", "-i", path, "-af", "astats=metadata=1:reset=0", "-f", "null", "-"],
                 f"astats {os.path.basename(path)}")
    peaks = [float(x) for x in re.findall(r"Peak level dB:\s*(-?\d+\.?\d+|-?\d+)", err)]
    rmss = [float(x) for x in re.findall(r"RMS level dB:\s*(-?\d+\.?\d+|-?\d+)", err)]
    return {"пик_дБФС": max(peaks) if peaks else None,
            "скз_дБФС": max(rmss) if rmss else None}


def read_wav_mono(path):
    with wave.open(path, "rb") as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        ch = wf.getnchannels()
        if ch > 1:
            data = data.reshape(-1, ch).mean(axis=1)
    return data, sr


def rms_db(samples, sr, t0, t1):
    i0, i1 = max(0, int(t0 * sr)), min(len(samples), int(t1 * sr))
    if i1 - i0 < 16:
        return None
    seg = samples[i0:i1].astype(np.float64)
    return float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12))


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def xml_escape(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def pan_filter(pan_frac):
    """Закон равной мощности (как в zamery-5, Дефект 5): mono -> stereo."""
    angle = (pan_frac + 1.0) * (math.pi / 4.0)
    gl, gr = math.cos(angle), math.sin(angle)
    return f"pan=stereo|c0={gl:.6f}*c0|c1={gr:.6f}*c0", gl, gr


def silence_windows(path, noise_db=-45, min_dur=0.2):
    _, err = run([FF, "-i", path, "-af", f"silencedetect=noise={noise_db}dB:d={min_dur}", "-f", "null", "-"],
                 f"silencedetect {os.path.basename(path)}")
    starts = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", err)]
    return list(zip(starts, ends + [None] * (len(starts) - len(ends))))


def cp_path(name):
    return os.path.join(OUT, name)


def cp_load(name):
    p = cp_path(name)
    if os.path.exists(p):
        try:
            return json.load(open(p, encoding="utf-8"))
        except json.JSONDecodeError:
            return None
    return None


def cp_save(name, obj):
    with open(cp_path(name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    return obj


def files_exist(*paths):
    return all(p and os.path.exists(p) for p in paths)


# ---------------------------------------------------------------------------
# ЭТАП 0. Разбор партитуры + отказы по полям + наличие файлов оформления.

def _resolve_scene(item, partitura_path):
    if isinstance(item, dict):
        return item, "встроена в партитуру"
    base = os.path.dirname(os.path.abspath(partitura_path))
    candidates = [
        os.path.join(base, f"{item}.json"),
        os.path.join(base, "..", "partitury", f"{item}.json"),
        os.path.join(Z7, "partitury", f"{item}.json"),
    ]
    for c in candidates:
        if os.path.exists(c):
            return json.load(open(c, encoding="utf-8")), os.path.relpath(os.path.normpath(c), HERE)
    raise OtkazRenderera(
        f"сцена «{item}» не найдена. Искал: " + "; ".join(os.path.normpath(c) for c in candidates))


def _check_speech_entry(e, addr, otkazy, predupr):
    eng = e.get("voice_engine")
    if not eng:
        otkazy.append(f"{addr}: нет поля voice_engine — движок речи не назван")
    elif eng not in ENGINES_CONNECTED:
        known = eng in ENGINES_KNOWN or eng.startswith("gateway:")
        otkazy.append(f"{addr}: движок «{eng}» не подключён"
                      + ("" if known else " (и вообще неизвестен формату v2)"))
    ps = e.get("pitch_semitones", 0.0) or 0.0
    if abs(ps) > PITCH_LIMIT_SEMITONES:
        otkazy.append(
            f"{addr}: pitch_semitones={ps} вне предела ±{PITCH_LIMIT_SEMITONES:.0f} полутона. "
            "Формат v2 запрещает выходить за него: Замер 5 (Дефект 6) измерил, что силовой сдвиг "
            "выталкивает голос за пределы его обучающего диапазона — это слышно как «зажатые связки». "
            "Нужен другой голос (voice_preset), а не больший сдвиг.")
    sp = e.get("speed", 1.0)
    if not isinstance(sp, (int, float)) or sp <= 0:
        otkazy.append(f"{addr}: speed={sp!r} — доля скорости должна быть положительным числом")
    pan = e.get("pan", 0.0)
    if not -1.0 <= pan <= 1.0:
        otkazy.append(f"{addr}: pan={pan} вне диапазона [-1, 1]")
    rs = e.get("reverb_send", 0.0) or 0.0
    if not 0.0 <= rs <= 1.0:
        otkazy.append(f"{addr}: reverb_send={rs} вне диапазона [0, 1]")
    if not (e.get("text") or e.get("phonetic_text")):
        otkazy.append(f"{addr}: нет ни text, ни phonetic_text — нечего произносить")
    if e.get("emotion"):
        predupr.append(f"{addr}: emotion={e['emotion']!r} — пометка для человека, "
                       "движком не исполняется и громкостью НЕ подделывается (Замер 5, Дефект 6)")


def etap0(partitura_path):
    got = cp_load("00_proverka.json")
    if got and got.get("_партитура_sha256") == sha256_of(partitura_path):
        print("etap0: чек-пойнт на месте, пропускаю", file=sys.stderr)
        return got
    p = json.load(open(partitura_path, encoding="utf-8"))
    otkazy, predupr = [], []

    for key in ("release_id", "oformlenie", "mix", "scenes"):
        if key not in p:
            otkazy.append(f"в партитуре нет обязательного блока «{key}»")
    mix = p.get("mix", {})
    for key in ("target_lufs", "bg_below_speech_db", "duck_db", "duck_attack_ms",
                "duck_release_ms", "crossfade_sec"):
        if key not in mix:
            otkazy.append(f"mix: нет поля «{key}» — рендерер не угадывает сведение за партитуру")

    oform, oform_files = p.get("oformlenie", {}), {}
    for role, rel in oform.items():
        cand = rel if os.path.isabs(rel) else os.path.join(STEND, rel)
        if not os.path.exists(cand):
            cand2 = os.path.join(os.path.dirname(os.path.abspath(partitura_path)), rel)
            cand = cand2 if os.path.exists(cand2) else cand
        if not os.path.exists(cand):
            otkazy.append(f"oformlenie.{role}: файла нет на диске ({rel}). Честный отказ — "
                          "синтетической подменой оформление не заполняется (Замер 5, Дефект 2).")
        else:
            oform_files[role] = cand

    scenes, scene_src = [], {}
    for item in p.get("scenes", []):
        sc, src = _resolve_scene(item, partitura_path)
        scenes.append(sc)
        scene_src[sc.get("scene_id", str(item))] = src

    for sc in scenes:
        sid = sc.get("scene_id", "?")
        if "environment" in sc:
            for slot, body in (sc["environment"] or {}).items():
                if isinstance(body, dict) and body.get("prompt") and not body.get("file"):
                    otkazy.append(
                        f"сцена {sid}, environment.{slot}: задан только prompt «{body['prompt']}» — "
                        "генератора звука по описанию на стенде нет. Нужен готовый файл (поле file) "
                        "либо снять слой; тихо подставлять шум запрещено (Замер 5, Дефект 2).")
        for i, e in enumerate(sc.get("timeline", [])):
            addr = f"сцена {sid}, элемент {i} ({e.get('type')})"
            if e.get("type") == "speech":
                _check_speech_entry(e, addr, otkazy, predupr)
            elif e.get("type") == "sfx":
                if not e.get("file"):
                    otkazy.append(f"{addr}: sfx без поля file (есть только prompt?) — генератора нет, см. выше")
            else:
                otkazy.append(f"{addr}: тип «{e.get('type')}» рендерер не знает")

    if otkazy:
        raise OtkazRenderera("партитура не принята:\n  - " + "\n  - ".join(otkazy))

    rec = {
        "_партитура": os.path.relpath(os.path.abspath(partitura_path), HERE),
        "_партитура_sha256": sha256_of(partitura_path),
        "release_id": p["release_id"], "genre": p.get("genre"),
        "mix": mix,
        "оформление_файлы": {k: os.path.relpath(v, STEND) for k, v in oform_files.items()},
        "оформление_длительности_с": {k: round(probe_duration(v), 3) for k, v in oform_files.items()},
        "сцены": [sc.get("scene_id") for sc in scenes],
        "сцены_источник": scene_src,
        "предупреждения_не_блокирующие": predupr,
        "движки_подключены": list(ENGINES_CONNECTED),
        "движки_известны_формату_но_не_подключены": [e for e in ENGINES_KNOWN if e not in ENGINES_CONNECTED]
                                                    + ["gateway:<модель>"],
    }
    cp_save("00_proverka.json", rec)
    rec["_scenes_obj"] = scenes
    rec["_oform_files"] = oform_files
    return rec


# ---------------------------------------------------------------------------
# ЭТАП 1. Речь: сменный движок + точные speed/pitch/gain/pan/reverb.

def _silero_model():
    import torch
    if not hasattr(_silero_model, "_m"):
        t0 = time.time()
        m, _ = torch.hub.load(repo_or_dir="snakers4/silero-models", model="silero_tts",
                              language="ru", speaker="v3_1_ru", trust_repo=True)
        _silero_model._m = m
        _silero_model._load_s = round(time.time() - t0, 2)
    return _silero_model._m


def _build_ssml(e):
    """SSML для Silero. `rate`/`pitch` ВСЕГДА нейтральные ступени: точный speed даёт
    `atempo` после синтеза (Замер 5, Дефект 4), а окраску тона — выбор голоса,
    не ступень (Дефект 6). Вопросительный подъём последнего слова — приём Замера 5
    (единственный вариант, давший измеренный пик F0), перенесён сюда как есть."""
    text = e.get("phonetic_text") or e["text"]
    body_text = xml_escape(text)
    is_q = (e.get("text") or "").rstrip().endswith("?")
    if is_q and " " in text.strip():
        rest, last = text.strip().rsplit(" ", 1)
        body = (f'<prosody rate="medium" pitch="medium">{xml_escape(rest)}</prosody>'
                f'<prosody pitch="x-high"> {xml_escape(last)}</prosody>')
    else:
        body = f'<prosody rate="medium" pitch="medium">{body_text}</prosody>'
    return f"<speak>{body}</speak>", is_q


def _synth_silero(e, dst):
    import torch  # noqa: F401  (нужен для jit-модели)
    model = _silero_model()
    ssml, is_q = _build_ssml(e)
    voice = e.get("voice_preset")
    if voice not in getattr(model, "speakers", []):
        raise OtkazRenderera(
            f"voice_preset «{voice}» у Silero нет. Есть: {getattr(model, 'speakers', '?')}")
    audio = model.apply_tts(ssml_text=ssml, speaker=voice, sample_rate=SR)
    pcm = (audio.numpy() * 32767).astype(np.int16)
    with wave.open(dst, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return {"движок": "silero", "модель": "silero_tts v3_1_ru", "голос": voice, "ssml": ssml,
            "вопросительный_подъём_последнего_слова": is_q,
            "воспроизводим_побайтно": True,
            "загрузка_модели_с": getattr(_silero_model, "_load_s", None)}


def _synth(e, dst):
    eng = e.get("voice_engine")
    if eng == "silero":
        return _synth_silero(e, dst)
    raise OtkazRenderera(
        f"движок «{eng}» не подключён — заглушки, которая молча сделала бы вид, что он есть, "
        "в этом рендерере нет. Подключённые движки: " + ", ".join(ENGINES_CONNECTED) + ". "
        "Что нужно, чтобы подключить: для piper — путь к голосу .onnx (кеш стенда stend/piper/voices) "
        "и снятие знаков «+» из phonetic_text; для gateway:<модель> и polly — учётные данные и кеш "
        "файла (эти движки невоспроизводимы побайтно, Замер 6).")


def _atempo_chain(speed):
    """atempo принимает 0.5..100; для более медленного — цепочка (каждое звено >= 0.5)."""
    parts, s = [], float(speed)
    while s < 0.5:
        parts.append(0.5)
        s /= 0.5
    parts.append(round(s, 6))
    return parts


def _primenit_speed(src, dst, speed, rec):
    if abs(speed - 1.0) < 1e-9:
        shutil.copyfile(src, dst)
        rec["speed_применён_как"] = "1.0 — файл скопирован без atempo"
        return
    chain = _atempo_chain(speed)
    af = ",".join(f"atempo={c}" for c in chain)
    run([FF, "-y", "-i", src, "-af", af, "-ar", str(SR), "-ac", "1", dst],
        f"atempo точный speed={speed}")
    rec["speed_применён_как"] = f"atempo: {af} (произведение {np.prod(chain):.6f})"


def _primenit_pitch(src, dst, semitones, rec):
    if abs(semitones) < 1e-9:
        shutil.copyfile(src, dst)
        rec["pitch_применён_как"] = "0 полутонов — файл скопирован без сдвига"
        return
    if abs(semitones) > PITCH_LIMIT_SEMITONES:
        raise OtkazRenderera(f"pitch_semitones={semitones} вне ±{PITCH_LIMIT_SEMITONES:.0f}")
    ratio = 2.0 ** (semitones / 12.0)
    run([FF, "-y", "-i", src, "-af", f"rubberband=pitch={ratio:.6f}:pitchq=quality",
         "-ar", str(SR), "-ac", "1", dst], f"rubberband pitch={semitones} полутона")
    rec["pitch_применён_как"] = (f"rubberband=pitch={ratio:.6f} ({semitones} полутона; "
                                 "длительность не меняется, темп остаётся от atempo)")


def _ir_file():
    if os.path.isdir(IR_DIR):
        for n in sorted(os.listdir(IR_DIR)):
            if n.lower().endswith((".wav", ".flac")):
                return os.path.join(IR_DIR, n)
    return None


def etap1(proverka):
    got = cp_load("01_rech.json")
    if got and all(files_exist(os.path.join(HERE, v["файл"])) for v in got["элементы"].values()):
        print("etap1: чек-пойнт на месте, пропускаю", file=sys.stderr)
        return got
    rec = got or {"элементы": {}, "реверберация": {}, "движки": {}}
    ir = _ir_file()
    rev_zapros, rev_ispoln = 0, 0

    for sc in proverka["_scenes_obj"]:
        sid = sc["scene_id"]
        for i, e in enumerate(sc.get("timeline", [])):
            if e.get("type") != "speech":
                continue
            eid = f"{sid}__{i:02d}_{e.get('character', 'bez_imeni')}"
            final = os.path.join(D_RECH, f"{eid}.wav")
            rs = float(e.get("reverb_send", 0.0) or 0.0)
            if rs > 0:
                rev_zapros += 1
            if eid in rec["элементы"] and files_exist(final):
                continue
            r = {"сцена": sid, "номер_в_сцене": i, "персонаж": e.get("character"),
                 "текст": e.get("text"), "emotion_пометка_не_исполняется": e.get("emotion")}
            raw = os.path.join(D_RECH, f"{eid}_0_raw.wav")
            if not files_exist(raw):
                t0 = time.time()
                r.update(_synth(e, raw))
                r["синтез_с"] = round(time.time() - t0, 2)
            else:
                r["движок"] = e.get("voice_engine")
                r["синтез_с"] = None
                r["заметка"] = "сырой синтез уже лежал на диске (возобновление прогона)"
            r["длительность_сырого_с"] = round(probe_duration(raw), 4)

            sp_path = os.path.join(D_RECH, f"{eid}_1_speed.wav")
            _primenit_speed(raw, sp_path, float(e.get("speed", 1.0)), r)
            r["speed_партитуры"] = e.get("speed", 1.0)
            r["длительность_после_speed_с"] = round(probe_duration(sp_path), 4)
            ozhid = r["длительность_сырого_с"] / float(e.get("speed", 1.0))
            r["ожидаемая_после_speed_с"] = round(ozhid, 4)
            r["отклонение_от_ожидаемой_с"] = round(abs(r["длительность_после_speed_с"] - ozhid), 4)

            pt_path = os.path.join(D_RECH, f"{eid}_2_pitch.wav")
            r["pitch_semitones_партитуры"] = e.get("pitch_semitones", 0.0)
            _primenit_pitch(sp_path, pt_path, float(e.get("pitch_semitones", 0.0) or 0.0), r)

            af, gl, gr = pan_filter(float(e.get("pan", 0.0)))
            gain = float(e.get("gain_db", 0.0) or 0.0)
            chain = ([f"volume={gain}dB"] if abs(gain) > 1e-9 else []) + [af]
            run([FF, "-y", "-i", pt_path, "-af", ",".join(chain), "-ar", str(SR), "-ac", "2", final],
                f"gain {gain} дБ + pan {e.get('pan', 0.0)} ({eid})")
            r.update({"gain_db_партитуры": gain, "pan_партитуры": e.get("pan", 0.0),
                      "pan_коэффициенты_L_R": [round(gl, 4), round(gr, 4)],
                      "pan_закон": "равной мощности (cos/sin), как в Замере 5 (Дефект 5)"})

            if rs > 0:
                if ir:
                    rev_path = os.path.join(D_RECH, f"{eid}_3_rev.wav")
                    run([FF, "-y", "-i", final, "-i", ir, "-filter_complex",
                         f"[0:a][1:a]afir=dry=1:wet={rs}", "-ar", str(SR), "-ac", "2", rev_path],
                        f"afir reverb_send={rs} по ИХ {os.path.basename(ir)}")
                    shutil.move(rev_path, final)
                    rev_ispoln += 1
                    r["reverb_send"] = {"запрошено": rs, "исполнено": True,
                                        "импульсная_характеристика": os.path.relpath(ir, STEND)}
                else:
                    r["reverb_send"] = {"запрошено": rs, "исполнено": False,
                                        "причина": f"импульсной характеристики нет на диске ({os.path.relpath(IR_DIR, STEND)}/*.wav) "
                                                   "— afir применить не к чему. Честный пробел, не подмена "
                                                   "aecho/afftfilt «похожим» эффектом."}
            else:
                r["reverb_send"] = {"запрошено": 0.0, "исполнено": False, "причина": "в партитуре не запрошено"}

            r["длительность_итог_с"] = round(probe_duration(final), 4)
            r["каналов"] = probe_channels(final)
            r["sha256"] = sha256_of(final)
            r["файл"] = os.path.relpath(final, HERE)
            rec["элементы"][eid] = r
            cp_save("01_rech.json", rec)
            print(f"etap1: {eid} готов ({r['длительность_итог_с']} с)", file=sys.stderr)

    rec["реверберация"] = {
        "импульсная_характеристика_на_диске": os.path.relpath(ir, STEND) if ir else None,
        "запрошено_элементов": rev_zapros, "исполнено_элементов": rev_ispoln,
        "правило": "afir по ИХ, если она есть на диске; иначе честное «не реализовано» числом выше.",
    }
    rec["движки"] = {"подключены": list(ENGINES_CONNECTED),
                     "не_подключены": [e for e in ENGINES_KNOWN if e not in ENGINES_CONNECTED] + ["gateway:<модель>"],
                     "правило": "не подключённый движок — отказ с внятным сообщением, не тихий обход."}
    return cp_save("01_rech.json", rec)


# ---------------------------------------------------------------------------
# ЭТАП 2. Тайм-лайн сцен: окна речи, НАСТОЯЩИЕ паузы, счёт вдохов.

def etap2(proverka, rech):
    got = cp_load("02_timeline.json")
    if got:
        print("etap2: чек-пойнт на месте, пропускаю", file=sys.stderr)
        return got
    mix = proverka["mix"]
    # Зачин и хвост сцены: речь не должна попадать в кроссфейд со соседним куском
    # оформления и в fade подложки — иначе окно речи содержит ещё и музыку заставки,
    # а окно «паузы» — концовку (поймано первым прогоном: зазор в сцене 20,7 дБ,
    # в выпуске 10,8 дБ на той же сцене). Обе константы НАШИ, не поля партитуры,
    # но считаются ОТ полей партитуры (crossfade_sec) и от BED_FADE_SEC.
    zachin = round(max(float(mix["crossfade_sec"]), BED_FADE_SEC) + 0.1, 3)
    hvost = round(max(float(mix["crossfade_sec"]), BED_FADE_SEC) + PAUSE_MIN_SEC + 0.3, 3)
    sceny, vdoh_zapros, vdoh_ispoln = {}, 0, 0
    for sc in proverka["_scenes_obj"]:
        sid = sc["scene_id"]
        t, repliki = zachin, []
        for i, e in enumerate(sc.get("timeline", [])):
            if e.get("type") != "speech":
                continue
            eid = f"{sid}__{i:02d}_{e.get('character', 'bez_imeni')}"
            dur = rech["элементы"][eid]["длительность_итог_с"]
            bb, ba = e.get("breath_before"), e.get("breath_after")
            for b in (bb, ba):
                if b not in (None, 0, 0.0):
                    vdoh_zapros += 1
            repliki.append({
                "eid": eid, "персонаж": e.get("character"), "текст": e.get("text"),
                "начало_с": round(t, 4), "конец_с": round(t + dur, 4), "длительность_с": round(dur, 4),
                "pause_after_с": e.get("pause_after", 0.0),
                "breath_before_запрошен": bb, "breath_after_запрошен": ba,
                "breath_исполнено_с": 0.0,
            })
            t += dur + float(e.get("pause_after", 0.0) or 0.0)
        total = round(t + hvost, 4)

        pauzy = []
        for a, b in zip(repliki, repliki[1:]):
            p0 = a["конец_с"] + PAUSE_EDGE_SEC + mix["duck_release_ms"] / 1000.0
            p1 = b["начало_с"] - PAUSE_EDGE_SEC
            if p1 - p0 >= PAUSE_MIN_SEC:
                pauzy.append({"от_с": round(p0, 4), "до_с": round(p1, 4),
                              "длительность_с": round(p1 - p0, 4),
                              "между": [a["eid"], b["eid"]]})
        # хвост сцены — тоже настоящая пауза речи (после последней реплики), но окно
        # обязано закончиться ДО fade-out подложки и ДО кроссфейда со следующим куском.
        if repliki:
            p0 = repliki[-1]["конец_с"] + PAUSE_EDGE_SEC + mix["duck_release_ms"] / 1000.0
            p1 = total - max(BED_FADE_SEC, float(mix["crossfade_sec"])) - 0.05
            if p1 - p0 >= PAUSE_MIN_SEC:
                pauzy.append({"от_с": round(p0, 4), "до_с": round(p1, 4),
                              "длительность_с": round(p1 - p0, 4), "между": [repliki[-1]["eid"], "конец сцены"]})
        sceny[sid] = {"реплики": repliki, "длительность_с": total, "окна_настоящих_пауз": pauzy}

    rec = {
        "_правило_офсетов": (
            "реплики идут друг за другом, между ними — pause_after той реплики, после которой пауза. "
            "Зачин сцены (%.2f с до первой реплики) и хвост (%.2f с после последней) — НАШИ инженерные "
            "константы, не поля партитуры: они считаются от crossfade_sec партитуры и BED_FADE_SEC=%.2f "
            "так, чтобы речь не попадала в кроссфейд с заставкой/отбивкой и в fade подложки."
            % (zachin, hvost, BED_FADE_SEC)),
        "зачин_сцены_с": zachin, "хвост_сцены_с": hvost,
        "_правило_окон_пауз": (
            "окно паузы = от конца реплики + %.2f с отступа + полное время восстановления дакинга "
            "(duck_release_ms) ДО начала следующей реплики − %.2f с отступа; короче %.2f с не считается. "
            "Мерить зазор фон/речь в первые полсекунды выпуска запрещено: там заставка, а не пауза речи."
            % (PAUSE_EDGE_SEC, PAUSE_EDGE_SEC, PAUSE_MIN_SEC)),
        "сцены": sceny,
        "вдохи": {
            "запрошено_breath_before_after": vdoh_zapros,
            "исполнено": vdoh_ispoln,
            "как_исполняется_сегодня": "пустой слот (0.0 с) — настоящего вдоха не даёт ни один "
                                       "подключённый движок (Замер 6). Пробел виден числом, а не умолчанием.",
        },
    }
    return cp_save("02_timeline.json", rec)


# ---------------------------------------------------------------------------
# ЭТАП 3. Сцена = шина речи + подложка (статичный уровень измерением + дакинг).

def _speech_bus(sid, tl, scene_dur, dst):
    inputs, chains = [], []
    for k, r in enumerate(tl["реплики"]):
        inputs += ["-i", os.path.join(HERE, "out", "rech", f"{r['eid']}.wav")]
        ms = int(round(r["начало_с"] * 1000))
        chains.append(f"[{k}:a]adelay={ms}|{ms},apad=whole_dur={scene_dur:.3f}[p{k}]")
    mix_in = "".join(f"[p{k}]" for k in range(len(tl["реплики"])))
    fc = ";".join(chains) + f";{mix_in}amix=inputs={len(tl['реплики'])}:duration=longest:normalize=0[sp]"
    run([FF, "-y"] + inputs + ["-filter_complex", fc, "-map", "[sp]",
         "-ar", str(SR), "-ac", "2", dst], f"шина речи сцены {sid}")
    return dst


def _bed(src, scene_dur, dst, note):
    run([FF, "-y", "-stream_loop", "-1", "-i", src, "-t", f"{scene_dur:.3f}",
         "-af", f"afade=t=in:st=0:d={BED_FADE_SEC},afade=t=out:st={max(0.0, scene_dur - BED_FADE_SEC):.3f}:d={BED_FADE_SEC}",
         "-ar", str(SR), "-ac", "2", dst], note)
    return dst


def etap3(proverka, timeline):
    got = cp_load("03_sceny.json")
    if got and all(files_exist(os.path.join(HERE, v["файл"])) for v in got["сцены"].values()):
        print("etap3: чек-пойнт на месте, пропускаю", file=sys.stderr)
        return got
    mix = proverka["mix"]
    podlozhka = proverka["_oform_files"].get("podlozhka")
    if not podlozhka:
        raise OtkazRenderera("oformlenie.podlozhka не задана — под речью нечему играть")
    rec = {"_правило": (
        "Уровень подложки выставляется ИЗМЕРЕНИЕМ: первый гейн считается по интегральной громкости "
        "(speech_I − bg_below_speech_db − bed_I), затем зазор перемеряется в НАСТОЯЩЕЙ паузе речи "
        "(окна из etap2) по среднеквадратичному уровню и гейн уточняется циклом до допуска "
        f"{BED_TOLERANCE_DB} дБ (не больше {BED_MAX_ITER} кругов). Так Дефект 1 Замера 5 (фон громче речи) "
        "не может вернуться: число проверяется там же, где его слышно. sidechaincompress — ВТОРОЙ слой "
        "поверх правильного базового уровня, а не единственный."), "сцены": {}}

    for sid, tl in timeline["сцены"].items():
        dur = tl["длительность_с"]
        sp = _speech_bus(sid, tl, dur, os.path.join(D_SCENY, f"{sid}_rech.wav"))
        bed_raw = _bed(podlozhka, dur, os.path.join(D_SCENY, f"{sid}_podlozhka_raw.wav"),
                       f"подложка сцены {sid}: зацикливание на {dur:.3f} с + fade {BED_FADE_SEC} с")
        sp_e, bed_e = ebur128(sp, f"{sid} речь"), ebur128(bed_raw, f"{sid} подложка")
        gain = round((sp_e["I_LUFS"] - mix["bg_below_speech_db"]) - bed_e["I_LUFS"], 2)

        sp_samples, _ = read_wav_mono(sp)
        rech_okna = [(r["начало_с"] + 0.15, r["конец_с"] - 0.05) for r in tl["реплики"]]
        rech_db = float(np.mean([d for d in (rms_db(sp_samples, SR, a, b) for a, b in rech_okna) if d]))
        if not tl["окна_настоящих_пауз"]:
            raise OtkazRenderera(
                f"сцена {sid}: в тайм-лайне нет ни одной настоящей паузы речи длиннее {PAUSE_MIN_SEC} с — "
                "зазор фон/речь мерить негде. Увеличь pause_after между репликами в партитуре.")

        krugi, duck_vybor, scene_path = [], None, os.path.join(D_SCENY, f"{sid}.wav")
        for it in range(BED_MAX_ITER):
            bed_att = os.path.join(D_SCENY, f"{sid}_podlozhka_{it}.wav")
            run([FF, "-y", "-i", bed_raw, "-af", f"volume={gain}dB", "-ar", str(SR), "-ac", "2", bed_att],
                f"подложка {sid}: статичный гейн {gain} дБ (круг {it})")
            # Дакинг: attack/release — из партитуры; ratio подбирается ЗАМЕРОМ под duck_db
            # (Замер 5 показал: готовое число приглушения с другого сигнала не переносится).
            # Перебор делается ОДИН раз: у sidechaincompress величина приглушения в дБ зависит
            # от сигнала-триггера (речи), а не от уровня самой подложки — значит круги выставления
            # уровня подложки его не меняют, и гонять перебор заново на каждом круге нечестно
            # дорого и бессмысленно (проверяется тем, что измеренное приглушение на последнем
            # круге пишется заново, см. «приглушение_на_итоговом_круге_дБ»).
            if duck_vybor is None:
                duck_varianty, best = {}, None
                for ratio in (1.2, 1.5, 2, 3, 4, 6, 10, 20):
                    dst = os.path.join(D_SCENY, f"{sid}_duck_r{ratio}.wav")
                    params = (f"threshold=0.03:ratio={ratio}:attack={mix['duck_attack_ms']}"
                              f":release={mix['duck_release_ms']}:makeup=1")
                    run([FF, "-y", "-i", bed_att, "-i", sp, "-filter_complex",
                         f"[0:a][1:a]sidechaincompress={params}[bd]", "-map", "[bd]",
                         "-ar", str(SR), "-ac", "2", dst], f"дакинг {sid} ratio={ratio}")
                    pre, _ = read_wav_mono(bed_att)
                    post, _ = read_wav_mono(dst)
                    pary = [(rms_db(pre, SR, a, b), rms_db(post, SR, a, b)) for a, b in rech_okna]
                    red = float(np.mean([p - q for p, q in pary if p is not None and q is not None]))
                    duck_varianty[f"ratio={ratio}"] = {
                        "параметры": params, "измеренное_приглушение_под_речью_дБ": round(red, 2)}
                    if best is None or abs(red - mix["duck_db"]) < abs(best[1] - mix["duck_db"]):
                        best = (ratio, red, params)
                duck_vybor = {"выбран_ratio": best[0], "параметры": best[2],
                              "запрошено_duck_db": mix["duck_db"],
                              "измеренное_приглушение_на_переборе_дБ": round(best[1], 2),
                              "расхождение_дБ": round(best[1] - mix["duck_db"], 2),
                              "все_варианты": duck_varianty,
                              "как_выбран": "перебором ratio с замером приглушения на ЭТОЙ речи; "
                                            "attack/release взяты из партитуры без подбора"}
            ducked = os.path.join(D_SCENY, f"{sid}_podlozhka_ducked_{it}.wav")
            run([FF, "-y", "-i", bed_att, "-i", sp, "-filter_complex",
                 f"[0:a][1:a]sidechaincompress={duck_vybor['параметры']}[bd]", "-map", "[bd]",
                 "-ar", str(SR), "-ac", "2", ducked], f"дакинг {sid} выбранным ratio (круг {it})")
            pre, _ = read_wav_mono(bed_att)
            post, _ = read_wav_mono(ducked)
            pary = [(rms_db(pre, SR, a, b), rms_db(post, SR, a, b)) for a, b in rech_okna]
            duck_vybor["приглушение_на_итоговом_круге_дБ"] = round(
                float(np.mean([p - q for p, q in pary if p is not None and q is not None])), 2)
            run([FF, "-y", "-i", ducked, "-i", sp, "-filter_complex",
                 "amix=inputs=2:duration=longest:normalize=0[m]", "-map", "[m]",
                 "-ar", str(SR), "-ac", "2", scene_path], f"сцена {sid}: речь + приглушённая подложка")

            sc_samples, _ = read_wav_mono(scene_path)
            fon_db = float(np.mean([d for d in (rms_db(sc_samples, SR, p["от_с"], p["до_с"])
                                                for p in tl["окна_настоящих_пауз"]) if d]))
            rech_v_scene_db = float(np.mean([d for d in (rms_db(sc_samples, SR, a, b) for a, b in rech_okna) if d]))
            zazor = rech_v_scene_db - fon_db
            krugi.append({"круг": it, "гейн_подложки_дБ": gain,
                          "речь_в_сцене_дБ_скз": round(rech_v_scene_db, 2),
                          "фон_в_настоящей_паузе_дБ_скз": round(fon_db, 2),
                          "зазор_дБ": round(zazor, 2),
                          "цель_bg_below_speech_db": mix["bg_below_speech_db"],
                          "расхождение_дБ": round(zazor - mix["bg_below_speech_db"], 2)})
            if abs(zazor - mix["bg_below_speech_db"]) <= BED_TOLERANCE_DB:
                break
            gain = round(gain - (mix["bg_below_speech_db"] - zazor), 2)

        rec["сцены"][sid] = {
            "длительность_с": dur,
            "речь_шина_LUFS": sp_e["I_LUFS"], "подложка_сырая_LUFS": bed_e["I_LUFS"],
            "речь_окна_скз_дБ": round(rech_db, 2),
            "круги_выставления_уровня": krugi,
            "итоговый_гейн_подложки_дБ": gain,
            "дакинг": duck_vybor,
            "каналов": probe_channels(scene_path),
            "файл": os.path.relpath(scene_path, HERE),
            "файл_речи": os.path.relpath(sp, HERE),
        }
        cp_save("03_sceny.json", rec)
        print(f"etap3: сцена {sid} сведена", file=sys.stderr)
    return cp_save("03_sceny.json", rec)


# ---------------------------------------------------------------------------
# ЭТАП 4. Сборка выпуска: заставка -> сцены через отбивки -> концовка, кроссфейды.

def _to48(src, dst, note):
    run([FF, "-y", "-i", src, "-ar", str(SR), "-ac", "2", dst], note)
    return dst


def etap4(proverka, sceny):
    got = cp_load("04_sborka.json")
    if got and files_exist(os.path.join(HERE, got["файл"])):
        print("etap4: чек-пойнт на месте, пропускаю", file=sys.stderr)
        return got
    oform, mix = proverka["_oform_files"], proverka["mix"]
    order = []
    if "zastavka" in oform:
        order.append(("zastavka", _to48(oform["zastavka"], os.path.join(D_SBORKA, "zastavka.wav"),
                                        "заставка -> 48к стерео")))
    scene_ids = list(sceny["сцены"].keys())
    for k, sid in enumerate(scene_ids):
        if k and "otbivka" in oform:
            order.append((f"otbivka_{k}", _to48(oform["otbivka"], os.path.join(D_SBORKA, f"otbivka_{k}.wav"),
                                                f"отбивка {k} -> 48к стерео")))
        order.append((f"scene:{sid}", os.path.join(HERE, sceny["сцены"][sid]["файл"])))
    if "kontsovka" in oform:
        order.append(("kontsovka", _to48(oform["kontsovka"], os.path.join(D_SBORKA, "kontsovka.wav"),
                                         "концовка -> 48к стерео")))

    lens = [probe_duration(p) for _, p in order]
    cur, cur_len, offsets, perehody = order[0][1], lens[0], {order[0][0]: 0.0}, []
    okna_krossfeidov = []
    for k in range(1, len(order)):
        name, path = order[k]
        c_want = float(mix["crossfade_sec"])
        c = min(c_want, 0.4 * min(cur_len, lens[k]))
        c = round(max(c, 0.0), 3)
        dst = os.path.join(D_SBORKA, f"acc_{k:02d}.wav")
        if c > 0.01:
            run([FF, "-y", "-i", cur, "-i", path, "-filter_complex",
                 f"[0:a][1:a]acrossfade=d={c}:c1=tri:c2=tri[x]", "-map", "[x]",
                 "-ar", str(SR), "-ac", "2", dst], f"кроссфейд {c} с: ...{name}")
        else:
            run([FF, "-y", "-i", cur, "-i", path, "-filter_complex",
                 "[0:a][1:a]concat=n=2:v=0:a=1[x]", "-map", "[x]",
                 "-ar", str(SR), "-ac", "2", dst], f"стык встык (кроссфейд невозможен): {name}")
        offsets[name] = round(cur_len - c, 4)
        if c > 0.01:
            okna_krossfeidov.append({"от_с": round(cur_len - c, 4), "до_с": round(cur_len, 4),
                                     "стык": f"{order[k-1][0]} -> {name}"})
        perehody.append({"к_элементу": name, "кроссфейд_запрошен_с": c_want, "кроссфейд_применён_с": c,
                         "ограничение": None if abs(c - c_want) < 1e-6 else
                         "урезан до 40% короткого из двух соседей, иначе acrossfade съедает элемент целиком"})
        cur, cur_len = dst, cur_len + lens[k] - c
    final = os.path.join(D_SBORKA, "sborka.wav")
    shutil.copyfile(cur, final)
    izmer = probe_duration(final)

    rec = {
        "_правило": ("порядок: заставка -> сцена -> отбивка -> сцена ... -> концовка; "
                     "каждый стык — acrossfade на crossfade_sec, но не длиннее 40% короткого из двух "
                     "соседних кусков (иначе кроссфейд съедает короткую отбивку целиком) — урезание "
                     "показано числом в «переходы»."),
        "порядок": [n for n, _ in order],
        "длительности_с": {n: round(l, 3) for (n, _), l in zip(order, lens)},
        "переходы": perehody,
        "смещения_в_выпуске_с": offsets,
        "окна_кроссфейдов_с": okna_krossfeidov,
        "_зачем_окна_кроссфейдов": ("в этих участках звучат ДВА куска сразу — измерять там уровень "
                                     "речи или фона нельзя. Приёмка (etap6) обрезает по ним свои окна "
                                     "и говорит, если окно пришлось выбросить."),
        "длительность_расчётная_с": round(cur_len, 4),
        "длительность_измеренная_с": round(izmer, 4),
        "расхождение_расчёт_измерение_с": round(abs(izmer - cur_len), 4),
        "каналов": probe_channels(final),
        "файл": os.path.relpath(final, HERE),
    }
    return cp_save("04_sborka.json", rec)


# ---------------------------------------------------------------------------
# ЭТАП 5. Мастеринг: loudnorm в target_lufs, две прохода, линейный режим.

TP_CEILING_DBTP = -1.0


def _loudnorm_measure(src, target, note):
    _, err = run([FF, "-y", "-i", src, "-af",
                  f"loudnorm=I={target}:TP={TP_CEILING_DBTP}:LRA=11:print_format=json", "-f", "null", "-"],
                 note)
    m = re.search(r"\{[^{}]*\"input_i\"[\s\S]*?\}", err)
    if not m:
        raise OtkazRenderera("loudnorm (замер) не вернул JSON — мастеринг вслепую не делаем")
    return json.loads(m.group(0))


def etap5(proverka, sborka):
    """Мастеринг в target_lufs ОДНИМ постоянным гейном (loudnorm linear=true).

    Почему не просто loudnorm: прогон 2 этого замера поймал, что loudnorm САМ
    уходит в режим `dynamic`, когда запрошенную громкость нельзя взять постоянным
    гейном под потолком истинного пика (сборка: I=-19,92 LUFS при TP=-1,21 dBTP,
    то есть пик-фактор 18,7 дБ, а −16 LUFS под −1 dBTP допускают максимум 15 дБ).
    Динамический режим подтягивает тихие места сильнее громких — измеренный зазор
    фон/речь просел с 20 дБ в сцене до 15-17 дБ в выпуске. Это ровно Дефект 1
    Замера 5, вернувшийся с другой стороны: не фон стал громче, а мастеринг поднял
    фон в паузах. Починка: СНАЧАЛА убрать лишний пик-фактор настоящим пиковым
    ограничителем (`alimiter` — трогает только пики, тело сигнала и паузы не
    двигает), и только потом нормализовать постоянным гейном."""
    got = cp_load("05_master.json")
    if got and files_exist(os.path.join(HERE, got["файл"])):
        print("etap5: чек-пойнт на месте, пропускаю", file=sys.stderr)
        return got
    src = os.path.join(HERE, sborka["файл"])
    target = proverka["mix"]["target_lufs"]
    dst = os.path.join(D_MASTER, f"{proverka['release_id']}.wav")

    meas0 = _loudnorm_measure(src, target, "loudnorm замер сборки (до ограничителя)")
    i0, tp0 = float(meas0["input_i"]), float(meas0["input_tp"])
    zapas = TP_CEILING_DBTP - target            # сколько пик-фактора допускает пара (I, TP)
    pik_faktor = tp0 - i0
    krugi, cur = [], src
    meas = meas0
    for it in range(3):
        need = target - float(meas["input_i"])
        predskaz_tp = float(meas["input_tp"]) + need
        krugi.append({"круг": it, "I_LUFS": float(meas["input_i"]), "TP_dBTP": float(meas["input_tp"]),
                      "нужен_гейн_дБ": round(need, 2), "предсказанный_пик_после_гейна_dBTP": round(predskaz_tp, 2),
                      "режим_который_выбрал_бы_loudnorm": meas.get("normalization_type")})
        if predskaz_tp <= TP_CEILING_DBTP + 0.05 and meas.get("normalization_type") == "linear":
            break
        # ограничиваем пики ровно настолько, чтобы после нужного гейна уложиться в потолок
        limit_dbfs = TP_CEILING_DBTP - need - 0.3
        limit_lin = 10 ** (limit_dbfs / 20.0)
        lim_path = os.path.join(D_MASTER, f"ogranichitel_{it}.wav")
        run([FF, "-y", "-i", cur, "-af",
             f"alimiter=limit={limit_lin:.6f}:level=disabled:attack=5:release=50",
             "-ar", str(SR), "-ac", "2", lim_path],
            f"alimiter: потолок {limit_dbfs:.2f} дБФС (круг {it})")
        krugi[-1]["ограничитель_потолок_дБФС"] = round(limit_dbfs, 2)
        cur = lim_path
        meas = _loudnorm_measure(cur, target, f"loudnorm замер после ограничителя (круг {it})")
        krugi[-1]["после_ограничителя_I_LUFS"] = float(meas["input_i"])
        krugi[-1]["после_ограничителя_TP_dBTP"] = float(meas["input_tp"])

    run([FF, "-y", "-i", cur, "-af",
         f"loudnorm=I={target}:TP={TP_CEILING_DBTP}:LRA=11:measured_I={meas['input_i']}:"
         f"measured_TP={meas['input_tp']}:measured_LRA={meas['input_lra']}:"
         f"measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:linear=true",
         "-ar", str(SR), "-ac", "2", dst], "loudnorm проход 2 (применение, linear=true)")
    rec = {
        "_правило": ("мастеринг обязан быть ОДНИМ постоянным гейном, иначе он сам ломает выставленный "
                     "в etap3 зазор фон/речь (поймано прогоном 2: loudnorm ушёл в dynamic и поднял фон "
                     "в паузах на ~8 дБ). Поэтому: сперва пиковый ограничитель ровно на лишний "
                     "пик-фактор, потом linear=true. Режим последнего замера назван ниже — если он всё "
                     "ещё dynamic, это сказано, а не замолчано."),
        "цель_target_lufs": target, "потолок_истинного_пика_dBTP": TP_CEILING_DBTP,
        "пик_фактор_сборки_дБ": round(pik_faktor, 2),
        "допустимый_пик_фактор_для_этой_пары_дБ": round(zapas, 2),
        "ограничитель_понадобился": cur != src,
        "круги": krugi,
        "замер_перед_применением": meas,
        "режим_нормализации": meas.get("normalization_type"),
        "вход_для_применения": os.path.relpath(cur, HERE),
        "файл": os.path.relpath(dst, HERE),
    }
    return cp_save("05_master.json", rec)


# ---------------------------------------------------------------------------
# ЭТАП 6. ПРИЁМКА ЧИСЛОМ.

def _norm_text(t):
    t = t.lower().replace("ё", "е")
    t = re.sub(r"[^\w\s]", " ", t)
    return " ".join(t.split())


def _slovnoe_sovpadenie(etalon, raspozn):
    a, b = _norm_text(etalon).split(), _norm_text(raspozn).split()
    sm = difflib.SequenceMatcher(None, a, b)
    sovp = sum(bl.size for bl in sm.get_matching_blocks())
    return round(sovp / max(1, len(a)), 4)


def etap6(proverka, timeline, sceny, sborka, master):
    final = os.path.join(HERE, master["файл"])
    mix = proverka["mix"]
    e = ebur128(final, "итоговый выпуск")
    dur = probe_duration(final)
    samples, _ = read_wav_mono(final)

    # Карта: окно сцены в выпуске = смещение сцены + время внутри сцены. Окна,
    # попавшие в кроссфейд (там звучат два куска сразу), обрезаются или выбрасываются
    # — первый прогон этого замера именно на этом и сломался: «фон» в хвостовой паузе
    # сцены оказался концовкой выпуска, и зазор показал 10,8 дБ вместо 20.
    kross = sborka.get("окна_кроссфейдов_с", [])

    def _obrezat(a, b):
        """Наибольший кусок [a,b], не пересекающийся ни с одним кроссфейдом."""
        куски = [(a, b)]
        for k in kross:
            новые = []
            for x, y in куски:
                if k["до_с"] <= x or k["от_с"] >= y:
                    новые.append((x, y))
                    continue
                if x < k["от_с"]:
                    новые.append((x, min(y, k["от_с"])))
                if y > k["до_с"]:
                    новые.append((max(x, k["до_с"]), y))
            куски = новые
        return max(куски, key=lambda p: p[1] - p[0]) if куски else None

    okna_rechi, okna_pauz, vybrosheno = [], [], []
    for sid, tl in timeline["сцены"].items():
        off = sborka["смещения_в_выпуске_с"][f"scene:{sid}"]
        for r in tl["реплики"]:
            a, b = off + r["начало_с"] + 0.15, off + r["конец_с"] - 0.05
            cl = _obrezat(a, b)
            if cl is None or cl[1] - cl[0] < 0.25:
                vybrosheno.append({"что": "окно речи", "eid": r["eid"],
                                   "причина": "целиком попало в кроссфейд"})
                continue
            okna_rechi.append({"eid": r["eid"], "текст": r["текст"], "персонаж": r["персонаж"],
                               "от_с": round(cl[0], 4), "до_с": round(cl[1], 4),
                               "обрезано_кроссфейдом_с": round((b - a) - (cl[1] - cl[0]), 4),
                               "в_сцене_от_с": r["начало_с"], "сцена": sid})
        for p in tl["окна_настоящих_пауз"]:
            a, b = off + p["от_с"], off + p["до_с"]
            cl = _obrezat(a, b)
            if cl is None or cl[1] - cl[0] < PAUSE_MIN_SEC:
                vybrosheno.append({"что": "окно паузы", "сцена": sid, "между": p["между"],
                                   "причина": f"после обрезки по кроссфейду осталось меньше {PAUSE_MIN_SEC} с"})
                continue
            okna_pauz.append({"сцена": sid, "от_с": round(cl[0], 4), "до_с": round(cl[1], 4),
                              "обрезано_кроссфейдом_с": round((b - a) - (cl[1] - cl[0]), 4),
                              "в_сцене_от_с": p["от_с"], "между": p["между"]})
    if not okna_pauz:
        raise OtkazRenderera("после обрезки по кроссфейдам не осталось ни одного окна настоящей паузы — "
                             "зазор фон/речь мерить негде; уменьши crossfade_sec или удлини паузы")

    # Проверка, что окно паузы — ДЕЙСТВИТЕЛЬНО пауза: в шине речи сцены там тихо.
    proverka_pauz = []
    for sid, tl in timeline["сцены"].items():
        sp_samples, _ = read_wav_mono(os.path.join(HERE, sceny["сцены"][sid]["файл_речи"]))
        rech_lvl = float(np.mean([d for d in (rms_db(sp_samples, SR, r["начало_с"] + 0.15, r["конец_с"] - 0.05)
                                               for r in tl["реплики"]) if d]))
        for p in tl["окна_настоящих_пауз"]:
            lvl = rms_db(sp_samples, SR, p["от_с"], p["до_с"])
            proverka_pauz.append({"сцена": sid, "окно": [p["от_с"], p["до_с"]],
                                  "уровень_шины_речи_в_окне_дБ": round(lvl, 2) if lvl else None,
                                  "уровень_шины_речи_под_репликами_дБ": round(rech_lvl, 2),
                                  "это_настоящая_пауза": bool(lvl is not None and lvl < rech_lvl - 30)})

    rech_db = [rms_db(samples, SR, w["от_с"], w["до_с"]) for w in okna_rechi]
    fon_db = [rms_db(samples, SR, w["от_с"], w["до_с"]) for w in okna_pauz]
    rech_sred = float(np.mean([d for d in rech_db if d is not None]))
    fon_sred = float(np.mean([d for d in fon_db if d is not None]))
    zazor = rech_sred - fon_sred

    # Зазор ПО КАЖДОЙ СЦЕНЕ отдельно: среднее по выпуску скрывает сцену, где фон полез
    # вверх (именно так первый прогон усреднил 19,4 дБ в одной сцене и 10,8 в другой).
    po_scenam = {}
    for sid in timeline["сцены"]:
        r = [rms_db(samples, SR, w["от_с"], w["до_с"]) for w in okna_rechi if w["сцена"] == sid]
        f = [rms_db(samples, SR, w["от_с"], w["до_с"]) for w in okna_pauz if w["сцена"] == sid]
        r = [x for x in r if x is not None]
        f = [x for x in f if x is not None]
        if not r or not f:
            po_scenam[sid] = {"зазор_дБ": None, "причина": "нет пригодных окон речи или пауз"}
            continue
        g = float(np.mean(r)) - float(np.mean(f))
        po_scenam[sid] = {"речь_дБ_скз": round(float(np.mean(r)), 2),
                          "фон_в_паузе_дБ_скз": round(float(np.mean(f)), 2),
                          "зазор_дБ": round(g, 2),
                          "расхождение_дБ": round(g - mix["bg_below_speech_db"], 2),
                          "сошлось": bool(abs(g - mix["bg_below_speech_db"]) <= GAP_TOLERANCE_DB)}
    hudshaya = max((v for v in po_scenam.values() if v.get("зазор_дБ") is not None),
                   key=lambda v: abs(v["расхождение_дБ"]), default=None)

    # Обратная расшифровка: клипы реплик из ИТОГОВОГО файла + весь файл целиком.
    asr = cp_load("06_asr.json")
    if not asr:
        klipy = []
        for w in okna_rechi:
            kp = os.path.join(D_KLIPY, f"{w['eid']}_iz_vypuska.wav")
            run([FF, "-y", "-i", final, "-ss", f"{max(0, w['от_с'] - 0.15):.3f}",
                 "-to", f"{w['до_с'] + 0.25:.3f}", "-ar", "16000", "-ac", "1", kp],
                f"вырезка {w['eid']} из выпуска")
            klipy.append((w, kp))
        helper = os.path.join(HERE, "whisper_rech.py")
        env = dict(os.environ)
        env["HF_HOME"] = os.path.join(STEND, "whisper", "cache")
        env["HF_HUB_OFFLINE"] = "1"
        paths = [p for _, p in klipy] + [final]
        t0 = time.time()
        p = subprocess.run(["timeout", "2400", sys.executable, helper] + paths,
                           cwd=STEND, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        print(f"etap6: whisper [{time.time()-t0:.0f}s] rc={p.returncode}", file=sys.stderr)
        if p.returncode != 0:
            raise OtkazRenderera(f"whisper_rech.py не справился: {p.stderr[-2000:]}")
        asr = json.loads(p.stdout.strip().splitlines()[-1])
        asr["_клипы"] = {w["eid"]: os.path.relpath(kp, HERE) for w, kp in klipy}
        asr["_целиком"] = os.path.relpath(final, HERE)
        cp_save("06_asr.json", asr)

    rasshifrovki = []
    for w in okna_rechi:
        kp = os.path.join(HERE, asr["_клипы"][w["eid"]])
        a = asr.get(kp) or asr.get(os.path.abspath(kp)) or {}
        txt = a.get("текст", "")
        rasshifrovki.append({
            "eid": w["eid"], "персонаж": w["персонаж"], "оригинал": w["текст"], "расшифровка": txt,
            "доля_совпадения_посимвольно": round(difflib.SequenceMatcher(
                None, _norm_text(w["текст"]), _norm_text(txt)).ratio(), 4),
            "доля_совпадения_по_словам": _slovnoe_sovpadenie(w["текст"], txt),
            "исход": a.get("исход"),
        })
    celikom = asr.get(final) or asr.get(os.path.abspath(final)) or {}
    ves_text = " ".join(w["текст"] for w in okna_rechi)

    sred_slov = round(float(np.mean([r["доля_совпадения_по_словам"] for r in rasshifrovki])), 4)
    verdikty = {
        "громкость": {
            "цель_target_lufs": mix["target_lufs"], "измерено_LUFS": e["I_LUFS"],
            "расхождение_LU": round(e["I_LUFS"] - mix["target_lufs"], 2) if e["I_LUFS"] is not None else None,
            "допуск_LU": LUFS_TOLERANCE,
            "сошлось": bool(e["I_LUFS"] is not None and abs(e["I_LUFS"] - mix["target_lufs"]) <= LUFS_TOLERANCE),
        },
        "зазор_фон_речь": {
            "цель_bg_below_speech_db": mix["bg_below_speech_db"],
            "измерено_дБ": round(zazor, 2), "расхождение_дБ": round(zazor - mix["bg_below_speech_db"], 2),
            "допуск_дБ": GAP_TOLERANCE_DB,
            "по_сценам": po_scenam,
            "худшая_сцена_расхождение_дБ": hudshaya["расхождение_дБ"] if hudshaya else None,
            "окна_выброшенные_из_замера": vybrosheno,
            "сошлось": bool(all(v.get("сошлось") for v in po_scenam.values())
                            and abs(zazor - mix["bg_below_speech_db"]) <= GAP_TOLERANCE_DB),
            "как_мерено": ("среднеквадратичный уровень в окнах НАСТОЯЩИХ пауз речи (etap2: после конца "
                           "реплики + отступ + полное duck_release_ms) против среднего уровня в окнах "
                           "реплик — обе стороны одной мерой. Первые полсекунды выпуска в расчёт не "
                           "входят вовсе: там заставка."),
            "окна_пауз": okna_pauz, "уровни_в_паузах_дБ": [round(d, 2) for d in fon_db if d is not None],
            "уровни_в_репликах_дБ": [round(d, 2) for d in rech_db if d is not None],
            "проверка_что_окна_пауз_настоящие": proverka_pauz,
        },
        "разброс_громкости": {"LRA_LU": e["LRA_LU"],
                              "комментарий": "LRA выпуска целиком: оформление громче речи по замыслу, "
                                             "поэтому это число про выпуск, а не про речь."},
        "пики": {"истинный_пик_dBFS_ebur128": e["pik_dBFS"],
                 "выборочный_пик_и_скз_astats": astats_peak(final),
                 "потолок_мастеринга_dBTP": -1.0,
                 "сошлось": bool(e["pik_dBFS"] is not None and e["pik_dBFS"] <= -0.9)},
        "длительность": {"измерено_с": round(dur, 3),
                         "расчёт_сборки_с": sborka["длительность_расчётная_с"],
                         "расхождение_с": round(abs(dur - sborka["длительность_расчётная_с"]), 4)},
        "обратная_расшифровка": {
            "по_репликам": rasshifrovki,
            "средняя_доля_совпадения_по_словам": sred_slov,
            "порог": ASR_MIN_RATIO,
            "сошлось": bool(sred_slov >= ASR_MIN_RATIO),
            "весь_файл_целиком": {"расшифровка": celikom.get("текст"), "исход": celikom.get("исход"),
                                  "доля_совпадения_по_словам_со_всеми_репликами":
                                      _slovnoe_sovpadenie(ves_text, celikom.get("текст", ""))},
            "модель": asr.get("_модель"), "загрузка_модели_с": asr.get("_загрузка_модели_с"),
        },
        "вдохи": timeline["вдохи"],
        "реверберация": {"запрошено": None, "исполнено": None},
    }
    rech_cp = cp_load("01_rech.json")
    verdikty["реверберация"] = rech_cp["реверберация"]
    verdikty["эмоции"] = {
        "запрошено_пометок_emotion": sum(1 for v in rech_cp["элементы"].values()
                                          if v.get("emotion_пометка_не_исполняется")),
        "исполнено": 0,
        "правило": "emotion — пометка для человека. Громкостью не подделывается (Замер 5, Дефект 6б: "
                   "измерено, что доля вокализованных кадров от громкости не меняется — тихий голос "
                   "не становится шёпотом).",
    }
    итог = {
        "release_id": proverka["release_id"],
        "файл_выпуска": os.path.relpath(final, HERE),
        "sha256": sha256_of(final),
        "каналов": probe_channels(final),
        "ebur128": e,
        "приёмка": verdikty,
        "всё_сошлось": all(v.get("сошлось") for v in (
            verdikty["громкость"], verdikty["зазор_фон_речь"], verdikty["пики"],
            verdikty["обратная_расшифровка"])),
        "_оговорка": ("«сошлось» считается только по четырём проверкам с объявленными допусками "
                      "(громкость, зазор, пики, расшифровка). Вдохи, эмоции и реверберация — "
                      "названные пробелы, они в приёмку по порогу не входят и показаны числами выше."),
    }
    return cp_save("priyomka.json", итог)


# ---------------------------------------------------------------------------

STAGES = ["etap0", "etap1", "etap2", "etap3", "etap4", "etap5", "etap6"]
STAGE_FILES = {"etap0": ["00_proverka.json"], "etap1": ["01_rech.json"], "etap2": ["02_timeline.json"],
               "etap3": ["03_sceny.json"], "etap4": ["04_sborka.json"], "etap5": ["05_master.json"],
               "etap6": ["06_asr.json", "priyomka.json"]}


def main():
    args = [a for a in sys.argv[1:]]
    zanovo = None
    if "--zanovo" in args:
        i = args.index("--zanovo")
        zanovo = args[i + 1]
        del args[i:i + 2]
    partitura = args[0] if args else os.path.join(HERE, "proba_partitura.json")
    if zanovo:
        if zanovo not in STAGES:
            raise OtkazRenderera(f"--zanovo {zanovo}: этапы — {', '.join(STAGES)}")
        for st in STAGES[STAGES.index(zanovo):]:
            for f in STAGE_FILES[st]:
                p = cp_path(f)
                if os.path.exists(p):
                    os.remove(p)
                    print(f"снят чек-пойнт {f}", file=sys.stderr)

    t0 = time.time()
    pr = etap0(partitura)
    if "_scenes_obj" not in pr:  # пришли из чек-пойнта — дособерём объекты сцен
        p = json.load(open(partitura, encoding="utf-8"))
        pr["_scenes_obj"] = [_resolve_scene(s, partitura)[0] for s in p["scenes"]]
        pr["_oform_files"] = {}
        for role, rel in p["oformlenie"].items():
            cand = rel if os.path.isabs(rel) else os.path.join(STEND, rel)
            if not os.path.exists(cand):
                cand = os.path.join(os.path.dirname(os.path.abspath(partitura)), rel)
            pr["_oform_files"][role] = cand
    print("=== etap0 (разбор партитуры) готов ===", file=sys.stderr)
    rech = etap1(pr)
    print("=== etap1 (речь) готов ===", file=sys.stderr)
    tl = etap2(pr, rech)
    print("=== etap2 (тайм-лайн) готов ===", file=sys.stderr)
    sc = etap3(pr, tl)
    print("=== etap3 (сцены) готов ===", file=sys.stderr)
    sb = etap4(pr, sc)
    print("=== etap4 (сборка) готов ===", file=sys.stderr)
    ms = etap5(pr, sb)
    print("=== etap5 (мастеринг) готов ===", file=sys.stderr)
    pm = etap6(pr, tl, sc, sb, ms)
    print("=== etap6 (приёмка) готов ===", file=sys.stderr)
    print(json.dumps({"файл": pm["файл_выпуска"], "всё_сошлось": pm["всё_сошлось"],
                      "LUFS": pm["ebur128"]["I_LUFS"],
                      "зазор_дБ": pm["приёмка"]["зазор_фон_речь"]["измерено_дБ"],
                      "время_прогона_с": round(time.time() - t0, 1)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
