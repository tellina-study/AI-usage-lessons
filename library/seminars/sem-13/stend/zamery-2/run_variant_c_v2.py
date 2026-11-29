"""Вариант C (issue #358, rework2) — операция без модели, на кириллических исходниках
raw/source-v2/. Идентично run_variant_c.py по логике (crop узлом → детерминированный
HSV-пересчёт/заливка Pillow → composite узлом), только читает НОВЫЕ исходники и пишет
результаты в raw/results-v2/ + raw/results_c_v2.json — старые raw/results/c-operation-*
и raw/results_c.json НЕ трогаются (граница кейса, старый прогон остаётся историей)."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import local_ops as lops
import metrics as M
import n8n_ops as ops
from save_jpg import save_jpg

HERE = Path(__file__).parent
SRC_DIR = HERE / "raw" / "source-v2"
OUT_DIR = HERE / "raw" / "results-v2"
OUT_DIR.mkdir(parents=True, exist_ok=True)

tasks = json.load(open(HERE / "tasks.json"))
tags = [k for k in tasks if not k.startswith("_")]

results = {}
for tag in tags:
    t = tasks[tag]
    rtag = f"c-operation-{tag}"
    print(f"=== {rtag} ===", flush=True)
    src_bytes = (SRC_DIR / f"{tag}.png").read_bytes()
    x, y, w, h = t["region"]

    t0 = time.time()
    patch = ops.crop(src_bytes, x, y, w, h)
    if t.get("c_mode") == "fill_sampled":
        new_patch = lops.fill_sampled(patch)
    else:
        new_patch = lops.recolor_hue(
            patch,
            target_hue_deg=t.get("target_hue"),
            target_gray=t.get("target_gray", False),
            value_scale=t.get("target_value_scale", 1.0),
        )
    out_bytes = ops.composite(src_bytes, new_patch, x, y)
    wall_s = round(time.time() - t0, 3)

    out_path = save_jpg(out_bytes, OUT_DIR / f"{rtag}.png")

    cmp = M.compare(src_bytes, out_bytes, region=t["region"])
    results[rtag] = {
        "variant": "C",
        "tag": tag,
        "kind": t["kind"],
        "model": None,
        "tool": "n8n Edit Image (crop+composite) + local HSV/fill (Pillow/numpy)",
        "cost": 0.0,
        "wall_s": wall_s,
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
        f"  outside={cmp.frac_changed_outside:.6f} inside={cmp.frac_changed_inside:.4f} "
        f"ssim={cmp.ssim_value:.4f} wall={wall_s}s"
    )

with open(HERE / "raw" / "results_c_v2.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print("Готово: raw/results_c_v2.json")
