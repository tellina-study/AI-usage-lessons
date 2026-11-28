"""Хвост варианта A (issue #358, пополнение баланса OpenRouter) — 13 вызовов, оставшихся
после блокера 402 (README «ЗАМЕР ОСТАНОВЛЕН БЛОКЕРОМ»): hard-02..05 × 3 модели (12) +
hard-01 × gpt-5.4-image-2 (1, единственный недостающий из hard-01).

Переиспользует `images_api.edit`/`metrics.compare`/`save_jpg` без изменений — не
переписывает `run_variant_a.py`. Единственное отличие от `run_variant_a.py`: источник
байт оригинала — `load_source.load_source_png_bytes()` (raw/json/source-<tag>.json), а не
`raw/source/<tag>.png` (которого на диске нет, см. docstring `load_source.py`), чтобы
попадание в метрику было байт-в-байт тем же оригиналом, что для уже готовых 17 вызовов."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import images_api as iapi
import metrics as M
from load_source import load_source_png_bytes
from save_jpg import save_jpg

HERE = Path(__file__).parent
OUT_DIR = HERE / "raw" / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

tasks = json.load(open(HERE / "tasks.json"))

TAIL = [
    ("hard-02", "gemini3pro"), ("hard-02", "gemini31flash"), ("hard-02", "gpt54img2"),
    ("hard-03", "gemini3pro"), ("hard-03", "gemini31flash"), ("hard-03", "gpt54img2"),
    ("hard-04", "gemini3pro"), ("hard-04", "gemini31flash"), ("hard-04", "gpt54img2"),
    ("hard-05", "gemini3pro"), ("hard-05", "gemini31flash"), ("hard-05", "gpt54img2"),
    ("hard-01", "gpt54img2"),
]

results_path = HERE / "raw" / "results_a.json"
results = json.load(open(results_path)) if results_path.exists() else {}

total_cost = 0.0
n_calls = 0
for tag, short in TAIL:
    t = tasks[tag]
    model = MODELS[short]
    rtag = f"a-{short}-{tag}"
    src_bytes = load_source_png_bytes(tag)
    print(f"=== {rtag} ===", flush=True)
    try:
        png, usage, meta = iapi.edit(model, t["instruction"], src_bytes, tag=f"edit-{rtag}")
    except Exception as exc:
        print(f"  FAILED: {exc}")
        results[rtag] = {"error": str(exc)}
        with open(results_path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        raise SystemExit(f"Остановлено на {rtag}: {exc}")
    out_path = save_jpg(png, OUT_DIR / f"{rtag}.png")
    cmp = M.compare(src_bytes, png, region=t["region"])
    cost = usage.get("cost")
    total_cost += cost or 0.0
    n_calls += 1
    results[rtag] = {
        "variant": "A",
        "tag": tag,
        "kind": t["kind"],
        "model": model,
        "cost": cost,
        "wall_s": meta["wall_s"],
        "size_mismatch": cmp.size_mismatch,
        "original_size": cmp.original_size,
        "other_size": cmp.other_size,
        "resized": cmp.resized,
        "frac_changed_total": cmp.frac_changed_total,
        "frac_changed_outside": cmp.frac_changed_outside,
        "frac_changed_inside": cmp.frac_changed_inside,
        "ssim": cmp.ssim_value,
        "file": str(out_path.relative_to(HERE)),
    }
    print(
        f"  outside={cmp.frac_changed_outside:.4f} inside={cmp.frac_changed_inside:.4f} "
        f"ssim={cmp.ssim_value:.4f} size_mismatch={cmp.size_mismatch} cost={cost}"
    )
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    time.sleep(0.5)

print(f"\nГотово: {n_calls} вызовов, суммарная цена ${total_cost:.4f}")
print("raw/results_a.json обновлён (30/30, если все вызовы прошли).")
