#!/usr/bin/env python3
"""Программные схемы и фотокомпозиты Кейса 2 Семинара 13 («Правка фотографии:
инструкция, маска или операция»). Тулкит — общий `tools/seminar-build/
fig_toolkit.py` (canon `tools/seminar-production/README.md` §7), по образцу
`make_figures_a.py`/`make_figures_B.py` Семинара 12 — та же рисовалка
обслуживает только слайды Кейса 2 (`slides/n23-n38`); слайды других кейсов
этого занятия пишут параллельные сессии своими рисовалками, этот файл их
не трогает.

Семь фигур:

    k2-postanovka.png    n25 — схема С1 (исходник → [пунктир: правка] → анонс)
                          + полоса из 10 НАСТОЯЩИХ исходников замера (5 лёгких,
                          5 трудных), подписанных тегом файла.
    k2-a-litso-tekst.png n30 — трудный кадр hard-01: лицо и табличка «ВЫХОД 2»
                          на источнике и после правки всеми тремя моделями
                          варианта A. НАСТОЯЩИЕ вырезки, не иллюстрация.
    k2-nevosproizvodimost-stseny.png
                          n28 (issue #358, вставка между n27 и n29) — повтор
                          того же замера между раундом 2 (`raw/source/`,
                          транслит) и раундом 3 (`raw/source-v2/`, кириллица):
                          hard-01 меняет пол/одежду/фон персонажа целиком, хотя
                          промт их не называл ни в одной версии; hard-05 на
                          раунде 3 получает незапрошенную вторую, частично
                          обрезанную голову (обведена красным) — к смене языка
                          таблички это не относится. НАСТОЯЩИЕ полные кадры из
                          обеих версий раунда, не кроп и не иллюстрация.
    k2-artefakty.png     n32 — ГЛАВНОЕ доказательство кейса: два подтверждённых
                          случая, когда вариант B (склейка) придумал содержимое,
                          которого не было в исходнике (hard-02 — выдуманная
                          карточка «Q3 Project Goals», hard-05 — выдуманная
                          вывеска «OPEN Daily 7AM-5PM» + миниатюрное лицо).
                          (issue #358 rework2: кириллические исходники —
                          конкретные кадры/содержимое находки сменились
                          относительно первого прогона, см. README-rework2.md)
    k2-shvy.png          n33 — шов склейки B (модель) рядом со швом операции C
                          (без модели) — геометрический дефект области виден
                          в обоих, резче у B.
    k2-tsepochka.png     n34 — цепочка из пяти правок, трудный кадр hard-01:
                          лицо и табличка на шаге 1 и на шаге 5.
    k2-mehanika.png      n36 — три механики одного кейса: инструкция на весь
                          кадр (кодирование → расшумление холста целиком →
                          декодер), склейка по маске (вне региона — те же
                          байты), накопление искажений (кривая SSIM по шагам).

Все фото — настоящие выходы прогонов `stend/zamery-2/` (правило курса
no-mock-fallbacks); схемных иллюстраций людей/лиц здесь нет, кроме
сгенерированных стендом ПД-нейтральных персонажей (см. zamery-2/README.md).

Запуск (из своей папки):

    cd library/seminars/sem-13/rendered
    python3 make_figures_k2.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "seminar-build"))
from fig_toolkit import *  # noqa: F401,F403

HERE = Path(__file__).resolve().parent                      # .../sem-13/rendered
ZAMERY2 = HERE.parent / "stend" / "zamery-2"
# issue #358 (rework2): транслит на табличках заменён кириллицей, весь замер пересчитан
# независимо — фигуры строятся на НОВОМ материале (raw/*-v2/), см. ZAMERY2/README-rework2.md
CROPS = ZAMERY2 / "raw" / "crops-v2"
RESULTS = ZAMERY2 / "raw" / "results-v2"
SOURCE = ZAMERY2 / "raw" / "source-v2"
# issue #358 (n28): раунд 2 (транслит на табличках) — тот же замер, ДО
# честного пересчёта на кириллицу. Нужен не для сравнения вариантов A/B/C
# (это всегда SOURCE, раунд 3), а для показа того, что сама сцена между
# раундами не воспроизвелась — находка из tasks.json `_rework2_note`.
SOURCE_OLD = ZAMERY2 / "raw" / "source"


def _paste_cover(im, path, x, y, w, h):
    """Залить ячейку целиком — пропорции не те, обрезка по центру."""
    photo = Image.open(path).convert("RGB")
    pw, ph = photo.size
    scale = max(w / pw, h / ph)
    photo = photo.resize((int(pw * scale), int(ph * scale)))
    pw, ph = photo.size
    left, top = (pw - w) // 2, (ph - h) // 2
    photo = photo.crop((int(left), int(top), int(left + w), int(top + h)))
    im.paste(photo, (int(x), int(y)))


def _paste_contain(im, path, x, y, w, h, bg=W):
    """Вписать целиком, без обрезки — для вырезок, где важна каждая буква
    (таблички, бейджи): лучше поле вокруг, чем срезанное слово."""
    photo = Image.open(path).convert("RGB")
    pw, ph = photo.size
    scale = min(w / pw, h / ph)
    nw, nh = int(pw * scale), int(ph * scale)
    photo = photo.resize((nw, nh))
    px = x + (w - nw) // 2
    py = y + (h - nh) // 2
    im.paste(photo, (int(px), int(py)))


# ── n25: постановка + схема + материал ──────────────────────────────────────

def k2_postanovka():
    CW, CH = 1988, 500
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)

    y1, h1 = 20, 120
    bw1, bw2, bw3 = 420, 560, 420
    x1 = 60
    box(d, x1, y1, bw1, h1, ["Исходник кадра"], SURF, tc=DEEP, sz=24,
        outline=LIGHT, where="узел-исходник")
    x2 = x1 + bw1 + 70
    arrow(d, x1 + bw1, y1 + h1 / 2, x2, y1 + h1 / 2, col=LIGHT, wd=5)
    dashbox(d, x2, y1, bw2, h1, GOLD, width=4)
    clabel(d, x2 + bw2 / 2, y1 + h1 / 2 - 20, "Правка", 26, col=GOLDINK, b=True)
    clabel(d, x2 + bw2 / 2, y1 + h1 / 2 + 12, "инструкция · маска · операция", 17,
           col=GOLDINK)
    x3 = x2 + bw2 + 70
    arrow(d, x2 + bw2, y1 + h1 / 2, x3, y1 + h1 / 2, col=GOLD, wd=5, dash=True)
    box(d, x3, y1, bw3, h1, ["Анонс / публикация"], SOFT_GREY, tc=GREY_TX, sz=22,
        outline=GREY_FILL, where="узел-анонс")

    d.text((60, y1 + h1 + 22),
           "Материал замера: 10 исходников (gemini-3.1-flash-image, 1408×768) — "
           "область правки задана прямоугольником между лицом и текстом, до прогона",
           font=f(19), fill=DEEP)

    ty = y1 + h1 + 70
    tags = [f"light-{i:02d}" for i in range(1, 6)] + [f"hard-{i:02d}" for i in range(1, 6)]
    n = len(tags)
    margin, gap = 60, 16
    tw = (CW - 2 * margin - (n - 1) * gap) / n
    th = 190
    for i, tag in enumerate(tags):
        tx = margin + i * (tw + gap)
        _paste_cover(im, SOURCE / f"{tag}.jpg", tx, ty, tw, th)
        outline_col = LIGHT if tag.startswith("light") else GOLD
        d.rectangle([tx, ty, tx + tw, ty + th], outline=outline_col, width=4)
        clabel(d, tx + tw / 2, ty + th + 8, tag, 15, col=DEEP, b=True)

    mid_light = margin + 2 * (tw + gap) + tw / 2
    mid_hard = margin + 5 * (tw + gap) + 2 * (tw + gap) + tw / 2 - gap
    clabel(d, mid_light, ty - 26, "ЛЁГКИЕ — предмет на фоне", 18, col=LIGHT, b=True)
    clabel(d, mid_hard, ty - 26, "ТРУДНЫЕ — лицо + читаемый текст", 18, col=GOLDINK, b=True)

    save(im, "k2-postanovka.png")


# ── n30: лицо и текст, вариант A, трудный кадр hard-01 ──────────────────────

def k2_a_litso_tekst():
    CW, CH = 1960, 780
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((40, 16),
           "Трудный кадр hard-01 — источник и правка всех трёх моделей варианта A",
           font=f(24), fill=DEEP)

    cols = [
        ("источник", "source", GREY_FILL, GREY_TX),
        ("gemini-3-pro-image", "a-gemini3pro", LIGHT, DEEP),
        ("gemini-3.1-flash-image", "a-gemini31flash", LIGHT, DEEP),
        ("gpt-5.4-image-2", "a-gpt54img2", LIGHT, DEEP),
    ]
    margin, gap = 50, 30
    colw = (CW - 2 * margin - 3 * gap) / 4
    y0 = 70
    hdr_h = 46
    face_h = 320
    gap_rows = 30
    text_h = 270

    for i, (label, prefix, oc, tc) in enumerate(cols):
        cx = margin + i * (colw + gap)
        clabel(d, cx + colw / 2, y0, label, 17, col=tc, b=True, limit=colw - 10,
               where=f"заголовок-{prefix}")
        fy = y0 + hdr_h
        face_path = CROPS / f"{prefix}-hard-01-face.jpg"
        _paste_contain(im, face_path, cx, fy, colw, face_h)
        d.rectangle([cx, fy, cx + colw, fy + face_h], outline=oc, width=3)
        ty = fy + face_h + gap_rows
        text_path = CROPS / f"{prefix}-hard-01-text.jpg"
        _paste_contain(im, text_path, cx, ty, colw, text_h)
        d.rectangle([cx, ty, cx + colw, ty + text_h], outline=oc, width=3)

    d.text((margin, y0 + hdr_h - 30), "лицо", font=f(16, True), fill=MUTE)
    d.text((margin, y0 + hdr_h + face_h + gap_rows - 30), "табличка «ВЫХОД 2»",
           font=f(16, True), fill=MUTE)

    save(im, "k2-a-litso-tekst.png")


# ── n28: повтор промта между раундами — другая сцена, не только стиль ─────

def k2_nevosproizvodimost():
    """hard-01 и hard-05: раунд 2 (`SOURCE_OLD`, транслит на табличке) рядом
    с раундом 3 (`SOURCE`, кириллица) ТОГО ЖЕ промта. Единственная
    сознательная правка промта между раундами — язык надписи (`gen_sources.py`);
    пол/одежда/фон персонажа промт не называл ни разу ни в одной версии.
    hard-01 меняет персонажа целиком; hard-05 получает незапрошенную вторую,
    частично обрезанную голову — обведена красным, независимая находка
    (`tasks.json` `_rework2_note`, не связана со сменой языка таблички)."""
    CW, CH = 1988, 620
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((40, 14),
           "Тот же промт, перегенерированный заново — раунд 2 и раунд 3 одного замера",
           font=f(22), fill=DEEP)

    margin, gap = 60, 34
    n = 4
    colw = (CW - 2 * margin - (n - 1) * gap) / n
    y_case, y_round = 58, 86
    cellh = 300
    y_img = y_round + 30
    cap_y = y_img + cellh + 14
    cap_h = 150

    cols = [
        ("hard-01", "раунд 2 · транслит", SOURCE_OLD / "hard-01.jpg", LIGHT),
        ("hard-01", "раунд 3 · кириллица", SOURCE / "hard-01.jpg", GOLD),
        ("hard-05", "раунд 2 · транслит", SOURCE_OLD / "hard-05.jpg", LIGHT),
        ("hard-05", "раунд 3 · кириллица", SOURCE / "hard-05.jpg", GOLD),
    ]

    for i, (case, roundlabel, path, oc) in enumerate(cols):
        cx = margin + i * (colw + gap)
        if i % 2 == 0:
            clabel(d, cx + colw + gap / 2, y_case, case, 20, col=DEEP, b=True,
                   where=f"кейс-{case}")
        clabel(d, cx + colw / 2, y_round, roundlabel, 16, col=oc, b=True,
               limit=colw, where=f"раунд-{i}")
        _paste_contain(im, path, cx, y_img, colw, cellh)
        d.rectangle([cx, y_img, cx + colw, y_img + cellh], outline=oc, width=4)

    # Незапрошенная вторая голова на hard-05/раунд 3 (последняя колонка) —
    # та же letterbox-геометрия, что строит _paste_contain, повторена здесь,
    # чтобы рамка легла ровно на изображение, а не на поле вокруг него.
    pw, ph = Image.open(SOURCE / "hard-05.jpg").size
    scale = min(colw / pw, cellh / ph)
    nw, nh = pw * scale, ph * scale
    x4 = margin + 3 * (colw + gap)
    px, py = x4 + (colw - nw) / 2, y_img + (cellh - nh) / 2
    fx1, fy1, fx2, fy2 = 0.47, 0.03, 0.74, 0.44  # доля кадра вокруг лишней головы
    rx1, ry1, rx2, ry2 = px + fx1 * nw, py + fy1 * nh, px + fx2 * nw, py + fy2 * nh
    d.rectangle([rx1, ry1, rx2, ry2], outline=RED, width=5)
    # Подпись лежит на фотографии (кирпичная стена, бутылки) — без собственной
    # плашки красный текст на таком фоне нечитаем. Белая капсула с полями даёт
    # контраст независимо от того, что под ней на конкретном кадре.
    lbl, lsz = "лишняя голова", 15
    lfo = f(lsz, True)
    ltw = d.textlength(lbl, font=lfo)
    lcx, lcy = (rx1 + rx2) / 2, ry2 + 8
    lpad_x, lpad_y = 10, 5
    d.rounded_rectangle(
        [lcx - ltw / 2 - lpad_x, lcy - lpad_y, lcx + ltw / 2 + lpad_x, lcy + lsz + lpad_y],
        radius=8, fill=W, outline=RED, width=2)
    clabel(d, lcx, lcy, lbl, lsz, col=RED, b=True)

    cap_w = colw * 2 + gap
    box(d, margin, cap_y, cap_w, cap_h,
        ["hard-01 — пол, одежда и фон поменялись целиком,",
         "хотя промт их не называл ни в одной из версий"],
        WARM, tc=GOLDINK, sz=19, outline=GOLD, where="подпись-hard01")
    x2 = margin + 2 * (colw + gap)
    box(d, x2, cap_y, cap_w, cap_h,
        ["hard-05 — незапрошенная вторая, частично",
         "обрезанная голова; не связано со сменой языка"],
        WARM, tc=GOLDINK, sz=19, outline=RED, where="подпись-hard05")

    save(im, "k2-nevosproizvodimost-stseny.png")


# ── n32: ГЛАВНЫЙ кадр — галлюцинация варианта B ─────────────────────────────

def k2_artefakty():
    CW, CH = 1988, 780
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((40, 14), "Вариант B — модель видит только вырезанный прямоугольник",
           font=f(22), fill=DEEP)

    margin, gap = 70, 60
    cellw = (CW - 2 * margin - gap) / 2
    y0, cellh = 66, 500

    _paste_contain(im, CROPS / "b-gemini31flash-hard-02-artifact.jpg",
                   margin, y0, cellw, cellh)
    d.rectangle([margin, y0, margin + cellw, y0 + cellh], outline=RED, width=5)
    x2 = margin + cellw + gap
    _paste_contain(im, CROPS / "b-gemini31flash-hard-05-artifact.jpg",
                   x2, y0, cellw, cellh)
    d.rectangle([x2, y0, x2 + cellw, y0 + cellh], outline=RED, width=5)

    cap_y = y0 + cellh + 16
    box(d, margin, cap_y, cellw, 150,
        ["hard-02 — выдуманная карточка «Q3 Project",
         "Goals», которой в природе не было вовсе"],
        WARM, tc=GOLDINK, sz=20, outline=RED, where="подпись-hard02")
    box(d, x2, cap_y, cellw, 150,
        ["hard-05 — выдуманная вывеска «OPEN Daily",
         "7AM-5PM» и миниатюрное лицо рядом с чашкой"],
        WARM, tc=GOLDINK, sz=20, outline=RED, where="подпись-hard05")

    save(im, "k2-artefakty.png")


# ── n33: шов склейки B рядом со швом операции C ─────────────────────────────

def k2_shvy():
    # Было: cellh=420px при пяти панелях шириной ~370px и аспектах
    # исходников 1,54-3,18 (все альбомные) — самая узкая вырезка
    # (`hard-01-seam`, аспект 3,18) заполняла короб по высоте только на
    # 28% (116 из 420px), 72% короба оставались пустым полем. Issue #358
    # («скрины слишком мелкие») — cellh ужат под фактическое заполнение
    # (худший случай среди пяти ~240px + небольшое поле), CH пересчитан.
    CW, CH = 2060, 420
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)

    cells = [
        ("СКЛЕЙКА B (модель)", GOLD, GOLDINK, CROPS / "b-gemini31flash-light-02-seam.jpg",
         "стул: нога чернеет не до конца"),
        ("СКЛЕЙКА B (модель)", GOLD, GOLDINK, CROPS / "b-gemini31flash-light-04-seam.jpg",
         "сумка: ремешок меняет цвет не весь"),
        ("СКЛЕЙКА B — тон", RED, RED, CROPS / "b-gemini31flash-hard-01-seam.jpg",
         "рубашка: патч в другой тональности"),
        ("ОПЕРАЦИЯ C (без модели)", TEAL, DEEP, RESULTS / "c-operation-light-01.jpg",
         "кружка: плоский прямоугольник вместо неё"),
        ("ОПЕРАЦИЯ C (без модели)", TEAL, DEEP, RESULTS / "c-operation-hard-03.jpg",
         "шарф: цвет обрывается по границе"),
    ]
    margin, gap = 46, 30
    n = len(cells)
    cellw = (CW - 2 * margin - (n - 1) * gap) / n
    y0, labelh, cellh = 16, 36, 260

    for i, (tag, oc, tc, path, cap) in enumerate(cells):
        cx = margin + i * (cellw + gap)
        clabel(d, cx + cellw / 2, y0, tag, 16, col=tc, b=True, limit=cellw,
               where=f"метка-{i}")
        py = y0 + labelh
        _paste_contain(im, path, cx, py, cellw, cellh)
        d.rectangle([cx, py, cx + cellw, py + cellh], outline=oc, width=4)
        cap_y = py + cellh + 10
        clabel(d, cx + cellw / 2, cap_y, cap, 15, col=INK, limit=cellw,
               where=f"подпись-{i}")

    save(im, "k2-shvy.png")


# ── n34: цепочка пяти правок, hard-01, шаг 1 и шаг 5 ────────────────────────

def k2_tsepochka():
    CW, CH = 1988, 560
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)

    cells = [
        ("ШАГ 1 — SSIM 0,953 к оригиналу", "chain-hard-01-step1-face.jpg", "лицо"),
        ("ШАГ 1 — SSIM 0,953 к оригиналу", "chain-hard-01-step1-text.jpg", "табличка"),
        ("ШАГ 5 — SSIM 0,889 к оригиналу", "chain-hard-01-step5-face.jpg", "лицо"),
        ("ШАГ 5 — SSIM 0,889 к оригиналу", "chain-hard-01-step5-text.jpg", "табличка"),
    ]
    margin, gap = 50, 30
    n = len(cells)
    cellw = (CW - 2 * margin - (n - 1) * gap) / n
    y0, labelh, cellh = 16, 36, 380

    for i, (tag, fn, cap) in enumerate(cells):
        cx = margin + i * (cellw + gap)
        col = LIGHT if i < 2 else GOLD
        clabel(d, cx + cellw / 2, y0, tag, 15, col=col, b=True, limit=cellw,
               where=f"шаг-{i}")
        py = y0 + labelh
        _paste_contain(im, CROPS / fn, cx, py, cellw, cellh)
        d.rectangle([cx, py, cx + cellw, py + cellh], outline=col, width=3)
        clabel(d, cx + cellw / 2, py + cellh + 10, cap, 15, col=MUTE,
               where=f"подпись-{i}")

    save(im, "k2-tsepochka.png")


# ── n36: три механики одного кейса ──────────────────────────────────────────

_LIGHT_SSIM = [0.9810, 0.9670, 0.9465, 0.8944, 0.9481]
_HARD_SSIM = [0.9527, 0.9300, 0.9078, 0.8677, 0.8889]


def _mini_chart(d, x, y, w, h):
    ymin, ymax = 0.85, 1.0
    d.rectangle([x, y, x + w, y + h], outline=GREY_FILL, width=2)
    for val in (0.85, 0.90, 0.95, 1.00):
        yy = y + h - (val - ymin) / (ymax - ymin) * h
        d.line([x, yy, x + w, yy], fill=SOFT_GREY, width=1)
        clabel(d, x - 26, yy - 8, f"{val:.2f}", 13, col=MUTE)

    def pts(series):
        n = len(series)
        out = []
        for i, v in enumerate(series):
            px = x + i / (n - 1) * w
            py = y + h - (v - ymin) / (ymax - ymin) * h
            out.append((px, py))
        return out

    for series, col in ((_LIGHT_SSIM, LIGHT), (_HARD_SSIM, GOLD)):
        p = pts(series)
        for (x1, y1), (x2, y2) in zip(p, p[1:]):
            d.line([x1, y1, x2, y2], fill=col, width=5)
        for px, py in p:
            d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=col)
    for i in range(5):
        clabel(d, x + i / 4 * w, y + h + 20, str(i + 1), 15, col=MUTE)


def k2_mehanika():
    CW, CH = 2060, 580
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)

    pw, gap, margin = 620, 40, 60
    y0, ph = 60, 400

    # Панель 1 — инструкция на весь кадр
    x1 = margin
    clabel(d, x1 + pw / 2, 16, "Инструкция — весь кадр", 22, col=DEEP, b=True,
           limit=pw)
    bw, bh = pw - 80, 90
    bx = x1 + 40
    steps1 = ["Кодирование", "Расшумление: ВЕСЬ холст", "Декодер: пиксели"]
    by = y0
    for i, lbl in enumerate(steps1):
        box(d, bx, by, bw, bh, [lbl], SURF, tc=DEEP, sz=19, outline=LIGHT,
            where=f"инструкция-{i}")
        if i < len(steps1) - 1:
            arrow(d, bx + bw / 2, by + bh, bx + bw / 2, by + bh + 30, col=LIGHT, wd=4)
        by += bh + 30
    clabel(d, x1 + pw / 2, y0 + ph + 10,
           "видит кадр целиком — лицо и текст держатся", 16, col=MUTE, limit=pw)

    # Панель 2 — склейка по маске
    x2 = x1 + pw + gap
    clabel(d, x2 + pw / 2, 16, "Склейка по маске", 22, col=GOLDINK, b=True, limit=pw)
    bx2 = x2 + 40
    steps2 = ["Вырезать патч", "Модель видит ТОЛЬКО патч", "Вклеить назад"]
    by = y0
    for i, lbl in enumerate(steps2):
        oc = GOLD if i == 1 else LIGHT
        box(d, bx2, by, bw, bh, [lbl], W if i == 1 else SURF, tc=DEEP, sz=19,
            outline=oc, where=f"склейка-{i}")
        if i < len(steps2) - 1:
            arrow(d, bx2 + bw / 2, by + bh, bx2 + bw / 2, by + bh + 30,
                  col=GOLD if i == 0 else LIGHT, wd=4, dash=(i == 0))
        by += bh + 30
    clabel(d, x2 + pw / 2, y0 + ph + 10,
           "вне региона — те же байты; внутри патча — риск выдумки", 16,
           col=MUTE, limit=pw)

    # Панель 3 — накопление искажений
    x3 = x2 + pw + gap
    clabel(d, x3 + pw / 2, 16, "Накопление искажений", 22, col=DEEP, b=True,
           limit=pw)
    chart_x, chart_w = x3 + 70, pw - 110
    _mini_chart(d, chart_x, y0 + 10, chart_w, ph - 80)
    clabel(d, x3 + pw / 2, y0 + ph - 10,
           "лёгкий (синий) · трудный (золотой) — SSIM к оригиналу, шаг 1–5", 15,
           col=MUTE, limit=pw)
    clabel(d, x3 + pw / 2, y0 + ph + 10,
           "трудный теряет схожесть быстрее; лицо и текст целы на шаге 5", 16,
           col=MUTE, limit=pw)

    save(im, "k2-mehanika.png")


def main():
    k2_postanovka()
    k2_a_litso_tekst()
    k2_nevosproizvodimost()
    k2_artefakty()
    k2_shvy()
    k2_tsepochka()
    k2_mehanika()
    print("готово:", sorted(p.name for p in OUT.glob("k2-*.png")))
    report()


if __name__ == "__main__":
    main()
