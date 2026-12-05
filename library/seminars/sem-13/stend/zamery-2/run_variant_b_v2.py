"""Вариант B (issue #358, rework2) — маска+дорисовка склейкой, на кириллических исходниках
raw/source-v2/. Идентично run_variant_b.py по логике, только читает новые исходники и пишет
в raw/results-v2/ + raw/results_b_v2.json — старые raw/results/b-*.jpg и results_b.json
(транслит, первый прогон) не трогаются."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import images_api as iapi
import metrics as M
import n8n_ops as ops
from save_jpg import save_jpg
from PIL import Image
import io

HERE = Path(__file__).parent
SRC_DIR = HERE / "raw" / "source-v2"
OUT_DIR = HERE / "raw" / "results-v2"
OUT_DIR.mkdir(parents=True, exist_ok=True)

MODEL_SHORT = "gemini31flash"
MODEL = "google/gemini-3.1-flash-image"

tasks = json.load(open(HERE / "tasks.json"))
tags = [k for k in tasks if not k.startswith("_")]

results_path = HERE / "raw" / "results_b_v2.json"
results = json.load(open(results_path)) if results_path.exists() else {}

total_cost = 0.0
n_calls = 0
for tag in tags:
    t = tasks[tag]
    x, y, w, h = t["region"]
    rtag = f"b-{MODEL_SHORT}-{tag}"
    if rtag in results and "error" not in results[rtag]:
        print(f"=== {rtag} === (уже есть, пропуск)")
        continue
    print(f"=== {rtag} ===", flush=True)
    src_bytes = (SRC_DIR / f"{tag}.png").read_bytes()

    # 1. вырезать регион узлом n8n ($0)
    patch_bytes = ops.crop(src_bytes, x, y, w, h)
    patch_im = Image.open(io.BytesIO(patch_bytes))
    requested_size = (w, h)
    cropped_size = patch_im.size
    if cropped_size != requested_size:
        print(f"  ПРЕДУПРЕЖДЕНИЕ: узел crop вернул {cropped_size}, запрошено {requested_size}")

    # 2. дорисовать ТОЛЬКО патч тем же промтом, что вариант A — единственный платный шаг
    try:
        edited_patch_png, usage, meta = iapi.edit(MODEL, t["instruction"], patch_bytes, tag=f"edit-{rtag}")
    except Exception as exc:
        print(f"  FAILED: {exc}")
        results[rtag] = {"error": str(exc)}
        with open(results_path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        raise SystemExit(f"Остановлено на {rtag}: {exc}")

    # 3. проверка размера патча ДО composite
    edited_im = Image.open(io.BytesIO(edited_patch_png)).convert("RGB")
    patch_returned_size = edited_im.size
    patch_size_mismatch = patch_returned_size != cropped_size
    if patch_size_mismatch:
        print(f"  ПАТЧ ДРУГОГО РАЗМЕРА: вернула {patch_returned_size}, нужно {cropped_size} — resize LANCZOS")
        edited_im = edited_im.resize(cropped_size, Image.LANCZOS)
    buf = io.BytesIO()
    edited_im.save(buf, format="PNG")
    patch_for_composite = buf.getvalue()

    # 4. вклеить назад узлом n8n ($0)
    out_bytes = ops.composite(src_bytes, patch_for_composite, x, y)

    out_path = save_jpg(out_bytes, OUT_DIR / f"{rtag}.png")
    cmp = M.compare(src_bytes, out_bytes, region=t["region"])
    cost = usage.get("cost")
    total_cost += cost or 0.0
    n_calls += 1
    results[rtag] = {
        "variant": "B",
        "tag": tag,
        "kind": t["kind"],
        "model": MODEL,
        "cost": cost,
        "wall_s": meta["wall_s"],
        "region": [x, y, w, h],
        "patch_requested_size": list(requested_size),
        "patch_cropped_size": list(cropped_size),
        "patch_returned_size": list(patch_returned_size),
        "patch_size_mismatch": patch_size_mismatch,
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
        f"ssim={cmp.ssim_value:.4f} patch_size_mismatch={patch_size_mismatch} cost={cost}"
    )
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    time.sleep(0.5)

print(f"\nГотово: {n_calls} новых вызовов в этом запуске, суммарная цена ${total_cost:.4f}")
print("raw/results_b_v2.json обновлён.")
