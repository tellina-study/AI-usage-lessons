"""Константы разметки «бауманского» повторения кейса 3 (issue #358, доп. демонстрация
для аудитории МГТУ ИУ6 — см. бриф «YOUR TASK» в постановке задачи).

Это ОТДЕЛЬНЫЙ эксперимент от `../layout.py` (лёгкий/трудный случай «заявления»):
другой документ, другой выдуманный номер, другой сид. Единственное, что обязано
совпадать с основным замером, — алгоритм пикселизации (`pix_lib.pixelate_region`,
импортируется напрямую из `..`, не переизобретается).

Номер — ПОЛНОСТЬЮ ВЫДУМАННЫЙ: перестановка цифр 0-9 (каждая цифра встречается ровно
один раз), получена `random.Random(3580).sample(range(10), 10)`. Сид 3580 выбран как
отличный от сида основного замера (358 — номер issue) — просто иной сид этой же
доп.демонстрации, не персональные данные и не привязан к какому-либо реальному
документу. Совпадение с настоящим студенческим билетом случайно и невозможно по
построению (10-значных перестановок без повторов — 3 628 800, не ищется заранее).

Документ — НЕ копия официального бланка МГТУ: название вуза упомянуто только текстом
(без эмблемы/логотипа и без копирования реального шаблона), сама разметка — простая
собственная форма в духе `generate_material.draw_form_chrome`/`draw_grid_background`,
но не их копия.
"""
import random

_rng = random.Random(3580)
_digits = _rng.sample(range(10), 10)
NUMBER = "".join(str(d) for d in _digits)

FONT_DIR = "/home/harness/.local/render-extras/sysroot/usr/share/fonts/truetype"
MONO_FONT_PATH = f"{FONT_DIR}/dejavu/DejaVuSansMono.ttf"
SANS_BOLD_FONT_PATH = f"{FONT_DIR}/liberation/LiberationSans-Bold.ttf"
SANS_FONT_PATH = f"{FONT_DIR}/liberation/LiberationSans-Regular.ttf"

CANVAS_SIZE = (1200, 700)

# --- «Трудный» режим (единственный в этой доп.демонстрации — см. ограничение №5
#     брифа: мелкий кегль над занятым/цветным фоном, НЕ лёгкий крупный случай) ---
NUMBER_FONT_SIZE = 24
NUMBER_POS = (448, 456)      # над «занятой» подложкой, в стороне от текста полей
NUMBER_COLOR = (30, 45, 95)
BG_BASE = (238, 242, 248)
GRID_COLOR = (205, 214, 228)

# --- Пикселизация — тот же box-фильтр и тот же размер блока, что в основном замере ---
BLOCK_SIZE = 8


def char_advance(font):
    """Моноширинный шрифт — ширина символа одинакова для любой цифры; берём по '0'."""
    return font.getlength("0")


def number_char_boxes(pos, font, text=NUMBER):
    """Список (x0, y0, x1, y1) для каждого символа text, начиная с pos, одним
    моноширинным шрифтом font. Высота бокса — bbox самого шрифта (ascent+descent)."""
    x0, y0 = pos
    adv = char_advance(font)
    ascent, descent = font.getmetrics()
    boxes = []
    for i, ch in enumerate(text):
        cx0 = x0 + i * adv
        boxes.append((cx0, y0, cx0 + adv, y0 + ascent + descent))
    return boxes


def pixelation_box(canvas_size):
    """Бокс номера (кратно BLOCK_SIZE, с отступом), ВЫЧИСЛЯЕТСЯ детерминированно из
    шрифта/позиции/кегля — одна и та же функция используется и генератором материала
    (через pixelate_bauman.py), и атакой (attack_bauman.py), чтобы не тащить координаты
    бокса через промежуточный файл: вход один и тот же (шрифт+позиция+кегль фиксированы
    в этом модуле), значит выход детерминированно совпадает."""
    import sys
    import os as _os

    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    from pix_lib import snap_box  # тот же модуль, что пикселизация/атака

    from PIL import ImageFont

    font = ImageFont.truetype(MONO_FONT_PATH, NUMBER_FONT_SIZE)
    boxes = number_char_boxes(NUMBER_POS, font)
    x0 = min(b[0] for b in boxes)
    y0 = min(b[1] for b in boxes)
    x1 = max(b[2] for b in boxes)
    y1 = max(b[3] for b in boxes)
    return snap_box((x0, y0, x1, y1), BLOCK_SIZE, pad=6, canvas_size=canvas_size)
