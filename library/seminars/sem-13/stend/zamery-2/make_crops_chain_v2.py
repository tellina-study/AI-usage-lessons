"""Вырезки лицо/текст для цепочки из пяти правок (issue #358, rework2) — hard-01, шаг 1
и шаг 5, кириллический исходник. Боксы — те же, что make_crops_v2.py для hard-01 (face/text
не меняется между шагами цепочки, цепочка — тот же кадр, что вариант A/B hard-01)."""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
RES = HERE / "raw" / "results-v2"
CROPS = HERE / "raw" / "crops-v2"
CROPS.mkdir(parents=True, exist_ok=True)

FACE_TEXT_BOXES = {"face": (540, 20, 900, 330), "text": (520, 450, 910, 680)}

written = []
for step in (1, 5):
    p = RES / f"chain-gemini31flash-hard-01-step{step}.jpg"
    if not p.exists():
        print(f"  пропуск step{step} — файла нет")
        continue
    im = Image.open(p).convert("RGB")
    for part, box in FACE_TEXT_BOXES.items():
        out = CROPS / f"chain-hard-01-step{step}-{part}.jpg"
        im.crop(box).save(out, "JPEG", quality=90)
        written.append(out)

print(f"Готово: {len(written)} вырезок записано в raw/crops-v2/.")
