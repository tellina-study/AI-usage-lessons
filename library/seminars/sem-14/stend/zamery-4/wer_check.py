"""
Обратная расшифровка выпусков (подкаст, аудиокнига) faster-whisper + сверка с исходным
текстом jiwer (WER/CER). Два числа на каждый выпуск: raw WER (буквальное сравнение слов)
и normalized WER (lowercase + без пунктуации + схлопнутые пробелы — стандартные jiwer
transforms) — чтобы отделить «ASR расставил не ту пунктуацию» от настоящего расхождения.
Кэш faster-whisper — переиспользуем кэш zamery-1/stend/whisper (той же модели small/int8).
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WHISPER_CACHE = os.path.join(HERE, "..", "whisper", "cache")
os.environ.setdefault("HF_HOME", WHISPER_CACHE)
os.environ.setdefault("XDG_CACHE_HOME", WHISPER_CACHE)

OUT = os.path.join(HERE, "out")


def transcribe(path, model):
    t0 = time.time()
    segments, info = model.transcribe(path, language="ru", beam_size=5)
    text = " ".join(s.text.strip() for s in segments)
    t1 = time.time()
    return text, round(t1 - t0, 3)


def main():
    from faster_whisper import WhisperModel
    import jiwer

    t0 = time.time()
    model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2, num_workers=1)
    t1 = time.time()
    print(f"ЗАГРУЗКА faster-whisper small: {t1-t0:.3f} с", file=sys.stderr)

    norm = json.load(open(os.path.join(OUT, "norm.json"), encoding="utf-8"))

    targets = [
        ("подкаст", os.path.join(HERE, "vypusk", "podkast-zamer4.mp3"),
         norm["podcast_a_denis.txt"]["нормализованное"] + "\n" + norm["podcast_b_dmitri.txt"]["нормализованное"]),
        ("аудиокнига", os.path.join(HERE, "vypusk", "audiokniga-zamer4.m4b"),
         "\n".join(norm[f"audiobook_ch{i}.txt"]["нормализованное"] for i in range(1, 5))),
    ]

    transform = jiwer.Compose([
        jiwer.ToLowerCase(),
        jiwer.RemovePunctuation(),
        jiwer.RemoveMultipleSpaces(),
        jiwer.Strip(),
        jiwer.ReduceToListOfListOfWords(),
    ])

    results = {}
    for label, path, ref_text in targets:
        if not os.path.exists(path):
            print(f"ПРОПУСК {label}: файл не найден {path}", file=sys.stderr)
            continue
        hyp_text, t_s = transcribe(path, model)
        raw_wer = jiwer.wer(ref_text, hyp_text)
        norm_wer = jiwer.wer(ref_text, hyp_text, reference_transform=transform, hypothesis_transform=transform)
        raw_cer = jiwer.cer(ref_text, hyp_text)
        results[label] = {
            "файл": os.path.relpath(path, HERE),
            "время_расшифровки_с": t_s,
            "эталон_слов": len(ref_text.split()),
            "расшифровка_слов": len(hyp_text.split()),
            "WER_raw": round(raw_wer, 4),
            "WER_normalized": round(norm_wer, 4),
            "CER_raw": round(raw_cer, 4),
            "эталон_текст": ref_text,
            "расшифровка_текст": hyp_text,
        }
        print(f"{label}: WER_raw={raw_wer:.4f} WER_norm={norm_wer:.4f} CER={raw_cer:.4f} ({t_s} с)", file=sys.stderr)

    with open(os.path.join(OUT, "wer_report.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
