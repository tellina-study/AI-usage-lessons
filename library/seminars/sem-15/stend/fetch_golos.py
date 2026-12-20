#!/usr/bin/env python3
"""Download the pinned Farfield train/dev/test Parquet subset into local data/."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "data" / "golos-farfield-hf"
BASE = (
    "https://huggingface.co/datasets/bond005/sberdevices_golos_100h_farfield"
    "/resolve/c93949f7140beef4adc404e7b54841e957f81c54/data/"
)
FILES = {
    "train-00000-of-00003-066abd799f2fa68d.parquet": (
        286_497_814,
        "d1bcd8dbcaf74eb62300d9e007e5fd4de50290c8b8089bdda9147def46428a6d",
    ),
    "train-00001-of-00003-5a54f288ebe5fa98.parquet": (
        287_913_935,
        "8f1d6e4d5ba06ab92787b509fb267fad221a4eba9e52bdc6d4b8d11f224d2ced",
    ),
    "train-00002-of-00003-d00e7bb216665874.parquet": (
        287_323_350,
        "2af697f1d552c27faff9f18a803b7b047bc9826162549b803f6d3426d71577f6",
    ),
    "validation-00000-of-00001-fd7b65d8512dcdb5.parquet": (
        85_607_466,
        "2afc5eca8dbbc7525e99605978eb9a71f66b39e89d92a50747a023cf1f33f4e6",
    ),
    "test-00000-of-00001-7fb58d4cda8ff9fe.parquet": (
        129_509_490,
        "b6708fc8ae88ee4be2ac06e48af44b1d3e5ebd1d4c7128f7abcf363f97a4b8eb",
    ),
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def valid(path: Path, size: int, digest: str) -> bool:
    return path.is_file() and path.stat().st_size == size and sha256(path) == digest


def main() -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    for name, (size, digest) in FILES.items():
        target = DEST / name
        if valid(target, size, digest):
            print(f"verified: {name}", flush=True)
            continue
        partial = target.with_suffix(target.suffix + ".partial")
        result = subprocess.run(
            [
                "curl", "--silent", "--show-error", "--fail", "--location",
                "--retry", "5", "--retry-delay", "3", "--continue-at", "-",
                "--output", str(partial), BASE + name,
            ],
            check=False,
        )
        if result.returncode:
            raise SystemExit(f"Download failed for {name}; rerun to resume partial file")
        if not valid(partial, size, digest):
            raise SystemExit(f"Size or SHA-256 mismatch for {name}; keeping partial for inspection")
        partial.replace(target)
        print(f"downloaded and verified: {name}", flush=True)


if __name__ == "__main__":
    main()
