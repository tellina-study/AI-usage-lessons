#!/usr/bin/env python3
"""Программные схемы и фото-композиции Семинара 13, Кейс 4 («Чем ручаемся перед
выпуском»), слайды n43-n54.

Тулкит — общий `tools/seminar-build/fig_toolkit.py` (canon
`tools/seminar-production/README.md` §7), по образцу `make_figures_a.py` /
`make_figures_C.py` Семинара 12 — эта рисовалка обслуживает только слайды
Кейса 4; слайды других кейсов этого же занятия пишут параллельные сессии
своими рисовалками, этот файл их не трогает.

Четыре фигуры:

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


if __name__ == "__main__":
    k4_shema_postanovka()
    k4_primer_par()
    k4_mekhanika()
    k4_bylo_stalo_manifest()
    report()
