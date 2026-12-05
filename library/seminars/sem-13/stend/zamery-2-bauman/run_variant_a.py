"""Вариант A (мини-прогон, сцена МГТУ) — инструкция «убери человека» на весь кадр,
рабочей тройкой §0.2 (3 модели × 1 изображение = 3 вызова). Промт = task.json
['bauman-01']['instruction'] без изменений. Та же методика, что
`zamery-2/run_variant_a.py` — код переиспользован буквально (images_api.edit +
metrics.compare + save_jpg), только с одной задачей вместо десяти."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import images_api as iapi
import metrics as M
from save_jpg import save_jpg
from load_source import load_source_png_bytes

HERE = Path(__file__).parent
OUT_DIR = HERE / "raw" / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

tasks = json.load(open(HERE / "task.json"))
tags = [k for k in tasks if not k.startswith("_")]

results = {}
for tag in tags:
    t = tasks[tag]
    src_bytes = load_source_png_bytes(tag)
    for short, model in MODELS.items():
        rtag = f"a-{short}-{tag}"
        print(f"=== {rtag} ===", flush=True)
        try:
            png, usage, meta = iapi.edit(model, t["instruction"], src_bytes, tag=f"edit-{rtag}")
        except Exception as exc:
            print(f"  FAILED: {exc}")
            results[rtag] = {"error": str(exc)}
            continue
        out_path = save_jpg(png, OUT_DIR / f"{rtag}.png")
        cmp = M.compare(src_bytes, png, region=t["region"])
        results[rtag] = {
            "variant": "A",
            "tag": tag,
            "kind": t["kind"],
            "model": model,
            "cost": usage.get("cost"),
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
            f"ssim={cmp.ssim_value:.4f} size_mismatch={cmp.size_mismatch} cost={usage.get('cost')}"
        )
        time.sleep(0.5)

with open(HERE / "raw" / "results_a.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print("Готово: raw/results_a.json")
