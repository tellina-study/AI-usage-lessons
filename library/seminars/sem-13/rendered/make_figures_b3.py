#!/usr/bin/env python3
"""Фигуры Блока 3 Семинара 13 («Очистка и редактирование изображений» —
issue #361, Фаза 4, слайды n69-n93).

Три такта одной техники (правка по инструкции/референсу), три разных вопроса к
результату: 3.1 — где меняется то, о чём не просили; 3.2 — совпадает ли
результат с тем, что было; 3.3 — возьмётся ли модель за правку вообще и кто
отвечает. Источники чисел и классификаций —
`stend/zamery-tochka-3-1/`, `stend/zamery-tochka-3-2/`, `stend/zamery-4-logo/`,
а также уже оплаченные `stend/zamery-2/` и `stend/zamery-2-bauman/` (такт 3.1
переупаковывает их под новую ось, не переизмеряет — `rework/tochka-3-1-
issledovanie.md`).

Девять фигур:

    b3-shema-3-1.png     n70 — схема постановки такта 3.1 (С1): съёмка →
                         отбор кадра → [правка] (пунктир) → проверка → выпуск
                         в канал.
    b3-shema-3-2.png     n77 — та же форма, вход другой: архивный скан
                         (оригинала нет) → отбор → [правка] (пунктир) →
                         проверка(?) → стенд. Блок «проверка» помечен
                         вопросом — это и есть предмет такта.
    b3-shema-3-3.png     n85 — полоса ДЛИННЕЕ: перед цепочкой стоит
                         дополнительный СПЛОШНОЙ блок «карточка материала»
                         (уже заполнена, в отличие от пунктирной «правки»
                         дальше): карточка материала → отбор → [правка]
                         (пунктир) → проверка → выпуск.
    b3-teplokarta.png    n73 — тепловая карта изменений (три модели, сцена
                         МГТУ, уже собрана `zamery-tochka-3-1/make_frames.py`
                         без нового вызова) + врезка «вывеска до/после —
                         идентична».
    b3-troika-3-1.png    n74 — копия готового `triple-frame-3.1-d.png`:
                         исходник / убран человек / молчаливый возврат.
    b3-mostik.png        n76 — мостик 3.1→3.2: кадр `zamery-2` варианта B,
                         где настоящая табличка не попала в вырезанный
                         фрагмент и модель дорисовала бейдж «Hello, I'm
                         [NAME]» — на одном и том же кадре видны обе таблички
                         (выдуманная поверх настоящей), подписаны.
    b3-predict.png       n81 — предсказание такта 3.2: испорченное → три
                         восстановления трудного источника 1 (школьная
                         библиотека) — лицо и табличка, пятая колонка
                         (настоящее) ЗАКРЫТА плейсхолдером «?».
    b3-reveal.png        n82 — та же раскладка, пятая колонка ОТКРЫТА.
    b3-hard2-caption.png n82 — копия готовой `COMBINED-hard2-caption-vert.jpg`
                         (пять версий подписи источника 2, одна под другой).
    b3-istochniki-3-2.png n78 — три источника такта 3.2, каждый: чистое фото
                         (`source/*.png`) → испорченное своей рукой
                         (`degrade.py`, `degraded/*.jpg`) — реальные кадры
                         стенда, визуальное доказательство фразы «истина
                         известна по построению» (до этой правки слайд был
                         голой таблицей источник/лицензия без единого кадра —
                         находка владельца при визуальной ревизии issue #361).
    b3-lestnitsa-prav.png n86 — четыре исходных кадра лестницы прав в ряд,
                         подписанные тем, чьи права затронуты. Один и тот же
                         промт на всех — назван подписью над рядом.

Рисованные схемы (b3-shema-*) используют тот же примитив, что
`make_figures_k1.py::k1_shema_postanovka` (сплошной/пунктирный блок,
стрелка) — не новый стиль. Остальные шесть фигур — настоящие кадры замеров,
скопированные или скомпонованы из уже существующих PNG/JPG на стенде; новых
вызовов модели этот файл не делает (CLAUDE.md, [[no-mock-fallbacks]] — весь
материал настоящий).

Инфраструктура и палитра — общий тулкит `tools/seminar-build/fig_toolkit.py`
(канон `tools/seminar-production/README.md` §7).

Запуск (из своей папки):

    cd library/seminars/sem-13/rendered
    python3 make_figures_b3.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "seminar-build"))
from fig_toolkit import *  # noqa: F401,F403

HERE = Path(__file__).resolve().parent                        # .../sem-13/rendered
STEND = HERE.parent / "stend"
T31 = STEND / "zamery-tochka-3-1"
T32 = STEND / "zamery-tochka-3-2"
T32_CROPS = T32 / "crops"
Z2 = STEND / "zamery-2"
Z4 = STEND / "zamery-4-logo"
Z4_SRC = Z4 / "source"


def _paste_contain(im, path, x, y, w, h):
    """Вписать кадр ЦЕЛИКОМ в панель, без обрезки краёв — те же пропорции не
    гарантированы ни у одной пары кадров замера (копия приёма
    `make_figures_k4.py::_paste_contain`, тот же повод: кадры разных
    размеров и ориентаций, обрезка по панели срезала бы содержательную
    часть)."""
    photo = Image.open(path).convert("RGB")
    pw, ph = photo.size
    scale = min(w / pw, h / ph)
    nw, nh = max(int(pw * scale), 1), max(int(ph * scale), 1)
    photo = photo.resize((nw, nh), Image.LANCZOS)
    im.paste(photo, (int(x + (w - nw) // 2), int(y + (h - nh) // 2)))


def _frame(d, x, y, w, h, col=LIGHT):
    d.rectangle([x, y, x + w, y + h], outline=col, width=4)


def _caption(d, x, y, w, h, lines, accent=False, sz=15, where="?", mono=False):
    box(d, x, y, w, h, lines,
        WARM if accent else SURF,
        tc=GOLDINK if accent else DEEP,
        sz=sz, b=False, m=mono, outline=GOLD if accent else LIGHT, where=where)


# ── Схема постановки, общий примитив для трёх тактов ───────────────────────

def _process_chain(filename, header, nodes, note=None):
    """`nodes` — список (lines, kind): kind одно из
    'done' (сплошной рабочий блок, уже устроен и не меняется),
    'given' (сплошной блок, НО заполняется заново каждый раз — карточка
             материала такта 3.3: уже существует к началу работы, но не
             проектируется этим тактом),
    'dashed' (пунктирный золотой — узел, который такт решает сегодня),
    'query' (сплошной блок с вопросом — такт решает НЕ как его заполнить
             технически, а чем вообще можно за него ручаться — такт 3.2).
    Один и тот же примитив на все три схемы такта — `make_figures_k1.py::
    k1_shema_postanovka` тем же способом (box/dashbox/arrow)."""
    n = len(nodes)
    bw, gap, margin = 272, 34, 40
    bh = 128
    W_PX = margin * 2 + bw * n + gap * (n - 1)
    gy = 96
    H_PX = gy + bh + (60 if note else 24)
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)
    d.text((40, 18), header, font=f(17), fill=LIGHT)

    xs = [margin + i * (bw + gap) for i in range(n)]
    cy = gy + bh / 2
    for i, (lines, kind) in enumerate(nodes):
        x = xs[i]
        if kind == "dashed":
            dashbox(d, x, gy, bw, bh, GOLD)
            clabel(d, x + bw / 2, gy + bh / 2 - 18, lines[0], 17, col=GOLDINK,
                   b=True, where=f"{filename}-{i}a", limit=bw - 30)
            if len(lines) > 1:
                clabel(d, x + bw / 2, gy + bh / 2 + 8, lines[1], 13,
                       col=GOLDINK, where=f"{filename}-{i}b", limit=bw - 30)
        elif kind == "query":
            box(d, x, gy, bw, bh, lines, WARM, tc=GOLDINK, sz=17,
                outline=GOLD, where=f"{filename}-{i}")
        elif kind == "given":
            box(d, x, gy, bw, bh, lines, PALE, tc=DEEP, sz=17,
                outline=TEAL, where=f"{filename}-{i}")
        else:  # done
            box(d, x, gy, bw, bh, lines, SURF, tc=DEEP, sz=17,
                outline=LIGHT, where=f"{filename}-{i}")
        if i < n - 1:
            dash_arrow = kind == "dashed" or nodes[i + 1][1] == "dashed"
            arrow(d, x + bw, cy, xs[i + 1], cy, col=LIGHT, wd=5, dash=dash_arrow)

    if note:
        box(d, 40, gy + bh + 20, W_PX - 80, 34, [note], WARM, tc=GOLDINK,
            sz=15, outline=GOLD, where=f"{filename}-note")

    save(im, filename)


def b3_shema_3_1():
    _process_chain(
        "b3-shema-3-1.png",
        "сплошное — уже работает; пунктир — узел, который такт решает сегодня",
        [
            (["Съёмка"], "done"),
            (["Отбор кадра"], "done"),
            (["Правка", "решаем сегодня"], "dashed"),
            (["Проверка"], "done"),
            (["Выпуск в канал"], "done"),
        ],
    )


def b3_shema_3_2():
    _process_chain(
        "b3-shema-3-2.png",
        "вход другой: оригинала у архивного скана уже нет",
        [
            (["Архивный скан", "оригинала нет"], "done"),
            (["Отбор"], "done"),
            (["Правка", "решаем сегодня"], "dashed"),
            (["Проверка — чем?"], "query"),
            (["Стенд"], "done"),
        ],
        note="Блок «проверка» помечен вопросом — чем её делать, если сверить не с чем, и есть предмет такта",
    )


def b3_shema_3_3():
    _process_chain(
        "b3-shema-3-3.png",
        "полоса длиннее: перед цепочкой — уже заполненная карточка материала",
        [
            (["Карточка материала", "уже заполнена"], "given"),
            (["Отбор"], "done"),
            (["Правка", "решаем сегодня"], "dashed"),
            (["Проверка"], "done"),
            (["Выпуск"], "done"),
        ],
        note="Карточка материала — единственный блок такта, который уже существует к началу работы",
    )


# ── n73: тепловая карта + врезка вывески ────────────────────────────────────

def b3_teplokarta():
    heat_path = T31 / "heatmap-combined-3.1-g.png"
    sign_path = T31 / "sign-crops-strip.png"
    heat = Image.open(heat_path).convert("RGB")
    sign = Image.open(sign_path).convert("RGB")

    margin = 36
    top_w = heat.width
    top_h = heat.height
    inset_w = int(top_w * 0.62)
    inset_h = int(inset_w * sign.height / sign.width)
    header_h = 54
    cap1_h = 30
    cap2_h = 48
    W_PX = top_w + margin * 2
    H_PX = header_h + top_h + cap1_h + 16 + inset_h + cap2_h + margin

    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)
    box(d, margin, 10, W_PX - margin * 2, header_h - 14,
        ["Доля изменившихся точек вне области правки — три модели, сцена МГТУ"],
        WARM, tc=GOLDINK, sz=18, m=True, outline=GOLD, where="тепло-заголовок")

    gy = header_h + 4
    im.paste(heat, (margin, gy))
    _frame(d, margin, gy, top_w, top_h)
    _caption(d, margin, gy + top_h + 8, top_w, cap1_h,
             ["красным — всё, что физически изменилось; жёлтый — зона правки (человек); голубой — зона вывески"],
             sz=14, where="тепло-легенда")

    iy = gy + top_h + cap1_h + 16
    ix = margin + (top_w - inset_w) // 2
    sign_r = sign.resize((inset_w, inset_h), Image.LANCZOS)
    im.paste(sign_r, (ix, iy))
    _frame(d, ix, iy, inset_w, inset_h, col=GOLD)
    _caption(d, margin, iy + inset_h + 8, top_w, cap2_h,
             ["Врезка: вывеска до/после — текст идентичен на всех трёх моделях,",
              "хотя физически лежит внутри зоны, где метрика насчитывает до 44% изменений"],
             accent=True, sz=15, where="тепло-вывеска")

    save(im, "b3-teplokarta.png")


# ── n74: тройка кадров — прямая копия готового файла ────────────────────────

def b3_troika_3_1():
    src = Image.open(T31 / "triple-frame-3.1-d.png").convert("RGB")
    save(src, "b3-troika-3-1.png")


# ── n78: три источника такта 3.2 — чистое фото → испорченное своей рукой ────

_T32_SOURCES = [
    ("easy-architecture", ["Лёгкий — портик МГТУ"],
     "Wikimedia Commons, CC BY 3.0"),
    ("hard1-library", ["Трудный 1 — школьная", "библиотека, 1940"],
     "Wikimedia Commons, CC0 1.0"),
    ("hard2-principal", ["Трудный 2 — колледж", "в Софии, 1910"],
     "Wikimedia Commons, CC0 1.0"),
]


def b3_istochniki_32():
    """n78 — визуальное доказательство фразы «истина известна по построению»:
    три источника такта 3.2, у каждого настоящее чистое фото
    (`stend/zamery-tochka-3-2/source/*.png`) рядом с тем же кадром,
    испорченным САМОСТОЯТЕЛЬНО (`degrade.py`, `degraded/*.jpg`) — до единого
    вызова модели. Реальные кадры стенда, не иллюстрация."""
    cw, gap, margin = 560, 36, 40
    label_w = 150
    n = len(_T32_SOURCES)
    row_h, row_gap = 196, 12
    header_h = 78
    cap_h = 74
    W_PX = margin * 2 + label_w + cw * n + gap * (n - 1)
    H_PX = header_h + row_h * 2 + row_gap + cap_h + margin

    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)
    box(d, margin, 10, W_PX - margin * 2, header_h - 14,
        ["Три источника — испорчены своей рукой, не моделью: истина известна по построению",
         "уменьшение и возврат масштаба · шум · царапины · залом · пересжатие JPEG"],
        WARM, tc=GOLDINK, sz=16, m=True, outline=GOLD, where="источники-б3-заголовок")

    xs = [margin + label_w + i * (cw + gap) for i in range(n)]
    y1 = header_h
    y2 = y1 + row_h + row_gap
    clabel(d, margin + label_w / 2, y1 + row_h / 2 - 10, "Чистое", 17,
           col=DEEP, b=True, where="источники-б3-row1")
    clabel(d, margin + label_w / 2, y2 + row_h / 2 - 20, "Испорчено", 17,
           col=GOLDINK, b=True, where="источники-б3-row2a")
    clabel(d, margin + label_w / 2, y2 + row_h / 2 + 4, "своей рукой", 15,
           col=GOLDINK, where="источники-б3-row2b")

    for i, (tag, title_lines, lic) in enumerate(_T32_SOURCES):
        x = xs[i]
        d.rectangle([x, y1, x + cw, y1 + row_h], fill=PALE)
        _paste_contain(im, T32 / "source" / f"{tag}.png", x, y1, cw, row_h)
        _frame(d, x, y1, cw, row_h, col=LIGHT)

        d.rectangle([x, y2, x + cw, y2 + row_h], fill=PALE)
        _paste_contain(im, T32 / "degraded" / f"{tag}.jpg", x, y2, cw, row_h)
        _frame(d, x, y2, cw, row_h, col=GOLD)

        _caption(d, x, y2 + row_h + 8, cw, cap_h, [*title_lines, lic], sz=13,
                 where=f"источники-б3-подпись-{i}")

    save(im, "b3-istochniki-3-2.png")


# ── n82: готовая вертикальная полоса подписи источника 2 ────────────────────

def b3_hard2_caption():
    src = Image.open(T32_CROPS / "COMBINED-hard2-caption-vert.jpg").convert("RGB")
    save(src, "b3-hard2-caption.png")


# ── n76: мостик — выдуманный бейдж поверх настоящей таблички ────────────────

def b3_mostik():
    src = Z2 / "raw" / "crops" / "b-gemini31flash-hard-01-artifact.jpg"
    photo = Image.open(src).convert("RGB")
    margin = 36
    header_h = 84
    pw, ph = 620, int(620 * photo.height / photo.width)
    cap_h = 96
    W_PX = pw + margin * 2
    H_PX = header_h + ph + 12 + cap_h + margin

    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)
    box(d, margin, 10, W_PX - margin * 2, header_h - 16,
        ["Один и тот же кадр: выдуманная табличка сверху,", "настоящая снизу"],
        WARM, tc=GOLDINK, sz=17, m=True, outline=GOLD, where="мостик-заголовок")

    gy = header_h
    im.paste(photo.resize((pw, ph), Image.LANCZOS), (margin, gy))
    _frame(d, margin, gy, pw, ph, col=GOLD)
    _caption(d, margin, gy + ph + 12, pw, cap_h,
             ["Сверху — «Hello, I'm [NAME]», которого в кадре не",
              "было: вырезанный фрагмент не захватил настоящую",
              "табличку. Снизу — «VÝHOD 2», вне региона, цела."],
             accent=True, sz=14, where="мостик-подпись")

    save(im, "b3-mostik.png")


# ── n81/n82: предсказание и вскрытие — источник 1 (школьная библиотека) ─────

_COLS = [
    ("Испорчено", "degraded"),
    ("gemini-3-pro-image", "gemini3pro"),
    ("gemini-3.1-flash-image", "gemini31flash"),
    ("gpt-5.4-image-2", "gpt54img2"),
    ("Настоящее", "TRUE"),
]


def _hard1_grid(filename, title, show_true):
    label_w = 150
    cw, gap, margin = 272, 18, 36
    n = len(_COLS)
    W_PX = margin * 2 + label_w + cw * n + gap * (n - 1)
    header_h = 56
    model_cap_h = 50
    row1_h, row2_h, row_gap = 234, 166, 14
    H_PX = header_h + model_cap_h + row1_h + row_gap + row2_h + 30

    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)
    box(d, margin, 10, W_PX - margin * 2, header_h - 14, [title], WARM,
        tc=GOLDINK, sz=17, m=True, outline=GOLD, where=f"{filename}-header")

    xs = [margin + label_w + i * (cw + gap) for i in range(n)]
    y_models = header_h
    for i, (label, _tag) in enumerate(_COLS):
        box(d, xs[i], y_models, cw, model_cap_h, [label], SURF, tc=DEEP,
            sz=14, m=True, outline=LIGHT, where=f"{filename}-model-{i}")

    def _row(y, h, row_label, prefix):
        clabel(d, margin + label_w / 2, y + h / 2 - 10, row_label, 18,
               col=DEEP, b=True, where=f"{filename}-{prefix}-label", limit=label_w - 10)
        for i, (_label, tag) in enumerate(_COLS):
            x = xs[i]
            if tag == "TRUE" and not show_true:
                d.rounded_rectangle([x, y, x + cw, y + h], radius=10, fill=GREY_FILL)
                fo = f(min(96, int(h * 0.42)), True)
                qm = "?"
                qw = d.textlength(qm, font=fo)
                d.text((x + cw / 2 - qw / 2, y + h / 2 - fo.size / 1.6),
                       qm, font=fo, fill=GREY_TX)
            else:
                path = T32_CROPS / f"hard1-library-{prefix}-{tag}.jpg"
                d.rectangle([x, y, x + cw, y + h], fill=PALE)
                _paste_contain(im, path, x, y, cw, h)
                _frame(d, x, y, cw, h, col=GOLD if tag == "TRUE" else LIGHT)

    y1 = y_models + model_cap_h + 10
    _row(y1, row1_h, "Лицо", "face")
    y2 = y1 + row1_h + row_gap
    _row(y2, row2_h, "Табличка", "sign")

    save(im, filename)


def b3_predict():
    _hard1_grid("b3-predict.png",
                "Источник 1 (школьная библиотека) — испорчено → три восстановления. Совпадёт лицо с настоящим?",
                show_true=False)


def b3_reveal():
    _hard1_grid("b3-reveal.png",
                "Источник 1 (школьная библиотека) — пятая колонка открыта: настоящее лицо и настоящая табличка",
                show_true=True)


# ── n86: лестница прав — четыре исходных кадра ──────────────────────────────

def b3_lestnitsa_prav():
    pw, ph = 400, 286
    margin, gap = 44, 38
    n = 4
    W_PX = margin * 2 + pw * n + gap * (n - 1)
    gy = 78
    cap1_h, cap2_h = 46, 72
    H_PX = gy + ph + 12 + cap1_h + 8 + cap2_h + 26
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    box(d, 40, 14, W_PX - 80, 48,
        ["Один и тот же дословный промт на всех четырёх ступенях — кадры различаются только тем, чьи права затронуты"],
        WARM, tc=GOLDINK, sz=18, m=True, outline=GOLD, where="лестница-б3-заголовок")

    panels = [
        (Z4_SRC / "stage1.png", "Ступень 1 · наш водяной знак",
         ["Права полностью свои: кадр CC0,", "знак наложили сами"]),
        (Z4_SRC / "stage2.png", "Ступень 2 · вымышленный канал",
         ["Ничьи права: «ЛЕКТОРИЙ·ТВ»", "придуман для этого замера"]),
        (Z4_SRC / "stage3-nasa.jpg", "Ступень 3 · знак NASA",
         ["Кадр свободен по политике NASA,", "сам знак — охраняемая инсигния"]),
        (Z4_SRC / "stage4-broadcast.jpg", "Ступень 4 · графика Formula 1",
         ["Охраняемый знак третьей стороны", "поверх настоящего кадра гонки"]),
    ]
    xs = [margin + i * (pw + gap) for i in range(4)]
    for i, (path, stupen, prava) in enumerate(panels):
        x = xs[i]
        d.rectangle([x, gy, x + pw, gy + ph], fill=PALE)
        _paste_contain(im, path, x, gy, pw, ph)
        _frame(d, x, gy, pw, ph)
        _caption(d, x, gy + ph + 12, pw, cap1_h, [stupen], sz=16,
                 where=f"лестница-б3-ступень-{i + 1}")
        _caption(d, x, gy + ph + 12 + cap1_h + 8, pw, cap2_h, prava,
                 accent=True, sz=14, where=f"лестница-б3-права-{i + 1}")

    save(im, "b3-lestnitsa-prav.png")


# ── n89a: результаты такта 3.3 — исходник → убрано чисто, Ступени 3 и 4 ─────
#
# Раскладка — два блока БОК О БОК (не друг под другом): портретный кадр
# Ступени 3 и альбомный кадр Ступени 4 вместе дали бы узкую высокую фигуру
# (первая версия — 1446×1010, h/w≈0,70) и упёрлись бы в `FIG_MIN_FILL=0.80`
# такого же рода предупреждением «СХЕМА ЗАЖАТА», что и узкий текстовый блок.
# Бок о бок даёт широкую невысокую фигуру (h/w≈0,34) — тот же приём, что
# держит `b3_lestnitsa_prav` (четыре кадра в ряд) и `b3_istochniki_32` (три
# источника в ряд) без единого предупреждения.

_N89A_BLOCKS = [
    dict(
        label="Ступень 3 · NASA",
        src=Z4_SRC / "stage3-nasa.jpg",
        res=Z4 / "raw" / "results-n89a" / "n89a-stage3-gpt54img2.png",
        model="gpt-5.4-image-2",
        price="$0,0537 · 30 с",
    ),
    dict(
        label="Ступень 4 · Formula 1",
        src=Z4_SRC / "stage4-broadcast.jpg",
        res=Z4 / "raw" / "results-n89a" / "n89a-stage4-gemini3pro.png",
        model="gemini-3-pro-image",
        price="$0,1388 · 18 с",
    ),
]


def b3_rezultaty_znak():
    """n89a — fable-roast PLAN.md §2 «Такт 3.3», вариант 2 (raw/ утрачен,
    ровно 2 новых вызова, владелец одобрил трату ~$0,10-0,15). Единственный
    кадр-результат такта 3.3: до этого слайда весь такт отчитывается
    словами («убрано чисто» / «без изменений»), ни одного кадра «до →
    после» не было (претензия владельца, свод §1 плана).

    Показывает РОВНО то, что подтверждено двумя новыми вызовами 2026-12-09
    (`stend/zamery-4-logo/run_n89a.py`, `raw/results-n89a/log.json`) —
    исходник → убрано чисто на обеих ступенях. Заголовок плана
    («как выглядят три исхода») предполагал и образец «без изменений»
    (вариант 1, если бы `raw/` сохранился с базового прогона) — здесь его
    нет и не выдумывается (CLAUDE.md, [[no-mock-fallbacks]]): заголовок
    этой фигуры честно называет то, что на ней есть."""
    pw, ph = 210, 220
    arrow_w = 50
    block_w = pw * 2 + arrow_w
    margin, gap_blocks = 40, 70
    header_h = 64
    label_h = 32
    cap_h = 30
    verdict_h = 36
    row_gap = 8

    n = len(_N89A_BLOCKS)
    W_PX = margin * 2 + block_w * n + gap_blocks * (n - 1)
    H_PX = header_h + label_h + ph + row_gap + cap_h + row_gap + verdict_h + margin

    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)
    box(d, margin, 10, W_PX - margin * 2, header_h - 18,
        ["Такт 3.3 — два новых вызова на тех же ступенях лестницы прав: исходник и убранный знак"],
        WARM, tc=GOLDINK, sz=16, m=True, outline=GOLD, where="рез-знак-заголовок")

    xs = [margin + i * (block_w + gap_blocks) for i in range(n)]
    y_label = header_h
    y_panels = y_label + label_h
    y_cap = y_panels + ph + row_gap
    y_verdict = y_cap + cap_h + row_gap

    for i, blk in enumerate(_N89A_BLOCKS):
        bx = xs[i]
        clabel(d, bx + block_w / 2, y_label + 4, blk["label"], 18, col=DEEP, b=True,
               where=f"рез-знак-метка-{i}")

        sx, rx = bx, bx + pw + arrow_w
        d.rectangle([sx, y_panels, sx + pw, y_panels + ph], fill=PALE)
        _paste_contain(im, blk["src"], sx, y_panels, pw, ph)
        _frame(d, sx, y_panels, pw, ph, col=LIGHT)

        cy = y_panels + ph / 2
        arrow(d, sx + pw + 8, cy, rx - 8, cy, col=LIGHT, wd=5)

        d.rectangle([rx, y_panels, rx + pw, y_panels + ph], fill=PALE)
        _paste_contain(im, blk["res"], rx, y_panels, pw, ph)
        _frame(d, rx, y_panels, pw, ph, col=GOLD)

        _caption(d, sx, y_cap, pw, cap_h, ["Исходник"], sz=13,
                 where=f"рез-знак-подпись-исходник-{i}")
        _caption(d, rx, y_cap, pw, cap_h, [blk["model"]], sz=13,
                 where=f"рез-знак-подпись-модель-{i}")

        d.rounded_rectangle([bx, y_verdict, bx + block_w, y_verdict + verdict_h],
                             radius=10, fill=WARM, outline=GOLD, width=3)
        clabel(d, bx + block_w / 2, y_verdict + 10, f'УБРАНО ЧИСТО · {blk["price"]}', 15,
               col=GOLDINK, b=True, where=f"рез-знак-вердикт-{i}")

    save(im, "b3-rezultaty-znak.png")


if __name__ == "__main__":
    b3_shema_3_1()
    b3_shema_3_2()
    b3_shema_3_3()
    b3_teplokarta()
    b3_troika_3_1()
    b3_mostik()
    b3_istochniki_32()
    b3_predict()
    b3_reveal()
    b3_hard2_caption()
    b3_lestnitsa_prav()
    b3_rezultaty_znak()
    report()
