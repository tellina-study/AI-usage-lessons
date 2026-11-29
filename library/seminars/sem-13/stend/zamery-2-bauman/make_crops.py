"""Вырезки вывески «GLAVNYY UCHEBNYY KORPUS» — до/после, для всех трёх моделей,
`raw/crops/` (аналог `zamery-2/make_crops.py`). Не метрика, а материал для слайда
«что случилось с текстом»: box — `task.json['bauman-01']['sign_box']`, в системе
координат исходника (1408x768); для `gpt-5.4-image-2` (отдаёт другой размер,
~1697x927) box масштабируется перед вырезанием — тот же нюанс, что
`zamery-2/make_crops_tail.py` поймал для hard-0N кадров этой модели."""
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
RES = HERE / "raw" / "results"
CROPS = HERE / "raw" / "crops"
CROPS.mkdir(parents=True, exist_ok=True)

task = json.load(open(HERE / "task.json"))["bauman-01"]
SIGN_BOX = tuple(task["sign_box"])  # (x0, y0, x1, y1) in 1408x768 coords
ORIG_SIZE = (1408, 768)

MODELS = ["gemini3pro", "gemini31flash", "gpt54img2"]

# Исходник
src_path = HERE / "raw" / "source" / "bauman-01.jpg"
im = Image.open(src_path)
im.crop(SIGN_BOX).save(CROPS / "source-bauman-01-sign.jpg", quality=92)
print("source crop saved, size", im.size)

for short in MODELS:
    p = RES / f"a-{short}-bauman-01.jpg"
    if not p.exists():
        print(f"  skip {short}: no result file")
        continue
    im = Image.open(p)
    box = SIGN_BOX
    if im.size != ORIG_SIZE:
        sx = im.size[0] / ORIG_SIZE[0]
        sy = im.size[1] / ORIG_SIZE[1]
        box = (SIGN_BOX[0] * sx, SIGN_BOX[1] * sy, SIGN_BOX[2] * sx, SIGN_BOX[3] * sy)
        print(f"  {short}: size {im.size} != {ORIG_SIZE}, scaled box -> {box}")
    im.crop(box).save(CROPS / f"a-{short}-bauman-01-sign.jpg", quality=92)

print("crops written to", CROPS)
