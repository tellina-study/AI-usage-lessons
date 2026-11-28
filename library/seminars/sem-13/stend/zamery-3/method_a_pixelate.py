"""Способ A (§3.2) — пикселизация известной сеткой (box-фильтр) + рядом gaussian blur
«для полноты картины» (blur не атакуется, только показывается).

Трудный случай (JPEG) сохраняется с НАМЕРЕННО перенесённым вперёд Exif+XMP исходника —
это не дефолт Pillow (Pillow без exif= ничего не пишет), а сознательная имитация
типового поведения редактора, который «не трогает» служебные записи при операции
редактирования (документированный случай Cat Schwartz 2003, kejs-3-obzor.md §3.1):
мы специально проверяем именно этот риск, а не результат случайной реализации.
"""
import os

from PIL import Image

from layout import BLOCK_SIZE, GAUSSIAN_RADIUS, MONO_FONT_PATH, HARD_NUMBER_FONT_SIZE, \
    HARD_NUMBER_POS, number_char_boxes, NUMBER
from pix_lib import pixelate_region, blur_region, snap_box
from PIL import ImageFont

RAW = os.path.join(os.path.dirname(__file__), "raw")


def bbox_for(pos, font_size, canvas_size):
    font = ImageFont.truetype(MONO_FONT_PATH, font_size)
    boxes = number_char_boxes(pos, font)
    x0 = min(b[0] for b in boxes)
    y0 = min(b[1] for b in boxes)
    x1 = max(b[2] for b in boxes)
    y1 = max(b[3] for b in boxes)
    return snap_box((x0, y0, x1, y1), BLOCK_SIZE, pad=6, canvas_size=canvas_size)


def process_easy():
    from layout import EASY_NUMBER_FONT_SIZE, EASY_NUMBER_POS
    im = Image.open(os.path.join(RAW, "easy_full.png")).convert("RGB")
    box = bbox_for(EASY_NUMBER_POS, EASY_NUMBER_FONT_SIZE, im.size)
    pix = pixelate_region(im, box, BLOCK_SIZE)
    pix.save(os.path.join(RAW, "easy_a_pixelated.png"))
    blur = blur_region(im, box, GAUSSIAN_RADIUS)
    blur.save(os.path.join(RAW, "easy_a_blurred.png"))
    print(f"easy: box для пикселизации {box} (BLOCK_SIZE={BLOCK_SIZE})")
    return box


def process_hard():
    im = Image.open(os.path.join(RAW, "hard_full.jpg")).convert("RGB")
    orig_exif = None
    with Image.open(os.path.join(RAW, "hard_full.jpg")) as src:
        orig_exif = src.info.get("exif")
    box = bbox_for(HARD_NUMBER_POS, HARD_NUMBER_FONT_SIZE, im.size)
    pix = pixelate_region(im, box, BLOCK_SIZE)
    blur = blur_region(im, box, GAUSSIAN_RADIUS)

    # читаем XMP APP1 исходника побайтово, чтобы перенести вперёд тем же способом,
    # что и generate_material.py вставлял его туда
    with open(os.path.join(RAW, "hard_full.jpg"), "rb") as f:
        src_bytes = f.read()
    xmp_marker = b"http://ns.adobe.com/xap/1.0/\x00"
    idx = src_bytes.find(xmp_marker)
    xmp_app1_segment = None
    if idx != -1:
        seg_start = idx - 4  # назад к FFE1 + 2-байтной длине
        seg_len = int.from_bytes(src_bytes[seg_start + 2:seg_start + 4], "big")
        xmp_app1_segment = src_bytes[seg_start:seg_start + 2 + seg_len]

    def save_with_carried_metadata(image, path):
        if orig_exif:
            image.save(path, "jpeg", quality=92, exif=orig_exif)
        else:
            image.save(path, "jpeg", quality=92)
        if xmp_app1_segment:
            with open(path, "rb") as f:
                data = f.read()
            data = data[:2] + xmp_app1_segment + data[2:]
            with open(path, "wb") as f:
                f.write(data)

    save_with_carried_metadata(pix, os.path.join(RAW, "hard_a_pixelated.jpg"))
    save_with_carried_metadata(blur, os.path.join(RAW, "hard_a_blurred.jpg"))
    print(f"hard: box для пикселизации {box} (BLOCK_SIZE={BLOCK_SIZE}); "
          f"exif перенесён={orig_exif is not None}, xmp перенесён={xmp_app1_segment is not None}")
    return box


if __name__ == "__main__":
    print(f"Номер (для справки, в отчёте не считается известным атакующему): {NUMBER}")
    easy_box = process_easy()
    hard_box = process_hard()
    import json
    with open(os.path.join(RAW, "a_boxes.json"), "w") as f:
        json.dump({"easy_box": easy_box, "hard_box": hard_box, "block_size": BLOCK_SIZE}, f)
