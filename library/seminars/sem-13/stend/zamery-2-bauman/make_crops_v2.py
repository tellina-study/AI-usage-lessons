"""Вырезки вывески «ГЛАВНЫЙ УЧЕБНЫЙ КОРПУС» — до/после, все три модели (issue #358, rework2).
Аналог make_crops.py, но на кириллическом исходнике raw/source-v2/; пишет в raw/crops-v2/,
старые raw/crops/*-sign.jpg (транслит) не трогаются."""
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
RES = HERE / "raw" / "results-v2"
CROPS = HERE / "raw" / "crops-v2"
CROPS.mkdir(parents=True, exist_ok=True)

task = json.load(open(HERE / "task.json"))["bauman-01"]
SIGN_BOX = tuple(task["sign_box"])
ORIG_SIZE = (1408, 768)

MODELS = ["gemini3pro", "gemini31flash", "gpt54img2"]

src_path = HERE / "raw" / "source-v2" / "bauman-01.png"
im = Image.open(src_path)
im.crop(SIGN_BOX).convert("RGB").save(CROPS / "source-bauman-01-sign.jpg", quality=92)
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
    im.crop(box).convert("RGB").save(CROPS / f"a-{short}-bauman-01-sign.jpg", quality=92)

print("crops written to", CROPS)
