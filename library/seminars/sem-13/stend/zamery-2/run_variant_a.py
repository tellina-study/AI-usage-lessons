"""Вариант A — инструкция модели на весь кадр, рабочая тройка §0.2 (все 3 модели ×
10 изображений = 30 вызовов). Промт = tasks.json[tag]['instruction'] без изменений
(тот же промт, что получает «вырезанный кусок» в варианте B — ось сравнения честная:
один и тот же текст, разная подача кадра)."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import images_api as iapi
import metrics as M
from save_jpg import save_jpg

HERE = Path(__file__).parent
SRC_DIR = HERE / "raw" / "source"
OUT_DIR = HERE / "raw" / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

tasks = json.load(open(HERE / "tasks.json"))
tags = [k for k in tasks if not k.startswith("_")]

results = {}
for tag in tags:
    t = tasks[tag]
    src_bytes = (SRC_DIR / f"{tag}.png").read_bytes()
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
