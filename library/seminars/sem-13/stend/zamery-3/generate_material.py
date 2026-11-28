"""Шаг 1 (§3.2 плана) — материал Кейса 3, целиком синтетический.

Генерирует Pillow два экземпляра «скан-подобной заявки» с выдуманным номером:
  raw/easy_full.png   — лёгкий случай: крупный номер крупным моноширинным шрифтом
                        на белом поле.
  raw/hard_full.jpg   — трудный случай: тот же тип документа, номер мелким кеглем
                        на цветном фоне (подложка-сетка бланка), сохранён как JPEG
                        со встроенной миниатюрой (Exif IFD1 Thumbnail), в которой
                        номер всё ещё виден, плюс XMP-блок (ручная вставка APP1,
                        Pillow XMP не пишет).

Запуск: python3 generate_material.py
"""
import io
import os

import piexif
from PIL import Image, ImageDraw, ImageFont

from layout import (
    BLOCK_SIZE, CANVAS_SIZE, EASY_BG_COLOR, EASY_NUMBER_COLOR, EASY_NUMBER_FONT_SIZE,
    EASY_NUMBER_POS, HARD_BG_BASE, HARD_GRID_COLOR, HARD_NUMBER_COLOR,
    HARD_NUMBER_FONT_SIZE, HARD_NUMBER_POS, MONO_FONT_PATH, NUMBER, SANS_BOLD_FONT_PATH,
    SANS_FONT_PATH, THUMBNAIL_SCALE, XMP_PACKET, number_char_boxes,
)

RAW = os.path.join(os.path.dirname(__file__), "raw")
os.makedirs(RAW, exist_ok=True)


def draw_form_chrome(draw, title, reg_label, reg_value_pos, number_font):
    """Общие для обоих экземпляров элементы формы — заголовок и подписи полей.
    Текст НЕ содержит настоящих ПД: только название формы и общие подписи полей.
    """
    title_font = ImageFont.truetype(SANS_BOLD_FONT_PATH, 34)
    label_font = ImageFont.truetype(SANS_FONT_PATH, 22)
    draw.text((60, 50), title, font=title_font, fill=(10, 10, 10))
    draw.line((60, 100, 1140, 100), fill=(120, 120, 120), width=2)
    draw.text((60, 150), "Дата подачи:  __ . __ . 2026", font=label_font, fill=(60, 60, 60))
    draw.text((60, 190), "Отдел:  канцелярия (учебный бланк)", font=label_font, fill=(60, 60, 60))
    draw.text((60, 260), reg_label, font=label_font, fill=(40, 40, 40))
    draw.line((60, 630, 1140, 630), fill=(120, 120, 120), width=1)
    footer_font = ImageFont.truetype(SANS_FONT_PATH, 14)
    draw.text((60, 650), "Учебный синтетический образец — Семинар 13, Кейс 3 (issue #358). "
                          "Номер выдуман, персональных данных не содержит.",
              font=footer_font, fill=(140, 140, 140))


def make_easy():
    im = Image.new("RGB", CANVAS_SIZE, EASY_BG_COLOR)
    d = ImageDraw.Draw(im)
    number_font = ImageFont.truetype(MONO_FONT_PATH, EASY_NUMBER_FONT_SIZE)
    draw_form_chrome(d, "ЗАЯВЛЕНИЕ (учебный бланк)", "Регистрационный номер заявки:",
                      EASY_NUMBER_POS, number_font)
    d.text(EASY_NUMBER_POS, NUMBER, font=number_font, fill=EASY_NUMBER_COLOR)
    path = os.path.join(RAW, "easy_full.png")
    im.save(path)
    print(f"easy_full.png сохранён: {path}, размер {im.size}, номер={NUMBER}")
    return im


def draw_grid_background(im):
    """Подложка-сетка бланка — частые бледные линии + пара дуг (гильоширный мотив
    упрощённо), не настоящая защита документа, просто визуальный шум того же порядка
    сложности, что затрудняет пикселизацию (блоки смешивают текст и фон)."""
    d = ImageDraw.Draw(im)
    w, h = im.size
    for x in range(0, w, 14):
        d.line((x, 0, x, h), fill=HARD_GRID_COLOR, width=1)
    for y in range(0, h, 14):
        d.line((0, y, w, y), fill=HARD_GRID_COLOR, width=1)
    for cx, cy, r in [(300, 400, 220), (900, 300, 260), (600, 600, 180)]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(215, 223, 235), width=2)
    return im


def make_hard():
    im = Image.new("RGB", CANVAS_SIZE, HARD_BG_BASE)
    draw_grid_background(im)
    d = ImageDraw.Draw(im)
    number_font = ImageFont.truetype(MONO_FONT_PATH, HARD_NUMBER_FONT_SIZE)
    draw_form_chrome(d, "ЗАЯВЛЕНИЕ (учебный бланк, цветная подложка)",
                      "Рег. №:", HARD_NUMBER_POS, number_font)
    d.text(HARD_NUMBER_POS, NUMBER, font=number_font, fill=HARD_NUMBER_COLOR)

    boxes = number_char_boxes(HARD_NUMBER_POS, number_font)
    x0 = min(b[0] for b in boxes)
    y0 = min(b[1] for b in boxes)
    x1 = max(b[2] for b in boxes)
    y1 = max(b[3] for b in boxes)
    print(f"hard: номер занимает бокс ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f})")

    png_path = os.path.join(RAW, "hard_full_source.png")
    im.save(png_path)

    # --- миниатюра IFD1: уменьшенная копия ТОГО ЖЕ кадра, номер остаётся виден ---
    thumb_w = int(CANVAS_SIZE[0] * THUMBNAIL_SCALE)
    thumb_h = int(CANVAS_SIZE[1] * THUMBNAIL_SCALE)
    thumb_im = im.resize((thumb_w, thumb_h), Image.LANCZOS)
    thumb_buf = io.BytesIO()
    thumb_im.save(thumb_buf, "jpeg", quality=90)
    thumb_bytes = thumb_buf.getvalue()

    exif_dict = {
        "0th": {
            piexif.ImageIFD.Software: "Учебный сканер семинара 13 (синтетика)".encode("utf-8"),
            piexif.ImageIFD.ImageDescription: f"zayavka-hard-{NUMBER[:3]}***".encode("utf-8"),
        },
        "Exif": {},
        "GPS": {},
        "1st": {
            piexif.ImageIFD.Compression: 6,  # JPEG
            piexif.ImageIFD.XResolution: (72, 1),
            piexif.ImageIFD.YResolution: (72, 1),
            piexif.ImageIFD.ResolutionUnit: 2,
        },
        "thumbnail": thumb_bytes,
    }
    exif_bytes = piexif.dump(exif_dict)

    jpeg_path = os.path.join(RAW, "hard_full.jpg")
    im.save(jpeg_path, "jpeg", quality=92, exif=exif_bytes)

    # --- XMP (Pillow не пишет XMP сам — вставляем APP1 вручную после сохранения) ---
    with open(jpeg_path, "rb") as f:
        data = f.read()
    xmp_payload = b"http://ns.adobe.com/xap/1.0/\x00" + XMP_PACKET.encode("utf-8")
    seg_len = (len(xmp_payload) + 2).to_bytes(2, "big")
    app1_xmp = b"\xff\xe1" + seg_len + xmp_payload
    assert data[:2] == b"\xff\xd8", "не JPEG (нет SOI)"
    data = data[:2] + app1_xmp + data[2:]
    with open(jpeg_path, "wb") as f:
        f.write(data)

    print(f"hard_full.jpg сохранён: {jpeg_path}, полный размер {im.size}, "
          f"миниатюра {thumb_im.size} (scale={THUMBNAIL_SCALE}), номер={NUMBER}")
    return im


if __name__ == "__main__":
    print(f"Номер (выдуманный, random.Random(358)): {NUMBER}")
    make_easy()
    make_hard()
