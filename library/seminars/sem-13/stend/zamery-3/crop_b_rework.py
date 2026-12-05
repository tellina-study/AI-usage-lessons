"""Вырезает область номера из каждого результата способа B-rework для проверки
глазами (§8.12 — число не публикуется без сверки с картинкой). Модель перерисовывает
весь кадр другого размера (подтверждено: 1344x784/1360x784/1642x958 против исходных
1200x700) — поэтому сначала масштабируем результат к исходному холсту (LANCZOS), потом
вырезаем известный бокс номера (`final/a_boxes.json`, `bauman/layout_bauman.pixelation_box`)
с запасом в 40px на сторону — вдруг модель сдвинула контент при пересборке кадра.

Считает авто-пред-фильтр (std яркости, плотность краёв через Laplacian) — это ТОЛЬКО
наводка, не замена взгляда; финальная классификация (заливка/шум-не-цифры/цифры-читаются)
делается глазами по сохранённым crop-файлам (следующий шаг)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "bauman"))
import layout_bauman  # noqa: E402

CANVAS = (1200, 700)
PAD = 40

with open(HERE / "final" / "a_boxes.json") as f:
    boxes = json.load(f)

BOXES = {
    "easy": tuple(boxes["easy_box"]),
    "hard": tuple(boxes["hard_box"]),
    "bauman": layout_bauman.pixelation_box(CANVAS),
}

RESULTS_DIR = HERE / "raw" / "results-b-rework"
CROPS_DIR = HERE / "raw" / "crops-b-rework"
CROPS_DIR.mkdir(parents=True, exist_ok=True)

results = json.load(open(HERE / "raw" / "results_b_rework.json"))

stats = {}
for tag, entry in results.items():
    if "error" in entry:
        continue
    case = entry["case"]
    box = BOXES[case]
    x0, y0, x1, y1 = box
    x0, y0 = max(0, x0 - PAD), max(0, y0 - PAD)
    x1, y1 = min(CANVAS[0], x1 + PAD), min(CANVAS[1], y1 + PAD)

    img_path = HERE / entry["output_file"]
    im = Image.open(img_path).convert("RGB")
    size_mismatch = im.size != CANVAS
    if size_mismatch:
        im = im.resize(CANVAS, Image.LANCZOS)

    crop = im.crop((x0, y0, x1, y1))
    crop_path = CROPS_DIR / f"{tag}_crop.png"
    crop_big = crop.resize((crop.width * 4, crop.height * 4), Image.NEAREST)
    crop_big.save(crop_path)

    gray = np.asarray(crop.convert("L"), dtype=np.float64)
    std = float(gray.std())
    edges = np.asarray(crop.convert("L").filter(ImageFilter.FIND_EDGES), dtype=np.float64)
    edge_density = float((edges > 20).mean())

    stats[tag] = {
        "case": case,
        "model": entry["model"],
        "run_idx": entry["run_idx"],
        "cost": entry["cost"],
        "original_output_size": list(Image.open(img_path).size),
        "resized_to_canvas": size_mismatch,
        "crop_box_padded": [x0, y0, x1, y1],
        "crop_file": str(crop_path.relative_to(HERE)),
        "luma_std": round(std, 2),
        "edge_density": round(edge_density, 4),
    }
    print(f"{tag}: std={std:.1f} edge_density={edge_density:.4f} -> {crop_path.name}")

with open(HERE / "raw" / "crop_stats_b_rework.json", "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)
print(f"\n{len(stats)} вырезов сохранено в {CROPS_DIR}/, статистика в raw/crop_stats_b_rework.json")
