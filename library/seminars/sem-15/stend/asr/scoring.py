"""One fixed Russian normalization and micro-averaged word error rate."""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path

from num2words import num2words

NORMALIZER = "ru-cardinal-v1"
INTEGER = re.compile(r"(?<!\w)[0-9]+(?!\w)")


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def normalize(text: str) -> str:
    def spell(match):
        value = match.group()
        if value.startswith("0") or len(value) > 12:
            return " ".join(num2words(int(d), lang="ru") for d in value)
        return num2words(int(value), lang="ru")

    text = INTEGER.sub(spell, unicodedata.normalize("NFKC", text).casefold())
    return " ".join(re.findall(r"[^\W_]+", text.replace("ё", "е")))


def edits(ref: list[str], hyp: list[str]) -> int:
    previous = list(range(len(hyp) + 1))
    for i, word in enumerate(ref, start=1):
        current = [i]
        for j, guess in enumerate(hyp, start=1):
            current.append(min(
                previous[j] + 1,
                current[j - 1] + 1,
                previous[j - 1] + (word != guess),
            ))
        previous = current
    return previous[-1]


def score(reference: str, hypothesis: str) -> dict:
    ref, hyp = normalize(reference), normalize(hypothesis)
    return {
        "ref_norm": ref,
        "hyp_norm": hyp,
        "ref_words": len(ref.split()),
        "errors": edits(ref.split(), hyp.split()),
    }


def summary(records: list[dict], expected: int, expected_labeled: int) -> dict:
    scored = [row for row in records if row["ref"] is not None]
    words = sum(row["ref_words"] for row in scored)
    errors = sum(row["errors"] for row in scored)
    complete = len(records) == expected and len(scored) == expected_labeled and words > 0
    return {
        "complete": complete,
        "expected": expected,
        "recognized": len(records),
        "inference_coverage": len(records) / expected,
        "expected_labeled": expected_labeled,
        "scored": len(scored),
        "unscored": len(records) - len(scored),
        "ref_words": words,
        "errors": errors,
        "wer_percent": 100 * errors / words if complete else None,
    }


def read_jsonl(path: Path):
    with path.open(encoding="utf-8") as lines:
        for index, line in enumerate(lines, start=1):
            if line.strip():
                try:
                    yield json.loads(line)
                except ValueError as exc:
                    raise ValueError(f"{path}, строка {index}: {exc}") from exc
