"""Общие константы разметки материала Кейса 3 (Семинар 13, issue #358).

Импортируется ВСЕМИ скриптами, которые должны согласованно знать положение номера,
шрифт, кегль и размер сетки пикселизации (generate_material.py, method_a_pixelate.py,
attack_pixelation.py, method_c_fill_strip.py) — рассогласование этих чисел между
скриптами сделало бы «известный шрифт + известная сетка» в §3.2 плана неправдой.

Номер — ПОЛНОСТЬЮ ВЫДУМАННЫЙ: перестановка цифр 0-9 (каждая цифра встречается ровно
один раз — удобно для честной проверки атаки на всех десяти классах цифр сразу),
получена `random.Random(358).sample(range(10), 10)` (358 — issue этого кейса, не
персональные данные). Совпадение с любым настоящим документом случайно и невозможно
по построению (10-значных перестановок без повторов — 3 628 800, не ищется заранее).
"""
import random

_rng = random.Random(358)
_digits = _rng.sample(range(10), 10)
NUMBER = "".join(str(d) for d in _digits)

FONT_DIR = "/home/harness/.local/render-extras/sysroot/usr/share/fonts/truetype"
MONO_FONT_PATH = f"{FONT_DIR}/dejavu/DejaVuSansMono.ttf"
MONO_BOLD_FONT_PATH = f"{FONT_DIR}/dejavu/DejaVuSansMono-Bold.ttf"
SANS_BOLD_FONT_PATH = f"{FONT_DIR}/liberation/LiberationSans-Bold.ttf"
SANS_FONT_PATH = f"{FONT_DIR}/liberation/LiberationSans-Regular.ttf"

CANVAS_SIZE = (1200, 700)

# --- Лёгкий случай ---
EASY_NUMBER_FONT_SIZE = 72
EASY_NUMBER_POS = (160, 320)          # кратно BLOCK_SIZE (8): 160/8=20, 320/8=40
EASY_NUMBER_COLOR = (20, 20, 20)
EASY_BG_COLOR = (255, 255, 255)

# --- Трудный случай ---
HARD_NUMBER_FONT_SIZE = 24
HARD_NUMBER_POS = (712, 456)         # кратно 8: 712/8=89, 456/8=57
HARD_NUMBER_COLOR = (30, 45, 95)
HARD_BG_BASE = (238, 242, 248)       # бледная подложка бланка
HARD_GRID_COLOR = (205, 214, 228)    # линии сетки подложки — светлее текста, но
                                      # внутри блоков пикселизации смешиваются с текстом

# --- Пикселизация (способ A) ---
BLOCK_SIZE = 8  # линейный box-фильтр, пример из статьи Bishop Fox тоже 8×8 (kejs-3-obzor.md §1)
GAUSSIAN_RADIUS = 6  # для "второго варианта способа A" — blur, не атакуется

# --- Трудный случай: JPEG со встроенной миниатюрой (Exif IFD1) ---
THUMBNAIL_SCALE = 0.5  # не камерный 160×120 (на этом масштабе 24px шрифт стал бы
                        # ~3px и был бы нечитаем даже как демонстрация — сознательный
                        # выбор, см. README «Почему масштаб миниатюры не камерный»)

XMP_PACKET = (
    '<?xpacket begin="﻿" id="W5M0MpCehiHzreSzNTczkc9d"?>\n'
    '<x:xmpmeta xmlns:x="adobe:ns:meta/">\n'
    ' <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">\n'
    '  <rdf:Description rdf:about=""\n'
    '    xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
    '   <dc:description>Учебный синтетический документ семинара 13, кейс 3 '
    '(issue #358). Персональных данных не содержит, номер выдуман.</dc:description>\n'
    '  </rdf:Description>\n'
    ' </rdf:RDF>\n'
    '</x:xmpmeta>\n'
    '<?xpacket end="w"?>'
)


def char_advance(font):
    """Моноширинный шрифт — ширина символа одинакова для любой цифры; берём по '0'."""
    return font.getlength("0")


def number_char_boxes(pos, font, text=NUMBER):
    """Список (x0, y0, x1, y1) для каждого символа text, начиная с pos, одним
    моноширинным шрифтом font. Высота бокса — bbox самого шрифта (ascent+descent),
    не метрика конкретного символа, чтобы боксы были одинаковой высоты (match тому,
    как реально лежит строка текста)."""
    x0, y0 = pos
    adv = char_advance(font)
    ascent, descent = font.getmetrics()
    boxes = []
    for i, ch in enumerate(text):
        cx0 = x0 + i * adv
        boxes.append((cx0, y0, cx0 + adv, y0 + ascent + descent))
    return boxes
