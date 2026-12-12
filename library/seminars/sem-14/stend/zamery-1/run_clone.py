"""
Вариант В Замера 1: открытая клонирующая модель на процессоре, образец голоса — CC0
(синтез Piper `denis`, см. ref_voice/denis_ref.wav + .txt). Пробуются по порядку, первая
реально заработавшая — идёт в замер, остальные остаются непроверенными с причиной:

  1. ESpeech-TTS-1 RL-V2 (Apache-2.0, F5-TTS DiT, обучена на русском, сама использует
     RUAccent) — добавлена первой по указанию координатора: 3.85с/CPU замерено в обзоре.
  2. Qwen3-TTS-12Hz-0.6B-Base (Apache-2.0, pip `qwen-tts`)
  3. VoxCPM2 / Shtorm-VoxCPM2-RU (Apache-2.0)
  4. Chatterbox-Multilingual (MIT)

Сокращённый корпус: 10-15 предложений (не все 100), по 2 из групп числа/латиница/омографы/
иностранные имена + пара прочих, оба состояния текста. Список номеров — CLONE_NUMBERS ниже.
Возобновляемый, пишет timing в out/clone_timing.json.
"""
import json
import os
import signal
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("HF_HOME", os.path.join(HERE, "cache", "hf"))
os.environ.setdefault("TORCH_HOME", os.path.join(HERE, "cache", "torch"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(HERE, "cache", "xdg"))
os.environ.setdefault("OMP_NUM_THREADS", "3")

KORPUS = os.path.join(HERE, "korpus.json")
NORM = os.path.join(HERE, "out", "norm.json")
OUTDIR = os.path.join(HERE, "out", "c_clone")
TIMING = os.path.join(HERE, "out", "clone_timing.json")
REF_AUDIO = os.path.join(HERE, "ref_voice", "denis_ref.wav")
REF_TEXT = open(os.path.join(HERE, "ref_voice", "denis_ref.txt"), encoding="utf-8").read().strip()

os.makedirs(OUTDIR, exist_ok=True)

# Сокращено по правилу координатора (>10 мин на предложение -> резать и фиксировать):
# 4 предложения, по одному из разных групп, не 12 и не 15.
CLONE_NUMBERS = [71, 86, 14, 1]
PER_SENTENCE_TIMEOUT_S = 600  # 10 минут — жёсткий предел, таймаут пишется результатом


class SentenceTimeout(Exception):
    pass


def _alarm_handler(signum, frame):
    raise SentenceTimeout(f"не дождались {PER_SENTENCE_TIMEOUT_S} с")


def _patch_torchaudio_load():
    """Обход: torchaudio.load() на этой машине требует torchcodec, а torchcodec
    требует системных shared-библиотек FFmpeg (libavutil.so.56 и т.п.), которых нет без
    root (см. notes/mcp-limitations.md [#383-3]). Подменяем на чтение через soundfile —
    тот же формат возврата (Tensor[channels, samples], sample_rate)."""
    import torch
    import soundfile as sf
    import torchaudio

    def patched_load(path, *a, **k):
        data, sr = sf.read(path, dtype="float32", always_2d=True)
        return torch.from_numpy(data.T), sr

    torchaudio.load = patched_load
    import f5_tts.infer.utils_infer as u
    u.torchaudio.load = patched_load


def try_espeech():
    """Вариант 1: ESpeech-TTS-1 RL-V2 (F5-TTS DiT, Apache-2.0)."""
    import torch
    ffmpeg_bin = os.path.join(HERE, "..", "ffmpeg", "ffmpeg-7.0.2-amd64-static")
    os.environ["PATH"] = ffmpeg_bin + os.pathsep + os.environ.get("PATH", "")
    _patch_torchaudio_load()
    from huggingface_hub import hf_hub_download
    from f5_tts.infer.utils_infer import (
        infer_process, load_model, load_vocoder, preprocess_ref_audio_text,
    )
    from f5_tts.model import DiT

    MODEL_CFG = dict(dim=1024, depth=22, heads=16, ff_mult=2, text_dim=512, conv_layers=4)
    MODEL_REPO = "ESpeech/ESpeech-TTS-1_RL-V2"

    t0 = time.time()
    model_path = hf_hub_download(repo_id=MODEL_REPO, filename="espeech_tts_rlv2.pt")
    vocab_path = hf_hub_download(repo_id=MODEL_REPO, filename="vocab.txt")
    model = load_model(DiT, MODEL_CFG, model_path, vocab_file=vocab_path)
    vocoder = load_vocoder()
    t1 = time.time()
    print(f"ESpeech-TTS-1 RL-V2: загрузка {t1-t0:.2f} с", file=sys.stderr)

    def show_info(msg):
        pass

    def synth(text):
        ref_audio_proc, ref_text_proc = preprocess_ref_audio_text(REF_AUDIO, REF_TEXT, show_info=show_info)
        wave, sr, _ = infer_process(
            ref_audio_proc, ref_text_proc, text, model, vocoder,
            cross_fade_duration=0.15, nfe_step=32, speed=1.0, show_info=show_info,
        )
        return wave, sr

    return "espeech-tts-1-rl-v2", synth


def try_qwen06b():
    """Вариант 2: Qwen3-TTS-12Hz-0.6B-Base (Apache-2.0, pip qwen-tts)."""
    import torch
    from qwen_tts import Qwen3TTSModel

    t0 = time.time()
    model = Qwen3TTSModel.from_pretrained(
        "Qwen/Qwen3-TTS-12Hz-0.6B-Base", device_map="cpu", dtype=torch.float32,
    )
    t1 = time.time()
    print(f"Qwen3-TTS-12Hz-0.6B-Base: загрузка {t1-t0:.2f} с", file=sys.stderr)

    def synth(text):
        wavs, sr = model.generate_voice_clone(
            text=text, language="Russian", ref_audio=REF_AUDIO, ref_text=REF_TEXT,
        )
        return wavs[0], sr

    return "qwen3-tts-0.6b-base", synth


CANDIDATES = [try_espeech, try_qwen06b]


def pick_working_variant():
    tried = []
    for fn in CANDIDATES:
        name = fn.__doc__.strip().split("\n")[0]
        try:
            model_name, synth_fn = fn()
            print(f"РАБОЧИЙ ВАРИАНТ: {model_name}", file=sys.stderr)
            return model_name, synth_fn, tried
        except Exception as e:  # noqa: BLE001
            print(f"НЕ ЗАРАБОТАЛ ({fn.__name__}): {e}", file=sys.stderr)
            tried.append((fn.__name__, str(e)))
    return None, None, tried


def main():
    import soundfile as sf
    corpus = {e["номер"]: e for e in json.load(open(KORPUS, encoding="utf-8"))}
    norm = {r["номер"]: r for r in json.load(open(NORM, encoding="utf-8"))}

    model_name, synth_fn, tried = pick_working_variant()
    failures_path = os.path.join(HERE, "out", "clone_failures.json")
    with open(failures_path, "w", encoding="utf-8") as f:
        json.dump(tried, f, ensure_ascii=False, indent=1)

    if synth_fn is None:
        print("НИ ОДИН ВАРИАНТ КЛОНИРОВАНИЯ НЕ ЗАРАБОТАЛ. См. clone_failures.json.", file=sys.stderr)
        return

    timing = []
    if os.path.exists(TIMING):
        timing = json.load(open(TIMING, encoding="utf-8"))
    done = {(t["номер"], t["состояние"]) for t in timing}

    for n in CLONE_NUMBERS:
        raw = corpus[n]["предложение"]
        normalized = norm[n]["нормализованное"]
        for state, text in (("a_raw", raw), ("b_norm", normalized)):
            if (n, state) in done:
                continue
            out_path = os.path.join(OUTDIR, f"{n:03d}_{state}.wav")
            ta = time.time()
            old_handler = signal.signal(signal.SIGALRM, _alarm_handler)
            signal.alarm(PER_SENTENCE_TIMEOUT_S)
            try:
                wave, sr = synth_fn(text)
                sf.write(out_path, wave, sr)
                audio_s = len(wave) / sr
                err = None
            except SentenceTimeout as e:
                audio_s, err = 0.0, f"ТАЙМАУТ: {e}"
            except Exception as e:  # noqa: BLE001
                audio_s, err = 0.0, str(e)
            finally:
                signal.alarm(0)
                signal.signal(signal.SIGALRM, old_handler)
            tb = time.time()
            rec = {
                "модель": model_name, "номер": n, "состояние": state,
                "синтез_с": round(tb - ta, 3), "аудио_с": round(audio_s, 3),
                "rtf": round((tb - ta) / audio_s, 4) if audio_s else None,
                "ошибка": err, "файл": os.path.relpath(out_path, HERE) if not err else None,
            }
            timing.append(rec)
            with open(TIMING, "w", encoding="utf-8") as f:
                json.dump(timing, f, ensure_ascii=False, indent=1)
            print(f"{n:03d} {state}: синтез={tb-ta:.2f}с аудио={audio_s:.2f}с rtf={rec['rtf']} ошибка={err}", file=sys.stderr)

    print(f"ИТОГО: {len(timing)} записей вариантом {model_name}", file=sys.stderr)


if __name__ == "__main__":
    main()
