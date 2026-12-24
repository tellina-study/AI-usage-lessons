"""Compare the two supported editing runs on matched validation utterances."""
import argparse
import json
from collections import Counter
from pathlib import Path

from scoring import edits, sha256


def load(path):
    rows = {}
    with path.open(encoding="utf-8") as source:
        for line in source:
            row = json.loads(line)
            if row["id"] in rows:
                raise ValueError(f"Duplicate ID in {path}: {row['id']}")
            rows[row["id"]] = row
    return rows


def can_improve(primary, support):
    """Use the reference only after inference to bound the gain from one substitution."""
    if not primary["errors"]:
        return False
    reference = primary["ref_norm"].split()
    words = primary["hyp_norm"].split()
    # A word absent from the reference cannot turn a mismatch into a match.
    candidates = set(support["hyp_norm"].split()).intersection(reference)
    for position in range(len(words)):
        for word in candidates:
            changed = words[:position] + [word] + words[position + 1:]
            if edits(reference, changed) < primary["errors"]:
                return True
    return False


def compare(path):
    meta = json.loads(path.with_suffix(".metadata.json").read_text())
    primary_path = Path(meta["input"])
    support_path = Path(meta["support"])
    if sha256(primary_path) != meta["input_sha256"] or sha256(support_path) != meta["support_sha256"]:
        raise ValueError("Inputs do not match the recorded run")
    primary, support, output = map(load, (primary_path, support_path, path))
    if primary.keys() != support.keys() or primary.keys() != output.keys() or len(output) != 933:
        raise ValueError("Expected the same 933 validation IDs")
    opportunities = 0
    changes = Counter()
    against_support = Counter()
    for key, base in primary.items():
        other, edited = support[key], output[key]
        if any(row["wav_sha256"] != base["wav_sha256"] or row["ref_norm"] != base["ref_norm"]
               for row in (other, edited)):
            raise ValueError(f"Different audio or reference for {key}")
        possible = can_improve(base, other)
        opportunities += possible
        gain = base["errors"] - edited["post_errors"]
        if edited["post_edit_accepted"]:
            changes[gain] += 1
        if gain > 0 and not possible:
            raise ValueError(f"Unexpected improvement for {key}")
        delta = other["errors"] - edited["post_errors"]
        against_support[(delta > 0) - (delta < 0)] += 1
    errors = sum(row["post_errors"] for row in output.values())
    words = sum(row["ref_words"] for row in primary.values())
    seconds = sum(row["inference_sec"] for rows in (primary, support) for row in rows.values())
    return meta, {
        "possible_improvements": opportunities,
        "accepted": sum(changes.values()),
        "improved": changes[1],
        "unchanged_score": changes[0],
        "worse": changes[-1],
        "errors": errors,
        "wer_percent": round(100 * errors / words, 2),
        "exact": sum(row["post_errors"] == 0 for row in output.values()),
        "seconds_all_calls": round(seconds + meta["generation_seconds"], 1),
        "better_than_support": against_support[1],
        "equal_to_support": against_support[0],
        "worse_than_support": against_support[-1],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", type=Path, nargs="+")
    args = parser.parse_args()
    settings = None
    for path in args.runs:
        meta, result = compare(path)
        current = [meta[key] for key in ("input_sha256", "system_prompt", "model_files_sha256", "generation")]
        if settings is not None and current != settings:
            raise ValueError("Runs must use identical primary text, editor, prompt and generation settings")
        settings = current
        print(json.dumps({path.name: result}, indent=2))


if __name__ == "__main__":
    main()
