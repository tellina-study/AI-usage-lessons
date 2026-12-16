# -*- coding: utf-8 -*-
"""Дека Лекции 14, часть 2 из 3: раскладки кадров.

Обложка · кадр-зацепка с hero · дивайдер раздела · заземление стадии ·
словарь вечера · содержательный кадр. Выбор раскладки — по полю `type`
файла кадра, таблица `BUILDERS` в конце файла.

Разрезано по пределу 600 строк. Соседи: `build_lec14_obshchee.py` —
геометрия и общие части; `build_lec14.py` — сборка и запуск.
"""
import sys
from dataclasses import replace
from pathlib import Path

from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

HERE = Path(__file__).resolve().parent
LEC_ROOT = HERE.parent
REPO_ROOT = HERE.parents[3]
sys.path.insert(0, str(REPO_ROOT / "tools" / "presentation-build"))
sys.path.insert(0, str(HERE))

from deckkit import (columns, figure, floor, ikonki, itog, markup,  # noqa: E402
                     media, metrics, plates, prims, report, scheme,
                     slidefile)
from deckkit.theme import (DEEP, GOLD, LIGHT, MID, SURFACE, TEAL,  # noqa: E402
                           WHITE, SLIDE_H, SLIDE_W)

from build_lec14_obshchee import (BODY_SEEN, FIGURE, FOOT_BOT,  # noqa: E402
                                  FULL_W, GAP, HERO_TOP, IKON_DIR,
                                  MEDIA_PAD, MEDIA_SEEN, MEDIA_W, MX,
                                  PLATES, SCHEME, SLIDE_AREA, TICK_H,
                                  TITLE_Y, FIGURE_TIGHT,
                                  body_bot, body_mark, body_runs,
                                  cards_h, check_prims, draw_cards, footer,
                                  gold_tick, heading, media_of, razvesti,
                                  terms_h, terms_of, draw_terms)

# ════════════════════════════════════════════════════════════════════
# раскладки кадров
# ════════════════════════════════════════════════════════════════════


def itog_i_proverka(sl, w):
    """Разбор полосы вывода И ЕЁ ПРОВЕРКА — одним вызовом, ЕДИНСТВЕННЫМ МЕСТОМ.

    ЗАЧЕМ ИМЕННО ТАК. До 13.12.2026 раскладка звала `itog.itog_of` и
    `itog.draw_itog` напрямую, а `itog.check` — ни разу: проверка полосы,
    написанная в ядре, в этой деке не работала НИ НА ОДНОМ из 44 кадров с
    выводом, и сборка печатала «предупреждений нет» честно по своему коду и
    неверно по существу. Замер в день находки: из 44 полос сработали ровно
    две, обе на `s26a` — ярлык в 53 знака и 7 слов при пределах 24 и 3. То
    есть 43 полосы были чисты всё это время, а сторож молчал не потому.

    Три места разбора — три шанса забыть вызов, поэтому разбор, высота и
    проверка связаны здесь в одну функцию: единственность ПО ПОСТРОЕНИЮ, а
    не по памяти пишущего. Ширина — настоящая ширина колонки кадра, иначе
    счёт строк вывода считался бы не по тому полю.
    """
    d = itog.itog_of(sl)
    if not d:
        return None, 0.0
    itog.check_itog(sl.sid, d, w)
    return d, itog.itog_h(d, w)


def cover(p, sl, root):
    """Обложка: заголовок крупно, золотая полоса под ним, подзаголовок
    ниже. Блок стоит в верхней трети листа, а не прибит к краю: первая
    сборка клала золотую полосу поверх подчёркивания заголовка, потому
    что её координата была назначена числом, а не посчитана по высоте."""
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    check_prims(sl, "cover")
    bb = body_bot(sl)
    sz = metrics.fit_size(sl.title or "", FULL_W, 1.10, hi=38.0, lo=26.0,
                          floor=15.0, bold=True, ls=1.08,
                          tag=f"{sl.sid}/обложка-заголовок")
    h_t = metrics.est_h(sl.title or "", sz, FULL_W, 1.08, True)
    runs = body_runs(sl, sizes={"cap": 17.0, "para": 20.0, "head": 20.0})
    h_b = metrics.runs_h(runs, FULL_W, 1.34) if runs else 0.0
    block = h_t + 0.16 + 0.08 + 0.34 + h_b
    y = 0.70 + max(0.0, (bb - 0.70 - block) / 3)
    prims.text_box(s, MX, y, FULL_W, h_t, sl.title or "", size=sz,
                   bold=True, color=DEEP, ls=1.08,
                   tag=f"{sl.sid}/обложка-заголовок")
    y += h_t + 0.16
    prims.rect(s, MX, y, 1.90, 0.08, GOLD, count="акцент")
    report.GOLD_SEEN.add(sl.sid)
    y += 0.08 + 0.34
    if runs:
        prims.text_runs(s, MX, y, FULL_W, h_b, runs, ls=1.34,
                        tag=f"{sl.sid}/обложка")
        body_mark(sl)
    footer(s, sl)
    return s


def hero_cover(p, sl, root):
    """Кадр-зацепка: снимок слева во всю высоту тела, строка справа рядом.

    ПОЧЕМУ СНИМОК СБОКУ, А НЕ СВЕРХУ. Порог hero — 40% площади кадра
    (`slayd-plan-deki-part2.md` §8). Снимок во всю ширину под заголовком и над
    строкой получает по высоте не больше 4,7", и при отношении сторон
    4:3 это 22% площади — замерено первой сборкой. Боковая раскладка
    отдаёт снимку всю высоту тела, и те же 4:3 дают 44%. Коробки мотива
    вокруг нет (`draw_bez_korobki`): рамка съедает полдюйма с каждой
    стороны, то есть ровно ту площадь, ради которой порог и заведён."""
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    # ПОЛОСА ПЛАШЕК НА КАДРЕ-ЗАЦЕПКЕ (13.12.2026). Раскладка их не брала
    # вовсе, и на закрытии это стоило дорого: ГЛАВНОЕ ЧИСЛО ВЕЧЕРА
    # («7 пережили · 10 усохли · 7 не проверял никто») стояло третьим
    # абзацем правой колонки, тем же кеглем, что соседние фразы, — то есть
    # числом внутри абзаца, прямо против §5.12. Нашёл диспетчер просмотром
    # отрисованного кадра; сборщик здесь не нарушает ничего и молчал.
    check_prims(sl, "hero_cover", allow=("blocks",))
    bb = body_bot(sl)
    img = media_of(sl)
    w_img = 0.0
    if img:
        ar = media.img_ar(img, sl.sid) or (4 / 3)
        h_slot = bb - TITLE_Y
        w_img = min(FULL_W * 0.62, h_slot * ar)
        h_img = w_img / ar
        media.draw_bez_korobki(s, sl.sid, img, MX, TITLE_Y, w_img,
                               bb - TITLE_Y)
        MEDIA_SEEN.add(sl.sid)
        share = 100.0 * w_img * h_img / SLIDE_AREA
        if share < 40.0:
            report.warn(f"[кадр] {sl.sid}: hero занял {share:.1f}% площади "
                        f"при пороге 40%")
    else:
        report.warn(f"[кадр] {sl.sid}: hero-кадр без снимка — поле `media` "
                    f"пусто либо файл не найден")

    tx = MX + (w_img + 0.34 if w_img else 0.0)
    tw = MX + FULL_W - tx
    th = metrics.fit_size(sl.title or "", tw, 2.60, hi=25.0, lo=18.0,
                          floor=15.0, bold=True, ls=1.10,
                          tag=f"{sl.sid}/заголовок")
    h_t = metrics.est_h(sl.title or "", th, tw, 1.10, True)
    runs = body_runs(sl, sizes={"para": 17.0, "cap": 16.0})
    h_b = metrics.runs_h(runs, tw, 1.28) if runs else 0.0
    pl = plates.plates_of(sl, PLATES)
    h_p = (plates.plates_h(pl, tw, PLATES) + 0.30) if pl else 0.0
    block = h_t + 0.09 + TICK_H + 0.24 + h_p + h_b
    if block > bb - TITLE_Y + 0.02:
        report.warn(f"[высота] {sl.sid}: правая колонка просит "
                    f"{block:.2f}\" при {bb - TITLE_Y:.2f}\" свободных")
    ty = TITLE_Y + max(0.0, (bb - TITLE_Y - block) / 2)
    prims.text_box(s, tx, ty, tw, h_t, sl.title or "", size=th, bold=True,
                   color=DEEP, ls=1.10, tag=f"{sl.sid}/заголовок")
    gold_tick(s, sl.sid, tx, ty + h_t + 0.09)
    yb = ty + h_t + 0.09 + TICK_H + 0.24
    if pl:
        plates.draw_plates(s, sl.sid, pl, tx, yb, tw, PLATES,
                           tag=f"{sl.sid}/плашки")
        report.GOLD_SEEN.add(sl.sid)
        yb += h_p
    if runs:
        prims.text_runs(s, tx, yb, tw, h_b, runs, ls=1.28,
                        tag=f"{sl.sid}/тело")
        body_mark(sl)
    footer(s, sl)
    return s


def split_named_items(t):
    """«**Имя** — пояснение» → (имя, пояснение). Имя идёт жирным."""
    t = t.strip()
    if t.startswith("**") and "**" in t[2:]:
        i = t.index("**", 2)
        return t[2:i].strip(), t[i + 2:].lstrip(" —·").strip()
    return "", t


def divider(p, sl, root):
    """Дивайдер раздела: имя раздела крупно, под ним — имена разборов,
    справа — снимок предмета раздела (поле `media`, если задано).

    СНИМОК НА ДИВАЙДЕРЕ — РЕШЕНИЕ ВЛАДЕЛЬЦА 13.12.2026 («мало иллюстраций,
    нет иллюстраций на дивайдерах»). До этого раскладка поля `media` не
    брала вовсе, и сборщик такой кадр ловил своим же сторожем «`media`
    объявлен, а раскладка его не берёт».

    ПОДПИСИ У СНИМКА ЗДЕСЬ НЕТ, И ЭТО СЧИТАННОЕ РЕШЕНИЕ, А НЕ ЗАБЫВЧИВОСТЬ.
    Запас видимых слов по деке на день правки — 7 слов при пороге темпа;
    восемь подписей съели бы его целиком и закрыли гейт блокером нагрузки
    чтения. Правило формы и так запрещает подписывать источники фотографий
    на кадре (CLAUDE.md § Форма подачи слайда), а происхождение каждого
    файла держится реестром `assets/images/images-sources.url` и
    одноимённым `.url` — там же названо, где предмет точный, а где
    предъявляется стадия, а не случай.

    КЕГЛЬ ЗАГОЛОВКА СЧИТАЕТСЯ, А НЕ ЗАДАН ЧИСЛОМ. Колонка текста при
    снимке сужается с 11,93" до ~7,3", и прежние жёсткие 34 пт на самом
    длинном имени раздела («Формальная верификация и оптимизация в
    заданном пространстве») дают четыре строки и выдавливают имена
    разборов за низ тела. Потолок остался тем же 34 пт — кадры с коротким
    именем выглядят как раньше; пол 26 пт — ниже него имя раздела
    перестаёт читаться как имя раздела."""
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    prims.rect(s, 0, 0, 0.34, SLIDE_H, MID, count="поле")
    check_prims(sl, "section_divider")
    x = MX + 0.30
    w = SLIDE_W - x - MX
    bb = body_bot(sl)

    img = media_of(sl)
    if img:
        ar = media.img_ar(img, sl.sid) or (4 / 3)
        mw, mh = media.media_box_size(ar, MEDIA_W, bb - 0.76, MEDIA_PAD)
        x_img = MX + FULL_W - mw
        y_img = 0.76 + max(0.0, (bb - 0.76 - mh) / 2)
        media.draw_media(s, sl.sid, img, x_img, y_img, mw, mh, pad=MEDIA_PAD)
        MEDIA_SEEN.add(sl.sid)
        w = x_img - GAP - x
        if str(sl.meta.get("media_caption") or "").strip():
            report.warn(f"[кадр] {sl.sid}: у дивайдера объявлена "
                        f"`media_caption` — раскладка подписей здесь не "
                        f"ставит (запас видимых слов), подпись не нарисована")

    # Замер идёт по колонке, УЖЕ настоящей на 0,14", а рисуется по
    # настоящей. Без этого запаса имя раздела s12 встаёт в две строки, из
    # которых одна занимает 99,8% ширины рамки, и ядро честно отвечает
    # «[запас]: НЕ МОГУ ИЗМЕРИТЬ» — влезает по нашей мере, а у рендера
    # мера своя. Это не подгонка под сторожа: строка в 99,8% рамки и есть
    # тот случай, ради которого сторож написан, и дешевле отдать ей
    # восьмую долю дюйма, чем смотреть на каждую пересборку глазами.
    tpt = metrics.fit_size(sl.title or "", w - 0.14, 1.40, hi=34.0, lo=26.0,
                           floor=24.0, bold=True, ls=1.08,
                           tag=f"{sl.sid}/раздел")
    th = metrics.est_h(sl.title or "", tpt, w, 1.08, True)
    prims.text_box(s, x, 0.76, w, th, sl.title or "", size=tpt, bold=True,
                   color=DEEP, ls=1.08, tag=f"{sl.sid}/раздел")
    y = 0.76 + th + 0.14
    prims.rect(s, x, y, 2.10, 0.08, GOLD, count="акцент")
    report.GOLD_SEEN.add(sl.sid)
    y += 0.08 + 0.34

    # ДВЕ ФАЗЫ, А НЕ ОДНА. Первая сборка клала строки подряд сверху, и
    # остаток высоты копился ОДНИМ провалом внизу: замер снимков — 2,9"
    # белого под последней строкой s07 и s12 при листе 7,5", то есть
    # больше трети кадра. Это ровно верхнетяжёлый лист, который канон
    # называет «похоже, забыли дописать». Здесь имена разборов сперва
    # меряются, потом ставятся блоком по центру свободной высоты.
    lines = []
    for i, (kind, t) in enumerate(slidefile.body_blocks(sl)):
        name, tail = split_named_items(t)
        runs = []
        if name:
            runs += markup.inline_runs(name, 19.0, DEEP)
            for r in runs:
                r["bold"] = True
            if tail:
                runs += markup.inline_runs(" — " + tail, 17.0, LIGHT)
        else:
            runs = markup.inline_runs(t, 17.0, LIGHT)
            for r in runs:
                r["italic"] = (kind == "cap")
        lines.append((i, runs, metrics.runs_h(runs, w - 0.30, 1.22)))

    need = sum(h for _i, _r, h in lines) + 0.22 * max(0, len(lines) - 1)
    y += max(0.0, (bb - y - need) / 2)
    taken = []
    for i, runs, h in lines:
        if y + h > bb:
            report.warn(f"[высота] {sl.sid}: строка {i} дивайдера не влезла")
            break
        prims.text_runs(s, x + 0.30, y, w - 0.30, h, runs, ls=1.22,
                        tag=f"{sl.sid}/строка{i}")
        taken.append(i)
        y += h + 0.22
    body_mark(sl, taken)
    footer(s, sl)
    return s


def stage_overview(p, sl, root):
    """Заземление стадии: определение строкой · способы иконками ·
    противопоставление двумя столбцами · решение стадии полосой вывода."""
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    check_prims(sl, "stage_overview", allow=("ikonki", "columns", "itog"))
    top = heading(s, sl)
    bb = body_bot(sl)
    d, ih = itog_i_proverka(sl, FULL_W)
    floor_y = bb - (ih + GAP if d else 0.0)

    parts, draw = [], []
    runs = body_runs(sl, sizes={"para": 17.0, "cap": 16.0})
    if runs:
        parts.append(metrics.runs_h(runs, FULL_W, 1.26))
        draw.append(lambda y, _r=runs, _h=parts[-1]: (
            prims.text_runs(s, MX, y, FULL_W, _h, _r, ls=1.26,
                            tag=f"{sl.sid}/тело"),
            body_mark(sl)))

    ik = ikonki.ikonki_of(sl)
    if ik:
        parts.append(cards_h(ik, FULL_W))
        draw.append(lambda y, _i=ik: draw_cards(
            s, sl.sid, _i, MX, y, FULL_W, f"{sl.sid}/способы"))

    cols = columns.columns_of(sl, require_type=None)
    if cols:
        columns.proverit_pary(sl.sid, cols, [FULL_W / 2] * len(cols),
                              [16.0] * len(cols))
        parts.append(columns.nuzhnaya_h(cols, FULL_W))
        draw.append(lambda y, _c=cols, _h=parts[-1]: columns.draw_columns(
            s, sl.sid, _c, MX, y, FULL_W, _h))

    need = sum(parts) + GAP * max(0, len(parts) - 1)
    if need > floor_y - top + 0.02:
        report.warn(f"[высота] {sl.sid}: заземление просит {need:.2f}\" "
                    f"при {floor_y - top:.2f}\" свободных")
    for y, fn in zip(razvesti(parts, top, floor_y, gap_max=0.70), draw):
        fn(y)

    if d:
        itog.draw_itog(s, sl.sid, d, MX, bb - ih, FULL_W,
                       tag=f"{sl.sid}/итог")
        report.GOLD_SEEN.add(sl.sid)
    footer(s, sl)
    return s


def glossary(p, sl, root):
    """Словарь вечера: сетка карточек «канон — человеческое слово» и
    вопрос лекции полосой вывода внизу."""
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    check_prims(sl, "comparison", allow=("terms", "itog"))
    top = heading(s, sl)
    bb = body_bot(sl)
    d, ih = itog_i_proverka(sl, FULL_W)
    items = terms_of(sl)
    if items:
        # Сетка карточек не тянется до полосы вывода — она просит ровно
        # столько, сколько нужно её самому длинному пояснению. Остаток
        # высоты разводится вокруг неё, иначе под сеткой встаёт провал в
        # два дюйма (замер первой сборки, s06).
        avail = bb - top - (ih + GAP if d else 0.0)
        need = terms_h(items, FULL_W)
        y = top + max(0.0, (avail - need) / 2)
        draw_terms(s, sl.sid, items, MX, y, FULL_W, min(avail, need * 1.35))
    if d:
        prims.rect(s, MX, bb - ih - 0.10, FULL_W, 0.0, WHITE, count="фон")
        itog.draw_itog(s, sl.sid, d, MX, bb - ih, FULL_W,
                       tag=f"{sl.sid}/вопрос")
        report.GOLD_SEEN.add(sl.sid)
    runs = body_runs(sl)
    if runs:
        report.warn(f"[тело] {sl.sid}: у словаря видимое тело не рисуется — "
                    f"его место занимает сетка карточек")
    footer(s, sl)
    return s


# ─── ШИРИНА ПАРЫ СОПОСТАВЛЕНИЯ НА СОДЕРЖАТЕЛЬНОМ КАДРЕ ──────────────
# Доля полной ширины тела, которую занимает пара столбцов. Подобрана
# пробой на кадрах, которые её объявляют: 1,00 давало три провала белого,
# 0,72 — пару, читаемую карточкой, с полем по краям.
COLS_NARROW = 0.78


def content(p, sl, root):
    """Содержательный кадр: заголовок · (снимок сбоку) · схема · полоса
    плашек · кадр одного числа · тело · сетка карточек · полоса вывода.

    Две фазы нарочно: сперва меряем все части, потом разводим их по
    высоте (`razvesti`) и рисуем. Пока высота бралась по ходу рисования,
    остаток копился одним провалом внизу кадра."""
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    top = heading(s, sl)
    bb = body_bot(sl)

    img = media_of(sl)
    body_w = FULL_W
    if img:
        ar = media.img_ar(img, sl.sid) or (4 / 3)
        mw, mh = media.media_box_size(ar, MEDIA_W, bb - top, MEDIA_PAD)
        x_img = MX + FULL_W - mw
        body_w = FULL_W - mw - GAP
        media.draw_media(s, sl.sid, img, x_img, top, mw, mh, pad=MEDIA_PAD)
        cap = str(sl.meta.get("media_caption") or "").strip()
        if cap:
            runs = markup.inline_runs(cap, 13.0, LIGHT)
            for r in runs:
                r["italic"] = True
            # Подпись стоит ровно по кромкам коробки снимка: отбивка в
            # 0,06" с каждой стороны давала промах поля 4,3 пт — то есть
            # ровно тот разнобой вертикалей, который мерит `promah_polya`.
            ch = metrics.runs_h(runs, mw, 1.16)
            prims.text_runs(s, x_img, top + mh + 0.08, mw, ch,
                            runs, ls=1.16, tag=f"{sl.sid}/подпись-снимка")

    d, ih = itog_i_proverka(sl, body_w)
    floor_y = bb - (ih + GAP if d else 0.0)

    parts, draw = [], []

    sch = scheme.scheme_of(sl, SCHEME)
    if sch:
        scheme.check_scheme(sl.sid, sch, body_w, SCHEME)
        parts.append(scheme.scheme_h(sch, body_w, SCHEME))
        draw.append(lambda y, _s=sch: scheme.draw_scheme(
            s, sl.sid, _s, MX, y, body_w, SCHEME, tag=f"{sl.sid}/схема"))

    pl = plates.plates_of(sl, PLATES)
    if pl:
        parts.append(plates.plates_h(pl, body_w, PLATES))
        draw.append(lambda y, _p=pl: (
            plates.draw_plates(s, sl.sid, _p, MX, y, body_w, PLATES,
                               tag=f"{sl.sid}/плашки"),
            report.GOLD_SEEN.add(sl.sid)))

    # СТИЛЬ ФИГУРЫ У ЭТОЙ ДЕКИ ОДИН, И ЭТО РЕШЕНИЕ, А НЕ УМОЛЧАНИЕ.
    # Прежде он выбирался наличием плашек (`FIGURE_TIGHT if pl else FIGURE`),
    # и пока фигура стояла на одном кадре, выбор был незаметен. С 12.12.2026
    # фигура несёт СЕРИЮ из пяти счётчиков ступеней (s11, s17, s22, s27, s33),
    # и у двух из пяти плашек нет — то есть прежний выбор дал бы величину
    # 64 пт на s11 и s22 против 48 пт на остальных трёх. Разнобой кегля внутри
    # серии не значит ничего: он коррелирует с наличием плашек, а зал читает
    # его как разную важность числа. 48 пт — тот размер, который влезает в
    # самый полный кадр серии (s17: плашки 1,63 + фигура 2,04 при 4,63"
    # свободных), и он остаётся вдвое крупнее значения плашки (23 пт).
    fst = FIGURE_TIGHT
    fig = figure.figure_of(sl, fst)
    if fig:
        figure.check_figure(sl.sid, fig, body_w, fst)
        parts.append(figure.figure_h(fig, body_w, fst))
        draw.append(lambda y, _f=fig, _st=fst: (
            figure.draw_figure(s, sl.sid, _f, MX, y, body_w, _st,
                               tag=f"{sl.sid}/число"),
            report.GOLD_SEEN.add(sl.sid)))

    # ПАРА СОПОСТАВЛЕНИЯ ИДЁТ ПЕРЕД ПОЯСНЕНИЕМ, А НЕ ПОД НИМ (13.12.2026).
    # Единственный `case_study` со столбцами — s20a; пара четырёх чисел и
    # есть утверждение кадра, а строка тела его поясняет. Пока порядок шёл
    # «тело, потом столбцы», §5.18 нарушался прямо: экспозицию кадра задавал
    # не предмет, а пояснение к нему.
    # ЗАДЕТЫХ КАДРОВ ДВА, А НЕ ОДИН, И ПЕРВЫЙ СЧЁТ БЫЛ МОЙ И НЕВЕРНЫЙ:
    # `content` обслуживает ЧЕТЫРЕ типа (`keystone`, `assertion_visual`,
    # `case_study`, `content`), поэтому сюда попадает и s34a
    # (`assertion_visual`). Остальные семь объявлений `columns` —
    # `stage_overview`, у него своя раскладка. Оба кадра просмотрены
    # глазами после правки.
    cols = columns.columns_of(sl, require_type=None)
    cw = body_w
    if cols:
        # ВОЗДУХ ПО БОКАМ, А НЕ СВЕРХУ. На полную ширину лёгкая пара
        # растягивалась в две плоские коробки, и свободная высота уходила
        # в три провала (замер снимка: 1,5" под заголовком, 0,8" в
        # середине, 1,3" над полосой вывода). Суженная пара переносит
        # часть высоты в собственные строки, а остаток белого собирает
        # по краям — там он читается полем, а не пропущенной формой.
        # СУЖАЕМ ТОЛЬКО ТАМ, ГДЕ ШИРИНА СВОЯ. Первая правка сужала всегда — и
        # на s34a, где тело УЖЕ урезано снимком, пара сжалась в половину
        # кадра: «рукопись со всеми / разделами» переломилось посередине,
        # под столбцами встал провал. Поймано просмотром снимка, не сборкой:
        # сборщик там ничего не нарушает. Воздух по бокам есть чем дать лишь
        # когда тело идёт во всю ширину.
        cw = body_w * COLS_NARROW if img is None else body_w
        cx = MX + (body_w - cw) / 2
        columns.proverit_pary(sl.sid, cols, [cw / 2] * len(cols),
                              [16.0] * len(cols))
        parts.append(columns.nuzhnaya_h(cols, cw))
        draw.append(lambda y, _c=cols, _h=parts[-1], _x=cx, _w=cw:
                    columns.draw_columns(s, sl.sid, _c, _x, y, _w, _h))

    runs = body_runs(sl, sizes={"para": 17.0, "cap": 16.0, "head": 18.0})
    if runs:
        tw = cw if cols else body_w
        tx = MX + (body_w - tw) / 2
        parts.append(metrics.runs_h(runs, tw, 1.26))
        draw.append(lambda y, _r=runs, _h=parts[-1], _x=tx, _w=tw: (
            prims.text_runs(s, _x, y, _w, _h, _r, ls=1.26,
                            tag=f"{sl.sid}/тело"),
            body_mark(sl)))

    ik = ikonki.ikonki_of(sl)
    if ik:
        parts.append(cards_h(ik, body_w))
        draw.append(lambda y, _i=ik: draw_cards(
            s, sl.sid, _i, MX, y, body_w, f"{sl.sid}/карточки"))

    # ДВА СТОЛБЦА НА СОДЕРЖАТЕЛЬНОМ КАДРЕ. До 12.12.2026 `columns` рисовал
    # только `stage_overview`, и поле, объявленное на содержательном кадре,
    # молча не рисовалось: `content` не зовёт `check_prims`, то есть ни
    # кадра, ни предупреждения. Форма нужна там, где противопоставление
    # измерено В ИСТОЧНИКЕ и есть само утверждение кадра (s20a: модель
    # выигрывает по одному показателю и проигрывает по другому). Перечень
    # кейсов столбцами этим по-прежнему не оправдывается — это решение о
    # содержании, а не об экономии места.
    need = sum(parts) + GAP * max(0, len(parts) - 1)
    if need > floor_y - top + 0.02:
        report.warn(f"[высота] {sl.sid}: тело просит {need:.2f}\" при "
                    f"{floor_y - top:.2f}\" свободных — часть форм ляжет "
                    f"на полосу вывода")
    for y, fn in zip(razvesti(parts, top, floor_y), draw):
        fn(y)

    if d:
        itog.draw_itog(s, sl.sid, d, MX, bb - ih, body_w,
                       tag=f"{sl.sid}/итог")
        report.GOLD_SEEN.add(sl.sid)
    footer(s, sl)
    return s


def chart(p, sl, root):
    """Диаграмма занимает ширину кадра, пояснение остаётся под ней."""
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    top = heading(s, sl)
    bottom = body_bot(sl)
    runs = body_runs(sl, sizes={"para": 16.0})
    text_h = metrics.runs_h(runs, FULL_W, 1.24) if runs else 0.0
    img = media_of(sl)
    if img:
        chart_h = bottom - top - text_h - (GAP if runs else 0.0)
        media.draw_bez_korobki(s, sl.sid, img, MX, top, FULL_W, chart_h)
    else:
        report.warn(f"[кадр] {sl.sid}: отсутствует диаграмма")
    if runs:
        prims.text_runs(s, MX, bottom - text_h, FULL_W, text_h, runs,
                        ls=1.24, tag=f"{sl.sid}/пояснение")
        body_mark(sl)
    footer(s, sl)
    return s


BUILDERS = {
    "cover": cover,
    "chart": chart,
    "hero_cover": hero_cover,
    "section_divider": divider,
    "stage_overview": stage_overview,
    "comparison": glossary,
    "keystone": content,
    "assertion_visual": content,
    "case_study": content,
    "content": content,
}

