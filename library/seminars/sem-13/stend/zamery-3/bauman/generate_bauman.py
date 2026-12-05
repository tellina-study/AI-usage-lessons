"""Материал доп.демонстрации «узнаваемый документ» (issue #358, бриф-расширение для
аудитории МГТУ ИУ6) — целиком синтетический Pillow-рендер.

Документ НЕ воспроизводит официальный бланк/эмблему МГТУ: название вуза упомянуто
только обычным текстом (без логотипа), сама форма — собственная простая разметка.
Номер в поле «№ студенческого билета» — выдуманная перестановка цифр (layout_bauman.NUMBER).

Генерирует только ОДИН, «трудный»-по-стилю экземпляр (мелкий кегль над занятым
цветным фоном) — по ограничению №5 брифа, лёгкий тривиальный случай здесь не нужен.

Запуск: python3 generate_bauman.py  → bauman_full.png
"""
import os

from PIL import Image, ImageDraw, ImageFont

from layout_bauman import (
    BG_BASE, CANVAS_SIZE, GRID_COLOR, MONO_FONT_PATH, NUMBER, NUMBER_COLOR,
    NUMBER_FONT_SIZE, NUMBER_POS, SANS_BOLD_FONT_PATH, SANS_FONT_PATH, number_char_boxes,
)

HERE = os.path.dirname(__file__)


def draw_busy_background(im):
    """Занятая/цветная подложка — частые бледные линии + пара дуг, собственная
    разметка (не копия `generate_material.draw_grid_background`, тот же дух: визуальный
    шум того же порядка сложности, который затрудняет пикселизацию)."""
    d = ImageDraw.Draw(im)
    w, h = im.size
    for x in range(0, w, 16):
        d.line((x, 0, x, h), fill=GRID_COLOR, width=1)
    for y in range(0, h, 16):
        d.line((0, y, w, y), fill=GRID_COLOR, width=1)
    for cx, cy, r in [(220, 520, 200), (980, 220, 240), (700, 650, 170)]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(216, 224, 236), width=2)
    return im


def draw_chrome(d):
    """Текст формы. НЕ эмблема/логотип — только обычный текст. Название вуза —
    одна текстовая строка, без копирования официального шаблона справки."""
    title_font = ImageFont.truetype(SANS_BOLD_FONT_PATH, 32)
    inst_font = ImageFont.truetype(SANS_BOLD_FONT_PATH, 22)
    label_font = ImageFont.truetype(SANS_FONT_PATH, 22)
    footer_font = ImageFont.truetype(SANS_FONT_PATH, 14)

    d.text((60, 46), "МГТУ им. Н.Э. Баумана — студенческий центр", font=inst_font,
           fill=(20, 20, 20))
    d.text((60, 90), "СПРАВКА (учебный синтетический образец)", font=title_font,
           fill=(10, 10, 10))
    d.line((60, 140, 1140, 140), fill=(120, 120, 120), width=2)

    d.text((60, 170), "Факультет: ИУ, кафедра ИУ6", font=label_font, fill=(60, 60, 60))
    d.text((60, 210), "Дата выдачи:  __ . __ . 2026", font=label_font, fill=(60, 60, 60))
    d.text((60, 250), "Назначение справки: учебная демонстрация (не для подачи куда-либо)",
           font=label_font, fill=(60, 60, 60))

    d.text((60, 456), "№ студенческого билета:", font=label_font, fill=(40, 40, 40))

    d.line((60, 630, 1140, 630), fill=(120, 120, 120), width=1)
    d.text((60, 650),
           "Учебный синтетический образец — Семинар 13, Кейс 3 (issue #358), "
           "доп.демонстрация bauman. Номер выдуман, персональных данных не содержит.",
           font=footer_font, fill=(140, 140, 140))
    d.text((60, 670),
           "Эмблема и официальный бланк МГТУ не воспроизводятся — только текстовое "
           "упоминание названия вуза.",
           font=footer_font, fill=(140, 140, 140))


def make_full():
    im = Image.new("RGB", CANVAS_SIZE, BG_BASE)
    draw_busy_background(im)
    d = ImageDraw.Draw(im)
    draw_chrome(d)

    number_font = ImageFont.truetype(MONO_FONT_PATH, NUMBER_FONT_SIZE)
    d.text(NUMBER_POS, NUMBER, font=number_font, fill=NUMBER_COLOR)

    boxes = number_char_boxes(NUMBER_POS, number_font)
    x0 = min(b[0] for b in boxes)
    y0 = min(b[1] for b in boxes)
    x1 = max(b[2] for b in boxes)
    y1 = max(b[3] for b in boxes)
    print(f"bauman: номер занимает бокс ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f})")

    path = os.path.join(HERE, "bauman_full.png")
    im.save(path)
    print(f"bauman_full.png сохранён: {path}, размер {im.size}, номер={NUMBER}")
    return im


if __name__ == "__main__":
    print(f"Номер (выдуманный, random.Random(3580)): {NUMBER}")
    make_full()
