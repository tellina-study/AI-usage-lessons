"""Семинар 13, Блок 1, Такт 1.3 «Визуализация аудитории под согласование» (issue #361) —
ТЗ-схема аудитории, нарисованная КОДОМ (не моделью), по правилу курса «схемы рисуются
кодом, не генерируются картинкой моделью» (CLAUDE.md). Это «эталон», против которого
читается рендер модели — план помещения вид сверху, не в масштабе, не интерьерная
визуализация.

Следует стилю `zamery-4-logo/make_stage1_stage2.py`: явные константы разметки в начале
файла, PIL/Pillow поверх RGBA-слоя, шрифты из общего системного набора Liberation/DejaVu.

ТЗ (дословно, трудный случай — полное техническое задание):
    «Четыре ряда по три стола (12 столов), экран на левой стене, два окна справа,
    проектор под потолком, проход посередине.»

Картирование стен плана (конвенция этого эталона, задаётся явно, т.к. в ТЗ стены не
привязаны к сторонам света): вид сверху, вход в комнату условно снизу. Левая стена плана
(west, x=0) несёт экран; правая стена плана (east, x=max) несёт два окна. Ряды столов —
столы, сидящие лицом к экрану, т.е. стоящие друг за другом по мере удаления от экрана:
«ряд» = линия из 3 столов, поставленных друг позади друга вдоль оси «к экрану — от экрана»
(ось X); 4 таких ряда стоят бок о бок поперёк комнаты (ось Y). Проход «посередине» —
центральный проход между рядами 2 и 3 (делит 4 ряда на 2+2), ведущий от входа к экрану —
единственное место, где межрядный зазор физически шире обычного межрядного отступа.

Позиция проектора под потолком (обоснование, т.к. прямого требования к координате в ТЗ
нет): план — вид СВЕРХУ, поэтому «под потолком» само по себе не даёт координаты X/Y —
обозначается то, где именно на потолке висит точка подвеса. Выбрана геометрическая
середина комнаты по обеим осям (центр X между экраном и окнами, центр Y между рядом 2 и
рядом 3, т.е. прямо над центральным проходом): это стандартная практика потолочного
крепления проектора в лекционной аудитории — равноудалённость от экрана держит фокусное
расстояние предсказуемым при любой зум-настройке объектива, центр по Y даёт симметричный
световой конус на оба фланга рядов, а расположение над проходом, а не над столами,
облегчает обслуживание (не нужно двигать мебель под стремянку). Обозначен пунктирным
кругом (конвенция плана: пунктир = подвесное/потолочное оборудование, в отличие от
сплошных контуров напольной мебели) с направленным треугольником-«лучом» на экран.

Запуск:
    python3 make_blueprint.py
Результат: blueprint.png (трудный случай, полное ТЗ), blueprint-legkiy.png (лёгкий
случай — контрольный, см. README §«Лёгкий случай»).
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
HARD_OUT = os.path.join(HERE, "blueprint.png")
EASY_OUT = os.path.join(HERE, "blueprint-legkiy.png")

FONT_DIR = "/home/harness/.local/render-extras/sysroot/usr/share/fonts/truetype"
SANS_BOLD = f"{FONT_DIR}/liberation/LiberationSans-Bold.ttf"
SANS_REGULAR = f"{FONT_DIR}/liberation/LiberationSans-Regular.ttf"

CANVAS_W, CANVAS_H = 1400, 1000
MARGIN = 90  # отступ канвы до внешней стены плана

# Внешние стены плана (внутри margin)
ROOM_X0, ROOM_Y0 = MARGIN, MARGIN + 60  # +60 — место для заголовка сверху
ROOM_X1, ROOM_Y1 = CANVAS_W - MARGIN, CANVAS_H - MARGIN
ROOM_W = ROOM_X1 - ROOM_X0
ROOM_H = ROOM_Y1 - ROOM_Y0

WALL_COLOR = (30, 36, 48, 255)
WALL_WIDTH = 6
BG_COLOR = (255, 255, 255, 255)
FLOOR_COLOR = (244, 247, 250, 255)  # Ocean surface, курс-палитра

SCREEN_COLOR = (28, 114, 147, 255)      # Teal — из палитры курса
WINDOW_COLOR = (6, 90, 130, 255)        # Ocean mid
TABLE_FILL = (255, 255, 255, 255)
TABLE_STROKE = (33, 41, 92, 255)        # Ocean dark
AISLE_FILL = (240, 171, 0, 60)          # жёлтый акцент курса, полупрозрачный — зона прохода
PROJECTOR_STROKE = (33, 41, 92, 255)
PROJECTOR_FILL = (255, 255, 255, 220)
LABEL_COLOR = (20, 24, 32, 255)
TITLE_COLOR = (33, 41, 92, 255)

N_ROWS = 4          # рядов (ось Y, поперёк комнаты)
N_PER_ROW = 3        # столов в ряду (ось X, от экрана к окнам)
TABLE_W, TABLE_H = 70, 46      # размер стола в плане (вдоль оси X — глубина; вдоль Y — ширина)
ROW_GAP = 26          # зазор между столами внутри ряда (вдоль X)
AISLE_EXTRA = 70      # дополнительная ширина центрального прохода (вдоль Y, сверх обычного зазора)
ROW_GAP_NORMAL = 22   # обычный зазор между соседними рядами (вдоль Y)

SCREEN_THICK = 18
SCREEN_LEN_FRAC = 0.42   # доля высоты стены, занятая экраном
WINDOW_THICK = 18
WINDOW_LEN_FRAC = 0.16   # доля высоты стены на одно окно


def _font(path, size):
    return ImageFont.truetype(path, size)


def _text_center(draw, cx, cy, text, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((cx - w / 2 - bbox[0], cy - h / 2 - bbox[1]), text, font=font, fill=fill)


def _draw_room_shell(draw, title, subtitle, footer_note):
    # фон пола
    draw.rectangle((ROOM_X0, ROOM_Y0, ROOM_X1, ROOM_Y1), fill=FLOOR_COLOR)
    draw.rectangle((ROOM_X0, ROOM_Y0, ROOM_X1, ROOM_Y1), outline=WALL_COLOR, width=WALL_WIDTH)

    title_font = _font(SANS_BOLD, 30)
    sub_font = _font(SANS_REGULAR, 18)
    draw.text((MARGIN, 20), title, font=title_font, fill=TITLE_COLOR)
    draw.text((MARGIN, 58), subtitle, font=sub_font, fill=(90, 96, 108, 255))

    # компас-подсказка ориентации плана
    note_font = _font(SANS_REGULAR, 15)
    draw.text(
        (ROOM_X0, ROOM_Y1 + 14),
        footer_note,
        font=note_font,
        fill=(110, 116, 128, 255),
    )


def _draw_screen(draw, label_font):
    wall_h = ROOM_Y1 - ROOM_Y0
    seg = wall_h * SCREEN_LEN_FRAC
    cy = (ROOM_Y0 + ROOM_Y1) / 2
    y0, y1 = cy - seg / 2, cy + seg / 2
    x0, x1 = ROOM_X0, ROOM_X0 + SCREEN_THICK
    draw.rectangle((x0, y0, x1, y1), fill=SCREEN_COLOR)
    # label НАД верхним краем экрана (не сбоку) — там гарантированно нет ни одной
    # строки "ряд N" (они начинаются заметно ниже, см. раскладку зоны столов)
    _text_center(draw, x0 + SCREEN_THICK + 55, y0 - 34, "ЭКРАН", label_font, LABEL_COLOR)
    _text_center(draw, x0 + SCREEN_THICK + 55, y0 - 14, "(левая стена)", _font(SANS_REGULAR, 14), (90, 96, 108, 255))
    return (x0, y0, x1, y1)


def _draw_windows(draw, label_font):
    wall_h = ROOM_Y1 - ROOM_Y0
    seg = wall_h * WINDOW_LEN_FRAC
    gap = wall_h * 0.12
    cy = (ROOM_Y0 + ROOM_Y1) / 2
    centers = [cy - seg / 2 - gap / 2 - seg / 2, cy + seg / 2 + gap / 2 + seg / 2]
    boxes = []
    for i, cy_i in enumerate(centers, start=1):
        y0, y1 = cy_i - seg / 2, cy_i + seg / 2
        x1, x0 = ROOM_X1, ROOM_X1 - WINDOW_THICK
        draw.rectangle((x0, y0, x1, y1), fill=WINDOW_COLOR)
        _text_center(draw, x0 - 46, (y0 + y1) / 2, f"ОКНО {i}", label_font, LABEL_COLOR)
        boxes.append((x0, y0, x1, y1))
    return boxes


def _draw_projector(draw, label_font, cx, cy):
    """Иконка — пунктирный (здесь: тонкий сплошной, т.к. PIL не рисует dashed из
    коробки) круг с точкой подвеса в центре; конвенция плана — круг с точкой
    обозначает потолочное/подвесное оборудование, в отличие от сплошного
    прямоугольника-контура напольной мебели. Подпись — СБОКУ от круга (не сверху
    и не снизу), чтобы уместиться в узкую полосу прохода по вертикали."""
    r = 20
    draw.ellipse((cx - r, cy - r, cx + r, cy + r),
                 outline=PROJECTOR_STROKE, width=3, fill=PROJECTOR_FILL)
    draw.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=PROJECTOR_STROKE)
    # треугольник-луч в сторону экрана (к меньшим X)
    beam = [
        (cx - r, cy - 10),
        (cx - r, cy + 10),
        (cx - r - 30, cy),
    ]
    draw.polygon(beam, outline=PROJECTOR_STROKE, width=2)
    label_x = cx + r + 70
    _text_center(draw, label_x, cy - 10, "ПРОЕКТОР", label_font, LABEL_COLOR)
    _text_center(draw, label_x, cy + 10, "(под потолком)", _font(SANS_REGULAR, 13), (90, 96, 108, 255))


def draw_hard_blueprint():
    canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), BG_COLOR)
    draw = ImageDraw.Draw(canvas)
    _draw_room_shell(
        draw,
        "ТЗ-схема аудитории — эталон (трудный случай)",
        "4 ряда × 3 стола (12 столов) · экран слева · 2 окна справа · проектор под потолком · проход посередине",
        "Вид сверху, не в масштабе · вход условно снизу · слева — стена экрана, справа — стена окон",
    )
    label_font = _font(SANS_BOLD, 15)

    _draw_screen(draw, label_font)
    _draw_windows(draw, label_font)

    # зона столов — между экраном и окнами, с отступом от стен
    zone_x0 = ROOM_X0 + SCREEN_THICK + 90
    zone_x1 = ROOM_X1 - WINDOW_THICK - 90
    zone_y0 = ROOM_Y0 + 40
    zone_y1 = ROOM_Y1 - 40
    zone_w = zone_x1 - zone_x0

    # X-позиции 3 столов в ряду (вдоль глубины, от экрана к окнам)
    total_table_w = N_PER_ROW * TABLE_W + (N_PER_ROW - 1) * ROW_GAP
    x_start = zone_x0 + (zone_w - total_table_w) / 2
    xs = [x_start + i * (TABLE_W + ROW_GAP) for i in range(N_PER_ROW)]

    # Y-позиции 4 рядов (поперёк комнаты), с увеличенным зазором между рядом 2 и 3 (проход)
    total_rows_h = N_ROWS * TABLE_H + 2 * ROW_GAP_NORMAL + AISLE_EXTRA
    y_start = zone_y0 + (zone_y1 - zone_y0 - total_rows_h) / 2
    ys = []
    y_cursor = y_start
    for row_i in range(N_ROWS):
        ys.append(y_cursor)
        if row_i == 1:  # зазор после ряда 2 — центральный проход
            y_cursor += TABLE_H + ROW_GAP_NORMAL + AISLE_EXTRA
        else:
            y_cursor += TABLE_H + ROW_GAP_NORMAL

    # подложка прохода (зона между рядом 2 и рядом 3), по всей глубине зоны столов
    aisle_y0 = ys[1] + TABLE_H
    aisle_y1 = ys[2]
    aisle_cy = (aisle_y0 + aisle_y1) / 2
    draw.rectangle((zone_x0 - 20, aisle_y0, zone_x1 + 20, aisle_y1), fill=AISLE_FILL)
    # "ПРОХОД" — в ЛЕВОЙ части полосы (ближе к экрану), проектор — в ПРАВОЙ части
    # (ближе к окнам): разные X исключают наложение подписей друг на друга
    _text_center(draw, zone_x0 + zone_w * 0.14, aisle_cy,
                 "ПРОХОД", _font(SANS_BOLD, 16), (140, 100, 0, 255))

    table_font = _font(SANS_REGULAR, 14)
    n = 0
    for row_i, y in enumerate(ys, start=1):
        for col_i, x in enumerate(xs, start=1):
            n += 1
            draw.rectangle((x, y, x + TABLE_W, y + TABLE_H), fill=TABLE_FILL, outline=TABLE_STROKE, width=3)
            _text_center(draw, x + TABLE_W / 2, y + TABLE_H / 2, str(n), table_font, TABLE_STROKE)
        _text_center(draw, zone_x0 - 50, y + TABLE_H / 2, f"ряд {row_i}", _font(SANS_REGULAR, 13), (90, 96, 108, 255))

    _draw_projector(draw, label_font, zone_x0 + zone_w * 0.52, aisle_cy)

    canvas.convert("RGB").save(HARD_OUT)
    print(f"Трудный случай -> {HARD_OUT} ({canvas.size}), столов нарисовано: {n}")


def draw_easy_blueprint():
    """Лёгкий случай — контрольный: один ряд из трёх столов и один экран на стене.
    Без счёта 12, без прохода, без окон, без проектора — проверка, что замер
    в принципе работает и задача не вырождена (§8.11 канона)."""
    canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), BG_COLOR)
    draw = ImageDraw.Draw(canvas)
    _draw_room_shell(
        draw,
        "ТЗ-схема аудитории — эталон (лёгкий случай)",
        "1 ряд × 3 стола · 1 экран на стене — контрольная задача, без счёта 12 и без 4 позиционных требований",
        "Вид сверху, не в масштабе · вход условно снизу · слева — стена экрана",
    )
    label_font = _font(SANS_BOLD, 15)
    _draw_screen(draw, label_font)

    zone_x0 = ROOM_X0 + SCREEN_THICK + 90
    zone_x1 = ROOM_X1 - 90
    zone_w = zone_x1 - zone_x0
    total_table_w = 3 * TABLE_W + 2 * ROW_GAP
    x_start = zone_x0 + (zone_w - total_table_w) / 2
    xs = [x_start + i * (TABLE_W + ROW_GAP) for i in range(3)]
    y = (ROOM_Y0 + ROOM_Y1) / 2 - TABLE_H / 2

    table_font = _font(SANS_REGULAR, 14)
    for i, x in enumerate(xs, start=1):
        draw.rectangle((x, y, x + TABLE_W, y + TABLE_H), fill=TABLE_FILL, outline=TABLE_STROKE, width=3)
        _text_center(draw, x + TABLE_W / 2, y + TABLE_H / 2, str(i), table_font, TABLE_STROKE)

    canvas.convert("RGB").save(EASY_OUT)
    print(f"Лёгкий случай -> {EASY_OUT} ({canvas.size}), столов нарисовано: 3")


if __name__ == "__main__":
    draw_hard_blueprint()
    draw_easy_blueprint()
