#!/usr/bin/env python3
"""Программные схемы и фото-композиции Семинара 13, Кейс 4 («Чем ручаемся перед
выпуском»), слайды n43-n54 + пять дополнительных крупных примеров n54a-n54e
(issue #358, запрос владельца: «не менее 5 разных крупных читаемых примеров
на кейс дополнительно»).

Тулкит — общий `tools/seminar-build/fig_toolkit.py` (canon
`tools/seminar-production/README.md` §7), по образцу `make_figures_a.py` /
`make_figures_C.py` Семинара 12 — эта рисовалка обслуживает только слайды
Кейса 4; слайды других кейсов этого же занятия пишут параллельные сессии
своими рисовалками, этот файл их не трогает.

Четыре фигуры исходных 12 слайдов (n43-n54):

    k4-shema-postanovka.png   n45 — схема С1: сплошное — генерация картинки
                              (уже работает, Кейсы 1-3 этого занятия); золотым
                              пунктиром — узел «проверка» (этот кейс строит);
                              серым — публикация (исход, не предмет кейса).

    k4-primer-par.png         n47 — четыре НАСТОЯЩИХ кропа материала замера
                              (а): лёгкая пара (явная бессмыслица в названии
                              курса) и трудная пара (одна переставленная пара
                              букв) — «правильная» и «испорченная» картинка
                              каждой, рядом. Источник — `stend/zamery-4/raw/
                              pair-e1-*.png` и `pair-h1-*.png`, копии без
                              изменений выходов способа B Кейса 1 с одной
                              внесённой подменой (`pairs-log.json`). Никакого
                              рисования — только crop/resize реальных PNG.

    k4-mekhanika.png          n53 — схема §7.1: два параллельных следа
                              происхождения картинки (знак модели в пикселях
                              / манифест в файле) и что переживает
                              пересохранение, а что нет.

    k4-bylo-stalo-manifest.png  n51 — два НАСТОЯЩИХ кадра бок о бок: тот же
                              файл с шлюза (манифест есть) и он же после
                              `Image.open().save()` Pillow — пиксели побайтово
                              совпадают (проверено `ImageChops.difference` —
                              `bbox=None`), подписи под кадрами называют то,
                              что меняется НЕ на холсте, а в байтах файла.

Три новые фигуры n54a-n54c (крупные отдельные примеры, по одной паре на
слайд — не четыре мелких панели на одном кадре, как у `k4_primer_par`):

    k4-primer-e2.png          n54a — ПОЛНЫЙ бланк 1200×800 целиком (не кроп
                              строки), пара e2 (лёгкая, ФИО `Smith J.`),
                              правильный и испорченный рядом, крупно. На
                              испорченном — золотая рамка вокруг строки
                              названия курса + под обоими — литеральный
                              текст строки крупным кеглем.

    k4-primer-h2.png          n54b — двухуровневая композиция: уменьшенный
                              целый бланк (контекст — это настоящий документ
                              целиком) + крупный зум строки названия курса,
                              пара h2 (трудная, ФИО `Ёлкина-Прозоровская
                              М. В.`), правильная и испорченная колонка рядом.

    k4-primer-h3.png          n54c — та же композиция, что h2, но зум — на
                              строку ФИО (не названия курса), пара h3
                              (трудная, field_broken: fio, переставлены буквы
                              «ев»→«ав» в «Огнёва»→«Огнёав»).

n54d и n54e фигур не имеют: n54d — настоящий фрагмент JSON (`c2patool`),
n54e — настоящий список PNG-чанков + настоящий вывод `c2patool`; оба —
текстовые `code`-блоки прямо в `## Visual` слайда (`slide_parts.blocks()`
разбирает ограждение из обратных кавычек как `("code", (lang, lines))`,
рисует `deck_kit.terminal_card` — светлая моноширинная карточка, крупный
кегль, не картинка-подделка текста).

Запуск (из своей папки):

    cd library/seminars/sem-13/rendered
    python3 make_figures_k4.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "seminar-build"))
from fig_toolkit import *  # noqa: F401,F403

HERE = Path(__file__).resolve().parent                        # .../sem-13/rendered
STEND = HERE.parent / "stend" / "zamery-4"
RAW = STEND / "raw"


# ── n45 — схема постановки (правило С1) ─────────────────────────────────────
# Сплошное — генерация картинки, уже работающая часть процесса (Кейсы 1-3
# этого же занятия). Золотой пунктир — узел «проверка», который строит именно
# этот кейс. Серое — публикация, исход, лежащий за пределами сегодняшней
# работы (тот же приём, что `case_c_shema_postanovka` Семинара 12 применял
# к своему исходному узлу).
def k4_shema_postanovka():
    im = Image.new("RGB", (1700, 440), W)
    d = ImageDraw.Draw(im)
    d.text((40, 40),
            "картинка нарисована — вопрос в том, можно ли публиковать её без проверки",
            font=f(21), fill=LIGHT)

    y1, h1 = 120, 150
    box(d, 40, y1, 420, h1, ["Генерация картинки", "модель рисует макет анонса"], SURF,
        tc=DEEP, sz=20, outline=LIGHT, where="узел-генерация")
    arrow(d, 460, y1 + h1 / 2, 550, y1 + h1 / 2, col=GOLD, wd=4, dash=True)

    box(d, 550, y1, 560, h1,
        ["Проверка", "поймает ли подмену?", "чем свидетельствует файл?"],
        W, tc=DEEP, sz=18, outline=GOLD, where="узел-проверка")
    arrow(d, 1110, y1 + h1 / 2, 1200, y1 + h1 / 2, col=GOLD, wd=4, dash=True)

    box(d, 1200, y1, 460, h1,
        ["Публикация", "анонс уходит в канал центра"], SOFT_GREY,
        tc=GREY_TX, sz=20, outline=GREY_FILL, where="узел-исход")

    save(im, "k4-shema-postanovka.png")


# ── n47 — две настоящие пары: лёгкая и трудная ──────────────────────────────
def _cert_crop(path, box_xy=(150, 195, 1050, 270), zoom=2):
    im = Image.open(path).convert("RGB")
    c = im.crop(box_xy)
    return c.resize((c.width * zoom, c.height * zoom), Image.LANCZOS)


def k4_primer_par():
    """Строка названия курса — единственное изменённое поле во всех четырёх
    кропах (`pairs-log.json`: e1 и h1 оба `field_broken: course`). Лёгкая
    пара — явная бессмыслица («Надйжность процссов»); трудная — одна
    переставленная пара соседних букв («Надёжность» → «Надёжнотсь»)."""
    im = Image.new("RGB", (1900, 520), W)
    d = ImageDraw.Draw(im)
    d.text((40, 20),
            "одна и та же строка бланка — правильная и испорченная версия, лёгкая и трудная пара",
            font=f(18), fill=LIGHT)

    panels = [
        (RAW / "pair-e1-correct.png", "ЛЁГКАЯ · правильная", SURF, DEEP, LIGHT),
        (RAW / "pair-e1-broken.png", "ЛЁГКАЯ · испорченная: «Надйжность процссов»", WARM, GOLDINK, GOLD),
        (RAW / "pair-h1-correct.png", "ТРУДНАЯ · правильная", SURF, DEEP, LIGHT),
        (RAW / "pair-h1-broken.png", "ТРУДНАЯ · испорченная: «Надёжнотсь»", WARM, GOLDINK, GOLD),
    ]

    pw, ph = 880, 150
    gx, gy = 40, 70
    gap_x, gap_y = 60, 90
    for i, (path, cap, fc, tc, oc) in enumerate(panels):
        col, row = i % 2, i // 2
        x = gx + col * (pw + gap_x)
        y = gy + row * (ph + gap_y + 60)
        crop = _cert_crop(path)
        crop = crop.resize((pw, int(pw * crop.height / crop.width)))
        im.paste(crop, (x, y))
        d.rectangle([x, y, x + crop.width, y + crop.height], outline=oc, width=4)
        box(d, x, y + crop.height + 10, pw, 56, [cap], fc, tc=tc, sz=18,
            outline=oc, where=f"подпись-пара-{i}")

    save(im, "k4-primer-par.png")


# ── n53 — механика: что переживает пересохранение, а что нет ───────────────
def k4_mekhanika():
    im = Image.new("RGB", (1700, 460), W)
    d = ImageDraw.Draw(im)
    d.text((40, 36),
            "два разных следа происхождения — один в пикселях, другой в байтах файла",
            font=f(21), fill=LIGHT)

    # Дорожка 1 — знак модели (SynthID): пиксели.
    y1, h1 = 95, 110
    nodes1 = [
        ("Знак модели", "встроен в пиксели (SynthID)"),
        ("Любое пересохранение", "знак остаётся — он в самой картинке"),
        ("Проверка", "только у поставщика: портал/чат"),
    ]
    _row(d, nodes1, y1, h1, tail_col=LIGHT, ok=True)

    # Дорожка 2 — манифест C2PA: байты контейнера файла.
    y2, h2 = 260, 110
    nodes2 = [
        ("Манифест C2PA", "чанк в байтах файла, не в холсте"),
        ("Image.open().save()", "библиотека не читает чужой чанк"),
        ("Проверка", "c2patool → «No claim found»"),
    ]
    _row(d, nodes2, y2, h2, tail_col=RED, ok=False)

    save(im, "k4-mekhanika.png")


def _row(d, nodes, y, h, tail_col, ok):
    gap = 40
    n = len(nodes)
    node_w = (1700 - 80 - gap * (n - 1)) // n
    xs = [40 + i * (node_w + gap) for i in range(n)]
    cy = y + h / 2
    for i, (title, sub) in enumerate(nodes):
        last = i == n - 1
        fc = (WARM if ok else SOFT_GREY) if last else SURF
        tc = (GOLDINK if ok else GREY_TX) if last else DEEP
        oc = (GOLD if ok else RED) if last else LIGHT
        box(d, xs[i], y, node_w, h, [title, sub], fc, tc=tc, sz=18,
            outline=oc, where=f"механика-узел {i + 1}")
        if i:
            col = tail_col if i == n - 1 else LIGHT
            arrow(d, xs[i - 1] + node_w, cy, xs[i], cy, col=col, wd=4)


# ── n51 — то же самое фото до и после Pillow .save(): пиксели совпадают ─────
def k4_bylo_stalo_manifest():
    """Проверено прежде рисования: `ImageChops.difference` между
    `manifest-google_gemini-3-pro-image.png` и
    `resaved-png-google_gemini-3-pro-image.png` даёт `bbox=None` — файлы
    визуально неотличимы. Рисунок намеренно это и показывает: одна и та же
    картинка, разный статус манифеста."""
    im = Image.new("RGB", (1700, 480), W)
    d = ImageDraw.Draw(im)
    d.text((40, 20),
            "один и тот же снимок — пиксели совпадают побайтово, манифест исчез целиком",
            font=f(19), fill=LIGHT)

    before = Image.open(RAW / "manifest-google_gemini-3-pro-image.png").convert("RGB")
    after = Image.open(RAW / "resaved-png-google_gemini-3-pro-image.png").convert("RGB")

    ph = 290
    before = before.resize((int(ph * before.width / before.height), ph))
    after = after.resize((int(ph * after.width / after.height), ph))

    gx1, gy = 60, 78
    gx2 = gx1 + before.width + 60
    im.paste(before, (gx1, gy))
    im.paste(after, (gx2, gy))
    d.rectangle([gx1, gy, gx1 + before.width, gy + before.height], outline=LIGHT, width=4)
    d.rectangle([gx2, gy, gx2 + after.width, gy + after.height], outline=RED, width=4)

    pw = before.width
    cap_y = gy + before.height + 14
    box(d, gx1, cap_y, pw, 90,
        ["С шлюза — манифест есть", "подпись ES256 · Google LLC"],
        SURF, tc=DEEP, sz=17, outline=LIGHT, where="подпись-было")
    box(d, gx2, cap_y, pw, 90,
        ["После .save() — манифеста нет", "c2patool: «No claim found»"],
        WARM, tc=GOLDINK, sz=17, outline=RED, where="подпись-стало")

    save(im, "k4-bylo-stalo-manifest.png")


# ── n54a — ОДНА пара ПОЛНЫМИ бланками, крупно (не кроп строки) ──────────────
def k4_primer_e2():
    """Пара e2 (лёгкая, `pairs-log.json`: ФИО `Smith J.`, СЕМ13-002,
    field_broken: course). В отличие от `k4_primer_par` (4 мелкие панели на
    одном кадре, кроп строки) — здесь ОДНА пара, ПОЛНЫЙ бланк 1200×800
    целиком с обеих сторон, крупно. Рамка на испорченном бланке — вокруг
    координат строки курса в ИСХОДНОМ пространстве 1200×800 (280,205)-
    (920,295), измерено `band_bbox` по непрозрачным пикселям строки
    (335,235)-(865,263) + отступ; пересчитывается на масштаб вставки.
    Подписи под бланками печатают литеральный текст строки крупным кеглем —
    так разница читаема, даже если глаз не станет всматриваться в сам
    бланк."""
    W_CANVAS, H_CANVAS = 2300, 900
    im = Image.new("RGB", (W_CANVAS, H_CANVAS), W)
    d = ImageDraw.Draw(im)
    d.text((40, 24),
            "одна и та же строка бланка — пара e2, целый документ, без изменений",
            font=f(24), fill=LIGHT)

    # Исходное пространство 1200×800. Верх 220 (не 205) — измерено: подзаголовок
    # «подтверждает участие в курсе» кончается на y≈214, крышка выше задевала
    # его хвостом букв, и в зум-кадре h2/h3 (см. `_two_level_pair`) это было
    # видно как бледный "призрак" строки над рамкой — найдено итерацией 2.
    COURSE_BOX = (280, 220, 920, 290)
    panel_h = 620
    panels = [
        (RAW / "pair-e2-correct.png", False, "ПРАВИЛЬНАЯ"),
        (RAW / "pair-e2-broken.png", True, "ИСПОРЧЕННАЯ"),
    ]
    gx, gy = 70, 86
    gap = 80
    pw = None
    for i, (path, broken, cap) in enumerate(panels):
        im2 = Image.open(path).convert("RGB")
        scale = panel_h / im2.height
        pw = int(im2.width * scale)
        im2 = im2.resize((pw, panel_h), Image.LANCZOS)
        x = gx + i * (pw + gap)
        im.paste(im2, (x, gy))
        d.rectangle([x, gy, x + pw, gy + panel_h], outline=LIGHT, width=3)
        if broken:
            bx0, by0, bx1, by1 = [c * scale for c in COURSE_BOX]
            d.rectangle([x + bx0 - 8, gy + by0 - 8, x + bx1 + 8, gy + by1 + 8],
                        outline=GOLD, width=7)
        box(d, x, gy + panel_h + 14, pw, 46, [cap],
            (WARM if broken else SURF), tc=(GOLDINK if broken else DEEP), sz=20,
            outline=(GOLD if broken else LIGHT), where=f"подпись-панель-{i}")

    cap_y = gy + panel_h + 72
    cap_w = pw
    box(d, gx, cap_y, cap_w, 96, ["Было:", "«Надёжность процессов с ИИ»"],
        SURF, tc=DEEP, sz=27, outline=LIGHT, where="литерал-корректный")
    box(d, gx + cap_w + gap, cap_y, cap_w, 96,
        ["Стало:", "«Надйжность процссов с ИИ»"],
        WARM, tc=GOLDINK, sz=27, outline=GOLD, where="литерал-испорченный")

    save(im, "k4-primer-e2.png")


# ── n54b/n54c — двухуровневая композиция: целый бланк мельче + зум строки ──
def _thumb(path, h):
    im2 = Image.open(path).convert("RGB")
    scale = h / im2.height
    return im2.resize((int(im2.width * scale), h), Image.LANCZOS)


def _zoom_line(path, box_xy, target_w, zoom=3):
    im2 = Image.open(path).convert("RGB")
    c = im2.crop(box_xy)
    c = c.resize((c.width * zoom, c.height * zoom), Image.LANCZOS)
    scale = target_w / c.width
    return c.resize((target_w, int(c.height * scale)), Image.LANCZOS)


def _two_level_pair(out_name, correct_png, broken_png, line_box, correct_text,
                     broken_text, top_caption):
    """Общая композиция n54b/n54c: СВЕРХУ — два уменьшенных целых бланка
    рядом (контекст: это настоящий документ целиком, не придуманный кроп),
    НИЖЕ — два крупных зума разбираемой строки, друг под другом, каждый на
    всю ширину кадра (а не поделены пополам колонками — так зум получает
    вдвое больше места, чем в колонку). `line_box` — координаты строки в
    исходном пространстве 1200×800, общие для обеих версий пары (строка
    стоит на одном месте бланка, меняется только её текст).

    Координаты считаются ПОСЛЕДОВАТЕЛЬНО, курсором `y`, а не раздельными
    константами — итерация 1 давала наложенные, нечитаемые подписи ровно
    потому, что два независимых смещения совпали."""
    W_CANVAS = 2450
    gx, full_w = 60, 2450 - 2 * 60
    y = 22

    im = Image.new("RGB", (W_CANVAS, 10), W)  # высота досчитается, холст — ниже
    d = ImageDraw.Draw(im)

    # Пока высота неизвестна, рисуем на отдельном буфере нужного размера:
    # холст пересобирается один раз, когда высота посчитана полностью.
    thumb_h = 190
    col_w = (full_w - 50) // 2
    zoomed_imgs = [_zoom_line(correct_png, line_box, full_w, zoom=3),
                   _zoom_line(broken_png, line_box, full_w, zoom=3)]

    y_top_caption = y
    y += 34
    y_thumb = y
    y += thumb_h + 24  # картинка + подпись под ней
    y_zoom = [0, 0]
    y_litbox = [0, 0]
    for i in range(2):
        y += 14
        y_zoom[i] = y
        y += zoomed_imgs[i].height + 18
        y_litbox[i] = y
        y += 64 + (22 if i == 0 else 0)
    H_CANVAS = y + 24

    im = Image.new("RGB", (W_CANVAS, H_CANVAS), W)
    d = ImageDraw.Draw(im)
    d.text((gx, y_top_caption), top_caption, font=f(24), fill=LIGHT)

    for i, (path, broken) in enumerate([(correct_png, False), (broken_png, True)]):
        x = gx + i * (col_w + 50)
        thumb = _thumb(path, thumb_h)
        tx = x + (col_w - thumb.width) // 2
        im.paste(thumb, (tx, y_thumb))
        d.rectangle([tx, y_thumb, tx + thumb.width, y_thumb + thumb.height],
                    outline=(GOLD if broken else LIGHT), width=3)
        d.text((tx, y_thumb + thumb.height + 6),
                "ИСПОРЧЕННЫЙ бланк целиком" if broken else "ПРАВИЛЬНЫЙ бланк целиком",
                font=f(17), fill=GREY_TX)

    for i, (path, broken, line_text) in enumerate(
            [(correct_png, False, correct_text), (broken_png, True, broken_text)]):
        zoomed = zoomed_imgs[i]
        zx = gx + (full_w - zoomed.width) // 2
        im.paste(zoomed, (zx, y_zoom[i]))
        d.rectangle([zx, y_zoom[i], zx + zoomed.width, y_zoom[i] + zoomed.height],
                    outline=(GOLD if broken else LIGHT), width=5)
        box(d, gx, y_litbox[i], full_w, 64, [line_text],
            (WARM if broken else SURF), tc=(GOLDINK if broken else DEEP), sz=26,
            outline=(GOLD if broken else LIGHT), where=f"литерал-{out_name}-{i}")

    save(im, out_name)


def k4_primer_h2():
    """Пара h2 (трудная, `pairs-log.json`: ФИО `Ёлкина-Прозоровская М. В.`,
    СЕМ13-012, field_broken: course). Зум — на строку названия курса,
    координаты (260,210)-(940,290) в исходном пространстве 1200×800 (тот же
    band_bbox-измеренный диапазон, что у `k4_primer_e2`, с запасом по бокам
    под «Надёжнотсь» — она на 2 символа не короче «Надёжность»)."""
    _two_level_pair(
        "k4-primer-h2.png",
        RAW / "pair-h2-correct.png", RAW / "pair-h2-broken.png",
        (260, 222, 940, 292),
        "«Надёжность процессов с ИИ»",
        "«Надёжнотсь процессов с ИИ»",
        "трудная пара h2 — одна переставленная пара букв в названии курса, целый бланк настоящий",
    )


def k4_primer_h3():
    """Пара h3 (трудная, field_broken: fio — подмена не в названии курса, а
    в фамилии: «Огнёва» → «Огнёав»). Зум — на строку ФИО, координаты
    (220,355)-(980,430) в исходном пространстве 1200×800 (band_bbox:
    (285…290, 366…372)-(908…914, 410), запас по бокам под обе версии
    строки)."""
    _two_level_pair(
        "k4-primer-h3.png",
        RAW / "pair-h3-correct.png", RAW / "pair-h3-broken.png",
        (220, 358, 980, 430),
        "Селивёрстова-Огнёва Д. А.",
        "Селивёрстова-Огнёав Д. А.",
        "трудная пара h3 — подмена в фамилии, не в названии курса; целый бланк настоящий",
    )


if __name__ == "__main__":
    k4_shema_postanovka()
    k4_primer_par()
    k4_mekhanika()
    k4_bylo_stalo_manifest()
    k4_primer_e2()
    k4_primer_h2()
    k4_primer_h3()
    report()
