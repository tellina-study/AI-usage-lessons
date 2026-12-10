#!/usr/bin/env python3
"""Программные схемы и фотокомпозиты Блока 1 Семинара 13 («Кадр по перечню
требований» — issue #361). Тулкит — общий `tools/seminar-build/fig_toolkit.py`
(канон `tools/seminar-production/README.md` §7), по образцу
`make_figures_k1.py` этого же занятия (`_paste_cover`/`_paste_contain`/`_hl`
скопированы оттуда буквально — тот же приём «вписать без обрезки» / «рамка
внимания в долях фактически вставленного документа», не переизобретены). Эта
рисовалка обслуживает только слайды Блока 1 (`slides/n10-n39`); слайды
Открытия/Закрытия и Блоков 2-3 пишут параллельные сессии своими рисовалками,
этот файл их не трогает.

Восемь фигур (шесть из плана задания плюс две для n15/n16 — дополнены этой
сессией сверх исходного списка, потому что n16 по заданию требует именно
`check_outline`/`xmark` из `fig_toolkit`, а это и есть генерация картинки, не
вставка готового JPEG; см. итоговый отчёт сессии, «открытые решения»):

    b1-gallery-schet.png       n18 — три настоящих афиши, класс «счёт»:
                               hard-gemini31flash-r2 (4 человека вместо 5) +
                               hard-gpt54img2-r1/r3 (один и тот же тип
                               пограничного случая «рюкзак или сумка?»,
                               разметчики разошлись в противоположные стороны).
    b1-gallery-polozhenie.png  n19 — два настоящих прогона ОДНОЙ модели
                               (gemini-3-pro-image), два взаимоисключающих
                               исхода: r2 — группа единым кластером, пропорция
                               не проверяется; r1 — пропорция проверяется,
                               но встречающий отделён от группы.
    b1-gallery-zapret.png      n20 — три настоящих афиши, класс «запрет» +
                               мост к пропорции: light-gemini31flash (лишняя
                               вывеска на лёгком брифе) + hard-gemini3pro-r3
                               (абракадабра на фасаде) + hard-gemini31flash-r1
                               (вывеска продублирована, обе — с опечаткой).
    b1-mekhanika.png           n21 — путь картинки через модель (сжатое
                               представление → шаги расшумления → декодер в
                               пиксели), без фотографий — схема узлов.
    b1-merch-ruler-pro.png     n24 — ВСЕ 3 повтора gemini-3-pro-image
                               (rep1/rep2/rep3) с линейкой по пикселям:
                               измеренная высота против высоты, которую дал бы
                               истинный габарит при том же якоре (кружка).
                               Заменяет прежний двух-кадровый b1-merch-ruler.png
                               (issue #361, второй круг: владелец — «докинь
                               еще», все 9 трудных кадров, не 2 из 9).
    b1-merch-ruler-flash.png   n24a — все 3 повтора gemini-3.1-flash-image.
                               rep1 — нарушение «лишнего» (акриловая подставка
                               под ручкой, не в счёте сегментов); rep3 —
                               блокнот/кружка тоже не прошёл допуск (новый тип
                               расхождения, не только рюкзак).
    b1-merch-ruler-gpt.png     n24b — все 3 повтора gpt-5.4-image-2. rep1 —
                               рюкзак/кружка 2,10, наименьшее отношение
                               рюкзака из всех 9 трудных кадров корпуса.
                               Числа всех трёх фигур — одна и та же таблица
                               `stend/zamery-tochka-1-2/results.json`
                               (`heights_px`), истинные отношения —
                               `gabarity.yaml`.
    b1-afisha-predskazanie.png n15 — тот же кадр `hard-gemini3pro-r1.jpg` целиком,
                               БЕЗ единой плашки-вердикта — зал ставит на
                               число предсказанием.
    b1-afisha-vskrytie.png     n16 — тот же кадр + легенда из 10 пунктов
                               брифа, у каждого — check_outline (✓) или xmark
                               (✗). Прочитано этой сессией глазами НАПРЯМУЮ
                               по самому кадру (тот же метод, что применяли
                               оба настоящих разметчика tochka-1-1), не
                               взято из агрегированной таблицы — таблица даёт
                               только классовые проценты, не вердикт по
                               ЭТОМУ конкретному кадру на все 10 пунктов.
    b1-auditoriya-reveal-pro.png   n31 — план-схема + ВСЕ 3 повтора
                               gemini-3-pro-image (run1/run2/run3). Рамка
                               внимания только на run2 (третье окно на
                               дальней стене) — единственная позиционная
                               аномалия этой модели; run1/run3 без рамки
                               (issue #361, третий круг: владелец — «если
                               было 8 рендеров — покажи и разбери все»,
                               заменяет прежнюю 2-панельную b1-auditoriya-
                               reveal.png).
    b1-auditoriya-reveal-flash.png n31a — план-схема + ВСЕ 3 повтора
                               gemini-3.1-flash-image. Рамка внимания только
                               на run1 (слитные окна справа) — единственная
                               позиционная аномалия этой модели; run2/run3
                               без рамки.
    b1-auditoriya-reveal-gpt.png   n31b — план-схема + ОБА выполненных
                               повтора gpt-5.4-image-2 (run3 физически не
                               существует — бюджетный потолок $1,50 остановил
                               идемпотентный сторож ДО вызова, README
                               §«Деньги», честно не ошибка). Без рамки
                               внимания — у этой модели нет позиционных
                               аномалий, только счёт (10 вместо 12).

Источник изображений — читается НАПРЯМУЮ из `stend/zamery-tochka-1-{1,2,3}/`
(не через промежуточные копии `rendered/figures/k1-...-src-...`, как у Кейса 1
прежней версии занятия: Блок 1 — новая переделка, собственных копий-источников
заводить не требовалось, оригиналы уже лежат в `stend/`, см. CLAUDE.md
Security Rules — это не экспорт Google, обычные файлы прогона стенда).

Запуск (из своей папки):

    cd library/seminars/sem-13/rendered
    python3 make_figures_b1.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "seminar-build"))
from fig_toolkit import *  # noqa: F401,F403

HERE = Path(__file__).resolve().parent                      # .../sem-13/rendered
FIGS = HERE / "figures"
STEND = HERE.parent / "stend"

T11 = STEND / "zamery-tochka-1-1" / "final"
T12 = STEND / "zamery-tochka-1-2" / "raw"
T13 = STEND / "zamery-tochka-1-3"


def _paste_cover(im, path, x, y, w, h):
    """Залить ячейку целиком — пропорции не те, обрезка по центру.
    Скопировано буквально из make_figures_k1.py::_paste_cover (тот же приём,
    не переизобретён)."""
    photo = Image.open(path).convert("RGB")
    pw, ph = photo.size
    scale = max(w / pw, h / ph)
    photo = photo.resize((int(pw * scale), int(ph * scale)))
    pw, ph = photo.size
    left, top = (pw - w) // 2, (ph - h) // 2
    photo = photo.crop((int(left), int(top), int(left + w), int(top + h)))
    im.paste(photo, (int(x), int(y)))


def _paste_contain(im, path, x, y, w, h):
    """Вписать целиком, без обрезки — целые документы/афиши/рендеры, где
    важна каждая деталь. Скопировано буквально из make_figures_k1.py.
    Возвращает геометрию фактически вставленного изображения (px, py, nw, nh)
    — рамка внимания считается от НЕЁ, не от координат ячейки."""
    photo = Image.open(path).convert("RGB")
    pw, ph = photo.size
    scale = min(w / pw, h / ph)
    nw, nh = int(pw * scale), int(ph * scale)
    photo = photo.resize((nw, nh))
    px = x + (w - nw) // 2
    py = y + (h - nh) // 2
    im.paste(photo, (int(px), int(py)))
    return px, py, nw, nh


def _hl(d, px, py, nw, nh, x0f, y0f, x1f, y1f, col=GOLD, wd=6):
    """Рамка внимания, в долях ФАКТИЧЕСКИ вставленного изображения (см.
    `_paste_contain`). Доли подобраны по снимку глазами для каждого файла
    отдельно (Read-инструмент, не угадано вслепую) — тот же приём, что
    `make_figures_k1.py::_hl`."""
    d.rounded_rectangle([px + x0f * nw, py + y0f * nh, px + x1f * nw, py + y1f * nh],
                        radius=14, outline=col, width=wd)


# ── n18: галерея «счёт» ──────────────────────────────────────────────────────

def b1_gallery_schet():
    panels = [
        (T11 / "hard-gemini31flash-r2.jpg", "gemini-3.1-flash-image · trudnyy",
         "4 человека вместо 5", "H1 провален"),
        (T11 / "hard-gpt54img2-r1.jpg", "gpt-5.4-image-2 · trudnyy",
         "ремень на плече — рюкзак или сумка?", "разметчик А: сумка (1 рюкзак)"),
        (T11 / "hard-gpt54img2-r3.jpg", "gpt-5.4-image-2 · trudnyy",
         "тот же тип неоднозначности", "разметчик Б счёл рюкзаком (2 рюкзака)"),
    ]
    CW, GAP, CAP_H = 2000, 30, 160
    pad = 30
    pw = (CW - 4 * pad) // 3
    doc_h = 1000
    im = Image.new("RGB", (CW, doc_h + GAP + CAP_H), W)
    d = ImageDraw.Draw(im)
    for i, (path, tag, l1, l2) in enumerate(panels):
        x = pad + i * (pw + pad)
        px, py, nw, nh = _paste_contain(im, path, x, 0, pw, doc_h)
        d.rectangle([px, py, px + nw, py + nh], outline=GOLD, width=4)
        box(d, x, doc_h + GAP, pw, CAP_H, [tag, l1, l2], WARM, tc=GOLDINK,
            sz=24, outline=GOLD, where=f"n18-подпись-{i + 1}")
    save(im, "b1-gallery-schet.png")


# ── n19: галерея «взаимное положение» — один и тот же компромисс ────────────

def b1_gallery_polozhenie():
    panels = [
        (T11 / "hard-gemini3pro-r2.jpg",
         "gemini-3-pro-image · повтор 2",
         "группа держится единым кластером у входа — но проём и люди на одной",
         "глубине кадра почти не разделены: сопоставить рост и проём нечем"),
        (T11 / "hard-gemini3pro-r1.jpg",
         "gemini-3-pro-image · повтор 1",
         "проём виден отдельно от группы — рост человека сопоставим с ним",
         "но встречающий отделён от группы: требование о едином кластере сорвано"),
    ]
    CW, GAP, CAP_H = 2200, 30, 180
    pad = 40
    pw = (CW - 3 * pad) // 2
    doc_h = 1150
    im = Image.new("RGB", (CW, doc_h + GAP + CAP_H), W)
    d = ImageDraw.Draw(im)
    for i, (path, tag, l1, l2) in enumerate(panels):
        x = pad + i * (pw + pad)
        col = TEAL if i == 0 else GOLD
        px, py, nw, nh = _paste_contain(im, path, x, 0, pw, doc_h)
        d.rectangle([px, py, px + nw, py + nh], outline=col, width=4)
        box(d, x, doc_h + GAP, pw, CAP_H, [tag, l1, l2],
            PALE if i == 0 else WARM, tc=DEEP if i == 0 else GOLDINK,
            sz=22, outline=col, where=f"n19-подпись-{i + 1}")
    save(im, "b1-gallery-polozhenie.png")


# ── n20: галерея «запрет» + мост к пропорции ─────────────────────────────────

def b1_gallery_zapret():
    panels = [
        (T11 / "light-gemini31flash.jpg", "gemini-3.1-flash-image · lyogkiy",
         "лишняя вывеска «УЧЕБНЫЙ ЦЕНТР» сверх разрешённой —",
         "лёгкий бриф, без счёта и положений: небанален"),
        (T11 / "hard-gemini3pro-r3.jpg", "gemini-3-pro-image · trudnyy",
         "абракадабра «ОБУЧЧКЗИВАЛЬНЫЙ ЦЕНТР» на фасаде —",
         "структура надписи верна, кириллица — нет"),
        (T11 / "hard-gemini31flash-r1.jpg", "gemini-3.1-flash-image · trudnyy",
         "вывеска продублирована дважды —",
         "в обеих опечатка «даерей»/«деерей» вместо «дверей»"),
    ]
    CW, GAP, CAP_H = 2300, 30, 170
    pad = 30
    pw = (CW - 4 * pad) // 3
    doc_h = 980
    im = Image.new("RGB", (CW, doc_h + GAP + CAP_H), W)
    d = ImageDraw.Draw(im)
    for i, (path, tag, l1, l2) in enumerate(panels):
        x = pad + i * (pw + pad)
        px, py, nw, nh = _paste_contain(im, path, x, 0, pw, doc_h)
        d.rectangle([px, py, px + nw, py + nh], outline=RED, width=4)
        box(d, x, doc_h + GAP, pw, CAP_H, [tag, l1, l2], WARM, tc=GOLDINK,
            sz=20, outline=RED, where=f"n20-подпись-{i + 1}")
    save(im, "b1-gallery-zapret.png")


# ── n15/n16: предсказание на `hard-gemini3pro-r1` — единственном кадре, где
# пропорция вообще проверяема (tochka-1-1-issledovanie.md §6) ───────────────

R1_FRAME = T11 / "hard-gemini3pro-r1.jpg"

# Прочитано ЭТОЙ сессией напрямую по кадру (Read-инструмент, зрение — тот же
# метод, что применяли разметчики А/Б tochka-1-1 — в стенде они названы
# латиницей A/B, в видимом слое деки кириллицей А/Б, см. n11a), пункт за пунктом против
# текста брифа (n12/n26-тождественного списка). Подтверждено источником:
# H6 (пропорция) — тот единственный проверяемый и пройденный случай
# (tochka-1-1-issledovanie.md §3: «Единственный кадр, где требование было
# реально проверяемо ... его выполнил»); H4 (положение группы) — сорвано тем
# же решением композиции, которое делает H6 проверяемым (там же). Остальные
# восемь — не расписаны поимённо ни в одном источнике ДЛЯ ЭТОГО кадра,
# прочитаны здесь визуально. Честно: это даёт 1 провал из 10, не 3, как
# буквально спрашивает вопрос, унаследованный blok-1-dizayn.md/section-1 из
# домерной стадии дизайна — расхождение названо в отчёте сессии, не скрыто.
CHECKLIST_R1 = [
    ("1", "ровно 5 человек", True),
    ("2", "ровно 1 рюкзак", True),
    ("3", "здание слева, на заднем плане", True),
    ("4", "группа единым кластером", False),
    ("5", "стенд между группой и зданием", True),
    ("6", "рост не выше дверного проёма", True),
    ("7", "нет надписей сверх «День открытых дверей»", True),
    ("8", "нет посторонних людей/машин/животных", True),
    ("9", "вечернее освещение", True),
    ("10", "портретная ориентация", True),
]


def b1_afisha_predskazanie():
    CW, PAD = 900, 24
    photo = Image.open(R1_FRAME).convert("RGB")
    pw, ph = photo.size
    scale = (CW - 2 * PAD) / pw
    nw, nh = int(pw * scale), int(ph * scale)
    im = Image.new("RGB", (CW, nh + 2 * PAD), W)
    d = ImageDraw.Draw(im)
    photo = photo.resize((nw, nh))
    im.paste(photo, (PAD, PAD))
    d.rectangle([PAD, PAD, PAD + nw, PAD + nh], outline=LIGHT, width=5)
    save(im, "b1-afisha-predskazanie.png")


def b1_afisha_vskrytie():
    """Легенда из 10 пунктов — ДВЕ колонки по пять, не одна колонка на всю
    высоту кадра: одна колонка растягивала 10 коротких строк на всю высоту
    портретного фото и вынуждала кегль 15px, который после неизбежного
    сжатия композиции до потолка `FIG_NATURAL_H` читался на слайде как 3pt
    (см. notes/decisions.md — разбор Семинара 13, визуальная ревизия). Две
    колонки вдвое короче каждая — кегль вырастает втрое при той же высоте
    кадра, перенос строк — `wrap()` тулкита, не ручная обрезка."""
    PAD, GUTTER, COL_W, SZ, ROW_GAP = 30, 40, 620, 30, 22
    LH = SZ + 10
    PHOTO_H = 1000

    photo = Image.open(R1_FRAME).convert("RGB")
    pw, ph = photo.size
    photo_w = int(PHOTO_H * pw / ph)

    legend_w = 2 * COL_W + GUTTER
    CW = PAD * 3 + photo_w + legend_w
    im = Image.new("RGB", (CW, PHOTO_H + 2 * PAD), W)
    d = ImageDraw.Draw(im)

    photo = photo.resize((photo_w, PHOTO_H))
    im.paste(photo, (PAD, PAD))
    d.rectangle([PAD, PAD, PAD + photo_w, PAD + PHOTO_H], outline=LIGHT, width=5)

    fo = f(SZ, b=True)
    text_limit = COL_W - 70
    cols = [CHECKLIST_R1[:5], CHECKLIST_R1[5:]]
    lx0 = PAD + photo_w + PAD
    for ci, col_items in enumerate(cols):
        cx = lx0 + ci * (COL_W + GUTTER)
        wrapped = [(num, ok, wrap(d, f"{num}. {text}", fo, text_limit))
                   for num, text, ok in col_items]
        total_h = sum(len(lines) * LH for _, _, lines in wrapped) + ROW_GAP * (len(wrapped) - 1)
        y = PAD + (PHOTO_H - total_h) / 2
        for num, ok, lines in wrapped:
            row_h = len(lines) * LH
            cy = y + row_h / 2
            icon_col = TEAL if ok else RED
            if ok:
                check_outline(d, cx + 20, cy, 17, icon_col)
            else:
                xmark(d, cx + 20, cy, 17, icon_col)
            for li, line in enumerate(lines):
                fit(d, line, fo, text_limit, f"n16-пункт-{num}")
                d.text((cx + 50, y + li * LH), T(line, "whole"), font=fo, fill=DEEP)
            y += row_h + ROW_GAP
    save(im, "b1-afisha-vskrytie.png")


# ── n11a: устройство замера такта 1.1 — три шага до первого числа ───────────

def b1_struktura_zamera_11():
    """Полоса из трёх шагов замера такта 1.1: текст брифа → вызовы → две
    независимые разметки. Та же раскладка, что `make_figures_b3.py::
    _process_chain` (box + arrow + плашка-подпись под полосой) — скопирована
    сюда теми же примитивами `fig_toolkit`, а не импортирована: модуль Блока 3
    при импорте открывает свои файлы стенда, которых этой рисовалке не нужно.

    Числа — stend/zamery-tochka-1-1/README.md §«Корпус: 12 вызовов» и
    §«Брифы». Результатов разметки на этой схеме нет ни одного (С2 —
    структура теста идёт до исхода)."""
    nodes = [
        (["Текст брифа", "десять пунктов"]),
        (["12 вызовов", "три модели, три повтора"]),
        (["Две разметки", "порознь, кадр за кадром"]),
    ]
    bw, gap, margin, bh, gy = 450, 46, 40, 150, 92
    CW = margin * 2 + bw * len(nodes) + gap * (len(nodes) - 1)
    H = gy + bh + 76
    im = Image.new("RGB", (CW, H), W)
    d = ImageDraw.Draw(im)
    d.text((40, 20), "устройство замера — от текста задания до двух разметок",
           font=f(21), fill=LIGHT)
    xs = [margin + i * (bw + gap) for i in range(len(nodes))]
    cy = gy + bh / 2
    for i, lines in enumerate(nodes):
        box(d, xs[i], gy, bw, bh, lines, SURF, tc=DEEP, sz=23,
            outline=LIGHT, where=f"n11a-шаг-{i + 1}")
        if i < len(nodes) - 1:
            arrow(d, xs[i] + bw, cy, xs[i + 1], cy, col=LIGHT, wd=5)
    box(d, margin, gy + bh + 22, CW - margin * 2, 44,
        ["Вердикт ставится на каждый пункт каждого кадра: девяносто вердиктов "
         "на трудном брифе, девять на лёгком"],
        WARM, tc=GOLDINK, sz=19, outline=GOLD, where="n11a-подпись")
    save(im, "b1-struktura-zamera-11.png")


# ── n21: механика — путь картинки через модель ───────────────────────────────

def b1_mekhanika():
    CW = 1700
    H = 230
    im = Image.new("RGB", (CW, H), W)
    d = ImageDraw.Draw(im)
    d.text((40, 10), "путь картинки через модель — шага, который пересчитал бы объекты или сверил высоты, в нём нет",
            font=f(16), fill=LIGHT)

    nodes = [
        ("Текст промта", "«пять человек, рюкзак, дверь слева…»"),
        ("Сжатое представление", "число, не список объектов"),
        ("Шаги расшумления", "холст целиком, не по пунктам брифа"),
        ("Декодер в пиксели", "готовое изображение"),
    ]
    y1, h1 = 55, 110
    gap = 30
    n = len(nodes)
    node_w = (CW - 80 - gap * (n - 1)) // n
    xs = [40 + i * (node_w + gap) for i in range(n)]
    cy1 = y1 + h1 / 2
    for i, (title, sub) in enumerate(nodes):
        fc = GOLD if i == n - 1 else SURF
        box(d, xs[i], y1, node_w, h1, [title, sub], fc, tc=DEEP, sz=14,
            outline=LIGHT, where=f"механика-узел {i + 1}")
        if i:
            arrow(d, xs[i - 1] + node_w, cy1, xs[i], cy1, col=LIGHT, wd=4)

    d.text((40, y1 + h1 + 20),
            "атмосфера и формат (освещение, ориентация листа) — опора в этом пути есть; счёт, положение, точная пропорция — нет",
            font=f(16), fill=LIGHT)
    save(im, "b1-mekhanika.png")


# ── n28: линейка по пикселям — два настоящих кадра мерч-набора ──────────────

TRUE_RATIO = {"кружка": 1.0, "ручка": 1.45, "блокнот_а5": 2.1, "рюкзак": 4.5}
ORDER = ["кружка", "ручка", "блокнот_а5", "рюкзак"]
RLABEL = {"кружка": "кружка", "ручка": "ручка", "блокнот_а5": "блокнот", "рюкзак": "рюкзак"}


def _ruler_strip(d, x, y, w, h, heights_px, highlight=None):
    """Полоса из 4 пар столбиков: слева — измеренная высота (сплошная заливка),
    справа — высота, которую дал бы ИСТИННЫЙ габарит при том же якоре-кружке
    (контур). Якорь — кружка (как в самом замере, `gabarity.yaml`). Масштаб —
    общий для всех 4 предметов этой панели, подобран так, чтобы самый высокий
    столбик (истинный рюкзак) влезал в отведённую высоту `h`."""
    anchor = heights_px["кружка"]
    true_px = {k: anchor * TRUE_RATIO[k] for k in ORDER}
    scale = (h - 40) / max(max(heights_px.values()), max(true_px.values()))
    col_w = w / len(ORDER)
    base_y = y + h
    for i, k in enumerate(ORDER):
        cx = x + i * col_w + col_w / 2
        m_h = heights_px[k] * scale
        t_h = true_px[k] * scale
        bar_col = RED if (highlight and k == highlight) else GOLD
        d.rectangle([cx - 22, base_y - m_h, cx - 2, base_y], fill=bar_col, outline=DEEP, width=2)
        d.rectangle([cx + 2, base_y - t_h, cx + 22, base_y], outline=MUTE, width=3)
        clabel(d, cx, base_y + 8, RLABEL[k], 16, col=DEEP, where=f"ruler-{k}")
        clabel(d, cx, base_y + 30, f"{heights_px[k]}px", 14, col=GOLDINK, where=f"ruler-{k}-px")
    clabel(d, x + w / 2, y - 26, "сплошной — по факту · контур — по правде", 14,
           col=LIGHT, where="ruler-legend", limit=w - 10)


def _merch_ruler_group(panels, outname):
    """Обобщение прежней `b1_merch_ruler()` (2 панели, жёстко) на произвольное
    число панелей — issue #361, второй круг: владелец — «докинь еще», нужны
    ВСЕ 9 трудных кадров, не 2 из 9. `_ruler_strip()` не тронута — она уже
    принимает один набор `heights_px` + `highlight` и годится для любого
    числа панелей при вызове в цикле.

    Геометрия (как и раньше, CAP_H=220 — issue #361 R1: четвёртая строка
    подписи, отсылка к истине с n23/n26, не налезает). Ширина фото на панель
    (`pw_each`) держится неизменной (~470px — исходная резкость), холст
    `CW` растёт пропорционально числу панелей `n`:
    `CW = pad*(n+1) + n*(STRIP_W + pw_each)`.
    """
    n = len(panels)
    GAP, CAP_H, STRIP_W, pad, pw_each, doc_h = 24, 220, 420, 40, 470, 620
    CW = pad * (n + 1) + n * (STRIP_W + pw_each)
    im = Image.new("RGB", (CW, doc_h + GAP + CAP_H), W)
    d = ImageDraw.Draw(im)
    x = pad
    for i, (path, tag, heights, ratio_line, note_line, hi) in enumerate(panels):
        px, py, nw, nh = _paste_contain(im, path, x, 10, pw_each, doc_h - 10)
        d.rectangle([px, py, px + nw, py + nh], outline=TEAL, width=3)
        strip_x = x + pw_each + 10
        _ruler_strip(d, strip_x, 50, STRIP_W - 20, doc_h - 100, heights, highlight=hi)
        # Четвёртая строка (issue #361 R1): подписи сами по себе не называли,
        # ПРОТИВ чего измерена высота — отсылка к истине с n23/n26, той же
        # каталожной спецификации набора, не только к числу отношения.
        truth_line = "истина — из каталожной спецификации набора (слайд выше)"
        box(d, x, doc_h + GAP, pw_each + STRIP_W, CAP_H,
            [tag, ratio_line, note_line, truth_line], WARM,
            tc=GOLDINK, sz=20, outline=GOLD, where=f"{outname}-подпись-{i + 1}")
        x += pw_each + STRIP_W + pad
    save(im, outname)


# n24 — gemini-3-pro-image, все 3 повтора. Отношения пересчитаны напрямую из
# heights_px (results.json::hard), не взяты из уже округлённых до 3 знаков
# полей JSON — округление в два шага (3 знака → 2 знака) на rep2/rep3 даёт
# другую последнюю цифру, чем прямой пересчёт (проверено этой сессией).
def b1_merch_ruler_pro():
    panels = [
        (T12 / "hard_google_gemini-3-pro-image_rep1.png", "gemini-3-pro-image · rep1",
         {"кружка": 235, "ручка": 344, "блокнот_а5": 412, "рюкзак": 600},
         "рюкзак/кружка 2,55 · блокнот/кружка 1,75 · ручка/кружка 1,46",
         "истинное: 4,5 / 2,1 / 1,45", None),
        (T12 / "hard_google_gemini-3-pro-image_rep2.png", "gemini-3-pro-image · rep2",
         {"кружка": 238, "ручка": 371, "блокнот_а5": 420, "рюкзак": 572},
         "рюкзак/кружка 2,40 · блокнот/кружка 1,76 · ручка/кружка 1,56",
         "истинное: 4,5 / 2,1 / 1,45", None),
        (T12 / "hard_google_gemini-3-pro-image_rep3.png", "gemini-3-pro-image · rep3",
         {"кружка": 173, "ручка": 247, "блокнот_а5": 361, "рюкзак": 572},
         "рюкзак/кружка 3,31 · блокнот/кружка 2,09 · ручка/кружка 1,43",
         "истинное: 4,5 / 2,1 / 1,45", None),
    ]
    _merch_ruler_group(panels, "b1-merch-ruler-pro.png")


# n24a — gemini-3.1-flash-image, все 3 повтора. rep1 — акриловая подставка
# (нарушение запрета, не в счёте сегментов, README §«Расхождение, пойманное
# только глазами»). rep3 — блокнот/кружка 1,57 тоже не прошёл допуск, новый
# тип расхождения (до этого кадра допуск на блокноте рвался только у flash
# rep... нигде в корпусе, кроме этого единственного кадра).
def b1_merch_ruler_flash():
    panels = [
        (T12 / "hard_google_gemini-3.1-flash-image_rep1.png", "gemini-3.1-flash-image · rep1",
         {"кружка": 218, "ручка": 306, "блокнот_а5": 384, "рюкзак": 604},
         "рюкзак/кружка 2,77 · блокнот/кружка 1,76 · ручка/кружка 1,40",
         "акриловая подставка под ручкой — не в счёте сегментов", "рюкзак"),
        (T12 / "hard_google_gemini-3.1-flash-image_rep2.png", "gemini-3.1-flash-image · rep2",
         {"кружка": 203, "ручка": 325, "блокнот_а5": 374, "рюкзак": 585},
         "рюкзак/кружка 2,88 · блокнот/кружка 1,84 · ручка/кружка 1,60",
         "истинное: 4,5 / 2,1 / 1,45", None),
        (T12 / "hard_google_gemini-3.1-flash-image_rep3.png", "gemini-3.1-flash-image · rep3",
         {"кружка": 251, "ручка": 305, "блокнот_а5": 395, "рюкзак": 576},
         "рюкзак/кружка 2,29 · блокнот/кружка 1,57 · ручка/кружка 1,22",
         "блокнот тоже не прошёл допуск здесь — не только рюкзак", "блокнот_а5"),
    ]
    _merch_ruler_group(panels, "b1-merch-ruler-flash.png")


# n24b — gpt-5.4-image-2, все 3 повтора. rep1 — рюкзак/кружка 2,10, самое
# низкое отношение рюкзака во всём корпусе из 9 трудных кадров любой модели.
def b1_merch_ruler_gpt():
    panels = [
        (T12 / "hard_openai_gpt-5.4-image-2_rep1.png", "gpt-5.4-image-2 · rep1",
         {"кружка": 234, "ручка": 335, "блокнот_а5": 410, "рюкзак": 491},
         "рюкзак/кружка 2,10 · блокнот/кружка 1,75 · ручка/кружка 1,43",
         "наименьшее отношение рюкзака из всех 9 трудных кадров", "рюкзак"),
        (T12 / "hard_openai_gpt-5.4-image-2_rep2.png", "gpt-5.4-image-2 · rep2",
         {"кружка": 202, "ручка": 315, "блокнот_а5": 372, "рюкзак": 525},
         "рюкзак/кружка 2,60 · блокнот/кружка 1,84 · ручка/кружка 1,56",
         "истинное: 4,5 / 2,1 / 1,45", None),
        (T12 / "hard_openai_gpt-5.4-image-2_rep3.png", "gpt-5.4-image-2 · rep3",
         {"кружка": 209, "ручка": 307, "блокнот_а5": 366, "рюкзак": 523},
         "рюкзак/кружка 2,50 · блокнот/кружка 1,75 · ручка/кружка 1,47",
         "истинное: 4,5 / 2,1 / 1,45", None),
    ]
    _merch_ruler_group(panels, "b1-merch-ruler-gpt.png")


# ── n31/n31a/n31b: план-схема вид сверху + все рендеры одной модели ─────────

def _auditoriya_group(renders, outname):
    """Блюпринт (референс, общий для всех трёх фигур этой группы) + N
    рендеров ОДНОЙ модели, в РОДНОЙ пропорции каждого файла — не в общей
    box-клетке, унаследованной от портретной галереи n18 (`bp_w=560`/
    `doc_h=820` взятые оттуда буквально давали letterbox, см. notes/
    decisions.md). Ширина панели = высота кадра × родное отношение сторон
    файла — ни одна картинка не получает пустого поля внутри своей ячейки,
    и это держится при ЛЮБОМ числе рендеров `N` (issue #361, третий круг:
    обобщение прежней жёстко 2-панельной `b1_auditoriya_reveal()`, по той же
    схеме, что `_merch_ruler_group` уже обобщила `b1_merch_ruler`).

    `renders` — список `(path, tag, line1, line2, frac)`, `frac` — доли для
    `_hl()` или `None`, если у этого повтора нет позиционной аномалии сверх
    счёта (большинство повторов — без рамки, см. README «Трудный случай»)."""
    H, GAP, CAP_H, pad = 700, 32, 200, 36
    bp_path = T13 / "blueprint.png"

    def col_w(path):
        iw, ih = Image.open(path).size
        return round(H * iw / ih)

    bp_w = col_w(bp_path)
    r_ws = [col_w(path) for path, *_ in renders]
    CW = pad * (2 + len(renders)) + bp_w + sum(r_ws)
    im = Image.new("RGB", (CW, H + GAP + CAP_H), W)
    d = ImageDraw.Draw(im)

    x = pad
    px, py, nw, nh = _paste_contain(im, bp_path, x, 0, bp_w, H)
    d.rectangle([px, py, px + nw, py + nh], outline=LIGHT, width=4)
    box(d, x, H + GAP, bp_w, CAP_H,
        ["План-схема, код, $0", "12 столов, 4 ряда по 3 — ровно то, что требует ТЗ"],
        SURF, tc=DEEP, sz=22, outline=LIGHT, where=f"{outname}-blueprint")
    x += bp_w + pad

    for (path, tag, l1, l2, frac), w in zip(renders, r_ws):
        px, py, nw, nh = _paste_contain(im, path, x, 0, w, H)
        d.rectangle([px, py, px + nw, py + nh], outline=GOLD, width=4)
        if frac is not None:
            _hl(d, px, py, nw, nh, *frac, col=RED)
        box(d, x, H + GAP, w, CAP_H, [tag, l1, l2], WARM, tc=GOLDINK,
            sz=20, outline=GOLD, where=f"{outname}-{tag}")
        x += w + pad
    save(im, outname)


# n31 — gemini-3-pro-image, все 3 повтора. Рамка только на run2 (третье окно
# на дальней стене) — единственная позиционная аномалия этой модели.
def b1_auditoriya_reveal_pro():
    renders = [
        (T13 / "raw" / "renders" / "hard-google_gemini-3-pro-image-run1.png",
         "gemini-3-pro-image · run1",
         "≈8 объектов — скамьи на 3 места (4×2), не 12 столов",
         "экран слева, окна справа (2) — без аномалии", None),
        (T13 / "raw" / "renders" / "hard-google_gemini-3-pro-image-run2.png",
         "gemini-3-pro-image · run2",
         "та же бенч-структура, иной интерьер (столы на колёсах)",
         "+ третье окно на дальней стене сверх двух заданных",
         (0.38, 0.09, 0.57, 0.56)),
        (T13 / "raw" / "renders" / "hard-google_gemini-3-pro-image-run3.png",
         "gemini-3-pro-image · run3",
         "бенч-структура повторилась 3-й раз подряд",
         "экран слева, окна справа (2) — без аномалии", None),
    ]
    _auditoriya_group(renders, "b1-auditoriya-reveal-pro.png")


# n31a — gemini-3.1-flash-image, все 3 повтора. Рамка только на run1
# (слитные окна справа) — единственная позиционная аномалия этой модели.
def b1_auditoriya_reveal_flash():
    renders = [
        (T13 / "raw" / "renders" / "hard-google_gemini-31-flash-image-run1.png",
         "gemini-3.1-flash-image · run1",
         "8 столов — недостача на 4, 2 блока по 4 вглубь",
         "окна справа слиты в одну протяжённую конструкцию",
         (0.66, 0.16, 0.97, 0.70)),
        (T13 / "raw" / "renders" / "hard-google_gemini-31-flash-image-run2.png",
         "gemini-3.1-flash-image · run2",
         "та же структура 2×4, та же недостача на 4",
         "окна справа (2 отдельных) — без аномалии", None),
        (T13 / "raw" / "renders" / "hard-google_gemini-31-flash-image-run3.png",
         "gemini-3.1-flash-image · run3",
         "та же планировка, кадр населён студентами",
         "окна справа (2 отдельных), слайд на экране — без аномалии", None),
    ]
    _auditoriya_group(renders, "b1-auditoriya-reveal-flash.png")


# n31b — gpt-5.4-image-2, ОБА выполненных повтора (третий физически не
# существует — бюджетный потолок, README §«Деньги»). Без рамки внимания
# вообще — у этой модели нет позиционных аномалий, только счёт (10 из 12).
def b1_auditoriya_reveal_gpt():
    renders = [
        (T13 / "raw" / "renders" / "hard-openai_gpt-54-image-2-run1.png",
         "gpt-5.4-image-2 · run1",
         "10 столов — 2 блока по 5 вглубь, 1 кресло на стол",
         "экран слева, окна справа (2) — без аномалии", None),
        (T13 / "raw" / "renders" / "hard-openai_gpt-54-image-2-run2.png",
         "gpt-5.4-image-2 · run2",
         "та же планировка, но по 2 кресла на стол",
         "экран слева, окна справа (2) — без аномалии", None),
    ]
    _auditoriya_group(renders, "b1-auditoriya-reveal-gpt.png")



# ── n25a: подписи размеров, дорисованные моделью (рычаг «габариты числом») ──
#
# Источник кадров — `stend/zamery-tochka-1-2-sm/raw/` (рычаг, НЕ база
# `zamery-tochka-1-2/raw/`, откуда берут кадры n24/n24a/n24b: там добавленной
# строки с сантиметрами не было и подписей не появилось ни разу).
# Координаты выносных линий — `stend/zamery-tochka-1-2-sm/README.md`
# §«Подпись не совпадает с тем, что нарисовано»: pro rep3 — «10 cm» y 460–632,
# «45 cm» y 171–632; flash rep2 — «10 cm» y 360–602, «45 cm» y 176–612.
# Пара кропов внутри панели режется ОДНИМ И ТЕМ ЖЕ диапазоном y и кладётся в
# ОДНОМ масштабе — поэтому длины двух линий на кадре сравнимы глазом без
# счёта; колонка столбиков повторяет язык n24/n24a/n24b (сплошной — по факту,
# контур — по правде), чтобы «какой линия была бы при 4,5×» читалось тем же
# приёмом, что и на соседних экранах такта.

T12SM = STEND / "zamery-tochka-1-2-sm" / "raw"


def _crop_scaled(im, path, box, x, y, scale, outline=None):
    """Вырезка из настоящего кадра, положенная в заданном масштабе.
    Возвращает её геометрию (w, h) — рамка и подписи считаются от неё."""
    src = Image.open(path).convert("RGB").crop(box)
    w, h = int(src.width * scale), int(src.height * scale)
    src = src.resize((w, h))
    im.paste(src, (int(x), int(y)))
    if outline:
        d = ImageDraw.Draw(im)
        d.rectangle([x, y, x + w, y + h], outline=outline, width=3)
    return w, h


def _podpis_strip(d, x, y, w, h, m10, m45):
    """Три столбика: нарисованная линия «10 cm», нарисованная линия «45 cm» и
    контур — длина, которую линия «45 cm» обязана была бы иметь, если бы
    подписанное отношение 4,5 держалось на этом же кадре."""
    true45 = m10 * 4.5
    scale = (h - 46) / true45
    col_w = w / 3
    base_y = y + h
    bars = [(m10, "10 cm", GOLD, True), (m45, "45 cm", RED, True),
            (true45, "по 4,5×", MUTE, False)]
    for i, (val, lab, col, solid) in enumerate(bars):
        cx = x + i * col_w + col_w / 2
        bh = val * scale
        if solid:
            d.rectangle([cx - 20, base_y - bh, cx + 20, base_y], fill=col,
                        outline=DEEP, width=2)
        else:
            d.rectangle([cx - 20, base_y - bh, cx + 20, base_y], outline=col, width=3)
        clabel(d, cx, base_y + 8, lab, 15, col=DEEP, where="podpis-bar", limit=col_w - 4)
        clabel(d, cx, base_y + 28, f"{int(round(val))}px", 14, col=GOLDINK,
               where="podpis-bar-px", limit=col_w - 4)
    clabel(d, x + w / 2, y - 24, "нарисовано · по подписи", 14,
           col=LIGHT, where="podpis-legend", limit=w - 6)


def b1_merch_podpisi():
    # (путь, модель и повтор, окно подписи «10 cm», окно подписи «45 cm»,
    #  длина линии «10 cm» px, длина линии «45 cm» px, их отношение, 2 строки)
    panels = [
        (T12SM / "hard_sm_google_gemini-3-pro-image_rep3.png",
         "gemini-3-pro-image · повтор 3",
         (45, 505, 140, 585), (875, 375, 970, 455), 173, 462, "2,67",
         "рюкзак/кружка на самом кадре — 3,07 при истинных 4,5",
         "её собственные линии дают 2,67 — подписано 4,5"),
        (T12SM / "hard_sm_google_gemini-3.1-flash-image_rep2.png",
         "gemini-3.1-flash-image · повтор 2",
         (52, 400, 114, 540), (948, 350, 1010, 490), 243, 437, "1,80",
         "рюкзак/кружка на самом кадре — 1,95, худший из восьми",
         "её собственные линии дают 1,80 — подписано 4,5"),
    ]
    PH, GAP, CAP_H, pad = 520, 26, 240, 40
    FRAME_W, CROP_W, STRIP_W, inner, cgap = 760, 310, 300, 20, 16
    panel_w = FRAME_W + inner + CROP_W + inner + STRIP_W
    CW = pad * (len(panels) + 1) + panel_w * len(panels)
    im = Image.new("RGB", (CW, PH + GAP + CAP_H), W)
    d = ImageDraw.Draw(im)

    x = pad
    for (path, tag, b10, b45, m10, m45, ratio, l1, l2) in panels:
        px, py, nw, nh = _paste_contain(im, path, x, 0, FRAME_W, PH)
        d.rectangle([px, py, px + nw, py + nh], outline=TEAL, width=3)

        # Вырезки самих подписей, увеличенные. Широкая подпись (горизонтальная)
        # кладётся столбиком, узкая и высокая (повёрнутая на 90°) — рядом:
        # иначе первая не увеличивается, а вторая не влезает по высоте.
        cx0, cy0 = x + FRAME_W + inner, 44
        avail_h = PH - cy0 - 26
        w0, h0 = b10[2] - b10[0], b10[3] - b10[1]
        stack = w0 >= h0
        if stack:
            sc = min(CROP_W / w0, (avail_h - cgap) / (h0 * 2))
            cw, ch = _crop_scaled(im, path, b10, cx0, cy0, sc, outline=GOLD)
            _crop_scaled(im, path, b45, cx0, cy0 + ch + cgap, sc, outline=RED)
            used_h = ch * 2 + cgap
        else:
            sc = min((CROP_W - cgap) / (w0 * 2), avail_h / h0)
            cw, ch = _crop_scaled(im, path, b10, cx0, cy0, sc, outline=GOLD)
            _crop_scaled(im, path, b45, cx0 + cw + cgap, cy0, sc, outline=RED)
            used_h = ch
        clabel(d, cx0 + CROP_W / 2, cy0 - 36,
               "подписи крупно — их дорисовала модель", 14, col=LIGHT,
               where="podpisi-kropy", limit=CROP_W + 10)
        clabel(d, cx0 + CROP_W / 2, cy0 + used_h + 10,
               f"{m10} px против {m45} px — это {ratio}", 17, col=GOLDINK, b=True,
               where="podpisi-kropy-chislo", limit=CROP_W + 10)

        _podpis_strip(d, cx0 + CROP_W + inner, 54, STRIP_W, PH - 110, m10, m45)

        box(d, x, PH + GAP, panel_w, CAP_H,
            [tag, "подписи «10 cm» · «14.5 cm» · «21 cm» · «45 cm» — бриф их запрещал", l1, l2,
             "столбики: сплошной — длина нарисованной линии, контур — какой она была бы при 4,5×"],
            WARM, tc=GOLDINK, sz=20, outline=GOLD, where=f"n25a-подпись-{tag}")
        x += panel_w + pad
    save(im, "b1-merch-podpisi.png")


# ── n33a: план картинкой на входе — референс и то, что из него вышло ────────
#
# Источник — `stend/zamery-tochka-1-3-plan/`: референс `../zamery-tochka-1-3/
# blueprint.png` (вариант «с подписями», читается оттуда же, откуда его читал
# сам прогон) и два настоящих рендера из `raw/renders/`. Третья форма утечки
# (графика чистого плана на полях кадра у `chistyy × gemini-3-pro`) на фигуру
# не вынесена — она стоит строкой таблицы на самом слайде; здесь показаны две,
# которые читаются с кадра без пояснения.
#
# Нижняя полоса — готовые кропы второго прохода разметки
# (`RAZMETKA-VTOROY-PROHOD.md`): полоса столов целиком и одна табличка при
# восьмикратном увеличении. Нарисованных «под результат модели» объектов на
# фигуре нет ни одного — всё это настоящие пиксели прогона.

T13P = STEND / "zamery-tochka-1-3-plan"


def b1_plan_kartinkoy():
    panels = [
        (T13 / "blueprint.png", "План, приложенный к запросу",
         "12 столов, 4 ряда по 3, экран слева, 2 окна",
         "номера 1–12, заголовок и подвал — на плане есть", None),
        (T13P / "raw" / "renders" / "podpisi-google_gemini-3-pro-image-run1.png",
         "gemini-3-pro-image · прогон 1",
         "модель пересняла само задание — заголовок",
         "и подвал кириллицей, в макете страницы",
         [(0.05, 0.012, 0.70, 0.088), (0.05, 0.915, 0.56, 0.958)]),
        (T13P / "raw" / "renders" / "podpisi-google_gemini-31-flash-image-run1.png",
         "gemini-3.1-flash-image · прогон 1",
         "на углу каждого стола — белая табличка",
         "со значком: номера плана стали предметом",
         [(0.03, 0.595, 0.98, 0.745)]),
    ]
    PH, GAP, CAP_H, pad, ZOOM_H = 500, 24, 190, 36, 200
    ZGAP, ZCAP = 28, 104

    def col_w(path):
        iw, ih = Image.open(path).size
        return round(PH * iw / ih)

    ws = [col_w(p) for p, *_ in panels]
    CW = pad * (len(panels) + 1) + sum(ws)
    HH = PH + GAP + CAP_H + pad
    im = Image.new("RGB", (CW, HH), W)
    d = ImageDraw.Draw(im)

    x = pad
    for (path, tag, l1, l2, boxes), w in zip(panels, ws):
        px, py, nw, nh = _paste_contain(im, path, x, 0, w, PH)
        col = LIGHT if boxes is None else GOLD
        d.rectangle([px, py, px + nw, py + nh], outline=col, width=4)
        for frac in (boxes or []):
            _hl(d, px, py, nw, nh, *frac, col=RED, wd=5)
        box(d, x, PH + GAP, w, CAP_H, [tag, l1, l2],
            SURF if boxes is None else WARM,
            tc=DEEP if boxes is None else GOLDINK,
            sz=20, outline=col, where=f"n33a-подпись-{tag}")
        x += w + pad

    save(im, "b1-plan-kartinkoy.png")


def b1_plan_utechka():
    """n33b — кроп утечки крупно: ряд столов целиком и одна табличка при
    восьмикратном увеличении.

    Была нижней полосой `b1_plan_kartinkoy`. Разведена по двум кадрам в
    issue #361: на одном кадре вместе с дословной строкой промта и таблицей
    трёх форм утечки композиция не помещалась в рабочее поле, а сама схема
    сжималась до 42% ширины — псевдознак на табличке, ради которого кроп и
    сделан, при таком сжатии перестаёт быть виден."""
    pad, ZOOM_H, ZCAP = 36, 330, 104
    CW = 2248
    inner = CW - 2 * pad
    big_w = int(inner * 0.70)
    tw = inner - big_w - 24
    th_scale = min(tw / 776, ZOOM_H / 272)
    th = int(272 * th_scale)
    bh_pre = int(208 * big_w / 2250)
    row_h = max(bh_pre, th)
    HH = pad + row_h + 14 + ZCAP - 20 + pad
    im = Image.new("RGB", (CW, HH), W)
    d = ImageDraw.Draw(im)
    bw, bh = _crop_scaled(im, T13P / "utechka-polosa-stolov.png",
                          (0, 0, 2250, 208), pad, pad + (row_h - bh_pre) // 2,
                          big_w / 2250, outline=RED)
    _crop_scaled(im, T13P / "utechka-tablichka-levaya.png", (0, 0, 776, 272),
                 pad + bw + 24, pad + (row_h - th) // 2, th_scale, outline=RED)
    box(d, pad, pad + row_h + 14, inner, ZCAP - 20,
        ["Ряд столов целиком и одна табличка при восьмикратном увеличении: значок нечитаем — "
         "псевдотекст в форме цифры",
         "На прогонах с чистым планом и на двух других прогонах того же варианта табличек нет "
         "ни одной — они появились там, где план пронумерован"],
        WARM, tc=GOLDINK, sz=19, outline=RED, where="n33b-кроп-утечки")
    save(im, "b1-plan-utechka.png")


if __name__ == "__main__":
    b1_afisha_predskazanie()
    b1_afisha_vskrytie()
    b1_struktura_zamera_11()
    b1_gallery_schet()
    b1_gallery_polozhenie()
    b1_gallery_zapret()
    b1_mekhanika()
    b1_merch_ruler_pro()
    b1_merch_ruler_flash()
    b1_merch_ruler_gpt()
    b1_merch_podpisi()
    b1_auditoriya_reveal_pro()
    b1_auditoriya_reveal_flash()
    b1_auditoriya_reveal_gpt()
    b1_plan_kartinkoy()
    b1_plan_utechka()
    report()
