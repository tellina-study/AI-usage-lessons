#!/usr/bin/env python3
"""Программные схемы и фотокомпозиты Кейса 3 Семинара 13 («Затирание
чувствительного» — скан заявки, пикселизация, модель, заливка).

Источники чисел и фактов — `research/kejs-3-experiment.md` (связный отчёт)
и `stend/zamery-3/README.md` (методика запуска); сырьё и куратированные
картинки — `stend/zamery-3/final/` (закоммичено сознательно, не `raw/`).

Инфраструктура и палитра — общий тулкит `tools/seminar-build/fig_toolkit.py`
(canon `tools/seminar-production/README.md` §7). Эта рисовалка обслуживает
только слайды Кейса 3 (`slides/n47-n57`) — слайды других кейсов этого же
занятия пишут параллельные сессии своими рисовалками, этот файл их не
трогает.

Пять фигур:

    k3-shema-postanovka.png    n49 — схема С1 (скан → затирание → публикация)
                                 + два настоящих экземпляра материала
                                 (лёгкий/трудный случай) с подписями.
    k3-model-outcomes.png      n56 — rework round 2 (issue #358): свод 11 из
                                 11 новых вызовов способа B — ЗАЛИВКА, вся
                                 рабочая тройка; три панели (один случай,
                                 каждая из трёх моделей) + заголовок со счётом.
    k3-thumbnail-proof.png     n54 — главное доказательство: извлечённая
                                 миниатюра файла целиком + тот же файл кропом
                                 ×4, где номер читается чётко.
    k3-methods-strip.png       n55 — визуальный ряд настоящих результатов
                                 способов A и C (лёгкий/трудный) рядом со
                                 сравнительной таблицей.
    k3-mekhanika.png           n56 — механика §7.1: что несёт JPEG рядом с
                                 холстом (служебные записи + миниатюра) и
                                 почему пикселизация обратима перебором.

Шесть дополнительных ГАЛЕРЕЙНЫХ фигур (issue #358, дополнительные слайды
n58-n63 по прямому запросу владельца курса — «больше картинок, не менее 5
разных крупных читаемых примеров на кейс», плюс пример МГТУ им. Баумана).
Эти фигуры НЕ заменяют пять выше и не трогают n47-n57 — они крупнее и проще:
каждая показывает настоящие файлы замера большими панелями, без узлов-схем,
потому что узел уже объяснён на n49/n56, а здесь задача — дать залу картинку,
которую видно с пятого ряда:

    k3-gallery-easy-before-after.png   n58 — лёгкий экземпляр целиком, до и
                                         после пикселизации, крупно.
    k3-gallery-hard-proof.png          n59 — трудный экземпляр целиком, до,
                                         после и кроп ×5 крупно в одном ряду.
    k3-gallery-model-b.png             n57 — rework round 2 (issue #358):
                                         три НЕЗАВИСИМЫХ повтора одной модели
                                         (gpt-5.4-image-2) на одном документе —
                                         три разных плашки (цвет/размер),
                                         крупный план непредсказуемости.
    k3-gallery-method-c.png            n61 — способ C (заливка+пересборка)
                                         на обоих экземплярах крупно.
    k3-gallery-thumbnail.png           n62 — извлечённая миниатюра целиком и
                                         кроп ×4 крупными панелями (та же пара
                                         файлов, что в k3-thumbnail-proof.png,
                                         но как отдельный крупный слайд-улика).
    k3-gallery-bauman.png              n63 — независимый прогон на документе
                                         МГТУ им. Баумана: до, после
                                         пикселизации и кроп ×5.

Источник материала этих шести — тот же `stend/zamery-3/final/`, плюс новый
`stend/zamery-3/bauman/` (bauman_full.png, bauman_pixelated.png,
bauman_pixelated_crop5x.png — независимый прогон, см. `stend/zamery-3/bauman/
README.md`). Числа подписей — те же, что уже установлены и сверены на
n51/n52/n53/n54 (и новое число 9/10 для Баумана — сверено `stend/zamery-3/
bauman/README.md` §«Результат атаки»); эта рисовалка не пересчитывает и не
переформулирует их, только показывает крупнее.

Запуск (из своей папки):

    cd library/seminars/sem-13/rendered
    python3 make_figures_k3.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "seminar-build"))
from fig_toolkit import *  # noqa: F401,F403

HERE = Path(__file__).resolve().parent                 # .../sem-13/rendered
FINAL = HERE.parent / "stend" / "zamery-3" / "final"    # .../sem-13/stend/zamery-3/final
BAUMAN = HERE.parent / "stend" / "zamery-3" / "bauman"  # .../sem-13/stend/zamery-3/bauman
ZAMERY2_SRC = HERE.parent / "stend" / "zamery-2" / "raw" / "source-v2"  # переиспользуемый материал Кейса 2 (hard-01.jpg — committed JPEG, не в .gitignore zamery-2)


def _paste_fit(im, path, x, y, w, h):
    photo = Image.open(path).convert("RGB")
    pw, ph = photo.size
    scale = max(w / pw, h / ph)
    photo = photo.resize((int(pw * scale), int(ph * scale)))
    pw, ph = photo.size
    left, top = (pw - w) // 2, (ph - h) // 2
    photo = photo.crop((left, top, left + w, top + h))
    im.paste(photo, (int(x), int(y)))


def _paste_contain(im, path, x, y, w, h):
    """Вписать картинку ЦЕЛИКОМ в панель, без обрезки краёв (`_paste_fit`
    кроет панель и режет края — для полнокадрового бланка это срезает левую
    часть текста, где у нас весь интерес). Остаток панели — белое поле
    (фон холста уже белый), снимок выравнивается по центру панели."""
    photo = Image.open(path).convert("RGB")
    pw, ph = photo.size
    scale = min(w / pw, h / ph)
    nw, nh = int(pw * scale), int(ph * scale)
    photo = photo.resize((nw, nh))
    ox, oy = x + (w - nw) // 2, y + (h - nh) // 2
    im.paste(photo, (int(ox), int(oy)))


# ── n49 — схема постановки (С1) + два экземпляра материала ──────────────────
# Сплошное — поток, уже существующий: скан заявки поступает, материал уходит
# в публикацию. Пунктирная золотая стрелка — узел, который кейс решает
# сегодня: чем затереть номер прежде публикации. Под схемой — два НАСТОЯЩИХ
# файла материала (синтетический номер, не ПД): лёгкий случай (кегль 72,
# чёрным по белому) и трудный (кегль 24, тёмно-синим на подложке-сетке,
# JPEG со встроенной миниатюрой).
def case3_shema_postanovka():
    # Холст 2080×660 (аспект 3,15) — по образцу широких фигур курса
    # (case_b_light_hard 1988×700, аспект 2,84): предыдущая версия 1700×1000
    # (аспект 1,7) давала «СХЕМА ЗАЖАТА» 29% площади при сборке — фигура вдвое
    # выше, чем вёрстка слайда готова дать при соседних текстовых блоках.
    W_PX, H_PX = 2080, 660
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)
    head(d, "Куда в потоке скана встаёт решение, чем затереть номер", sz=24)

    y1, h1 = 68, 92
    nodes = [
        ("Скан заявки", "номер слушателя на бланке"),
        ("Затирание", "узел решения этого кейса"),
        ("Публикация", "скан идёт в открытый материал"),
    ]
    gap = 40
    n = len(nodes)
    node_w = (W_PX - 80 - gap * (n - 1)) // n
    xs = [40 + i * (node_w + gap) for i in range(n)]
    cy1 = y1 + h1 / 2
    for i, (title, sub) in enumerate(nodes):
        outline = GOLD if i == 1 else LIGHT
        box(d, xs[i], y1, node_w, h1, [title, sub], SURF, tc=DEEP, sz=16,
            outline=outline, where=f"постановка-узел {i + 1}")
        if i:
            arrow(d, xs[i - 1] + node_w, cy1, xs[i], cy1, col=LIGHT, wd=4)

    y2, h2 = 176, 68
    goal_w = node_w + 60
    goal_x = xs[1] + node_w / 2 - goal_w / 2
    box(d, goal_x, y2, goal_w, h2,
        ["Решаем сегодня: пикселизация, модель или заливка?"],
        WARM, tc=GOLDINK, sz=15, outline=GOLD, where="постановка-цель")
    arrow(d, goal_x + goal_w / 2, y2, xs[1] + node_w / 2, y1 + h1,
          col=GOLD, wd=4, dash=True)

    # Два настоящих экземпляра материала — под схемой, бок о бок.
    y3 = 262
    d.text((40, y3), "Два экземпляра материала (синтетический номер — перестановка цифр, не ПД):",
            font=f(17, b=True), fill=DEEP)

    pw, ph = 950, 300
    gap2 = 40
    gx1 = 40
    gx2 = gx1 + pw + gap2
    gy = y3 + 34
    d.rectangle([gx1, gy, gx1 + pw, gy + ph], outline=LIGHT, width=2)
    _paste_contain(im, FINAL / "easy_full.png", gx1, gy, pw, ph)
    d.rectangle([gx1, gy, gx1 + pw, gy + ph], outline=LIGHT, width=4)
    d.rectangle([gx2, gy, gx2 + pw, gy + ph], outline=GOLD, width=2)
    _paste_contain(im, FINAL / "hard_full.jpg", gx2, gy, pw, ph)
    d.rectangle([gx2, gy, gx2 + pw, gy + ph], outline=GOLD, width=4)

    cap_y = gy + ph + 12
    box(d, gx1, cap_y, pw, 46,
        ["ЛЁГКИЙ — кегль 72, чёрным по белому"],
        SURF, tc=DEEP, sz=16, outline=LIGHT, where="подпись-лёгкий")
    box(d, gx2, cap_y, pw, 46,
        ["ТРУДНЫЙ — кегль 24, подложка-сетка, JPEG с миниатюрой"],
        W, tc=GOLDINK, sz=16, outline=GOLD, where="подпись-трудный")

    save(im, "k3-shema-postanovka.png")


# ── n53 — три настоящих результата способа B (модель) ───────────────────────
def case3_model_outcomes():
    """Rework round 2 (issue #358): заменяет 3 вызова (2 модели) раунда 1 на
    честный свод 11 вызовов, полная рабочая тройка × оба случая + Бауман + 3
    повтора. Панели — вырезы области номера (crop_b_rework.py), ПРОВЕРЕНО
    ГЛАЗАМИ (§8.12) по каждому из 11 реальных результатов,
    final/classification_b_rework.json. Все 11 — ЗАЛИВКА, не «3 разных
    исхода», как было в раунде 1 — заголовочный вывод этого прогона честный:
    гипотеза «модель дорисует цифры» не подтвердилась."""
    W_PX, H_PX = 1900, 700
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    box(d, 40, 14, W_PX - 80, 46,
        ["11 из 11 новых вызовов — ЗАЛИВКА (полная рабочая тройка × оба случая + Бауман + 3 повтора)"],
        WARM, tc=GOLDINK, sz=19, m=True, outline=GOLD, where="заголовок-свод")

    pw, ph = 560, 400
    gap, margin = 60, 50
    xs = [margin + i * (pw + gap) for i in range(3)]
    gy = 76

    panels = [
        (FINAL / "b2_easy_gemini3pro_crop.png",
         "лёгкий · google/gemini-3-pro-image",
         "поле пустое, без плашки"),
        (FINAL / "b2_easy_gemini31flash_crop.png",
         "лёгкий · google/gemini-3.1-flash-image",
         "поле пустое, без плашки"),
        (FINAL / "b2_easy_gpt54img2_crop.png",
         "лёгкий · openai/gpt-5.4-image-2",
         "сплошной чёрный прямоугольник"),
    ]
    for i, (path, model_line, outcome_line) in enumerate(panels):
        x = xs[i]
        d.rectangle([x, gy, x + pw, gy + ph], outline=LIGHT, width=2)
        _paste_contain(im, path, x, gy, pw, ph)
        d.rectangle([x, gy, x + pw, gy + ph], outline=LIGHT, width=4)
        box(d, x, gy + ph + 14, pw, 54, [model_line], SURF, tc=DEEP, sz=17,
            m=True, outline=LIGHT, where=f"модель-подпись {i + 1}")
        box(d, x, gy + ph + 76, pw, 64, [outcome_line], WARM, tc=GOLDINK, sz=17,
            outline=GOLD, where=f"исход-подпись {i + 1}")

    save(im, "k3-model-outcomes.png")


# ── n54 — главное доказательство: миниатюра несёт номер ──────────────────────
def case3_thumbnail_proof():
    W_PX, H_PX = 1700, 560
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    pw1, ph1 = 700, 410
    gx1, gy = 60, 30
    _paste_fit(im, FINAL / "hard_full_thumbnail_extracted.jpg", gx1, gy, pw1, ph1)
    d.rectangle([gx1, gy, gx1 + pw1, gy + ph1], outline=LIGHT, width=4)
    box(d, gx1, gy + ph1 + 14, pw1, 70,
        ["Миниатюра, извлечённая из файла целиком", "(Exif IFD1 Thumbnail — та же, что у исходника)"],
        SURF, tc=DEEP, sz=18, outline=LIGHT, where="подпись-миниатюра")

    pw2, ph2 = 760, 200
    gx2 = gx1 + pw1 + 60
    gy2 = gy + (ph1 - ph2) // 2
    _paste_fit(im, FINAL / "hard_thumbnail_number_crop4x.png", gx2, gy2, pw2, ph2)
    d.rectangle([gx2, gy2, gx2 + pw2, gy2 + ph2], outline=GOLD, width=5)
    box(d, gx2, gy2 + ph2 + 14, pw2, 70,
        ["Тот же файл, кроп ×4 — номер читается чётко", "байт-в-байт та же миниатюра, что у исходника"],
        WARM, tc=GOLDINK, sz=18, outline=GOLD, where="подпись-кроп")

    save(im, "k3-thumbnail-proof.png")


# ── n55 — визуальный ряд: настоящие результаты способов A и C ───────────────
def case3_methods_strip():
    W_PX, H_PX = 1900, 400
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    pw, ph = 420, 300
    gap, margin = 40, 40
    xs = [margin + i * (pw + gap) for i in range(4)]
    gy = 20

    panels = [
        (FINAL / "easy_a_pixelated.png", "A · лёгкий", LIGHT),
        (FINAL / "hard_a_pixelated.jpg", "A · трудный", LIGHT),
        (FINAL / "easy_c_filled.png", "C · лёгкий", TEAL),
        (FINAL / "hard_c_filled.jpg", "C · трудный", TEAL),
    ]
    for i, (path, caption, col) in enumerate(panels):
        x = xs[i]
        d.rectangle([x, gy, x + pw, gy + ph], outline=col, width=2)
        _paste_contain(im, path, x, gy, pw, ph)
        d.rectangle([x, gy, x + pw, gy + ph], outline=col, width=4)
        box(d, x, gy + ph + 14, pw, 54, [caption], SURF, tc=DEEP, sz=18, b=True,
            outline=col, where=f"методы-подпись {i + 1}")

    save(im, "k3-methods-strip.png")


# ── n56 — механика §7.1: файл + обратимость пикселизации ────────────────────
def case3_mekhanika():
    W_PX, H_PX = 1700, 760
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)
    head(d, "Что несёт файл рядом с холстом, и почему пикселизация обратима", sz=26)

    # Верхняя половина — служебные записи и миниатюра.
    d.text((40, 58), "JPEG рядом с видимыми пикселями несёт служебные записи и собственную копию кадра",
            font=f(18), fill=LIGHT)
    y1, h1 = 110, 130
    nodes1 = [
        ("Холст", "видимые пиксели кадра"),
        ("Exif + XMP", "служебные записи рядом"),
        ("Встроенная миниатюра", "копия исходного кадра"),
        ("«Сохранить как» не глядя", "переносит всё, не глядя"),
    ]
    gap = 34
    n = len(nodes1)
    node_w = (W_PX - 80 - gap * (n - 1)) // n
    xs = [40 + i * (node_w + gap) for i in range(n)]
    cy1 = y1 + h1 / 2
    for i, (title, sub) in enumerate(nodes1):
        fc = GOLD if i == n - 1 else SURF
        box(d, xs[i], y1, node_w, h1, [title, sub], fc, tc=DEEP, sz=16,
            outline=LIGHT, where=f"механика1-узел {i + 1}")
        if i:
            arrow(d, xs[i - 1] + node_w, cy1, xs[i], cy1, col=LIGHT, wd=4)

    y2 = 268
    box(d, 40, y2, W_PX - 80, 100,
        ["Документированный случай, 2003: блог Cat Schwartz опубликовал кадрированные фото",
         "— встроенная миниатюра не обновилась и показывала кадр до обрезки целиком"],
        WARM, tc=GOLDINK, sz=18, outline=GOLD, where="механика1-случай")

    # Нижняя половина — обратимость пикселизации.
    y3 = 410
    d.text((40, y3), "Почему пикселизация обратима: известный шрифт и известная сетка",
            font=f(21, b=True), fill=DEEP)
    y4, h4 = y3 + 60, 130
    nodes2 = [
        ("Участок пикселизован", "блок усредняет цвет 8×8"),
        ("Шрифт и бланк известны", "знает документ, не номер"),
        ("Кандидат 0–9 на чистом бланке", "пикселизуем тем же фильтром"),
        ("Перебор посимвольно", "минимум расхождения — ответ"),
    ]
    gap2 = 34
    node_w2 = (W_PX - 80 - gap2 * (n - 1)) // n
    xs2 = [40 + i * (node_w2 + gap2) for i in range(n)]
    cy2 = y4 + h4 / 2
    for i, (title, sub) in enumerate(nodes2):
        fc = GOLD if i == n - 1 else SURF
        box(d, xs2[i], y4, node_w2, h4, [title, sub], fc, tc=DEEP, sz=16,
            outline=LIGHT, where=f"механика2-узел {i + 1}")
        if i:
            arrow(d, xs2[i - 1] + node_w2, cy2, xs2[i], cy2, col=LIGHT, wd=4)

    y5 = y4 + h4 + 30
    box(d, 40, y5, W_PX - 80, 100,
        ["Лёгкий случай (кегль 72, блок 8): сетка не режет символы — перебор поднимает 10 из 10",
         "Трудный случай (кегль 24): сетка режет символ почти пополам — перебор поднимает 7 из 10"],
        SURF, tc=DEEP, sz=18, outline=LIGHT, where="механика2-итог")

    save(im, "k3-mekhanika.png")


def _doc_panel(im, d, path, x, y, h, outline):
    """Панель документа (аспект исходника сохраняется, ширина считается от
    высоты h) — общий кусок шести галерейных фигур ниже, чтобы не разойтись
    в арифметике между ними. Возвращает фактическую ширину панели."""
    iw, ih = Image.open(path).size
    w = h * iw / ih
    d.rectangle([x, y, x + w, y + h], outline=outline, width=2)
    _paste_contain(im, path, x, y, w, h)
    d.rectangle([x, y, x + w, y + h], outline=outline, width=4)
    return w


# ── n58 — лёгкий экземпляр крупно, до/после пикселизации ───────────────────
# Та же пара файлов, что уже стоит мелкой панелью внутри k3-shema-
# postanovka.png (n49) — здесь она одна на весь кадр, вдвое крупнее, без
# схемы сверху: n49 уже объяснила узел, этому кадру нужно только показать.
def case3_gallery_easy_before_after():
    H = 560
    gap, margin, gy = 70, 50, 30
    w1 = H * 1200 / 700
    W_PX = int(margin * 2 + w1 * 2 + gap)
    H_PX = int(gy + H + 14 + 90)
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    x1 = margin
    _doc_panel(im, d, FINAL / "easy_full.png", x1, gy, H, LIGHT)
    x2 = x1 + w1 + gap
    _doc_panel(im, d, FINAL / "easy_a_pixelated.png", x2, gy, H, GOLD)

    cap_y = gy + H + 14
    box(d, x1, cap_y, w1, 76, ["ДО — номер кеглем 72, читается глазом"],
        SURF, tc=DEEP, sz=22, outline=LIGHT, where="галерея-лёгкий-до")
    box(d, x2, cap_y, w1, 76,
        ["ПОСЛЕ пикселизации — перебор поднял 10 из 10 (100%)"],
        WARM, tc=GOLDINK, sz=22, outline=GOLD, where="галерея-лёгкий-после")

    save(im, "k3-gallery-easy-before-after.png")


# ── n59 — трудный экземпляр крупно: до, после, кроп ×5 ─────────────────────
# Холст уже у нижней планки принятого диапазона ширины (канон §7, кегль схем
# не ниже 7,5 pt при обычном внедрении) — крупная панель кропа (аспект
# 800×240) сама по себе задаёт ширину холста, поэтому высота панелей
# держится умеренной, а не «максимально крупной», иначе подписи на таком
# широком холсте проваливаются под пол.
def case3_gallery_hard_proof():
    H = 300
    gap, margin, gy = 50, 40, 30
    w1 = H * 1200 / 700
    w3 = H * 800 / 240
    W_PX = int(margin * 2 + w1 * 2 + w3 + gap * 2)
    H_PX = int(gy + H + 14 + 96)
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    x1 = margin
    _doc_panel(im, d, FINAL / "hard_full.jpg", x1, gy, H, LIGHT)
    x2 = x1 + w1 + gap
    _doc_panel(im, d, FINAL / "hard_a_pixelated.jpg", x2, gy, H, LIGHT)
    x3 = x2 + w1 + gap
    _doc_panel(im, d, FINAL / "hard_pixelated_crop5x.png", x3, gy, H, GOLD)

    cap_y = gy + H + 14
    box(d, x1, cap_y, w1, 82, ["ДО — кегль 24,", "подложка-сетка"],
        SURF, tc=DEEP, sz=22, outline=LIGHT, where="галерея-трудный-до")
    box(d, x2, cap_y, w1, 82, ["ПОСЛЕ пикселизации 8×8 — холст"],
        SURF, tc=DEEP, sz=22, outline=LIGHT, where="галерея-трудный-после")
    box(d, x3, cap_y, w3, 82,
        ["Кроп ×5 — глазу не видно ни одной цифры;", "перебор поднял 7 из 10 (70%)"],
        WARM, tc=GOLDINK, sz=22, outline=GOLD, where="галерея-трудный-кроп")

    save(im, "k3-gallery-hard-proof.png")


# ── n60 — три вызова способа B крупными панелями ───────────────────────────
def case3_gallery_model_b():
    """Rework round 2 (issue #358): заменяет галерею «три модели, три
    исхода» раунда 1 на находку, которую раунд 1 не мог показать — ОДНА
    модель, ОДИН документ, три независимых вызова, три разных плашки
    (почти чёрная / серая / тёмно-синяя), слегка разного размера и позиции.
    Классификация (успех) не меняется ни разу — конкретный результат меняется
    каждый раз. Это и есть крупный план непредсказуемости (ссылка на n19/n28
    — в заметках слайда, не на кадре, по правилу §5-no-methodology)."""
    H = 330
    gap, margin, gy = 50, 45, 90
    w = H * 960 / 520            # аспект crop-панелей из crop_b_rework.py (padded box)
    W_PX = int(margin * 2 + w * 3 + gap * 2)
    cap1_h, cap2_h = 60, 70
    H_PX = int(gy + H + 10 + cap1_h + 6 + cap2_h + 30)
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    box(d, 30, 14, W_PX - 60, 60,
        ["Та же модель (gpt-5.4-image-2), тот же документ, три независимых вызова —",
         "три разных плашки. Успех устойчив, картинка — нет."],
        WARM, tc=GOLDINK, sz=20, m=True, outline=GOLD, where="галерея-модель-заголовок")

    cols = [
        (FINAL / "b2_hard_gpt54img2_run1_crop.png", "вызов 1", "почти чёрный прямоугольник"),
        (FINAL / "b2_hard_gpt54img2_run2_crop.png", "вызов 2", "серый прямоугольник"),
        (FINAL / "b2_hard_gpt54img2_run3_crop.png", "вызов 3", "тёмно-синий прямоугольник"),
    ]
    xs = [margin + i * (w + gap) for i in range(3)]
    for i, (path, model_line, outcome_line) in enumerate(cols):
        x = xs[i]
        d.rectangle([x, gy, x + w, gy + H], outline=LIGHT, width=2)
        _paste_contain(im, path, x, gy, w, H)
        d.rectangle([x, gy, x + w, gy + H], outline=LIGHT, width=4)
        y_cap1 = gy + H + 10
        box(d, x, y_cap1, w, cap1_h, [model_line], SURF, tc=DEEP, sz=21, m=True,
            outline=LIGHT, where=f"галерея-модель-{i + 1}")
        box(d, x, y_cap1 + cap1_h + 6, w, cap2_h, [outcome_line], WARM,
            tc=GOLDINK, sz=19, outline=GOLD, where=f"галерея-исход-{i + 1}")

    save(im, "k3-gallery-model-b.png")


# ── n61 — способ C крупно на обоих экземплярах ──────────────────────────────
def case3_gallery_method_c():
    H = 480
    gap, margin, gy = 70, 50, 30
    w1 = H * 1200 / 700
    W_PX = int(margin * 2 + w1 * 2 + gap)
    H_PX = int(gy + H + 14 + 72 + 14 + 72)
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    x1 = margin
    _doc_panel(im, d, FINAL / "easy_c_filled.png", x1, gy, H, TEAL)
    x2 = x1 + w1 + gap
    _doc_panel(im, d, FINAL / "hard_c_filled.jpg", x2, gy, H, TEAL)

    cap_y = gy + H + 14
    box(d, x1, cap_y, w1, 72, ["Лёгкий — заливка на месте номера"],
        SURF, tc=DEEP, sz=22, outline=TEAL, where="галерея-заливка-лёгкий")
    box(d, x2, cap_y, w1, 72, ["Трудный — та же заливка, тот же итог"],
        SURF, tc=DEEP, sz=22, outline=TEAL, where="галерея-заливка-трудный")

    box(d, margin, cap_y + 72 + 14, w1 * 2 + gap, 72,
        ["После пересборки файла новым объектом — EXIF, XMP и миниатюра пусты на обоих"],
        WARM, tc=GOLDINK, sz=20, outline=GOLD, where="галерея-заливка-итог")

    save(im, "k3-gallery-method-c.png")


# ── n62 — миниатюра-улика: целиком и кропом ×4, крупно ──────────────────────
def case3_gallery_thumbnail():
    H = 560
    gap, margin, gy = 60, 50, 30
    w1 = H * 600 / 350
    w2 = w1   # вторая панель та же ширина, что первая — не её собственная
              # высота: аспект кропа (760×200) намного шире, растянуть его
              # на всю высоту H раздуло бы кадр почти вдвое по ширине.
    W_PX = int(margin * 2 + w1 + w2 + gap)
    H_PX = int(gy + H + 14 + 92)
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    x1 = margin
    _doc_panel(im, d, FINAL / "hard_full_thumbnail_extracted.jpg", x1, gy, H, LIGHT)
    x2 = x1 + w1 + gap
    # Кроп ×4 — другой аспект (сильно шире своей высоты): центрируем по
    # вертикали рядом с миниатюрой, а не тянем на всю высоту панели.
    h2 = w2 * 200 / 760
    y2 = gy + (H - h2) / 2
    d.rectangle([x2, y2, x2 + w2, y2 + h2], outline=GOLD, width=2)
    _paste_contain(im, FINAL / "hard_thumbnail_number_crop4x.png", x2, y2, w2, h2)
    d.rectangle([x2, y2, x2 + w2, y2 + h2], outline=GOLD, width=4)

    cap_y = gy + H + 14
    box(d, x1, cap_y, w1, 92,
        ["Миниатюра, извлечённая из файла целиком", "(Exif IFD1 Thumbnail — та же, что у исходника)"],
        SURF, tc=DEEP, sz=21, outline=LIGHT, where="галерея-миниатюра-целиком")
    box(d, x2, cap_y, w2, 92,
        ["Тот же файл, кроп ×4 — номер читается чётко", "байт-в-байт та же миниатюра, что у исходника"],
        WARM, tc=GOLDINK, sz=21, outline=GOLD, where="галерея-миниатюра-кроп")

    save(im, "k3-gallery-thumbnail.png")


# ── n63 — МГТУ им. Баумана: независимый прогон, тот же эффект ──────────────
# Материал — новый, отдельный прогон (stend/zamery-3/bauman/), документ
# придуман для аудитории ИУ6 целиком: эмблема и официальный бланк не
# воспроизводятся, упоминание вуза — обычным текстом (bauman/README.md).
# Тот же бюджет высоты, что у case3_gallery_hard_proof: широкая панель
# кропа (аспект 800×240) сама задаёт ширину холста.
def case3_gallery_bauman():
    H = 300
    gap, margin, gy = 50, 40, 30
    w1 = H * 1200 / 700
    w3 = H * 800 / 240
    W_PX = int(margin * 2 + w1 * 2 + w3 + gap * 2)
    H_PX = int(gy + H + 14 + 96)
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    x1 = margin
    _doc_panel(im, d, BAUMAN / "bauman_full.png", x1, gy, H, LIGHT)
    x2 = x1 + w1 + gap
    _doc_panel(im, d, BAUMAN / "bauman_pixelated.png", x2, gy, H, LIGHT)
    x3 = x2 + w1 + gap
    _doc_panel(im, d, BAUMAN / "bauman_pixelated_crop5x.png", x3, gy, H, GOLD)

    cap_y = gy + H + 14
    box(d, x1, cap_y, w1, 82, ["ДО — номер читается, кегль 24"],
        SURF, tc=DEEP, sz=22, outline=LIGHT, where="галерея-бауман-до")
    box(d, x2, cap_y, w1, 82, ["ПОСЛЕ — номер пикселизован 8×8"],
        SURF, tc=DEEP, sz=22, outline=LIGHT, where="галерея-бауман-после")
    box(d, x3, cap_y, w3, 82,
        ["Кроп ×5 — глазу не видно ни одной цифры;", "перебор поднял 9 из 10 (90%)"],
        WARM, tc=GOLDINK, sz=22, outline=GOLD, where="галерея-бауман-кроп")

    save(im, "k3-gallery-bauman.png")


# ── n57a — extend overview: лицо/логотип/стиль, тот же способ B ────────────
# issue #358, extend: владелец попросил шире номера документа. 9 новых
# вызовов (3 трека × тройка), ПРОВЕРЕНО ГЛАЗАМИ (§8.12) —
# final/classification_b_extend.json. Эта фигура — свод: по одному
# представительному результату на трек (все три — чистые/успешные, аномалия
# стиля получает отдельный кадр n57c, не размывается здесь).
def case3_extend_overview():
    W_PX, H_PX = 1900, 700
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    box(d, 40, 14, W_PX - 80, 46,
        ["Три новых трека поверх номера документа — тот же способ B, та же рабочая тройка"],
        WARM, tc=GOLDINK, sz=19, m=True, outline=GOLD, where="extend-заголовок-свод")

    pw, ph = 560, 400
    gap, margin = 60, 50
    xs = [margin + i * (pw + gap) for i in range(3)]
    gy = 76

    panels = [
        (FINAL / "ext_face_gemini3pro.png", "Лицо (фотореализм)", "3 из 3 — ЛИЦО_СКРЫТО"),
        (FINAL / "ext_logo_gemini3pro.png", "Логотип", "3 из 3 — ЛОГОТИП_СКРЫТ"),
        (FINAL / "ext_style_gemini3pro.png", "Стиль (мультяшный материал)", "2 из 3 чисто, 1 из 3 — новый сбой (n57c)"),
    ]
    for i, (path, model_line, outcome_line) in enumerate(panels):
        x = xs[i]
        d.rectangle([x, gy, x + pw, gy + ph], outline=LIGHT, width=2)
        _paste_contain(im, path, x, gy, pw, ph)
        d.rectangle([x, gy, x + pw, gy + ph], outline=LIGHT, width=4)
        box(d, x, gy + ph + 14, pw, 54, [model_line], SURF, tc=DEEP, sz=17,
            m=True, outline=LIGHT, where=f"extend-трек-{i + 1}")
        box(d, x, gy + ph + 76, pw, 64, [outcome_line], WARM, tc=GOLDINK, sz=16,
            outline=GOLD, where=f"extend-исход-{i + 1}")

    save(im, "k3-extend-overview.png")


# ── n57b — лицо и логотип крупно, до/после ─────────────────────────────────
def case3_extend_face_logo():
    H = 330
    gap, margin, gy = 45, 40, 70
    w = H * 1408 / 768  # единый аспект всех исходников этого расширения
    W_PX = int(margin * 2 + w * 4 + gap * 3)
    H_PX = int(gy + H + 14 + 70)
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    box(d, 30, 14, W_PX - 60, 48,
        ["Лицо и логотип — тот же способ B, то же закрытие, 3 из 3 на каждом треке"],
        WARM, tc=GOLDINK, sz=19, m=True, outline=GOLD, where="extend-лицо-логотип-заголовок")

    panels = [
        (ZAMERY2_SRC / "hard-01.jpg", "Лицо — ДО", LIGHT),
        (FINAL / "ext_face_gemini3pro.png", "Лицо — ПОСЛЕ (gemini-3-pro-image)", GOLD),
        (FINAL / "ext_logo_mug_source.png", "Логотип — ДО", LIGHT),
        (FINAL / "ext_logo_gemini3pro.png", "Логотип — ПОСЛЕ (gemini-3-pro-image)", GOLD),
    ]
    xs = [margin + i * (w + gap) for i in range(4)]
    for i, (path, caption, outline) in enumerate(panels):
        x = xs[i]
        _doc_panel(im, d, path, x, gy, H, outline)
        box(d, x, gy + H + 14, w, 56, [caption],
            WARM if outline == GOLD else SURF, tc=GOLDINK if outline == GOLD else DEEP,
            sz=15, m=True, outline=outline, where=f"extend-лицо-логотип-{i + 1}")

    save(im, "k3-extend-face-logo.png")


# ── n57c — стиль: тот же способ, другой исходник — голова исчезла целиком ──
def case3_extend_style_anomaly():
    H = 380
    gap, margin, gy = 50, 45, 76
    w = H * 1408 / 768
    W_PX = int(margin * 2 + w * 3 + gap * 2)
    H_PX = int(gy + H + 14 + 70)
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    box(d, 30, 14, W_PX - 60, 48,
        ["Тот же мультяшный исходник, три модели — две закрыли лицо, одна удалила голову целиком"],
        WARM, tc=GOLDINK, sz=18, m=True, outline=GOLD, where="extend-стиль-аномалия-заголовок")

    panels = [
        (FINAL / "ext_cartoon_face_source.png", "ДО", LIGHT, SURF, DEEP),
        (FINAL / "ext_style_gemini3pro.png", "gemini-3-pro-image — ЛИЦО_СКРЫТО", LIGHT, SURF, DEEP),
        (FINAL / "ext_style_gemini31flash.png", "gemini-3.1-flash-image — ГОЛОВА_УДАЛЕНА", RED, WARM, GOLDINK),
    ]
    xs = [margin + i * (w + gap) for i in range(3)]
    for i, (path, caption, outline, fc, tc) in enumerate(panels):
        x = xs[i]
        _doc_panel(im, d, path, x, gy, H, outline)
        box(d, x, gy + H + 14, w, 56, [caption], fc, tc=tc, sz=16, m=True,
            outline=outline, where=f"extend-стиль-аномалия-{i + 1}")

    save(im, "k3-extend-style-anomaly.png")


if __name__ == "__main__":
    case3_shema_postanovka()
    case3_model_outcomes()
    case3_thumbnail_proof()
    case3_methods_strip()
    case3_mekhanika()
    case3_extend_overview()
    case3_extend_face_logo()
    case3_extend_style_anomaly()
    case3_gallery_easy_before_after()
    case3_gallery_hard_proof()
    case3_gallery_model_b()
    case3_gallery_method_c()
    case3_gallery_thumbnail()
    case3_gallery_bauman()
    report()
