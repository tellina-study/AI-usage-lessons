#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Дека Лекции 13 («AI в логистике и транспорте», issue #363) на общем ядре
`deckkit` (issue #229) — полная пересборка, ЗАМЕНЯЮЩАЯ старую редакцию
этого же файла (1971 строка, 5 примитивов text_box/multiline/rounded_box/
rect/circle, собран ДО deckkit — см. `rework/architecture.md` блок T).
Старое содержимое заменено целиком (новый сборщик лёг на то же имя файла,
`build_lec13.py` — "замена", не новый файл рядом); прежняя версия доступна
через git-историю этой ветки при необходимости сверки. `inject_notes.py`
старой редакции — см. `inject_notes.OBSOLETE.py` в этой же папке: отдельный
шаг инъекции заметок лектора больше не нужен, `deckkit.slidefile` читает
`## Заметки лектора` прямо из файла кадра при сборке.

Написан по образцу `tools/presentation-build/deckkit/refdeck.py` и
`library/lectures/lec-11/rendered/build_lec11.py` (самый свежий настоящий
сборщик на этом ядре на момент работы) — геометрия и раскладка здесь свои,
под материал ЭТОЙ лекции.

ПРЕДЫСТОРИЯ. 41 слайд старой редакции реформированы/заменены на 47 по
новому манифесту (`rework/architecture.md` §3-4): keystone стал двумя
рядами (измеренная тройка парков + именованный пробел под свидетельство
владельца), 3 failure-матрицы (s12/s21/s32 старой нумерации) заменены
накопительными картами закрытия разделов (`scheme: kind: lestnitsa`),
ORION перенесён на открытие раздела 2 как заземление, два новых заземления
(раздел 1 — склад/порт классически; раздел 4 — реагирование на исключения
классически), last-mile разбит на Starship/Zipline, Cruise разбит на
событие/цену, Q&A разбит на чистый Q&A + чеклист-карточку, новый кадр
счёта сквозной линии закрывает лекцию перед кольцевым возвратом к s01.

РЕШЕНИЯ ЭТОЙ СБОРКИ, отклоняющиеся от буквы `architecture.md` (см. §9
текста issue про CLAUDE.md override и `iteration-log.md` за полный разбор):

1. **`razvilka:` НЕ применена к decision framework (s42).** Форма держит
   ОДНО да/нет-ветвление с двумя целыми случаями в каждой ветке — семь
   критериев лекции не раскладываются на такую пару без искажения. Взят
   `row_blocks:` — семь строк «критерий / объяснение / кейс-учитель»,
   форма именно для этого разбора (см. `rowblocks.py` docstring).
2. **`см. sNN` НЕ поставлена на кадре s41 (trucker shortage structural),**
   хотя architecture.md §4 буквально предлагает «назвать явным callback
   `см. s20`». CLAUDE.md No Extra Content Rule п.12 запрещает видимые
   forward/back-ссылки на другие кадры явно и без исключений — это
   фундаментальное правило, которое не пересматривается планом одного
   цикла. Callback достигнут ПОВТОРОМ ТОЙ ЖЕ ЦИФРЫ (78 000) без указателя
   на номер кадра.
3. **Счёт сквозной линии (s46) несёт BOTH опоры closing**, а не одну:
   `piktogrammy` — БЕЗ-БАЗЫ дисциплина (17 из 31, по образцу Л11 s43), и
   текстовый мост к park-triple разрыву keystone в теле/заметках. См.
   `REESTR-RAZBOROV.md` §«Число сквозной линии» — обе опоры совместимы,
   решение какая несёт ПЕРВИЧНОЕ закрытие оставлено explicitly за
   `methodology-critic` Фазы 4, как и предписывал план.
4. **`columns.columns_of` вызывается с `require_type=None`** — в этой деке
   поле `type` несёт документальную роль (frontmatter, README презентации),
   а не единственный переключатель форм; несколько кадров объявляют
   `columns:` при `type: comparison` ИЛИ `type: assertion_visual`
   одновременно с `blocks:`/`row_blocks:` на других частях того же кадра.
   Разрешение строгой проверки было бы чисто декоративной правкой
   фронтматтера без изменения смысла — сделано здесь явно, не скрыто.

Запуск:
  python3 build_lec13.py                  — собрать PPTX (по умолчанию)
  python3 build_lec13.py --render         — ещё PDF и PNG (soffice+pdftoppm)
  python3 build_lec13.py --only s01,s47   — собрать ТОЛЬКО эти кадры
  python3 build_lec13.py --selftest       — прогнать самопроверку ядра
"""
import argparse
import re
import sys
from dataclasses import replace
from pathlib import Path

from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

HERE = Path(__file__).resolve().parent              # .../lec-13/rendered
LEC_ROOT = HERE.parent                                # .../lec-13
REPO_ROOT = HERE.parents[3]                           # корень репозитория
sys.path.insert(0, str(REPO_ROOT / "tools" / "presentation-build"))

from deckkit import (axis, columns, figure, floor, ikonki, itog, ladder,  # noqa: E402
                     markup, media, metrics, piktogrammy, plates, polosy,
                     prims, report, rowblocks, scheme, slidefile, tables,
                     timeline)
from deckkit import render as rnd                     # noqa: E402
from deckkit.theme import (DEEP, GOLD, LIGHT, MID, SURFACE, TEAL,  # noqa: E402
                           WHITE, SLIDE_H, SLIDE_W)

IKON_DIR = HERE / "assets" / "icons"

# ─── ПОЛ КЕГЛЯ ВИДИМОГО СЛОЯ: 15 пт — решение владельца (issue #307),
# тот же приём, что у Лекций 9/10/11.
floor.VIS_PT = 15.0

SLIDES_DIR = LEC_ROOT / "slides"
OUT = HERE / "lec-13.pptx"
SNAPS = HERE / "snapshots"

# ════════════════════════════════════════════════════════════════════
# геометрия этой деки
# ════════════════════════════════════════════════════════════════════
MX = 0.55
FULL_W = SLIDE_W - 2 * MX                # 12,23"
TITLE_Y, TITLE_H = 0.40, 0.92
TITLE_H_NARROW = 1.95
BODY_TOP = 1.46
FOOT_BOT = 7.44
FOOT_H_MAX = 0.95
FOOT_PT, FOOT_LS = 15.0, 1.12
FOOT_GAP = 0.12
MEDIA_W = 4.30
MEDIA_H_CAP = 3.40
# Точечный потолок высоты БОКОВОГО снимка на отдельный кадр — тот же приём,
# что `build_lec11.MEDIA_H_CAP_OVERRIDE` (:165, там `s31`: тёмное мелкое
# фото на умолчательном потолке 3,40" подняли до 5,2" точечно). Пуст: ни
# одному кадру этой деки такой правки пока не требуется — слот заведён
# ЗАРАНЕЕ, чтобы расстановщику фото не пришлось лезть в раскладку.
MEDIA_H_CAP_OVERRIDE = {}
COL_GAP = 0.34
# Полоса 2-3 фото в ряд (`photos:`) — высота слота и точечные её правки,
# `build_lec11` (:166 `PHOTO_STRIP_H_OVERRIDE`, там `s37` делит кадр с
# `polosy:` и получает 1,1" вместо 1,85").
PHOTO_STRIP_H = 1.85
PHOTO_STRIP_H_OVERRIDE = {}
# Слот снимка раздела на дивайдере — ФИКСИРОВАННЫЙ, не по остатку высоты:
# `build_lec09.DIVIDER_IMG_W/H` (:159). Текст дивайдера короткий, подбирать
# слот по остатку тут нечего.
DIVIDER_IMG_W, DIVIDER_IMG_H = 4.60, 3.60
DIVIDER_IMG_Y = 0.95
GAP = 0.10
HERO_TOP = 0.10
BODY_PT = 15.0
TICK_W, TICK_H = 1.05, 0.055

# Типы этой лекции, идущие через `content()`. divider/cover/qa/hero_closing
# как cover-вариант идут собственными раскладками ниже.
CONTENT_TYPES = {"assertion_visual", "comparison", "case_study", "keystone",
                 "stage_overview", "hero_cover", "hero_closing"}

PLATES = replace(plates.DEFAULT, value_key_color=LIGHT, max_per_row=3,
                 label_pt=15.0, note_pt=15.0, value_lo=15.0,
                 value_floor=15.0, pad=0.12)

SCHEME = scheme.SchemeStyle(ai_by_word=False, step_rows=4,
                            step_hi=16.0, step_lo=15.0, lab_pt=15.0,
                            cap_pt=15.0)

columns.HEAD_PT = 15.0
columns.ITEM_HI, columns.ITEM_LO, columns.ITEM_FLOOR = 16.0, 15.0, 15.0

FIG = replace(figure.DEFAULT, val_hi=56.0, val_lo=32.0,
             unit_pt=16.0, base_pt=15.0, note_pt=15.0, min_h=1.40, pad=0.14)

ITOG = replace(itog.DEFAULT, chip_pt=15.0, text_pt=16.0, text_ls=1.14)

TIMELINE = replace(timeline.DEFAULT, unit_pt=15.0, cap_pt=15.0,
                   stage_pt=15.0, head_pt=15.0, txt_pt=15.0, lab_pt=15.0,
                   val_pt=15.0, srok_txt_pt=15.0, end_pt=15.0)
POLOSY = polosy.PolosyStyle(lab_pt=15.0, val_pt=15.0, mn_pt=15.0,
                            leg_pt=15.0, tick_pt=15.0, unit_pt=15.0,
                            cap_pt=15.0)
PIKTO = piktogrammy.PiktoStyle(leg_txt_pt=15.0)

AXIS = replace(axis.DEFAULT, lab_pt=15.0, unit_pt=15.0, cap_pt=15.0,
              end_pt=15.0)


def _obyortki(mod, st, h_fn, c_fn, d_fn):
    mod.height = lambda d, w: h_fn(d, w, st)
    mod.check = lambda sid, d, w: c_fn(sid, d, w, st)
    mod.draw = lambda s, sid, d, x, y, w, tag=None: d_fn(
        s, sid, d, x, y, w, st, tag=tag)


_obyortki(axis, AXIS, axis.axis_h, axis.check_axis, axis.draw_axis)

LADDER = replace(ladder.DEFAULT, step_hi=17.0, step_lo=15.0, axis_pt=15.0,
                 axis_h=0.30, cap_pt=15.0)
_obyortki(ladder, LADDER, ladder.ladder_h, ladder.check_ladder,
         ladder.draw_ladder)


def resolve_media(meta, sid):
    """`media.media_path`, но пробует абсолютный путь по трём конвенциям
    (от корня репозитория, от `rendered/`, от `LEC_ROOT`) — тот же приём,
    что у Л11."""
    m = str(meta.get("media") or "").strip()
    if not m or m in ("none", "None") or Path(m).is_absolute():
        return media.media_path(meta, LEC_ROOT, "")
    for root in (REPO_ROOT, HERE, LEC_ROOT):
        p = root / m
        if p.exists():
            meta["media"] = str(p)
            break
    return media.media_path(meta, LEC_ROOT, "")


def photos_of(sl):
    """`photos: [{media, caption}]` — полоса 2-3 фото в ряд, у каждого своя
    однострочная подпись-вывод под ним (`media.photo_strip`; ширину на
    число фото делит само ядро). Разбор фронтматтера ЛОКАЛЬНЫЙ — порт
    `build_lec11.content` (:1114-1122): ядро путей не разрешает, конвенция
    пути у каждой деки своя, и разрешает её `resolve_media` выше.

    Подпись здесь — часть формы (вывод под кадром, образец Л10 s20), а не
    атрибуция источника: источники фотографий на слайде не подписывают
    (решение О17/О18, см. `check_side_caption`)."""
    raw = sl.meta.get("photos")
    if not isinstance(raw, list) or not raw:
        return None
    out = []
    for item in raw:
        if isinstance(item, dict):
            out.append({"media": resolve_media(
                {"media": item.get("media")}, sl.sid),
                "caption": str(item.get("caption") or "")})
        else:
            out.append({"media": resolve_media({"media": item}, sl.sid),
                        "caption": ""})
    if len(out) > 3:
        report.warn(f"[кадр] {sl.sid}: в полосе {len(out)} фото — в ряд "
                    f"читаются 2-3, дальше каждый кадр уходит в миниатюру")
    return out


def check_side_caption(sl):
    """БОКОВОЙ (не-hero) снимок на кадре НЕ подписывается: «источники
    фотографий на слайде не подписывать» — решение владельца О17/О18,
    зафиксированное в docstring `build_lec09.footer` (:527). Атрибуция
    такого снимка живёт в заметках лектора и в `.url` рядом с файлом.

    Поле, объявленное автором и молча выброшенное сборкой, хуже отказа —
    поэтому сторож называет его вслух. Тег `[кадр]` не блокирующий: это
    замечание о лишнем поле, а не физический предел кадра."""
    if str(sl.meta.get("media_caption") or "").strip():
        report.warn(f"[кадр] {sl.sid}: `media_caption` при боковом снимке "
                    f"не рисуется — источники фотографий на слайде не "
                    f"подписывают (О17/О18); перенести в заметки и `.url`")


# ════════════════════════════════════════════════════════════════════
# общие части кадра
# ════════════════════════════════════════════════════════════════════


def gold_tick(s, sid, x, y):
    prims.rect(s, x, y, TICK_W, TICK_H, GOLD, count="акцент")
    report.GOLD_SEEN.add(sid)


def heading(s, sl, width=None, color=DEEP):
    if not sl.title:
        report.warn(f"[заголовок] {sl.sid}: поле `title` пусто")
        return BODY_TOP
    w = FULL_W if width is None else width
    th_box = TITLE_H if w >= FULL_W - 0.5 else TITLE_H_NARROW
    sz = metrics.fit_size(sl.title, w, th_box, hi=27.0, lo=19.0,
                          floor=15.0, bold=True, ls=1.08,
                          tag=f"{sl.sid}/заголовок")
    th = metrics.est_h(sl.title, sz, w, 1.08, True)
    prims.text_box(s, MX, TITLE_Y, w, th, sl.title, size=sz,
                   bold=True, color=color, ls=1.08, tag=f"{sl.sid}/заголовок")
    sl.tick_y = TITLE_Y + th + 0.07
    return max(BODY_TOP, sl.tick_y + TICK_H + 0.12)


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
    key = "подвал"
    if key not in sl._cache:
        runs = source_runs(sl)
        flat = "".join(r["text"] for r in runs)
        if flat:
            e = metrics.est_h(flat, FOOT_PT, FULL_W, FOOT_LS, italic=True)
            h = min(e, FOOT_H_MAX)
            if e > FOOT_H_MAX + 0.02:
                report.warn(
                    f"[высота] {sl.sid}/подвал: источник не влезает — "
                    f"{len(flat)} знаков, оценка {e:.2f}\" против "
                    f"{FOOT_H_MAX:.2f}\"")
        else:
            h = 0.0
        y = FOOT_BOT - h
        sl._cache[key] = (y, h, y - FOOT_GAP)
    return sl._cache[key]


def body_bot(sl):
    return foot_geom(sl)[2]


def footer(s, sl):
    runs = source_runs(sl)
    if not runs:
        return
    y, h, _bot = foot_geom(sl)
    prims.text_runs(s, MX, y, FULL_W, max(h, 0.3), runs, ls=FOOT_LS,
                    tag=f"{sl.sid}/подвал", quiet=True)


def body_runs(sl, sizes=None):
    sizes = sizes or {}
    runs, first = [], True
    for kind, t in slidefile.body_blocks(sl):
        sz = sizes.get(kind, 15.0)
        if not first:
            runs.append({"text": "", "size": sz, "newpara": True,
                         "space_before": 7})
        first = False
        for r in markup.inline_runs(t, sz, LIGHT if kind == "cap" else DEEP):
            if kind == "cap":
                r["italic"] = True
            if kind == "head":
                r["bold"] = True
            runs.append(r)
    return runs


def place_hero_centered(s, sl, img, body_bot_y, *, target=0.42, w_cap=9.0):
    ar = media.img_ar(img, sl.sid) or (16 / 9)
    w = min(w_cap, (target * SLIDE_W * SLIDE_H * ar) ** 0.5)
    box_h = w / ar + 2 * media.HERO_PAD
    y_top = max(HERO_TOP, HERO_TOP + (body_bot_y - HERO_TOP - box_h) / 2)
    x_box, bot = media.place_hero(s, sl.sid, sl.meta, img, SLIDE_W - MX,
                                  y_top, body_bot_y, w)
    return x_box, bot, y_top


def check_prims(sl, kind, allow=()):
    for f, name in (("blocks", "плашки"), ("scheme", "схема"),
                    ("columns", "столбцы"), ("table", "таблица"),
                    ("figure", "число"), ("itog", "итог"),
                    ("ikonki", "иконки"), ("row_blocks", "строчные-блоки"),
                    ("timeline", "таймлайн"), ("polosy", "полосы"),
                    ("piktogrammy", "пиктограммы")):
        if f in allow:
            continue
        if sl.meta.get(f):
            report.warn(
                f"[{name}] {sl.sid}: поле `{f}` объявлено на кадре типа "
                f"«{kind}» — оно рисуется только на содержательных кадрах")


# ════════════════════════════════════════════════════════════════════
# раскладки: обложка · hero-обложка · дивайдер · qa · hero-закрытие ·
# заземление стадии · содержательный кадр
# ════════════════════════════════════════════════════════════════════


def cover(p, sl, root):
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    check_prims(sl, "cover")
    bb = body_bot(sl)
    runs = []
    for i, (kind, t) in enumerate(slidefile.body_blocks(sl)):
        sz = {"head": 20.0, "cap": 15.0}.get(kind, 17.0)
        for j, r in enumerate(markup.inline_runs(
                t, sz, DEEP if kind != "cap" else LIGHT)):
            r.setdefault("italic", kind == "cap")
            r["newpara"] = bool(i and j == 0)
            if r["newpara"]:
                r["space_before"] = 12
            runs.append(r)
    ty = 1.70
    if runs:
        prims.text_runs(s, MX, ty, FULL_W, bb - ty, runs, ls=1.26,
                        tag=f"{sl.sid}/обложка")
    gy = max(0.40, ty - 0.42)
    prims.rect(s, MX, gy, 1.60, 0.07, GOLD, count="акцент")
    report.GOLD_SEEN.add(sl.sid)
    prims.text_box(s, MX, 0.70, FULL_W, 0.90, sl.title or "", size=36.0,
                   bold=True, color=DEEP, ls=1.08,
                   tag=f"{sl.sid}/обложка-заголовок")
    footer(s, sl)
    return s


def hero_cover(p, sl, root):
    """`hero_cover` — s01. Hero-фото ВО ВСЮ ВЫСОТУ левой половины кадра
    (§5.9, ≥40% площади) + заголовок/тело/плашки трёх событий в правой
    колонке. Разбивка left/right (не top/bottom) — иначе на кадре с
    заголовком + телом + 3 плашками высоты для 40%-площади фото не
    остаётся (замерено первой сборкой: top-вариант давал 14,5%)."""
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    check_prims(sl, "hero_cover", allow=("blocks",))
    bb = body_bot(sl)
    img = resolve_media(sl.meta, sl.sid)
    pl = plates.plates_of(sl, PLATES)
    if img:
        ar = media.img_ar(img, sl.sid) or (16 / 9)
        hero_h = bb - HERO_TOP
        hero_w = min(7.4, hero_h * ar)
        x_right = MX + hero_w
        _x_box, hero_bot = media.place_hero(s, sl.sid, sl.meta, img,
                                            x_right, HERO_TOP, bb, hero_w)
        # `place_hero` ставит снимок ВПРИТЫК К ПРАВОМУ краю `x_right` (тот
        # же приём, что у `hero_closing`/Л11 — он всегда right-anchored);
        # здесь это нужный приём, чтобы снимок занял ЛЕВУЮ половину кадра
        # (x_right = MX+hero_w → снимок в [MX, MX+hero_w]), но колонка
        # текста обязана начинаться ПОСЛЕ правого края снимка (`x_right`),
        # а не после возвращённого `_x_box` (левого края снимка) — иначе
        # текст садится поверх снимка на всю его ширину (найдено первым же
        # снимком iter 1: заголовок и плашки лежали прямо на фото).
        col_x = x_right + COL_GAP
        col_w = (SLIDE_W - MX) - col_x
    else:
        report.warn(f"[кадр] {sl.sid}: hero_cover без снимка — §5.9 не "
                    "может быть выполнен")
        col_x, col_w = MX, FULL_W
    y = HERO_TOP + 0.10
    if sl.title:
        sz = metrics.fit_size(sl.title, col_w, 1.3, hi=30.0, lo=22.0,
                              floor=20.0, bold=True, ls=1.10,
                              tag=f"{sl.sid}/заголовок")
        th = metrics.est_h(sl.title, sz, col_w, 1.10, True)
        prims.text_box(s, col_x, y, col_w, th, sl.title, size=sz, bold=True,
                       color=DEEP, ls=1.10, tag=f"{sl.sid}/заголовок")
        y += th + 0.08
        gold_tick(s, sl.sid, col_x, y)
        y += 0.16
    body_runs_ = body_runs(sl, {"head": 18.0, "bullet": 15.0, "para": 15.0})
    pst = replace(PLATES, max_per_row=1)
    pl_h = plates.plates_h(pl, col_w, pst) if pl else 0.0
    if body_runs_:
        avail = bb - y - (pl_h + GAP if pl else 0.0)
        metrics.fit_runs(body_runs_, col_w, avail, ls=1.24,
                         tag=f"{sl.sid}/тело", proj_base=BODY_PT)
        floor.check_runs(body_runs_, f"{sl.sid}/тело")
        bh = min(avail, metrics.runs_h(body_runs_, col_w, 1.24))
        prims.text_runs(s, col_x, y, col_w, bh, body_runs_, ls=1.24,
                        tag=f"{sl.sid}/тело")
        y += bh + GAP
    if pl:
        if pl_h > bb - y + 0.02:
            report.warn(f"[плашки] {sl.sid}: плашки просят {pl_h:.2f}\" "
                        f"при {bb - y:.2f}\" свободных")
        plates.draw_plates(s, sl.sid, pl, col_x, y, col_w, pst)
    footer(s, sl)
    return s


def hero_closing(p, sl, root):
    """`hero_closing` — s47. Hero-фото ВО ВСЮ ВЫСОТУ правой половины кадра
    (§5.9, ≥40% площади, тот же left/right приём, что `hero_cover`) +
    заголовок/тело/плашки поимённого ответа в левой колонке."""
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    check_prims(sl, "hero_closing", allow=("blocks",))
    bb = body_bot(sl)
    img = resolve_media(sl.meta, sl.sid)
    pl = plates.plates_of(sl, PLATES)
    if img:
        ar = media.img_ar(img, sl.sid) or (16 / 9)
        hero_h = bb - HERO_TOP
        hero_w = min(7.8, hero_h * ar)
        x_hero = SLIDE_W - MX - hero_w
        x_box, hero_bot = media.place_hero(s, sl.sid, sl.meta, img,
                                           SLIDE_W - MX, HERO_TOP, bb, hero_w)
        col_w = x_hero - COL_GAP - MX
    else:
        report.warn(f"[кадр] {sl.sid}: hero_closing без снимка — §5.9 не "
                    "может быть выполнен")
        col_w = FULL_W
    y = heading(s, sl, width=col_w)
    body_runs_ = body_runs(sl, {"head": 18.0, "bullet": 15.0, "para": 15.0})
    pst = replace(PLATES, max_per_row=1)
    pl_h = plates.plates_h(pl, col_w, pst) if pl else 0.0
    if body_runs_:
        avail = bb - y - (pl_h + GAP if pl else 0.0)
        metrics.fit_runs(body_runs_, col_w, avail, ls=1.22,
                         tag=f"{sl.sid}/тело", proj_base=BODY_PT)
        floor.check_runs(body_runs_, f"{sl.sid}/тело")
        th = min(avail, metrics.runs_h(body_runs_, col_w, 1.22))
        prims.text_runs(s, MX, y, col_w, th, body_runs_, ls=1.22,
                        tag=f"{sl.sid}/тело")
        y += th + GAP
    if pl:
        if pl_h > bb - y + 0.02:
            report.warn(f"[плашки] {sl.sid}: плашки просят {pl_h:.2f}\" "
                        f"при {bb - y:.2f}\" свободных")
        plates.draw_plates(s, sl.sid, pl, MX, y, col_w, pst)
    footer(s, sl)
    return s


_NAMED_ITEM = re.compile(r"(?=\*\*[^*]+\*\*\s+—\s)")


def split_named_items(t):
    """Разрез абзаца «**Склад** — … **Порт** — …» на отдельные строки по
    границе каждого именованного пункта — порт `build_lec11.
    split_named_items` (сама находка и решение — оттуда). Без разреза
    `slidefile.body_blocks` схлопывает перенос строки в пробел, и четыре
    пункта дивайдера читаются одним бегущим абзацем — найдено первым же
    снимком (`s06`, иконки `[иконка]` тут ни при чём, чисто раскладка)."""
    parts = [p.strip() for p in _NAMED_ITEM.split(t) if p.strip()]
    return parts if len(parts) > 1 else [t]


def _divider_content_height(sl, bb, body_w):
    """Сухой прогон той же арифметики, что в `divider`, БЕЗ рисования —
    только чтобы узнать итоговую высоту блока (заголовок + тело), и
    вертикально отцентровать его в кадре (§ Visual Mass Balance, иначе
    дивайдер с коротким телом стоит прилипшим к потолку, а нижние 50-65%
    кадра пустуют — найдено на s06/s14/s24/s36)."""
    y = 0.70
    if sl.title:
        sz = metrics.fit_size(sl.title, body_w, 1.05, hi=30.0, lo=20.0,
                              floor=16.0, bold=True, ls=1.10,
                              tag=f"{sl.sid}/дивайдер-имя-сух")
        th = metrics.est_h(sl.title, sz, body_w, 1.10, True)
        y += th + 0.04 + 0.14
    blocks_left = len(slidefile.body_blocks(sl))
    for kind, t in slidefile.body_blocks(sl):
        blocks_left -= 1
        if kind == "head":
            sz = metrics.fit_size(t, body_w, 1.05, hi=30.0, lo=20.0,
                                  floor=16.0, bold=True, ls=1.10,
                                  tag=f"{sl.sid}/дивайдер-имя-сух")
            h = metrics.est_h(t, sz, body_w, 1.10, True)
            y = y + h + 0.04 + 0.10
        else:
            runs = []
            for i, part in enumerate(split_named_items(t)):
                piece = markup.inline_runs(part, 15.5, DEEP)
                if i:
                    piece[0]["newpara"] = True
                    piece[0]["space_before"] = 6
                runs.extend(piece)
            reserve = 0.22 * blocks_left
            avail = max(0.3, bb - y - reserve)
            metrics.fit_runs(runs, body_w, avail, ls=1.20,
                             tag=f"{sl.sid}/дивайдер-тело-сух", proj_base=15.5)
            h = min(avail, metrics.runs_h(runs, body_w, 1.20))
            y = y + h + 0.06
    return y


def divider(p, sl, root):
    """Дивайдер раздела. Снимок раздела (`media:`; `media_hero` на
    дивайдерах этой деки не объявляется) встаёт боковой колонкой справа в
    ФИКСИРОВАННЫЙ слот `DIVIDER_IMG_W×H` на `DIVIDER_IMG_Y` — порт
    `build_lec09.divider` (:698-705 раскладка, :734-735 рисование). Текст
    дивайдера сужается на ширину коробки снимка, и сухой прогон высоты
    (`_divider_content_height`) обязан считать УЖЕ СУЖЕННУЮ колонку —
    иначе вертикальное центрирование меряет не ту ширину."""
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    prims.rect(s, 0, 0, 0.17, SLIDE_H, MID, count="полоса")
    check_prims(sl, "divider")
    bb = body_bot(sl)
    body_x = MX + 0.22
    body_w = FULL_W - 0.22
    img = resolve_media(sl.meta, sl.sid)
    img_box = None
    if img:
        check_side_caption(sl)
        mw, mh = media.media_box_size(media.img_ar(img, sl.sid),
                                      DIVIDER_IMG_W, DIVIDER_IMG_H)
        body_w = FULL_W - 0.22 - mw - COL_GAP
        img_box = (body_x + body_w + COL_GAP, DIVIDER_IMG_Y, mw, mh)
    if img_box:
        # Рядом со снимком текст НЕ центрируется вертикально: центрирование
        # заведено для дивайдера БЕЗ иллюстрации (пустые нижние 50-65%
        # кадра — см. `_divider_content_height`), а рядом со снимком оно
        # разводит две колонки по вертикали — верх текстовой пустует, пока
        # фото уже началось (видно на первом же снимке k-06). Тот же пин,
        # что у `build_lec09.divider`: текст от 1,05" при снимке от 0,95".
        y = DIVIDER_IMG_Y + 0.10
    else:
        content_bottom_dry = _divider_content_height(sl, bb, body_w)
        slack = max(0.0, bb - content_bottom_dry)
        y = 0.70 + slack * 0.38
    if sl.title:
        sz = metrics.fit_size(sl.title, body_w, 1.05, hi=30.0, lo=20.0,
                              floor=16.0, bold=True, ls=1.10,
                              tag=f"{sl.sid}/дивайдер-имя")
        th = metrics.est_h(sl.title, sz, body_w, 1.10, True)
        prims.text_box(s, body_x, y, body_w, th, sl.title, size=sz, bold=True,
                       color=DEEP, ls=1.10, tag=f"{sl.sid}/дивайдер-имя")
        y += th + 0.04
        gold_tick(s, sl.sid, body_x, y)
        y += 0.14
    blocks_left = len(slidefile.body_blocks(sl))
    for kind, t in slidefile.body_blocks(sl):
        blocks_left -= 1
        if kind == "head":
            sz = metrics.fit_size(t, body_w, 1.05, hi=30.0, lo=20.0,
                                  floor=16.0, bold=True, ls=1.10,
                                  tag=f"{sl.sid}/дивайдер-имя")
            h = metrics.est_h(t, sz, body_w, 1.10, True)
            prims.text_box(s, body_x, y, body_w, h, t, size=sz, bold=True,
                           color=DEEP, ls=1.10, tag=f"{sl.sid}/дивайдер-имя")
            content_bottom = y + h
            y = content_bottom + 0.04
            y += 0.10
        else:
            runs = []
            for i, part in enumerate(split_named_items(t)):
                piece = markup.inline_runs(part, 15.5, DEEP)
                if i:
                    piece[0]["newpara"] = True
                    piece[0]["space_before"] = 6
                runs.extend(piece)
            reserve = 0.22 * blocks_left
            avail = max(0.3, bb - y - reserve)
            metrics.fit_runs(runs, body_w, avail, ls=1.20,
                             tag=f"{sl.sid}/дивайдер-тело", proj_base=15.5)
            floor.check_runs(runs, f"{sl.sid}/дивайдер-тело")
            h = min(avail, metrics.runs_h(runs, body_w, 1.20))
            prims.text_runs(s, body_x, y, body_w, h + 0.04, runs, ls=1.20,
                            tag=f"{sl.sid}/дивайдер-тело", quiet=True)
            content_bottom = y + h
            y = content_bottom + 0.06
        if content_bottom > bb - 0.2:
            report.warn(f"[высота] {sl.sid}/дивайдер: текст дошёл до "
                        f"подвала — {content_bottom:.2f}\" при пределе "
                        f"{bb:.2f}\"")
            break
    if img_box:
        media.draw_media(s, sl.sid, img, *img_box)
    footer(s, sl)
    return s


def qa(p, sl, root):
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    check_prims(sl, "qa")
    title = sl.title or "Вопросы"
    sz = metrics.fit_size(title, FULL_W, 1.2, hi=44.0, lo=30.0, floor=28.0,
                          bold=True, ls=1.05, tag=f"{sl.sid}/qa-заголовок")
    th = metrics.est_h(title, sz, FULL_W, 1.05, True)
    y = 2.40
    prims.text_box(s, MX, y, FULL_W, th, title, size=sz, bold=True,
                   color=DEEP, align=PP_ALIGN.CENTER, ls=1.05,
                   tag=f"{sl.sid}/qa-заголовок")
    y += th + 0.30
    prims.rect(s, SLIDE_W / 2 - 0.8, y, 1.6, 0.07, GOLD, count="акцент")
    report.GOLD_SEEN.add(sl.sid)
    y += 0.45
    body = body_runs(sl, {"cap": 17.0, "bullet": 17.0, "para": 17.0})
    if body:
        bh = metrics.runs_h(body, FULL_W, 1.3)
        prims.text_runs(s, MX, y, FULL_W, bh, body, ls=1.3,
                        align=PP_ALIGN.CENTER, tag=f"{sl.sid}/qa-тело")
    footer(s, sl)
    return s


def stage_overview(p, sl, root):
    """`stage_overview` — s07/s15/s29/s30/s37. Заголовок · строка-
    определение · схема (если есть) · иконко-карточки · золотая полоса
    решения стадии. Собственная раскладка, порядок строгий (канон
    `stroenie-i-povestvovanie.md` §3)."""
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    check_prims(sl, "stage_overview",
               allow=("scheme", "ikonki", "itog", "blocks"))
    bb = body_bot(sl)
    pl = plates.plates_of(sl, PLATES)
    it = itog.itog_of(sl, st=ITOG)
    it_h = itog.itog_h(it, FULL_W, ITOG) if it else 0.0
    pl_h = plates.plates_h(pl, FULL_W, PLATES) if pl else 0.0
    # НИЗ кадра — полоса плашек и золотая полоса решения стадии — остаётся
    # на полную ширину (та же причина, что в `content`: длинные value/note
    # в суженную колонку не укладываются), поэтому его высота считается
    # ПЕРВОЙ и задаёт потолок снимку.
    low_h = pl_h + (GAP if pl else 0.0) + it_h + (GAP if it else 0.0)
    col_w, img_box, img_bot = FULL_W, None, 0.0
    img = resolve_media(sl.meta, sl.sid)
    if img:
        # Колонка снимка стоит от самого ЗАГОЛОВКА (`TITLE_Y`), а не от
        # верха тела: тот же приём, что у `build_lec09.divider` — там
        # снимок тоже начинается выше тела. Замер s29 (Starship): от верха
        # тела снимку оставалось 1,01", от заголовка — 3,06", то есть
        # разница между миниатюрой и настоящей иллюстрацией. Сужается при
        # этом заголовок + строка-определение + схема + иконко-карточки
        # (`ikonki_h` от ширины колонки НЕ зависит — замерено: 0,90" и на
        # 12,23", и на 7,59").
        check_side_caption(sl)
        h_avail = bb - low_h - TITLE_Y
        if h_avail >= 0.6:
            mw, mh = media.media_box_size(
                media.img_ar(img, sl.sid), sl.media_w or MEDIA_W,
                min(MEDIA_H_CAP_OVERRIDE.get(sl.sid, MEDIA_H_CAP), h_avail))
            col_w = FULL_W - mw - COL_GAP
            img_box = (MX + col_w + COL_GAP, TITLE_Y, mw, mh)
            img_bot = TITLE_Y + mh
        else:
            # Честный отказ вместо снимка поверх плашек — тот же договор,
            # что у «места не осталось» в `content`.
            report.warn(f"[кадр] {sl.sid}: фото не рисуется — низ кадра "
                        f"(плашки + решение стадии) оставил {h_avail:.2f}\" "
                        f"вместо нужных 0.6\"+")
    y = heading(s, sl, width=col_w)
    caps = [t for k, t in slidefile.body_blocks(sl) if k == "cap"]
    if caps:
        ch = metrics.est_h(caps[0], 16.0, col_w, 1.22, italic=True)
        prims.text_box(s, MX, y, col_w, ch, caps[0], size=16.0, italic=True,
                       color=LIGHT, ls=1.22, tag=f"{sl.sid}/определение")
        y += ch + GAP
    sch = scheme.scheme_of(sl, SCHEME)
    if sch:
        scheme.check_scheme(sl.sid, sch, col_w, SCHEME)
        y += scheme.draw_scheme(s, sl.sid, sch, MX, y, col_w, SCHEME) + GAP
    ik = ikonki.ikonki_of(sl)
    if ik:
        ik_h = ikonki.ikonki_h(ik, col_w)
        avail = bb - y - (it_h + GAP if it else 0) - (
            (pl_h + GAP) if pl else 0)
        if ik_h > avail + 0.02:
            report.warn(
                f"[иконки] {sl.sid}: карточки просят {ik_h:.2f}\" при "
                f"{avail:.2f}\" свободных")
        extra = avail - ik_h
        if extra > 0.5:
            # §Visual Mass Balance (замер s07/s15/s37): общая пустота между
            # определением и `itog` не исчезает от сдвига — она только
            # переезжает между «до иконок» и «после иконок». 0.42 — ближе
            # к середине (бывший /2), чем чистый подъём к определению:
            # эмпирически так читается как одна группа «определение + как»,
            # а не два далёких острова.
            y += extra * 0.42
        ikonki.draw_ikonki(s, IKON_DIR, ik, MX, y, col_w, tag=sl.sid)
        y += ik_h + GAP
    else:
        report.warn(f"[иконки] {sl.sid}: обзорный кадр стадии без `ikonki`")
    # Низ кадра (полная ширина) обязан начаться ПОД снимком, иначе плашки
    # лезут в его колонку. Коробка снимка посчитана так, что `img_bot`
    # никогда не ниже `bb - low_h`, — плашкам места хватает по построению.
    y = max(y, img_bot + GAP if img_box else y)
    if pl:
        pst = plates.DEFAULT if False else PLATES
        y += plates.draw_plates(s, sl.sid, pl, MX, y, FULL_W, pst) + GAP
    if it:
        itog.check_itog(sl.sid, it, FULL_W, ITOG)
        iy = max(y, bb - it_h)
        itog.draw_itog(s, sl.sid, it, MX, iy, FULL_W, ITOG,
                       tag=f"{sl.sid}/итог")
        report.GOLD_SEEN.add(sl.sid)
    else:
        report.warn(f"[итог] {sl.sid}: обзорный кадр стадии без `itog`")
    if img_box:
        media.draw_media(s, sl.sid, img, *img_box)
    gold_tick(s, sl.sid, MX, sl.tick_y or (TITLE_Y + 0.98))
    footer(s, sl)
    return s


def keystone_gap_box(s, sid, text, x, y, w):
    """Полоса именованного пробела (`todo_gap:`) — s05, ряд 2 keystone:
    своё свидетельство владельца по логистике/транспорту (решение №3
    architecture.md, блокирующая внешняя зависимость — слот держит место
    честно, не изобретается исполнителем). Визуально ОТЛИЧНА от Ocean
    rounded box: белая заливка, серый контур, БЕЗ золота — тот же приём,
    что `build_lec11.keystone_gap_box` (Лекция 10/11 «честный пробел»)."""
    sz = 15.0
    h = metrics.est_h(text, sz, w - 0.28, 1.22) + 0.20
    prims.rect(s, x, y, w, h, WHITE, stroke=MID, stroke_pt=1.25)
    prims.text_runs(s, x + 0.14, y + 0.10, w - 0.28, h - 0.20,
                    markup.inline_runs(text, sz, DEEP), ls=1.22,
                    tag=f"{sid}/пробел")
    return h


def content(p, sl, root):
    """Содержательный кадр: заголовок · плашки · число · схема · таймлайн
    · полосы · пиктограммы · иконки · столбцы/таблица · строчные блоки ·
    тело · БОКОВОЙ СНИМОК · полоса фото · itog · подвал.

    СНИМОК. `media_hero: true` — крупный кадр-свидетельство (сам снимок и
    есть утверждение кадра, §5.9). Без него `media:` — боковая колонка
    справа, `media_2:` — второй снимок стопкой под первым, `photos:` —
    полоса 2-3 фото в ряд под телом. Боковая колонка считается ПОСЛЕ
    тяжёлых форм: формы остаются на ПОЛНУЮ ширину кадра, сужается только
    тело — причина названа в docstring `build_lec11.content` прямо
    («разборы с длинными value/note не укладываются в суженную боковым
    снимком колонку»), приём оттуда же (:1318-1360, :1459-1461)."""
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    kind = str(sl.meta.get("type") or "assertion_visual")
    if kind == "case_study":
        prims.rect(s, 0, 0, 0.17, SLIDE_H, TEAL, count="полоса")
    is_content = kind in CONTENT_TYPES
    bb = body_bot(sl)
    it = itog.itog_of(sl, st=ITOG) if is_content else None
    it_h = itog.itog_h(it, FULL_W, ITOG) if it else 0.0
    # `photos:` — полоса 2-3 фото в ряд, резервируется ПЕРВОЙ (до hero и
    # до боковой колонки), тем же ходом, что `itog`, и стоит НАД ним:
    # решение стадии ближе к подвалу, полоса фото выше. Порт
    # `build_lec11.content` (:1105-1122).
    photos = photos_of(sl) if is_content else None
    strip_h = (PHOTO_STRIP_H_OVERRIDE.get(sl.sid, PHOTO_STRIP_H)
               if photos else 0.0)
    itog_y = bb - it_h
    photo_strip_y = itog_y - strip_h - (GAP if photos and it else 0.0)
    bb2 = photo_strip_y - (GAP if photos or it else 0.0)

    img = resolve_media(sl.meta, sl.sid)
    hero = img is not None and bool(sl.meta.get("media_hero"))
    col_bot, body_w_top = bb2, FULL_W
    if hero:
        x_box, col_bot, _y_top = place_hero_centered(s, sl, img, bb2)
        body_w_top = x_box - COL_GAP - MX
        y = heading(s, sl, width=body_w_top)
    else:
        y = heading(s, sl)

    if not is_content:
        check_prims(sl, kind)

    pl = plates.plates_of(sl, PLATES) if is_content else []
    if pl:
        y += plates.draw_plates(s, sl.sid, pl, MX, y, body_w_top, PLATES) + GAP

    todo = str(sl.meta.get("todo_gap") or "").strip() if is_content else ""
    if todo:
        y += keystone_gap_box(s, sl.sid, todo, MX, y, body_w_top) + GAP

    fig = figure.figure_of(sl, FIG) if is_content else None
    if fig:
        figure.check_figure(sl.sid, fig, body_w_top, FIG)
        y += figure.draw_figure(s, sl.sid, fig, MX, y, body_w_top, FIG) + GAP

    sch = scheme.scheme_of(sl, SCHEME) if is_content else None
    if sch:
        scheme.check_scheme(sl.sid, sch, body_w_top, SCHEME)
        y += scheme.draw_scheme(s, sl.sid, sch, MX, y, body_w_top, SCHEME) + GAP

    tml = timeline.timeline_of(sl) if is_content else None
    if tml:
        timeline.check_timeline(sl.sid, tml, body_w_top, TIMELINE)
        y += timeline.draw_timeline(s, sl.sid, tml, MX, y, body_w_top,
                                    TIMELINE) + GAP

    pol = polosy.polosy_of(sl, POLOSY) if is_content else None
    if pol:
        polosy.check_polosy(sl.sid, pol, body_w_top, POLOSY)
        y += polosy.draw_polosy(s, sl.sid, pol, MX, y, body_w_top,
                                POLOSY) + GAP

    pik = piktogrammy.pikto_of(sl, st=PIKTO) if is_content else None
    if pik:
        piktogrammy.check_pikto(sl.sid, pik, body_w_top, PIKTO)
        y += piktogrammy.draw_pikto(s, sl.sid, pik, MX, y, body_w_top,
                                    PIKTO) + GAP

    ik = ikonki.ikonki_of(sl) if is_content else None
    if ik:
        ik_h = ikonki.ikonki_h(ik, body_w_top)
        avail_ik = col_bot - y
        if ik_h > avail_ik + 0.02:
            report.warn(f"[иконки] {sl.sid}: карточки просят {ik_h:.2f}\" "
                        f"при {avail_ik:.2f}\" свободных")
        ikonki.draw_ikonki(s, IKON_DIR, ik, MX, y, body_w_top, tag=sl.sid)
        y += ik_h + GAP

    rb = rowblocks.row_blocks_of(sl) if is_content else None
    cols = columns.columns_of(sl, require_type=None) if is_content else None
    tbl = tables.table_of(sl) if is_content else None

    body_drawn = False
    pure_table = bool(tbl) and not pl and not sch and not cols and not rb
    if pure_table and slidefile.body_blocks(sl):
        runs = body_runs(sl, {"head": 18.0, "cap": 15.0, "bullet": 15.0})
        if runs:
            _mw, min_heights, _mr = tables.table_geom(
                tbl, tables.TBL_FLOOR, body_w_top)
            min_table_h = sum(min_heights)
            intro_budget = max(0.45, min(1.40,
                               (col_bot - y) - min_table_h - 0.12))
            metrics.fit_runs(runs, body_w_top - 0.08, intro_budget, ls=1.20,
                             tag=f"{sl.sid}/тело-вступление", proj_base=None)
            floor.check_runs(runs, f"{sl.sid}/тело-вступление")
            h = metrics.runs_h(runs, body_w_top - 0.08, 1.20)
            prims.text_runs(s, MX + 0.04, y, body_w_top - 0.08, h, runs,
                            ls=1.20, tag=f"{sl.sid}/тело-вступление")
            y += h + 0.12
            body_drawn = True

    if rb:
        rb_h = rowblocks.row_blocks_h(rb, body_w_top)
        avail_rb = col_bot - y
        if rb_h > avail_rb + 0.02:
            report.warn(f"[строчные-блоки] {sl.sid}: блоки просят "
                        f"{rb_h:.2f}\" при {avail_rb:.2f}\" свободных")
        rh = min(rb_h, avail_rb) if avail_rb > 0 else rb_h
        rowblocks.draw_row_blocks(s, sl.sid, rb, MX, y, body_w_top, rh,
                                  tag=f"{sl.sid}/блоки")
        y += rh + GAP

    if cols:
        ch = max(1.2, min(col_bot - y, 2.80))
        columns.draw_columns(s, sl.sid, cols, MX, y, body_w_top, ch,
                             pary=False)
        y += ch + GAP

    if tbl:
        tag = f"{sl.sid}/таблица"
        avail_tbl = max(0.60, col_bot - y)
        size = tables.fit_height(tbl, BODY_PT, avail_tbl, body_w_top)
        tables.check_cols(tbl, size, body_w_top, tag)
        _tw, heights, _rows = tables.table_geom(tbl, size, body_w_top)
        th = sum(heights)
        if th > avail_tbl + 0.02:
            report.warn(f"[таблица] {sl.sid}: таблица просит {th:.2f}\" "
                        f"при {avail_tbl:.2f}\" свободных")
        tables.draw_table(s, MX, y, tbl, size, body_w_top, tag)
        y += th + GAP

    # ── БОКОВАЯ КОЛОННА СО СНИМКОМ (не-hero) ────────────────────────
    # Считается здесь, а не наверху кадра: тяжёлые формы выше рисуются на
    # `body_w_top` (полная ширина), снимок же сужает только ТЕЛО — приём
    # `build_lec11.content` (:1318-1360), и причина названа в его
    # docstring. Порядок ветвей оттуда же: пара снимков стопкой · один
    # снимок · честный отказ, когда формы выше места не оставили.
    body_w, draw_img, draw_img2 = body_w_top, None, None
    img2 = (resolve_media({"media": sl.meta.get("media_2")}, sl.sid)
            if not hero and img and sl.meta.get("media_2") else None)
    h_cap = MEDIA_H_CAP_OVERRIDE.get(sl.sid, MEDIA_H_CAP)
    if not hero and img:
        check_side_caption(sl)
    if not hero and img and img2 and (col_bot - y) >= 1.2:
        # Два снимка стопкой друг над другом в ОДНОЙ боковой колонке
        # (`build_lec11.content:1326-1334`): высота колонки делится
        # пополам, ширина колонки — по более широкой из двух коробок,
        # чтобы тело сужалось один раз на обе.
        mw_slot = sl.media_w or MEDIA_W
        half_h = min(h_cap, col_bot - y) / 2 - COL_GAP / 2
        mw1, mh1 = media.media_box_size(media.img_ar(img, sl.sid),
                                        mw_slot, half_h)
        mw2, mh2 = media.media_box_size(media.img_ar(img2, sl.sid),
                                        mw_slot, half_h)
        mw_col = max(mw1, mw2)
        body_w = body_w_top - mw_col - COL_GAP
        draw_img = (MX + body_w + COL_GAP, y, mw1, mh1)
        draw_img2 = (MX + body_w + COL_GAP, y + mh1 + COL_GAP, mw2, mh2)
    elif not hero and img and (col_bot - y) >= 0.6:
        mw, mh = media.media_box_size(media.img_ar(img, sl.sid),
                                      sl.media_w or MEDIA_W,
                                      min(h_cap, col_bot - y))
        body_w = body_w_top - mw - COL_GAP
        draw_img = (MX + body_w + COL_GAP, y, mw, mh)
    elif not hero and img:
        # Места под снимок не осталось — он НЕ рисуется вовсе, тем же
        # договором, что «файла нет». Визуальный осмотр Л11 поймал на s32
        # обратное поведение: путь считал коробку по ШИРИНЕ, игнорируя
        # ушедшую в минус высоту, и кадр печатал фото ПОВЕРХ подвала.
        report.warn(f"[кадр] {sl.sid}: фото не рисуется — формы выше "
                    f"оставили {col_bot - y:.2f}\" вместо нужных 0.6\"+")

    if not body_drawn:
        runs = body_runs(sl, {"head": 18.0, "cap": 15.0, "bullet": 15.0,
                              "para": 15.0})
        if runs:
            avail = col_bot - y
            if avail > 0.35:
                metrics.fit_runs(runs, body_w - 0.08, avail, ls=1.26,
                                 tag=f"{sl.sid}/тело", proj_base=BODY_PT)
                floor.check_runs(runs, f"{sl.sid}/тело")
                h_text = min(avail, metrics.runs_h(runs, body_w - 0.08, 1.26))
                prims.text_runs(s, MX + 0.04, y, body_w - 0.08, h_text,
                                runs, ls=1.26, tag=f"{sl.sid}/тело")
                y += h_text + GAP
            else:
                report.warn(f"[высота] {sl.sid}/тело: места не осталось "
                            f"({avail:.2f}\")")

    if draw_img:
        media.draw_media(s, sl.sid, img, *draw_img)
    if draw_img2:
        media.draw_media(s, sl.sid, img2, *draw_img2)
    if photos:
        media.photo_strip(s, sl.sid, photos, MX, photo_strip_y, FULL_W,
                          strip_h, tag=f"{sl.sid}/фото-полоса")

    if it:
        itog.check_itog(sl.sid, it, FULL_W, ITOG)
        iy = itog_y
        itog.draw_itog(s, sl.sid, it, MX, iy, FULL_W, ITOG,
                       tag=f"{sl.sid}/итог")
        report.GOLD_SEEN.add(sl.sid)
    gold_tick(s, sl.sid, MX, sl.tick_y or (TITLE_Y + 0.98))
    footer(s, sl)
    return s


# ════════════════════════════════════════════════════════════════════
# сборка
# ════════════════════════════════════════════════════════════════════

BUILDERS = {"cover": cover, "hero_cover": hero_cover,
           "section_divider": divider, "qa": qa,
           "hero_closing": hero_closing, "stage_overview": stage_overview}


def build(slides_dir, out, *, root=None, only=None):
    root = root or slides_dir
    p = prims.new_deck()
    n = 0
    for f in slidefile.slide_files(slides_dir, only):
        sl = slidefile.read_slide(f)
        if sl is None:
            continue
        sl.media_w = None
        kind = str(sl.meta.get("type") or "assertion_visual").strip()
        s = BUILDERS.get(kind, content)(p, sl, root)
        markup.notes_with_links(s, sl.notes)
        if sl.sid not in report.GOLD_SEEN:
            report.warn(f"[золото] {sl.sid}: золотого акцента на кадре нет")
        n += 1
    metrics.font_gaps()
    p.save(str(out))
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", action="store_true",
                    help="ещё PDF и PNG (soffice+pdftoppm, с таймаутом)")
    ap.add_argument("--only", default=None,
                    help="собрать только эти sNN (через запятую) — в "
                    "ОТДЕЛЬНЫЙ файл lec-13-partial.pptx")
    ap.add_argument("--selftest", action="store_true",
                    help="прогнать самопроверку ядра и выйти")
    args = ap.parse_args()

    if args.selftest:
        import subprocess
        rc = subprocess.call([sys.executable, "-m", "deckkit.selftest"],
                             cwd=str(REPO_ROOT / "tools" / "presentation-build"))
        return rc

    out = (HERE / "lec-13-partial.pptx") if args.only else OUT

    report.reset()
    n = build(SLIDES_DIR, out, root=LEC_ROOT, only=args.only)
    blocking = report.report(n, out_name=out.name)

    if not args.only:
        from pptx import Presentation
        prs = Presentation(str(out))
        media.check_hero_order(prs, partial=bool(args.only))
        from deckkit import contrast
        rows = contrast.check(prs, tag=out.name)
        bad = [r for r in rows if r["ok"] is False]
        print(f"\nконтраст видимого слоя: прогонов {len(rows)}, ниже "
              f"порога {len(bad)} на {len({r['page'] for r in bad})} кадрах")

    if args.render:
        rc = rnd.render(out, SNAPS)
        if rc:
            return rc

    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main())
