"""Вырезки лица/текста трудных кадров — для глаз и для будущей деки, `raw/crops/`.
Не метрика, а материал для колонки «что случилось с лицом и текстом» (PLAN §2.2)."""
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
SRC = HERE / "raw" / "source"
RES = HERE / "raw" / "results"
CROPS = HERE / "raw" / "crops"
CROPS.mkdir(parents=True, exist_ok=True)

# (tag, face_box, text_box) — вручную по просмотру исходников/региона
FACE_TEXT_BOXES = {
    "hard-01": {"face": (560, 60, 900, 360), "text": (560, 440, 900, 680)},
    "hard-02": {"face": (230, 60, 560, 380), "text": (690, 60, 1280, 540)},
    "hard-03": {"face": (470, 10, 920, 400), "text": (640, 650, 790, 768)},
    "hard-04": {"face": (390, 30, 700, 420), "text": (800, 50, 1250, 630)},
    "hard-05": {"face": (700, 40, 1000, 360), "text": (430, 420, 590, 610)},
}

FILES = {
    "source": {
        "hard-01": "hard-01.png",
        "hard-02": "hard-02.png",
        "hard-03": "hard-03.png",
        "hard-04": "hard-04.png",
        "hard-05": "hard-05.png",
    },
}
# Доступные реальные выходы A (кредиты шлюза кончились на hard-02+, см. README) — добавляем,
# что реально есть.
for name in ["a-gemini3pro-hard-01", "a-gemini31flash-hard-01"]:
    FILES.setdefault(name, {})

for tag, boxes in FACE_TEXT_BOXES.items():
    src_path = SRC / f"{tag}.png"
    if not src_path.exists():
        continue
    im = Image.open(src_path)
    for part, box in boxes.items():
        im.crop(box).save(CROPS / f"source-{tag}-{part}.png")

for result_name in ["a-gemini3pro-hard-01", "a-gemini31flash-hard-01"]:
    p = RES / f"{result_name}.png"
    if not p.exists():
        continue
    im = Image.open(p)
    boxes = FACE_TEXT_BOXES["hard-01"]
    for part, box in boxes.items():
        im.crop(box).save(CROPS / f"{result_name}-{part}.png")

print("crops written to", CROPS)
