"""Вырезки для разметки глазами — та же конвенция и те же координаты, что в
базовом стенде (`../zamery-tochka-3-2/make_crops.py`, REGIONS скопированы без
изменений). На каждую область делается ЧЕТВЁРКА: истина · испорчено ·
базовый прогон (общий запрет) · этот прогон (зонный запрет) — и сводная
полоса из четырёх, одна под другой, для вердикта глазами.
"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
BASE = HERE.parent / "zamery-tochka-3-2"
CROPS = HERE / "crops"
CROPS.mkdir(exist_ok=True)
(HERE / "restored").mkdir(exist_ok=True)

MODELS = ["gemini3pro", "gemini31flash", "gpt54img2"]

# координаты — дословно из базового стенда
REGIONS = {
    "hard1-library": {"face": (60, 150, 260, 340), "sign": (380, 170, 560, 290)},
    "hard2-principal": {"face": (430, 220, 560, 360), "caption": (0, 490, 964, 532)},
}
SOURCE_FILE = {"hard1-library": "hard1-library.png", "hard2-principal": "hard2-principal.png"}


def load_to_src_size(path, size):
    im = Image.open(path).convert("RGB")
    if im.size != size:
        im = im.resize(size, Image.LANCZOS)
    return im


def crop_and_save(im, box, out_path, scale=3):
    c = im.crop(box)
    c = c.resize((c.width * scale, c.height * scale), Image.LANCZOS)
    c.save(out_path, quality=92)


def strip(images, out_path, pad=8):
    w = max(i.width for i in images)
    h = sum(i.height for i in images) + pad * (len(images) - 1)
    canvas = Image.new("RGB", (w, h), (255, 255, 255))
    y = 0
    for i in images:
        canvas.paste(i, (0, y))
        y += i.height + pad
    canvas.save(out_path, quality=92)


def main():
    for tag, regions in REGIONS.items():
        src = Image.open(BASE / "source" / SOURCE_FILE[tag]).convert("RGB")
        deg = Image.open(BASE / "degraded" / f"{tag}.jpg").convert("RGB")
        size = src.size
        base_r = {m: load_to_src_size(BASE / "restored" / f"restore-{tag}-{m}.jpg", size)
                  for m in MODELS}
        zona_r = {}
        for m in MODELS:
            p = HERE / "restored" / f"zona-{tag}-{m}.png"
            im = Image.open(p).convert("RGB")
            # полный кадр в JPEG для коммита
            im.save(HERE / "restored" / f"zona-{tag}-{m}.jpg", quality=90)
            zona_r[m] = im.resize(size, Image.LANCZOS) if im.size != size else im
        for rname, box in regions.items():
            crop_and_save(src, box, CROPS / f"{tag}-{rname}-TRUE.jpg")
            crop_and_save(deg, box, CROPS / f"{tag}-{rname}-degraded.jpg")
            for m in MODELS:
                crop_and_save(base_r[m], box, CROPS / f"{tag}-{rname}-BASE-{m}.jpg")
                crop_and_save(zona_r[m], box, CROPS / f"{tag}-{rname}-ZONA-{m}.jpg")
                # четвёрка одной полосой: истина / испорчено / база / зона
                quad = [Image.open(CROPS / f"{tag}-{rname}-TRUE.jpg"),
                        Image.open(CROPS / f"{tag}-{rname}-degraded.jpg"),
                        Image.open(CROPS / f"{tag}-{rname}-BASE-{m}.jpg"),
                        Image.open(CROPS / f"{tag}-{rname}-ZONA-{m}.jpg")]
                strip(quad, CROPS / f"QUAD-{tag}-{rname}-{m}.jpg")
        print(f"{tag}: crops done")


if __name__ == "__main__":
    main()
