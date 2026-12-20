"""Reproducible, one-model-per-process benchmark for the Russian Farfield split."""
from __future__ import annotations

import argparse
import importlib.metadata
import json
import os
import platform
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

from backends import MODELS, ROOT, recognizer, weights
from scoring import NORMALIZER, read_jsonl, score, sha256, summary

UNLABELED = {
    "test:000848": "e8678c6d3478d2849ba4a08459856f8f52ac4e56081ad173d903167e1de21fa8",
}


def utc():
    return datetime.now(timezone.utc).isoformat()


def write_json(path: Path, data: dict):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def append(path: Path, data: dict):
    with path.open("a", encoding="utf-8") as file:
        print(json.dumps(data, ensure_ascii=False, allow_nan=False), file=file)


def select(manifest: Path, split: str, limit: int | None):
    rows = []
    known = set()
    for row in read_jsonl(manifest):
        if row["split"] != split and not (split == "dev" and row["split"] == "validation"):
            continue
        if not all(isinstance(row.get(k), str) and row[k].strip() for k in ("id", "audio")):
            raise ValueError(f"{split}: нужны непустые строки id и audio")
        if split == "test" and row["id"] in UNLABELED:
            if row["text"] is not None or row.get("audio_sha256") != UNLABELED[row["id"]]:
                raise ValueError("Изменились данные записи без эталона, нужна новая версия протокола")
        elif not isinstance(row["text"], str) or not row["text"].strip():
            raise ValueError(f"{row['id']}: отсутствует эталонная расшифровка")
        if row["id"] in known:
            raise ValueError(f"Дублируется id {row['id']}")
        rows.append(row)
        known.add(row["id"])
    if not rows:
        raise ValueError(f"В манифесте нет {split}")
    if split == "test" and known != {f"test:{i:06d}" for i in range(1916)}:
        raise ValueError("Набор id не соответствует тестовой части Golos Farfield")
    return rows[:limit]


def run(args, output):
    import soundfile as sf
    import torch

    if args.device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA недоступна, автоматического перехода на CPU нет")
    manifest = args.manifest.resolve()
    rows = select(manifest, args.split, args.limit)
    labeled = sum(row["text"] is not None for row in rows)
    provenance = manifest.with_name("provenance.json")
    torch.manual_seed(0)
    checkpoint = None
    if args.model_path is not None:
        if args.model != "qwen":
            raise ValueError("Локальный checkpoint поддерживается только для модели qwen")
        directory = args.model_path.expanduser().resolve()
        if not directory.is_dir() or not (directory / "model.safetensors").is_file():
            raise ValueError(f"Нет полноценного Qwen checkpoint: {directory}")
        checkpoint = directory
        weight_hashes = {
            file.name: sha256(file) for file in sorted(directory.iterdir()) if file.is_file()
        }
    else:
        directory, weight_hashes = weights(args.model)
    metadata = {
        "schema": 1,
        "started_utc": utc(),
        "manifest_sha256": sha256(manifest),
        "manifest_name": manifest.name,
        "provenance": json.loads(provenance.read_text(encoding="utf-8")) if provenance.exists() else None,
        "split": args.split, "limit": args.limit, "count": len(rows),
        "model": MODELS[args.model], "model_files_sha256": weight_hashes,
        "checkpoint": str(checkpoint) if checkpoint else None,
        "device": args.device,
        "gpu": torch.cuda.get_device_name(0) if args.device == "cuda" else None,
        "precision": ("fp16 encoder" if args.model == "gigaam" else "fp16")
                     if args.device == "cuda" else "fp32",
        "cuda": torch.version.cuda, "seed": 0, "sample_rate": 16000, "channels": 1,
        "torch_build": torch.__version__,
        "excluded_from_wer": UNLABELED if args.split == "test" else {},
        "normalizer": NORMALIZER,
        "python": platform.python_version(),
        "packages": {d.name: d.version for d in importlib.metadata.distributions()},
        "source_sha256": {file: sha256(ROOT / file) for file in (
            "models.json", "run.py", "scoring.py", "backends.py", "requirements.lock")},
    }
    write_json(output / "metadata.json", metadata)
    write_json(output / "summary.json", summary([], len(rows), labeled))
    transcribe = recognizer(args.model, directory, args.device)
    records = []
    consecutive_failures = 0
    with torch.inference_mode():
        for i, row in enumerate(rows, start=1):
            try:
                relative = Path(row["audio"])
                base = ROOT.parents[1] if relative.parts[0] == "data" else manifest.parent
                path = base / relative
                digest = sha256(path)
                expected = row.get("audio_sha256", row.get("wav_sha256"))
                if expected and digest != expected:
                    raise ValueError("SHA-256 WAV расходится с манифестом")
                with sf.SoundFile(path) as wav:
                    if wav.format not in {"WAV", "WAVEX"} or wav.samplerate != 16000 or wav.channels != 1:
                        raise ValueError("Нужен WAV, 16 кГц, моно")
                    if not 0 < wav.frames <= 30 * 16000:
                        raise ValueError("Продолжительность реплики должна быть в (0, 30] секунд")
                    audio = wav.read(dtype="float32")
                start = time.perf_counter()
                hypothesis = transcribe(path, audio)
                elapsed = time.perf_counter() - start
                if not isinstance(hypothesis, str):
                    raise TypeError("Вместо расшифровки модель вернула значение другого типа")
                result = {
                    "id": row["id"], "audio": row["audio"], "wav_sha256": digest,
                    "ref": row["text"], "hyp": hypothesis,
                    "duration_sec": len(audio) / 16000, "inference_sec": elapsed,
                    "provenance": {k: v for k, v in row.items() if k not in ("text", "audio", "id")},
                    **(score(row["text"], hypothesis) if row["text"] is not None
                       else {"unscored": "missing_reference"}),
                }
            except Exception as exc:
                append(output / "errors.jsonl", {
                    "time": utc(), "id": row["id"], "audio": row["audio"],
                    "type": type(exc).__name__, "error": str(exc), "trace": traceback.format_exc(),
                })
                consecutive_failures += 1
                if consecutive_failures >= 3 or isinstance(exc, torch.cuda.OutOfMemoryError):
                    break
            else:
                append(output / "predictions.jsonl", result)
                records.append(result)
                consecutive_failures = 0
            if i % 50 == 0:
                print(f"{i}/{len(rows)}", flush=True, file=sys.stderr)
    report = summary(records, len(rows), labeled)
    report.update(finished_utc=utc(), attempted=i, failed=i - len(records), skipped=len(rows) - i)
    write_json(output / "summary.json", report)
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report["complete"] else 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    fetch = commands.add_parser("fetch")
    fetch.add_argument("model", choices=MODELS)
    evaluate = commands.add_parser("run")
    evaluate.add_argument("model", choices=MODELS)
    evaluate.add_argument("--manifest", type=Path, required=True)
    evaluate.add_argument("--split", choices=("dev", "test"), required=True)
    evaluate.add_argument("--device", choices=("cpu", "cuda"), required=True)
    evaluate.add_argument("--model-path", type=Path,
                          help="локальный дообученный Qwen checkpoint; по умолчанию базовые веса")
    evaluate.add_argument("--limit", type=int)
    args = parser.parse_args()
    if args.action == "fetch":
        path, hashes = weights(args.model, download=True)
        print(path, json.dumps(hashes, indent=2))
        return 0
    if args.limit is not None and (args.split != "dev" or args.limit < 1):
        parser.error("--limit N допустим только для dev, N > 0")
    if args.model_path is not None and args.model != "qwen":
        parser.error("--model-path допустим только с qwen")
    os.environ["HF_HUB_OFFLINE"] = "1"
    output = ROOT / "runs" / f"{args.split}-{args.model}-{time.time_ns()}"
    output.mkdir(parents=True)
    print(output, file=sys.stderr, flush=True)
    try:
        return run(args, output)
    except Exception as exc:
        append(output / "errors.jsonl", {
            "time": utc(), "type": type(exc).__name__, "error": str(exc), "trace": traceback.format_exc(),
        })
        raise


if __name__ == "__main__":
    sys.exit(main())
