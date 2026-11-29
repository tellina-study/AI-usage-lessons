"""Вариант A (issue #358, rework2) — инструкция модели на весь кадр, рабочая тройка §0.2
(3 модели × 10 кириллических изображений = 30 вызовов), на НОВЫХ исходниках raw/source-v2/.

Идентично run_variant_a.py + run_variant_a_tail.py по логике (images_api.edit + metrics.compare
+ save_jpg), только: (1) читает raw/source-v2/<tag>.png вместо старого raw/source/ (которого
для v2 не существует), (2) пишет в raw/results-v2/ + raw/results_a_v2.json — старые
raw/results/a-*.jpg и raw/results_a.json (транслит, первый прогон) НЕ трогаются.

Пишет результат построчно (после каждого вызова) — если прилетит 402 Insufficient credits
где-то в середине, прогресс до этой строки не теряется."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import images_api as iapi
import metrics as M
from save_jpg import save_jpg

HERE = Path(__file__).parent
SRC_DIR = HERE / "raw" / "source-v2"
OUT_DIR = HERE / "raw" / "results-v2"
OUT_DIR.mkdir(parents=True, exist_ok=True)

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

tasks = json.load(open(HERE / "tasks.json"))
tags = [k for k in tasks if not k.startswith("_")]

results_path = HERE / "raw" / "results_a_v2.json"
results = json.load(open(results_path)) if results_path.exists() else {}

total_cost = 0.0
n_calls = 0
for tag in tags:
    t = tasks[tag]
    src_bytes = (SRC_DIR / f"{tag}.png").read_bytes()
    for short, model in MODELS.items():
        rtag = f"a-{short}-{tag}"
        if rtag in results and "error" not in results[rtag]:
            print(f"=== {rtag} === (уже есть, пропуск)")
            continue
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

print(f"\nГотово: {n_calls} новых вызовов в этом запуске, суммарная цена ${total_cost:.4f}")
print("raw/results_a_v2.json обновлён.")
