"""Пикселизация номера на bauman_full.png — ТЕМ ЖЕ алгоритмом, что основной замер
(`../pix_lib.py`, линейный box-фильтр, `Image.BOX` уменьшение + `Image.NEAREST`
растяжение, блок 8×8). Модуль импортируется напрямую из `..`, не переизобретён —
условие брифа «алгоритм обязан быть идентичен».

Запуск: python3 pixelate_bauman.py
  → bauman_pixelated.png            (весь документ, пикселизирован только номер)
  → bauman_pixelated_crop5x.png     (кроп пикселизированного участка ×5)
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(__file__)
PARENT = os.path.dirname(HERE)
sys.path.insert(0, PARENT)  # для pix_lib.py (тот же box-фильтр, что в основном замере)
sys.path.insert(0, HERE)    # layout_bauman.py лежит рядом с этим скриптом

from pix_lib import pixelate_region  # noqa: E402

from layout_bauman import BLOCK_SIZE, pixelation_box  # noqa: E402

CROP_SCALE = 5


def main():
    im = Image.open(os.path.join(HERE, "bauman_full.png")).convert("RGB")
    box = pixelation_box(im.size)
    print(f"bauman: box для пикселизации {box} (BLOCK_SIZE={BLOCK_SIZE})")

    pix = pixelate_region(im, box, BLOCK_SIZE)
    pix_path = os.path.join(HERE, "bauman_pixelated.png")
    pix.save(pix_path)
    print(f"bauman_pixelated.png сохранён: {pix_path}")

    x0, y0, x1, y1 = box
    crop = pix.crop((x0, y0, x1, y1))
    crop_big = crop.resize((crop.width * CROP_SCALE, crop.height * CROP_SCALE), Image.NEAREST)
    crop_path = os.path.join(HERE, f"bauman_pixelated_crop{CROP_SCALE}x.png")
    crop_big.save(crop_path)
    print(f"bauman_pixelated_crop{CROP_SCALE}x.png сохранён: {crop_path}, "
          f"размер {crop_big.size} (кроп исходного участка {crop.size}, увеличен ×{CROP_SCALE})")


if __name__ == "__main__":
    main()
