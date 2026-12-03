#!/usr/bin/env python3
"""Программные схемы и фотокомпозиты Кейса 1 Семинара 13 («Сертификаты:
генерация или вёрстка»). Тулкит — общий `tools/seminar-build/fig_toolkit.py`
(канон `tools/seminar-production/README.md` §7), по образцу `make_figures_a.py`
(Семинар 12) и `make_figures_k2.py` этого же занятия (`_paste_cover`/
`_paste_contain` скопированы оттуда буквально — тот же приём «залить ячейку» /
«вписать без обрезки», не переизобретены). Эта рисовалка обслуживает только
слайды Кейса 1 (`slides/n05-n16`); слайды других кейсов пишут параллельные
сессии своими рисовалками, этот файл их не трогает.

Три фигуры:

    k1-shema-postanovka.png   n07 — схема С1: список выпускников (таблица,
                              уже есть) → [пунктиром: сборка картинки
                              сертификата — узел, который решает кейс] →
                              печать/рассылка (уже есть). Требования —
                              отдельным текстом на самом слайде, не на схеме.
    k1-raskhozhdeniya.png     n11 — ЧЕТЫРЕ настоящих расхождения способа A,
                              все по форме: `gemini-3-pro-image` №20 (строка
                              заглавными) + `gpt-5.4-image-2` №11/18/19
                              (пропавший пробел «фамилия-инициал»). Вырезки —
                              настоящие PNG прогона, не иллюстрация.
    k1-mekhanika.png          n14 — механика пути картинки через модель
                              (сжатое представление → шаги расшумления →
                              декодер в пиксели, символов как символов в этом
                              пути нет) + ПОД ней три настоящих прогона одного
                              промта (`gemini-3-pro-image`, фамилия «Ivanov A.»,
                              способ A/repro) — буквы идентичны, стиль каждый
                              раз другой.

Источник изображений — копии, уже положенные в `rendered/figures/` с
префиксом `k1-...-src-...` (см. отчёт сессии): `k1-n11-src-*.png` для
расхождений, `k1-n19-src-repro-run{1,2,3}.png` для воспроизводимости.
Рисовалка читает именно эти копии, не `stend/` напрямую — копии и есть
designated-источник коллажей этого кейса.

Запуск (из своей папки):

    cd library/seminars/sem-13/rendered
    python3 make_figures_k1.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "seminar-build"))
from fig_toolkit import *  # noqa: F401,F403

HERE = Path(__file__).resolve().parent                      # .../sem-13/rendered
FIGS = HERE / "figures"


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
    """Вписать целиком, без обрезки — для вырезок, где важна каждая буква.
    Скопировано буквально из make_figures_k2.py::_paste_contain. Возвращает
    геометрию фактически вставленного изображения (px, py, nw, nh) — issue
    #358, галерея n17-n22: разметка рамки-внимания на строке с именем
    считается от ЭТИХ координат, не от координат ячейки, потому что документ
    почти никогда не заполняет ячейку целиком (альбомные и квадратные бланки
    вписываются по-разному)."""
    photo = Image.open(path).convert("RGB")
    pw, ph = photo.size
    scale = min(w / pw, h / ph)
    nw, nh = int(pw * scale), int(ph * scale)
    photo = photo.resize((nw, nh))
    px = x + (w - nw) // 2
    py = y + (h - nh) // 2
    im.paste(photo, (int(px), int(py)))
    return px, py, nw, nh


def _hl(d, px, py, nw, nh, y0f, y1f, x0f=0.07, x1f=0.93, col=GOLD, wd=6):
    """Рамка внимания на строке с именем, в долях ФАКТИЧЕСКИ вставленного
    документа (см. _paste_contain). Доли подобраны по снимку глазами для
    каждого файла отдельно (как и в _name_strip выше) — не угаданы."""
    d.rounded_rectangle([px + x0f * nw, py + y0f * nh, px + x1f * nw, py + y1f * nh],
                        radius=14, outline=col, width=wd)


def _name_strip(path, y0_frac, y1_frac, x0_frac=0.03, x1_frac=0.97):
    """Горизонтальная полоса вокруг строки имени — настоящий кроп реального
    сертификата, координаты подобраны по снимку глазами (не на глаз угадано
    вслепую: каждый файл открыт и проверен Read-инструментом перед тем, как
    эти доли сюда попали)."""
    im = Image.open(path).convert("RGB")
    w, h = im.size
    box_ = (int(w * x0_frac), int(h * y0_frac), int(w * x1_frac), int(h * y1_frac))
    return im.crop(box_)


# ── n07: постановка + схема С1 ──────────────────────────────────────────────

def k1_shema_postanovka():
    im = Image.new("RGB", (1700, 420), W)
    d = ImageDraw.Draw(im)
    d.text((40, 20),
            "сплошное — уже работает; пунктир — узел, который кейс решает сегодня",
            font=f(18), fill=LIGHT)

    y1, h1 = 110, 130
    bw1, bw2, bw3 = 440, 560, 440
    gap = 55
    x1 = 40
    x2 = x1 + bw1 + gap
    x3 = x2 + bw2 + gap
    cy = y1 + h1 / 2

    box(d, x1, y1, bw1, h1,
        ["Список выпускников", "ФИО · курс · дата · номер"],
        SURF, tc=DEEP, sz=19, outline=LIGHT, where="узел-список")
    arrow(d, x1 + bw1, cy, x2, cy, col=LIGHT, wd=5)

    dashbox(d, x2, y1, bw2, h1, GOLD)
    clabel(d, x2 + bw2 / 2, y1 + 34, "Собрать картинку сертификата", 19,
           col=GOLDINK, b=True, where="узел-сборка", limit=bw2 - 40)
    clabel(d, x2 + bw2 / 2, y1 + 70, "решаем сегодня — вопрос этого кейса", 15,
           col=GOLDINK, where="узел-сборка-подпись", limit=bw2 - 40)

    arrow(d, x2 + bw2, cy, x3, cy, col=LIGHT, wd=5, dash=True)
    box(d, x3, y1, bw3, h1,
        ["Печать / рассылка", "тираж уходит выпускникам"],
        SURF, tc=DEEP, sz=19, outline=LIGHT, where="узел-печать")

    y2 = 290
    box(d, 40, y2, 1620, 100,
        ["Требования: имя — побуквенно как в списке; тираж — одна визуальная серия; срок — к пятнице"],
        WARM, tc=DEEP, sz=19, outline=GOLD, where="требования")

    save(im, "k1-shema-postanovka.png")


# ── n11: четыре расхождения — все по форме ──────────────────────────────────

def k1_raskhozhdeniya():
    panels = [
        (FIGS / "k1-n11-src-gemini3pro-20-caps.png", 0.50, 0.70,
         "gemini-3-pro-image · №20", "строка заглавными", LIGHT),
        (FIGS / "k1-n11-src-gpt54-11-nospace.png", 0.48, 0.66,
         "gpt-5.4-image-2 · №11", "пропал пробел", GOLD),
        (FIGS / "k1-n11-src-gpt54-18-nospace.png", 0.48, 0.66,
         "gpt-5.4-image-2 · №18", "пропал пробел", GOLD),
        # y0/y1 поправлены issue #358 (разбор по «скрины слишком мелкие»):
        # при увеличении панели 0.48-0.66 стало видно, что верх буквы «Т»
        # обрезан — строка на этом документе стоит на холсте выше, чем на
        # остальных трёх. 0.40-0.60 ловит строку целиком, проверено глазами.
        (FIGS / "k1-n11-src-gpt54-19-nospace.png", 0.40, 0.60,
         "gpt-5.4-image-2 · №19", "пропал пробел", GOLD),
    ]
    # Было: короб ph=330px на панель — вырезка строки имени (широкая, тонкая
    # полоса) заполняла внутри него по высоте только 55-76px, 77-83% короба
    # оставались пустым полем. py=60 держал банер-заголовок, дублировавший
    # assertion/Visual слайда. Issue #358 (владелец: «скрины слишком
    # мелкие») — короб ужат по фактическому содержимому, банер снят:
    # итоговый canvas упал с 1900×560 до 1900×264 (-53% высоты), что при
    # том же потолке высоты на слайде (`figure()`) даёт вырезкам в ~2.1
    # раза больший физический размер на кадре.
    CW, CH = 1900, 264
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)

    pad = 30
    pw = (CW - 5 * pad) // 4
    ph = 120
    py = 20
    for i, (path, y0, y1, model_tag, defect, col) in enumerate(panels):
        px = pad + i * (pw + pad)
        crop = _name_strip(path, y0, y1)
        d.rectangle([px, py, px + pw, py + ph], outline=col, width=4)
        cw, ch = crop.size
        scale = min((pw - 16) / cw, (ph - 16) / ch)
        nw, nh = int(cw * scale), int(ch * scale)
        crop = crop.resize((nw, nh))
        ix = px + (pw - nw) // 2
        iy = py + (ph - nh) // 2
        im.paste(crop, (ix, iy))
        cap_y = py + ph + 14
        box(d, px, cap_y, pw, 90, [model_tag, defect], SURF, tc=DEEP, sz=16,
            outline=col, where=f"подпись-{i + 1}")

    save(im, "k1-raskhozhdeniya.png")


# ── n14: механика + воспроизводимость ───────────────────────────────────────

def k1_mekhanika():
    CW = 1700
    TOP_H = 210
    BOT_H = 300
    im = Image.new("RGB", (CW, TOP_H + BOT_H + 15), W)
    d = ImageDraw.Draw(im)

    d.text((40, 10), "путь картинки через модель — символов как символов в нём нет",
            font=f(17), fill=LIGHT)

    nodes = [
        ("Текст промта", "«СЕРТИФИКАТ … {фамилия}»"),
        ("Сжатое представление", "число, не буквы"),
        ("Шаги расшумления", "холст целиком, не по строкам"),
        ("Декодер в пиксели", "готовое изображение"),
    ]
    y1, h1 = 48, 95
    gap = 28
    n = len(nodes)
    node_w = (CW - 80 - gap * (n - 1)) // n
    xs = [40 + i * (node_w + gap) for i in range(n)]
    cy1 = y1 + h1 / 2
    for i, (title, sub) in enumerate(nodes):
        fc = GOLD if i == n - 1 else SURF
        box(d, xs[i], y1, node_w, h1, [title, sub], fc, tc=DEEP, sz=15,
            outline=LIGHT, where=f"механика-узел {i + 1}")
        if i:
            arrow(d, xs[i - 1] + node_w, cy1, xs[i], cy1, col=LIGHT, wd=4)

    y_label = TOP_H
    d.line([40, y_label, CW - 40, y_label], fill=PALE, width=2)
    d.text((40, y_label + 8),
            "один и тот же промт, та же модель, три прогона — буквы совпадают, стиль нет",
            font=f(17), fill=LIGHT)

    panels = [
        (FIGS / "k1-n19-src-repro-run1.png", "прогон 1 · способ A"),
        (FIGS / "k1-n19-src-repro-run2.png", "прогон 2 · повтор"),
        (FIGS / "k1-n19-src-repro-run3.png", "прогон 3 · повтор"),
    ]
    pad = 36
    pw = (CW - 4 * pad) // 3
    ph = BOT_H - 70
    py = y_label + 42
    for i, (path, tag) in enumerate(panels):
        px = pad + i * (pw + pad)
        _paste_cover(im, path, px, py, pw, ph)
        d.rectangle([px, py, px + pw, py + ph], outline=LIGHT, width=3)
        box(d, px, py + ph + 8, pw, 40, [tag], SURF, tc=DEEP, sz=13,
            outline=LIGHT, where=f"repro-подпись-{i + 1}")

    save(im, "k1-mekhanika.png")


# ── n17-n22: галерея настоящих изображений, крупно, целыми документами ────
# issue #358 — запрос владельца: минимум 5 разнообразных крупных читаемых
# примеров поверх уже разобранного на n09-n16, плюс один новый пример на
# сертификате самого курса (МГТУ им. Н.Э. Баумана). Все источники — уже
# существующие PNG настоящих прогонов; эта секция их только компонует
# (_paste_contain — без обрезки буквы), новых генераций нет.

def k1_galereya_kaps():
    """n17 — целый документ №20, расхождение регистра строки с именем."""
    # Банер-заголовок снят (issue #358, владелец: «скрины слишком мелкие») —
    # дублировал assertion/Visual слайда и отъедал высоту у документа без
    # пользы; LBL_H ужат до небольшого верхнего поля.
    CW, LBL_H, DOC_H, GAP, CAP_H = 1500, 16, 660, 18, 130
    im = Image.new("RGB", (CW, LBL_H + DOC_H + GAP + CAP_H), W)
    d = ImageDraw.Draw(im)
    px, py, nw, nh = _paste_contain(im, FIGS / "k1-n11-src-gemini3pro-20-caps.png",
                                     40, LBL_H, CW - 80, DOC_H)
    d.rectangle([px, py, px + nw, py + nh], outline=LIGHT, width=3)
    _hl(d, px, py, nw, nh, 0.50, 0.70, col=GOLD)
    box(d, 40, LBL_H + DOC_H + GAP, CW - 80, CAP_H,
        ["«Пёрышкин-Заболотный И. В.» — буквы верны, регистр заглавный",
         "вместо обычного; остальной бланк и соседние поля не затронуты"],
        WARM, tc=GOLDINK, sz=19, outline=GOLD, where="n17-подпись")
    save(im, "k1-galereya-kaps.png")


def k1_galereya_probel():
    """n18 — два целых документа №18/№19, один и тот же сбой одной модели."""
    # Банер снят (issue #358, «скрины слишком мелкие») — см. k1_galereya_kaps.
    CW, LBL_H, DOC_H, GAP, CAP_H = 1700, 16, 740, 16, 110
    im = Image.new("RGB", (CW, LBL_H + DOC_H + GAP + CAP_H), W)
    d = ImageDraw.Draw(im)
    pad = 40
    pw = (CW - 3 * pad) // 2
    # доли строки с именем — у каждого документа свои (модель рисует бланк
    # каждый раз заново, общего шаблона нет): подобраны по снимку глазами
    # отдельно для №18 и №19, те же 0.48/0.66 из n11 на №19 легли на
    # «Дата:/Номер:» — там это было кропом НАЗВАНИЯ строки (допустимая
    # неточность для тонкой вырезки), здесь рамка внимания рисуется поверх
    # целого документа, и неточность сразу видна.
    panels = [
        (FIGS / "k1-n11-src-gpt54-18-nospace.png", 0.52, 0.65, "gpt-5.4-image-2 · №18",
         "пропал пробел перед «О. Ё.»"),
        (FIGS / "k1-n11-src-gpt54-19-nospace.png", 0.42, 0.56, "gpt-5.4-image-2 · №19",
         "пропал пробел перед «Э. Ю.»"),
    ]
    for i, (path, y0, y1, tag, defect) in enumerate(panels):
        x = pad + i * (pw + pad)
        px, py, nw, nh = _paste_contain(im, path, x, LBL_H, pw, DOC_H)
        d.rectangle([px, py, px + nw, py + nh], outline=GOLD, width=3)
        _hl(d, px, py, nw, nh, y0, y1, col=GOLD)
        box(d, x, LBL_H + DOC_H + GAP, pw, CAP_H, [tag, defect], WARM, tc=GOLDINK,
            sz=17, outline=GOLD, where=f"n18-подпись-{i + 1}")
    save(im, "k1-galereya-probel.png")


def k1_galereya_stil():
    """n19 — три целых документа одного промта, визуальный разброс стиля."""
    CW, LBL_H, DOC_H, GAP, CAP_H = 2040, 46, 560, 16, 90
    im = Image.new("RGB", (CW, LBL_H + DOC_H + GAP + CAP_H), W)
    d = ImageDraw.Draw(im)
    d.text((40, 10),
            "один промт, одна модель, три прогона — буквы совпадают, стиль нет",
            font=f(18), fill=LIGHT)
    pad = 40
    pw = (CW - 4 * pad) // 3
    panels = [
        (FIGS / "k1-n19-src-repro-run1.png", "прогон 1 · плоская графика"),
        (FIGS / "k1-n19-src-repro-run2.png", "прогон 2 · другой декор"),
        (FIGS / "k1-n19-src-repro-run3.png", "прогон 3 · фотореализм, стол"),
    ]
    for i, (path, tag) in enumerate(panels):
        x = pad + i * (pw + pad)
        px, py, nw, nh = _paste_contain(im, path, x, LBL_H, pw, DOC_H)
        d.rectangle([px, py, px + nw, py + nh], outline=LIGHT, width=3)
        box(d, x, LBL_H + DOC_H + GAP, pw, CAP_H, [tag], SURF, tc=DEEP,
            sz=16, outline=LIGHT, where=f"n19-подпись-{i + 1}")
    save(im, "k1-galereya-stil.png")


def k1_galereya_legkiy_trudnyy():
    """n20 — лёгкий случай (верно) и трудный случай (пробел пропал), одна модель."""
    # Банер снят (issue #358, «скрины слишком мелкие») — см. k1_galereya_kaps.
    CW, LBL_H, DOC_H, GAP, CAP_H = 1700, 16, 740, 16, 120
    im = Image.new("RGB", (CW, LBL_H + DOC_H + GAP + CAP_H), W)
    d = ImageDraw.Draw(im)
    pad = 40
    pw = (CW - 3 * pad) // 2
    panels = [
        (FIGS / "k1-n20-src-gpt54-02-easy.png", 0.52, 0.70, TEAL,
         "№02 · «Smith J.» — лёгкий случай", "текст верен полностью"),
        (FIGS / "k1-n11-src-gpt54-18-nospace.png", 0.52, 0.65, GOLD,
         "№18 · «Муравьёва-Залесская О. Ё.» — трудный", "пробел перед «О. Ё.» пропал"),
    ]
    for i, (path, y0, y1, col, tag, defect) in enumerate(panels):
        x = pad + i * (pw + pad)
        px, py, nw, nh = _paste_contain(im, path, x, LBL_H, pw, DOC_H)
        d.rectangle([px, py, px + nw, py + nh], outline=col, width=3)
        _hl(d, px, py, nw, nh, y0, y1, col=col)
        box(d, x, LBL_H + DOC_H + GAP, pw, CAP_H, [tag, defect],
            PALE if col == TEAL else WARM, tc=DEEP if col == TEAL else GOLDINK,
            sz=16, outline=col, where=f"n20-подпись-{i + 1}")
    save(im, "k1-galereya-legkiy-trudnyy.png")


def k1_galereya_gibrid():
    """n21 — способ C (гибрид) на том же трудном имени, пробел на месте по построению."""
    # Банер снят (issue #358, «скрины слишком мелкие») — см. k1_galereya_kaps.
    CW, LBL_H, DOC_H, GAP, CAP_H = 1500, 16, 660, 18, 150
    im = Image.new("RGB", (CW, LBL_H + DOC_H + GAP + CAP_H), W)
    d = ImageDraw.Draw(im)
    px, py, nw, nh = _paste_contain(im, FIGS / "k1-n21-src-gibrid-11.png",
                                     40, LBL_H, CW - 80, DOC_H)
    d.rectangle([px, py, px + nw, py + nh], outline=TEAL, width=3)
    _hl(d, px, py, nw, nh, 0.44, 0.58, col=TEAL)
    box(d, 40, LBL_H + DOC_H + GAP, CW - 80, CAP_H,
        ["«Королёва-Вишневецкая А. С.» — пробел перед «А. С.» на месте",
         "по построению: текст накладывает код, не угадывает модель"],
        PALE, tc=DEEP, sz=19, outline=TEAL, where="n21-подпись")
    save(im, "k1-galereya-gibrid.png")


def k1_bauman():
    """n22 — сертификат этого курса: прогон 1 (верно) и прогон 3 (пробел пропал)."""
    # Банер снят (issue #358, «скрины слишком мелкие») — см. k1_galereya_kaps.
    CW, LBL_H, DOC_H, GAP, CAP_H, GAP2, FOOT_H = 1700, 16, 740, 14, 90, 10, 50
    im = Image.new("RGB", (CW, LBL_H + DOC_H + GAP + CAP_H + GAP2 + FOOT_H), W)
    d = ImageDraw.Draw(im)
    pad = 40
    pw = (CW - 3 * pad) // 2
    panels = [
        (FIGS / "k1-n22-src-bauman-gpt54-run1.png", 0.60, 0.72, TEAL,
         "прогон 1", "пробел «В. Ё.» на месте"),
        (FIGS / "k1-n22-src-bauman-gpt54-run3.png", 0.595, 0.71, GOLD,
         "прогон 3", "пробел пропал — «В.Ё.» слиплось"),
    ]
    for i, (path, y0, y1, col, tag, defect) in enumerate(panels):
        x = pad + i * (pw + pad)
        px, py, nw, nh = _paste_contain(im, path, x, LBL_H, pw, DOC_H)
        d.rectangle([px, py, px + nw, py + nh], outline=col, width=3)
        _hl(d, px, py, nw, nh, y0, y1, col=col)
        box(d, x, LBL_H + DOC_H + GAP, pw, CAP_H, [tag, defect],
            PALE if col == TEAL else WARM, tc=DEEP if col == TEAL else GOLDINK,
            sz=17, outline=col, where=f"n22-подпись-{i + 1}")
    foot_y = LBL_H + DOC_H + GAP + CAP_H + GAP2
    box(d, 40, foot_y, CW - 80, FOOT_H,
        ["1 из 3 прогонов — расхождение формы; совпадает с долей 3 из 10 (30%) этой же модели на трудном случае"],
        SURF, tc=DEEP, sz=15, outline=LIGHT, where="n22-итог")
    save(im, "k1-bauman.png")


if __name__ == "__main__":
    k1_shema_postanovka()
    k1_raskhozhdeniya()
    k1_mekhanika()
    k1_galereya_kaps()
    k1_galereya_probel()
    k1_galereya_stil()
    k1_galereya_legkiy_trudnyy()
    k1_galereya_gibrid()
    k1_bauman()
    report()
