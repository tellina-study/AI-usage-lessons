"""Вырезки лица/текста для варианта B (маска-склейка) — те же боксы, что
`make_crops.py`/`make_crops_tail.py` (все 5 результатов варианта B — родное 1408×768,
масштабирование не нужно, в отличие от gpt-5.4-image-2 в хвосте A)."""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
RES = HERE / "raw" / "results"
CROPS = HERE / "raw" / "crops"
CROPS.mkdir(parents=True, exist_ok=True)

FACE_TEXT_BOXES = {
    "hard-01": {"face": (560, 60, 900, 360), "text": (560, 440, 900, 680)},
    "hard-02": {"face": (230, 60, 560, 380), "text": (690, 60, 1280, 540)},
    "hard-03": {"face": (470, 10, 920, 400), "text": (640, 650, 790, 768)},
    "hard-04": {"face": (390, 30, 700, 420), "text": (800, 50, 1250, 630)},
    "hard-05": {"face": (700, 40, 1000, 360), "text": (430, 420, 590, 610)},
}

written = []
for tag, boxes in FACE_TEXT_BOXES.items():
    result_name = f"b-gemini31flash-{tag}"
    p = RES / f"{result_name}.jpg"
    if not p.exists():
        continue
    im = Image.open(p)
    for part, box in boxes.items():
        out = CROPS / f"{result_name}-{part}.jpg"
        im.crop(box).convert("RGB").save(out, "JPEG", quality=90)
        written.append(out)

print(f"Готово: {len(written)} вырезок записано в raw/crops/.")
