"""Способ C (§3.2) — сплошная заливка через весь номер + пересохранение + явная
попытка снять служебные записи.

«Пересобрать файл без Exif/XMP» реализовано буквально по формулировке брифа:
НЕ Image.open(...).save(...) / НЕ copy() исходного объекта (это могло бы утащить
info-словарь), а Image.new(...) — новый объект Image, в который копируются только
ПИКСЕЛИ (im.paste), затем рисуется чёрная плашка, и сохраняется БЕЗ exif-параметра
и без ручной вставки XMP-сегмента (в отличие от method_a_pixelate.py, который
нарочно переносит exif+xmp вперёд как имитацию наивного редактора)."""
import os

from PIL import Image, ImageDraw

from layout import HARD_NUMBER_FONT_SIZE, HARD_NUMBER_POS, MONO_FONT_PATH
from pix_lib import snap_box
from PIL import ImageFont

RAW = os.path.join(os.path.dirname(__file__), "raw")


def fill_and_strip(src_path, pos, font_size, out_path, pad=10):
    font = ImageFont.truetype(MONO_FONT_PATH, font_size)
    from layout import number_char_boxes
    boxes = number_char_boxes(pos, font)
    x0 = min(b[0] for b in boxes) - pad
    y0 = min(b[1] for b in boxes) - pad
    x1 = max(b[2] for b in boxes) + pad
    y1 = max(b[3] for b in boxes) + pad

    with Image.open(src_path) as src:
        src = src.convert("RGB")
        fresh = Image.new("RGB", src.size)  # НОВЫЙ объект, без .info исходника
        fresh.paste(src, (0, 0))

    d = ImageDraw.Draw(fresh)
    d.rectangle((x0, y0, x1, y1), fill=(0, 0, 0))

    ext = os.path.splitext(out_path)[1].lstrip(".").lower()
    fmt = "jpeg" if ext in ("jpg", "jpeg") else "png"
    fresh.save(out_path, fmt)  # БЕЗ exif=...  и без постобработки XMP
    print(f"{src_path} -> {out_path}: залито ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f}), "
          f"сохранено как {fmt} без переноса exif/xmp")
    return out_path, (x0, y0, x1, y1)


if __name__ == "__main__":
    fill_and_strip(os.path.join(RAW, "easy_full.png"), (160, 320), 72,
                    os.path.join(RAW, "easy_c_filled.png"))
    fill_and_strip(os.path.join(RAW, "hard_full.jpg"), HARD_NUMBER_POS,
                    HARD_NUMBER_FONT_SIZE, os.path.join(RAW, "hard_c_filled.jpg"))
