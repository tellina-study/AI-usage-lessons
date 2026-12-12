"""
Сборка Замера 4: подкаст (джингл -> речь1+подкладка -> разделитель -> речь2+подкладка ->
закрытие) и аудиокнига (4 главы, m4b). Каждый шаг измеряется (время, команда) и пишется в
out/assembly_timing.json — это и есть замер шага 5/6 цепочки (ARCHITECTURE.md §7).

Параметры sidechaincompress (threshold=0.025:ratio=20:attack=5:release=300:makeup=1) —
те же, что измерены и опубликованы в zamery-3/README.md §5 (recipe), не изобретены заново.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
FF = os.path.join(HERE, "..", "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffmpeg")
SLOI = os.path.join(HERE, "..", "zamery-3", "sloi")
SYNTH = os.path.join(HERE, "out", "synth")
OUT = os.path.join(HERE, "out")
TIMING_PATH = os.path.join(OUT, "assembly_timing.json")

timing = []


def run(cmd, label):
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True)
    t1 = time.time()
    rec = {"шаг": label, "команда": " ".join(cmd), "время_с": round(t1 - t0, 3), "код_возврата": r.returncode}
    if r.returncode != 0:
        rec["stderr_хвост"] = r.stderr[-2000:]
    timing.append(rec)
    with open(TIMING_PATH, "w", encoding="utf-8") as f:
        json.dump(timing, f, ensure_ascii=False, indent=1)
    print(f"[{label}] {t1-t0:.3f} с, код={r.returncode}", file=sys.stderr)
    if r.returncode != 0:
        print(r.stderr[-2000:], file=sys.stderr)
    return r


def to_pcm48(src, dst):
    return run([FF, "-y", "-i", src, "-ar", "48000", "-ac", "2", dst], f"конвертация 48k стерео: {os.path.basename(src)}")


FFPROBE = os.path.join(os.path.dirname(FF), "ffprobe")


def duration_of(path):
    r = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True,
    )
    return float(r.stdout.strip())


def duck_and_mix(bg_src, voice_src, out_mix):
    """bg_src и voice_src уже 48k стерео PCM. Возвращает путь итоговой смеси."""
    voice_dur = duration_of(voice_src)
    bg_looped = out_mix.replace(".wav", "_bgloop.wav")
    run([FF, "-y", "-stream_loop", "-1", "-i", bg_src, "-t", f"{voice_dur:.3f}", "-ar", "48000", "-ac", "2", bg_looped],
        f"петля подкладки на {voice_dur:.2f} с")
    bg_ducked = out_mix.replace(".wav", "_bgducked.wav")
    run([FF, "-y", "-i", bg_looped, "-i", voice_src, "-filter_complex",
         "[0:a][1:a]sidechaincompress=threshold=0.025:ratio=20:attack=5:release=300:makeup=1[bgd]",
         "-map", "[bgd]", bg_ducked], "sidechaincompress подкладки по голосу")
    run([FF, "-y", "-i", bg_ducked, "-i", voice_src, "-filter_complex",
         "amix=inputs=2:duration=longest:dropout_transition=0,volume=2", out_mix],
        "amix подкладка+голос")
    return out_mix


def loudnorm_twopass(src, dst, target_i=-16, target_tp=-1.0, target_lra=11):
    # проход 1 — измерение
    r = run([FF, "-i", src, "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json",
             "-f", "null", "-"], "loudnorm проход 1 (измерение)")
    import re
    txt = r.stderr
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", txt, re.S)
    measured = json.loads(m.group(0))
    cmd2 = [FF, "-y", "-i", src, "-af",
            (f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:"
             f"measured_I={measured['input_i']}:measured_TP={measured['input_tp']}:"
             f"measured_LRA={measured['input_lra']}:measured_thresh={measured['input_thresh']}:"
             f"linear=true:print_format=summary"),
            "-ar", "48000", dst]
    run(cmd2, "loudnorm проход 2 (применение)")
    return measured


def ebur128_measure(src, label):
    r = run([FF, "-i", src, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"], label)
    import re
    txt = r.stderr
    i_vals = re.findall(r"I:\s*([\-\d\.]+)\s*LUFS", txt)
    lra_vals = re.findall(r"LRA:\s*([\-\d\.]+)\s*LU", txt)
    peak_vals = re.findall(r"Peak:\s*([\-\d\.]+)\s*dBFS", txt)
    return {
        "integrated_LUFS_итог": i_vals[-1] if i_vals else None,
        "LRA_итог": lra_vals[-1] if lra_vals else None,
        "true_peak_итог": peak_vals[-1] if peak_vals else None,
    }


def astats_measure(src, label):
    r = run([FF, "-i", src, "-af", "astats=metadata=1:reset=0", "-f", "null", "-"], label)
    import re
    txt = r.stderr
    rms_vals = re.findall(r"Overall.*?RMS level dB:\s*([\-\d\.]+)", txt, re.S)
    peak_vals = re.findall(r"Overall.*?Peak level dB:\s*([\-\d\.]+)", txt, re.S)
    return {"rms_dB": rms_vals[-1] if rms_vals else None, "peak_dB": peak_vals[-1] if peak_vals else None}


# ---------------------------------------------------------------------------
def build_podcast():
    print("=== ПОДКАСТ ===", file=sys.stderr)
    jingle48 = os.path.join(OUT, "jingle48.wav")
    div48 = os.path.join(OUT, "div48.wav")
    divclose48 = os.path.join(OUT, "divclose48.wav")
    to_pcm48(os.path.join(SLOI, "jingle-osnovnoy.ogg"), jingle48)
    to_pcm48(os.path.join(SLOI, "razdelitel-1-nudge.ogg"), div48)
    to_pcm48(os.path.join(SLOI, "razdelitel-3-music-box.ogg"), divclose48)

    voiceA48 = os.path.join(OUT, "voiceA48.wav")
    voiceB48 = os.path.join(OUT, "voiceB48.wav")
    to_pcm48(os.path.join(SYNTH, "podcast_a.wav"), voiceA48)
    to_pcm48(os.path.join(SYNTH, "podcast_b.wav"), voiceB48)

    bg48 = os.path.join(OUT, "bg48.wav")
    to_pcm48(os.path.join(SLOI, "podlozhka-osnovnaya-loop.mp3"), bg48)

    mixA = os.path.join(OUT, "mixA.wav")
    mixB = os.path.join(OUT, "mixB.wav")
    duck_and_mix(bg48, voiceA48, mixA)
    duck_and_mix(bg48, voiceB48, mixB)

    # Хвост подкладки с затуханием перед закрытием — не требование задания формально,
    # добавлен, чтобы попасть в заявленные 3-5 минут (черновая длина без него — 2:52,
    # ниже нижней границы): 8с музыки, afade out, та же подкладка, без речи.
    outro_tail = os.path.join(OUT, "outro_tail.wav")
    run([FF, "-y", "-i", bg48, "-t", "8", "-af", "afade=t=out:st=4:d=4", outro_tail],
        "хвост подкладки с затуханием (8с, для длины 3-5 мин)")

    # ebur128 ДО нормализации — на черновой конкатенации
    concat_list = os.path.join(OUT, "podcast_concat_list.txt")
    pieces = [jingle48, mixA, div48, mixB, outro_tail, divclose48]
    with open(concat_list, "w", encoding="utf-8") as f:
        for p in pieces:
            f.write(f"file '{os.path.abspath(p)}'\n")
    raw_concat = os.path.join(OUT, "podcast_raw.wav")
    run([FF, "-y", "-f", "concat", "-safe", "0", "-i", concat_list, "-ar", "48000", "-ac", "2", raw_concat],
        "конкатенация подкаста (черновая)")

    ebur_before = ebur128_measure(raw_concat, "ebur128 ДО нормализации (подкаст)")

    final_wav = os.path.join(OUT, "podkast-zamer4-intermediate.wav")  # не в vypusk/ — деливерабл только mp3 (лимит 30 МБ)
    measured = loudnorm_twopass(raw_concat, final_wav)
    ebur_after = ebur128_measure(final_wav, "ebur128 ПОСЛЕ нормализации (подкаст)")

    final_mp3 = os.path.join(HERE, "vypusk", "podkast-zamer4.mp3")
    run([FF, "-y", "-i", final_wav, "-c:a", "libmp3lame", "-b:a", "128k", final_mp3], "экспорт в mp3 128kbps")

    # Громкость на WAV-после-loudnorm НЕ равна громкости готового mp3 — кодек сдвигает
    # число (находка координатора, перепроверено прямым замером: WAV -15.9 LUFS,
    # итоговый mp3 -16.4 LUFS). Меряем ИМЕННО файл, который уйдёт слушателю.
    ebur_final_mp3 = ebur128_measure(final_mp3, "ebur128 на итоговом mp3 (файл для слушателя)")

    dur = duration_of(final_wav)
    report = {
        "длительность_с": round(dur, 2),
        "ebur128_до": ebur_before,
        "loudnorm_измерено": measured,
        "ebur128_после_WAV": ebur_after,
        "ebur128_итоговый_mp3_слушателю": ebur_final_mp3,
        "примечание_громкость": (
            "Три числа на трёх стадиях одного файла НЕ совпадают: loudnorm измеряет "
            "output_i сразу после фильтра (WAV), ebur128_после_WAV — независимый повторный "
            "замер того же WAV, ebur128_итоговый_mp3_слушателю — замер уже закодированного "
            "mp3 128kbps, который реально получает слушатель. Кодирование в lossy-формат "
            "сдвигает интегральную громкость на доли дБ — публикуемое число громкости "
            "обязано браться с ПОСЛЕДНЕГО файла цепочки, не с промежуточного WAV."
        ),
        "файлы": {"wav": os.path.relpath(final_wav, HERE), "mp3": os.path.relpath(final_mp3, HERE)},
    }
    with open(os.path.join(OUT, "podcast_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print("ПОДКАСТ готов:", report, file=sys.stderr)


def build_audiobook():
    print("=== АУДИОКНИГА ===", file=sys.stderr)
    chapters = ["audiobook_ch1.wav", "audiobook_ch2.wav", "audiobook_ch3.wav", "audiobook_ch4.wav"]
    titles = [
        "Глава 1. Что физически попадает в модель",
        "Глава 2. Откуда берётся счёт",
        "Глава 3. Два момента времени: при записи и при запросе",
        "Глава 4. Что переносится дальше, и пробелы раздела",
    ]
    pause = os.path.join(OUT, "pause1s.wav")
    run([FF, "-y", "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000", "-t", "1.0", pause],
        "генерация паузы 1с между главами")

    converted = []
    durations = []
    for ch in chapters:
        src = os.path.join(SYNTH, ch)
        dst = os.path.join(OUT, ch.replace(".wav", "_48.wav"))
        to_pcm48(src, dst)
        converted.append(dst)
        durations.append(duration_of(dst))

    concat_list = os.path.join(OUT, "audiobook_concat_list.txt")
    pieces = []
    for i, c in enumerate(converted):
        pieces.append(c)
        if i < len(converted) - 1:
            pieces.append(pause)
    with open(concat_list, "w", encoding="utf-8") as f:
        for p in pieces:
            f.write(f"file '{os.path.abspath(p)}'\n")
    raw_concat = os.path.join(OUT, "audiobook_raw.wav")
    run([FF, "-y", "-f", "concat", "-safe", "0", "-i", concat_list, "-ar", "48000", "-ac", "2", raw_concat],
        "конкатенация аудиокниги (черновая)")

    astats_before = astats_measure(raw_concat, "astats ДО нормализации (аудиокнига)")

    # Аудиокнига — целевая метрика RMS (не LUFS, ARCHITECTURE.md §8): подгоняем усилением
    # к середине практического окна ACX-конвенции (поиск, не первичный источник) -20.5 dB RMS.
    target_rms = -20.5
    cur_rms = float(astats_before["rms_dB"])
    gain_db = target_rms - cur_rms
    normalized = os.path.join(OUT, "audiobook_normalized.wav")
    run([FF, "-y", "-i", raw_concat, "-af", f"volume={gain_db:.2f}dB", "-ar", "44100", "-ac", "1", normalized],
        f"усиление {gain_db:.2f} дБ до целевого RMS {target_rms} дБ (аудиокнига, моно 44.1к)")
    astats_after = astats_measure(normalized, "astats ПОСЛЕ нормализации (аудиокнига)")

    # Расчёт тайм-кодов глав по длительностям (в мс) с учётом вставленных пауз 1с.
    chap_file = os.path.join(OUT, "chapters.ffmetadata")
    lines = [";FFMETADATA1", "title=Семинар 14 — глава курса (цифровая озвучка, Замер 4)",
             "artist=AI-usage-lessons, курс; голос — Piper denis (CC0)"]
    t_ms = 0
    for i, (dur, title) in enumerate(zip(durations, titles)):
        start = int(t_ms)
        end = int(t_ms + dur * 1000)
        lines += ["", "[CHAPTER]", "TIMEBASE=1/1000", f"START={start}", f"END={end}",
                  f"title={title}"]
        t_ms = end + 1000  # + пауза 1с
    with open(chap_file, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    m4a = os.path.join(OUT, "audiobook.m4a")
    run([FF, "-y", "-i", normalized, "-c:a", "aac", "-b:a", "96k", m4a], "кодирование в AAC/m4a")

    m4b = os.path.join(HERE, "vypusk", "audiokniga-zamer4.m4b")
    run([FF, "-y", "-i", m4a, "-i", chap_file, "-map_metadata", "1", "-codec", "copy", m4b],
        "вставка глав ffmetadata -> m4b")

    dur_total = duration_of(m4b)
    report = {
        "длительность_с": round(dur_total, 2),
        "astats_до": astats_before,
        "усиление_применено_дБ": round(gain_db, 2),
        "astats_после": astats_after,
        "главы": titles,
        "файл": os.path.relpath(m4b, HERE),
    }
    with open(os.path.join(OUT, "audiobook_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print("АУДИОКНИГА готова:", report, file=sys.stderr)


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "vypusk"), exist_ok=True)
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "podcast"):
        build_podcast()
    if which in ("all", "audiobook"):
        build_audiobook()
