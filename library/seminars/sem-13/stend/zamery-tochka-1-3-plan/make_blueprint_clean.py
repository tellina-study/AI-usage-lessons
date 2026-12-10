"""Семинар 13, Блок 1, Такт 1.3, НОВЫЙ замер «план картинкой» (issue #361) — ЧИСТАЯ ТЗ-схема
аудитории, нарисованная КОДОМ: та же геометрия, что у эталона соседнего стенда
(`../zamery-tochka-1-3/make_blueprint.py`), но БЕЗ ЕДИНОГО СЛОВА И ЦИФРЫ.

Зачем отдельный файл. Существующий `blueprint.png` — кадр для слайда: он несёт заголовок
«ТЗ-схема аудитории — эталон (трудный случай)», подзаголовок с перечнем требований, подписи
«ЭКРАН (левая стена)» / «ОКНО 1» / «ОКНО 2» / «ПРОЕКТОР (под потолком)» / «ПРОХОД», метки
«ряд 1..4», номера 1–12 внутри столов и подвал-легенду. Если подать его модели как референс,
два разных эффекта смешиваются и становятся неразделимы:
  (а) модель следует РАСКЛАДКЕ (то, что мы измеряем);
  (б) модель тащит кириллические подписи и номера в саму фотографию как надписи на стенах,
      столах и табличках (то, что к раскладке отношения не имеет).
Поэтому замер идёт двумя вариантами референса на ОДНОМ промте и ОДНОМ эндпоинте: «план с
подписями» (`../zamery-tochka-1-3/blueprint.png` как есть — честный «что у Ольги под рукой»)
и «план без подписей» (этот файл).

Геометрия взята из `make_blueprint.py` соседнего стенда БЕЗ ИЗМЕНЕНИЙ — те же константы
канвы, стен, столов, зазоров, прохода и доли стены под экран/окна; та же конвенция плана:
вид сверху, вход условно снизу, левая стена несёт экран, правая — два окна, «ряд» — линия из
3 столов друг за другом по мере удаления от экрана, 4 ряда бок о бок поперёк комнаты, проход
— между рядом 2 и рядом 3, проектор — в геометрической середине комнаты над проходом.
Единственная разница — ни один вызов `draw.text` не выполняется.

Константы продублированы в этом файле, а не импортированы из соседнего стенда: правило §8.9
канона семинаров (новый стенд не зависит от чужого стенда во время прогона). Сверка «та же
геометрия» — вызовом `python3 make_blueprint_clean.py --sverit`, который рисует чистый план
и печатает контрольные координаты для сравнения с соседним файлом глазами.

Запуск:
    python3 make_blueprint_clean.py
Результат: blueprint-chistyy.png (трудный случай, 12 столов, 4 ряда по 3, ноль текста).
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
CLEAN_OUT = os.path.join(HERE, "blueprint-chistyy.png")

# --- геометрия: дословно те же значения, что в ../zamery-tochka-1-3/make_blueprint.py ---
CANVAS_W, CANVAS_H = 1400, 1000
MARGIN = 90

ROOM_X0, ROOM_Y0 = MARGIN, MARGIN + 60
ROOM_X1, ROOM_Y1 = CANVAS_W - MARGIN, CANVAS_H - MARGIN

WALL_COLOR = (30, 36, 48, 255)
WALL_WIDTH = 6
BG_COLOR = (255, 255, 255, 255)
FLOOR_COLOR = (244, 247, 250, 255)

SCREEN_COLOR = (28, 114, 147, 255)
WINDOW_COLOR = (6, 90, 130, 255)
TABLE_FILL = (255, 255, 255, 255)
TABLE_STROKE = (33, 41, 92, 255)
AISLE_FILL = (240, 171, 0, 60)
PROJECTOR_STROKE = (33, 41, 92, 255)
PROJECTOR_FILL = (255, 255, 255, 220)

N_ROWS = 4
N_PER_ROW = 3
TABLE_W, TABLE_H = 70, 46
ROW_GAP = 26
AISLE_EXTRA = 70
ROW_GAP_NORMAL = 22

SCREEN_THICK = 18
SCREEN_LEN_FRAC = 0.42
WINDOW_THICK = 18
WINDOW_LEN_FRAC = 0.16


def draw_clean_blueprint():
    canvas = Image.new("RGBA", (CANVAS_W, CANVAS_H), BG_COLOR)
    draw = ImageDraw.Draw(canvas)

    # --- оболочка комнаты (без заголовка, подзаголовка и подвала) ---
    draw.rectangle((ROOM_X0, ROOM_Y0, ROOM_X1, ROOM_Y1), fill=FLOOR_COLOR)
    draw.rectangle((ROOM_X0, ROOM_Y0, ROOM_X1, ROOM_Y1), outline=WALL_COLOR, width=WALL_WIDTH)

    # --- экран на левой стене (без подписи) ---
    wall_h = ROOM_Y1 - ROOM_Y0
    cy = (ROOM_Y0 + ROOM_Y1) / 2
    seg = wall_h * SCREEN_LEN_FRAC
    draw.rectangle((ROOM_X0, cy - seg / 2, ROOM_X0 + SCREEN_THICK, cy + seg / 2), fill=SCREEN_COLOR)

    # --- два окна на правой стене (без подписей) ---
    wseg = wall_h * WINDOW_LEN_FRAC
    gap = wall_h * 0.12
    centers = [cy - wseg / 2 - gap / 2 - wseg / 2, cy + wseg / 2 + gap / 2 + wseg / 2]
    for cy_i in centers:
        draw.rectangle((ROOM_X1 - WINDOW_THICK, cy_i - wseg / 2, ROOM_X1, cy_i + wseg / 2),
                       fill=WINDOW_COLOR)

    # --- зона столов ---
    zone_x0 = ROOM_X0 + SCREEN_THICK + 90
    zone_x1 = ROOM_X1 - WINDOW_THICK - 90
    zone_y0 = ROOM_Y0 + 40
    zone_y1 = ROOM_Y1 - 40
    zone_w = zone_x1 - zone_x0

    total_table_w = N_PER_ROW * TABLE_W + (N_PER_ROW - 1) * ROW_GAP
    x_start = zone_x0 + (zone_w - total_table_w) / 2
    xs = [x_start + i * (TABLE_W + ROW_GAP) for i in range(N_PER_ROW)]

    total_rows_h = N_ROWS * TABLE_H + 2 * ROW_GAP_NORMAL + AISLE_EXTRA
    y_start = zone_y0 + (zone_y1 - zone_y0 - total_rows_h) / 2
    ys = []
    y_cursor = y_start
    for row_i in range(N_ROWS):
        ys.append(y_cursor)
        y_cursor += TABLE_H + ROW_GAP_NORMAL + (AISLE_EXTRA if row_i == 1 else 0)

    # --- полоса центрального прохода (цветная зона, без слова «ПРОХОД») ---
    aisle_y0 = ys[1] + TABLE_H
    aisle_y1 = ys[2]
    aisle_cy = (aisle_y0 + aisle_y1) / 2
    draw.rectangle((zone_x0 - 20, aisle_y0, zone_x1 + 20, aisle_y1), fill=AISLE_FILL)

    # --- 12 столов: 4 ряда по 3, без номеров и без меток «ряд N» ---
    n = 0
    for y in ys:
        for x in xs:
            n += 1
            draw.rectangle((x, y, x + TABLE_W, y + TABLE_H),
                           fill=TABLE_FILL, outline=TABLE_STROKE, width=3)

    # --- проектор: круг с точкой подвеса и луч-треугольник на экран (без подписи) ---
    pcx = zone_x0 + zone_w * 0.52
    r = 20
    draw.ellipse((pcx - r, aisle_cy - r, pcx + r, aisle_cy + r),
                 outline=PROJECTOR_STROKE, width=3, fill=PROJECTOR_FILL)
    draw.ellipse((pcx - 5, aisle_cy - 5, pcx + 5, aisle_cy + 5), fill=PROJECTOR_STROKE)
    draw.polygon([(pcx - r, aisle_cy - 10), (pcx - r, aisle_cy + 10), (pcx - r - 30, aisle_cy)],
                 outline=PROJECTOR_STROKE, width=2)

    canvas.convert("RGB").save(CLEAN_OUT)
    print(f"Чистый план -> {CLEAN_OUT} ({canvas.size}), столов нарисовано: {n}, текста: 0")
    if "--sverit" in sys.argv:
        print("Контрольные координаты для сверки с ../zamery-tochka-1-3/make_blueprint.py:")
        print(f"  комната: ({ROOM_X0}, {ROOM_Y0}) — ({ROOM_X1}, {ROOM_Y1})")
        print(f"  X столов в ряду: {[round(v, 1) for v in xs]}")
        print(f"  Y рядов:         {[round(v, 1) for v in ys]}")
        print(f"  полоса прохода:  y {round(aisle_y0, 1)} — {round(aisle_y1, 1)}")
        print(f"  проектор:        ({round(pcx, 1)}, {round(aisle_cy, 1)})")
    return n


if __name__ == "__main__":
    assert draw_clean_blueprint() == 12, "на чистом плане обязано быть ровно 12 столов"
