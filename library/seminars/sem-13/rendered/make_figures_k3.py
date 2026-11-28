#!/usr/bin/env python3
"""Программные схемы и фотокомпозиты Кейса 3 Семинара 13 («Затирание
чувствительного» — скан заявки, пикселизация, модель, заливка).

Источники чисел и фактов — `research/kejs-3-experiment.md` (связный отчёт)
и `stend/zamery-3/README.md` (методика запуска); сырьё и куратированные
картинки — `stend/zamery-3/final/` (закоммичено сознательно, не `raw/`).

Инфраструктура и палитра — общий тулкит `tools/seminar-build/fig_toolkit.py`
(canon `tools/seminar-production/README.md` §7). Эта рисовалка обслуживает
только слайды Кейса 3 (`slides/n32-n42`) — слайды других кейсов этого же
занятия пишут параллельные сессии своими рисовалками, этот файл их не
трогает.

Пять фигур:

    k3-shema-postanovka.png    n34 — схема С1 (скан → затирание → публикация)
                                 + два настоящих экземпляра материала
                                 (лёгкий/трудный случай) с подписями.
    k3-model-outcomes.png      n38 — три настоящих результата способа B
                                 (модель): чёрная плашка / «мозаика» / пустое
                                 поле — с именем модели и исходом под каждым.
    k3-thumbnail-proof.png     n39 — главное доказательство: извлечённая
                                 миниатюра файла целиком + тот же файл кропом
                                 ×4, где номер читается чётко.
    k3-methods-strip.png       n40 — визуальный ряд настоящих результатов
                                 способов A и C (лёгкий/трудный) рядом со
                                 сравнительной таблицей.
    k3-mekhanika.png           n41 — механика §7.1: что несёт JPEG рядом с
                                 холстом (служебные записи + миниатюра) и
                                 почему пикселизация обратима перебором.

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


# ── n34 — схема постановки (С1) + два экземпляра материала ──────────────────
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


# ── n38 — три настоящих результата способа B (модель) ───────────────────────
def case3_model_outcomes():
    W_PX, H_PX = 1900, 620
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    pw, ph = 560, 420
    gap, margin = 60, 50
    xs = [margin + i * (pw + gap) for i in range(3)]
    gy = 30

    # ПРОВЕРЕНО ГЛАЗАМИ по самим PNG (§8.12 — число/описание не публикуется
    # без сверки с картинкой): `b_easy_google_gemini-3.1-flash-image.png`
    # показывает ПУСТОЕ поле (ни одного тёмного пикселя ниже подписи поля),
    # не «сплошную чёрную плашку», как написано в kejs-3-experiment.md §4 —
    # расхождение названо в отчёте сессии, не скрыто молчаливой правкой.
    panels = [
        (FINAL / "b_easy_google_gemini-3.1-flash-image.png",
         "лёгкий · google/gemini-3.1-flash-image",
         "поле пустое, без плашки"),
        (FINAL / "b_easy_gpt_mosaic_crop2x.png",
         "лёгкий · openai/gpt-5.4-image-2",
         "«мозаика» — нарисованный шум, не пикселизация"),
        (FINAL / "b_hard_google_gemini-3.1-flash-image.png",
         "трудный · google/gemini-3.1-flash-image",
         "номер убран, поле пустое"),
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


# ── n39 — главное доказательство: миниатюра несёт номер ──────────────────────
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


# ── n40 — визуальный ряд: настоящие результаты способов A и C ───────────────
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


# ── n41 — механика §7.1: файл + обратимость пикселизации ────────────────────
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


if __name__ == "__main__":
    case3_shema_postanovka()
    case3_model_outcomes()
    case3_thumbnail_proof()
    case3_methods_strip()
    case3_mekhanika()
    report()
