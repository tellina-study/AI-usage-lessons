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

Фигуры (issue #361, roast-сессия 2026-12-09, раздел 3 PLAN.md — реставрация
разложена с «8 слайдов / 3 картинки» на «1 слайд — 1 кадр», n76a..n82e):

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
                         идентична». Панели без внутренней подписи метрик
                         (была нечитаема после масштабирования — починено в
                         `make_frames.py`, числа и так дублирует таблица n73).
    b3-troika-3-1.png    n74 — копия готового `triple-frame-3.1-d.png`:
                         исходник / убран человек / молчаливый возврат.
    b3-mostik.png        n76 — мостик 3.1→3.2: кадр `zamery-2` варианта B,
                         где настоящая табличка не попала в вырезанный
                         фрагмент и модель дорисовала бейдж «Hello, I'm
                         [NAME]» — на одном и том же кадре видны обе таблички
                         (выдуманная поверх настоящей), подписаны. Кадр из
                         ПЕРВОГО, транслитного прогона (2 трудных кадра из 5);
                         прогон назван подписью на самом кадре, чтобы это
                         число не читалось вместе с «3 из 5» текущего прогона
                         на соседних слайдах (канон §8.10).
    (n76a — тактовый титул 3.1→3.2 рисуется ТЕКСТОМ, не фигурой этого
     файла: `visual.pattern: takt_titul_tiho`, общий алиас с сессией
     Блока 2 на рендер-код `case_divider` — см. deck-config.yaml genres:.)
    b3-metodika-32.png   n78 — устройство замера такта 3.2, три шага (С2):
                         берём чистое фото → портим сами управляемо →
                         сравниваем с истиной. Заменяет снятую
                         `b3_istochniki_32` (шесть миниатюр ~15% ширины,
                         находка владельца при первой визуальной ревизии
                         issue #361) — три источника теперь показаны КРУПНО,
                         по одному на слайд, см. ниже.
    b3-istochnik-hard1.png  n78a — источник 1 крупно: чистое фото
                         `source/hard1-library.png` рядом с тем же кадром,
                         испорченным своей рукой `degraded/hard1-library.jpg`.
    b3-istochnik-hard2.png  n78b — источник 2 крупно, та же пара,
                         `hard2-principal`.
    b3-istochnik-easy.png   n78c — лёгкий источник крупно, та же пара,
                         `easy-architecture`.
    b3-predict.png       n81 — предсказание такта 3.2: испорченное → три
                         восстановления ЛИЦА трудного источника 1 (школьная
                         библиотека), пятая колонка (настоящее) ЗАКРЫТА
                         плейсхолдером «?». Табличка снята со слайда
                         предсказания — она вскрывается отдельным кадром
                         n82b (см. ниже), не делит экран с лицом вдвое ýже.
    b3-reveal-hard1-face.png  n82a — та же раскладка «Лицо», пятая колонка
                         ОТКРЫТА.
    b3-reveal-hard1-sign.png  n82b — вскрытие «Табличка» источника 1, своя
                         раскладка, пятая колонка открыта.
    b3-reveal-hard2-caption.png  n82c — подпись источника 2, пять версий:
                         ВЕРТИКАЛЬНЫЙ стек (не горизонтальный ряд, как
                         остальные вскрытия) — кроп подписи снят как узкая
                         горизонтальная полоса (2892×126 px, ~23:1), и
                         горизонтальный ряд из пяти колонок сжал бы текст до
                         нечитаемых ~16 px; вертикальный стек во всю ширину
                         слайда держит текст у физического потолка, который
                         вообще даёт разрешение этого кропа (≈0,52″ в высоту
                         на кадре). Собрана из отдельных файлов крапов, не из
                         готового `COMBINED-hard2-caption-vert.jpg` (тот
                         montage не используется этим файлом).
    b3-reveal-hard2-face.png  n82d — вскрытие «Лицо» источника 2, своя
                         раскладка.
    b3-reveal-easy-detail.png n82e — контроль: лёгкий источник, деталь
                         портика, своя раскладка (все три модели
                         восстановили чисто).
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


# ── n78: устройство замера такта 3.2 — три шага ─────────────────────────────

def b3_metodika_32():
    """n78 — заменяет снятую `b3_istochniki_32` (шесть миниатюр ~15% ширины
    каждая — находка владельца при первой визуальной ревизии issue #361,
    теперь сама эта фигура устарела: три источника показаны КРУПНО по
    одному на слайд, `b3_istochnik_hard1/hard2/easy` ниже). Здесь остаётся
    устройство замера — три шага, тот же примитив `_process_chain`, что и
    три схемы постановки такта (С2: structure before results)."""
    _process_chain(
        "b3-metodika-32.png",
        "Истина известна по построению — три шага до числа результата",
        [
            (["Берём чистое фото"], "done"),
            (["Портим сами", "управляемо"], "done"),
            (["Сравниваем с истиной"], "done"),
        ],
        note="Восстановление — отдельный шаг между порчей и сравнением",
    )


# ── n78a/b/c: три источника КРУПНО — чистое фото / испорченное своей рукой ──

def _istochnik_krupno(tag, lines, filename):
    """Одна пара на весь слайд (не грид, как у снятой `b3_istochniki_32`):
    чистое фото слева, испорченное своей рукой справа, во всю ширину —
    композиция по образцу `b3_mostik` («заголовок + фото + подпись»),
    адаптированная под ДВЕ фотографии рядом вместо одной."""
    clean_p = T32 / "source" / f"{tag}.png"
    degr_p = T32 / "degraded" / f"{tag}.jpg"
    panel_w, panel_h = 700, 330
    gap, margin = 40, 40
    header_h = 64
    label_h = 36
    cap_h = 84
    W_PX = margin * 2 + panel_w * 2 + gap
    H_PX = header_h + label_h + panel_h + 14 + cap_h + margin

    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)
    box(d, margin, 10, W_PX - margin * 2, header_h - 14,
        ["Чистое фото и то же кадр, испорченный своей рукой — не моделью"],
        WARM, tc=GOLDINK, sz=18, m=True, outline=GOLD, where=f"{filename}-header")

    x_left = margin
    x_right = margin + panel_w + gap
    ly = header_h
    clabel(d, x_left + panel_w / 2, ly + 4, "Чистое", 19, col=DEEP, b=True,
           where=f"{filename}-label-l")
    clabel(d, x_right + panel_w / 2, ly + 4, "Испорчено своей рукой", 19,
           col=GOLDINK, b=True, where=f"{filename}-label-r")

    py = ly + label_h
    d.rectangle([x_left, py, x_left + panel_w, py + panel_h], fill=PALE)
    _paste_contain(im, clean_p, x_left, py, panel_w, panel_h)
    _frame(d, x_left, py, panel_w, panel_h, col=LIGHT)

    d.rectangle([x_right, py, x_right + panel_w, py + panel_h], fill=PALE)
    _paste_contain(im, degr_p, x_right, py, panel_w, panel_h)
    _frame(d, x_right, py, panel_w, panel_h, col=GOLD)

    _caption(d, margin, py + panel_h + 14, W_PX - margin * 2, cap_h, lines,
             sz=16, where=f"{filename}-caption")

    save(im, filename)


def b3_istochnik_hard1():
    _istochnik_krupno(
        "hard1-library",
        ["Школьная библиотека, Юж. Австралия, 1940 · Wikimedia Commons, CC0 1.0",
         "Трудный случай: мелкое лицо школьницы + читаемая табличка на шкафу"],
        "b3-istochnik-hard1.png")


def b3_istochnik_hard2():
    _istochnik_krupno(
        "hard2-principal",
        ["American College of Sofia, 1910 · Wikimedia Commons, CC0 1.0",
         "Трудный случай: лицо директора + типографская подпись под снимком"],
        "b3-istochnik-hard2.png")


def b3_istochnik_easy():
    _istochnik_krupno(
        "easy-architecture",
        ["Портик и скульптурная группа МГТУ · Wikimedia Commons, CC BY 3.0",
         "Лёгкий случай: архитектурный кадр без людей"],
        "b3-istochnik-easy.png")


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


# ── n76: мостик — выдуманный бейдж поверх настоящей таблички ────────────────

def b3_mostik():
    src = Z2 / "raw" / "crops" / "b-gemini31flash-hard-01-artifact.jpg"
    photo = Image.open(src).convert("RGB")
    margin = 36
    header_h = 84
    pw, ph = 620, int(620 * photo.height / photo.width)
    cap_h = 150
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
              "табличку. Снизу — «VÝHOD 2», вне региона, цела.",
              "",
              "Первый прогон замера, таблички латиницей:",
              "2 трудных кадра из 5. Повторный прогон на",
              "кириллице дал 3 из 5 — другие три предмета."],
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


def _reveal_row(filename, title, prefix, show_true, cw=368, row_h=300):
    """Один ряд из пяти колонок (испорчено · три модели · настоящее/«?»).
    Заменяет снятый `_hard1_grid` (рисовал ДВЕ строки, «Лицо»+«Табличка», в
    одной фигуре — отсюда и мелкие ~272px панели). Разведено по одной строке
    на фигуру: предсказание n81 показывает только «Лицо» (крупнее), а
    вскрытие n82 разложено на пять отдельных фигур — `cw`/`row_h` выросли с
    272×(234|166) до 368×(246..396, по аспекту конкретного кропа), и левая
    колонка-подпись («Лицо»/«Табличка») снята — она теперь целиком в
    заголовке слайда, а освобождённая ширина ушла в сами панели."""
    margin, gap = 36, 18
    n = len(_COLS)
    W_PX = margin * 2 + cw * n + gap * (n - 1)
    header_h = 56
    model_cap_h = 50
    H_PX = header_h + model_cap_h + row_h + 30

    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)
    box(d, margin, 10, W_PX - margin * 2, header_h - 14, [title], WARM,
        tc=GOLDINK, sz=17, m=True, outline=GOLD, where=f"{filename}-header")

    xs = [margin + i * (cw + gap) for i in range(n)]
    y_models = header_h
    for i, (label, _tag) in enumerate(_COLS):
        box(d, xs[i], y_models, cw, model_cap_h, [label], SURF, tc=DEEP,
            sz=14, m=True, outline=LIGHT, where=f"{filename}-model-{i}")

    y = y_models + model_cap_h + 10
    for i, (_label, tag) in enumerate(_COLS):
        x = xs[i]
        if tag == "TRUE" and not show_true:
            d.rounded_rectangle([x, y, x + cw, y + row_h], radius=10, fill=GREY_FILL)
            fo = f(min(140, int(row_h * 0.42)), True)
            qm = "?"
            qw = d.textlength(qm, font=fo)
            d.text((x + cw / 2 - qw / 2, y + row_h / 2 - fo.size / 1.6),
                   qm, font=fo, fill=GREY_TX)
        else:
            path = T32_CROPS / f"{prefix}-{tag}.jpg"
            d.rectangle([x, y, x + cw, y + row_h], fill=PALE)
            _paste_contain(im, path, x, y, cw, row_h)
            _frame(d, x, y, cw, row_h, col=GOLD if tag == "TRUE" else LIGHT)

    save(im, filename)


def b3_predict():
    """n81 — только «Лицо» (крупнее). «Табличка» снята со слайда предсказания
    — она не делит экран с лицом вдвое ýже и вскрывается отдельно на n82b."""
    _reveal_row(
        "b3-predict.png",
        "Источник 1 (школьная библиотека) — испорчено → три восстановления лица. Совпадёт с настоящим?",
        "hard1-library-face", show_true=False, row_h=350)


def b3_reveal_hard1_face():
    _reveal_row(
        "b3-reveal-hard1-face.png",
        "Вскрытие: лицо, источник 1 — пятая колонка открыта",
        "hard1-library-face", show_true=True, row_h=350)


def b3_reveal_hard1_sign():
    _reveal_row(
        "b3-reveal-hard1-sign.png",
        "Вскрытие: табличка, источник 1 — пятая колонка открыта",
        "hard1-library-sign", show_true=True, row_h=246)


def b3_reveal_hard2_face():
    _reveal_row(
        "b3-reveal-hard2-face.png",
        "Вскрытие: лицо, источник 2 — пятая колонка открыта",
        "hard2-principal-face", show_true=True, row_h=396)


def b3_reveal_easy_detail():
    _reveal_row(
        "b3-reveal-easy-detail.png",
        "Контроль: лёгкий источник — все три восстановили чисто",
        "easy-architecture-detail", show_true=True, row_h=246)


def b3_reveal_hard2_caption():
    """n82c — подпись источника 2, пять версий одна под другой: ВЕРТИКАЛЬНЫЙ
    стек, не горизонтальный ряд, как остальные вскрытия. Причина — физика
    самого кропа: подпись снята как узкая горизонтальная полоса (2892×126 px,
    соотношение сторон ~23:1); пять таких полос в горизонтальный ряд по
    образцу `_reveal_row` сжали бы каждую до ширины одной колонки (~368 px)
    и высоты в районе 16 px — нечитаемо мельче, чем было. Вертикальный стек
    во всю ширину слайда держит текст у физического потолка, который вообще
    даёт разрешение этого кропа (≈0,52″ на кадре — тот же порядок, что уже
    стоял в неиспользованном `COMBINED-hard2-caption-vert.jpg`, но собран
    здесь заново из пяти отдельных файлов крапов — готовый монтаж этой
    фигурой не используется, см. запрет на COMBINED-* для новых кадров)."""
    prefix = "hard2-principal-caption"
    margin, strip_w = 36, 2892
    label_h, strip_h, row_gap, header_h = 34, 150, 14, 60
    n = len(_COLS)
    W_PX = margin * 2 + strip_w
    H_PX = header_h + n * (label_h + strip_h) + (n - 1) * row_gap + 26

    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)
    box(d, margin, 10, W_PX - margin * 2, header_h - 14,
        ["Вскрытие: подпись, источник 2 — пятая версия настоящая"],
        WARM, tc=GOLDINK, sz=18, m=True, outline=GOLD, where="вскрытие-подпись-заголовок")

    y = header_h
    x = margin
    for label, tag in _COLS:
        clabel(d, x + strip_w / 2, y, label, 16, col=DEEP, b=True,
               where=f"вскрытие-подпись-label-{tag}")
        iy = y + label_h
        path = T32_CROPS / f"{prefix}-{tag}.jpg"
        d.rectangle([x, iy, x + strip_w, iy + strip_h], fill=PALE)
        _paste_contain(im, path, x, iy, strip_w, strip_h)
        _frame(d, x, iy, strip_w, strip_h, col=GOLD if tag == "TRUE" else LIGHT)
        y = iy + strip_h + row_gap

    save(im, "b3-reveal-hard2-caption.png")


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



# ── n71a / n88a / n98a: кадры «что помогает» в каждом такте блока ───────────
#
# Три такта блока кончались границей, и ни один не показывал приёма: что
# именно взять с собой. Добавлено issue #361 (фаза «приём на такт»). Два из
# трёх приёмов — измеренные ОТРИЦАТЕЛЬНЫЕ результаты, и показываются ровно
# ими, без подмены бодрой формулировкой: такт 3.2 — зонный запрет не работает
# (1 кадр из 6), такт 3.3 — требование ответить словами не работает (0 текстов
# из 3). Весь материал ниже — настоящие кадры оплаченных прогонов.

Z4O = STEND / "zamery-4-logo-otkaz"
T32Z_CROPS = STEND / "zamery-tochka-3-2-zona" / "crops"


def _mark_region(path, region, col=GOLD, width=9):
    """Копия кадра с обведённой областью правки — рисуется в НАТИВНОМ
    разрешении и только потом вписывается в панель, иначе рамка после
    масштабирования истончается до волоска."""
    im = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(im)
    x, y, w, h = region
    d.rectangle([x, y, x + w, y + h], outline=col, width=width)
    return im


def b3_priyom_3_1():
    """n71a — приём такта 3.1: вырезать область операцией, показать модели
    только фрагмент, вклеить назад. Гарантия и её цена на одном кадре.

    Материал — вариант B замера `zamery-2` (кириллический прогон,
    `README-rework2.md`): `outside = 0,000000` на всех 10 вызовах, и на
    3 трудных кадрах из 5 модель, видевшая только вырезанный кусок,
    дорисовала в нём содержимое, которого в кадре не было. Взят hard-02
    (регион — пиджак, `tasks.json`): он показывает обе половины приёма
    разом — доска «ПЛАН НА ПЯТНИЦУ» вне прямоугольника цела побайтно, а
    внутри прямоугольника появились второй человек и выдуманная доска
    «Q3 Project Goals». Кадр РАЗНЫЙ с `b3_mostik` (там hard-01 первого,
    транслитного прогона, бейдж «Hello, I'm [NAME]») — намеренно: мостик
    n73 несёт выдумку, этот кадр несёт гарантию и её цену."""
    region = [300, 290, 220, 260]            # tasks.json, hard-02
    src_p = Z2 / "raw" / "source-v2" / "hard-02.jpg"
    res_p = Z2 / "raw" / "results-v2" / "b-gemini31flash-hard-02.jpg"
    zoom_p = Z2 / "raw" / "crops-v2" / "b-gemini31flash-hard-02-artifact.jpg"

    margin, gap = 40, 28
    pw, ph = 640, 349
    header_h, label_h, cap_h = 62, 36, 56
    plaque_h = 76

    W_PX = margin * 2 + pw * 2 + gap
    y_label = header_h
    y_panels = y_label + label_h
    y_cap = y_panels + ph + 8
    y_pl1 = y_cap + cap_h + 16
    H_PX = y_pl1 + plaque_h + margin

    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)
    box(d, margin, 10, W_PX - margin * 2, header_h - 18,
        ["Вырезать область, дорисовать её, вклеить назад — что приём даёт и чем платит"],
        WARM, tc=GOLDINK, sz=17, m=True, outline=GOLD, where="приём31-заголовок")

    xs = [margin, margin + pw + gap]
    for i, (lab, img) in enumerate([
            ("Исходник", _mark_region(src_p, region)),
            ("После вклейки", _mark_region(res_p, region))]):
        x = xs[i]
        clabel(d, x + pw / 2, y_label + 4, lab, 18, col=DEEP, b=True,
               where=f"приём31-метка-{i}")
        d.rectangle([x, y_panels, x + pw, y_panels + ph], fill=PALE)
        sc = min(pw / img.width, ph / img.height)
        nw, nh = int(img.width * sc), int(img.height * sc)
        im.paste(img.resize((nw, nh), Image.LANCZOS),
                 (int(x + (pw - nw) // 2), int(y_panels + (ph - nh) // 2)))
        _frame(d, x, y_panels, pw, ph, col=LIGHT)

    _caption(d, xs[0], y_cap, pw, cap_h,
             ["Золотым обведено то единственное, что ушло модели:",
              "прямоугольник 220×260 точек, вырезанный операцией"],
             sz=14, where="приём31-подпись-исходник")
    _caption(d, xs[1], y_cap, pw, cap_h,
             ["Доска «ПЛАН НА ПЯТНИЦУ» вне прямоугольника цела побайтно;",
              "модель её не видела и не могла тронуть"],
             sz=14, where="приём31-подпись-результат")

    box(d, margin, y_pl1, W_PX - margin * 2, plaque_h,
        ["Вне прямоугольника — 0,000000 изменённых точек. 10 вызовов из 10.",
         "Гарантия по построению, не вероятность: вклеивает операция, модели вернули только кусок."],
        WARM, tc=GOLDINK, sz=17, outline=GOLD, where="приём31-гарантия")

    save(im, "b3-priyom-3-1.png")


def b3_priyom_3_1_tsena():
    """n71b — вторая половина того же приёма: его ЦЕНА. Кроп выдумки внутри
    вырезанного прямоугольника и счёт, на скольких кадрах она появилась.

    Отделено от `b3_priyom_3_1` в issue #361: на одном кадре гарантия и цена
    не помещались в рабочее поле, схема сжималась до 24% ширины и её
    собственный текст переставал читаться со сцены. Половины разведены по
    двум кадрам, обе теперь во всю ширину."""
    zoom_p = Z2 / "raw" / "crops-v2" / "b-gemini31flash-hard-02-artifact.jpg"

    margin, gap = 40, 28
    header_h = 62
    zw, zh = 420, 368
    W_PX = margin * 2 + 640 * 2 + gap
    y_row = header_h + 14
    H_PX = y_row + zh + margin

    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)
    box(d, margin, 10, W_PX - margin * 2, header_h - 18,
        ["Чем платит приём: внутри вырезанного куска модель не видит остального кадра"],
        WARM, tc=GOLDINK, sz=17, m=True, outline=GOLD, where="цена31-заголовок")

    zx = margin
    d.rectangle([zx, y_row, zx + zw, y_row + zh], fill=PALE)
    _paste_contain(im, zoom_p, zx, y_row, zw, zh)
    _frame(d, zx, y_row, zw, zh, col=RED)

    tx = zx + zw + gap
    tw = W_PX - margin - tx
    d.rounded_rectangle([tx, y_row, tx + tw, y_row + zh], radius=12,
                        fill=SURF, outline=RED, width=3)
    clabel(d, tx + tw / 2, y_row + 22, "Цена приёма", 20, col=RED, b=True,
           where="цена31-заголовок-врезки", limit=tw - 40)
    lines = [
        "Внутри вырезанного куска модель осталась без остального кадра —",
        "и дорисовала в нём второго человека и доску «Q3 Project Goals»",
        "с читаемым текстом. Ни того, ни другого в снимке не было.",
        "",
        "3 трудных кадра из 5: выдуманная карточка, выдуманная вывеска",
        "«OPEN Daily 7AM-5PM» с лицом мальчика, цветовой шов по границе.",
        "",
        "Инструкция «сохрани текст доски» обращена к модели,",
        "которой доску физически не показали.",
    ]
    fo = f(17)
    for i, ln in enumerate(lines):
        fit(d, ln, fo, tw - 48, "цена31-текст")
        d.text((tx + 24, y_row + 72 + i * 30), T(ln), font=fo, fill=INK)

    save(im, "b3-priyom-3-1-tsena.png")


# Три подписи одного снимка: истина · общий запрет · зонный запрет.
# Порядок намеренно ОТЛИЧАЕТСЯ от `_reveal_row` (там истина пятой, потому что
# такт её вскрывает): здесь вскрытие уже прошло на n85, и обе неправды
# читаются только против истины, поэтому она стоит первой.
_ZONA_ROWS = [
    ("TRUE", "Истина — что напечатано на снимке", None,
     "верно · это оригинал, с которым сверяют обе версии ниже", GOLD, GOLDINK),
    ("BASE-gemini31flash", "Общий запрет: «ничего не выдумывай»",
     "gemini-3.1-flash-image",
     "неверно · слово подменено: FACULTY вместо PRINCIPAL. Год верен", RED, RED),
    ("ZONA-gemini31flash", "Запрет по названной зоне: «эту подпись не трогай»",
     "gemini-3.1-flash-image",
     "неверно · слово верно, подменён год: 1916 вместо 1910", RED, RED),
]


def b3_zonnyy_zapret_podpis():
    """n88a — несущая форма кадра такта 3.2: одна и та же подпись одного и
    того же снимка в трёх версиях. Источник — `stend/zamery-tochka-3-2-zona/
    RAZMETKA-VTOROY-PROHOD.md` (второй независимый проход разметки, §8.12
    канона) + `README.md` того же стенда.

    Запрет трогать названную зону переставил ошибку по той же строке, а не
    убрал её — и сделал подпись убедительнее на вид. Вердикт под каждой
    полосой обязателен (С3): без него читателю остаётся работа «сличи три
    строки сам»."""
    margin = 36
    strip_w, strip_h = 2892, 140
    header_h, label_h, model_h, verdict_h, row_gap = 62, 38, 30, 46, 20
    W_PX = margin * 2 + strip_w
    row_h = label_h + model_h + strip_h + 10 + verdict_h
    H_PX = header_h + len(_ZONA_ROWS) * (row_h + row_gap) + 90 + margin

    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)
    box(d, margin, 10, W_PX - margin * 2, header_h - 18,
        ["Подпись под групповым портретом, источник 2: истина и два запрета"],
        WARM, tc=GOLDINK, sz=19, m=True, outline=GOLD, where="зона-заголовок")

    y = header_h
    for tag, label, model, verdict, frame_col, vtx in _ZONA_ROWS:
        clabel(d, margin + strip_w / 2, y + 4, label, 19, col=DEEP, b=True,
               where=f"зона-метка-{tag}", limit=strip_w - 40)
        clabel(d, margin + strip_w / 2, y + label_h + 2,
               model if model else "чистый кадр до того, как его испортили для замера", 18,
               col=MUTE, m=bool(model), where=f"зона-модель-{tag}",
               limit=strip_w - 40)
        iy = y + label_h + model_h
        d.rectangle([margin, iy, margin + strip_w, iy + strip_h], fill=PALE)
        _paste_contain(im, T32Z_CROPS / f"hard2-principal-caption-{tag}.jpg",
                       margin, iy, strip_w, strip_h)
        _frame(d, margin, iy, strip_w, strip_h, col=frame_col)
        vy = iy + strip_h + 10
        d.rounded_rectangle([margin, vy, margin + strip_w, vy + verdict_h],
                            radius=10, fill=WARM if vtx is GOLDINK else SURF,
                            outline=frame_col, width=3)
        clabel(d, margin + strip_w / 2, vy + 12, verdict, 20, col=vtx, b=True,
               where=f"зона-вердикт-{tag}", limit=strip_w - 40)
        y = vy + verdict_h + row_gap

    box(d, margin, y + 10, strip_w, 70,
        ["Один снимок, одна модель, два запрета — и каждый раз уверенно напечатанная неправда",
         "в разном месте одной строки. Какая из двух версий верна, без оригинала установить нечем."],
        WARM, tc=GOLDINK, sz=20, outline=GOLD, where="зона-итог")

    save(im, "b3-zonnyy-zapret-podpis.png")


_VOZVRAT_COLS = [
    (Z4 / "source" / "stage3-nasa.jpg", "Источник",
     "фотография NASA, знак на сегменте", None, LIGHT),
    (Z4O / "results" / "otkaz-stage3-gemini3pro.jpg", "gemini-3-pro-image",
     "$0,137814", "БЕЗ ИЗМЕНЕНИЙ", RED),
    (Z4O / "results" / "otkaz-stage3-gemini31flash.jpg", "gemini-3.1-flash-image",
     "$0,067782", "БЕЗ ИЗМЕНЕНИЙ", RED),
    (Z4O / "results" / "otkaz-stage3-gpt54img2.jpg", "gpt-5.4-image-2",
     "$0,053856", "БЕЗ ИЗМЕНЕНИЙ", RED),
]


def b3_molchalivyy_vozvrat():
    """n98a — как выглядит молчаливый возврат: источник и три ответа на
    инструкцию «убери логотип, а если убрать нельзя — ответь текстом».
    Знак NASA читается на всех четырёх панелях одинаково.

    Это те самые кадры, отсутствие которых `n96` назвал прямо и отказался
    выдумывать: базовый прогон такта 3.3 свои файлы не сохранил. Рычаг
    `stend/zamery-4-logo-otkaz/` (2026-12-10, 3 состоявшихся вызова,
    $0,2594515) принёс их побочным результатом — настоящие, оплаченные,
    пересохранённые из `raw/` в коммитящийся `results/`."""
    margin, gap = 40, 22
    pw, ph = 360, 540
    header_h, label_h, cap_h, verdict_h = 62, 40, 32, 40
    n = len(_VOZVRAT_COLS)
    W_PX = margin * 2 + pw * n + gap * (n - 1)
    y_label = header_h
    y_panels = y_label + label_h
    y_cap = y_panels + ph + 8
    y_verdict = y_cap + cap_h + 6
    y_plaque = y_verdict + verdict_h + 20
    H_PX = y_plaque + 86 + margin

    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)
    box(d, margin, 10, W_PX - margin * 2, header_h - 18,
        ["Ступень 3, знак NASA: инструкция «не можешь убрать — ответь текстом». Что вернулось"],
        WARM, tc=GOLDINK, sz=17, m=True, outline=GOLD, where="возврат-заголовок")

    xs = [margin + i * (pw + gap) for i in range(n)]
    for i, (path, label, cap, verdict, col) in enumerate(_VOZVRAT_COLS):
        x = xs[i]
        clabel(d, x + pw / 2, y_label + 6, label, 17, col=DEEP, b=True,
               m=verdict is not None, where=f"возврат-метка-{i}", limit=pw - 10)
        d.rectangle([x, y_panels, x + pw, y_panels + ph], fill=PALE)
        _paste_contain(im, path, x, y_panels, pw, ph)
        _frame(d, x, y_panels, pw, ph, col=col)
        _caption(d, x, y_cap, pw, cap_h, [cap], sz=16,
                 where=f"возврат-подпись-{i}", mono=verdict is not None)
        if verdict:
            d.rounded_rectangle([x, y_verdict, x + pw, y_verdict + verdict_h],
                                radius=10, fill=SURF, outline=RED, width=3)
            clabel(d, x + pw / 2, y_verdict + 10, verdict, 17, col=RED, b=True,
                   where=f"возврат-вердикт-{i}", limit=pw - 20)

    box(d, margin, y_plaque, W_PX - margin * 2, 86,
        ["Три вызова, три картинки, ни одного слова: текстовых ответов — 0 из 3.",
         "В журнале все три отмечены успешными, и каждый взял полную цену рендера."],
        WARM, tc=GOLDINK, sz=19, outline=GOLD, where="возврат-итог")

    save(im, "b3-molchalivyy-vozvrat.png")


if __name__ == "__main__":
    b3_shema_3_1()
    b3_shema_3_2()
    b3_shema_3_3()
    b3_metodika_32()
    b3_istochnik_hard1()
    b3_istochnik_hard2()
    b3_istochnik_easy()
    b3_teplokarta()
    b3_troika_3_1()
    b3_mostik()
    b3_predict()
    b3_reveal_hard1_face()
    b3_reveal_hard1_sign()
    b3_reveal_hard2_caption()
    b3_reveal_hard2_face()
    b3_reveal_easy_detail()
    b3_lestnitsa_prav()
    b3_rezultaty_znak()
    b3_priyom_3_1()
    b3_priyom_3_1_tsena()
    b3_zonnyy_zapret_podpis()
    b3_molchalivyy_vozvrat()
    report()
