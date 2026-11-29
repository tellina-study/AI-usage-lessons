"""Вырезки лицо/текст (issue #358, rework2) — для source-v2 + результатов варианта A на
кириллических исходниках. Боксы РАЗМЕЧЕНЫ ЗАНОВО по новым изображениям (композиции
перегенерированы, старые FACE_TEXT_BOXES из make_crops.py/make_crops_tail.py больше не
совпадают — см. tasks.json._rework2_note на hard-01/02/04/05). Пишет в raw/crops-v2/,
старые raw/crops/*.jpg (транслит) не трогаются.

hard-05: в новой генерации модель дорисовала ВТОРУЮ, частично отрезанную голову справа от
основного лица (артефакт генерации) — face-бокс здесь нацелен на РЕАЛЬНОЕ лицо (то, что
прикреплено к плечам/шарфу), не на плавающий дубликат."""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))

HERE = Path(__file__).parent
SRC = HERE / "raw" / "source-v2"
RES = HERE / "raw" / "results-v2"
CROPS = HERE / "raw" / "crops-v2"
CROPS.mkdir(parents=True, exist_ok=True)

REF_SIZE = (1408, 768)

FACE_TEXT_BOXES = {
    "hard-01": {"face": (540, 20, 900, 330), "text": (520, 450, 910, 680)},
    "hard-02": {"face": (350, 70, 600, 310), "text": (670, 50, 1280, 580)},
    "hard-03": {"face": (590, 0, 1020, 410), "text": (640, 650, 930, 768)},
    "hard-04": {"face": (420, 10, 760, 430), "text": (850, 60, 1290, 650)},
    "hard-05": {"face": (440, 30, 740, 360), "text": (780, 450, 1000, 575)},
}

MODEL_SHORTS = ["gemini3pro", "gemini31flash", "gpt54img2"]


def scaled_box(box, actual_size):
    sx = actual_size[0] / REF_SIZE[0]
    sy = actual_size[1] / REF_SIZE[1]
    x0, y0, x1, y1 = box
    return (round(x0 * sx), round(y0 * sy), round(x1 * sx), round(y1 * sy))


written = []

# Исходники
for tag, boxes in FACE_TEXT_BOXES.items():
    im = Image.open(SRC / f"{tag}.png").convert("RGB")
    for part, box in boxes.items():
        out = CROPS / f"source-{tag}-{part}.jpg"
        im.crop(box).save(out, "JPEG", quality=92)
        written.append(out)

# Вариант A — все 5 трудных × все 3 модели
for tag, boxes in FACE_TEXT_BOXES.items():
    for short in MODEL_SHORTS:
        p = RES / f"a-{short}-{tag}.jpg"
        if not p.exists():
            print(f"  пропуск a-{short}-{tag} — файла нет")
            continue
        im = Image.open(p).convert("RGB")
        for part, box in boxes.items():
            b = scaled_box(box, im.size) if im.size != REF_SIZE else box
            out = CROPS / f"a-{short}-{tag}-{part}.jpg"
            im.crop(b).save(out, "JPEG", quality=90)
            written.append(out)

print(f"Готово: {len(written)} вырезок записано в raw/crops-v2/.")
