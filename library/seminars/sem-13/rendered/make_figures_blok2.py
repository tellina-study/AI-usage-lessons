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

Пятнадцать фигур (issue #361 прожарка, PLAN.md §2/§4 — эталоны-входы тактов
2.1/2.2 показаны ОТДЕЛЬНО от стен/галерей результатов, не только внутри них):

    b2-stena-v1.png            n41 — копия `stend/zamery-tochka-2-1/final/
                                stena-v1.png` без изменений: стена из 18
                                карточек (словесный стиль-промт) — визуальный
                                разнобой.
    b2-stena-v2.png            (более не используется ни одним слайдом после
                                правки n43 ниже; копия оставлена — не вредит,
                                источник для нового композита всё равно
                                читается из `stend/` напрямую).
    b2-stena-v2-s-etalonom.png n43 — ЯДРО ПРЕТЕНЗИИ (PLAN.md такт 2.1 рек.1):
                                `reference.png` отдельной панелью слева, в
                                рамке GOLD (эталон, не провал — RED в этом
                                файле устойчиво значит «дрейф/флаг», см.
                                emblema_grid/zum_perekraska), стена справа
                                уже по ширине.
    b2-zamery1-problema.png    n42 — ПЕРЕИСПОЛЬЗОВАН `k1-galereya-stil.png`
                                (issue #358, Кейс 1 этого же занятия):
                                источники — ТЕ ЖЕ байты, что и запрошенные
                                `stend/zamery-1/raw/a-google_gemini-3-pro-
                                image-01.png` + `repro-01-run2.png` +
                                `repro-01-run3.png` (сверено md5sum), и смысл
                                кадра — тот же («один промт, одна модель, три
                                прогона — буквы совпадают, стиль нет»). Копия,
                                не новая сборка.
    b2-pobochnyy-effekt.png    n47 — эталон + три лёгких сюжета одной модели
                                (`gemini-3-pro-image`): композиция эталона
                                переехала вместе с манерой.
    b2-worst-card.png          n48 — эталон + худшая карточка всего замера
                                (`v2-gemini31flash-kulinariya`, три провала
                                разом) — рамка RED (провал), не GOLD.
    b2-mascot-reference.png    n50 — референс-кадр героя («Лиска») отдельно,
                                рамка GOLD, подпись — та же фраза, что и в
                                теле сцены.
    b2-maskot-6-stsen.png      n53 — ТЕПЕРЬ 7 ЯЧЕЕК (имя файла сохранено,
                                содержание расширено, issue #361 п.F):
                                референс первой позицией (рамка GOLD) + шесть
                                сцен одного героя («Лиска», gpt-5.4-image-2 —
                                единственная модель без композиционного
                                дефекта на всех сценах).
    b2-lineup-4-kandidata.png  n51 — 2×2: четыре кандидата для голосования в
                                классе, буквы А/Б/В/Г НЕ по порядку трудности
                                (Б — верный кандидат), БЕЗ подписи вердикта
                                (правило А6 — протечка ответа на экране
                                вопроса запрещена).
    b2-emblem-file.png         n57 — мини-врезка: файл эмблемы партнёра сам
                                по себе (`t4-emblem.png`), рамка GOLD — тот же
                                файл, с которым n63 сверяет пиксельно.
    b2-emblema-grid.png        n61 — 2×3: шесть сценариев эмблемы партнёра у
                                `gpt-5.4-image-2`; красная рамка на cover2 и
                                darklarge — дрейф navy→белый контура книги.
    b2-zum-perekraska.png      n60 — 1×2: кроп логотипа на cover2 крупно,
                                gpt-5.4-image-2 (дрейф, красная рамка) рядом
                                с gemini-3-pro-image (держит navy, тил-рамка).
    b2-shema-postanovka.png    n40 — программная схема: бриф → генерация →
                                ⟨сверка с эталоном⟩ (пунктир — шага нет) →
                                выпуск наружу.
    b2-ustroystvo-sverki.png   n63 — программная схема: пайплайн пиксельной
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


# ── b2-stena-v2-s-etalonom: эталон отдельно + стена рядом (n43) ─────────────

def stena_v2_s_etalonom():
    """ЯДРО ПРЕТЕНЗИИ владельца (PLAN.md такт 2.1, рекомендация 1): на
    `stena-v2.png` эталон виден только ВНУТРИ стены — первая из 19 карточек
    слева сверху, неотличимая от остальных на взгляд. Этот композит ставит
    `reference.png` ОТДЕЛЬНОЙ крупной панелью слева, в рамке GOLD (толще
    обычной — акцентный цвет курса для «это образец», не провал: RED в этом
    файле уже устойчиво значит «дрейф/флаг», см. `emblema_grid`/
    `zum_perekraska` — спутать было бы прямой ошибкой). Стена справа уже по
    ширине, чем исходный файл — её роль «узнаваемая масса результатов», не
    разглядывание каждой карточки по одной (план прямо разрешает её ужать)."""
    ref_path = T21 / "reference.png"
    stena_path = T21 / "stena-v2.png"

    margin, gap = 50, 40
    cell_h = 440
    etalon_w = cell_h                              # референс квадратный (1024×1024)
    stena_w = int(cell_h * 1722 / 990)              # пропорция stena-v2.png сохранена
    cap_h = 96
    title_h = 56
    CW = 2 * margin + gap + etalon_w + stena_w
    CH = title_h + cell_h + cap_h + margin

    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((margin, 14),
           "Эталон отдельно — и восемнадцать карточек, которые ему следуют",
           font=f(22), fill=DEEP)

    ex, ey = margin, title_h
    _paste_contain(im, ref_path, ex, ey, etalon_w, cell_h)
    d.rectangle([ex, ey, ex + etalon_w, ey + cell_h], outline=GOLD, width=9)
    box(d, ex, ey + cell_h + 10, etalon_w, cap_h - 10,
        ["эталон — «Управление проектами»,", "прикладывается к запросу как файл"],
        WARM, tc=GOLDINK, sz=16, outline=GOLD, where="n43-эталон-подпись")

    sx = ex + etalon_w + gap
    _paste_contain(im, stena_path, sx, ey, stena_w, cell_h)
    d.rectangle([sx, ey, sx + stena_w, ey + cell_h], outline=LIGHT, width=3)
    box(d, sx, ey + cell_h + 10, stena_w, cap_h - 10,
        ["стена — эталон + 18 карточек (6 сюжетов × 3 модели)"],
        SURF, tc=DEEP, sz=16, outline=LIGHT, where="n43-стена-подпись")

    save(im, "b2-stena-v2-s-etalonom.png")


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


# ── b2-pobochnyy-effekt: эталон + три лёгких сюжета, та же композиция (n47) ─

def pobochnyy_effekt():
    """PLAN.md такт 2.1 рекомендация 3 (n47 — «побочный эффект» был текстом
    без единого кадра). Эталон + три лёгких сюжета одной модели
    (`gemini-3-pro-image`) в ряд — видно глазами, что копируется не только
    манера, но и вся композиция (два боковых персонажа, раскладка иконок),
    меняется только центральный предмет."""
    cells = [
        (T21 / "reference.png", "эталон", True),
        (T21 / "v2-gemini3pro-python.png", "программирование", False),
        (T21 / "v2-gemini3pro-statistika.png", "статистика", False),
        (T21 / "v2-gemini3pro-kiberbez.png", "кибербезопасность", False),
    ]
    CW = 1988
    margin, gap = 50, 26
    cols = len(cells)
    cellw = (CW - 2 * margin - (cols - 1) * gap) / cols
    cellh = 380
    cap_h = 64
    title_h = 56
    foot_h = 70
    CH = title_h + cellh + cap_h + 20 + foot_h + 10
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((40, 14),
           "google/gemini-3-pro-image — эталон и три лёгких сюжета",
           font=f(22), fill=DEEP)

    for i, (path, cap, is_ref) in enumerate(cells):
        cx = margin + i * (cellw + gap)
        cy = title_h
        _paste_cover(im, path, cx, cy, cellw, cellh)
        oc = GOLD if is_ref else LIGHT
        ow = 8 if is_ref else 3
        d.rectangle([cx, cy, cx + cellw, cy + cellh], outline=oc, width=ow)
        bg = WARM if is_ref else SURF
        tc = GOLDINK if is_ref else DEEP
        box(d, cx, cy + cellh + 10, cellw, cap_h - 10, [cap], bg, tc=tc,
            sz=17, outline=oc, where=f"n47-подпись-{i}")

    foot_y = title_h + cellh + cap_h + 20
    box(d, margin, foot_y, CW - 2 * margin, foot_h - 10,
        ["та же раскладка, другой предмет в центре"], SURF, tc=DEEP, sz=19,
        outline=LIGHT, where="n47-итог")

    save(im, "b2-pobochnyy-effekt.png")


# ── b2-worst-card: эталон + худшая карточка всего замера (n48) ─────────────

def worst_card():
    """PLAN.md такт 2.1 рекомендация 4 (n48 — «провал» был текстом без
    кадра). Худшая карточка замера (`v2-gemini31flash-kulinariya` — три
    провала разом: текст в кадре, светотень, дрейф палитры 36,7%) рядом с
    эталоном. Имя файла латиницей по прямому указанию задания."""
    left = (T21 / "reference.png", ["эталон"], True)
    right = (T21 / "v2-gemini31flash-kulinariya.png",
             ["худшая карточка замера —", "gemini-3.1-flash-image, кулинария"], False)

    cellw, cellh = 460, 460
    margin, gap, cap_h, title_h = 50, 40, 100, 56
    CW = 2 * margin + gap + 2 * cellw
    CH = title_h + cellh + cap_h + margin

    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((margin, 14), "Эталон — и худшая карточка всего замера, рядом",
           font=f(22), fill=DEEP)

    x = margin
    for path, cap_lines, is_ref in (left, right):
        y = title_h
        _paste_cover(im, path, x, y, cellw, cellh)
        oc = GOLD if is_ref else RED
        ow = 9 if is_ref else 7
        d.rectangle([x, y, x + cellw, y + cellh], outline=oc, width=ow)
        tc = GOLDINK if is_ref else RED
        box(d, x, y + cellh + 10, cellw, cap_h - 10, cap_lines, WARM, tc=tc,
            sz=16, outline=oc, where=f"n48-подпись-{cap_lines[0][:10]}")
        x += cellw + gap

    save(im, "b2-worst-card.png")


# ── b2-mascot-reference: референс-кадр героя отдельно (n50) ────────────────

def mascot_reference_fig():
    """PLAN.md такт 2.2 рекомендация 1 (n50 — сцена была дословным промтом
    референса БЕЗ единой картинки). Референс-кадр героя («Лиска») — рамка
    GOLD, подпись — та же фраза, что уже стоит в теле сцены (не придумана
    заново). Холст — банер (≈6,6:1), НЕ квадратный компановка, по тому же
    приёму, что `emblem_file_fig` ниже: n50 несёт четыре текстовых плашки
    (задача, референс-абзац, промт, цена) — полноразмерная картинка (как
    `b2-worst-card.png` и т.п.) столкнула бы их за рабочее поле слайда
    (замерено: первая версия холста 980×670 дала `ПЕРЕПОЛНЕНИЕ`/
    `НЕ ПОМЕСТИЛОСЬ` на пересборке — см. backup n50 за историей)."""
    path = T22 / "mascot-reference.png"
    CW, CH = 1988, 230
    pad = 20
    img_h = CH - 2 * pad
    img_w = int(img_h * 1408 / 768)
    cap_x = pad * 2 + img_w + 30
    cap_w = CW - cap_x - pad

    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    _paste_contain(im, path, pad, pad, img_w, img_h)
    d.rectangle([pad, pad, pad + img_w, pad + img_h], outline=GOLD, width=7)
    box(d, cap_x, pad, cap_w, img_h,
        ["референс-кадр — вход каждого вызова;",
         "дальше герой переносится в сцены правкой по референсу"],
        WARM, tc=GOLDINK, sz=19, outline=GOLD, where="n50-референс-подпись")

    save(im, "b2-mascot-reference.png")


# ── b2-maskot-6-stsen: референс + шесть сцен одного героя (n53) ────────────

def maskot_7_stsen():
    """PLAN.md такт 2.2 рекомендация 2 (n53 — референс отсутствовал на
    галерее, сравнение «держится/уехал» требовало памяти со слайда n50).
    Референс встаёт ПЕРВОЙ позицией, рамка GOLD (остальные — LIGHT, как
    было). 4 колонки × 2 строки вместо 3×2 — семь ячеек не делятся ровно на
    три; выходной файл НЕ переименован (issue #361 решение этой сессии —
    меньше churn трекаемого в git бинарника, см. отчёт)."""
    cells = [
        (T22 / "mascot-reference.png", "референс (вход)", True),
        (T22 / "s1-cover-gpt54img2.png", "обложка курса", False),
        (T22 / "s2-newsletter-gpt54img2.png", "рассылка", False),
        (T22 / "s3-sticker-gpt54img2.png", "стикер", False),
        (T22 / "s4-presentation-gpt54img2.png", "презентация", False),
        (T22 / "s5-faq-gpt54img2.png", "страница вопросов", False),
        (T22 / "s6-merch-mug-gpt54img2.png", "кружка (мерч)", False),
    ]
    CW = 1988
    margin, gap = 50, 26
    cols = 4
    cellw = (CW - 2 * margin - (cols - 1) * gap) / cols
    cellh = 300
    cap_h = 66
    title_h = 56
    row_gap = 24
    rows = 2
    CH = title_h + rows * (cellh + cap_h + row_gap) - row_gap + 20
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((40, 14),
           "Референс плюс шесть сцен — «Лиска», gpt-5.4-image-2",
           font=f(22), fill=DEEP)

    for i, (path, cap, is_ref) in enumerate(cells):
        row, col = divmod(i, cols)
        cx = margin + col * (cellw + gap)
        cy = title_h + row * (cellh + cap_h + row_gap)
        _paste_cover(im, path, cx, cy, cellw, cellh)
        oc = GOLD if is_ref else LIGHT
        ow = 8 if is_ref else 3
        d.rectangle([cx, cy, cx + cellw, cy + cellh], outline=oc, width=ow)
        bg = WARM if is_ref else SURF
        tc = GOLDINK if is_ref else DEEP
        box(d, cx, cy + cellh + 10, cellw, cap_h - 10, [cap], bg, tc=tc,
            sz=16, outline=oc, where=f"маскот7-подпись-{i}")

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


# ── b2-emblem-file: файл знака партнёра сам по себе, мини-врезка (n57) ──────

def emblem_file_fig():
    """PLAN.md такт 2.3 рекомендация 1 (n57 был целиком текстовым — файл
    эмблемы партнёра, предмет сверки перед выпуском, не предъявлен отдельно
    нигде). Холст нарочно сделан широким и низким (≈7,6:1) — `K.figure`
    масштабирует по ширине слайда целиком, и только высокая узость холста
    даёт на кадре МАЛЕНЬКУЮ врезку, а не вторую полноразмерную картинку."""
    path = T23 / "t4-emblem.png"
    CW, CH = 1988, 260
    pad = 20
    img_s = CH - 2 * pad
    cap_x = pad * 2 + img_s + 30
    cap_w = CW - cap_x - pad

    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    _paste_contain(im, path, pad, pad, img_s, img_s)
    d.rectangle([pad, pad, pad + img_s, pad + img_s], outline=GOLD, width=7)
    box(d, cap_x, pad, cap_w, img_s,
        ["файл знака от партнёра — он же", "эталон сверки перед выпуском"],
        WARM, tc=GOLDINK, sz=20, outline=GOLD, where="n57-эмблема-подпись")

    save(im, "b2-emblem-file.png")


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



# ── b2-priyom-takt-21: приём такта 2.1, один сюжет, одна модель, две версии ──

def priyom_takt_21():
    """Кадр приёма такта 2.1 (n46a). Один сюжет и одна модель в двух версиях —
    самый чистый вид разъезда: `gemini3pro` на сюжете `python` держит палитру и
    валит манеру по словесному промту (дрейф 5,3%, запрещённый градиент) и
    держит манеру, роняя палитру, по эталонному кадру (дрейф 18,5%). Числа —
    `stend/zamery-tochka-2-1/palette-graded.json` + `manner-graded.json`,
    построчно. Третья клетка ПУСТАЯ и пунктирная: гибрид (эталон + hex)
    оборван на 2 карточках из 9, канон С6 требует подписывать такую клетку
    «не замерено», а не выводом."""
    cells = [
        (T21 / "v1-gemini3pro-python.png",
         ["hex-коды словами", "палитра держится, дрейф 5,3%",
          "манера сломана: запрещённый градиент"], LIGHT, PALE, DEEP),
        (T21 / "v2-gemini3pro-python.png",
         ["эталонный кадр на входе", "манера держится",
          "палитра не держится, дрейф 18,5%"], LIGHT, PALE, DEEP),
        (None,
         ["эталон и hex-коды разом", "не замерено",
          "прогон оборван: 2 карточки из 9"], GOLD, WARM, GOLDINK),
    ]
    CW = 1988
    margin, gap, cols = 50, 34, 3
    cellw = (CW - 2 * margin - (cols - 1) * gap) / cols
    cellh = 520
    cap_h = 150
    title_h = 56
    CH = title_h + cellh + cap_h + 24
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((40, 14),
           "сюжет «Программирование на Python», google/gemini-3-pro-image",
           font=f(22), fill=DEEP)

    for i, (path, cap, oc, bg, tc) in enumerate(cells):
        cx = margin + i * (cellw + gap)
        cy = title_h
        if path is None:
            dashbox(d, cx, cy, cellw, cellh, GOLD, width=5)
            clabel(d, cx + cellw / 2, cy + cellh / 2 - 16,
                   "клетка пуста", 28, col=GOLDINK, b=True,
                   limit=cellw - 40, where="приём21-пустая-клетка")
        else:
            _paste_cover(im, path, cx, cy, cellw, cellh)
            d.rectangle([cx, cy, cx + cellw, cy + cellh], outline=oc, width=4)
        box(d, cx, cy + cellh + 10, cellw, cap_h - 10, cap, bg, tc=tc,
            sz=18, outline=oc, where=f"приём21-подпись-{i}")

    save(im, "b2-priyom-takt-21.png")


# ── b2-priyom-takt-22: приём такта 2.2, эталон и две сцены одной модели ─────

def priyom_takt_22():
    """Кадр приёма такта 2.2 (n54a). Три настоящих кадра прогона, все
    `openai/gpt-5.4-image-2` — единственная модель такта без композиционного
    дефекта (панели вместо одного героя у `gemini31flash`, двойные панели на
    s6 у `gemini3pro`), поэтому сравнение идёт по признакам героя, а не по
    числу героев в кадре. Слева эталон (рамка GOLD — вход, не результат; он
    же антиприём: три позы бок о бок, очки в двух из трёх). В середине одна
    трудная ось, справа две разом. Числа —
    `stend/zamery-tochka-2-2/final/classification_tochka22.json`, § `scenes`."""
    cells = [
        (T22 / "mascot-reference.png",
         ["эталон героя — вход всех вызовов",
          "три позы бок о бок, очки в двух из трёх:",
          "неоднозначность едет дальше по линейке"], GOLD, WARM, GOLDINK),
        (T22 / "s5-faq-gpt54img2.png",
         ["одна трудная ось: предмет в кадре",
          "12 признаков из 12 у каждой из трёх моделей",
          "ни один признак не потерян"], TEAL, PALE, DEEP),
        (T22 / "s6-merch-mug-gpt54img2.png",
         ["две оси разом: ракурс со спины и предмет",
          "рюкзак потерян у всех трёх моделей",
          "здесь весь дрейф такта — 6 случаев из 6"], RED, WARM, GOLDINK),
    ]
    CW = 1988
    margin, gap, cols = 50, 34, 3
    cellw = (CW - 2 * margin - (cols - 1) * gap) / cols
    cellh = 500
    cap_h = 150
    title_h = 56
    CH = title_h + cellh + cap_h + 24
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((40, 14),
           "герой «Лиска», openai/gpt-5.4-image-2 — эталон на входе и две сцены",
           font=f(22), fill=DEEP)

    for i, (path, cap, oc, bg, tc) in enumerate(cells):
        cx = margin + i * (cellw + gap)
        cy = title_h
        _paste_contain(im, path, cx, cy, cellw, cellh, bg=SURF)
        d.rectangle([cx, cy, cx + cellw, cy + cellh], outline=oc,
                    width=6 if oc in (GOLD, RED) else 4)
        box(d, cx, cy + cellh + 10, cellw, cap_h - 10, cap, bg, tc=tc,
            sz=18, outline=oc, where=f"приём22-подпись-{i}")

    save(im, "b2-priyom-takt-22.png")


# ── b2-priyom-takt-23: приём такта 2.3, область знака крупно на трёх фонах ──

def priyom_takt_23():
    """Кадр приёма такта 2.3 (n63a). Три кропа области знака у ОДНОЙ модели,
    `openai/gpt-5.4-image-2` — той единственной, что дрейфует. Разрез сделан
    по ФОНУ: два бренд-фона с противоположным размером знака (крупный
    `darklarge`, мелкий `cover2`) и светлый фон с тем же мелким размером,
    что в `cover2` (`lightsmall`). Размер меняется внутри дрейфующей пары и
    совпадает у дрейфующей и держащей ячейки — отсюда видно, что виноват
    фон. Рамки кропов взяты из `summary_tochka23.json` § `rows` (`bbox`,
    формат x/y/ширина/высота) с полем 15% — не подобраны на глаз.
    Отличается от зума n60, где сравниваются ДВЕ МОДЕЛИ на одном фоне."""
    cells = [
        (T23 / "t23-darklarge-gpt54img2.png", (518, 118, 667, 616),
         ["фон нарисован палитрой знака, знак крупный",
          "контур книги белый — знак перекрашен"], RED, WARM, GOLDINK),
        (T23 / "t4-cover2-gpt54img2.png", (68, 41, 164, 148),
         ["фон нарисован палитрой знака, знак мелкий",
          "контур книги белый — знак перекрашен"], RED, WARM, GOLDINK),
        (T23 / "t23-lightsmall-gpt54img2.png", (60, 57, 178, 159),
         ["светлый фон, знак того же мелкого размера",
          "контур книги тёмно-синий — знак держится"], TEAL, PALE, DEEP),
    ]
    TARGET_H = 520
    crops = []
    for path, (x, y, w, h), cap, oc, bg, tc in cells:
        src = Image.open(path).convert("RGB")
        pad = max(20, int(0.15 * max(w, h)))
        box_ = (max(0, x - pad), max(0, y - pad),
                min(src.width, x + w + pad), min(src.height, y + h + pad))
        crop = src.crop(box_)
        scale = TARGET_H / crop.height
        crop = crop.resize((int(crop.width * scale), TARGET_H))
        crops.append((crop, cap, oc, bg, tc))

    margin, gap, cap_h, title_h = 50, 40, 120, 56
    CW = 2 * margin + 2 * gap + sum(c.size[0] for c, *_ in crops)
    CH = title_h + TARGET_H + 16 + cap_h + 20
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((40, 14),
           "openai/gpt-5.4-image-2 — область знака крупно, три фона",
           font=f(22), fill=DEEP)

    x = margin
    for crop, cap, oc, bg, tc in crops:
        cw = crop.size[0]
        im.paste(crop, (x, title_h))
        d.rectangle([x, title_h, x + cw, title_h + TARGET_H],
                    outline=oc, width=6)
        box(d, x, title_h + TARGET_H + 16, cw, cap_h, cap, bg, tc=tc,
            sz=18, outline=oc, where=f"приём23-подпись-{cap[0][:14]}")
        x += cw + gap

    save(im, "b2-priyom-takt-23.png")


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


# ── b2-ustroystvo-sverki: сверка перед выпуском — что сработало ───────────

def ustroystvo_sverki():
    """Схема сверки перед выпуском (n63), переписана по замеру, а прежняя
    снята: она рисовала «попиксельное сравнение» рабочим шагом пайплайна.
    Замер это опроверг (`rework/tochka-2-3-issledovanie.md` §2.3,
    `stend/zamery-tochka-2-3/README.md`): попиксельная разница двух
    НЕЗАВИСИМЫХ рендеров держится 0,37–0,72 на любом кадре, включая
    заведомо держащий знак. Работает доля точек в цветах, считанных с
    файла партнёра, и у неё есть своя слепая зона — фон, нарисованный
    палитрой самого знака (6 ячеек, вердикт осмотром). Поэтому развилка
    здесь идёт ПО ФОНУ, а отказавший метод стоит отдельной отбитой
    плашкой внизу, перечёркнутый, — чтобы он читался снятым, а не
    забытым."""
    CW, CH = 2040, 660
    margin = 40
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)

    d.text((margin, 18),
           "сверка перед выпуском наружу — точка, которой у процесса сегодня нет",
           font=f(19), fill=LIGHT)

    nodes = [
        ("Файл знака\nот партнёра", 292),
        ("Цвета знака,\nсчитанные с файла", 322),
        ("Область знака\nв готовом кадре", 304),
        ("Доля точек\nв этих цветах", 282),
    ]
    gap = 38
    y1, h1 = 150, 126
    cy = y1 + h1 / 2
    xs, xcur = [], margin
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
    out_w, out_h = 530, 118
    out_x = fork_x + 72
    out_y_top = y1 - 86
    out_y_bot = y1 + h1 + 22

    arrow(d, fork_x, cy, out_x, out_y_top + out_h / 2, col=TEAL, wd=5)
    box(d, out_x, out_y_top, out_w, out_h,
        ["фон вне палитры знака —", "вердикт выносит число"],
        PALE, tc=DEEP, sz=21, outline=TEAL, where="исход-число")

    arrow(d, fork_x, cy, out_x, out_y_bot + out_h / 2, col=GOLD, wd=5)
    box(d, out_x, out_y_bot, out_w, out_h,
        ["фон в палитре знака —", "вердикт выносит осмотр"],
        WARM, tc=GOLDINK, sz=21, outline=GOLD, where="исход-осмотр")

    clabel(d, out_x + out_w / 2, out_y_bot + out_h + 14,
           "6 ячеек из 18, основание записано в данных", 16, col=MUTE,
           limit=out_w, where="исход-осмотр-подпись")

    # Отказавший метод — отбитой плашкой внизу, с крестом и красной шапкой,
    # чтобы читался СНЯТЫМ, а не забытым.
    sep_y = 448
    d.line([margin, sep_y, CW - margin, sep_y], fill=SOFT_GREY, width=3)
    clabel(d, CW / 2, sep_y + 16, "метод, который напрашивался первым и отказал",
           18, col=RED, b=True, limit=CW - 2 * margin,
           where="отказавший-метод-шапка")

    bw, bh = CW - 2 * margin, 128
    by = sep_y + 58
    box(d, margin, by, bw, bh,
        ["Попиксельное сравнение двух независимых рендеров",
         "0,37–0,72 изменённых точек на любом кадре, включая держащий знак"],
        SOFT_GREY, tc=GREY_TX, sz=22, outline=GREY_FILL,
        where="отказавший-метод")
    xmark(d, margin + 62, by + bh / 2, 26, col=RED, wd=7)
    xmark(d, margin + bw - 62, by + bh / 2, 26, col=RED, wd=7)

    save(im, "b2-ustroystvo-sverki.png")


if __name__ == "__main__":
    copy_steny()
    stena_v2_s_etalonom()
    copy_zamery1_problema()
    pobochnyy_effekt()
    worst_card()
    mascot_reference_fig()
    maskot_7_stsen()
    lineup_4_kandidata()
    emblem_file_fig()
    emblema_grid()
    priyom_takt_21()
    priyom_takt_22()
    priyom_takt_23()
    zum_perekraska()
    shema_postanovka()
    ustroystvo_sverki()
    report()
