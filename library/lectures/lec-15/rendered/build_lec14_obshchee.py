# -*- coding: utf-8 -*-
"""Дека Лекции 14, часть 1 из 3: геометрия деки, стили форм и общие части
кадра (заголовок · подвал · тело · разводчик высоты · карточки термина).

Разрезано по пределу 600 строк (CLAUDE.md § Document Size Limit).
Соседи: `build_lec14_raskladki.py` — раскладки кадров; `build_lec14.py` —
сборка и запуск. Начинать чтение со сборщика: там шапка про весь круг.
"""
import sys
from dataclasses import replace
from pathlib import Path

from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

HERE = Path(__file__).resolve().parent
LEC_ROOT = HERE.parent
REPO_ROOT = HERE.parents[3]
sys.path.insert(0, str(REPO_ROOT / "tools" / "presentation-build"))

from deckkit import (columns, figure, floor, ikonki, itog, markup,  # noqa: E402
                     media, metrics, plates, prims, report, scheme,
                     slidefile)
from deckkit.theme import (DEEP, GOLD, LIGHT, MID, SURFACE, TEAL,  # noqa: E402
                           WHITE, SLIDE_H, SLIDE_W)

# ─── ПОЛ КЕГЛЯ ВИДИМОГО СЛОЯ: 12 пт — порог приёмки ИМЕННО ЭТОЙ деки
# (`rework/slayd-plan-deki-part2.md` §8, строка «пол кегля видимого слоя»).
# Отличается от 15 пт Лекций 9-13 сознательно: там пол поднимали под
# кадр с крупной полосой плашек, здесь порог задан планом деки, и
# ставить сторожу число, по которому деку судить не будут, значит залить
# отчёт предупреждениями, которые никто не чинит.
floor.VIS_PT = 12.0

IKON_DIR = HERE / "assets" / "icons"
SLIDES_DIR = LEC_ROOT / "slides"
OUT = HERE / "lec-14.pptx"
OUT_PARTIAL = HERE / "lec-14-partial.pptx"
SNAPS = HERE / "snapshots"

# ════════════════════════════════════════════════════════════════════
# геометрия деки
# ════════════════════════════════════════════════════════════════════
MX = 0.55
FULL_W = SLIDE_W - 2 * MX                # 12,23"
TITLE_Y = 0.40
TITLE_H = 0.92
TITLE_H_NARROW = 1.80
BODY_TOP = 1.46
FOOT_BOT = 7.44
FOOT_H_MAX = 0.80
FOOT_PT, FOOT_LS = 15.0, 1.12
FOOT_GAP = 0.12
TICK_W, TICK_H = 1.20, 0.07
GAP = 0.26
MEDIA_W = 4.30
MEDIA_PAD = 0.3
HERO_TOP = 1.46
SLIDE_AREA = SLIDE_W * SLIDE_H

# карточки термина (s06) — геометрия заимствована у Лекции 13
TERM_COLS = 3
TERM_GAP = 0.22
TERM_PAD = 0.30
TERM_ICON = 0.34
TERM_PT, TERM_DEF_PT, TERM_LS = 17.0, 15.0, 1.18
TERM_KEYS = {"icon", "term", "def"}

# ─── ОДНО ЧИСЛО НА ВНУТРЕННЕЕ ПОЛЕ ──────────────────────────────────
# `theme.PAD_IN` = 0,30" — единственное значение внутреннего отступа, и
# заведено оно против находки «левые вертикали границ не бьются». Ядро
# свело к нему полосу вывода; полоса плашек осталась в редакции основной
# ветки (заплата R5 на неё не легла — `slayd-plan-deki-part2.md` §7.2), поэтому
# её поле сводится здесь, со стороны деки, вместе с кадром одного числа и
# карточками термина. Замер промаха поля: 37 фигур из 220 до сведения.
#
# ─── ЗОЛОТО ДЕРЖИТ РАМКА, А НЕ БУКВА ────────────────────────────────
# Замер первой сборки: золотое `#F0AB00` на белом даёт 1,99 при пороге
# 3,0, и так на шести кадрах из одиннадцати — ключевое число кадра
# оказывалось набрано самым нечитаемым цветом деки. Порог контраста
# стоит в приёмке этой деки (`slayd-plan-deki-part2.md` §8), поэтому ключевая
# плашка здесь держит золотую ОБВОДКУ (она и есть акцент), а значение
# набирается DEEP. Ровно тот же выбор, который `figure.py` уже сделал у
# себя: «число здесь DEEP, а золото держит ЧЕРТА под ним».
#
# ─── СТРОКА, НАЗЫВАЮЩАЯ ПРЕДМЕТ ПЛАШКИ, — НЕ НИЖЕ 15 ПТ ─────────────
# Замер первой сборки: 37 прогонов видимого слоя стояли на 12 пт, и среди
# них капитель подписи плашки — «СТРУКТУРА БЕЛКА», «ЭКСПЕРТ У ПРИБОРА».
# Это не оговорка и не гло́сса: это строка, которая НАЗЫВАЕТ ПРЕДМЕТ, по
# ней зал понимает, о чём число рядом. С задних рядов 12 пт не читается.
# Оговорка плашки (`note`, курсив) на 12 пт остаётся — она читается с
# листа, а не со сцены, и поднимать её значит растить плашку впустую.
PLATES = replace(plates.DEFAULT, value_key_color=DEEP, pad=0.30,
                 label_pt=15.0)

# Кадр одного числа у этой деки стоит НЕ один на листе, а вторым рядом
# keystone — под полосой из трёх плашек и над полосой вывода. Умолчание
# ядра (величина до 96 пт, поле 0,30") просит 3,42" при 3,07" свободных;
# здесь потолок величины опущен до 64 пт, а поля и отбивки поджаты. Это
# не «ужать, чтоб влезло»: 64 пт — всё ещё вдвое крупнее всего на кадре,
# то есть число остаётся главным, ради чего форма и взята.
FIGURE = replace(figure.DEFAULT, val_hi=64.0, pad=0.30, val_gap=0.06,
                 rule_gap=0.10, unit_gap=0.08, base_gap=0.08, min_h=1.40)

# Та же форма, когда кадр несёт ЕЩЁ И полосу плашек (keystone: ряд судеб
# сверху, число переноса снизу). Замер: при 64 пт тело s03 просило 5,24"
# при 4,60" свободных — и это ровно та высота, в которую не влезала
# объявленная строка сквозной линии. 48 пт всё ещё вдвое крупнее самого
# крупного на кадре (значение плашки — 23 пт), то есть число остаётся
# главным, ради чего форма и взята.
FIGURE_TIGHT = replace(FIGURE, val_hi=48.0)

# ─── СХЕМА: ОБЩЕЕ ЧИСЛО ВНУТРЕННЕГО ПОЛЯ, А НЕ СВОЁ ─────────────────
# Замер `promah_polya.py` по первой сборке: 14 фигур из 220 (6,4%) при
# пороге 5%, и четыре промаха из четырнадцати — `scheme.py`: его
# внутреннее поле бокса шага 0,09" против общего `theme.PAD_IN` = 0,30".
# Ядро для этого править не нужно и нельзя: поле там ПАРАМЕТР СТИЛЯ
# (`SchemeStyle.step_pad`), и дека передаёт общее число сама. Ожидаемо
# даёт 10 из 220 = 4,5% — порог взят. Остальные десять промахов
# (8 `ikonki.py`, 2 коробка снимка) числами зашиты в ядре, параметра у
# них нет, и они остаются НАЗВАННЫМИ, а не молча пережитыми.
#
# `lab_pt` поднят по тому же правилу, что подпись плашки: «Цикл»,
# «Отдано» — это строка, называющая предмет ряда, а не оговорка.
SCHEME = replace(scheme.DEFAULT, step_pad=0.30, lab_pt=14.0,
                 step_hi=15.0, step_lo=14.0)

# реестры «нарисовано ли объявленное» — сторожа молчания стоят в `build`
MEDIA_SEEN = set()
BODY_SEEN = {}


def body_mark(sl, idx=None):
    """Отметить, что блоки тела кадра дошли до экрана."""
    taken = sl._cache.get("body_runs_idx", []) if idx is None else idx
    BODY_SEEN.setdefault(sl.sid, set()).update(taken)


# ════════════════════════════════════════════════════════════════════
# общие части кадра
# ════════════════════════════════════════════════════════════════════


def gold_tick(s, sid, x, y):
    prims.rect(s, x, y, TICK_W, TICK_H, GOLD, count="акцент")
    report.GOLD_SEEN.add(sid)


def heading(s, sl, width=None, color=DEEP):
    """Заголовок кадра + золотая засечка под ним. Возвращает верх тела."""
    if not sl.title:
        report.warn(f"[заголовок] {sl.sid}: поле `title` пусто")
        return BODY_TOP
    w = FULL_W if width is None else width
    box_h = TITLE_H if w >= FULL_W - 0.5 else TITLE_H_NARROW
    sz = metrics.fit_size(sl.title, w, box_h, hi=28.0, lo=20.0, floor=15.0,
                          bold=True, ls=1.08, tag=f"{sl.sid}/заголовок")
    th = metrics.est_h(sl.title, sz, w, 1.08, True)
    prims.text_box(s, MX, TITLE_Y, w, th, sl.title, size=sz, bold=True,
                   color=color, ls=1.08, tag=f"{sl.sid}/заголовок")
    ty = TITLE_Y + th + 0.09
    gold_tick(s, sl.sid, MX, ty)
    return max(BODY_TOP, ty + TICK_H + 0.16)


def source_runs(sl):
    src = str(sl.meta.get("source") or "").strip()
    cap = str(sl.meta.get("media_caption") or "").strip()
    if cap and sl.meta.get("media_hero"):
        src = f"{src} · {cap}" if src and src != "—" else cap
    if not src or src == "—":
        return []
    return [{"text": vis, "size": FOOT_PT, "italic": True,
             "color": MID if url else LIGHT, "url": url}
            for vis, url in markup.source_parts(src)]


def foot_geom(sl):
    if "подвал" not in sl._cache:
        runs = source_runs(sl)
        flat = "".join(r["text"] for r in runs)
        if flat:
            e = metrics.est_h(flat, FOOT_PT, FULL_W, FOOT_LS, italic=True)
            h = min(e, FOOT_H_MAX)
            if e > FOOT_H_MAX + 0.02:
                report.warn(f"[высота] {sl.sid}/подвал: источник не влезает "
                            f"— {len(flat)} знаков, оценка {e:.2f}\" против "
                            f"{FOOT_H_MAX:.2f}\"")
        else:
            h = 0.0
        y = FOOT_BOT - h
        sl._cache["подвал"] = (y, h, y - FOOT_GAP)
    return sl._cache["подвал"]


def body_bot(sl):
    return foot_geom(sl)[2]


def footer(s, sl):
    runs = source_runs(sl)
    if not runs:
        return
    y, h, _ = foot_geom(sl)
    prims.text_runs(s, MX, y, FULL_W, max(h, 0.3), runs, ls=FOOT_LS,
                    tag=f"{sl.sid}/подвал", quiet=True)


def body_runs(sl, sizes=None, skip=()):
    """Прогоны видимого тела кадра одним списком."""
    sizes = sizes or {}
    skip = set(skip)
    runs, first, taken = [], True, []
    for i, (kind, t) in enumerate(slidefile.body_blocks(sl)):
        if i in skip:
            continue
        taken.append(i)
        sz = sizes.get(kind, 16.0)
        if not first:
            runs.append({"text": "", "size": sz, "newpara": True,
                         "space_before": 8})
        first = False
        for r in markup.inline_runs(t, sz, LIGHT if kind == "cap" else DEEP):
            if kind == "cap":
                r["italic"] = True
            if kind == "head":
                r["bold"] = True
            runs.append(r)
    sl._cache["body_runs_idx"] = taken
    return runs


def razvesti(parts, top, bot, gap=GAP, gap_max=0.80):
    """Разнести части тела кадра по высоте [top, bot].

    ЗАЧЕМ. Первая сборка складывала части подряд сверху, и остаток высоты
    копился ОДНИМ провалом внизу: замер снимков — от 1,2" (s09) до 2,0"
    (s11) белого между последней формой и полосой вывода, при том что
    сверху всё стояло впритык. Кадр читался «сверху плотно, снизу забыли
    дописать» — ровно то, что канон называет верхнетяжёлым листом.

    Здесь свободная высота раздаётся в ПРОСВЕТЫ между частями (до
    `gap_max` на просвет), а что не разошлось — пополам сверху и снизу.
    `parts` — список высот; возвращает список координат `y`."""
    if not parts:
        return []
    need = sum(parts) + gap * (len(parts) - 1)
    slack = max(0.0, bot - top - need)
    add = min(gap_max - gap, slack / len(parts)) if len(parts) > 1 else 0.0
    add = max(0.0, add)
    used = need + add * (len(parts) - 1)
    y = top + max(0.0, (bot - top - used) / 2)
    out = []
    for h in parts:
        out.append(y)
        y += h + gap + add
    return out


def media_of(sl):
    """Путь снимка кадра либо None. Отмечает кадр в реестре снимков."""
    raw = str(sl.meta.get("media") or "").strip()
    if not raw or raw in ("none", "None"):
        return None
    p = media.media_path(sl.meta, (HERE, LEC_ROOT, REPO_ROOT), sl.sid)
    if p is None:
        return None
    MEDIA_SEEN.add(sl.sid)
    return media.convert_if_needed(Path(p), HERE / "assets" / "_derived")


# ─── ПОДПИСЬ КАРТОЧКИ — ТОЖЕ СТРОКА, НАЗЫВАЮЩАЯ ПРЕДМЕТ ─────────────
# Умолчание ядра — 12 пт на карточке 0,90" высотой. «Расписание
# приборного времени», «Кристаллография и микроскопия» — это не
# оговорки, а имена способов: по ним зал читает перечень стадии. Кегль
# поднят до 14 пт, а карточка — до 1,06", потому что иначе подпись в три
# строки («Обслуживание: регламент и состояние» просит 0,78" при 0,66"
# слота) полезла бы за свою рамку молча: `draw_grid` высоту текста не
# меряет и о переполнении не сообщает.
IK_CARD_H = 1.06
IK_PT = 14.0


def cards_h(ik, w):
    """Высота блока карточек — с нашей высотой карточки, а не умолчанием
    ядра. Сетка и ряды считаются одним и тем же числом, которым потом
    рисуются: расходиться им нельзя, иначе карточки лягут на соседа."""
    if ik["mode"] == "grid":
        return ikonki.grid_h(ik["cards"], ik["cols"], card_h=IK_CARD_H)
    return ikonki.ikonki_h(ik, w)


def draw_cards(s, sid, ik, x, y, w, tag):
    """`ikonki.draw_ikonki` плюс одна поправка цвета.

    Ядро красит подпись золотой карточки в `GOLD` — на светло-золотом
    тинте это 1,84 при пороге 4,5 (замер контраста первой сборки).
    Акцент даёт сама заливка карточки, поэтому здесь буква возвращается
    в `DEEP`: правим ровно те прогоны, которые нарисовал этот вызов, и
    ничего больше."""
    было = len(s.shapes._spTree)
    if ik["mode"] == "grid":
        h = ikonki.draw_grid(s, IKON_DIR, ik["cards"], x, y, w, ik["cols"],
                             card_h=IK_CARD_H, text_pt=IK_PT, tag=tag)
    else:
        h = ikonki.draw_ikonki(s, IKON_DIR, ik, x, y, w, tag=tag)
    for shp in list(s.shapes)[-(len(s.shapes._spTree) - было):]:
        if not shp.has_text_frame:
            continue
        for para in shp.text_frame.paragraphs:
            for r in para.runs:
                if r.font.color and r.font.color.type is not None \
                        and str(r.font.color.rgb) == "F0AB00":
                    r.font.color.rgb = DEEP
    return h


def check_prims(sl, kind, allow=()):
    for f, name in (("blocks", "плашки"), ("scheme", "схема"),
                    ("columns", "столбцы"), ("figure", "число"),
                    ("itog", "итог"), ("ikonki", "иконки"),
                    ("terms", "термины")):
        if f in allow or not sl.meta.get(f):
            continue
        report.warn(f"[{name}] {sl.sid}: поле `{f}` объявлено на кадре типа "
                    f"«{kind}» — эта раскладка его не рисует")


# ════════════════════════════════════════════════════════════════════
# формы, которых нет в ядре: карточки термина (s06)
# ════════════════════════════════════════════════════════════════════


def terms_of(sl):
    raw = sl.meta.get("terms")
    if raw is None:
        return None
    if not isinstance(raw, list) or not raw:
        report.warn(f"[термины] {sl.sid}: `terms:` объявлен, но это не "
                    f"непустой список — карточки не рисуются")
        return None
    out = []
    for i, it in enumerate(raw, 1):
        if not isinstance(it, dict):
            report.warn(f"[термины] {sl.sid}/термин{i}: не словарь")
            continue
        extra = [k for k in it if k not in TERM_KEYS]
        if extra:
            report.warn(f"[термины] {sl.sid}/термин{i}: ключи "
                        f"{', '.join(sorted(extra))} раскладка не читает")
        d = str(it.get("def") or "").strip()
        if not d:
            report.warn(f"[термины] {sl.sid}/термин{i}: шапка без "
                        f"человеческого слова рядом — словарь вечера держит "
                        f"канон и пояснение парой")
        out.append({"icon": str(it.get("icon") or ""),
                    "term": str(it.get("term") or ""), "def": d})
    return out or None


def terms_geom(items, w):
    cols = min(TERM_COLS, max(1, len(items)))
    cw = (w - (cols - 1) * TERM_GAP) / cols
    tw = max(0.4, cw - 2 * TERM_PAD - TERM_ICON - 0.10)
    return cw, tw, -(-len(items) // TERM_COLS)


def term_runs(it):
    runs = markup.inline_runs(it["term"], TERM_PT, DEEP)
    for r in runs:
        r["bold"] = True
    if it["def"]:
        piece = markup.inline_runs(it["def"], TERM_DEF_PT, LIGHT)
        piece[0]["newpara"] = True
        piece[0]["space_before"] = 3
        runs.extend(piece)
    return runs


def terms_h(items, w):
    _cw, tw, rows = terms_geom(items, w)
    inner = max(metrics.runs_h(term_runs(it), tw, TERM_LS) for it in items)
    return rows * (inner + 2 * TERM_PAD) + (rows - 1) * TERM_GAP


def draw_terms(s, sid, items, x, y, w, avail):
    cw, tw, rows = terms_geom(items, w)
    need = terms_h(items, w)
    if need > avail + 0.02:
        report.warn(f"[термины] {sid}: {len(items)} карточек просят "
                    f"{need:.2f}\" при {avail:.2f}\" свободных — освободить "
                    f"≈{need - avail:.2f}\" либо сократить пояснения")
    total = min(need, avail)
    row_h = (total - (rows - 1) * TERM_GAP) / rows
    for i, it in enumerate(items):
        col, row = i % TERM_COLS, i // TERM_COLS
        cx = x + col * (cw + TERM_GAP)
        cy = y + row * (row_h + TERM_GAP)
        prims.tint_box(s, cx, cy, cw, row_h, tone="light")
        tag = f"{sid}/термин{i + 1}"
        has_icon = ikonki.draw_icon(s, IKON_DIR, it["icon"], cx + TERM_PAD,
                                    cy + TERM_PAD, TERM_ICON, tag=tag)
        tx = cx + TERM_PAD + (TERM_ICON + 0.10 if has_icon else 0.04)
        twi = max(0.4, cx + cw - TERM_PAD - tx)
        runs = term_runs(it)
        metrics.fit_runs(runs, twi, row_h - 2 * TERM_PAD, ls=TERM_LS,
                         tag=tag, proj_base=TERM_DEF_PT)
        floor.check_runs(runs, tag)
        rh = min(row_h - 2 * TERM_PAD, metrics.runs_h(runs, twi, TERM_LS))
        prims.text_runs(s, tx, cy + TERM_PAD, twi, rh, runs, ls=TERM_LS,
                        tag=tag)
    return total

