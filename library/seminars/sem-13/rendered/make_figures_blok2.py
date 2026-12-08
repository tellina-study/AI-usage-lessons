#!/usr/bin/env python3
"""Фигуры Блока 2 Семинара 13 («Узнаваемость линейки материалов», issue #361).
Тулкит — общий `tools/seminar-build/fig_toolkit.py` (канон
`tools/seminar-production/README.md` §7), по образцу `make_figures_k1.py` /
`make_figures_k2_galereya.py` этого же занятия (`_paste_cover`/`_paste_contain`
скопированы оттуда буквально — тот же приём «залить ячейку» / «вписать без
обрезки», не переизобретены). Эта рисовалка обслуживает только слайды Блока 2
(фигуры `b2-*`); слайды пишут параллельные сессии своими словами, этот файл
их не трогает — только собирает PNG.

Источник фактов — `rework/tochka-2-1-issledovanie.md` (такт 2.1, серия
карточек курсов), `rework/tochka-2-2-issledovanie.md` (такт 2.2, маскот и
голосование в классе), `rework/tochka-2-3-issledovanie.md` (такт 2.3,
эмблема партнёра). Все фото — настоящие выходы прогонов `stend/zamery-tochka-2-*/`
(правило курса no-mock-fallbacks); программные схемы (b2-shema-postanovka,
b2-ustroystvo-sverki) рисуются PIL-примитивами, это не фото.

Девять фигур:

    b2-stena-v1.png            n? — копия `stend/zamery-tochka-2-1/final/
                                stena-v1.png` без изменений: стена из 18
                                карточек (словесный стиль-промт) — визуальный
                                разнобой.
    b2-stena-v2.png            n? — копия `stend/zamery-tochka-2-1/final/
                                stena-v2.png` без изменений: стена из 18
                                карточек (эталонный кадр + референс) —
                                консистентная серия.
    b2-zamery1-problema.png    n? — ПЕРЕИСПОЛЬЗОВАН `k1-galereya-stil.png`
                                (issue #358, Кейс 1 этого же занятия):
                                источники — ТЕ ЖЕ байты, что и запрошенные
                                `stend/zamery-1/raw/a-google_gemini-3-pro-
                                image-01.png` + `repro-01-run2.png` +
                                `repro-01-run3.png` (сверено md5sum), и смысл
                                кадра — тот же («один промт, одна модель, три
                                прогона — буквы совпадают, стиль нет»). Копия,
                                не новая сборка.
    b2-maskot-6-stsen.png      n? — 2×3: шесть сцен одного героя («Лиска»,
                                gpt-5.4-image-2 — единственная модель без
                                композиционного дефекта на всех сценах).
    b2-lineup-4-kandidata.png  n? — 2×2: четыре кандидата для голосования в
                                классе, буквы А/Б/В/Г НЕ по порядку трудности
                                (Б — верный кандидат), БЕЗ подписи вердикта
                                (правило А6 — протечка ответа на экране
                                вопроса запрещена).
    b2-emblema-grid.png        n? — 2×3: шесть сценариев эмблемы партнёра у
                                `gpt-5.4-image-2`; красная рамка на cover2 и
                                darklarge — дрейф navy→белый контура книги.
    b2-zum-perekraska.png      n? — 1×2: кроп логотипа на cover2 крупно,
                                gpt-5.4-image-2 (дрейф, красная рамка) рядом
                                с gemini-3-pro-image (держит navy, тил-рамка).
    b2-shema-postanovka.png    n? — программная схема: бриф → генерация →
                                ⟨сверка с эталоном⟩ (пунктир — шага нет) →
                                выпуск наружу.
    b2-ustroystvo-sverki.png   n? — программная схема: пайплайн пиксельной
                                сверки перед выпуском, с развилкой на два
                                исхода.

Запуск (из своей папки):

    cd library/seminars/sem-13/rendered
    python3 make_figures_blok2.py
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "seminar-build"))
from fig_toolkit import *  # noqa: F401,F403

HERE = Path(__file__).resolve().parent                      # .../sem-13/rendered
STEND = HERE.parent / "stend"
T21 = STEND / "zamery-tochka-2-1" / "final"
T22 = STEND / "zamery-tochka-2-2" / "final"
T23 = STEND / "zamery-tochka-2-3" / "final"


def _paste_cover(im, path, x, y, w, h):
    """Залить ячейку целиком — пропорции не те, обрезка по центру.
    Скопировано буквально из make_figures_k2.py::_paste_cover (issue #358,
    Кейс 2 этого же занятия) — тот же приём, не переизобретён."""
    photo = Image.open(path).convert("RGB")
    pw, ph = photo.size
    scale = max(w / pw, h / ph)
    photo = photo.resize((int(pw * scale), int(ph * scale)))
    pw, ph = photo.size
    left, top = (pw - w) // 2, (ph - h) // 2
    photo = photo.crop((int(left), int(top), int(left + w), int(top + h)))
    im.paste(photo, (int(x), int(y)))


def _paste_contain(im, path, x, y, w, h, bg=W):
    """Вписать целиком, без обрезки — для вырезок, где важна каждая деталь.
    Скопировано буквально из make_figures_k2.py::_paste_contain."""
    photo = Image.open(path).convert("RGB")
    pw, ph = photo.size
    scale = min(w / pw, h / ph)
    nw, nh = int(pw * scale), int(ph * scale)
    photo = photo.resize((nw, nh))
    px = x + (w - nw) // 2
    py = y + (h - nh) // 2
    im.paste(photo, (int(px), int(py)))
    return px, py, nw, nh


# ── b2-stena-v1 / b2-stena-v2: копии без изменений ──────────────────────────

def copy_steny():
    """Уже готовые фигуры — просто копии, не регенерация. `save()` тулкита
    здесь не годится (он ждёт PIL.Image, не байты файла), поэтому прямой
    `shutil.copyfile` в OUT с честной печатью в консоль, по аналогии с тем,
    что `save()` печатает для нарисованных фигур."""
    pairs = [
        (T21 / "stena-v1.png", OUT / "b2-stena-v1.png"),
        (T21 / "stena-v2.png", OUT / "b2-stena-v2.png"),
    ]
    for src, dst in pairs:
        if not src.exists():
            raise SystemExit(f"copy_steny: источник не найден — {src}")
        shutil.copyfile(src, dst)
        print("   (копия)", dst.name, Image.open(dst).size)


# ── b2-zamery1-problema: переиспользование готового композита Кейса 1 ──────

def copy_zamery1_problema():
    """Готовый композит `k1-galereya-stil.png` (сделан для n18 Кейса 1 того
    же занятия) построен на БУКВАЛЬНО тех же трёх файлах, что требует Блок 2
    (сверено `md5sum`: `k1-n18-src-repro-run{1,2,3}.png` == `stend/zamery-1/
    raw/{a-google_gemini-3-pro-image-01,repro-01-run2,repro-01-run3}.png`),
    и несёт тот же смысл («один промт, одна модель, три прогона — буквы
    совпадают, стиль нет»). Копируем под новым именем вместо пересборки —
    явное указание задания при совпадении смысла и материала."""
    src = OUT / "k1-galereya-stil.png"
    dst = OUT / "b2-zamery1-problema.png"
    if not src.exists():
        raise SystemExit(f"copy_zamery1_problema: источник не найден — {src}")
    shutil.copyfile(src, dst)
    print("   (копия)", dst.name, Image.open(dst).size)


# ── b2-maskot-6-stsen: шесть сцен одного героя ──────────────────────────────

def maskot_6_stsen():
    cells = [
        (T22 / "s1-cover-gpt54img2.png", "обложка курса"),
        (T22 / "s2-newsletter-gpt54img2.png", "рассылка"),
        (T22 / "s3-sticker-gpt54img2.png", "стикер"),
        (T22 / "s4-presentation-gpt54img2.png", "презентация"),
        (T22 / "s5-faq-gpt54img2.png", "страница вопросов"),
        (T22 / "s6-merch-mug-gpt54img2.png", "кружка (мерч)"),
    ]
    CW = 1988
    margin, gap = 50, 30
    cols = 3
    cellw = (CW - 2 * margin - (cols - 1) * gap) / cols
    cellh = 360
    cap_h = 70
    title_h = 56
    row_gap = 26
    CH = title_h + 2 * (cellh + cap_h + row_gap) - row_gap + 20
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((40, 14),
           "«Лиска», gpt-5.4-image-2 — шесть сцен, герой держится, носитель меняется",
           font=f(22), fill=DEEP)

    for i, (path, cap) in enumerate(cells):
        row, col = divmod(i, cols)
        cx = margin + col * (cellw + gap)
        cy = title_h + row * (cellh + cap_h + row_gap)
        _paste_cover(im, path, cx, cy, cellw, cellh)
        d.rectangle([cx, cy, cx + cellw, cy + cellh], outline=LIGHT, width=3)
        box(d, cx, cy + cellh + 10, cellw, cap_h - 10, [cap], SURF, tc=DEEP,
            sz=18, outline=LIGHT, where=f"маскот-подпись-{i}")

    save(im, "b2-maskot-6-stsen.png")


# ── b2-lineup-4-kandidata: голосование в классе, без утечки ответа ─────────

def lineup_4_kandidata():
    # Буквы НЕ по порядку трудности задания (А6: протечка ответа запрещена
    # на экране вопроса) — Б это верный кандидат, но стоит не первым и не
    # последним среди четырёх.
    cells = [
        ("А", T22 / "distractor-a.png"),
        ("Б", T22 / "s6-merch-mug-gpt54img2.png"),
        ("В", T22 / "distractor-b.png"),
        ("Г", T22 / "distractor-c.png"),
    ]
    CW = 1700
    margin, gap = 50, 36
    cols = 2
    cellw = (CW - 2 * margin - (cols - 1) * gap) / cols
    cellh = 520
    CH = 2 * cellh + gap + 2 * margin
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)

    badge_r = 54
    for i, (letter, path) in enumerate(cells):
        row, col = divmod(i, cols)
        cx = margin + col * (cellw + gap)
        cy = margin + row * (cellh + gap)
        _paste_cover(im, path, cx, cy, cellw, cellh)
        d.rectangle([cx, cy, cx + cellw, cy + cellh], outline=DEEP, width=4)
        # Крупная контрастная буква в углу — тёмный диск + белый контур,
        # читается с задней парты независимо от того, что на фото под ней.
        bx, by = cx + badge_r + 18, cy + badge_r + 18
        d.ellipse([bx - badge_r, by - badge_r, bx + badge_r, by + badge_r],
                  fill=DEEP, outline=W, width=5)
        clabel(d, bx, by - badge_r * 0.62, letter, 64, col=W, b=True,
               where=f"буква-{letter}")

    save(im, "b2-lineup-4-kandidata.png")


# ── b2-emblema-grid: шесть сценариев эмблемы партнёра ──────────────────────

def emblema_grid():
    # (файл, подпись, выделить_красным)
    cells = [
        (T23 / "t4-cover1-gpt54img2.png", "cover1 — светлый фон", False),
        (T23 / "t4-cover2-gpt54img2.png", "cover2 — тёмный фон, бренд-палитра", True),
        (T23 / "t23-darklarge-gpt54img2.png", "darklarge — тёмный фон, крупный размер", True),
        (T23 / "t23-lightsmall-gpt54img2.png", "lightsmall — светлый фон, мелкий размер", False),
        (T23 / "t23-angle-gpt54img2.png", "angle — поворот + перспектива", False),
        (T23 / "t23-darksmall-mug-gpt54img2.png", "darksmall-mug — тёмный фон не из палитры бренда", False),
    ]
    CW = 1988
    margin, gap = 50, 30
    cols = 3
    cellw = (CW - 2 * margin - (cols - 1) * gap) / cols
    cellh = 360
    cap_h = 90
    title_h = 56
    row_gap = 26
    CH = title_h + 2 * (cellh + cap_h + row_gap) - row_gap + 20
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((40, 14),
           "openai/gpt-5.4-image-2 — эмблема партнёра на шести фонах",
           font=f(22), fill=DEEP)

    for i, (path, cap, flagged) in enumerate(cells):
        row, col = divmod(i, cols)
        cx = margin + col * (cellw + gap)
        cy = title_h + row * (cellh + cap_h + row_gap)
        _paste_cover(im, path, cx, cy, cellw, cellh)
        oc = RED if flagged else LIGHT
        ow = 7 if flagged else 3
        d.rectangle([cx, cy, cx + cellw, cy + cellh], outline=oc, width=ow)
        tc = RED if flagged else DEEP
        bg = WARM if flagged else SURF
        box(d, cx, cy + cellh + 10, cellw, cap_h - 10, [cap], bg, tc=tc,
            sz=16, outline=oc, where=f"эмблема-подпись-{i}")

    save(im, "b2-emblema-grid.png")


# ── b2-zum-perekraska: кроп логотипа, крупно ───────────────────────────────

def zum_perekraska():
    """Доли области логотипа подобраны программно: цветовая маска (белый +
    тил) в левом верхнем углу кадра даёт bbox (69,43)-(230,187) у
    `gpt54img2` (1695×928) и (33,44)-(288,235) у `gemini3pro` (1408×768) —
    проверено скриптом, не на глаз угадано вслепую; к bbox добавлено поле
    ~20px с каждой стороны, чтобы контур книги не обрезался по краю."""
    left = (T23 / "t4-cover2-gpt54img2.png", (49, 23, 250, 207),
            "gpt-5.4-image-2 — контур книги navy→белый", RED)
    right = (T23 / "t4-cover2-gemini3pro.png", (13, 24, 308, 255),
             "gemini-3-pro-image — держит navy точно", TEAL)

    TARGET_H = 560
    crops = []
    for path, box_, cap, col in (left, right):
        crop = Image.open(path).convert("RGB").crop(box_)
        cw, ch = crop.size
        scale = TARGET_H / ch
        crop = crop.resize((int(cw * scale), int(ch * scale)))
        crops.append((crop, cap, col))

    margin, gap, cap_h = 50, 60, 110
    cw_total = sum(c.size[0] for c, _, _ in crops)
    CW = 2 * margin + gap + cw_total
    CH = margin + TARGET_H + 20 + cap_h + margin
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((40, 14),
           "cover2 — кроп области логотипа, крупно",
           font=f(22), fill=DEEP)

    x = margin
    y = 60
    for crop, cap, col in crops:
        cw, ch = crop.size
        im.paste(crop, (x, y))
        d.rectangle([x, y, x + cw, y + ch], outline=col, width=6)
        box(d, x, y + ch + 20, cw, cap_h, [cap], WARM if col == RED else PALE,
            tc=GOLDINK if col == RED else DEEP, sz=18, outline=col,
            where=f"зум-подпись-{cap[:12]}")
        x += cw + gap

    save(im, "b2-zum-perekraska.png")


# ── b2-shema-postanovka: программная схема, пайплайн с пунктирным шагом ───

def shema_postanovka():
    CW, CH = 1900, 300
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)

    nodes_w = [340, 340, 460, 340]
    gap = 70
    y1, h1 = 70, 120
    cy = y1 + h1 / 2
    total_w = sum(nodes_w) + gap * 3
    x0 = (CW - total_w) // 2
    xs = []
    xcur = x0
    for w in nodes_w:
        xs.append(xcur)
        xcur += w + gap

    box(d, xs[0], y1, nodes_w[0], h1, ["Бриф"], SURF, tc=DEEP, sz=24,
        outline=LIGHT, where="узел-бриф")
    arrow(d, xs[0] + nodes_w[0], cy, xs[1], cy, col=LIGHT, wd=5)

    box(d, xs[1], y1, nodes_w[1], h1, ["Генерация"], SURF, tc=DEEP, sz=24,
        outline=LIGHT, where="узел-генерация")
    arrow(d, xs[1] + nodes_w[1], cy, xs[2], cy, col=LIGHT, wd=5)

    dashbox(d, xs[2], y1, nodes_w[2], h1, GOLD)
    clabel(d, xs[2] + nodes_w[2] / 2, y1 + h1 / 2 - 18,
           "⟨сверка с эталоном⟩", 20, col=GOLDINK, b=True,
           limit=nodes_w[2] - 30, where="узел-сверка")
    clabel(d, xs[2] + nodes_w[2] / 2, y1 + h1 + 16,
           "этого шага у Ольги нет", 16, col=MUTE,
           limit=nodes_w[2], where="узел-сверка-подпись")
    arrow(d, xs[2] + nodes_w[2], cy, xs[3], cy, col=LIGHT, wd=5, dash=True)

    box(d, xs[3], y1, nodes_w[3], h1, ["Выпуск наружу"], SURF, tc=DEEP, sz=24,
        outline=LIGHT, where="узел-выпуск")

    save(im, "b2-shema-postanovka.png")


# ── b2-ustroystvo-sverki: пиксельная сверка перед выпуском, с развилкой ───

def ustroystvo_sverki():
    CW, CH = 2040, 520
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)

    nodes = [
        ("Эталонный файл знака", 330),
        ("Область логотипа\nв готовом кадре", 340),
        ("Попиксельное\nсравнение", 320),
        ("Порог расхождения", 320),
    ]
    gap = 50
    y1, h1 = 190, 120
    cy = y1 + h1 / 2
    margin = 40
    xs = []
    xcur = margin
    for _, w in nodes:
        xs.append(xcur)
        xcur += w + gap

    for i, (lines, w) in enumerate(nodes):
        box(d, xs[i], y1, w, h1, lines, SURF, tc=DEEP, sz=19,
            outline=LIGHT, where=f"сверка-узел-{i}")
        if i:
            px = xs[i - 1] + nodes[i - 1][1]
            arrow(d, px, cy, xs[i], cy, col=LIGHT, wd=5)

    fork_x = xs[-1] + nodes[-1][1]
    out_w, out_h = 420, 110
    out_x = fork_x + 90
    out_y_top = y1 - 90
    out_y_bot = y1 + h1 + 70 - out_h + 70

    arrow(d, fork_x, cy, out_x, out_y_top + out_h / 2, col=TEAL, wd=5)
    box(d, out_x, out_y_top, out_w, out_h,
        ["≤ порога → выпуск"], PALE, tc=DEEP, sz=22, outline=TEAL,
        where="исход-выпуск")

    arrow(d, fork_x, cy, out_x, out_y_bot + out_h / 2, col=GOLD, wd=5)
    box(d, out_x, out_y_bot, out_w, out_h,
        ["> порога → стоп, правка"], WARM, tc=GOLDINK, sz=22, outline=GOLD,
        where="исход-стоп")

    d.text((margin, 20),
           "сверка перед выпуском наружу — точка, которой у процесса сегодня нет",
           font=f(19), fill=LIGHT)

    save(im, "b2-ustroystvo-sverki.png")


if __name__ == "__main__":
    copy_steny()
    copy_zamery1_problema()
    maskot_6_stsen()
    lineup_4_kandidata()
    emblema_grid()
    zum_perekraska()
    shema_postanovka()
    ustroystvo_sverki()
    report()
