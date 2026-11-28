"""Учебный бланк собственной вёрстки — копия без изменений из
`sem-13/stend/zamery-1/cert_template.py` (способ B Кейса 1), переиспользуется здесь только
для функции `build_b`, которой собраны "испорченные" пары замера (а) Кейса 4. Исходные
"правильные" PNG самого Кейса 1 (`b-01.png`...`b-20.png`) скопированы в `raw/` как есть,
не пересобираются — это и есть требование плана §4.2 ("переиспользовать выходы Кейса 1").
"""
from PIL import Image, ImageDraw, ImageFont

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

W, H = 1200, 800
MARGIN = 40
INK = (20, 30, 50)
ACCENT = (28, 60, 110)
PAPER = (250, 248, 240)


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD_PATH if bold else FONT_PATH, size)


def center_text(draw, cx, y, text, fnt, fill):
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw = bbox[2] - bbox[0]
    draw.text((cx - tw / 2, y), text, font=fnt, fill=fill)
    return bbox[3] - bbox[1]


def blank_canvas():
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle([MARGIN, MARGIN, W - MARGIN, H - MARGIN], outline=ACCENT, width=6)
    d.rectangle([MARGIN + 16, MARGIN + 16, W - MARGIN - 16, H - MARGIN - 16], outline=ACCENT, width=2)
    return im


def draw_fields(im, course_name, fio, date, number):
    d = ImageDraw.Draw(im)
    cx = W // 2
    center_text(d, cx, 110, "СЕРТИФИКАТ", font(54, bold=True), INK)
    center_text(d, cx, 190, "подтверждает участие в курсе", font(22), INK)
    center_text(d, cx, 230, f"«{course_name}»", font(30, bold=True), ACCENT)
    center_text(d, cx, 330, "выдан:", font(20), INK)
    center_text(d, cx, 365, fio, font(40, bold=True), INK)
    center_text(d, cx, 520, f"Дата: {date}", font(24), INK)
    center_text(d, cx, 560, f"Номер: {number}", font(24), INK)
    return im


def build_b(course_name, fio, date, number):
    im = blank_canvas()
    return draw_fields(im, course_name, fio, date, number)
