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

# Каталог выхода — СВОЙ на каждую партитуру (out/<имя файла партитуры>/): иначе прогон
# другой партитуры затирает чек-пойнты и приёмку предыдущей, и «возобновляемость» молча
# превращается в «подхватил чужие числа». Задаётся в main() до первого этапа.
OUT = D_RECH = D_SCENY = D_SBORKA = D_MASTER = D_KLIPY = None


def _setup_out(stem):
    global OUT, D_RECH, D_SCENY, D_SBORKA, D_MASTER, D_KLIPY
    OUT = os.path.join(HERE, "out", stem)
    D_RECH = os.path.join(OUT, "rech")
    D_SCENY = os.path.join(OUT, "sceny")
    D_SBORKA = os.path.join(OUT, "sborka")
    D_MASTER = os.path.join(OUT, "master")
    D_KLIPY = os.path.join(OUT, "klipy")
    for d in (OUT, D_RECH, D_SCENY, D_SBORKA, D_MASTER, D_KLIPY):
        os.makedirs(d, exist_ok=True)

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
ENGINES_CONNECTED = ("silero", "piper")

# --- Piper (Замер 8): голоса стенда и их лицензии, проверенные по MODEL_CARD в
# --- Замере 4 (zamery-4/compare_voices.py). Лицензия пишется В ЗАПИСЬ КАЖДОЙ РЕПЛИКИ,
# --- потому что курс публикуется открыто: «движок бесплатный» и «голос можно
# --- опубликовать» — разные утверждения.
PIPER_DIR = os.path.join(STEND, "piper", "voices")
PIPER_LICENSES = {
    "denis":  {"датасет": "OHF-Voice/voice-datasets", "лицензия": "CC0", "публикуемо": True},
    "dmitri": {"датасет": "OHF-Voice/voice-datasets", "лицензия": "CC0", "публикуемо": True},
    "irina":  {"датасет": "RHVoice/RHVoice", "лицензия": "Unknown (не указана в MODEL_CARD)",
               "публикуемо": False},
    "ruslan": {"датасет": "ruslan-corpus.github.io", "лицензия": "CC BY-NC-SA 4.0",
               "публикуемо": False},
}

# --- Эффекты (Замер 8). Два типа элементов сцены сверх `speech`:
# ---   sfx          — звучит СВОИМ куском времени (двигает часы сцены, как реплика);
# ---   sfx_overlay  — звучит ПОВЕРХ реплики (часы сцены не двигает вовсе).
SFX_TYPES = ("sfx", "sfx_overlay")

# Полный список ключей оформления (FORMAT-PARTITURY-v2.md, правка 13.12.2026).
# ВСЕ необязательные: отсутствие ключа и `null` одинаково значат «слоя нет».
OFORM_KEYS = ("zastavka", "podvodka", "podlozhka", "otbivka", "znak_glavy", "kontsovka")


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


def _otpechatok(proverka, rech=None):
    """Отпечаток ВХОДА этапов 2-5: sha256 партитуры + ключи и длительности реплик.

    Зачем: чек-пойнт, который проверяет только НАЛИЧИЕ своих файлов, молча
    переиспользуется после правки партитуры — поймано пробой на правленой пробной
    партитуре (прогон занял 1,9 с и не заметил, что у реплики изменился текст).
    Этапы 2-5 сверяют отпечаток и пересчитываются, если вход изменился."""
    telo = {"партитура": proverka.get("_партитура_sha256"), "mix": proverka.get("mix")}
    if rech:
        telo["реплики"] = sorted((k, v.get("ключ_содержимого"), v.get("длительность_итог_с"))
                                 for k, v in rech["элементы"].items())
    return hashlib.sha256(json.dumps(telo, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def _cp_svezh(name, otpechatok, *files):
    """Чек-пойнт годен, если он есть, его отпечаток совпал и файлы на месте."""
    got = cp_load(name)
    if not got or got.get("_отпечаток_входа") != otpechatok:
        return None
    if files and not files_exist(*files):
        return None
    return got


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
    elif eng == "piper":
        preset = e.get("voice_preset")
        onnx, _ = _piper_paths(preset or "")
        if not preset or not os.path.exists(onnx):
            est = sorted(n[6:-12] for n in os.listdir(PIPER_DIR) if n.endswith("-medium.onnx")) \
                if os.path.isdir(PIPER_DIR) else []
            otkazy.append(f"{addr}: у Piper нет голоса «{preset}» на стенде "
                          f"({os.path.relpath(onnx, STEND)}). Есть: {', '.join(est) or '— ничего'}")
        else:
            lic = PIPER_LICENSES.get(preset)
            if lic is None:
                predupr.append(f"{addr}: голос Piper «{preset}» не числится в реестре лицензий "
                               "Замера 4 — публикуемость НЕ проверена")
            elif not lic["публикуемо"]:
                predupr.append(f"{addr}: голос Piper «{preset}» — лицензия «{lic['лицензия']}», "
                               "публиковать НЕЛЬЗЯ (курс выходит открыто). Публикуемые голоса "
                               "Piper на стенде: denis, dmitri (оба CC0)")
            if (e.get("phonetic_text") or "").count("+"):
                predupr.append(f"{addr}: в phonetic_text {e['phonetic_text'].count('+')} знак(ов) "
                               "ударения «+» — для Piper они СНИМАЮТСЯ (Замер 1: читает как символ). "
                               "Ударение этому движку не передаётся вовсе — это пробел, не подмена")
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


def _sfx_file(rel, partitura_path):
    """Путь к файлу эффекта: от корня стенда, иначе рядом с партитурой."""
    cand = rel if os.path.isabs(rel) else os.path.join(STEND, rel)
    if not os.path.exists(cand):
        c2 = os.path.join(os.path.dirname(os.path.abspath(partitura_path)), rel)
        cand = c2 if os.path.exists(c2) else cand
    return cand


def _check_sfx_entry(e, addr, sc, idx, otkazy, predupr, sfx_files):
    """Проверка элемента эффекта. Генератора звука по описанию нет (Замер 5, Дефект 2):
    `prompt` без `file` — отказ, а не синтетический шум."""
    if not e.get("file"):
        otkazy.append(f"{addr}: sfx без поля file"
                      + (f" (есть только prompt «{e['prompt']}»)" if e.get("prompt") else "")
                      + " — генератора звука по описанию на стенде нет (Замер 5, Дефект 2)")
        return
    path = _sfx_file(e["file"], sfx_files["_партитура"])
    if not os.path.exists(path):
        otkazy.append(f"{addr}: файла эффекта нет на диске ({e['file']}). Честный отказ — "
                      "подмены «похожим» звуком нет.")
        return
    sfx_files[f"{sc.get('scene_id')}__{idx}"] = path
    pan = e.get("pan", 0.0)
    if not -1.0 <= pan <= 1.0:
        otkazy.append(f"{addr}: pan={pan} вне диапазона [-1, 1]")
    for pole in ("trim_sec", "fade_in_sec", "fade_out_sec"):
        v = e.get(pole)
        if v is not None and (not isinstance(v, (int, float)) or v < 0):
            otkazy.append(f"{addr}: {pole}={v!r} — должно быть неотрицательным числом секунд")
    if e["type"] == "sfx_overlay":
        over = e.get("over", "prev")
        if over not in ("prev", "next") and not isinstance(over, int):
            otkazy.append(f"{addr}: over={over!r} — допустимо «prev», «next» или номер элемента сцены")
        if isinstance(over, int) and not (0 <= over < len(sc.get("timeline", []))):
            otkazy.append(f"{addr}: over={over} — в сцене {len(sc.get('timeline', []))} элементов")
        if e.get("pause_after"):
            predupr.append(f"{addr}: pause_after у sfx_overlay игнорируется — наложение не двигает "
                           "часы сцены вовсе (на то оно и наложение)")
    if e.get("reverb_send"):
        predupr.append(f"{addr}: reverb_send на эффекте не исполняется — импульсной характеристики "
                       "на диске нет (тот же пробел, что у речи)")


def etap0(partitura_path):
    got = cp_load("00_proverka.json")
    if got and got.get("_партитура_sha256") == sha256_of(partitura_path):
        print("etap0: чек-пойнт на месте, пропускаю", file=sys.stderr)
        return got
    p = json.load(open(partitura_path, encoding="utf-8"))
    otkazy, predupr = [], []
    sfx_files = {"_партитура": partitura_path}

    for key in ("release_id", "oformlenie", "mix", "scenes"):
        if key not in p:
            otkazy.append(f"в партитуре нет обязательного блока «{key}»")
    mix = p.get("mix", {})
    for key in ("target_lufs", "bg_below_speech_db", "duck_db", "duck_attack_ms",
                "duck_release_ms", "crossfade_sec"):
        if key not in mix:
            otkazy.append(f"mix: нет поля «{key}» — рендерер не угадывает сведение за партитуру")

    oform, oform_files, oform_pusto = p.get("oformlenie", {}) or {}, {}, []
    for role, rel in oform.items():
        if role not in OFORM_KEYS:
            otkazy.append(f"oformlenie.{role}: формат v2 такого ключа не знает. Известные: "
                          + ", ".join(OFORM_KEYS))
            continue
        if rel is None:
            oform_pusto.append(role)   # `null` — норма: слоя нет, это не ошибка входа
            continue
        cand = rel if os.path.isabs(rel) else os.path.join(STEND, rel)
        if not os.path.exists(cand):
            cand2 = os.path.join(os.path.dirname(os.path.abspath(partitura_path)), rel)
            cand = cand2 if os.path.exists(cand2) else cand
        if not os.path.exists(cand):
            otkazy.append(f"oformlenie.{role}: файла нет на диске ({rel}). Честный отказ — "
                          "синтетической подменой оформление не заполняется (Замер 5, Дефект 2).")
        else:
            oform_files[role] = cand
    oform_pusto += [k for k in OFORM_KEYS if k not in oform]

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
            elif e.get("type") in SFX_TYPES:
                _check_sfx_entry(e, addr, sc, i, otkazy, predupr, sfx_files)
            else:
                otkazy.append(f"{addr}: тип «{e.get('type')}» рендерер не знает. Известные: "
                              "speech, " + ", ".join(SFX_TYPES))

    if otkazy:
        raise OtkazRenderera("партитура не принята:\n  - " + "\n  - ".join(otkazy))

    rec = {
        "_партитура": os.path.relpath(os.path.abspath(partitura_path), HERE),
        "_партитура_путь": os.path.abspath(partitura_path),
        "_партитура_sha256": sha256_of(partitura_path),
        "release_id": p["release_id"], "genre": p.get("genre"),
        "mix": mix,
        "оформление_файлы": {k: os.path.relpath(v, STEND) for k, v in oform_files.items()},
        "оформление_длительности_с": {k: round(probe_duration(v), 3) for k, v in oform_files.items()},
        "оформление_слоёв_нет": sorted(set(oform_pusto)),
        "_оформление_правило": ("все шесть ключей необязательные; отсутствие ключа и null одинаково "
                                "значат «слоя нет» и ошибкой входа не являются. Порядок сборки — "
                                "заставка -> подводка -> (знак главы) сцена -> отбивка -> (знак главы) "
                                "сцена ... -> концовка."),
        "сцены": [sc.get("scene_id") for sc in scenes],
        "сцены_источник": scene_src,
        "предупреждения_не_блокирующие": predupr,
        "эффекты_файлы": {k: os.path.relpath(v, STEND) for k, v in sfx_files.items()
                          if not k.startswith("_")},
        "эффекты_длительности_исходников_с": {k: round(probe_duration(v), 3)
                                              for k, v in sfx_files.items() if not k.startswith("_")},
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


def _piper_paths(preset):
    onnx = os.path.join(PIPER_DIR, f"ru_RU-{preset}-medium.onnx")
    cfg = onnx + ".json"
    return onnx, cfg


def _piper_voice(preset):
    """Голос Piper грузится один раз на прогон (ONNX + конфиг из кеша стенда)."""
    if not hasattr(_piper_voice, "_v"):
        _piper_voice._v, _piper_voice._load_s = {}, {}
    if preset not in _piper_voice._v:
        from piper import PiperVoice
        onnx, cfg = _piper_paths(preset)
        if not os.path.exists(onnx):
            est = sorted(n[6:-12] for n in os.listdir(PIPER_DIR) if n.endswith("-medium.onnx"))
            raise OtkazRenderera(
                f"voice_preset «{preset}» у Piper на стенде нет ({os.path.relpath(onnx, STEND)}). "
                f"Есть: {', '.join(est)}")
        t0 = time.time()
        _piper_voice._v[preset] = PiperVoice.load(onnx, config_path=cfg)
        _piper_voice._load_s[preset] = round(time.time() - t0, 2)
    return _piper_voice._v[preset]


def _snyat_znak_udareniya(text):
    """Piper читает «+» как СИМВОЛ (Замер 1) — для него знак снимается, а не
    оставляется «на всякий случай». Возвращает (текст, сколько знаков снято)."""
    return text.replace("+", ""), text.count("+")


def _synth_piper(e, dst):
    """Piper: ONNX-голос стенда, 22,05 кГц -> пересэмплирование в SR рендерера.

    Три вещи названы честно прямо в записи реплики:
      1. знак ударения `+` СНИМАЕТСЯ (Замер 1: Piper произносит его как «плюс»);
      2. SSML Piper не принимает вовсе — вопросительного подъёма последнего слова,
         который делает путь Silero, здесь нет (пробел, не равенство движков);
      3. побайтной воспроизводимости НЕТ: измерено в Замере 8 — два синтеза одного
         и того же текста одним голосом дают разные файлы и разную длительность
         (2,334 с против 2,357 с, +23 мс). Шум семплируется ВНУТРИ графа ONNX:
         фиксация np.random.seed не помогает (проверено), помогает только
         noise_scale=0 — но это другой звук. Поэтому файл кешируется по ключу
         содержимого, ровно как формат предписывает для невоспроизводимых движков.
    """
    from piper.config import SynthesisConfig
    preset = e.get("voice_preset")
    voice = _piper_voice(preset)
    src_text = e.get("phonetic_text") or e["text"]
    text, snyato = _snyat_znak_udareniya(src_text)
    syn = SynthesisConfig(length_scale=1.0)   # точный speed даёт atempo ПОСЛЕ синтеза
    raw22 = dst + ".piper22k.wav"
    with wave.open(raw22, "wb") as wf:
        voice.synthesize_wav(text, wf, syn_config=syn)
    with wave.open(raw22, "rb") as wf:
        sr_native, n_native = wf.getframerate(), wf.getnframes()
    run([FF, "-y", "-i", raw22, "-ar", str(SR), "-ac", "1", dst],
        f"Piper {preset}: пересэмплирование {sr_native} -> {SR} Гц")
    os.remove(raw22)
    lic = PIPER_LICENSES.get(preset, {"лицензия": "неизвестна (голоса нет в реестре Замера 4)",
                                      "публикуемо": None})
    return {
        "движок": "piper", "модель": f"ru_RU-{preset}-medium (ONNX, piper-tts)", "голос": preset,
        "лицензия_голоса": lic,
        "частота_движка_Гц": sr_native, "пересэмплировано_в_Гц": SR,
        "знаков_ударения_снято": snyato,
        "текст_отданный_движку": text,
        "ssml": None,
        "вопросительный_подъём_последнего_слова": False,
        "_про_ssml": ("Piper SSML не принимает — приём Замера 5 (подъём последнего слова "
                      "вопроса через <prosody pitch=\"x-high\">) на этом движке НЕ исполняется. "
                      "Это пробел движка, а не равенство путей."),
        "воспроизводим_побайтно": False,
        "_про_воспроизводимость": ("измерено: два синтеза одного текста дают разные файлы и "
                                   "длительность (2,334 / 2,357 с). Шум внутри графа ONNX, "
                                   "np.random.seed не помогает. Файл кешируется по ключу "
                                   "содержимого — так формат и предписывает для невоспроизводимых."),
        "загрузка_модели_с": getattr(_piper_voice, "_load_s", {}).get(preset),
    }


def _synth(e, dst):
    eng = e.get("voice_engine")
    if eng == "silero":
        return _synth_silero(e, dst)
    if eng == "piper":
        return _synth_piper(e, dst)
    raise OtkazRenderera(
        f"движок «{eng}» не подключён — заглушки, которая молча сделала бы вид, что он есть, "
        "в этом рендерере нет. Подключённые движки: " + ", ".join(ENGINES_CONNECTED) + ". "
        "Что нужно, чтобы подключить: для gateway:<модель> и polly — учётные данные и кеш "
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


RECH_KEY_FIELDS = ("voice_engine", "voice_preset", "text", "phonetic_text",
                   "speed", "pitch_semitones", "gain_db", "pan", "reverb_send")


def _rech_key(e):
    """Ключ реплики по СОДЕРЖИМОМУ, а не по номеру в сцене: синтез и вся обработка
    речи зависят ровно от полей ниже. Переставили реплики местами, добавили сцену,
    поменяли pause_after/overlap_prev_sec/emotion — звук ТОТ ЖЕ, пересинтезировать
    нечего (Silero воспроизводим побайтно, это измерено в Замере 5). Поэтому файлы
    речи называются ключом содержимого, и повторная сборка трогает только те реплики,
    чей ТЕКСТ или параметры голоса действительно изменились."""
    telo = {k: e.get(k) for k in RECH_KEY_FIELDS}
    telo["_ir"] = os.path.basename(_ir_file()) if (e.get("reverb_send") or 0) > 0 and _ir_file() else None
    return hashlib.sha256(json.dumps(telo, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def etap1(proverka):
    got = cp_load("01_rech.json")
    # Сверяем не только наличие файлов, но и то, что ключи СОДЕРЖИМОГО реплик в
    # чек-пойнте совпадают с тем, что сейчас в партитуре: иначе правка текста
    # реплики пропускается молча (поймано пробой на правленой пробной партитуре —
    # прогон занял 1,9 с и не заметил изменившегося текста).
    nuzhno = {}
    for sc in proverka["_scenes_obj"]:
        for i, e in enumerate(sc.get("timeline", [])):
            if e.get("type") == "speech":
                nuzhno[f"{sc['scene_id']}__{i:02d}_{e.get('character', 'bez_imeni')}"] = _rech_key(e)
    if (got and got.get("_версия_именования") == "по_содержимому"
            and {k: v.get("ключ_содержимого") for k, v in got["элементы"].items()} == nuzhno
            and all(files_exist(os.path.join(HERE, v["файл"])) for v in got["элементы"].values())):
        print("etap1: чек-пойнт на месте, пропускаю", file=sys.stderr)
        return got
    if got:
        got["элементы"] = {k: v for k, v in got.get("элементы", {}).items()
                           if nuzhno.get(k) == v.get("ключ_содержимого")}
    rec = got or {"элементы": {}, "реверберация": {}, "движки": {}}
    if rec.get("_версия_именования") != "по_содержимому":
        rec = {"элементы": {}, "реверберация": {}, "движки": {}}
    rec["_версия_именования"] = "по_содержимому"
    ir = _ir_file()
    rev_zapros, rev_ispoln, pereispolzovano, sintezirovano = 0, 0, 0, 0

    for sc in proverka["_scenes_obj"]:
        sid = sc["scene_id"]
        for i, e in enumerate(sc.get("timeline", [])):
            if e.get("type") != "speech":
                continue
            eid = f"{sid}__{i:02d}_{e.get('character', 'bez_imeni')}"
            key = _rech_key(e)
            kk = key[:16]
            final = os.path.join(D_RECH, f"{kk}.wav")
            rs = float(e.get("reverb_send", 0.0) or 0.0)
            if rs > 0:
                rev_zapros += 1
            if files_exist(final):
                # Файл этой реплики уже лежит на диске под ключом своего СОДЕРЖИМОГО —
                # не пересинтезируем и не переобрабатываем. Запись в чек-пойнте могла
                # относиться к другому номеру/сцене (реплику переставили) — тогда её
                # просто пересобираем из готового файла, без единого вызова движка.
                prezhniy = rec["элементы"].get(eid)
                if prezhniy and prezhniy.get("ключ_содержимого") == key:
                    pereispolzovano += 1
                    continue
                rec["элементы"][eid] = {
                    "сцена": sid, "номер_в_сцене": i, "персонаж": e.get("character"),
                    "текст": e.get("text"), "emotion_пометка_не_исполняется": e.get("emotion"),
                    "ключ_содержимого": key, "движок": e.get("voice_engine"),
                    "голос": e.get("voice_preset"),
                    "speed_партитуры": e.get("speed", 1.0),
                    "pitch_semitones_партитуры": e.get("pitch_semitones", 0.0),
                    "gain_db_партитуры": e.get("gain_db", 0.0), "pan_партитуры": e.get("pan", 0.0),
                    "reverb_send": {"запрошено": rs, "исполнено": bool(rs > 0 and ir)},
                    "длительность_итог_с": round(probe_duration(final), 4),
                    "каналов": probe_channels(final), "sha256": sha256_of(final),
                    "файл": os.path.relpath(final, HERE),
                    "переиспользован_готовый_файл": True,
                    "_почему": "ключ содержимого совпал с уже синтезированной репликой — движок не вызывался",
                }
                pereispolzovano += 1
                cp_save("01_rech.json", rec)
                continue
            sintezirovano += 1
            r = {"сцена": sid, "номер_в_сцене": i, "персонаж": e.get("character"),
                 "текст": e.get("text"), "emotion_пометка_не_исполняется": e.get("emotion"),
                 "ключ_содержимого": key}
            raw = os.path.join(D_RECH, f"{kk}_0_raw.wav")
            if not files_exist(raw):
                t0 = time.time()
                r.update(_synth(e, raw))
                r["синтез_с"] = round(time.time() - t0, 2)
            else:
                r["движок"] = e.get("voice_engine")
                r["синтез_с"] = None
                r["заметка"] = "сырой синтез уже лежал на диске (возобновление прогона)"
            r["длительность_сырого_с"] = round(probe_duration(raw), 4)

            sp_path = os.path.join(D_RECH, f"{kk}_1_speed.wav")
            _primenit_speed(raw, sp_path, float(e.get("speed", 1.0)), r)
            r["speed_партитуры"] = e.get("speed", 1.0)
            r["длительность_после_speed_с"] = round(probe_duration(sp_path), 4)
            ozhid = r["длительность_сырого_с"] / float(e.get("speed", 1.0))
            r["ожидаемая_после_speed_с"] = round(ozhid, 4)
            r["отклонение_от_ожидаемой_с"] = round(abs(r["длительность_после_speed_с"] - ozhid), 4)

            pt_path = os.path.join(D_RECH, f"{kk}_2_pitch.wav")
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
                    rev_path = os.path.join(D_RECH, f"{kk}_3_rev.wav")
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

    rec["пересборка"] = {
        "реплик_синтезировано_в_этот_прогон": sintezirovano,
        "реплик_переиспользовано_по_ключу_содержимого": pereispolzovano,
        "правило": ("файл речи называется ключом содержимого (sha256 от полей " + ", ".join(RECH_KEY_FIELDS)
                    + "), поэтому повторная сборка после правки партитуры трогает только те реплики, "
                    "у которых изменился текст или параметры голоса. Перестановка реплик, правка "
                    "pause_after / overlap_prev_sec / emotion пересинтеза не вызывает."),
    }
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
    otp = _otpechatok(proverka, rech)
    got = _cp_svezh("02_timeline.json", otp)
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
    sceny, vdoh_zapros, vdoh_ispoln, perebivaniya = {}, 0, 0, []
    effekty_vsego, effekty_ispoln = 0, 0
    for sc in proverka["_scenes_obj"]:
        sid = sc["scene_id"]
        t, repliki, prev_end, prev_pause = zachin, [], None, 0.0
        effekty, poz = [], {}
        for i, e in enumerate(sc.get("timeline", [])):
            if e.get("type") == "sfx":
                # Эффект СВОИМ куском времени: двигает часы сцены ровно как реплика,
                # и так же умеет накладываться на предыдущий элемент (overlap_prev_sec).
                effekty_vsego += 1
                path = _sfx_file(e["file"], proverka["_партитура_путь"])
                src_dur = probe_duration(path)
                dur = min(src_dur, float(e["trim_sec"])) if e.get("trim_sec") else src_dur
                ov = float(e.get("overlap_prev_sec", 0.0) or 0.0)
                start = max(zachin, prev_end - ov) if (ov > 0 and prev_end is not None) else t
                zap = {"eid": f"{sid}__{i:02d}_sfx", "тип": "sfx", "номер_в_сцене": i,
                       "файл_источник": os.path.relpath(path, STEND),
                       "заметка": e.get("zametka") or e.get("prompt"),
                       "начало_с": round(start, 4), "конец_с": round(start + dur, 4),
                       "длительность_с": round(dur, 4),
                       "длительность_источника_с": round(src_dur, 4),
                       "trim_sec": e.get("trim_sec"), "gain_db": e.get("gain_db", 0.0),
                       "pan": e.get("pan", 0.0), "fade_in_sec": e.get("fade_in_sec", 0.0),
                       "fade_out_sec": e.get("fade_out_sec", 0.0),
                       "overlap_prev_sec": ov, "pause_after_с": e.get("pause_after", 0.0),
                       "поверх_чего": None, "исполнен": True}
                effekty.append(zap)
                effekty_ispoln += 1
                poz[i] = (start, start + dur)
                prev_end, prev_pause = start + dur, float(e.get("pause_after", 0.0) or 0.0)
                t = prev_end + prev_pause
                continue
            if e.get("type") == "sfx_overlay":
                effekty_vsego += 1
                continue   # наложения расставляются вторым проходом: «over: next» смотрит вперёд
            if e.get("type") != "speech":
                continue
            eid = f"{sid}__{i:02d}_{e.get('character', 'bez_imeni')}"
            dur = rech["элементы"][eid]["длительность_итог_с"]
            bb, ba = e.get("breath_before"), e.get("breath_after")
            for b in (bb, ba):
                if b not in (None, 0, 0.0):
                    vdoh_zapros += 1
            # overlap_prev_sec — настоящее перебивание: реплика начинается РАНЬШЕ, чем
            # кончилась предыдущая. Взаимоисключимо с pause_after предыдущей: побеждает
            # overlap, и это сказано здесь и в приёмке числом, а не выбрано молча.
            ov = float(e.get("overlap_prev_sec", 0.0) or 0.0)
            if ov > 0 and prev_end is not None:
                start = max(zachin, prev_end - ov)
                факт = round(prev_end - start, 4)
                зап = {"сцена": sid, "реплика": eid, "overlap_prev_sec_запрошен": ov,
                       "наложение_исполнено_с": факт,
                       "pause_after_предыдущей_с": prev_pause,
                       "решение": ("overlap_prev_sec победил pause_after предыдущей реплики "
                                   f"({prev_pause} с отброшено)") if prev_pause else
                                  "конфликта нет: у предыдущей реплики pause_after не задан"}
                if факт < ov - 0.001:
                    зап["урезано"] = ("наложение урезано зачином сцены — раньше её начала реплика "
                                      "сдвинуться не может")
                perebivaniya.append(зап)
            else:
                start = t
                if ov > 0:
                    perebivaniya.append({"сцена": sid, "реплика": eid, "overlap_prev_sec_запрошен": ov,
                                         "наложение_исполнено_с": 0.0,
                                         "решение": "это первая реплика сцены — накладывать не на что"})
            repliki.append({
                "eid": eid, "персонаж": e.get("character"), "текст": e.get("text"),
                "файл": rech["элементы"][eid]["файл"],
                "начало_с": round(start, 4), "конец_с": round(start + dur, 4),
                "длительность_с": round(dur, 4),
                "pause_after_с": e.get("pause_after", 0.0),
                "overlap_prev_sec": ov,
                "breath_before_запрошен": bb, "breath_after_запрошен": ba,
                "breath_исполнено_с": 0.0,
            })
            poz[i] = (start, start + dur)
            prev_end, prev_pause = start + dur, float(e.get("pause_after", 0.0) or 0.0)
            t = prev_end + prev_pause

        # --- Второй проход: наложения (sfx_overlay). Часы сцены они не двигают вовсе —
        # --- эффект ложится ПОВЕРХ названного элемента, со сдвигом offset_sec от его начала.
        for i, e in enumerate(sc.get("timeline", [])):
            if e.get("type") != "sfx_overlay":
                continue
            eid = f"{sid}__{i:02d}_sfx_overlay"
            over = e.get("over", "prev")
            if isinstance(over, int):
                yakor = over
            elif over == "next":
                yakor = next((j for j in sorted(poz) if j > i), None)
            else:
                yakor = next((j for j in sorted(poz, reverse=True) if j < i), None)
            path = _sfx_file(e["file"], proverka["_партитура_путь"])
            src_dur = probe_duration(path)
            dur = min(src_dur, float(e["trim_sec"])) if e.get("trim_sec") else src_dur
            if yakor is None or yakor not in poz:
                effekty.append({"eid": eid, "тип": "sfx_overlay", "номер_в_сцене": i,
                                "файл_источник": os.path.relpath(path, STEND),
                                "заметка": e.get("zametka"), "исполнен": False,
                                "почему": (f"over={over!r} не на что навесить: подходящего элемента "
                                           "в сцене нет. Эффект НЕ положен — молчаливой догадки "
                                           "«куда-нибудь в начало» здесь нет.")})
                continue
            start = max(0.0, poz[yakor][0] + float(e.get("offset_sec", 0.0) or 0.0))
            effekty.append({
                "eid": eid, "тип": "sfx_overlay", "номер_в_сцене": i,
                "файл_источник": os.path.relpath(path, STEND),
                "заметка": e.get("zametka"),
                "поверх_чего": {"номер_элемента": yakor, "over_запрошен": over,
                                "начало_якоря_с": round(poz[yakor][0], 4),
                                "конец_якоря_с": round(poz[yakor][1], 4),
                                "offset_sec": e.get("offset_sec", 0.0)},
                "начало_с": round(start, 4), "конец_с": round(start + dur, 4),
                "длительность_с": round(dur, 4), "длительность_источника_с": round(src_dur, 4),
                "trim_sec": e.get("trim_sec"), "gain_db": e.get("gain_db", 0.0),
                "pan": e.get("pan", 0.0), "fade_in_sec": e.get("fade_in_sec", 0.0),
                "fade_out_sec": e.get("fade_out_sec", 0.0),
                "выходит_за_конец_якоря_с": round(max(0.0, (start + dur) - poz[yakor][1]), 4),
                "исполнен": True,
            })
            effekty_ispoln += 1
            t = max(t, start + dur)   # сцена не обрывается посреди наложения
        total = round(t + hvost, 4)

        # Окна эффектов: в них звучит ЭФФЕКТ, а не фон, — мерить там зазор фон/речь
        # нельзя, иначе собачий визг в паузе будет посчитан как «громкий фон» и
        # испортит число, которым принимают сведение. Поэтому окна пауз режутся
        # по окнам эффектов, и каждое урезание/выбрасывание названо числом ниже.
        okna_eff = [(x["начало_с"] - PAUSE_EDGE_SEC, x["конец_с"] + PAUSE_EDGE_SEC
                     + mix["duck_release_ms"] / 1000.0)
                    for x in effekty if x.get("исполнен")]

        def _bez_effektov(a, b):
            куски = [(a, b)]
            for ea, eb in okna_eff:
                новые = []
                for x, y in куски:
                    if eb <= x or ea >= y:
                        новые.append((x, y)); continue
                    if x < ea:
                        новые.append((x, min(y, ea)))
                    if y > eb:
                        новые.append((max(x, eb), y))
                куски = новые
            return max(куски, key=lambda q: q[1] - q[0]) if куски else None

        pauzy, pauzy_srezany_effektom = [], []

        def _dobavit_pauzu(p0, p1, mezhdu):
            if p1 - p0 < PAUSE_MIN_SEC:
                return
            cl = _bez_effektov(p0, p1)
            srezano = round((p1 - p0) - ((cl[1] - cl[0]) if cl else 0.0), 4)
            if cl is None or cl[1] - cl[0] < PAUSE_MIN_SEC:
                pauzy_srezany_effektom.append({
                    "между": mezhdu, "окно_без_эффектов_с": round(cl[1] - cl[0], 4) if cl else 0.0,
                    "окно_исходное_с": round(p1 - p0, 4),
                    "причина": f"эффект занял паузу: осталось меньше порога {PAUSE_MIN_SEC} с"})
                return
            if srezano > 0.001:
                pauzy_srezany_effektom.append({
                    "между": mezhdu, "окно_исходное_с": round(p1 - p0, 4),
                    "окно_без_эффектов_с": round(cl[1] - cl[0], 4),
                    "срезано_эффектом_с": srezano, "причина": "окно урезано, но осталось пригодным"})
            pauzy.append({"от_с": round(cl[0], 4), "до_с": round(cl[1], 4),
                          "длительность_с": round(cl[1] - cl[0], 4),
                          "срезано_эффектом_с": srezano, "между": mezhdu})

        for a, b in zip(repliki, repliki[1:]):
            _dobavit_pauzu(a["конец_с"] + PAUSE_EDGE_SEC + mix["duck_release_ms"] / 1000.0,
                           b["начало_с"] - PAUSE_EDGE_SEC, [a["eid"], b["eid"]])
        # хвост сцены — тоже настоящая пауза речи (после последней реплики), но окно
        # обязано закончиться ДО fade-out подложки и ДО кроссфейда со следующим куском.
        if repliki:
            _dobavit_pauzu(repliki[-1]["конец_с"] + PAUSE_EDGE_SEC + mix["duck_release_ms"] / 1000.0,
                           total - max(BED_FADE_SEC, float(mix["crossfade_sec"])) - 0.05,
                           [repliki[-1]["eid"], "конец сцены"])
        sceny[sid] = {"реплики": repliki, "длительность_с": total, "окна_настоящих_пауз": pauzy,
                      "эффекты": effekty,
                      "окна_пауз_урезанные_эффектом": pauzy_srezany_effektom}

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
        "_отпечаток_входа": otp,
        "сцены": sceny,
        "перебивания": {
            "записей": len(perebivaniya),
            "исполнено_наложений": sum(1 for z in perebivaniya if z.get("наложение_исполнено_с", 0) > 0),
            "правило": ("overlap_prev_sec исполняется сдвигом начала реплики назад — два голоса "
                        "реально накладываются во времени. При конфликте с pause_after предыдущей "
                        "реплики побеждает overlap_prev_sec, и запись об этом ниже."),
            "подробно": perebivaniya,
        },
        "эффекты": {
            "элементов_в_партитуре": effekty_vsego,
            "исполнено": effekty_ispoln,
            "правило": ("sfx занимает СВОЙ кусок времени (двигает часы сцены, умеет "
                        "overlap_prev_sec), sfx_overlay ложится ПОВЕРХ названного элемента "
                        "(over: prev | next | номер) со сдвигом offset_sec от его начала и часы "
                        "сцены не двигает. Эффект, которому не на что навеситься, НЕ кладётся "
                        "куда попало — он помечен «исполнен: false» с причиной."),
            "окна_эффектов_вырезаны_из_окон_пауз": (
                "да — в окне эффекта звучит эффект, а не фон; мерить там зазор фон/речь значит "
                "записать визг собаки в «громкий фон». Урезанные и выброшенные окна перечислены "
                "по сценам в «окна_пауз_урезанные_эффектом»."),
        },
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
        inputs += ["-i", os.path.join(HERE, r["файл"])]
        ms = int(round(r["начало_с"] * 1000))
        chains.append(f"[{k}:a]adelay={ms}|{ms},apad=whole_dur={scene_dur:.3f}[p{k}]")
    mix_in = "".join(f"[p{k}]" for k in range(len(tl["реплики"])))
    fc = ";".join(chains) + f";{mix_in}amix=inputs={len(tl['реплики'])}:duration=longest:normalize=0[sp]"
    run([FF, "-y"] + inputs + ["-filter_complex", fc, "-map", "[sp]",
         "-ar", str(SR), "-ac", "2", dst], f"шина речи сцены {sid}")
    return dst


def _sfx_bus(sid, tl, scene_dur, dst):
    """Шина эффектов сцены: каждый эффект обрезается (trim), получает fade, gain и
    панораму, ставится на своё время (adelay) и смешивается с остальными.

    Отдельная шина, а НЕ подмешивание в речь — потому что шина речи служит ещё двумя
    вещами: сигналом-триггером для дакинга подложки и источником окон, по которым
    меряется уровень речи. Эффект в ней испортил бы оба измерения (визг собаки
    считался бы «речью»). Приглушать подложку эффектом не надо: она и так на 20 дБ ниже.
    """
    eff = [x for x in tl.get("эффекты", []) if x.get("исполнен")]
    if not eff:
        return None
    inputs, chains = [], []
    for k, x in enumerate(eff):
        inputs += ["-i", os.path.join(STEND, x["файл_источник"])]
        af = []
        if x.get("trim_sec"):
            af.append(f"atrim=0:{float(x['trim_sec']):.3f}")
        if x.get("fade_in_sec"):
            af.append(f"afade=t=in:st=0:d={float(x['fade_in_sec']):.3f}")
        if x.get("fade_out_sec"):
            af.append(f"afade=t=out:st={max(0.0, x['длительность_с'] - float(x['fade_out_sec'])):.3f}"
                      f":d={float(x['fade_out_sec']):.3f}")
        g = float(x.get("gain_db", 0.0) or 0.0)
        if abs(g) > 1e-9:
            af.append(f"volume={g}dB")
        # Панорама эффекта: при pan=0 запись остаётся СТЕРЕО как есть (у гула толпы
        # своя ширина, и схлопывать её в точку незачем). При pan≠0 запись сводится в
        # моно и ставится законом равной мощности — тем же, что у речи: иначе
        # `pan=stereo|c0=g*c0|c1=g*c0` взял бы только левый канал источника и выбросил
        # правый. Выбор назван здесь, а не сделан молча.
        pan_v = float(x.get("pan", 0.0) or 0.0)
        if abs(pan_v) < 1e-9:
            af.append(f"aformat=sample_rates={SR}:channel_layouts=stereo")
        else:
            af.append(f"aformat=sample_rates={SR}:channel_layouts=mono")
            af.append(pan_filter(pan_v)[0])
        ms = int(round(x["начало_с"] * 1000))
        af.append(f"adelay={ms}|{ms}")
        af.append(f"apad=whole_dur={scene_dur:.3f}")
        af.append(f"atrim=0:{scene_dur:.3f}")
        chains.append(f"[{k}:a]" + ",".join(af) + f"[e{k}]")
    mix_in = "".join(f"[e{k}]" for k in range(len(eff)))
    fc = ";".join(chains) + f";{mix_in}amix=inputs={len(eff)}:duration=longest:normalize=0[sx]"
    run([FF, "-y"] + inputs + ["-filter_complex", fc, "-map", "[sx]",
         "-ar", str(SR), "-ac", "2", dst], f"шина эффектов сцены {sid} ({len(eff)} шт)")
    return dst


def _bed(src, scene_dur, dst, note):
    run([FF, "-y", "-stream_loop", "-1", "-i", src, "-t", f"{scene_dur:.3f}",
         "-af", f"afade=t=in:st=0:d={BED_FADE_SEC},afade=t=out:st={max(0.0, scene_dur - BED_FADE_SEC):.3f}:d={BED_FADE_SEC}",
         "-ar", str(SR), "-ac", "2", dst], note)
    return dst


def etap3(proverka, timeline):
    otp = timeline.get("_отпечаток_входа")
    got = cp_load("03_sceny.json")
    if (got and got.get("_отпечаток_входа") == otp
            and all(files_exist(os.path.join(HERE, v["файл"])) for v in got["сцены"].values())):
        print("etap3: чек-пойнт на месте, пропускаю", file=sys.stderr)
        return got
    got = None
    mix = proverka["mix"]
    podlozhka = proverka["_oform_files"].get("podlozhka")
    rec = {"_правило": (
        "Уровень подложки выставляется ИЗМЕРЕНИЕМ: первый гейн считается по интегральной громкости "
        "(speech_I − bg_below_speech_db − bed_I), затем зазор перемеряется в НАСТОЯЩЕЙ паузе речи "
        "(окна из etap2) по среднеквадратичному уровню и гейн уточняется циклом до допуска "
        f"{BED_TOLERANCE_DB} дБ (не больше {BED_MAX_ITER} кругов). Так Дефект 1 Замера 5 (фон громче речи) "
        "не может вернуться: число проверяется там же, где его слышно. sidechaincompress — ВТОРОЙ слой "
        "поверх правильного базового уровня, а не единственный."),
        "_отпечаток_входа": otp, "сцены": {}}

    for sid, tl in timeline["сцены"].items():
        dur = tl["длительность_с"]
        sp = _speech_bus(sid, tl, dur, os.path.join(D_SCENY, f"{sid}_rech.wav"))
        sx = _sfx_bus(sid, tl, dur, os.path.join(D_SCENY, f"{sid}_sfx.wav"))
        eff_ispoln = [x for x in tl.get("эффекты", []) if x.get("исполнен")]
        eff_blok = {
            "элементов": len(tl.get("эффекты", [])),
            "исполнено": len(eff_ispoln),
            "шина": os.path.relpath(sx, HERE) if sx else None,
            "подробно": tl.get("эффекты", []),
            "_почему_отдельная_шина": ("шина речи — ещё и сигнал-триггер дакинга и источник окон "
                                        "замера уровня речи; эффект в ней испортил бы оба измерения."),
        }
        if not podlozhka:
            # Подложки в партитуре нет (ключ отсутствует или null) — это норма формата v2.
            # Сцена = одна шина речи; зазор фон/речь в приёмке станет «не применимо».
            scene_path = os.path.join(D_SCENY, f"{sid}.wav")
            if sx:
                run([FF, "-y", "-i", sp, "-i", sx, "-filter_complex",
                     "amix=inputs=2:duration=longest:normalize=0[m]", "-map", "[m]",
                     "-ar", str(SR), "-ac", "2", scene_path], f"сцена {sid}: речь + эффекты (без подложки)")
            else:
                shutil.copyfile(sp, scene_path)
            rec["сцены"][sid] = {
                "длительность_с": dur, "подложка": None, "эффекты": eff_blok,
                "комментарий": "oformlenie.podlozhka не задана — сцена собрана из одной речи, "
                               "без фона. Зазор фон/речь мерить не на чем (см. приёмку).",
                "речь_шина_LUFS": ebur128(sp, f"{sid} речь")["I_LUFS"],
                "каналов": probe_channels(scene_path),
                "файл": os.path.relpath(scene_path, HERE),
                "файл_речи": os.path.relpath(sp, HERE),
            }
            cp_save("03_sceny.json", rec)
            continue
        bed_raw = _bed(podlozhka, dur, os.path.join(D_SCENY, f"{sid}_podlozhka_raw.wav"),
                       f"подложка сцены {sid}: зацикливание на {dur:.3f} с + fade {BED_FADE_SEC} с")
        sp_e, bed_e = ebur128(sp, f"{sid} речь"), ebur128(bed_raw, f"{sid} подложка")
        gain = round((sp_e["I_LUFS"] - mix["bg_below_speech_db"]) - bed_e["I_LUFS"], 2)

        sp_samples, _ = read_wav_mono(sp)
        rech_okna = [(r["начало_с"] + 0.15, r["конец_с"] - 0.05) for r in tl["реплики"]]
        # Для ЗАМЕРА ЗАЗОРА берём только те окна речи, на которые не наложен эффект:
        # кашель поверх реплики поднял бы «уровень речи» и завысил зазор. Для подбора
        # дакинга окна берутся все — там измеряется подложка, а не речь.
        okna_eff_s = [(x["начало_с"], x["конец_с"]) for x in eff_ispoln]
        rech_okna_chistye = [(a, b) for a, b in rech_okna
                             if not any(ea < b and eb > a for ea, eb in okna_eff_s)]
        okna_rechi_otbrosheno = len(rech_okna) - len(rech_okna_chistye)
        if not rech_okna_chistye:
            rech_okna_chistye = rech_okna
        rech_db = float(np.mean([d for d in (rms_db(sp_samples, SR, a, b) for a, b in rech_okna_chistye) if d]))
        if not tl["окна_настоящих_пауз"]:
            # Пауз нет вовсе (например, overlap_prev_sec съел их): уровень подложки
            # выставляем по интегральной громкости и ЧЕСТНО помечаем, что проверить
            # его в паузе было негде. Выдуманного числа зазора здесь не появляется.
            run([FF, "-y", "-i", bed_raw, "-af", f"volume={gain}dB", "-ar", str(SR), "-ac", "2",
                 os.path.join(D_SCENY, f"{sid}_podlozhka_0.wav")],
                f"подложка {sid}: статичный гейн {gain} дБ (пауз в сцене нет)")
            run([FF, "-y", "-i", os.path.join(D_SCENY, f"{sid}_podlozhka_0.wav"), "-i", sp,
                 "-filter_complex",
                 f"[0:a][1:a]sidechaincompress=threshold=0.03:ratio=4:attack={mix['duck_attack_ms']}"
                 f":release={mix['duck_release_ms']}:makeup=1[bd]", "-map", "[bd]",
                 "-ar", str(SR), "-ac", "2", os.path.join(D_SCENY, f"{sid}_podlozhka_ducked_0.wav")],
                f"дакинг {sid} (ratio=4 без подбора: мерить приглушение не на чем)")
            scene_path = os.path.join(D_SCENY, f"{sid}.wav")
            vhody = ["-i", os.path.join(D_SCENY, f"{sid}_podlozhka_ducked_0.wav"), "-i", sp] + (
                ["-i", sx] if sx else [])
            run([FF, "-y"] + vhody + ["-filter_complex",
                 f"amix=inputs={2 + (1 if sx else 0)}:duration=longest:normalize=0[m]", "-map", "[m]",
                 "-ar", str(SR), "-ac", "2", scene_path], f"сцена {sid}: речь + подложка + эффекты (без проверки в паузе)")
            rec["сцены"][sid] = {
                "длительность_с": dur, "подложка": os.path.relpath(podlozhka, STEND),
                "эффекты": eff_blok,
                "речь_шина_LUFS": sp_e["I_LUFS"], "подложка_сырая_LUFS": bed_e["I_LUFS"],
                "итоговый_гейн_подложки_дБ": gain,
                "круги_выставления_уровня": [],
                "уровень_проверен_в_паузе": False,
                "почему": (f"в сцене нет ни одной паузы речи длиннее {PAUSE_MIN_SEC} с — реплики идут "
                           "вплотную или накладываются (overlap_prev_sec). Гейн подложки посчитан по "
                           "интегральной громкости (speech_I − bg_below_speech_db − bed_I) и НЕ проверен "
                           "измерением; в приёмке зазор по этой сцене будет «не применимо»."),
                "дакинг": {"выбран_ratio": 4, "как_выбран": "без подбора — приглушение мерить не на чем"},
                "каналов": probe_channels(scene_path),
                "файл": os.path.relpath(scene_path, HERE),
                "файл_речи": os.path.relpath(sp, HERE),
            }
            cp_save("03_sceny.json", rec)
            continue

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
            vhody = ["-i", ducked, "-i", sp] + (["-i", sx] if sx else [])
            run([FF, "-y"] + vhody + ["-filter_complex",
                 f"amix=inputs={2 + (1 if sx else 0)}:duration=longest:normalize=0[m]", "-map", "[m]",
                 "-ar", str(SR), "-ac", "2", scene_path],
                f"сцена {sid}: речь + приглушённая подложка" + (" + эффекты" if sx else ""))

            sc_samples, _ = read_wav_mono(scene_path)
            fon_db = float(np.mean([d for d in (rms_db(sc_samples, SR, p["от_с"], p["до_с"])
                                                for p in tl["окна_настоящих_пауз"]) if d]))
            rech_v_scene_db = float(np.mean([d for d in (rms_db(sc_samples, SR, a, b)
                                                         for a, b in rech_okna_chistye) if d]))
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
            "длительность_с": dur, "подложка": os.path.relpath(podlozhka, STEND),
            "эффекты": dict(eff_blok, окон_речи_исключено_из_замера_зазора=okna_rechi_otbrosheno),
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
    otp = sceny.get("_отпечаток_входа")
    got = _cp_svezh("04_sborka.json", otp)
    if got and files_exist(os.path.join(HERE, got["файл"])):
        print("etap4: чек-пойнт на месте, пропускаю", file=sys.stderr)
        return got
    oform, mix = proverka["_oform_files"], proverka["mix"]
    order = []
    if "zastavka" in oform:
        order.append(("zastavka", _to48(oform["zastavka"], os.path.join(D_SBORKA, "zastavka.wav"),
                                        "заставка -> 48к стерео")))
    if "podvodka" in oform:
        order.append(("podvodka", _to48(oform["podvodka"], os.path.join(D_SBORKA, "podvodka.wav"),
                                        "подводка -> 48к стерео")))
    znak = _to48(oform["znak_glavy"], os.path.join(D_SBORKA, "znak_glavy.wav"),
                 "знак главы -> 48к стерео") if "znak_glavy" in oform else None
    scene_ids = list(sceny["сцены"].keys())
    for k, sid in enumerate(scene_ids):
        if k and "otbivka" in oform:
            order.append((f"otbivka_{k}", _to48(oform["otbivka"], os.path.join(D_SBORKA, f"otbivka_{k}.wav"),
                                                f"отбивка {k} -> 48к стерео")))
        if znak:
            # знак главы — отметка НАЧАЛА главы, поэтому стоит перед КАЖДОЙ сценой (сцена = глава
            # в аудиокниге). Это НАША трактовка размещения: формат называет назначение ключа, но
            # не место в порядке.
            order.append((f"znak_glavy_{k}", znak))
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
        "_отпечаток_входа": otp,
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
    otp = sborka.get("_отпечаток_входа")
    got = _cp_svezh("05_master.json", otp)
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
    zapas_kodeka, kodek_krugi = 0.0, []
    while True:
      potolok = TP_CEILING_DBTP - zapas_kodeka
      krugi, cur, meas, zapas_tp = [], src, meas0, 1.0
      for it in range(4):
          need = target - float(meas["input_i"])
          predskaz_tp = float(meas["input_tp"]) + need
          krugi.append({"круг": it, "I_LUFS": float(meas["input_i"]), "TP_dBTP": float(meas["input_tp"]),
                        "нужен_гейн_дБ": round(need, 2), "потолок_этого_прохода_dBTP": round(potolok, 2),
                        "предсказанный_пик_после_гейна_dBTP": round(predskaz_tp, 2)})
          if predskaz_tp <= potolok:
              krugi[-1]["вывод"] = "постоянный гейн укладывается под потолок пика — ограничитель не нужен"
              break
          # Ограничиваем пики ровно настолько, чтобы после нужного гейна уложиться в потолок.
          # Запас растёт по кругам: alimiter ставит потолок по ВЫБОРОЧНОМУ пику, а loudnorm
          # меряет ИСТИННЫЙ (с передискретизацией) — он измеренно выше на ~0,7-0,8 дБ.
          limit_dbfs = potolok - need - zapas_tp
          limit_lin = 10 ** (limit_dbfs / 20.0)
          lim_path = os.path.join(D_MASTER, f"ogranichitel_{it}.wav")
          run([FF, "-y", "-i", src, "-af",
               f"alimiter=limit={limit_lin:.6f}:level=disabled:attack=5:release=50",
               "-ar", str(SR), "-ac", "2", lim_path],
              f"alimiter: потолок {limit_dbfs:.2f} дБФС (круг {it})")
          krugi[-1]["ограничитель_потолок_дБФС"] = round(limit_dbfs, 2)
          krugi[-1]["запас_на_разницу_выборочного_и_истинного_пика_дБ"] = round(zapas_tp, 2)
          cur = lim_path
          meas = _loudnorm_measure(cur, target, f"loudnorm замер после ограничителя (круг {it})")
          krugi[-1]["после_ограничителя_I_LUFS"] = float(meas["input_i"])
          krugi[-1]["после_ограничителя_TP_dBTP"] = float(meas["input_tp"])
          zapas_tp += 0.5

    # Применение: ОДИН постоянный гейн (volume), не loudnorm-проход. Причина — не вкусовая:
    # у loudnorm режим (linear/dynamic) решается внутри прохода применения и в JSON ЗАМЕРА
    # всегда печатается "dynamic", то есть проверить его заранее нельзя (поймано прогоном 3:
    # ограничитель уже дал запас, а loudnorm всё равно рапортовал dynamic). Постоянный гейн
    # не имеет режимов вовсе, а попадание в цель проверяется ebur128 ПОСЛЕ применения.
      need = round(target - float(meas["input_i"]), 2)
      run([FF, "-y", "-i", cur, "-af", f"volume={need}dB", "-ar", str(SR), "-ac", "2", dst],
          f"мастеринг: постоянный гейн {need} дБ")
      proverka_posle = ebur128(dst, "мастер после гейна")
      popravka = None
      if proverka_posle["I_LUFS"] is not None and abs(proverka_posle["I_LUFS"] - target) > 0.3:
          popravka = round(target - proverka_posle["I_LUFS"], 2)
          tmp = os.path.join(D_MASTER, "popravka.wav")
          shutil.move(dst, tmp)
          run([FF, "-y", "-i", tmp, "-af", f"volume={popravka}dB", "-ar", str(SR), "-ac", "2", dst],
              f"мастеринг: поправка {popravka} дБ по измерению")
          proverka_posle = ebur128(dst, "мастер после поправки")

    # Сжатый файл рядом с мастером: в git идёт ТОЛЬКО он (мастер-wav — 45 МБ на 4 минуты).
    # Выбран Opus 96 кбит/с: это тот же кодек и тот же порядок битрейта, которым уже ужато
    # оформление стенда (oformlenie/prepared/*.opus, 9,1 -> 2,2 МБ без слышимой потери), он
    # заметно экономнее mp3 на речи, и 48 кГц — его родная частота (mp3 пришлось бы
    # пересэмплировать). Приёмочные числа считаются по WAV, но громкость и пик сжатого
    # ИЗМЕРЯЮТСЯ отдельно: кодирование меняет истинный пик, и вылет за потолок надо видеть
    # числом (см. priyomka.json -> "сжатый_файл").
      szhatiy = os.path.join(D_MASTER, f"{proverka['release_id']}.opus")
      run([FF, "-y", "-i", dst, "-c:a", "libopus", "-b:a", "96k", "-vbr", "on",
           "-application", "audio", "-ar", str(SR), "-ac", "2", szhatiy],
          f"сжатие выпуска в Opus 96 кбит/с ({proverka['release_id']}.opus)")

      # ПРОВЕРКА ПО СЖАТОМУ: кодек поднимает истинный пик (измерено на этом материале
      # +0,2…+0,8 дБ), и слушателю уедет именно сжатый файл. Если он вылез за потолок —
      # перемастерить с запасом под кодек, а не сообщить об этом задним числом. Запас
      # считается ИЗ ИЗМЕРЕНИЯ, не из догадки; кругов не больше трёх.
      szh_pik = ebur128(szhatiy, "сжатый выпуск: пик")["pik_dBFS"]
      kodek_krugi.append({"круг": len(kodek_krugi), "запас_под_кодек_дБ": round(zapas_kodeka, 2),
                          "потолок_мастера_dBTP": round(potolok, 2),
                          "пик_мастера_dBFS": proverka_posle["pik_dBFS"],
                          "пик_сжатого_dBFS": szh_pik,
                          "прирост_пика_от_кодека_дБ": round(szh_pik - proverka_posle["pik_dBFS"], 2)
                          if None not in (szh_pik, proverka_posle["pik_dBFS"]) else None})
      # Остановка не только по числу кругов, но и по ОТСУТСТВИЮ улучшения: измерено на
      # пробном выпуске, что опускание потолка мастера с −1,0 до −1,9 dBTP не сдвинуло пик
      # сжатого (−0,6 -> −0,9 -> −0,9), потому что перелёт кодека РОС (0,8 -> 1,0 -> 1,2 дБ)
      # — ограничитель делал тело плотнее, и Opus переливался сильнее. Дальше давить
      # ограничителем значит портить звук ради числа, которое от этого не двигается.
      ulucshenie = None
      if len(kodek_krugi) > 1 and None not in (szh_pik, kodek_krugi[-2]["пик_сжатого_dBFS"]):
          ulucshenie = round(kodek_krugi[-2]["пик_сжатого_dBFS"] - szh_pik, 2)
          kodek_krugi[-1]["улучшение_против_прошлого_круга_дБ"] = ulucshenie
      if (szh_pik is not None and szh_pik > TP_CEILING_DBTP and len(kodek_krugi) < 3
              and (ulucshenie is None or ulucshenie >= 0.1)):
          zapas_kodeka += (szh_pik - TP_CEILING_DBTP) + 0.2
          kodek_krugi[-1]["решение"] = f"пик сжатого выше потолка — перемастерить с запасом {zapas_kodeka:.2f} дБ"
          continue
      if szh_pik is not None and szh_pik <= TP_CEILING_DBTP:
          kodek_krugi[-1]["решение"] = "пик сжатого под потолком"
      elif ulucshenie is not None and ulucshenie < 0.1:
          kodek_krugi[-1]["решение"] = (
              "перемастеринг остановлен: прошлый круг не сдвинул пик сжатого (улучшение "
              f"{ulucshenie} дБ) — перелёт даёт сам кодек на плотном теле сигнала, "
              "ограничителем он не лечится. Дальше давить значит портить звук ради числа. "
              "В приёмке проверка по сжатому помечена как НЕ сошлась — это настоящий остаток, "
              "а не округление.")
      else:
          kodek_krugi[-1]["решение"] = "пик сжатого ВСЁ ЕЩЁ выше потолка, круги исчерпаны — см. приёмку"
      break

    rec = {
        "_правило": ("мастеринг обязан быть ОДНИМ постоянным гейном, иначе он сам ломает выставленный "
                     "в etap3 зазор фон/речь: прогон 2 этого замера поймал loudnorm в режиме dynamic — "
                     "фон в паузах поднялся на ~8 дБ, зазор просел с 20 до 15-17 дБ. Это Дефект 1 "
                     "Замера 5 с другой стороны. Поэтому здесь: пиковый ограничитель на лишний "
                     "пик-фактор -> постоянный гейн -> ПРОВЕРКА измерением."),
        "_отпечаток_входа": otp,
        "цель_target_lufs": target, "потолок_истинного_пика_dBTP": TP_CEILING_DBTP,
        "пик_фактор_сборки_дБ": round(pik_faktor, 2),
        "допустимый_пик_фактор_для_этой_пары_дБ": round(zapas, 2),
        "ограничитель_понадобился": cur != src,
        "запас_под_кодек_дБ": round(zapas_kodeka, 2),
        "круги_проверки_по_сжатому": kodek_krugi,
        "круги_ограничителя": krugi,
        "замер_перед_гейном": meas,
        "применённый_постоянный_гейн_дБ": need,
        "поправка_по_измерению_дБ": popravka,
        "после_мастеринга": proverka_posle,
        "вход_для_применения": os.path.relpath(cur, HERE),
        "файл": os.path.relpath(dst, HERE),
        "сжатый_файл": os.path.relpath(szhatiy, HERE),
        "сжатие": {"кодек": "libopus", "битрейт": "96k VBR", "частота": SR,
                   "размер_мастера_МБ": round(os.path.getsize(dst) / 1e6, 2),
                   "размер_сжатого_МБ": round(os.path.getsize(szhatiy) / 1e6, 2),
                   "почему_opus_96": ("тем же кодеком и в том же порядке битрейта ужато оформление "
                                      "стенда (oformlenie/prepared/*.opus: 9,1 -> 2,2 МБ без слышимой "
                                      "потери); на речи Opus экономнее mp3, 48 кГц — его родная частота. "
                                      "В git идёт только сжатый файл, мастер-wav исключён .gitignore.")},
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
            nalozhen = [x["eid"] for x in tl.get("эффекты", [])
                        if x.get("исполнен") and x["начало_с"] < r["конец_с"]
                        and x["конец_с"] > r["начало_с"]]
            okna_rechi.append({"eid": r["eid"], "текст": r["текст"], "персонаж": r["персонаж"],
                               "от_с": round(cl[0], 4), "до_с": round(cl[1], 4),
                               "обрезано_кроссфейдом_с": round((b - a) - (cl[1] - cl[0]), 4),
                               "в_сцене_от_с": r["начало_с"], "сцена": sid,
                               "наложенные_эффекты": nalozhen})
        for p in tl["окна_настоящих_пауз"]:
            a, b = off + p["от_с"], off + p["до_с"]
            cl = _obrezat(a, b)
            # Допуск 1 мс: пересчёт «время в сцене + смещение сцены» даёт окно 0,3999999 с
            # там, где в сцене ровно 0,4 — без допуска окно на границе выбрасывалось, и
            # приёмка мерила зазор по ДРУГОМУ набору окон, чем выставление уровня в etap3
            # (поймано на лекции: сцена сошлась на 20,04 дБ, приёмка показала 23,58).
            if cl is None or cl[1] - cl[0] < PAUSE_MIN_SEC - 1e-3:
                srezano = cl is not None and (cl[1] - cl[0]) < (b - a) - 1e-6
                vybrosheno.append({
                    "что": "окно паузы", "сцена": sid, "между": p["между"],
                    "длительность_в_сцене_с": round(b - a, 4),
                    "осталось_после_обрезки_с": round(cl[1] - cl[0], 4) if cl else 0.0,
                    "причина": (f"кроссфейд съел окно: осталось меньше {PAUSE_MIN_SEC} с" if srezano
                                else f"окно короче порога {PAUSE_MIN_SEC} с и без всякого кроссфейда")})
                continue
            okna_pauz.append({"сцена": sid, "от_с": round(cl[0], 4), "до_с": round(cl[1], 4),
                              "обрезано_кроссфейдом_с": round((b - a) - (cl[1] - cl[0]), 4),
                              "в_сцене_от_с": p["от_с"], "между": p["между"]})
    est_podlozhka = any(v.get("подложка") for v in sceny["сцены"].values())
    net_pauz_vovse = not okna_pauz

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

    # Для ЗАЗОРА берутся только окна речи без наложенного эффекта: кашель поверх реплики
    # поднимает уровень в окне и завышает зазор. Для расшифровки (ниже) берутся ВСЕ окна —
    # там как раз и проверяется, не съел ли эффект разборчивость.
    okna_rechi_chistye = [w for w in okna_rechi if not w["наложенные_эффекты"]] or okna_rechi
    rech_db = [rms_db(samples, SR, w["от_с"], w["до_с"]) for w in okna_rechi_chistye]
    fon_db = [rms_db(samples, SR, w["от_с"], w["до_с"]) for w in okna_pauz]
    rech_sred = float(np.mean([d for d in rech_db if d is not None]))
    fon_sred = float(np.mean([d for d in fon_db if d is not None])) if any(
        d is not None for d in fon_db) else None
    zazor = (rech_sred - fon_sred) if fon_sred is not None else None

    # Зазор ПО КАЖДОЙ СЦЕНЕ отдельно: среднее по выпуску скрывает сцену, где фон полез
    # вверх (именно так первый прогон усреднил 19,4 дБ в одной сцене и 10,8 в другой).
    po_scenam = {}
    for sid in timeline["сцены"]:
        r = [rms_db(samples, SR, w["от_с"], w["до_с"]) for w in okna_rechi_chistye if w["сцена"] == sid]
        f = [rms_db(samples, SR, w["от_с"], w["до_с"]) for w in okna_pauz if w["сцена"] == sid]
        r = [x for x in r if x is not None]
        f = [x for x in f if x is not None]
        if not r or not f:
            po_scenam[sid] = {"зазор_дБ": None, "причина": "нет пригодных окон речи или пауз"}
            continue
        g = float(np.mean(r)) - float(np.mean(f))
        po_oknam = [round(float(np.mean(r)) - x, 2) for x in f]
        po_scenam[sid] = {"речь_дБ_скз": round(float(np.mean(r)), 2),
                          "фон_в_паузе_дБ_скз": round(float(np.mean(f)), 2),
                          "зазор_по_каждой_паузе_дБ": po_oknam,
                          "разброс_между_паузами_дБ": round(max(po_oknam) - min(po_oknam), 2),
                          "_про_разброс": ("подложка — музыка, её собственный уровень по ходу петли "
                                           "гуляет на несколько дБ; поэтому зазор, измеренный в разных "
                                           "паузах одной сцены, тоже отличается. Это физика материала, "
                                           "а не разброс измерения."),
                          "зазор_дБ": round(g, 2),
                          "расхождение_дБ": round(g - mix["bg_below_speech_db"], 2),
                          "сошлось": bool(abs(g - mix["bg_below_speech_db"]) <= GAP_TOLERANCE_DB)}
    hudshaya = max((v for v in po_scenam.values() if v.get("зазор_дБ") is not None),
                   key=lambda v: abs(v["расхождение_дБ"]), default=None)

    # Обратная расшифровка: клипы реплик из ИТОГОВОГО файла + весь файл целиком.
    # Кеш расшифровки держится на sha256 САМОГО ЗВУКА, а не на имени файла: иначе после
    # правки одной реплики переиспользуется чужой текст (имя клипа не меняется), и
    # приёмка рапортует о выпуске, которого уже нет. Перерасшифровываются ровно те
    # клипы, чей звук изменился, плюс сам выпуск целиком.
    asr_cache = cp_load("06_asr.json") or {}
    shi = asr_cache.get("_sha", {})
    klipy = []
    for w in okna_rechi:
        kp = os.path.join(D_KLIPY, f"{w['eid']}_iz_vypuska.wav")
        run([FF, "-y", "-i", final, "-ss", f"{max(0, w['от_с'] - 0.15):.3f}",
             "-to", f"{w['до_с'] + 0.25:.3f}", "-ar", "16000", "-ac", "1", kp],
            f"вырезка {w['eid']} из выпуска")
        klipy.append((w, kp))
    nado = [kp for _, kp in klipy if shi.get(kp) != sha256_of(kp) or kp not in asr_cache]
    if shi.get(final) != sha256_of(final) or final not in asr_cache:
        nado.append(final)
    asr = dict(asr_cache)
    if nado:
        helper = os.path.join(HERE, "whisper_rech.py")
        env = dict(os.environ)
        env["HF_HOME"] = os.path.join(STEND, "whisper", "cache")
        env["HF_HUB_OFFLINE"] = "1"
        t0 = time.time()
        pr = subprocess.run(["timeout", "2400", sys.executable, helper] + nado,
                            cwd=STEND, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        print(f"etap6: whisper на {len(nado)} файлах [{time.time()-t0:.0f}s] rc={pr.returncode}", file=sys.stderr)
        if pr.returncode != 0:
            raise OtkazRenderera(f"whisper_rech.py не справился: {pr.stderr[-2000:]}")
        svezhee = json.loads(pr.stdout.strip().splitlines()[-1])
        asr.update(svezhee)
        asr["_sha"] = dict(shi, **{f: sha256_of(f) for f in nado})
    asr["_клипы"] = {w["eid"]: os.path.relpath(kp, HERE) for w, kp in klipy}
    asr["_целиком"] = os.path.relpath(final, HERE)
    asr["_перерасшифровано_в_этот_прогон"] = len(nado)
    asr["_взято_из_кеша"] = len(klipy) + 1 - len(nado)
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
            "длительность_окна_с": round(w["до_с"] - w["от_с"], 3),
            # Два признака, по которым низкую долю НЕЛЬЗЯ читать как «речь не разобрать».
            # Оба — чисто механические проверки, не оценка на глаз.
            "короткая_реплика_менее_1.5_с": bool(w["до_с"] - w["от_с"] < 1.5),
            "цифры_в_расшифровке_против_слов_в_оригинале": bool(
                re.search(r"\d", txt) and not re.search(r"\d", w["текст"] or "")),
            "латиница_в_расшифровке_против_кириллицы_в_оригинале": bool(
                re.search(r"[A-Za-z]{2,}", txt) and not re.search(r"[A-Za-z]{2,}", w["текст"] or "")),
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
            "измерено_дБ": round(zazor, 2) if zazor is not None else None,
            "расхождение_дБ": round(zazor - mix["bg_below_speech_db"], 2) if zazor is not None else None,
            "допуск_дБ": GAP_TOLERANCE_DB,
            "по_сценам": po_scenam,
            "худшая_сцена_расхождение_дБ": hudshaya["расхождение_дБ"] if hudshaya else None,
            "окна_выброшенные_из_замера": vybrosheno,
            "не_применимо": (None if (est_podlozhka and not net_pauz_vovse) else
                             ("в партитуре нет подложки (ключ отсутствует или null) — фон под речью "
                              "не звучит, мерить зазор не на чем. Это не провал проверки, а её отсутствие."
                              if not est_podlozhka else
                              "во всём выпуске не осталось ни одного окна настоящей паузы речи: реплики "
                              "идут вплотную или накладываются (overlap_prev_sec), либо кроссфейды съели "
                              "остаток. Число зазора по пустому множеству не считается — проверка "
                              "отсутствует, и это сказано, а не заменено нулём.")),
            "сошлось": (bool(all(v.get("сошлось") for v in po_scenam.values() if v.get("зазор_дБ") is not None)
                             and abs(zazor - mix["bg_below_speech_db"]) <= GAP_TOLERANCE_DB)
                        if (est_podlozhka and zazor is not None) else None),
            "сцен_без_проверки_в_паузе": [sid for sid, v in sceny["сцены"].items()
                                          if v.get("уровень_проверен_в_паузе") is False],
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
            "худшая_реплика": min(rasshifrovki, key=lambda r: r["доля_совпадения_по_словам"])["eid"]
                              if rasshifrovki else None,
            "худшая_доля_совпадения_по_словам": round(min(
                (r["доля_совпадения_по_словам"] for r in rasshifrovki), default=0.0), 4),
            "реплик_ниже_порога": sum(1 for r in rasshifrovki if r["доля_совпадения_по_словам"] < ASR_MIN_RATIO),
            "реплик_всего": len(rasshifrovki),
            "из_них_ниже_порога_с_цифрами_вместо_слов": sum(
                1 for r in rasshifrovki if r["доля_совпадения_по_словам"] < ASR_MIN_RATIO
                and (r["цифры_в_расшифровке_против_слов_в_оригинале"]
                     or r["латиница_в_расшифровке_против_кириллицы_в_оригинале"])),
            "из_них_ниже_порога_короче_1.5_с": sum(
                1 for r in rasshifrovki if r["доля_совпадения_по_словам"] < ASR_MIN_RATIO
                and r["короткая_реплика_менее_1.5_с"]),
            "_как_читать_долю": (
                "доля считается БУКВАЛЬНЫМ совпадением слов, поэтому верно распознанное число, "
                "записанное распознавателем цифрами («4,75») против слов партитуры («четыре целых "
                "семьдесят пять тысячных»), штрафуется как ошибка — такие реплики помечены признаком "
                "«цифры_в_расшифровке_против_слов_в_оригинале» и их надо смотреть глазами, а не "
                "считать браком звука. Отдельно помечены реплики короче 1,5 с: на одном-двух словах "
                "распознаватель ненадёжен сам по себе. Порог применяется к СРЕДНЕЙ доле; число "
                "реплик ниже порога стоит рядом, чтобы среднее не прятало единичный провал."),
            "порог": ASR_MIN_RATIO,
            "сошлось": bool(sred_slov >= ASR_MIN_RATIO),
            "весь_файл_целиком": {"расшифровка": celikom.get("текст"), "исход": celikom.get("исход"),
                                  "доля_совпадения_по_словам_со_всеми_репликами":
                                      _slovnoe_sovpadenie(ves_text, celikom.get("текст", ""))},
            "модель": asr.get("_модель"), "загрузка_модели_с": asr.get("_загрузка_модели_с"),
        },
        "вдохи": timeline["вдохи"],
        "эффекты": dict(
            timeline.get("эффекты", {"элементов_в_партитуре": 0, "исполнено": 0}),
            по_сценам={sid: {
                "исполнено": len([x for x in tl.get("эффекты", []) if x.get("исполнен")]),
                "не_исполнено": [{"eid": x["eid"], "почему": x.get("почему")}
                                 for x in tl.get("эффекты", []) if not x.get("исполнен")],
                "окна_пауз_урезанные_эффектом": tl.get("окна_пауз_урезанные_эффектом", []),
            } for sid, tl in timeline["сцены"].items()},
            окон_речи_с_наложенным_эффектом=[
                {"eid": w["eid"], "эффекты": w["наложенные_эффекты"]}
                for w in okna_rechi if w["наложенные_эффекты"]],
            _как_читать=("эффекты в приёмку ПО ПОРОГУ не входят: числа ниже говорят, сколько их "
                         "запрошено и сколько положено в сцену, а слышно ли их и уместны ли они — "
                         "этого не меряет ни одно число здесь (см. §4.15 README: приёмка не слушает). "
                         "Окна речи с наложенным эффектом исключены из замера зазора и ОСТАВЛЕНЫ "
                         "в обратной расшифровке — там как раз проверяется разборчивость под эффектом."),
        ),
        "перебивания": timeline.get("перебивания", {"записей": 0}),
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
    # Сжатый файл — тот, что уедет в git и дойдёт до слушателя: его громкость и пик
    # мерятся ОТДЕЛЬНО, потому что кодек меняет истинный пик (декодированный сигнал может
    # выйти выше потолка мастера).
    szh_rel = master.get("сжатый_файл")
    szhatiy_blok = None
    if szh_rel and files_exist(os.path.join(HERE, szh_rel)):
        szh = os.path.join(HERE, szh_rel)
        szh_e = ebur128(szh, "сжатый выпуск")
        szhatiy_blok = {
            "файл": szh_rel, "кодек": master.get("сжатие", {}).get("кодек"),
            "битрейт": master.get("сжатие", {}).get("битрейт"),
            "размер_МБ": master.get("сжатие", {}).get("размер_сжатого_МБ"),
            "размер_мастера_МБ": master.get("сжатие", {}).get("размер_мастера_МБ"),
            "I_LUFS": szh_e["I_LUFS"], "LRA_LU": szh_e["LRA_LU"], "пик_dBFS": szh_e["pik_dBFS"],
            "сдвиг_громкости_от_мастера_LU": round(szh_e["I_LUFS"] - e["I_LUFS"], 2)
                                             if None not in (szh_e["I_LUFS"], e["I_LUFS"]) else None,
            "сдвиг_пика_от_мастера_дБ": round(szh_e["pik_dBFS"] - e["pik_dBFS"], 2)
                                        if None not in (szh_e["pik_dBFS"], e["pik_dBFS"]) else None,
            "пик_не_вылез_за_потолок": bool(szh_e["pik_dBFS"] is not None and szh_e["pik_dBFS"] <= -1.0),
            "сошлось": bool(szh_e["pik_dBFS"] is not None and szh_e["pik_dBFS"] <= -1.0),
            "круги_перемастеринга_под_кодек": master.get("круги_проверки_по_сжатому"),
            "запас_под_кодек_дБ": master.get("запас_под_кодек_дБ"),
            "sha256": sha256_of(szh),
            "_зачем": ("кодирование меняет истинный пик: если после кодека он выше −1,0 dBTP, это видно "
                       "здесь числом. Приёмочные числа выше считаны по точному WAV."),
        }
    итог = {
        "release_id": proverka["release_id"],
        "файл_выпуска": os.path.relpath(final, HERE),
        "сжатый_файл": szhatiy_blok,
        "sha256": sha256_of(final),
        "каналов": probe_channels(final),
        "ebur128": e,
        "приёмка": verdikty,
        # None у проверки означает «не применима» (например, подложки в партитуре нет) —
        # она не считается ни пройденной, ни проваленной, и её отсутствие названо словом выше.
        "всё_сошлось": all(v.get("сошлось") for v in (
            verdikty["громкость"], verdikty["зазор_фон_речь"], verdikty["пики"],
            verdikty["обратная_расшифровка"], szhatiy_blok or {}) if v.get("сошлось") is not None),
        "проверки_не_применимые": [k for k, v in verdikty.items()
                                   if isinstance(v, dict) and v.get("сошлось") is None
                                   and "сошлось" in v],
        "_оговорка": ("«сошлось» считается по пяти проверкам с объявленными допусками: громкость, "
                      "зазор фон/речь, пики мастера, пик СЖАТОГО файла (его слушают) и обратная "
                      "расшифровка. Вдохи, эмоции, реверберация и перебивания — названные пробелы: "
                      "они в приёмку по порогу не входят и показаны числами выше. Проверка со "
                      "значением null не применима (например, зазор без подложки) и не засчитывается "
                      "ни в одну сторону."),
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
    _setup_out(os.path.splitext(os.path.basename(partitura))[0])
    print(f"каталог выхода: {os.path.relpath(OUT, HERE)}", file=sys.stderr)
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
