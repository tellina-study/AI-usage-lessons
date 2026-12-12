"""Грейдер для отдельного пересъёма out/b_piper_bez_plus/ — пишет в свой файл
out/grade_bez_plus.json, чтобы не писать в тот же out/grade.json, который ведёт
параллельный процесс координатора (избежать гонки записи)."""
import glob, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("HF_HOME", os.path.join(HERE, "cache", "hf"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(HERE, "cache", "xdg"))

import grade as g  # переиспользуем normalize_for_compare / fragment_present

KORPUS = os.path.join(HERE, "korpus.json")
NORM = os.path.join(HERE, "out", "norm.json")
OUT = os.path.join(HERE, "out", "grade_bez_plus.json")

def main():
    corpus = {e["номер"]: e for e in json.load(open(KORPUS, encoding="utf-8"))}
    from faster_whisper import WhisperModel
    model = WhisperModel("small", device="cpu", compute_type="int8")
    results = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else []
    done = {r["файл"] for r in results}
    files = sorted(glob.glob(os.path.join(HERE, "out", "b_piper_bez_plus", "*.wav")))
    for path in files:
        rel = os.path.relpath(path, HERE)
        if rel in done:
            continue
        n = int(os.path.basename(path).split("_")[0])
        entry = corpus[n]
        fragment = entry["целевой_фрагмент"]
        segments, info = model.transcribe(path, language="ru", beam_size=5)
        text = " ".join(seg.text.strip() for seg in segments)
        tn = g.normalize_for_compare(text)
        fn = g.normalize_for_compare(fragment)
        present = g.fragment_present(tn, fn)
        rec = {"файл": rel, "номер": n, "группа": entry["группа"], "вариант": "b_piper_bez_plus",
               "состояние": "b_norm_bez_plus", "целевой_фрагмент": fragment, "расшифровка": text,
               "совпадение_фрагмента": present, "флаг_на_проверку": present is False}
        results.append(rec)
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=1)
        print(f"{rel}: match={present}", file=sys.stderr)
    print(f"ИТОГО: {len(results)}", file=sys.stderr)

if __name__ == "__main__":
    main()
