#!/usr/bin/env python3
"""Materialize the pinned Golos Farfield HF subset as WAV + a JSONL manifest.

The source Parquet shards are intentionally kept in the locally ignored
``sem-15/data/golos-farfield-hf`` directory. This script preserves the audio
bytes exactly and does not normalize or edit transcripts.
"""

from __future__ import annotations

import hashlib
import json
import wave
from pathlib import Path

import pyarrow.parquet as pq


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "golos-farfield-hf"
OUTPUT = ROOT / "data" / "golos-farfield"
REVISION = "c93949f7140beef4adc404e7b54841e957f81c54"
SHARDS = {
    "train": [
        "train-00000-of-00003-066abd799f2fa68d.parquet",
        "train-00001-of-00003-5a54f288ebe5fa98.parquet",
        "train-00002-of-00003-d00e7bb216665874.parquet",
    ],
    "validation": ["validation-00000-of-00001-fd7b65d8512dcdb5.parquet"],
    "test": ["test-00000-of-00001-7fb58d4cda8ff9fe.parquet"],
}
EXPECTED = {"train": 9570, "validation": 933, "test": 1916}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    missing = [name for files in SHARDS.values() for name in files if not (SOURCE / name).is_file()]
    if missing:
        raise SystemExit("Missing Parquet shards: " + ", ".join(missing))

    OUTPUT.mkdir(parents=True, exist_ok=True)
    parquet_hashes = {
        name: sha256((SOURCE / name).read_bytes())
        for files in SHARDS.values()
        for name in files
    }
    row_counts: dict[str, int] = {}
    manifest_path = OUTPUT / "manifest.jsonl"
    with manifest_path.open("w", encoding="utf-8", newline="\n") as manifest:
        for split, files in SHARDS.items():
            split_count = 0
            for shard_name in files:
                parquet = pq.ParquetFile(SOURCE / shard_name)
                for batch in parquet.iter_batches(columns=["audio", "transcription"], batch_size=128):
                    for row in batch.to_pylist():
                        audio = row["audio"]["bytes"]
                        if not audio or not audio.startswith(b"RIFF"):
                            raise ValueError(f"Unexpected WAV bytes in {shard_name}, row {split_count}")
                        relative_audio = Path(split) / f"{split_count:06d}.wav"
                        audio_path = OUTPUT / relative_audio
                        if not audio_path.exists() or audio_path.stat().st_size != len(audio):
                            audio_path.parent.mkdir(parents=True, exist_ok=True)
                            temporary = audio_path.with_suffix(".wav.partial")
                            temporary.write_bytes(audio)
                            temporary.replace(audio_path)
                        with wave.open(str(audio_path), "rb") as wav:
                            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) != (16000, 1, 2):
                                raise ValueError(f"Unexpected WAV format: {audio_path}")
                        record = {
                            "id": f"{split}:{split_count:06d}",
                            "split": split,
                            "audio": str(Path("data") / "golos-farfield" / relative_audio),
                            "text": row["transcription"],
                            "source_dataset": "bond005/sberdevices_golos_100h_farfield",
                            "source_revision": REVISION,
                            "source_parquet": shard_name,
                            "audio_sha256": sha256(audio),
                        }
                        manifest.write(json.dumps(record, ensure_ascii=False) + "\n")
                        split_count += 1
            if split_count != EXPECTED[split]:
                raise ValueError(f"{split}: expected {EXPECTED[split]} rows, found {split_count}")
            row_counts[split] = split_count
            print(f"{split}: {split_count} WAV files", flush=True)

    provenance = {
        "dataset": "Golos Farfield, limited training subset",
        "source": "https://huggingface.co/datasets/bond005/sberdevices_golos_100h_farfield",
        "source_revision": REVISION,
        "upstream": "https://www.openslr.org/114/",
        "license": "Golos public license with attribution and conditions; see upstream license PDF",
        "speaker_identification": "Forbidden by dataset terms; do not use this dataset for speaker identification",
        "parquet_sha256": parquet_hashes,
        "counts": row_counts,
        "audio_format": "PCM WAV, mono, 16 kHz, 16-bit; bytes preserved from Parquet",
        "transcripts": "Original UTF-8 transcriptions; no normalization applied",
    }
    (OUTPUT / "provenance.json").write_text(
        json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"manifest: {manifest_path}", flush=True)
    print(f"provenance: {OUTPUT / 'provenance.json'}", flush=True)


if __name__ == "__main__":
    main()
