"""
Сборка подкаста v2 (issue #383) — прямой ответ на претензию владельца: «шум на фоне,
где паузы, ударения, выражение, вздохи».

Что меняется относительно assemble.py (Замер 4, v1):

1. Подкладка — статично приглушена к измеренной разнице −20 дБ от голоса (требование
   владельца: 18-22 дБ; практика подкаста — 15-25 дБ), ПОТОМ лёгкий sidechaincompress
   поверх (мягче и с длинным release=700мс, не release=300мс как в v1 — чтобы не
   проскакивать обратно в короткие паузы между фразами). В v1 было наоборот: подкладка
   не была приглушена статично вовсе, и всю работу тащил sidechaincompress с
   release=300, который (измерено в zamery-3/README.md §5) на тишине даёт всего
   ≈1,4-2,6 дБ приглушения — то есть почти не приглушает в паузах. Разница 6 дБ,
   найденная в этой сессии (voiceA48 −18,4 LUFS vs mixA_bgducked −24,4 LUFS), была
   следствием именно этого: базовый уровень подкладки сам был почти равен голосу.
2. Убран огульный volume=2 после amix — финальная громкость нормализуется ОДИН раз,
   loudnorm двухпроходным к −16 LUFS, на самом последнем файле цепочки (не на
   промежуточном WAV — находка §3.4 README Замера 4 остаётся в силе).
3. Второй вариант сборки — ВООБЩЕ без подкладки под речью (музыка только под джингл,
   разделители и закрытие) — обычная практика разговорного подкаста.
4. Паузы внутри реплики — настоящие: per-block synthesize_wav() с sentence_silence
   (см. synth_piper_v2.py, находка — voice.synthesize() этот параметр молча
   игнорирует). Паузы МЕЖДУ смысловыми блоками — явные, 0.9-1.1с, вставленные здесь.
5. Вздохи — настоящие сэмплы CC0 (Freesound через Openverse, лицензия проверена по
   полю license=cc0 в ответе API для каждого файла, происхождение — zamery-4/VZDOHI-proishozhdenie.json),
   вставлены перед шагами с меткой [вдох] в тексте v2 (после RUNorm; маркер не уходит
   в синтез, см. normalize_texts_v2.py).

Проверка (встроена в этот же скрипт, числа идут в out/podcast_v2_report.json):
  - ebur128 голоса (чистый конкатенированный трек реплики) отдельно от подкладки
    (после статичного приглушения) — числом, не на словах;
  - silencedetect на чистом голосе (контроль) и на готовом миксе — число найденных
    пауз должно быть сопоставимого порядка, не "подкаст 3 паузы против 19 у голоса",
    как было в v1 (README §диагноз).
"""
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
FF = os.path.join(HERE, "..", "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffmpeg")
FFPROBE = os.path.join(os.path.dirname(FF), "ffprobe")
SLOI = os.path.join(HERE, "..", "zamery-3", "sloi")
OUT = os.path.join(HERE, "out")
VZDOHI = os.path.join(OUT, "vzdohi")
VYPUSK = os.path.join(HERE, "vypusk")

timing = []
TIMING_PATH = os.path.join(OUT, "assembly_v2_timing.json")


def run(cmd, label):
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True)
    t1 = time.time()
    rec = {"шаг": label, "время_с": round(t1 - t0, 3), "код_возврата": r.returncode}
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
    return run([FF, "-y", "-i", src, "-ar", "48000", "-ac", "2", dst],
                f"конвертация 48k стерео: {os.path.basename(src)}")


def duration_of(path):
    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                         "-of", "default=noprint_wrappers=1:nokey=1", path],
                        capture_output=True, text=True)
    return float(r.stdout.strip())


def silence_gen(dst, seconds):
    run([FF, "-y", "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
         "-t", f"{seconds:.3f}", dst], f"тишина {seconds:.2f}с -> {os.path.basename(dst)}")


def ebur128_measure(src, label):
    r = run([FF, "-i", src, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"], label)
    txt = r.stderr
    i_vals = re.findall(r"I:\s*([\-\d\.]+)\s*LUFS", txt)
    peak_vals = re.findall(r"Peak:\s*([\-\d\.]+)\s*dBFS", txt)
    return {"integrated_LUFS": i_vals[-1] if i_vals else None,
            "true_peak": peak_vals[-1] if peak_vals else None}


def silencedetect_count(src, label, noise_db=-35, min_dur=0.2):
    r = run([FF, "-i", src, "-af", f"silencedetect=noise={noise_db}dB:d={min_dur}", "-f", "null", "-"], label)
    starts = re.findall(r"silence_start:\s*([\-\d\.]+)", r.stderr)
    return len(starts)


def concat(pieces, dst, label):
    lst = dst + ".txt"
    with open(lst, "w", encoding="utf-8") as f:
        for p in pieces:
            f.write(f"file '{os.path.abspath(p)}'\n")
    run([FF, "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ar", "48000", "-ac", "2", dst], label)


def loudnorm_twopass(src, dst, target_i=-16, target_tp=-1.5, target_lra=11):
    r = run([FF, "-i", src, "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json",
             "-f", "null", "-"], "loudnorm проход 1 (измерение)")
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    measured = json.loads(m.group(0))
    cmd2 = [FF, "-y", "-i", src, "-af",
            (f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:"
             f"measured_I={measured['input_i']}:measured_TP={measured['input_tp']}:"
             f"measured_LRA={measured['input_lra']}:measured_thresh={measured['input_thresh']}:"
             f"linear=true:print_format=summary"),
            "-ar", "48000", dst]
    run(cmd2, "loudnorm проход 2 (применение)")
    return measured


# ---------------------------------------------------------------------------
def build_voice_track(prefix, manifest_seq, breath_assign, tag):
    """Собирает один трек реплики (речь + настоящие межблочные паузы + вдохи)
    из блоков synth_v2 по порядку manifest_seq (см. out/synth_v2_manifest.json).
    breath_assign — список путей к wav вдохов, по порядку встречи маркеров [вдох]
    В ЭТОМ manifest_seq."""
    pieces = []
    plain_pause = os.path.join(OUT, "pausa_0.9s.wav")
    if not os.path.exists(plain_pause):
        silence_gen(plain_pause, 0.9)
    pre_breath = os.path.join(OUT, "pre_breath_0.15s.wav")
    post_breath = os.path.join(OUT, "post_breath_0.25s.wav")
    if not os.path.exists(pre_breath):
        silence_gen(pre_breath, 0.15)
    if not os.path.exists(post_breath):
        silence_gen(post_breath, 0.25)

    breath_i = 0
    first = True
    for item in manifest_seq:
        if item["тип"] == "вдох":
            pieces.append(pre_breath)
            pieces.append(breath_assign[breath_i])
            pieces.append(post_breath)
            breath_i += 1
            continue
        if not first:
            pieces.append(plain_pause)
        first = False
        pieces.append(os.path.join(HERE, item["файл"]))

    dst = os.path.join(OUT, f"{prefix}_{tag}_track.wav")
    concat(pieces, dst, f"сборка трека реплики ({prefix}, {tag}): {len(pieces)} кусков")
    return dst


def duck_and_mix_v2(bg_src, voice_src, out_prefix, target_offset_db=20.0):
    """Статичное приглушение подкладки к target_offset_db ниже LUFS голоса, затем
    мягкий sidechaincompress (release=700, не 300 как в v1) сверху. Возвращает
    (путь_к_миксу, замеры голоса, замеры подкладки после статичного приглушения)."""
    voice_dur = duration_of(voice_src)
    voice_lufs = float(ebur128_measure(voice_src, f"ebur128 голоса ({out_prefix})")["integrated_LUFS"])

    bg_looped = os.path.join(OUT, f"{out_prefix}_bgloop.wav")
    run([FF, "-y", "-stream_loop", "-1", "-i", bg_src, "-t", f"{voice_dur:.3f}",
         "-ar", "48000", "-ac", "2", bg_looped], f"петля подкладки на {voice_dur:.2f} с ({out_prefix})")
    bg_raw_lufs = float(ebur128_measure(bg_looped, f"ebur128 подкладки ДО приглушения ({out_prefix})")["integrated_LUFS"])

    target_bg_lufs = voice_lufs - target_offset_db
    static_gain_db = target_bg_lufs - bg_raw_lufs

    bg_static = os.path.join(OUT, f"{out_prefix}_bgstatic.wav")
    run([FF, "-y", "-i", bg_looped, "-af", f"volume={static_gain_db:.2f}dB", bg_static],
        f"статичное приглушение подкладки {static_gain_db:.2f} дБ -> целевые −{target_offset_db} дБ от голоса ({out_prefix})")
    bg_static_measured = ebur128_measure(bg_static, f"ebur128 подкладки ПОСЛЕ статичного приглушения ({out_prefix})")

    bg_ducked = os.path.join(OUT, f"{out_prefix}_bgducked.wav")
    run([FF, "-y", "-i", bg_static, "-i", voice_src, "-filter_complex",
         "[0:a][1:a]sidechaincompress=threshold=0.01:ratio=6:attack=10:release=700:makeup=1[bgd]",
         "-map", "[bgd]", bg_ducked],
        f"лёгкий sidechaincompress поверх уже тихой подкладки, release=700 ({out_prefix})")

    mix = os.path.join(OUT, f"{out_prefix}_mix.wav")
    run([FF, "-y", "-i", bg_ducked, "-i", voice_src, "-filter_complex",
         "amix=inputs=2:duration=longest:dropout_transition=0", mix],
        f"amix подкладка(тихая)+голос, БЕЗ ручного volume=2 ({out_prefix})")

    return mix, {"integrated_LUFS": str(voice_lufs)}, bg_static_measured, {
        "bg_raw_LUFS": round(bg_raw_lufs, 2), "voice_LUFS": round(voice_lufs, 2),
        "static_gain_применено_дБ": round(static_gain_db, 2),
        "целевое_смещение_дБ": target_offset_db,
    }


def main():
    os.makedirs(VYPUSK, exist_ok=True)

    manifest = json.load(open(os.path.join(OUT, "synth_v2_manifest.json"), encoding="utf-8"))
    seqA = manifest["podcast_a_denis_v2.txt"]["последовательность"]
    seqB = manifest["podcast_b_dmitri_v2.txt"]["последовательность"]

    breaths_all = [
        os.path.join(VZDOHI, "reitanna_malesigh_trim.wav"),
        os.path.join(VZDOHI, "davidnagel_sigh_trim.wav"),
    ]
    # A имеет 2 маркера [вдох], B имеет 2 — переиспользуем те же 2 файла в каждом
    # треке (не один и тот же вдох дважды подряд внутри одного трека — порядок разный).
    breathsA = [breaths_all[0], breaths_all[1]]
    breathsB = [breaths_all[1], breaths_all[0]]

    voiceA_track = build_voice_track("podcast_a_v2", seqA, breathsA, "clean")
    voiceB_track = build_voice_track("podcast_b_v2", seqB, breathsB, "clean")

    jingle48 = os.path.join(OUT, "jingle48.wav")
    div48 = os.path.join(OUT, "div48.wav")
    divclose48 = os.path.join(OUT, "divclose48.wav")
    to_pcm48(os.path.join(SLOI, "jingle-osnovnoy.ogg"), jingle48)
    to_pcm48(os.path.join(SLOI, "razdelitel-1-nudge.ogg"), div48)
    to_pcm48(os.path.join(SLOI, "razdelitel-3-music-box.ogg"), divclose48)
    bg48 = os.path.join(OUT, "bg48.wav")
    to_pcm48(os.path.join(SLOI, "podlozhka-osnovnaya-loop.mp3"), bg48)

    # Контроль: silencedetect на ЧИСТОМ голосе (без подкладки вовсе) — это и есть
    # «сколько пауз реально есть», относительно которого проверяется готовый микс.
    clean_concat = os.path.join(OUT, "v2_clean_voice_concat.wav")
    concat([voiceA_track, div48, voiceB_track], clean_concat, "конкатенация чистых реплик (контроль пауз, без подкладки и без джингла)")
    clean_pause_count = silencedetect_count(clean_concat, "silencedetect на чистых репликах (контроль)")

    reports = {}

    # ===== Вариант 1: с подкладкой (статично приглушённой + лёгкий sidechain) =====
    mixA, voiceA_m, bgA_m, deltaA = duck_and_mix_v2(bg48, voiceA_track, "v2A", target_offset_db=20.0)
    mixB, voiceB_m, bgB_m, deltaB = duck_and_mix_v2(bg48, voiceB_track, "v2B", target_offset_db=20.0)

    outro_tail = os.path.join(OUT, "v2_outro_tail.wav")
    run([FF, "-y", "-i", bg48, "-t", "8", "-af", "afade=t=out:st=4:d=4", outro_tail],
        "хвост подкладки с затуханием (8с, закрытие)")

    raw_with_bg = os.path.join(OUT, "podcast_v2_s_podkladkoy_raw.wav")
    concat([jingle48, mixA, div48, mixB, outro_tail, divclose48], raw_with_bg,
           "конкатенация подкаста v2 (с подкладкой, черновая)")

    final_wav_bg = os.path.join(OUT, "podkast-v2-s-podkladkoy-intermediate.wav")
    measured_bg = loudnorm_twopass(raw_with_bg, final_wav_bg)
    final_mp3_bg = os.path.join(VYPUSK, "podkast-v2-s-podkladkoy.mp3")
    run([FF, "-y", "-i", final_wav_bg, "-c:a", "libmp3lame", "-b:a", "96k", final_mp3_bg],
        "экспорт в mp3 128kbps (вариант с подкладкой)")
    ebur_final_bg = ebur128_measure(final_mp3_bg, "ebur128 итогового mp3 (вариант с подкладкой)")
    pause_count_bg = silencedetect_count(final_mp3_bg, "silencedetect на итоговом mp3 (вариант с подкладкой)")
    dur_bg = duration_of(final_mp3_bg)

    reports["с_подкладкой"] = {
        "длительность_с": round(dur_bg, 2),
        "голос_LUFS_отдельно": {"A": voiceA_m, "B": voiceB_m},
        "подкладка_после_статичного_приглушения_LUFS": {"A": bgA_m, "B": bgB_m},
        "разница_голос_минус_подкладка_дБ": {
            "A": round(float(voiceA_m["integrated_LUFS"]) - float(bgA_m["integrated_LUFS"]), 2),
            "B": round(float(voiceB_m["integrated_LUFS"]) - float(bgB_m["integrated_LUFS"]), 2),
        },
        "детали_приглушения": {"A": deltaA, "B": deltaB},
        "loudnorm_измерено": measured_bg,
        "ebur128_итоговый_mp3": ebur_final_bg,
        "пауз_в_чистых_репликах_контроль": clean_pause_count,
        "пауз_в_готовом_mp3": pause_count_bg,
        "файл": os.path.relpath(final_mp3_bg, HERE),
    }

    # ===== Вариант 2: без подкладки под речью (музыка только джингл/разделители/outro) =====
    raw_no_bg = os.path.join(OUT, "podcast_v2_bez_podkladki_raw.wav")
    concat([jingle48, voiceA_track, div48, voiceB_track, outro_tail, divclose48], raw_no_bg,
           "конкатенация подкаста v2 (без подкладки под речью, черновая)")

    final_wav_nobg = os.path.join(OUT, "podkast-v2-bez-podkladki-intermediate.wav")
    measured_nobg = loudnorm_twopass(raw_no_bg, final_wav_nobg)
    final_mp3_nobg = os.path.join(VYPUSK, "podkast-v2-bez-podkladki.mp3")
    run([FF, "-y", "-i", final_wav_nobg, "-c:a", "libmp3lame", "-b:a", "96k", final_mp3_nobg],
        "экспорт в mp3 128kbps (вариант без подкладки)")
    ebur_final_nobg = ebur128_measure(final_mp3_nobg, "ebur128 итогового mp3 (вариант без подкладки)")
    pause_count_nobg = silencedetect_count(final_mp3_nobg, "silencedetect на итоговом mp3 (вариант без подкладки)")
    dur_nobg = duration_of(final_mp3_nobg)

    reports["без_подкладки"] = {
        "длительность_с": round(dur_nobg, 2),
        "loudnorm_измерено": measured_nobg,
        "ebur128_итоговый_mp3": ebur_final_nobg,
        "пауз_в_чистых_репликах_контроль": clean_pause_count,
        "пауз_в_готовом_mp3": pause_count_nobg,
        "файл": os.path.relpath(final_mp3_nobg, HERE),
        "примечание": "музыка только под джингл/разделители/хвост закрытия; под речью — тишина/вдохи, как в чистых репликах",
    }

    with open(os.path.join(OUT, "podcast_v2_report.json"), "w", encoding="utf-8") as f:
        json.dump(reports, f, ensure_ascii=False, indent=1)
    print("ГОТОВО:", json.dumps(reports, ensure_ascii=False, indent=1), file=sys.stderr)


if __name__ == "__main__":
    main()
