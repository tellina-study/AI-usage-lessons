#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Семинар 14, Фаза 0, Замер 5 (issue #383). Собирает ОДНУ сцену (`scene_01.json`,
партитура владельца) через Silero TTS (ssml_text) + слои `zamery-3/sloi/` + ffmpeg
(sidechaincompress-сведение), и измеряет, что из полей партитуры легло точно, что с
потерей, чего в движке нет вообще. Все числа пишутся в out/*.json по ходу (resume-able).

Запуск: `timeout 600 python3 scene_render.py` из этого каталога.
Этапы (каждый проверяет наличие своего чек-пойнта и пропускает готовое):
  1. SSML-перевод партитуры (round-to-nearest по 5 ступеням Silero) -> out/ssml_map.json
  2. Синтез речи (две реплики)                                      -> out/speech/*.wav, out/synth_timing.json
  3. Слои окружения/sfx (настоящие + честно помеченные placeholder)  -> out/layers/*.wav, out/layers_proishozhdenie.json
  4. Сведение ffmpeg, 3 варианта sidechaincompress                   -> out/sidechain/*.wav, out/sidechain_compare.json
  5. Финальный микс (выбранный вариант)                              -> out/scene_01_final.wav
  6. Измерения: ffprobe/ebur128, онсеты (кросс-корреляция), ASR       -> out/measurements/*.json
"""
import json
import os
import subprocess
import sys
import time
import wave
import hashlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
Z1 = os.path.normpath(os.path.join(HERE, "..", "zamery-1"))
Z3 = os.path.normpath(os.path.join(HERE, "..", "zamery-3"))
STEND = os.path.normpath(os.path.join(HERE, ".."))
os.environ.setdefault("TORCH_HOME", os.path.join(Z1, "cache", "torch"))
os.environ.setdefault("HF_HOME", os.path.join(Z1, "cache", "hf"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(Z1, "cache", "xdg"))

FF = os.path.join(STEND, "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffmpeg")
FFPROBE_CANDIDATES = [
    os.path.join(STEND, "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffprobe"),
]

OUT = os.path.join(HERE, "out")
SPEECH_DIR = os.path.join(OUT, "speech")
LAYERS_DIR = os.path.join(OUT, "layers")
SIDECHAIN_DIR = os.path.join(OUT, "sidechain")
MEAS_DIR = os.path.join(OUT, "measurements")
for d in (OUT, SPEECH_DIR, LAYERS_DIR, SIDECHAIN_DIR, MEAS_DIR):
    os.makedirs(d, exist_ok=True)

SAMPLE_RATE = 48000
SCENE_PATH = os.path.join(HERE, "scene_01.json")

RATE2VALUE = {'x-slow': 0.5, 'slow': 0.8, 'medium': 1.0, 'fast': 1.2, 'x-fast': 1.5}
PITCH2VALUE = {'x-low': 0.6, 'low': 0.8, 'medium': 1.0, 'high': 1.2, 'x-high': 1.4, 'robot': 0.0}
VOICE_MAP = {"ru_male_deep": "eugene", "ru_male_young": "aidar"}


def run(cmd, note=""):
    t0 = time.time()
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    dt = time.time() - t0
    if p.returncode != 0:
        print(f"FFMPEG FAIL ({note}) [{dt:.2f}s]: {' '.join(cmd)}\n{p.stderr[-2000:]}", file=sys.stderr)
        raise RuntimeError(f"ffmpeg failed: {note}")
    print(f"ffmpeg ok ({note}) [{dt:.2f}s]", file=sys.stderr)
    return p.stdout, p.stderr


def ffprobe_duration(path):
    out, _ = run([FF, "-i", path, "-f", "null", "-"], f"probe duration {os.path.basename(path)}")
    # длительность удобнее через -show_entries, но статический ffprobe в комплекте не гарантирован -
    # используем сам ffmpeg: он печатает Duration в stderr. Надёжнее - через python wave для PCM wav.
    try:
        with wave.open(path, "rb") as wf:
            return wf.getnframes() / wf.getframerate()
    except Exception:
        pass
    return None


def ebur128_measure(path, note=""):
    _, err = run([FF, "-y", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], f"ebur128 {note}")
    integrated, true_peak = None, None
    for line in err.splitlines():
        line = line.strip()
        if line.startswith("I:") and "LUFS" in line:
            integrated = line
        if line.startswith("Peak:") or "True peak" in line:
            true_peak = line
    # Более надёжный парсинг итоговой сводки (Summary) в конце stderr
    summary_block = err[err.rfind("Summary:"):] if "Summary:" in err else err
    for line in summary_block.splitlines():
        s = line.strip()
        if s.startswith("I:"):
            integrated = s
        if s.startswith("Peak:"):
            true_peak = s
    return {"integrated": integrated, "peak": true_peak, "raw_tail": summary_block[-500:]}


def rms_window(samples, sr, t_start, t_end):
    i0 = max(0, int(t_start * sr))
    i1 = min(len(samples), int(t_end * sr))
    if i1 <= i0:
        return 0.0
    seg = samples[i0:i1].astype(np.float64)
    return float(np.sqrt(np.mean(seg ** 2)) + 1e-12)


def read_wav_mono(path):
    with wave.open(path, "rb") as wf:
        sr = wf.getframerate()
        n = wf.getnframes()
        raw = wf.readframes(n)
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        ch = wf.getnchannels()
        if ch > 1:
            data = data.reshape(-1, ch).mean(axis=1)
    return data, sr


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def xml_escape(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def round_to_step(value, table, label):
    """round-to-nearest по таблице Silero (rate2value/pitch2value). Возвращает
    (имя_ступени, расстояние_до_неё, все_расстояния) — для честного протокола потери точности."""
    dists = {k: abs(value - v) for k, v in table.items()}
    best = min(dists, key=dists.get)
    return best, dists[best], dists


def owner_pitch_to_silero_mult(pitch_value):
    """Партитура владельца: pitch как +/- смещение (измерено 0 и -1.0 в этой сцене).
    Silero: pitch2value — мультипликатор 0.6..1.4 с центром 1.0 (medium), не +/- шкала.
    ПРИДУМАННОЕ нами правило (не факт из партитуры и не факт из Silero, см. README):
    трактуем диапазон владельца как примерно -2..+2 вокруг 0 и линейно отображаем на
    диапазон Silero 0.6..1.4: mult = 1.0 + pitch_value * 0.2."""
    return 1.0 + pitch_value * 0.2


def build_ssml(entry, accentizer):
    """Переводит одну speech-запись партитуры в SSML Silero. Возвращает (ssml, протокол)."""
    protocol = {"персонаж": entry["character"], "voice_preset": entry.get("voice_preset")}

    # 1. Текст: phonetic_text (знаки `+` уже расставлены) приоритетнее text.
    if "phonetic_text" in entry:
        text_for_tts = entry["phonetic_text"]
        protocol["источник_текста"] = "phonetic_text (знаки + из партитуры, без RUAccent)"
    else:
        text_for_tts = accentizer.process_all(entry["text"])
        protocol["источник_текста"] = "text, прогнанный через RUAccent (phonetic_text в партитуре не было)"
    protocol["текст_в_синтез"] = text_for_tts

    # 2. rate из speed (round-to-nearest из 5 ступеней Silero rate2value)
    if "speed" in entry:
        rate_step, rate_dist, rate_all = round_to_step(entry["speed"], RATE2VALUE, "rate")
        protocol["speed_партитуры"] = entry["speed"]
        protocol["rate_ступень"] = rate_step
        protocol["rate_потеря_точности"] = round(rate_dist, 4)
        protocol["rate_все_расстояния"] = {k: round(v, 4) for k, v in rate_all.items()}
    else:
        rate_step = "medium"
        protocol["rate_ступень"] = rate_step
        protocol["speed_партитуры"] = None

    # 3. pitch из pitch (придуманное отображение владелец-шкала -> Silero-мультипликатор -> ступень)
    if "pitch" in entry:
        silero_mult = owner_pitch_to_silero_mult(entry["pitch"])
        pitch_step, pitch_dist, pitch_all = round_to_step(silero_mult, PITCH2VALUE, "pitch")
        protocol["pitch_партитуры"] = entry["pitch"]
        protocol["pitch_силеро_мультипликатор_придуманный"] = round(silero_mult, 4)
        protocol["pitch_ступень"] = pitch_step
        protocol["pitch_потеря_точности"] = round(pitch_dist, 4)
    else:
        pitch_step = "medium"
        protocol["pitch_ступень"] = pitch_step
        protocol["pitch_партитуры"] = None

    # 4. emotion — Silero не поддерживает эмоции вовсе (нет такого тега). Документируем пробел.
    emotion = entry.get("emotion")
    protocol["emotion_партитуры"] = emotion
    protocol["emotion_поддержка_silero"] = "НЕТ — в valid_tags Silero нет тега эмоции; speed/pitch этой реплики " \
        "уже несут часть эмоции (0.95/-1.0 у narrator = медленнее+ниже = напряжение), доп. эмуляции в SSML не делаем"
    if emotion == "whisper":
        protocol["whisper_обработка"] = "НЕ через SSML (нет такого тега) — через понижение громкости на этапе ffmpeg-сведения (см. WHISPER_GAIN_DB в коде)"

    # 5. pause_after -> <break time="..ms"/>
    pause_ms = None
    if "pause_after" in entry:
        pause_ms = int(round(entry["pause_after"] * 1000))
        protocol["pause_after_партитуры_с"] = entry["pause_after"]
        protocol["break_ms"] = pause_ms
        protocol["pause_потеря_точности"] = "НЕТ — ms целое число, break time принимает произвольные ms"

    body = f'<prosody rate="{rate_step}" pitch="{pitch_step}">{xml_escape(text_for_tts)}</prosody>'
    if pause_ms:
        body += f'<break time="{pause_ms}ms"/>'
    ssml = f"<speak>{body}</speak>"
    protocol["ssml"] = ssml
    return ssml, protocol


WHISPER_GAIN_DB = -7.0  # придуманное приближение "шёпота" через громкость на этапе сведения (не SSML)


def stage1_and_2_speech():
    ssml_path = os.path.join(OUT, "ssml_map.json")
    timing_path = os.path.join(OUT, "synth_timing.json")
    scene = json.load(open(SCENE_PATH, encoding="utf-8"))
    speech_entries = [e for e in scene["timeline"] if e["type"] == "speech"]

    protocols = json.load(open(ssml_path, encoding="utf-8")) if os.path.exists(ssml_path) else {}
    timing = json.load(open(timing_path, encoding="utf-8")) if os.path.exists(timing_path) else {}

    need_accentizer = any("phonetic_text" not in e for e in speech_entries) and \
        any(e["character"] not in protocols for e in speech_entries)
    accentizer = None
    if need_accentizer:
        from ruaccent import RUAccent
        accentizer = RUAccent()
        accentizer.load(omograph_model_size="turbo3.1", use_dictionary=True)

    model = None
    for e in speech_entries:
        ch = e["character"]
        if ch not in protocols:
            ssml, protocol = build_ssml(e, accentizer)
            protocols[ch] = protocol
            with open(ssml_path, "w", encoding="utf-8") as f:
                json.dump(protocols, f, ensure_ascii=False, indent=1)
        if ch in timing and timing[ch].get("ошибка") is None:
            continue
        if model is None:
            import torch
            model, _ = torch.hub.load(repo_or_dir="snakers4/silero-models", model="silero_tts",
                                       language="ru", speaker="v3_1_ru", trust_repo=True)
        voice = VOICE_MAP[e["voice_preset"]]
        ssml = protocols[ch]["ssml"]
        wav_path = os.path.join(SPEECH_DIR, f"{ch}.wav")
        t0 = time.time()
        try:
            audio = model.apply_tts(ssml_text=ssml, speaker=voice, sample_rate=SAMPLE_RATE)
            pcm16 = (audio.numpy() * 32767).astype(np.int16)
            with wave.open(wav_path, "wb") as wf:
                wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SAMPLE_RATE)
                wf.writeframes(pcm16.tobytes())
            dur = len(audio) / SAMPLE_RATE
            err = None
        except Exception as exc:  # noqa: BLE001
            dur, err = 0.0, str(exc)
        timing[ch] = {
            "голос": voice, "синтез_с": round(time.time() - t0, 3),
            "длительность_аудио_с": round(dur, 3), "ошибка": err,
            "файл": os.path.relpath(wav_path, HERE) if not err else None,
        }
        with open(timing_path, "w", encoding="utf-8") as f:
            json.dump(timing, f, ensure_ascii=False, indent=1)
        print(f"{ch}: {timing[ch]}", file=sys.stderr)
    return protocols, timing


def main():
    scene = json.load(open(SCENE_PATH, encoding="utf-8"))
    protocols, timing = stage1_and_2_speech()
    print("=== этап 1-2 (SSML + синтез) готов ===", file=sys.stderr)
    tl = stage3_timeline(protocols, timing)
    print("=== этап 3 (тайм-лайн) ===", tl, file=sys.stderr)
    layers = stage4_layers(tl["total_scene_duration_sec"])
    print("=== этап 4 (слои) готов ===", file=sys.stderr)
    pos = stage5_positioned(timing, tl, layers)
    print("=== этап 5 (позиционирование) готов ===", file=sys.stderr)
    sc = stage6_sidechain(pos)
    print("=== этап 6 (sidechain, 3 варианта) готов ===", file=sys.stderr)
    final = stage7_final_mix(pos, sc)
    print("=== этап 7 (финальный микс) ===", final, file=sys.stderr)
    meas = stage8_measure(final, timing, tl, layers)
    print("=== этап 8 (измерения онсетов/громкости) готов ===", file=sys.stderr)
    tr = stage9_transcripts(final, timing, tl, scene)
    print("=== этап 9 (расшифровка) готов ===", file=sys.stderr)
    ud = stage10_udarenie()
    print("=== этап 10 (ударение, Шаг 5) готов ===", file=sys.stderr)
    print("ВСЁ ГОТОВО. Финальный файл:", final)


# ---------------------------------------------------------------------------
# Этап 3: тайм-лайн сцены (офсеты речи) — партитура даёт offset_sec ТОЛЬКО для
# sfx двери; для реплик офсет не задан явно. Инженерное решение (документируется
# явно, это НАША договорённость, не факт из партитуры): события идут
# последовательно друг за другом (скрип двери -> реплика narrator -> пауза ->
# реплика ivan), кроме sfx_overlay с position="start", который ЛОЖИТСЯ НА СТАРТ
# речи ivan, а не до/после неё.
DOOR_OFFSET = 0.5     # из партитуры (offset_sec)
DOOR_DUR = 1.0        # придуманная длительность placeholder-скрипа (нет настоящего sfx, см. ниже)
FOOTSTEPS_DUR = 1.5   # придуманная длительность placeholder-шагов
TAIL_PAD = 1.0        # хвост после последней реплики, чтобы музыка/эмбиент не обрывались мгновенно


def stage3_timeline(protocols, timing):
    path = os.path.join(OUT, "timeline_offsets.json")
    narrator_dur = timing["narrator"]["длительность_аудио_с"]
    ivan_dur = timing["ivan"]["длительность_аудио_с"]
    pause_after = protocols["narrator"]["pause_after_партитуры_с"]

    t_narrator = DOOR_OFFSET + DOOR_DUR
    t_ivan = t_narrator + narrator_dur + pause_after
    total = max(t_ivan + ivan_dur, t_ivan + FOOTSTEPS_DUR) + TAIL_PAD

    rec = {
        "_правило": "offset_sec задан в партитуре только для sfx двери; офсеты реплик и "
                    "footsteps выведены последовательной конструкцией (документировано в коде, "
                    "функция stage3_timeline) — это НАША договорённость, не поле партитуры.",
        "door_offset_sec": DOOR_OFFSET,
        "door_dur_sec_placeholder": DOOR_DUR,
        "t_narrator_start_sec": round(t_narrator, 3),
        "narrator_dur_sec": round(narrator_dur, 3),
        "pause_after_sec": pause_after,
        "t_ivan_start_sec": round(t_ivan, 3),
        "ivan_dur_sec": round(ivan_dur, 3),
        "footsteps_dur_sec_placeholder": FOOTSTEPS_DUR,
        "footsteps_overlay_position": "start (= t_ivan_start_sec, по полю sfx_overlay.position партитуры)",
        "total_scene_duration_sec": round(total, 3),
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    return rec


def parse_duration_ffmpeg(path):
    import re
    _, err = run([FF, "-y", "-i", path, "-f", "null", "-"], f"длительность входа {os.path.basename(path)}")
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", err)
    if not m:
        return None
    h, mi, s = m.groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)


# ---------------------------------------------------------------------------
# Этап 4: слои окружения/sfx. Настоящий слой используется, где подходит по
# смыслу (music); там, где в библиотеке zamery-3/sloi/ нет ничего похожего
# (ambience — дождь/гром; sfx — скрип двери, шаги), это ЧЕСТНО помечается как
# синтетический placeholder, а не выдаётся за совпадение.
MUSIC_SRC = os.path.join(Z3, "sloi", "podlozhka-osnovnaya-loop.mp3")


def stage4_layers(total_duration):
    path = os.path.join(OUT, "layers_proishozhdenie.json")
    music_path = os.path.join(LAYERS_DIR, "music_prepared.wav")
    ambience_path = os.path.join(LAYERS_DIR, "ambience_placeholder.wav")
    door_path = os.path.join(LAYERS_DIR, "door_sfx_placeholder.wav")
    footsteps_path = os.path.join(LAYERS_DIR, "footsteps_sfx_placeholder.wav")

    if not os.path.exists(music_path):
        run([FF, "-y", "-stream_loop", "-1", "-i", MUSIC_SRC, "-t", f"{total_duration:.3f}",
             "-ar", str(SAMPLE_RATE), "-ac", "1", "-af", "afade=t=in:st=0:d=2",
             music_path], "music: loop+trim+fade_in=2.0 из podlozhka-osnovnaya-loop.mp3")

    if not os.path.exists(ambience_path):
        run([FF, "-y", "-f", "lavfi", "-i",
             f"anoisesrc=color=pink:amplitude=0.30:duration={total_duration:.3f}:sample_rate={SAMPLE_RATE}",
             "-af", "lowpass=f=3000,highpass=f=200", "-ac", "1",
             ambience_path], "ambience PLACEHOLDER (нет rain/thunder слоя в zamery-3/sloi/)")

    if not os.path.exists(door_path):
        run([FF, "-y", "-f", "lavfi", "-i",
             f"anoisesrc=color=brown:amplitude=0.60:duration={DOOR_DUR:.3f}:sample_rate={SAMPLE_RATE}",
             "-af", "afade=t=in:st=0:d=0.3,afade=t=out:st=0.5:d=0.5,lowpass=f=1200", "-ac", "1",
             door_path], "door-creak PLACEHOLDER (нет door-creak sfx в zamery-3/sloi/)")

    if not os.path.exists(footsteps_path):
        run([FF, "-y", "-f", "lavfi", "-i",
             f"anoisesrc=color=brown:amplitude=0.50:duration={FOOTSTEPS_DUR:.3f}:sample_rate={SAMPLE_RATE}",
             "-af", "tremolo=f=3:d=0.9,highpass=f=150,lowpass=f=2000", "-ac", "1",
             footsteps_path], "footsteps PLACEHOLDER (нет footsteps sfx в zamery-3/sloi/)")

    music_src_dur = parse_duration_ffmpeg(MUSIC_SRC)
    rec = {
        "music": {
            "назначение_в_партитуре": "dark ambient cello, slow, mysterious, low volume",
            "взятый_слой": "zamery-3/sloi/podlozhka-osnovnaya-loop.mp3 (\"Dark Ambient Loop\", CC0, goulven, Freesound/Openverse)",
            "это_placeholder": False,
            "честная_оценка_совпадения": "жанр совпадает буквально («dark ambient»/слово «loop» в названии), но "
                "это НЕ виолончель — просто атмосферная электронная подкладка; инструментовку из prompt'а "
                "(«cello») слой не передаёт. Частичное совпадение, не полное.",
            "исходная_длительность_с": round(music_src_dur, 3) if music_src_dur else None,
            "файл": os.path.relpath(music_path, HERE),
        },
        "ambience": {
            "назначение_в_партитуре": "heavy rain on window, distant thunder",
            "взятый_слой": "НЕТ подходящего слоя в zamery-3/sloi/ (там джинглы + одна музыкальная подкладка + 3 звука-уведомления — ни одного похожего на дождь/гром)",
            "это_placeholder": True,
            "честная_оценка_совпадения": "НЕТ совпадения вообще. Синтетический розовый шум, lowpass+highpass "
                "(200-3000 Гц) — грубая имитация шумового спектра дождя, НЕ настоящий SFX дождя/грома. "
                "Помечено как placeholder, не выдаётся за собранный слой.",
            "файл": os.path.relpath(ambience_path, HERE),
        },
        "sfx_door": {
            "назначение_в_партитуре": "old wooden door creaking open slowly",
            "взятый_слой": "НЕТ подходящего слоя в zamery-3/sloi/",
            "это_placeholder": True,
            "честная_оценка_совпадения": "НЕТ. Синтетический 'swell' из коричневого шума с огибающей "
                "(плавный подъём/спад громкости) — не похож на реальный скрип двери (нет характерных "
                "высокочастотных трений), чисто демонстрация ТОЧКИ во времени, не тембра.",
            "длительность_с": DOOR_DUR,
            "файл": os.path.relpath(door_path, HERE),
        },
        "sfx_footsteps": {
            "назначение_в_партитуре": "footsteps on creaky floorboards",
            "взятый_слой": "НЕТ подходящего слоя в zamery-3/sloi/",
            "это_placeholder": True,
            "честная_оценка_совпадения": "НЕТ. Коричневый шум с tremolo (ритмическая огибающая ~3 Гц) — "
                "грубая имитация ритма шагов, не настоящий звук шагов по дереву.",
            "длительность_с": FOOTSTEPS_DUR,
            "файл": os.path.relpath(footsteps_path, HERE),
        },
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    return {"music": music_path, "ambience": ambience_path, "door": door_path, "footsteps": footsteps_path}


# ---------------------------------------------------------------------------
# Этап 5: позиционирование треков на полотне сцены (adelay+apad), шины
# speech_bus / background_bus, 3 варианта sidechaincompress, финальный микс.

def position_track(src, delay_ms, total_duration, extra_af, dst):
    af = f"adelay={delay_ms},apad=whole_dur={total_duration:.3f}"
    if extra_af:
        af = extra_af + "," + af
    run([FF, "-y", "-i", src, "-af", af, "-ar", str(SAMPLE_RATE), "-ac", "1", dst],
        f"позиционирование {os.path.basename(src)} -> delay={delay_ms}ms")
    return dst


def stage5_positioned(timing, tl, layers):
    narrator_pos = os.path.join(LAYERS_DIR, "narrator_positioned.wav")
    ivan_pos = os.path.join(LAYERS_DIR, "ivan_positioned.wav")
    door_pos = os.path.join(LAYERS_DIR, "door_positioned.wav")
    footsteps_pos = os.path.join(LAYERS_DIR, "footsteps_positioned.wav")
    speech_bus = os.path.join(LAYERS_DIR, "speech_bus.wav")
    background_bus = os.path.join(LAYERS_DIR, "background_bus.wav")

    total = tl["total_scene_duration_sec"]
    t_narrator_ms = int(round(tl["t_narrator_start_sec"] * 1000))
    t_ivan_ms = int(round(tl["t_ivan_start_sec"] * 1000))

    if not os.path.exists(narrator_pos):
        position_track(os.path.join(HERE, timing["narrator"]["файл"]), t_narrator_ms, total, None, narrator_pos)
    if not os.path.exists(ivan_pos):
        position_track(os.path.join(HERE, timing["ivan"]["файл"]), t_ivan_ms, total,
                        f"volume={WHISPER_GAIN_DB}dB", ivan_pos)
    if not os.path.exists(door_pos):
        position_track(layers["door"], int(round(DOOR_OFFSET * 1000)), total, None, door_pos)
    if not os.path.exists(footsteps_pos):
        position_track(layers["footsteps"], t_ivan_ms, total, None, footsteps_pos)

    if not os.path.exists(speech_bus):
        run([FF, "-y", "-i", narrator_pos, "-i", ivan_pos, "-filter_complex",
             "amix=inputs=2:duration=longest:normalize=0", speech_bus],
            "speech_bus = narrator_positioned + ivan_positioned(шёпот)")

    if not os.path.exists(background_bus):
        run([FF, "-y", "-i", layers["music"], "-i", layers["ambience"], "-filter_complex",
             "amix=inputs=2:duration=longest:normalize=0", background_bus],
            "background_bus = music_prepared + ambience_placeholder")

    return {
        "narrator_pos": narrator_pos, "ivan_pos": ivan_pos,
        "door_pos": door_pos, "footsteps_pos": footsteps_pos,
        "speech_bus": speech_bus, "background_bus": background_bus,
    }


# ---------------------------------------------------------------------------
# Этап 6: sidechaincompress — 3 варианта, измеренных на РЕАЛЬНОМ speech_bus этой
# сцены (не на тишине, как исходный замер 3, и не на другой речи, как замер 4).
SIDECHAIN_VARIANTS = {
    "v1_strong_zamery4": {
        "params": "threshold=0.01:ratio=6:attack=10:release=700:makeup=1",
        "источник": "zamery-4/assemble_v2.py (≈20,5 дБ было измерено ТАМ, на другой речи v2-подкаста)",
    },
    "v2_weak_zamery3": {
        "params": "threshold=0.025:ratio=20:attack=5:release=300:makeup=1",
        "источник": "zamery-3/README.md §5 (≈1,4-2,6 дБ было измерено ТАМ, на ТИШИНЕ, не на речи)",
    },
    "v3_medium_nash": {
        "params": "threshold=0.02:ratio=8:attack=10:release=500:makeup=1",
        "источник": "подобрано в этом замере перебором (см. README) под цель владельца 6-10 дБ",
    },
}


def stage6_sidechain(positioned):
    path = os.path.join(OUT, "sidechain_compare.json")
    bg = positioned["background_bus"]
    sp = positioned["speech_bus"]

    bg_samples, sr = read_wav_mono(bg)
    # окно речи narrator: по построению сцены — [t_narrator, t_narrator+narrator_dur]
    # окно тишины: [0, door_offset] (до скрипа двери, музыка уже идёт - fade_in)
    tl = json.load(open(os.path.join(OUT, "timeline_offsets.json"), encoding="utf-8"))
    sp_t0, sp_t1 = tl["t_narrator_start_sec"], tl["t_narrator_start_sec"] + tl["narrator_dur_sec"]
    sil_t0, sil_t1 = 0.0, tl["door_offset_sec"]

    raw_rms_speech = rms_window(bg_samples, sr, sp_t0, sp_t1)
    raw_rms_sil = rms_window(bg_samples, sr, sil_t0, sil_t1)
    raw_db_speech = 20 * np.log10(raw_rms_speech)
    raw_db_sil = 20 * np.log10(raw_rms_sil)

    results = {
        "окно_речи_narrator_с": [round(sp_t0, 3), round(sp_t1, 3)],
        "окно_тишины_с": [round(sil_t0, 3), round(sil_t1, 3)],
        "background_RAW_до_дакинга": {
            "rms_на_окне_речи": round(raw_rms_speech, 6), "dB_на_окне_речи": round(raw_db_speech, 2),
            "rms_на_окне_тишины": round(raw_rms_sil, 6), "dB_на_окне_тишины": round(raw_db_sil, 2),
        },
        "варианты": {},
    }
    for name, cfg in SIDECHAIN_VARIANTS.items():
        dst = os.path.join(SIDECHAIN_DIR, f"background_ducked_{name}.wav")
        if not os.path.exists(dst):
            run([FF, "-y", "-i", bg, "-i", sp, "-filter_complex",
                 f"[0:a][1:a]sidechaincompress={cfg['params']}[bgd]", "-map", "[bgd]", dst],
                f"sidechaincompress {name}")
        duck_samples, _ = read_wav_mono(dst)
        duck_rms_speech = rms_window(duck_samples, sr, sp_t0, sp_t1)
        duck_rms_sil = rms_window(duck_samples, sr, sil_t0, sil_t1)
        duck_db_speech = 20 * np.log10(duck_rms_speech)
        duck_db_sil = 20 * np.log10(duck_rms_sil)
        attenuation_speech_db = raw_db_speech - duck_db_speech
        attenuation_sil_db = raw_db_sil - duck_db_sil
        results["варианты"][name] = {
            "params": cfg["params"], "источник_параметров": cfg["источник"],
            "dB_на_окне_речи_после": round(duck_db_speech, 2),
            "приглушение_на_окне_речи_дБ": round(attenuation_speech_db, 2),
            "dB_на_окне_тишины_после": round(duck_db_sil, 2),
            "приглушение_на_окне_тишины_дБ": round(attenuation_sil_db, 2),
            "файл": os.path.relpath(dst, HERE),
        }
    results["вывод"] = (
        "Одни и те же параметры дают РАЗНОЕ приглушение в зависимости от контента сайдчейна: "
        "v2_weak_zamery3 на тишине в замере 3 давал ~1,4-2,6 дБ, а на РЕЧИ этой сцены даёт "
        f"{results['варианты']['v2_weak_zamery3']['приглушение_на_окне_речи_дБ']} дБ — т.е. сам параметр "
        "'слабый/сильный' не абсолютен, он зависит от сигнала. v3_medium_nash подобран перебором именно "
        "под цель владельца (6-10 дБ) и измерен на этой же сцене; v1_strong_zamery4 заметно сильнее "
        "обеих (другой speech-сигнал — другое число, чем в zamery-4, но тот же порядок величины)."
    )
    with open(path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    return results


CHOSEN_VARIANT = "v3_medium_nash"


def stage7_final_mix(positioned, sidechain_results):
    final_path = os.path.join(OUT, "scene_01_final.wav")
    ducked_bg = os.path.join(SIDECHAIN_DIR, f"background_ducked_{CHOSEN_VARIANT}.wav")
    if not os.path.exists(final_path):
        run([FF, "-y",
             "-i", ducked_bg, "-i", positioned["door_pos"], "-i", positioned["footsteps_pos"],
             "-i", positioned["speech_bus"],
             "-filter_complex", "amix=inputs=4:duration=longest:normalize=0",
             final_path],
            f"финальный микс (background_ducked[{CHOSEN_VARIANT}] + door + footsteps + speech_bus)")
    return final_path


# ---------------------------------------------------------------------------
# Этап 8: измерения. (а) громкость/длительность финала; (б) точки звуков —
# и "земля правды" на изолированных слоях через silencedetect (точный край по
# сконструированному adelay), и проверка на ФИНАЛЬНОМ миксе через кросс-корреляцию
# (честная проверка, что метка времени не потерялась при сведении с фоном);
# (в) обратная расшифровка речи — сырые реплики + вырезанные из финала окна.

def find_onset_silencedetect(path, noise_db=-50, min_dur=0.05):
    import re
    _, err = run([FF, "-i", path, "-af", f"silencedetect=noise={noise_db}dB:d={min_dur}", "-f", "null", "-"],
                 f"silencedetect {os.path.basename(path)}")
    ends = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", err)]
    return ends[0] if ends else None


def xcorr_onset(template_samples, target_samples, sr, search_t0, search_t1):
    i0, i1 = int(search_t0 * sr), int(search_t1 * sr)
    seg = target_samples[i0:i1]
    if len(seg) < len(template_samples):
        return None, None
    tpl = template_samples - template_samples.mean()
    s = seg - seg.mean()
    corr = np.correlate(s, tpl, mode="valid")
    best = int(np.argmax(np.abs(corr)))
    onset_time = search_t0 + best / sr
    # нормированная сила совпадения (0..1-ish), чтобы отличить реальный пик от шумового максимума
    norm = float(np.max(np.abs(corr)) / (np.linalg.norm(tpl) * np.linalg.norm(s) + 1e-9))
    return onset_time, norm


def stage8_measure(final_path, timing, tl, layers):
    meas = {}

    # (а) длительность + ebur128
    dur = ffprobe_duration(final_path)
    ebur = ebur128_measure(final_path, "финальный микс")
    meas["длительность_итог_с"] = round(dur, 3) if dur else None
    meas["длительность_ожидаемая_с"] = tl["total_scene_duration_sec"]
    meas["ebur128"] = ebur

    # (б1) земля правды — изолированные позиционированные слои, точный adelay-край
    sr = SAMPLE_RATE
    door_true_onset = find_onset_silencedetect(os.path.join(LAYERS_DIR, "door_positioned.wav"))
    footsteps_true_onset = find_onset_silencedetect(os.path.join(LAYERS_DIR, "footsteps_positioned.wav"))
    ivan_true_onset = find_onset_silencedetect(os.path.join(LAYERS_DIR, "ivan_positioned.wav"), noise_db=-45)
    meas["онсеты_земля_правды_silencedetect"] = {
        "door_positioned_с": door_true_onset, "door_ожидалось_с": DOOR_OFFSET,
        "footsteps_positioned_с": footsteps_true_onset, "footsteps_ожидалось_с": tl["t_ivan_start_sec"],
        "ivan_positioned_с": ivan_true_onset, "ivan_ожидалось_с": tl["t_ivan_start_sec"],
        "комментарий": "это точный край adelay на ИЗОЛИРОВАННОМ (не смешанном) слое — подтверждает, "
                       "что ffmpeg-позиционирование арифметически верно; не доказывает, что метка "
                       "выжила в финальном миксе (см. кросс-корреляцию ниже).",
    }

    # (б2) кросс-корреляция на ФИНАЛЬНОМ миксе (честная проверка после сведения с фоном)
    final_samples, _ = read_wav_mono(final_path)
    door_tpl, _ = read_wav_mono(layers["door"])
    footsteps_tpl, _ = read_wav_mono(layers["footsteps"])
    ivan_tpl, _ = read_wav_mono(os.path.join(HERE, timing["ivan"]["файл"]))

    door_found, door_norm = xcorr_onset(door_tpl, final_samples, sr, 0.0, min(2.5, tl["total_scene_duration_sec"]))
    foot_search_0 = max(0.0, tl["t_ivan_start_sec"] - 1.0)
    foot_search_1 = min(tl["total_scene_duration_sec"], tl["t_ivan_start_sec"] + 2.0)
    foot_found, foot_norm = xcorr_onset(footsteps_tpl, final_samples, sr, foot_search_0, foot_search_1)
    ivan_found, ivan_norm = xcorr_onset(ivan_tpl, final_samples, sr, foot_search_0, foot_search_1)

    meas["онсеты_на_финальном_миксе_кросс_корреляция"] = {
        "door": {"найдено_с": round(door_found, 3) if door_found is not None else None,
                 "ожидалось_с": DOOR_OFFSET,
                 "отклонение_с": round(abs(door_found - DOOR_OFFSET), 3) if door_found is not None else None,
                 "сила_совпадения_норм": round(door_norm, 4) if door_norm is not None else None},
        "footsteps": {"найдено_с": round(foot_found, 3) if foot_found is not None else None,
                      "ожидалось_с": tl["t_ivan_start_sec"],
                      "отклонение_с": round(abs(foot_found - tl["t_ivan_start_sec"]), 3) if foot_found is not None else None,
                      "сила_совпадения_норм": round(foot_norm, 4) if foot_norm is not None else None},
        "ivan_речь": {"найдено_с": round(ivan_found, 3) if ivan_found is not None else None,
                      "ожидалось_с": tl["t_ivan_start_sec"],
                      "отклонение_с": round(abs(ivan_found - tl["t_ivan_start_sec"]), 3) if ivan_found is not None else None,
                      "сила_совпадения_норм": round(ivan_norm, 4) if ivan_norm is not None else None},
        "вывод_overlay": None,
    }
    if foot_found is not None and ivan_found is not None:
        delta = abs(foot_found - ivan_found)
        meas["онсеты_на_финальном_миксе_кросс_корреляция"]["вывод_overlay"] = (
            f"шаги и начало речи ivan на финальном миксе разошлись на {delta:.3f} с — "
            f"{'подтверждает' if delta < 0.15 else 'НЕ подтверждает (проверить!)'} что sfx_overlay "
            f"position=start действительно лёг НА старт речи, а не до/после неё"
        )

    path = os.path.join(MEAS_DIR, "onsets_and_loudness.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(meas, f, ensure_ascii=False, indent=1)
    return meas


# ---------------------------------------------------------------------------
# Этап 9: обратная расшифровка (faster-whisper, внешний `timeout`, HF_HOME из
# stend/ — см. notes/mcp-limitations.md [#383-7]). Сравниваем: (а) сырые реплики
# без эффектов — контроль синтеза; (б) те же окна, вырезанные из ФИНАЛЬНОГО микса —
# что реально выживает после сведения с музыкой/эмбиентом/sfx; (в) цельный финальный
# файл одним проходом — честный «что получит слушатель без текста перед глазами».
import difflib


def similarity(a, b):
    return round(difflib.SequenceMatcher(None, a.strip(), b.strip()).ratio(), 4)


def extract_clip(src, t0, t1, dst):
    run([FF, "-y", "-i", src, "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", dst],
        f"вырезка {os.path.basename(dst)} [{t0:.2f},{t1:.2f}]")
    return dst


def stage9_transcripts(final_path, timing, tl, scene):
    narrator_clip = os.path.join(MEAS_DIR, "narrator_from_final.wav")
    ivan_clip = os.path.join(MEAS_DIR, "ivan_from_final.wav")
    extract_clip(final_path, tl["t_narrator_start_sec"],
                 tl["t_narrator_start_sec"] + tl["narrator_dur_sec"], narrator_clip)
    extract_clip(final_path, tl["t_ivan_start_sec"],
                 tl["t_ivan_start_sec"] + max(tl["ivan_dur_sec"], FOOTSTEPS_DUR), ivan_clip)

    narrator_raw = os.path.join(HERE, timing["narrator"]["файл"])
    ivan_raw = os.path.join(HERE, timing["ivan"]["файл"])
    paths = [narrator_raw, ivan_raw, narrator_clip, ivan_clip, final_path]

    helper = os.path.join(HERE, "whisper_transcribe.py")
    env = dict(os.environ)
    env["HF_HOME"] = os.path.join(STEND, "whisper", "cache")
    env["HF_HUB_OFFLINE"] = "1"
    t0 = time.time()
    p = subprocess.run(["timeout", "300", sys.executable, helper] + paths,
                        cwd=STEND, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    print(f"whisper subprocess [{time.time()-t0:.1f}s] rc={p.returncode}", file=sys.stderr)
    if p.returncode != 0:
        raise RuntimeError(f"whisper_transcribe.py failed: {p.stderr[-2000:]}")
    transcripts = json.loads(p.stdout.strip().splitlines()[-1])

    narrator_text = next(e["text"] for e in scene["timeline"] if e.get("character") == "narrator")
    ivan_text = next(e["text"] for e in scene["timeline"] if e.get("character") == "ivan")

    result = {"_загрузка_модели_с": transcripts.get("_загрузка_модели_с")}
    result["narrator_raw_vs_оригинал"] = {
        "оригинал": narrator_text, "расшифровка": transcripts[narrator_raw]["текст"],
        "похожесть": similarity(narrator_text, transcripts[narrator_raw]["текст"]),
    }
    result["ivan_raw_vs_оригинал"] = {
        "оригинал": ivan_text, "расшифровка": transcripts[ivan_raw]["текст"],
        "похожесть": similarity(ivan_text, transcripts[ivan_raw]["текст"]),
    }
    result["narrator_из_финального_микса_vs_оригинал"] = {
        "оригинал": narrator_text, "расшифровка": transcripts[narrator_clip]["текст"],
        "похожесть": similarity(narrator_text, transcripts[narrator_clip]["текст"]),
    }
    result["ivan_из_финального_микса_vs_оригинал"] = {
        "оригинал": ivan_text, "расшифровка": transcripts[ivan_clip]["текст"],
        "похожесть": similarity(ivan_text, transcripts[ivan_clip]["текст"]),
    }
    result["весь_финальный_файл_целиком"] = {
        "расшифровка": transcripts[final_path]["текст"],
        "комментарий": "один проход по всей сцене (музыка+эмбиент+sfx+обе реплики) — что увидел бы "
                       "распознаватель без заранее известных временных окон речи",
    }
    path = os.path.join(MEAS_DIR, "transcripts.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    return result


# ---------------------------------------------------------------------------
# Этап 10 (Шаг 5 задания): ударение на омографе "замок" — 3 режима Silero,
# speaker='xenia' (тот же голос, что в zamery-1/run_silero_omografy.py — для
# сравнимости sha256 с прежним замером).
UDARENIE_DIR = os.path.join(OUT, "udarenie")
UDARENIE_PHRASE = "Старый замок стоял на горе."


def stage10_udarenie():
    os.makedirs(UDARENIE_DIR, exist_ok=True)
    path = os.path.join(OUT, "udarenie_compare.json")

    from ruaccent import RUAccent
    accentizer = RUAccent()
    accentizer.load(omograph_model_size="turbo3.1", use_dictionary=True)
    ruaccent_text = accentizer.process_all(UDARENIE_PHRASE)

    import torch
    model, _ = torch.hub.load(repo_or_dir="snakers4/silero-models", model="silero_tts",
                               language="ru", speaker="v3_1_ru", trust_repo=True)

    variants = {
        "a_vstroenny_akcentuator": {"text": UDARENIE_PHRASE, "put_accent": True,
                                     "описание": "Silero сама расставляет ударения (put_accent=True), без ручных знаков +"},
        "b_ruaccent_plus": {"text": ruaccent_text, "put_accent": True,
                             "описание": f"RUAccent.process_all() расставил знаки + сам: «{ruaccent_text}»"},
        "c_ruchnoy_zamok_udarenie_o": {"text": "Старый зам+ок стоял на горе.", "put_accent": True,
                                        "описание": "ручной знак + -> замо́к (запор) — НЕВЕРНО для этой фразы по смыслу"},
        "d_ruchnoy_zamok_udarenie_a": {"text": "Старый з+амок стоял на горе.", "put_accent": True,
                                        "описание": "ручной знак + -> за́мок (крепость) — ВЕРНО для этой фразы по смыслу"},
    }

    results = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    for name, cfg in variants.items():
        wav_path = os.path.join(UDARENIE_DIR, f"{name}.wav")
        if name not in results:
            audio = model.apply_tts(text=cfg["text"], speaker="xenia", sample_rate=SAMPLE_RATE,
                                     put_accent=cfg["put_accent"], put_yo=True)
            pcm16 = (audio.numpy() * 32767).astype(np.int16)
            with wave.open(wav_path, "wb") as wf:
                wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SAMPLE_RATE)
                wf.writeframes(pcm16.tobytes())
            results[name] = {
                "текст_в_синтез": cfg["text"], "описание": cfg["описание"],
                "sha256": sha256_of(wav_path), "файл": os.path.relpath(wav_path, HERE),
                "длительность_с": round(len(audio) / SAMPLE_RATE, 3),
            }
            with open(path, "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False, indent=1)

    # Сравнение с zamery-1 (там тот же приём, другой заход — числа оттуда вписаны вручную
    # из zamery-1/README.md, строки ~260-271, не пересчитаны автоматически)
    z1_ref = {
        "за+амок (крепость, з+амок)": "2df6c6…",
        "зам+ок (запор) и без знака (замо́к по умолчанию)": "0d144c…",
    }
    results["_сравнение_с_zamery_1"] = {
        "ссылка": "../zamery-1/README.md (строки ~260-271) и ../zamery-1/out/udarenie_fonemy/ (Piper, через фонемы)",
        "zamery_1_sha256_префиксы": z1_ref,
        "наши_sha256_полные": {k: v["sha256"] for k, v in results.items() if k.startswith(("a_", "b_", "c_", "d_"))},
        "комментарий": "zamery-1 — другой движок (Piper, фонемный ввод, CC0); ЭТИ хеши туда не должны "
                       "совпасть по определению (другой движок). Но здесь намеренно оставлена сама "
                       "проверка: см. README.md раздел Шаг 5 — префиксы 2df6c6.../0d144c... в "
                       "zamery-1/README.md относятся к КОНТРОЛЬНОЙ ПРОБЕ НА SILERO (не на Piper), "
                       "сделанной раньше в замере 1 тем же способом (xenia, put_accent). Сравнение "
                       "полных хешей ниже с этими префиксами — настоящая проверка воспроизводимости "
                       "Silero между разными запусками/процессами (см. README.md, это оказалось находкой).",
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    return results


if __name__ == "__main__":
    main()
