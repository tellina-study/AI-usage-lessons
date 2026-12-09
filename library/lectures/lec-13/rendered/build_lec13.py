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
Кругом 08.12.2026 к ним добавлены ещё четыре листа — s12a (карьер, БЕЛАЗ),
s29a (Starship: парк и экономика), s30a (ровер Яндекса) и s38a (карта
проходов контейнеровозов); кадров в деке 52.

РЕШЕНИЯ ЭТОЙ СБОРКИ, отклоняющиеся от буквы `architecture.md` (см. §9
текста issue про CLAUDE.md override и `iteration-log.md` за полный разбор):

1. **`razvilka:` НЕ применена к decision framework (s42).** Форма держит
   ОДНО да/нет-ветвление с двумя целыми случаями в каждой ветке — семь
   критериев лекции не раскладываются на такую пару без искажения. Взята
   ТАБЛИЦА (`table:`) — семь строк «Критерий / Правило / Случай-учитель»;
   `row_blocks:` не уложился физически (7.99" при 5.86" бюджета), таблица
   компактнее — см. `iteration-log.md` §5 п.1, где записано то же решение.
2. **`см. sNN` НЕ поставлена на кадре s41 (trucker shortage structural),**
   хотя architecture.md §4 буквально предлагает «назвать явным callback
   `см. s20`». CLAUDE.md No Extra Content Rule п.12 запрещает видимые
   forward/back-ссылки на другие кадры явно и без исключений — это
   фундаментальное правило, которое не пересматривается планом одного
   цикла. Callback достигнут ПОВТОРОМ ТОЙ ЖЕ ЦИФРЫ (78 000) без указателя
   на номер кадра.
3. **Счёт сквозной линии (s46) несёт BOTH опоры closing**, а не одну:
   `piktogrammy` — БЕЗ-БАЗЫ дисциплина (10 из 30 на 09.12.2026, по образцу
   Л11 s43), и текстовый мост к park-triple разрыву keystone в теле/заметках. См.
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
import hashlib
import re
import sys
from dataclasses import replace
from pathlib import Path

from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu

HERE = Path(__file__).resolve().parent              # .../lec-13/rendered
LEC_ROOT = HERE.parent                                # .../lec-13
REPO_ROOT = HERE.parents[3]                           # корень репозитория
sys.path.insert(0, str(REPO_ROOT / "tools" / "presentation-build"))

from deckkit import (axis, columns, figure, floor, ikonki, itog,  # noqa: E402
                     ladder, markup, media, metrics, piktogrammy, plates,
                     polosy, prims, report, rowblocks, scheme, slidefile,
                     tables, timeline)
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
# Внутренний отступ коробки снимка (`media.media_box_size`/`draw_media`,
# умолчание `pad=0.3`): коробка = сам снимок плюс этот отступ с каждой
# стороны. Нужен здесь, чтобы считать долю площади САМОГО снимка, а не
# рамки вокруг него.
MEDIA_PAD = 0.3
SLIDE_AREA = SLIDE_W * SLIDE_H
# Умолчательный потолок высоты коробок столбцов. Потолок, а не высота:
# столбцы растут до того, что просят сами, и до высоты снимка рядом —
# см. `content`.
COL_H_CAP = 2.80
# ─── СНИМОК РЯДОМ СО СТОЛБЦАМИ: ДВА ПОРОГА ──────────────────────────
# Кадр `columns:` — противопоставление «что получается / что не
# получается». Снимок на нём боковой, то есть делит кадр со столбцами по
# ГОРИЗОНТАЛИ, и оба порога ниже решают один вопрос: ставить ли его
# вообще. Канон один — «картинку лучше не ставить вовсе, чем ставить
# слабую» (CLAUDE.md § «Форма подачи слайда»), и сопоставление важнее
# картинки, поэтому уступает всегда снимок.
#
# COLS_MIN_INNER — внутренняя ширина САМОГО УЗКОГО столбца, ниже которой
# снимок не ставится. Замер этой деки: на полной ширине кадра двум
# столбцам достаётся по 5,59" внутри; 2,60" — это около 26 знаков в
# строке при 15 пт, предел, за которым пункт перечня ломается на четыре
# строки и сопоставление перестаёт читаться с одного взгляда.
COLS_MIN_INNER = 2.60
# MEDIA_MIN_SHARE — доля площади кадра под САМИМ снимком (без рамки
# мотива), ниже которой он не ставится. Замеры боковых снимков этой деки:
# здоровая полоса 7,8-12,4% (s09 8,5% · s20 7,8% · s21 10,7% · s22 9,0% ·
# s28 9,1% · s29 11,4% · s30 11,0%). Вырождение, из-за которого правка и
# затевалась: 0,7% на пробе s12 и 1,25% на s25 — такая марка не читается
# как фотография и ни о чём не свидетельствует. Порог 4,0% взят чуть выше
# половины нижнего края здоровой полосы: это коробка около 2,3x2,0",
# наименьшая, на которой снимок ещё виден с пятого ряда.
MEDIA_MIN_SHARE = 0.040
# Полоса 2-3 фото в ряд (`photos:`) — высота слота и точечные её правки,
# `build_lec11` (:166 `PHOTO_STRIP_H_OVERRIDE`, там `s37` делит кадр с
# `polosy:` и получает 1,1" вместо 1,85").
PHOTO_STRIP_H = 1.85
PHOTO_STRIP_H_OVERRIDE = {}
# Слот снимка раздела на дивайдере — ФИКСИРОВАННЫЙ, не по остатку высоты:
# `build_lec09.DIVIDER_IMG_W/H` (:159). Текст дивайдера короткий, подбирать
# слот по остатку тут нечего.
#
# Слот ОБЩИЙ на все четыре дивайдера, точечных переопределений нет: слабость
# у них одна и та же, и общая константа переживёт следующую правку кадра.
# Прежние 4,60x3,60 @0,95 давали снимок на 11-14% площади кадра и пустую
# нижнюю треть (текст кончался на 5,1-5,7", предел тела 7,32").
#
# Потолок ШИРИНЫ 6,40" взят замером, а не на глаз: при 6,80" текстовая
# колонка s24 сжимается до 4,87", её пять строк доходят до 7,14" и сборка
# отказывает по `[высота]`, а имя s36 встаёт в рамку плотнее 99,8%. При
# 6,40" колонка держит 5,27" и запас до подвала около 0,8".
# ВЫСОТА 5,60" нужна одному кадру — s14 — и только ему: его снимок
# квадратный (4096x4096), и на высоте 5,20" он упирался в неё раньше, чем
# в ширину, выпадая из ряда на 24,0% против 28,5% у s36. На 5,60" ряд
# ровный: 24,8 · 25,6 · 28,1 · 28,5% площади кадра. Трём горизонтальным
# снимкам высота сверх 4,97" безразлична — их режет ширина.
# ПРИВЯЗКА 0,85" — следствие выросшей высоты: блок «снимок + текст» теперь
# кончается на 6,44-6,45", и при 0,95" снизу оставалось 0,77" против 0,95"
# сверху. На 0,85" поля сравнялись: 0,85" сверху, 0,87" снизу.
DIVIDER_IMG_W, DIVIDER_IMG_H = 6.40, 5.60
DIVIDER_IMG_Y = 0.85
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


# ─── РЕЕСТРЫ ОБЪЯВЛЕННЫХ ПОЛЕЙ СНИМКА ───────────────────────────────
# `sid` → как путь кадра обошёлся с объявленным полем: "ставлен" — фигура
# нарисована, "назван" — отказ сказан вслух по месту, числом. Кадра нет в
# реестре вовсе ⇒ поле объявлено, а раскладка его не брала И не отказала —
# ровно тот молчаливый случай, который хуже отказа (договор назван в
# `check_side_caption`). Сторож один на все три реестра и стоит в `build`,
# а не в раскладке: молчит не какая-то одна из них, а всякая, которая про
# поле просто не знает.
#
# РЕЕСТРА ТРИ, А НЕ ОДИН, потому что молчат ТРИ РАЗНЫХ поля на РАЗНЫХ
# путях, и отказ обязан называть, какое именно:
#   MEDIA_SEEN   — `media:`   (`cover` и `qa` не зовут `media_of` вовсе:
#                              объявишь им снимок — потеряешь молча)
#   PHOTOS_SEEN  — `photos:`  (`stage_overview` и `divider` читают только
#                              `media:` — полоса фото у них исчезала без
#                              следа, замер круга #363)
#   MEDIA2_SEEN  — `media_2:` (ниже, у стопки: умеет только `content`)
MEDIA_SEEN = {}
PHOTOS_SEEN = {}

# ─── РЕЕСТР БЛОКОВ ВИДИМОГО ТЕЛА ────────────────────────────────────
# `sid` → множество НОМЕРОВ блоков раздела «## Видимый текст слайда»,
# которые раскладка действительно НАРИСОВАЛА. Тот же договор и то же место
# сторожа (в `build`, не в раскладке), что у трёх реестров снимка выше, и
# заведён он той же ценой: блок тела, объявленный в файле кадра, мог не
# дойти до экрана, и об этом не говорило НИЧЕГО.
#
# ЧТО ЗАМЕРЕНО (круг #363). `stage_overview` читала тело одной строкой —
# `caps = [t for k, t in body_blocks(sl) if k == "cap"]` — и рисовала из
# неё ТОЛЬКО `caps[0]`. Всякий блок вида `para`, `bullet`, `head`, а равно
# второй и третий `cap`, исчезал без фигуры на экране и без строки в
# отчёте. Живой случай: s15 объявляет 170 знаков («Три вопроса поставщику
# ИИ-маршрутизации…») единственным блоком вида `para` — курсивом строка не
# набрана, значит это не `cap`, — и на собранной деке этой фразы нет ни на
# одном из 48 кадров того замера (кадров в деке 52 с 08.12.2026). Независимый замер по всей деке (перехват рисующих
# примитивов ядра в памяти, сверка нарисованного с `body_blocks`): блок
# потерян ровно один из 66, и это он. Предупреждений сборки — ноль.
#
# ОТМЕТКА СТАВИТСЯ ТАМ, ГДЕ ТЕКСТ НАРИСОВАН, а не там, где посчитан. Это
# не придирка: `content` меряет прогоны тела ВЫШЕ столбцов (`tail_runs`,
# ради резерва высоты) и может затем их не нарисовать — «места не
# осталось». Отметка по измерению соврала бы ровно про тот случай, ради
# которого реестр и заведён.
#
# Тег `[тело]` НЕ блокирующий: перечень `report.BLOCKING` живёт в ядре
# `deckkit/report.py`, а ядро этим кругом не правится (решение по курсу).
# Сторож поэтому говорит среди прочих — там же, где три сторожа снимка.
BODY_SEEN = {}
# Блоки, про которые раскладка ОТКАЗАЛА ВСЛУХ И ЧИСЛОМ («формы выше
# оставили 0,09" при нужных 0,65"»). Второй реестр, а не флаг в первом, —
# та же развилка «ставлен / назван», что у снимка: нарисованный блок и
# честно отказанный блок — разные исходы, и сторож деки обязан молчать на
# обоих. Молчит он только про ТРЕТИЙ: ни фигуры, ни отказа.
BODY_NAMED = {}


def _body_add(reg, sl, idx):
    n = len(slidefile.body_blocks(sl))
    cur = reg.setdefault(sl.sid, set())
    cur.update(range(n) if idx is None
               else ({idx} if isinstance(idx, int) else set(idx)))


def body_mark(sl, idx=None):
    """Отметить блок(и) тела как ДОШЕДШИЕ ДО КАДРА. `idx=None` — все."""
    _body_add(BODY_SEEN, sl, idx)


def body_named(sl, idx=None):
    """Отметить блок(и) тела как ОТКАЗАННЫЕ ВСЛУХ, по месту и числом."""
    _body_add(BODY_NAMED, sl, idx)


def media_of(sl):
    """`media:` кадра — тем же `resolve_media`, но С ЗАПИСЬЮ В РЕЕСТР.

    Один вход на все пять раскладок, которые снимок читают; `cover` и `qa`
    его НЕ зовут, и именно поэтому объявленный у них `media:` ловится
    сторожем `build`, а не исчезает.

    Объявленный путь, которого нет на диске, помечается здесь «назван»:
    `media.media_path` об этом уже отчитался числом и именем файла, второй
    отказ о том же кадре был бы шумом, — а пустой реестр соврал бы
    «раскладка поле не брала», хотя она его брала и честно не нашла."""
    img = resolve_media(sl.meta, sl.sid)
    m = str(sl.meta.get("media") or "").strip()
    if m and m not in ("none", "None") and img is None:
        MEDIA_SEEN[sl.sid] = "назван"
    return img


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
    if raw is None:
        return None
    if not isinstance(raw, list) or not raw:
        # Поле объявлено, а значение формы не держит. Прежде это был
        # молчаливый `return None` — тот же дефект, что реестры выше
        # закрывают: автор считает полосу поставленной, на экране нет
        # ничего, в отчёте нет строки.
        report.warn(f"[кадр] {sl.sid}: `photos:` объявлен, но это не "
                    f"непустой список ({type(raw).__name__}) — полоса "
                    f"фото не рисуется")
        PHOTOS_SEEN[sl.sid] = "назван"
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


def body_runs(sl, sizes=None, skip=()):
    """Прогоны всего видимого тела кадра одним списком.

    `skip` — номера блоков, которые раскладка берёт отдельной надписью и
    в общее тело класть не должна (`stage_overview` так берёт первый
    `cap` строкой-определением). НОМЕРА, не виды: иначе «пропустить
    первый `cap`» снимало бы и второй.

    Номера блоков, попавшие в прогоны, остаются в `sl._cache` — их читает
    `body_mark` у места РИСОВАНИЯ, чтобы реестр `BODY_SEEN` отмечал
    нарисованное, а не посчитанное."""
    sizes = sizes or {}
    skip = set(skip)
    runs, first, taken = [], True, []
    for i, (kind, t) in enumerate(slidefile.body_blocks(sl)):
        if i in skip:
            continue
        taken.append(i)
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
    sl._cache["body_runs_idx"] = taken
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
                    ("piktogrammy", "пиктограммы"),
                    ("map_cards", "карта"), ("terms", "термины")):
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
        body_mark(sl)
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
    img = media_of(sl)
    pl = plates.plates_of(sl, PLATES)
    if img:
        ar = media.img_ar(img, sl.sid) or (16 / 9)
        hero_h = bb - HERO_TOP
        hero_w = min(7.4, hero_h * ar)
        x_right = MX + hero_w
        _x_box, hero_bot = media.place_hero(s, sl.sid, sl.meta, img,
                                            x_right, HERO_TOP, bb, hero_w)
        MEDIA_SEEN[sl.sid] = "ставлен"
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
        MEDIA_SEEN[sl.sid] = "назван"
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
        body_mark(sl, sl._cache.get("body_runs_idx", ()))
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
    img = media_of(sl)
    pl = plates.plates_of(sl, PLATES)
    if img:
        ar = media.img_ar(img, sl.sid) or (16 / 9)
        hero_h = bb - HERO_TOP
        hero_w = min(7.8, hero_h * ar)
        x_hero = SLIDE_W - MX - hero_w
        x_box, hero_bot = media.place_hero(s, sl.sid, sl.meta, img,
                                           SLIDE_W - MX, HERO_TOP, bb, hero_w)
        MEDIA_SEEN[sl.sid] = "ставлен"
        col_w = x_hero - COL_GAP - MX
    else:
        report.warn(f"[кадр] {sl.sid}: hero_closing без снимка — §5.9 не "
                    "может быть выполнен")
        MEDIA_SEEN[sl.sid] = "назван"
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
        body_mark(sl, sl._cache.get("body_runs_idx", ()))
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


def _divider_content_height(sl, bb, body_w, top=0.70):
    """Сухой прогон той же арифметики, что в `divider`, БЕЗ рисования —
    только чтобы узнать итоговую высоту блока (заголовок + тело).

    Нужен в двух местах, и в обоих — ради вертикального равновесия
    (§ Visual Mass Balance). БЕЗ снимка: отцентровать блок в кадре, иначе
    дивайдер с коротким телом стоит прилипшим к потолку, а нижние 50-65%
    кадра пустуют. СО снимком: отцентровать по этому блоку сам снимок.

    `top` — та высота, с которой текст реально пойдёт. Параметр не
    косметический: `avail` для тела считается как `bb - y`, и прогон,
    начатый на четверть дюйма выше живого, разрешает телу кегль, который
    живая раскладка не даст, — высота выходит чужая."""
    y = top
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
    img = media_of(sl)
    img_box = None
    if img:
        check_side_caption(sl)
        mw, mh = media.media_box_size(media.img_ar(img, sl.sid),
                                      DIVIDER_IMG_W, DIVIDER_IMG_H)
        body_w = FULL_W - 0.22 - mw - COL_GAP
        # Снимок центруется ПО ТЕКСТОВОЙ КОЛОНКЕ, а не прижимается к её
        # верху. Замер четырёх дивайдеров на слоте 6,40x5,60: два снимка
        # широкие (s06 ar 1,455 · s24 ar 1,500), ширина режет их раньше
        # высоты, и коробка выходит 4,37-4,49" против 5,49" текста —
        # прижатая к верху, она оставляла под собой дыру в 1,1-1,2" ровно
        # там, где у соседнего столбца ещё идёт текст. Центрирование
        # делит этот остаток пополам, и он читается полем, а не провалом.
        # Двум другим кадрам правка почти безразлична (s14 −0,13",
        # s36 +0,01") — их снимки высотой в текст.
        text_top = DIVIDER_IMG_Y + 0.10
        th = _divider_content_height(sl, bb, body_w, text_top) - text_top
        img_box = (body_x + body_w + COL_GAP,
                   text_top + (th - mh) / 2, mw, mh)
    if img_box:
        # Рядом со снимком текст НЕ центрируется вертикально: центрирование
        # заведено для дивайдера БЕЗ иллюстрации (пустые нижние 50-65%
        # кадра — см. `_divider_content_height`), а рядом со снимком оно
        # разводит две колонки по вертикали — верх текстовой пустует, пока
        # фото уже началось (видно на первом же снимке k-06). Тот же пин,
        # что у `build_lec09.divider`: текст от `DIVIDER_IMG_Y` + 0,10",
        # сейчас 0,95". Снимок же с этого пина не начинается — он по нему
        # ЦЕНТРУЕТСЯ (выше), поэтому верх колонок совпадает только тогда,
        # когда снимок ростом с текст.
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
    for bi, (kind, t) in enumerate(slidefile.body_blocks(sl)):
        blocks_left -= 1
        if kind == "head":
            sz = metrics.fit_size(t, body_w, 1.05, hi=30.0, lo=20.0,
                                  floor=16.0, bold=True, ls=1.10,
                                  tag=f"{sl.sid}/дивайдер-имя")
            h = metrics.est_h(t, sz, body_w, 1.10, True)
            prims.text_box(s, body_x, y, body_w, h, t, size=sz, bold=True,
                           color=DEEP, ls=1.10, tag=f"{sl.sid}/дивайдер-имя")
            body_mark(sl, bi)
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
            body_mark(sl, bi)
            content_bottom = y + h
            y = content_bottom + 0.06
        if content_bottom > bb - 0.2:
            report.warn(f"[высота] {sl.sid}/дивайдер: текст дошёл до "
                        f"подвала — {content_bottom:.2f}\" при пределе "
                        f"{bb:.2f}\"")
            body_named(sl, range(bi + 1, len(slidefile.body_blocks(sl))))
            break
    if img_box:
        media.draw_media(s, sl.sid, img, *img_box)
        MEDIA_SEEN[sl.sid] = "ставлен"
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
        body_mark(sl, sl._cache.get("body_runs_idx", ()))
    footer(s, sl)
    return s


def stage_overview(p, sl, root):
    """`stage_overview` — кадр с СУХОЙ ПРОБОЙ перед рисованием.

    Зачем проба. Высота тела резервируется в `low_h` до того, как
    посчитана коробка снимка (иначе тело некуда положить), и резерв этот
    снимок УМЕНЬШАЕТ — замер s15: 12,0% → 8,0% площади листа. Пока тело
    в освобождённое место встаёт, это честная плата содержания за
    иллюстрацию, в точности как отмена полосы фото ради столбцов в
    `content` («сопоставление важнее картинки»). А вот когда тело не
    встаёт и там, кадр платит снимком НИ ЗА ЧТО — и ровно этого проба не
    даёт случиться: она гоняет настоящую раскладку на выбрасываемой деке,
    смотрит, дошло ли тело, и если нет — снимает резерв.

    Приём и его цена названы в ядре: `report.snapshot`/`restore` заведены
    под такую же пробу Лекции 7 (`fit_media`) — её предупреждения и
    счётчики примитивов не предупреждения деки. Реестры тела и снимка
    возвращаются здесь по той же причине."""
    st = report.snapshot()
    saved = (dict(BODY_SEEN), dict(BODY_NAMED), dict(MEDIA_SEEN), sl.tick_y)
    try:
        _s, tail_fits = _stage_overview(prims.new_deck(), sl, root, True)
    finally:
        report.restore(st)
        BODY_SEEN.clear(); BODY_SEEN.update(saved[0])
        BODY_NAMED.clear(); BODY_NAMED.update(saved[1])
        MEDIA_SEEN.clear(); MEDIA_SEEN.update(saved[2])
        sl.tick_y = saved[3]
    # Не влезло с резервом — не влезет и без него (места там только
    # меньше), поэтому второго круга проб не нужно: отказ прозвучит
    # числом, а снимок останется своего полного размера.
    s, _fits = _stage_overview(p, sl, root, tail_fits)
    return s


def _stage_overview(p, sl, root, reserve_tail):
    """`stage_overview` — s07/s15/s29/s30/s37. Заголовок · строка-
    определение · схема (если есть) · иконко-карточки · полоса плашек ·
    ОСТАЛЬНОЕ ТЕЛО · золотая полоса решения стадии. Собственная
    раскладка, порядок строгий (канон `stroenie-i-povestvovanie.md` §3).

    ТЕЛО, КРОМЕ СТРОКИ-ОПРЕДЕЛЕНИЯ, РИСУЕТСЯ — и до круга #363 не
    рисовалось. Раскладка читала тело одной строкой, `caps[0]`, то есть
    брала первый блок вида `cap` и роняла все остальные молча (замер:
    s15, 170 знаков вида `para`, нет ни на одном кадре собранной деки,
    предупреждений ноль). Теперь первый `cap` по-прежнему идёт
    строкой-определением сразу под заголовком — этого требует канон §3, —
    а всё остальное тело идёт ПОСЛЕ плашек и ПЕРЕД золотой полосой
    решения, на ПОЛНУЮ ширину листа. Оба решения с ценой:

    * порядок «формы → плашки → тело → итог» — ровно тот, что у
      `content`, главной раскладки деки; тело там тоже стоит последним
      перед `itog`. Два разных порядка в одной деке зал читает как две
      разные деки;
    * полная ширина, а не колонка рядом со снимком, — дешевле по высоте
      втрое. Замер того же s15: 170 знаков просят 0,97" в колонке 7,59"
      и 0,65" на полных 12,23". Высота на этом кадре — тот самый ресурс,
      которого не хватает.

    Высота тела входит в `low_h` НАРАВНЕ с плашками и решением стадии,
    то есть резервируется ДО того, как считается коробка снимка. Поэтому
    теснота приходит не потерей текста, а уменьшением снимка — и дальше
    по той же дороге, что всегда: доля снимка падает ниже
    `MEDIA_MIN_SHARE`, и `side_single_refusal` отказывает числом."""
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    check_prims(sl, "stage_overview",
               allow=("scheme", "ikonki", "itog", "blocks"))
    bb = body_bot(sl)
    pl = plates.plates_of(sl, PLATES)
    it = itog.itog_of(sl, st=ITOG)
    it_h = itog.itog_h(it, FULL_W, ITOG) if it else 0.0
    pl_h = plates.plates_h(pl, FULL_W, PLATES) if pl else 0.0
    # Строка-определение — ПЕРВЫЙ блок вида `cap`, и номер её блока нужен
    # дальше дважды: чтобы не положить её в общее тело второй раз и чтобы
    # отметить её в реестре `BODY_SEEN` отдельно от тела.
    blocks = slidefile.body_blocks(sl)
    cap_i = next((i for i, (k, _t) in enumerate(blocks) if k == "cap"), None)
    tail = body_runs(sl, {"head": 18.0, "cap": 15.0, "bullet": 15.0,
                          "para": 15.0},
                     skip=() if cap_i is None else (cap_i,))
    tail_idx = tuple(sl._cache.get("body_runs_idx", ())) if tail else ()
    tail_w = FULL_W - 0.08
    tail_h = metrics.runs_h(tail, tail_w, 1.26) if tail else 0.0
    # НИЗ кадра — полоса плашек, остальное тело и золотая полоса решения
    # стадии — остаётся на полную ширину (та же причина, что в `content`:
    # длинные value/note в суженную колонку не укладываются), поэтому его
    # высота считается ПЕРВОЙ и задаёт потолок снимку.
    tail_res = tail_h if (tail and reserve_tail) else 0.0
    low_h = (pl_h + (GAP if pl else 0.0)
             + tail_res + (GAP if tail and reserve_tail else 0.0)
             + it_h + (GAP if it else 0.0))
    col_w, img_box, img_bot = FULL_W, None, 0.0
    img = media_of(sl)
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
            # ПОРОГ ДОЛИ ЗДЕСЬ ТОТ ЖЕ, ЧТО У ОСТАЛЬНЫХ ДВУХ ПУТЕЙ. Высота
            # колонки считается по остатку (`h_avail`), значит вырождение
            # сюда приходит той же дорогой, что в `content`: низ кадра
            # вырос — снимку досталась марка. Отказ тот же и теми же
            # числами (`side_single_refusal`).
            ar = media.img_ar(img, sl.sid)
            w_slot = sl.media_w or MEDIA_W
            cap = MEDIA_H_CAP_OVERRIDE.get(sl.sid, MEDIA_H_CAP)
            col_h = min(cap, h_avail)
            mw, mh = media.media_box_size(ar, w_slot, col_h)
            share = media_share(mw, mh)
            if share < MEDIA_MIN_SHARE:
                side_single_refusal(sl.sid, mw, mh, share, ar, w_slot,
                                    col_h, cap)
                MEDIA_SEEN[sl.sid] = "назван"
            else:
                col_w = FULL_W - mw - COL_GAP
                img_box = (MX + col_w + COL_GAP, TITLE_Y, mw, mh)
                img_bot = TITLE_Y + mh
        else:
            # Честный отказ вместо снимка поверх плашек — тот же договор,
            # что у «места не осталось» в `content`.
            report.warn(f"[кадр] {sl.sid}: фото не рисуется — низ кадра "
                        f"(плашки + решение стадии) оставил {h_avail:.2f}\" "
                        f"вместо нужных 0.6\"+")
            MEDIA_SEEN[sl.sid] = "назван"
    y = heading(s, sl, width=col_w)
    if cap_i is not None:
        cap_t = blocks[cap_i][1]
        ch = metrics.est_h(cap_t, 16.0, col_w, 1.22, italic=True)
        prims.text_box(s, MX, y, col_w, ch, cap_t, size=16.0, italic=True,
                       color=LIGHT, ls=1.22, tag=f"{sl.sid}/определение")
        body_mark(sl, cap_i)
        y += ch + GAP
    sch = scheme.scheme_of(sl, SCHEME)
    if sch:
        scheme.check_scheme(sl.sid, sch, col_w, SCHEME)
        y += scheme.draw_scheme(s, sl.sid, sch, MX, y, col_w, SCHEME) + GAP
    ik = ikonki.ikonki_of(sl)
    if ik:
        ik_h = ikonki.ikonki_h(ik, col_w)
        avail = bb - y - (it_h + GAP if it else 0) - (
            (pl_h + GAP) if pl else 0) - (
            tail_res + GAP if tail and reserve_tail else 0)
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
    tail_drawn = not tail
    if tail:
        # Когда резерв стоит, место под тело есть по построению. Отказ
        # ниже — для двух других случаев: формы выше попросили БОЛЬШЕ,
        # чем им оставлено (тогда они уже сказали это своим тегом), и
        # резерв снят сухой пробой. Без отказа тело уехало бы под
        # золотую полосу решения стадии.
        avail_tail = (bb - y) - (it_h + GAP if it else 0.0)
        if avail_tail + 0.02 < tail_h:
            report.warn(
                f"[тело] {sl.sid}: тело кадра не рисуется — формы выше "
                f"оставили {avail_tail:.2f}\" при нужных {tail_h:.2f}\" "
                f"({sum(len(t) for i, (_k, t) in enumerate(blocks) if i in tail_idx)} "
                f"знаков на полной ширине {tail_w:.2f}\"); освободить надо "
                f"{tail_h - avail_tail:.2f}\"")
            body_named(sl, tail_idx)
        else:
            metrics.fit_runs(tail, tail_w, avail_tail, ls=1.26,
                             tag=f"{sl.sid}/тело", proj_base=BODY_PT)
            floor.check_runs(tail, f"{sl.sid}/тело")
            h_tail = min(avail_tail, metrics.runs_h(tail, tail_w, 1.26))
            prims.text_runs(s, MX + 0.04, y, tail_w, h_tail, tail, ls=1.26,
                            tag=f"{sl.sid}/тело")
            body_mark(sl, tail_idx)
            tail_drawn = True
            y += h_tail + GAP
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
        MEDIA_SEEN[sl.sid] = "ставлен"
    gold_tick(s, sl.sid, MX, sl.tick_y or (TITLE_Y + 0.98))
    footer(s, sl)
    return s, tail_drawn


# ════════════════════════════════════════════════════════════════════
# `map_cards:` — карта лекции карточками
# ════════════════════════════════════════════════════════════════════
# Порт `build_lec11.lecture_map` (:904-972, образец — её s03, страница 3
# `lec-11.pdf`). Форма даёт каждому разделу НАСТОЯЩУЮ карточку: фото
# раздела + нумерованный заголовок + одна строка роли. Чем она лучше того,
# что стояло здесь прежде: ряд иконочных чипов плюс пять строк прозы плюс
# декоративное фото поезда — кадр про пять уровней среды, а немецкие
# железные дороги на нём не доказывали ничего.
#
# ОТЛИЧИЯ ОТ ОБРАЗЦА, и каждое из-за пола кегля 15 пт этой деки. У Л11
# термин набран 14 пт, роль — 12 пт курсивом: на полу 12 пт это законно, у
# нас — два `[пол]` на каждую карточку. Поэтому кегли подняты до 16/15, а
# сетка взята 4×1 вместо 3×2: четырём разделам этой лекции ряд даёт
# карточку 2,90" (у Л11 ряд из шести давал 1,85" — именно поэтому там
# сетка), и на 2,90" номер с термином отрасли в 16 пт держится.
MAP_COLS, MAP_GAP = 4, 0.22
# 2,35" на снимок при ширине карточки 2,90" — отношение сторон коробки
# 1,23 против 1,33-1,50 у самих фотографий: `add_image_cover` режет их по
# бокам, но мягко. Прежние 1,62" (отношение 1,79) резали меньше, зато
# оставляли под карточками 1,2" пустоты — почти шестую часть листа.
MAP_IMG_H = 2.62
MAP_PAD = 0.09
MAP_TERM_HI, MAP_TERM_LO, MAP_ROLE_PT = 16.0, 15.0, 15.0
MAP_KEYS = {"n", "term", "role", "media"}


def map_cards_of(sl):
    """`map_cards: [{n, term, role, media}]` → список или None.

    Перечень ключей закрытый, как у `arhitektura.ARH_KEYS`: ключ, который
    молча выбрасывают, хуже отсутствующего — автор считает кадр
    починенным, а на экране не изменилось ничего."""
    raw = sl.meta.get("map_cards")
    if raw is None:
        return None
    if not isinstance(raw, list) or not raw:
        report.warn(f"[карта] {sl.sid}: `map_cards:` объявлен, но это не "
                    f"непустой список ({type(raw).__name__}) — карточки не "
                    f"рисуются")
        return None
    out = []
    for i, c in enumerate(raw, 1):
        if not isinstance(c, dict):
            report.warn(f"[карта] {sl.sid}/карточка{i}: не словарь — "
                        f"пропущена")
            continue
        extra = [k for k in c if k not in MAP_KEYS]
        if extra:
            report.warn(f"[карта] {sl.sid}/карточка{i}: ключи "
                        f"{', '.join(sorted(extra))} ядро не читает — "
                        f"доступны {', '.join(sorted(MAP_KEYS))}")
        out.append({"n": str(c.get("n") or ""),
                    "term": str(c.get("term") or ""),
                    "role": str(c.get("role") or ""),
                    "media": resolve_media({"media": c.get("media")},
                                           f"{sl.sid}/карточка{i}")})
    if len(out) > MAP_COLS:
        report.warn(f"[карта] {sl.sid}: карточек {len(out)} — в ряд "
                    f"встаёт {MAP_COLS}, остальные уходят во второй ряд и "
                    f"забирают у кадра ещё одну высоту карточки")
    return out or None


def map_card_w(cards, w):
    cols = min(MAP_COLS, max(1, len(cards)))
    return (w - (cols - 1) * MAP_GAP) / cols


def map_role_text(c):
    """Строка роли карточки: номер раздела + сама роль.

    НОМЕР СТОИТ ЗДЕСЬ, А НЕ В ЗАГОЛОВКЕ, и это правка по снимку, а не по
    вкусу. У образца Л11 номер идёт в заголовке («1. Технический
    контроль»), но там карточка шириной 3,9" в сетке 3×2. В ряду из
    четырёх карточка даёт 2,66" внутри, и «2. Полуструктурированная» —
    2,81" при 15 пт: номер оставался ОДИН на первой строке, заголовок
    съезжал на третью, и высота всех четырёх карточек росла под самую
    длинную. Номер в строке роли переноса не ломает и читается там
    ровно так же."""
    n, role = c["n"].strip(), c["role"].strip()
    if n and role:
        return f"раздел {n} · {role}"
    return role or (f"раздел {n}" if n else "")


def map_term_size(cards, w):
    """Кегль заголовков — ОДИН на все карточки, наибольший, при котором
    самое длинное слово ряда ещё держится в своей рамке.

    Один на все, а не по карточке: разного кегля заголовки в ряду читаются
    как разделы разного веса, а они равноправны (та же причина, что у
    `arhitektura.head_size`). Пол 15 пт не пробивается — ниже него кадр
    получает `[ширина]` и разорванное переносом слово, и это честнее, чем
    молча набрать термин отрасли шрифтом, который с пятого ряда не
    читается. Замер: «Полуструктурированная» просит 2,70" при 16 пт и
    2,53" при 15 — а рамка карточки в ряду из четырёх даёт 2,65"."""
    iw = map_card_w(cards, w) - 2 * MAP_PAD - 0.06
    size = MAP_TERM_HI
    while size > MAP_TERM_LO + 1e-9:
        if all(metrics.longest_word_w(c["term"], size, bold=True) <= iw
               for c in cards):
            return size
        size -= 0.5
    return MAP_TERM_LO


def map_cards_h(cards, w):
    """Высота формы. Текстовая часть считается ПО СОДЕРЖИМОМУ, а не
    константой: у Л11 она была фиксированной (1,55"), и на кегле 15 пт
    этой деки роль из двух строк вылезала бы за рамку карточки молча."""
    cw = map_card_w(cards, w)
    iw = cw - 2 * MAP_PAD - 0.06
    tpt = map_term_size(cards, w)
    txt = 0.0
    for c in cards:
        h = metrics.est_h(c["term"], tpt, iw, 1.10, bold=True)
        role = map_role_text(c)
        if role:
            h += 0.05 + metrics.est_h(role, MAP_ROLE_PT, iw, 1.16,
                                      italic=True)
        txt = max(txt, h)
    rows = -(-len(cards) // MAP_COLS)
    card_h = MAP_IMG_H + 0.10 + txt + 2 * MAP_PAD
    return rows * card_h + (rows - 1) * MAP_GAP


def draw_map_cards(s, sid, cards, x, y, w):
    cw = map_card_w(cards, w)
    iw = cw - 2 * MAP_PAD - 0.06
    tpt = map_term_size(cards, w)
    total = map_cards_h(cards, w)
    rows = -(-len(cards) // MAP_COLS)
    card_h = (total - (rows - 1) * MAP_GAP) / rows
    for i, c in enumerate(cards):
        col, row = i % MAP_COLS, i // MAP_COLS
        cx = x + col * (cw + MAP_GAP)
        cy = y + row * (card_h + MAP_GAP)
        prims.ocean_box(s, cx, cy, cw, card_h)
        tag = f"{sid}/карточка{i + 1}"
        if c["media"]:
            prims.add_image_cover(s, c["media"], cx + MAP_PAD, cy + MAP_PAD,
                                  cw - 2 * MAP_PAD, MAP_IMG_H, tag=tag)
        else:
            # Пустая подложка вместо фото — честнее, чем съехавшая вверх
            # карточка: ряд остаётся ровным, а отсутствие снимка видно.
            prims.ocean_box(s, cx + MAP_PAD, cy + MAP_PAD,
                            cw - 2 * MAP_PAD, MAP_IMG_H, fill=WHITE)
        ty = cy + MAP_PAD + MAP_IMG_H + 0.10
        term = c["term"]
        th = metrics.est_h(term, tpt, iw, 1.10, bold=True)
        metrics.check_width(term, tpt, iw, f"{tag}-термин", bold=True)
        prims.text_box(s, cx + MAP_PAD + 0.03, ty, iw, th, term,
                       size=tpt, bold=True, color=DEEP, ls=1.10,
                       tag=f"{tag}-термин")
        role = map_role_text(c)
        if role:
            rh = metrics.est_h(role, MAP_ROLE_PT, iw, 1.16, italic=True)
            prims.text_box(s, cx + MAP_PAD + 0.03, ty + th + 0.05, iw, rh,
                           role, size=MAP_ROLE_PT, italic=True,
                           color=LIGHT, ls=1.16, tag=f"{tag}-роль")
    return total


# ════════════════════════════════════════════════════════════════════
# `terms:` — термино-карточки словаря
# ════════════════════════════════════════════════════════════════════
# Порт `build_lec11.term_cards` (:976-1019, образец — её s04, страница 5
# `lec-11.pdf`). Иконка + жирная шапка + определение в 2-4 строки. Чем она
# лучше того, что стояло здесь прежде: `columns:` двумя вёдрами голых
# буллитов, где девяти терминам из десяти доставалось по 4-7 слов
# («ODD — область штатной эксплуатации»). Это РАСШИФРОВКА, а кадр заявляет
# «без которых дальше не пройти», и дальше лекция пользуется не
# расшифровкой, а определением.
#
# СТРОКИ ОПРЕДЕЛЕНИЯ — ОДНА ВЫСОТА НА ВСЕ КАРТОЧКИ, по той же причине, что
# `arhitektura.box_h`: разной высоты карточки в сетке читаются как части
# разного веса, а здесь они равноправные входы словаря.
#
# ОПРЕДЕЛЕНИЕ ЗДЕСЬ В ОДНУ СТРОКУ, А НЕ В 2-4, КАК У ОБРАЗЦА, и это
# упёрлось в счёт, а не в лень. Замер по s04 (десять аббревиатур, сетка
# 2×5) после снятия с кадра золотой плашки и строки-инструкции:
#
#   шапка + 1 строка определения   форма просит 5,02" — влезает, запас 0,84"
#   шапка + 2 строки               6,50" при 5,86" свободных — НЕДОСТАЁТ 0,64"
#
# Две строки влезли бы только ужатым отступом (0,08" вместо 0,11") — то
# есть текстом в полутора миллиметрах от скругления рамки; это прямо
# запрещено. Поэтому определение здесь — одна работающая фраза на
# 37-45 знаков («Расширение без валидации — антипаттерн №1»), а не
# расшифровка на 4-7 слов, которая стояла тут в `columns:`.
TERM_COLS, TERM_GAP = 2, 0.17
TERM_PAD = 0.11
TERM_ICON = 0.38
TERM_PT, TERM_DEF_PT = 16.0, 15.0
TERM_LS = 1.14
TERM_KEYS = {"icon", "term", "def"}


def terms_of(sl):
    raw = sl.meta.get("terms")
    if raw is None:
        return None
    if not isinstance(raw, list) or not raw:
        report.warn(f"[термины] {sl.sid}: `terms:` объявлен, но это не "
                    f"непустой список ({type(raw).__name__}) — карточки "
                    f"не рисуются")
        return None
    out = []
    for i, it in enumerate(raw, 1):
        if not isinstance(it, dict):
            report.warn(f"[термины] {sl.sid}/термин{i}: не словарь — "
                        f"пропущен")
            continue
        extra = [k for k in it if k not in TERM_KEYS]
        if extra:
            report.warn(f"[термины] {sl.sid}/термин{i}: ключи "
                        f"{', '.join(sorted(extra))} ядро не читает — "
                        f"доступны {', '.join(sorted(TERM_KEYS))}")
        d = str(it.get("def") or "").strip()
        if not d:
            report.warn(f"[термины] {sl.sid}/термин{i}: шапка "
                        f"«{str(it.get('term') or '')[:40]}» без "
                        f"определения — это расшифровка, и для неё есть "
                        f"`columns:`")
        out.append({"icon": str(it.get("icon") or ""),
                    "term": str(it.get("term") or ""), "def": d})
    return out or None


def terms_geom(items, w):
    """(ширина карточки, внутренняя ширина текста, рядов)."""
    cols = min(TERM_COLS, max(1, len(items)))
    cw = (w - (cols - 1) * TERM_GAP) / cols
    tw = max(0.4, cw - TERM_PAD - TERM_ICON - 0.10 - TERM_PAD)
    return cw, tw, -(-len(items) // TERM_COLS)


def term_runs(it):
    """Прогоны одной карточки — ОДИН источник и для меры, и для рисования.

    Мера раньше складывала два `est_h` плюс 0,04" на отбивку абзаца, а
    рисование шло через `runs_h`, который ту же отбивку берёт из самого
    прогона (`space_before`, 3 пт = 0,0417"). Две формулы одного числа
    разошлись на 0,5 пт кегля: замер дал 14,5 пт при поле 15,0 на всех
    десяти карточках, то есть мера говорила «влезает», а подбор ужимал.
    Это ровно тот дефект, от которого предупреждает `arhitektura_h`
    («две формулы одного числа расходятся на первой правке»), и лечится
    он тем же — одним источником."""
    runs = markup.inline_runs(it["term"], TERM_PT, DEEP)
    for r in runs:
        r["bold"] = True
    if it["def"]:
        piece = markup.inline_runs(it["def"], TERM_DEF_PT, DEEP)
        piece[0]["newpara"] = True
        piece[0]["space_before"] = 3
        runs.extend(piece)
    return runs


def terms_h(items, w):
    _cw, tw, rows = terms_geom(items, w)
    inner = max(metrics.runs_h(term_runs(it), tw, TERM_LS) for it in items)
    return rows * (inner + 2 * TERM_PAD) + (rows - 1) * TERM_GAP


def draw_terms(s, sid, items, x, y, w, avail):
    """Рисует сетку. `avail` — высота, которую кадр действительно отдал:
    она же порог, на котором форма ОТКАЗЫВАЕТСЯ ужиматься молча."""
    cw, tw, rows = terms_geom(items, w)
    need = terms_h(items, w)
    if need > avail + 0.02:
        report.warn(f"[термины] {sid}: {len(items)} карточек просят "
                    f"{need:.2f}\" при {avail:.2f}\" свободных — "
                    f"определениям придётся сжаться ниже пола кегля; "
                    f"освободить ≈{need - avail:.2f}\" либо сократить "
                    f"определения")
    total = min(need, avail)
    row_h = (total - (rows - 1) * TERM_GAP) / rows
    for i, it in enumerate(items):
        col, row = i % TERM_COLS, i // TERM_COLS
        cx = x + col * (cw + TERM_GAP)
        cy = y + row * (row_h + TERM_GAP)
        prims.tint_box(s, cx, cy, cw, row_h, tone="light")
        tag = f"{sid}/термин{i + 1}"
        has_icon = ikonki.draw_icon(s, IKON_DIR, it["icon"],
                                    cx + TERM_PAD, cy + TERM_PAD,
                                    TERM_ICON, tag=tag)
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


def columns_doli(cols):
    """Доли ширины по столбцам — ТЕМ ЖЕ счётом, каким делит
    `columns.draw_columns`, когда её зовут со скаляром 0,5 (как её зовёт
    `content` ниже): два столбца пополам, три — по длине содержимого
    (`columns._doli`/`_avto_doli`). Берётся готовая мера ядра, а не вторая
    её копия здесь: разошлись бы — и порог ширины считался бы не по тем
    столбцам, которые нарисованы."""
    try:
        return columns._doli(0.5, len(cols), cols)      # noqa: SLF001
    except Exception:                                   # noqa: BLE001
        n = len(cols)
        return [1.0 / n] * n


def columns_need_h(cols, w):
    """Высота, которую столбцы просят на ширине `w` при ПОЛЕ кегля (15 пт).

    Мера та же, какой считает `columns.draw_columns`: шапка при
    `columns.HEAD_PT`, перечень при `columns.ITEM_FLOOR`, те же `PAD` и
    `TOP_PAD`. Поэтому равенство точное, а не оценочное: столбцы дают
    блокирующее `[высота]` ровно тогда, когда это число больше отданной им
    высоты — `metrics.fit_size` сравнивает `est_h(перечень, floor)` с
    `h - 2*TOP_PAD - шапка - 0,12`, то есть с `h - (need - перечень)`.

    Нужна ДО раскладки: ширину столбцов назначает теперь не кадр целиком,
    а остаток от колонки снимка, и решать, влезут ли они в этот остаток,
    надо прежде, чем снимок займёт место."""
    n = len(cols)
    need = 0.0
    for c, d in zip(cols, columns_doli(cols)):
        iw = max(0.40, (w - columns.GAP * (n - 1)) * d - 2 * columns.PAD)
        h = 2 * columns.TOP_PAD
        if c["head"]:
            h += metrics.est_h(c["head"], columns.HEAD_PT, iw,
                               columns.HEAD_LS) + 0.12
        body = "\n".join("• " + it for it in c["items"])
        if body:
            h += metrics.est_h(body, columns.ITEM_FLOOR, iw, columns.ITEM_LS)
        need = max(need, h)
    return need


def columns_min_w(cols):
    """Наименьшая полная ширина, на которой САМЫЙ УЗКИЙ столбец ещё держит
    `COLS_MIN_INNER` внутри своей коробки."""
    n = len(cols)
    return (max((COLS_MIN_INNER + 2 * columns.PAD) / d
                for d in columns_doli(cols))
            + columns.GAP * (n - 1))


# ─── РЕЕСТР ВТОРОГО СНИМКА ──────────────────────────────────────────
# `sid` → как путь кадра обошёлся с объявленным `media_2:`: "ставлен" —
# коробка нарисована, "назван" — отказ сказан вслух по месту, числом.
# Кадра нет в реестре вовсе ⇒ поле объявлено, а путь его не брал И не
# отказал: замер s29 — `stage_overview` читает только `media:`, и второй
# снимок исчезал без следа, без единой строки в отчёте. Сторож в `build`
# называет такой случай по тому же договору, что `check_side_caption`:
# поле, объявленное автором и молча выброшенное сборкой, хуже отказа.
MEDIA2_SEEN = {}


def media_share(mw, mh):
    """Доля площади кадра под САМИМ снимком коробки `mw x mh` — без рамки
    мотива (`MEDIA_PAD` с каждой стороны).

    Один счёт на ОБА пути, которые сторожат `MEDIA_MIN_SHARE`: снимок
    рядом со столбцами (`plan_side_with_columns`) и стопка из двух
    снимков в боковой колонке (`content`). Вторая копия этого счёта
    разошлась бы с первой, и два пути снова стали бы вести себя
    по-разному — ровно тот дефект, из-за которого порог и заводился."""
    return (max(0.0, mw - MEDIA_PAD) * max(0.0, mh - MEDIA_PAD)) / SLIDE_AREA


def stack_min_col_h(ar, w_slot):
    """Высота БОКОВОЙ КОЛОНКИ, на которой половина стопки впервые берёт
    порог `MEDIA_MIN_SHARE`. Обратный счёт к `media.media_box_size`:
    колонка делится пополам (`half_h = H/2 - COL_GAP/2`), и порог берётся,
    когда внутренняя высота половины доходит до `sqrt(A/ar)`.

    None — порог не берётся НИ НА КАКОЙ высоте: снимок упирается в ШИРИНУ
    слота, и освобождать вертикаль бессмысленно. Отказ обязан отличать
    эти два случая, иначе он советует не то."""
    a_min = MEDIA_MIN_SHARE * SLIDE_AREA
    iw_max = max(0.01, w_slot - MEDIA_PAD)
    if ar:
        ih = (a_min / ar) ** 0.5
        if ih * ar > iw_max:
            return None
    else:
        ih = a_min / iw_max
    return 2 * (ih + MEDIA_PAD) + COL_GAP


def single_min_col_h(ar, w_slot):
    """То же, что `stack_min_col_h`, но для ОДИНОЧНОГО бокового снимка:
    высота колонки, на которой он впервые берёт `MEDIA_MIN_SHARE`. Вся
    разница в счёте — колонка здесь не делится пополам, поэтому и запас
    `COL_GAP` между половинами не нужен.

    Близнец, а не общий счёт с параметром «сколько половин»: два вызова с
    разным делителем читаются хуже, чем две четырёхстрочные функции рядом,
    — а порог и обратный счёт к `media.media_box_size` у них общие и взяты
    из одного места (`MEDIA_MIN_SHARE`, `media_share`).

    None — тот же смысл, что у близнеца: порог не берётся НИ НА КАКОЙ
    высоте, снимок упирается в ШИРИНУ слота, и освобождать вертикаль
    бессмысленно. Отказ обязан отличать эти два случая, иначе он советует
    не то."""
    a_min = MEDIA_MIN_SHARE * SLIDE_AREA
    iw_max = max(0.01, w_slot - MEDIA_PAD)
    if ar:
        ih = (a_min / ar) ** 0.5
        if ih * ar > iw_max:
            return None
    else:
        ih = a_min / iw_max
    return ih + MEDIA_PAD


def side_single_refusal(sid, mw, mh, share, ar, w_slot, col_h, h_cap):
    """Отказ одиночного БОКОВОГО снимка по порогу площади — ОДИН текст на
    оба пути, которые этот снимок считают (`content` и `stage_overview`).

    Называет не «нет места», а СКОЛЬКО ИМЕННО вертикали не хватает: тому,
    кто расставляет фотографии, нужно именно это число — иначе отказ
    читается как «сборка не умеет», а не как «кадр полон». Тот же договор
    и тот же порядок слов, что у `plan_side_with_columns` и у отказа
    стопки."""
    need_h = single_min_col_h(ar, w_slot)
    if need_h is None:
        sovet = (f"вертикаль тут не поможет: снимок упирается в ШИРИНУ "
                 f"слота {w_slot:.2f}\" — нужен слот шире (`media_w:`) "
                 f"либо кадр-свидетельство (`media_hero:`)")
    else:
        sovet = f"снимку нужно {need_h:.2f}\" колонки"
        if need_h > col_h + 0.005:
            sovet += (f", а есть {col_h:.2f}\" — освободить "
                      f"≈{need_h - col_h:.2f}\" вертикали (пункт-два "
                      f"перечня либо плашку)")
        if need_h > h_cap + 0.005:
            sovet += (f"; это выше потолка бокового снимка {h_cap:.2f}\", "
                      f"который поднимают точечно — "
                      f"`MEDIA_H_CAP_OVERRIDE`")
    report.warn(f"[кадр] {sid}: снимок не ставится — формы выше оставили "
                f"колонке {col_h:.2f}\", коробка {mw:.2f}x{mh:.2f}\" это "
                f"{share * 100:.2f}% площади кадра при пороге "
                f"{MEDIA_MIN_SHARE * 100:.1f}%: это марка, а не "
                f"фотография. {sovet}")


def plan_side_with_columns(sl, cols, img, body_w_top, avail_cols, h_cap):
    """Колонка бокового снимка РЯДОМ со столбцами — считается ДО их
    раскладки. Возвращает `(ширина под столбцы, высота столбцов, mw, mh)`
    либо None, если снимок ставить не надо.

    ПОЧЕМУ ЗДЕСЬ, А НЕ ВМЕСТЕ С ОСТАЛЬНЫМИ БОКОВЫМИ СНИМКАМИ НИЖЕ. Боковая
    колонка в `content` считается ПОСЛЕ тяжёлых форм, и для плашек, схемы,
    таймлайна и полос это верно: их содержимое не укладывается в суженную
    колонку, причина названа в docstring `build_lec11.content`. Со
    СТОЛБЦАМИ тот же порядок даёт обратное. Столбцы получают полную ширину
    кадра, съедают всю вертикаль, и снимку достаётся высота в остатке:
    замерено на пробе s12 — коробка 1,03x0,65", 0,7% площади кадра,
    бессмысленная марка. А `photos:` на таком кадре резервируется ПЕРВОЙ, и
    столбцам остаётся 1,15" — четыре блокирующих `[высота]`.

    Столбцы — единственная форма этой деки, которую сужать МОЖНО: перечень
    коротких пунктов тем и живёт, в отличие от разбора с длинными
    `value`/`note`. Поэтому снимок и столбцы делят кадр по ГОРИЗОНТАЛИ —
    тем же приёмом, каким снимок уже делит его с телом
    (`build_lec11.content` :1318-1360), только ширина считается до формы, а
    не после неё.

    ВЫСОТА СТОЛБЦОВ ≥ ВЫСОТЫ СНИМКА — это инвариант, на котором держится
    всё, что рисуется ниже (тело, таблица, полоса фото): снимок кончается
    не ниже столбцов, и наезжать ему не на что.

    Отказ назван вслух тегом `[кадр]` (не блокирующий: кадр физически
    цел, снят лишний элемент). Молчаливый пропуск и молчаливый наезд оба
    хуже отказа."""
    # `avail_cols` — высота, остающаяся СТОЛБЦАМ: остаток кадра минус
    # измеренный резерв тела под ними (см. `content`). Снимок стоит рядом
    # со столбцами, поэтому и он не вправе залезть в этот резерв.
    ar = media.img_ar(img, sl.sid)
    min_w = columns_min_w(cols)
    room_w = body_w_top - min_w - COL_GAP
    if room_w < 1.0:
        report.warn(f"[кадр] {sl.sid}: снимок рядом со столбцами не "
                    f"ставится — столбцам нужно {min_w:.2f}\" из "
                    f"{body_w_top:.2f}\" по порогу ширины, снимку остаётся "
                    f"{max(0.0, room_w):.2f}\"; сопоставление важнее "
                    f"картинки")
        return None
    # СНИМОК УСТУПАЕТ ШИРИНУ, ПОКА СОПОСТАВЛЕНИЕ НЕ ВСТАНЕТ. Отказ сразу,
    # по первой же примерке на полном слоте, был бы отказом не по делу:
    # замер s11 — на слоте 4,30" столбцы просят 4,32" высоты при 3,85"
    # свободных, а на слоте, уступившем дюйм, укладываются и снимок всё
    # ещё держит долю выше порога. Поэтому слот сужается шагом, пока
    # столбцы не уложатся; счёт `need` монотонен по ширине тела, так что
    # первая уложившаяся примерка — самая КРУПНАЯ из возможных.
    h_slot = min(h_cap, avail_cols)
    w_try = min(sl.media_w or MEDIA_W, room_w)
    last = None          # самая УЗКАЯ примерка, ещё взявшая порог площади
    while w_try >= 0.60:
        mw, mh = media.media_box_size(ar, w_try, h_slot)
        share = media_share(mw, mh)
        if share < MEDIA_MIN_SHARE:
            break
        body_w = body_w_top - mw - COL_GAP
        need = columns_need_h(cols, body_w)
        ch = max(1.2, min(avail_cols, max(COL_H_CAP, need, mh)))
        if need <= ch + 0.02:
            return body_w, ch, mw, mh
        last = (mw, mh, share, body_w, need)
        # Шаг от ФАКТИЧЕСКОЙ коробки, а не от слота: вертикальный снимок
        # берёт от слота меньше его ширины, и шаг от слота топтался бы на
        # той же коробке.
        w_try = mw - 0.10
    # Отказ. Он называет НЕ только «нет места», а сколько именно вертикали
    # не хватило на наименьшей ещё осмысленной коробке — тому, кто
    # расставляет фотографии, нужно именно это число, иначе отказ читается
    # как «сборка не умеет», а не как «кадр полон».
    if last:
        mw, mh, share, body_w, need = last
        report.warn(
            f"[кадр] {sl.sid}: снимок рядом со столбцами не ставится — "
            f"наименьшая осмысленная коробка {mw:.2f}x{mh:.2f}\" "
            f"({share * 100:.1f}% площади кадра при пороге "
            f"{MEDIA_MIN_SHARE * 100:.1f}%) оставляет столбцам "
            f"{body_w:.2f}\" ширины, на ней они просят {need:.2f}\" "
            f"высоты при {avail_cols:.2f}\" свободных: освободить "
            f"≈{need - avail_cols:.2f}\" — пункт-два перечня либо плашку; "
            f"пока же сопоставление важнее картинки")
    else:
        report.warn(
            f"[кадр] {sl.sid}: снимок рядом со столбцами не ставится — "
            f"слот {min(sl.media_w or MEDIA_W, room_w):.2f}x{h_slot:.2f}\" "
            f"даёт коробку ниже порога {MEDIA_MIN_SHARE * 100:.1f}% "
            f"площади кадра сразу: это марка, а не фотография")
    return None


def content(p, sl, root):
    """Содержательный кадр: заголовок · плашки · число · схема · таймлайн
    · полосы · пиктограммы · иконки · столбцы/таблица · строчные блоки ·
    тело · БОКОВОЙ СНИМОК · полоса фото · itog · подвал.

    СНИМОК. `media_hero: true` — крупный кадр-свидетельство (сам снимок и
    есть утверждение кадра, §5.9). Без него `media:` — боковая колонка
    справа, `media_2:` — второй снимок стопкой под первым (ТОЛЬКО если
    обе половины берут порог площади `MEDIA_MIN_SHARE`; иначе отказ
    числом, и первый снимок по обычному правилу одиночного), `photos:` —
    полоса 2-3 фото в ряд под телом. Боковая колонка считается ПОСЛЕ
    тяжёлых форм: формы остаются на ПОЛНУЮ ширину кадра, сужается только
    тело — причина названа в docstring `build_lec11.content` прямо
    («разборы с длинными value/note не укладываются в суженную боковым
    снимком колонку»), приём оттуда же (:1318-1360, :1459-1461).

    ОДНО ИСКЛЮЧЕНИЕ — `columns:`. Столбцы сужать можно, и для них колонка
    снимка считается ДО раскладки: иначе столбцы берут полную ширину,
    съедают вертикаль, и снимку остаётся марка в 0,7% площади кадра
    (замер s12), а `photos:` на таком кадре отбирает у столбцов высоту до
    блокирующего `[высота]`. Разбор — `plan_side_with_columns`."""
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

    img = media_of(sl)
    hero = img is not None and bool(sl.meta.get("media_hero"))
    col_bot, body_w_top = bb2, FULL_W
    if hero:
        MEDIA_SEEN[sl.sid] = "ставлен"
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

    # ЗДЕСЬ СТОЯЛА БЫ `arhitektura:` — форма ядра «устройство с разбором
    # ВНУТРИ боксов» (`deckkit/arhitektura.py`), и место у неё именно это:
    # сразу после схемы, до таймлайна (порядок `build_lec11.content`
    # :1190-1193). Вызова нет НАРОЧНО, и вот замер, чтобы следующий круг
    # не пробовал заново.
    #
    # Форма дорога по высоте: на образце Л09 (её s22a) занимает около 45%
    # кадра. Пробовали на двух самых лёгких телах этой деки, в самом
    # сжатом виде, какой форма допускает (разбор по две КОРОТКИХ строки в
    # боксе):
    #
    #   s25 (Waymo, 3 бокса): форма 3,28" (боксы 2,06 + выноска 1,22)
    #       против 0,89", которые занимал заменяемый ряд `scheme:`.
    #       Плашки 1,62 + ряд классики 0,89 + форма 3,28 + тело 1,40
    #       кончаются на 8,84" при пределе тела 7,03" — НЕДОСТАЁТ 1,81".
    #       Без выноски, то есть без честной границы, ради которой форму
    #       и берут, телу всё равно коротит 0,60".
    #   s10 (AMR, 4 бокса): форма 2,67" даже БЕЗ выноски против 1,47" у
    #       заменяемого ряда — дороже на 1,21". Сборка не падает, но телу
    #       остаётся 0,79" из нужных 1,72", и оно уезжает на 10,5 пт при
    #       поле 15,0: кадр становится ХУЖЕ, чем был.
    #
    # Причина не в цене правки сборщика, а в геометрии: на четырёх боксах
    # внутренняя ширина падает до 2,40", и на полу кегля 15 пт и шапка, и
    # каждая строка разбора идут в две строки. Освободить нужное может
    # только снятие полосы плашек или тела — это содержание кадра, а не
    # раскладка, и решение владельца, не сборки.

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

    mc = map_cards_of(sl) if is_content else None
    if mc:
        mc_h = map_cards_h(mc, body_w_top)
        avail_mc = col_bot - y
        if mc_h > avail_mc + 0.02:
            report.warn(f"[карта] {sl.sid}: карточки просят {mc_h:.2f}\" "
                        f"при {avail_mc:.2f}\" свободных")
        draw_map_cards(s, sl.sid, mc, MX, y, body_w_top)
        y += mc_h + GAP

    tc = terms_of(sl) if is_content else None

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
            body_mark(sl, sl._cache.get("body_runs_idx", ()))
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

    # ── СТОЛБЦЫ И ТО, ЧЕМ ОНИ ДЕЛЯТ КАДР ────────────────────────────
    # Боковой снимок и полоса фото считаются для столбцов ЗДЕСЬ, до их
    # раскладки, а не после неё — разбор причины в docstring
    # `plan_side_with_columns`. Ниже три шага: отмена полосы фото, если
    # она не оставила столбцам высоты · колонка снимка, если она
    # помещается рядом · раскладка столбцов на оставшейся ширине.
    draw_img, draw_img2, img_placed = None, None, False
    # Прогоны тела считаются ОДИН раз и здесь, выше столбцов: столбцам
    # нельзя отдать высоту, которая нужна телу под ними, а узнать это
    # можно только измерив тело заранее. Ниже этот же список и рисуется —
    # второй вызов `body_runs` удвоил бы предупреждения разметки.
    tail_runs = (body_runs(sl, {"head": 18.0, "cap": 15.0, "bullet": 15.0,
                                "para": 15.0}) if not body_drawn else None)
    # Номера блоков СНИМАЮТСЯ ЗДЕСЬ, у вызова, а не читаются из кэша у
    # места рисования: между вызовом и рисованием лежит вся раскладка
    # столбцов, и второй вызов `body_runs`, появившись там однажды,
    # перебил бы номера молча.
    tail_idx = tuple(sl._cache.get("body_runs_idx", ())) if tail_runs else ()
    # Резерв тела: его измеренная высота на ПОЛНОЙ ширине (тело рисуется
    # под снимком, а не рядом с ним, поэтому ширина у него полная), но не
    # меньше 0,36" — ниже 0,35" сторож тела даёт блокирующее `[высота]`.
    body_reserve = (GAP + max(0.36, metrics.runs_h(tail_runs,
                                                   body_w_top - 0.08, 1.26))
                    if tail_runs else 0.0)
    h_cap = MEDIA_H_CAP_OVERRIDE.get(sl.sid, MEDIA_H_CAP)
    img2 = None
    if not hero and img and sl.meta.get("media_2"):
        img2 = resolve_media({"media": sl.meta.get("media_2")}, sl.sid)
        if img2 is None:
            # `media.media_path` уже сказал «файла нет» — второй раз о том
            # же кадре не отчитываемся, но в реестр пишем: отказ НАЗВАН.
            MEDIA2_SEEN[sl.sid] = "назван"
    if not hero and img:
        check_side_caption(sl)

    if cols:
        # `photos:` вместе с `columns:`. Полоса резервируется первой (как
        # `itog`, до всякой формы), и столбцам остаётся остаток. Когда
        # остатка не хватает им даже на полу кегля, отменяется ПОЛОСА, а
        # не столбцы: сопоставление — содержание кадра, полоса — его
        # иллюстрация. Высота полосы возвращается столбцам тем же счётом,
        # каким считался `bb2` выше.
        need_full = columns_need_h(cols, body_w_top)
        if (photos and not hero
                and need_full + body_reserve > (col_bot - y) + 0.02):
            report.warn(f"[кадр] {sl.sid}: полоса фото снята — столбцы с "
                        f"телом просят {need_full + body_reserve:.2f}\" "
                        f"высоты, а полоса оставила им {col_bot - y:.2f}\"; "
                        f"сопоставление важнее картинки")
            PHOTOS_SEEN[sl.sid] = "назван"
            photos, strip_h = None, 0.0
            # Тот же счёт, каким считался `bb2` выше, но без полосы.
            col_bot = (bb - it_h) - (GAP if it else 0.0)

        side_cols = None
        if not hero and img:
            if img2:
                report.warn(f"[кадр] {sl.sid}: `media_2` рядом со "
                            f"столбцами не ставится — две коробки стопкой "
                            f"в одной боковой колонке кадра-"
                            f"противопоставления уходят в миниатюру; "
                            f"рисуется только первый снимок")
                MEDIA2_SEEN[sl.sid] = "назван"
                img2 = None
            side_cols = plan_side_with_columns(
                sl, cols, img, body_w_top, col_bot - y - body_reserve,
                h_cap)
        if side_cols:
            body_w_cols, ch, mw, mh = side_cols
            draw_img = (MX + body_w_cols + COL_GAP, y, mw, mh)
            img_placed = True
        else:
            # Отказ ОКОНЧАТЕЛЕН. Иначе поздний блок боковой колонны ниже
            # дорисует тот самый вырожденный снимок под столбцами, из-за
            # которого правка и затевалась: проба s11/s12 — 0,61% и 0,67%
            # площади кадра, поставленные молча ПОСЛЕ честного отказа.
            img_placed = bool(img) and not hero
            if img_placed:
                MEDIA_SEEN[sl.sid] = "назван"
            body_w_cols = body_w_top
            # Потолок растёт до того, что столбцы просят сами: на полной
            # ширине кадра этой деки `need` ни разу не выходит за 2,80"
            # (сборка 47 кадров — 0 блокирующих до и после правки; кадров
            # в деке 52 с 08.12.2026), так
            # что для кадров без снимка высота не двинулась. Но молчаливое
            # обрезание потолком — ровно тот отказ мерить, из-за которого
            # правка и затевалась.
            ch = max(1.2, min(col_bot - y, max(COL_H_CAP, need_full)))
        columns.draw_columns(s, sl.sid, cols, MX, y, body_w_cols, ch,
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

    if tc:
        # Сетка словаря берёт ВСЮ оставшуюся высоту кадра (минус резерв
        # тела): определение в 2-4 строки — это и есть содержание такого
        # кадра, ужимать его в треть листа незачем. Поэтому форма стоит
        # последней из тел, после плашек и перед телом.
        avail_tc = col_bot - y - body_reserve
        y += draw_terms(s, sl.sid, tc, MX, y, body_w_top, avail_tc) + GAP

    # ── БОКОВАЯ КОЛОННА СО СНИМКОМ (не-hero) ────────────────────────
    # Считается здесь, а не наверху кадра: тяжёлые формы выше рисуются на
    # `body_w_top` (полная ширина), снимок же сужает только ТЕЛО — приём
    # `build_lec11.content` (:1318-1360), и причина названа в его
    # docstring. Порядок ветвей оттуда же: пара снимков стопкой · один
    # снимок · честный отказ, когда формы выше места не оставили.
    # `h_cap`, `img2`, `check_side_caption` и сами `draw_img*` подняты
    # выше, к блоку столбцов: кадру со `columns:` колонка снимка нужна ДО
    # раскладки формы, а не после. `img_placed` — снимок уже поставлен там,
    # и второй раз его считать нечем и незачем.
    body_w = body_w_top
    stack = None
    if not hero and img and not img_placed and img2:
        # Два снимка стопкой друг над другом в ОДНОЙ боковой колонке
        # (`build_lec11.content:1326-1334`): высота колонки делится
        # пополам, ширина колонки — по более широкой из двух коробок,
        # чтобы тело сужалось один раз на обе.
        #
        # ПОРОГ ПЛОЩАДИ ЗДЕСЬ ТОТ ЖЕ, ЧТО У СНИМКА РЯДОМ СО СТОЛБЦАМИ —
        # `MEDIA_MIN_SHARE`, тем же `media_share`. Второго числа «для
        # стопки» нет сознательно, и замер говорит почему: стопка
        # вырождается НЕ слабее одиночного снимка, а сильнее — s08 дал две
        # коробки по 0,47x0,32" (0,15% кадра каждая), s16 — 0,59x0,33" и
        # 0,33x0,33" (0,19% и 0,11%), и обе пары рисовались молча, при
        # здоровой полосе боковых снимков этой деки 7,8-12,4%. Снимок,
        # который не видно с пятого ряда, не становится видимым от того,
        # что у него есть сосед сверху, — так что послабление стопке было
        # бы послаблением ровно там, где вырождение глубже всего.
        #
        # ЦЕНА ПОРОГА НАЗВАНА ЧЕСТНО: на умолчательном потолке бокового
        # снимка 3,40" стопка не берёт его никогда — двум половинам нужно
        # ≈4,2" колонки (`stack_min_col_h`, замер s08: 4,20"). Значит
        # стопка живёт только на кадре, которому потолок поднят точечно
        # через `MEDIA_H_CAP_OVERRIDE`, и отказ говорит это числом вместо
        # того, чтобы ставить две марки.
        mw_slot = sl.media_w or MEDIA_W
        col_h = min(h_cap, max(0.0, col_bot - y))
        half_h = col_h / 2 - COL_GAP / 2
        ar1, ar2 = media.img_ar(img, sl.sid), media.img_ar(img2, sl.sid)
        fit = None
        if col_h >= 1.2 and half_h > MEDIA_PAD + 0.05:
            # Коробки считаются ТОЛЬКО когда половине досталось больше
            # рамки мотива: на отрицательной внутренней высоте
            # `media_box_size` возвращает коробку по ширине, и отказ
            # напечатал бы крупное число там, где места нет вовсе.
            mw1, mh1 = media.media_box_size(ar1, mw_slot, half_h)
            mw2, mh2 = media.media_box_size(ar2, mw_slot, half_h)
            fit = (mw1, mh1, media_share(mw1, mh1),
                   mw2, mh2, media_share(mw2, mh2))
        if fit and min(fit[2], fit[5]) >= MEDIA_MIN_SHARE:
            mw1, mh1, _sh1, mw2, mh2, _sh2 = fit
            mw_col = max(mw1, mw2)
            body_w = body_w_top - mw_col - COL_GAP
            stack = ((MX + body_w + COL_GAP, y, mw1, mh1),
                     (MX + body_w + COL_GAP, y + mh1 + COL_GAP, mw2, mh2))
        else:
            # Отказ. Он называет, ЧТО получилось и ЧТО освободить, —
            # тому, кто расставляет фотографии, нужны именно эти числа,
            # иначе отказ читается как «сборка не умеет».
            if fit:
                mw1, mh1, sh1, mw2, mh2, sh2 = fit
                chem = (f"стопка делит боковую колонку пополам и даёт "
                        f"коробки {mw1:.2f}x{mh1:.2f}\" и "
                        f"{mw2:.2f}x{mh2:.2f}\" ({sh1 * 100:.2f}% и "
                        f"{sh2 * 100:.2f}% площади кадра при пороге "
                        f"{MEDIA_MIN_SHARE * 100:.1f}%) — это марки, а не "
                        f"фотографии")
            else:
                chem = (f"формы выше оставили боковой колонке "
                        f"{col_h:.2f}\", на половину стопки это "
                        f"{max(0.0, half_h):.2f}\" при рамке мотива "
                        f"{MEDIA_PAD:.2f}\" — коробку не из чего делать")
            need = [stack_min_col_h(a, mw_slot) for a in (ar1, ar2)]
            if None in need:
                sovet = (f"вертикаль тут не поможет: снимок упирается в "
                         f"ШИРИНУ слота {mw_slot:.2f}\" — нужен слот шире "
                         f"(`media_w:`) либо кадр-свидетельство "
                         f"(`media_hero:`)")
            else:
                need_h = max(need)
                sovet = f"обеим половинам нужно {need_h:.2f}\" колонки"
                if need_h > col_h + 0.005:
                    sovet += (f", а есть {col_h:.2f}\" — освободить "
                              f"≈{need_h - col_h:.2f}\" вертикали "
                              f"(пункт-два перечня либо плашку)")
                if need_h > h_cap + 0.005:
                    sovet += (f"; это выше потолка бокового снимка "
                              f"{h_cap:.2f}\", который поднимают точечно "
                              f"— `MEDIA_H_CAP_OVERRIDE`")
            report.warn(f"[кадр] {sl.sid}: `media_2` не ставится — {chem}. "
                        f"{sovet}. Пока же рисуется только первый снимок "
                        f"— тем же правилом, что без `media_2`")
            MEDIA2_SEEN[sl.sid] = "назван"
            img2 = None
    if stack:
        draw_img, draw_img2 = stack
    elif not hero and img and not img_placed and (col_bot - y) >= 0.6:
        # ПОРОГ ПЛОЩАДИ И ЗДЕСЬ — третий и последний путь бокового
        # снимка. Прежде он был единственным, который коробку считал, а
        # долю НЕ проверял: рисовал молча что получилось. Замер круга
        # #363 по собранной деке — шесть кадров с иллюстрацией размером с
        # иконку, все шестеро пришли этой ветвью и все шестеро упираются в
        # ВЫСОТУ: колонка здесь считается ПОСЛЕ тяжёлых форм и получает
        # остаток (s38 — плашки съели 4,28" из 5,98" тела, снимку
        # осталось 1,19" и 1,2% площади кадра). Порог один на три пути
        # нарочно: снимок, которого не видно с пятого ряда, не становится
        # видимым от того, какой ветвью его поставили.
        ar = media.img_ar(img, sl.sid)
        w_slot = sl.media_w or MEDIA_W
        col_h = min(h_cap, col_bot - y)
        mw, mh = media.media_box_size(ar, w_slot, col_h)
        share = media_share(mw, mh)
        if share < MEDIA_MIN_SHARE:
            side_single_refusal(sl.sid, mw, mh, share, ar, w_slot, col_h,
                                h_cap)
            MEDIA_SEEN[sl.sid] = "назван"
        else:
            body_w = body_w_top - mw - COL_GAP
            draw_img = (MX + body_w + COL_GAP, y, mw, mh)
    elif not hero and img and not img_placed:
        # Места под снимок не осталось — он НЕ рисуется вовсе, тем же
        # договором, что «файла нет». Визуальный осмотр Л11 поймал на s32
        # обратное поведение: путь считал коробку по ШИРИНЕ, игнорируя
        # ушедшую в минус высоту, и кадр печатал фото ПОВЕРХ подвала.
        report.warn(f"[кадр] {sl.sid}: фото не рисуется — формы выше "
                    f"оставили {col_bot - y:.2f}\" вместо нужных 0.6\"+")
        MEDIA_SEEN[sl.sid] = "назван"

    if not body_drawn:
        runs = tail_runs
        if runs:
            avail = col_bot - y
            if avail > 0.35:
                metrics.fit_runs(runs, body_w - 0.08, avail, ls=1.26,
                                 tag=f"{sl.sid}/тело", proj_base=BODY_PT)
                floor.check_runs(runs, f"{sl.sid}/тело")
                h_text = min(avail, metrics.runs_h(runs, body_w - 0.08, 1.26))
                prims.text_runs(s, MX + 0.04, y, body_w - 0.08, h_text,
                                runs, ls=1.26, tag=f"{sl.sid}/тело")
                body_mark(sl, tail_idx)
                y += h_text + GAP
            else:
                report.warn(f"[высота] {sl.sid}/тело: места не осталось "
                            f"({avail:.2f}\")")
                body_named(sl, tail_idx)

    if draw_img:
        media.draw_media(s, sl.sid, img, *draw_img)
        MEDIA_SEEN[sl.sid] = "ставлен"
    if draw_img2:
        media.draw_media(s, sl.sid, img2, *draw_img2)
        MEDIA2_SEEN[sl.sid] = "ставлен"
    if photos:
        media.photo_strip(s, sl.sid, photos, MX, photo_strip_y, FULL_W,
                          strip_h, tag=f"{sl.sid}/фото-полоса")
        PHOTOS_SEEN[sl.sid] = "ставлен"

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
# доля иллюстрации кадра — замечание `[снимок]`
# ════════════════════════════════════════════════════════════════════
# PHOTO_MIN_SHARE — доля площади кадра под ИЛЛЮСТРАЦИЯМИ (все снимки
# страницы, кроме иконок), ниже которой кадр получает непробивающее
# замечание. Это НЕ второй `MEDIA_MIN_SHARE`: тот решает, ставить ли один
# боковой снимок, и живёт внутри раскладки; этот смотрит на СОБРАННУЮ
# страницу целиком и ловит то, что раскладке по отдельности показалось
# допустимым.
#
# ОТКУДА 7,0%. Замер долей крупнейшей иллюстрации по собранным декам
# курса: медиана 8,4% (Л13) · 10,2% (Л11) · 11,5% (Л09) · 33,4% (Л12).
# Порог проверен НА ОПРОВЕРЖИМОСТЬ, а не подобран: на Л12 — единственной
# деке курса, где ни одно фото не ниже 18%, то есть где покрытие принято
# без оговорок, — 7,0% даёт РОВНО НОЛЬ срабатываний, а на Л13 говорит про
# 15-16 кадров из 35 с иллюстрацией. Сторож, который молчит там, где
# работа принята, и говорит там, где она сломана, меряет то, что нужно.
PHOTO_MIN_SHARE = 0.070


def _icon_blobs():
    """Отпечатки файлов иконок. Иконка — не иллюстрация: она ярлык
    смысла, её площадь к доказательности кадра не относится, и считать её
    фотографией значило бы объявить здоровым кадр, где «снимок» — это
    пять значков по 0,4 дюйма.

    Отличаются именно отпечатком содержимого, а не размером фигуры: порог
    по размеру соврал бы в обе стороны — крупная иконка прошла бы за
    фотографию, а вырожденный снимок (ровно то, что ищем) за иконку."""
    out = set()
    for p in sorted(IKON_DIR.rglob("*")):
        if p.is_file():
            out.add(hashlib.sha1(p.read_bytes()).hexdigest())
    return out


def _photo_rects(sl, icons):
    """Рамки НЕ-иконочных снимков страницы в дюймах, обрезанные гранью
    листа. Порт счёта `media._pic_rects` — он приватный и иконок не
    отделяет."""
    out = []
    for shp in sl.shapes:
        if shp.shape_type != MSO_SHAPE_TYPE.PICTURE:
            continue
        if None in (shp.left, shp.top, shp.width, shp.height):
            continue
        try:
            if hashlib.sha1(shp.image.blob).hexdigest() in icons:
                continue
        except Exception:                       # noqa: BLE001
            pass
        x0, y0 = max(0.0, Emu(shp.left).inches), max(0.0, Emu(shp.top).inches)
        x1 = min(SLIDE_W, Emu(shp.left + shp.width).inches)
        y1 = min(SLIDE_H, Emu(shp.top + shp.height).inches)
        if x1 > x0 and y1 > y0:
            out.append((x0, y0, x1, y1))
    return out


def check_photo_share(p, sids):
    """`[снимок]`: иллюстрация кадра мельче `PHOTO_MIN_SHARE`.

    Смотрит СОБРАННУЮ деку, а не фронтматтер и не самоотчёт раскладки —
    тот же договор, что у `media.check_hero_order`: раскладка доложила,
    что снимок поставлен, и была права; вопрос в том, ЧТО вышло на лист.

    СЧЁТ ПО ОБЪЕДИНЕНИЮ ВСЕХ снимков страницы, а не по крупнейшему из них,
    и это уточнение не косметическое. Полоса `photos:` ставит 2-3 кадра
    МЕЛКИМИ по устройству формы, у каждого своя подпись-вывод, и
    доказывают они вместе: по сумме s05 даёт 10,3%, s17 — 6,4%, s26 —
    7,5%, по крупнейшему же все трое — 3,6-3,7%, то есть здоровая полоса
    ложно шла бы в брак. Объединение, а не сумма площадей, — чтобы нахлёст
    не считался дважды (та же причина, что в `media.union_area`).

    Кадр БЕЗ иллюстрации вовсе не трогается: «иллюстрации тут нет» — это
    другой разговор (плотность кадров по разделам, канон CLAUDE.md), и
    вести его числом про долю площади нельзя.

    Тег `[снимок]` НЕ блокирующий: кадр физически цел, и выбор между
    «срезать текст» и «снять фотографию» — решение владельца, не
    сборки."""
    icons = _icon_blobs()
    for sid, sl in zip(sids, p.slides):
        rects = _photo_rects(sl, icons)
        if not rects:
            continue
        share = media.union_area(rects) / (SLIDE_W * SLIDE_H)
        if share >= PHOTO_MIN_SHARE:
            continue
        report.warn(
            f"[снимок] {sid}: иллюстрация занимает {share * 100:.1f}% "
            f"площади кадра при пороге {PHOTO_MIN_SHARE * 100:.1f}% "
            f"({len(rects)} снимк(ов) на кадре) — с пятого ряда такая "
            f"иллюстрация не свидетельствует. Освободить ей вертикаль "
            f"(пункт перечня, плашку) либо снять её вовсе: картинку лучше "
            f"не ставить, чем ставить слабую")


# ════════════════════════════════════════════════════════════════════
# сборка
# ════════════════════════════════════════════════════════════════════

BUILDERS = {"cover": cover, "hero_cover": hero_cover,
           "section_divider": divider, "qa": qa,
           "hero_closing": hero_closing, "stage_overview": stage_overview}


def build(slides_dir, out, *, root=None, only=None):
    root = root or slides_dir
    p = prims.new_deck()
    MEDIA_SEEN.clear()
    MEDIA2_SEEN.clear()
    PHOTOS_SEEN.clear()
    BODY_SEEN.clear()
    BODY_NAMED.clear()
    n, sids = 0, []
    for f in slidefile.slide_files(slides_dir, only):
        sl = slidefile.read_slide(f)
        if sl is None:
            continue
        # `media_w:` — ШИРИНА СЛОТА бокового снимка этого кадра, вместо
        # умолчательной `MEDIA_W`. Прежде здесь стояло безусловное
        # `sl.media_w = None`, то есть поле кадра не читалось НИКОГДА, —
        # при том что все три отказа бокового снимка советуют «нужен слот
        # шире (`media_w:`)». Совет, отсылающий к рычагу, которого нет, —
        # хуже отсутствия совета: по нему правят фронтматтер и не
        # понимают, почему на экране не изменилось ничего. Из двух выходов
        # (убрать совет либо завести рычаг) взят второй: разводка слота
        # уже протянута через все пути (`sl.media_w or MEDIA_W`), не
        # хватало ровно этого чтения. Ни один кадр деки поля не
        # объявляет, так что раскладка сегодня не двинулась — рычаг
        # заведён для следующей правки, а не применён задним числом.
        try:
            raw_w = sl.meta.get("media_w")
            sl.media_w = float(raw_w) if raw_w not in (None, "") else None
        except (TypeError, ValueError):
            report.warn(f"[кадр] {sl.sid}: `media_w: {sl.meta.get('media_w')!r}`"
                        f" — не число, слот снимка остаётся умолчательным "
                        f"{MEDIA_W:.2f}\"")
            sl.media_w = None
        kind = str(sl.meta.get("type") or "assertion_visual").strip()
        s = BUILDERS.get(kind, content)(p, sl, root)
        sids.append(sl.sid)
        markup.notes_with_links(s, sl.notes)
        if sl.sid not in report.GOLD_SEEN:
            report.warn(f"[золото] {sl.sid}: золотого акцента на кадре нет")
        # Второй снимок объявлен, а в реестре кадра нет: раскладка его не
        # брала и не отказала. Сторож стоит ЗДЕСЬ, а не в одной раскладке,
        # потому что молчит не `content`, а всякий путь, который про
        # `media_2:` просто не знает — замер s29 (`stage_overview` читает
        # только `media:`): поле объявлено, фигуры нет, отчёт пуст.
        # Те же два сторожа по тому же образцу, на `media:` и `photos:`.
        # Четыре молчавших случая, которые они закрывают (замер круга
        # #363): `cover` и `qa` не зовут `media_of` вовсе, а
        # `stage_overview` и `divider` не читают `photos:` — объявленное
        # поле исчезало без фигуры на экране и без строки в отчёте.
        m = str(sl.meta.get("media") or "").strip()
        if m and m not in ("none", "None") and sl.sid not in MEDIA_SEEN:
            report.warn(f"[кадр] {sl.sid}: `media` объявлен, а раскладка "
                        f"`{kind}` его не берёт — снимок не нарисован и не "
                        f"отказан по месту. Боковой снимок умеют "
                        f"`assertion_visual`/`comparison`/`case_study`/"
                        f"`keystone`, снимок раздела — `section_divider`, "
                        f"hero — `hero_cover`/`hero_closing`; здесь поле "
                        f"либо лишнее, либо кадру нужна другая раскладка")
        if sl.meta.get("photos") and sl.sid not in PHOTOS_SEEN:
            report.warn(f"[кадр] {sl.sid}: `photos` объявлен, а раскладка "
                        f"`{kind}` его не берёт — полоса фото не "
                        f"нарисована и не отказана по месту. Полосу 2-3 "
                        f"фото в ряд умеет только `content` (то есть "
                        f"`assertion_visual`/`comparison`/`case_study`/"
                        f"`keystone`), и `stage_overview` с "
                        f"`section_divider` в их число НЕ входят")
        # Блок видимого тела объявлен в файле кадра, а на экран не попал.
        # Сторож стоит ЗДЕСЬ, а не в раскладке, по той же причине, что и
        # три сторожа снимка рядом: молчит не какая-то одна раскладка, а
        # всякая, которая про этот вид блока просто не знает. Разбор
        # замера — у реестра `BODY_SEEN`.
        said = BODY_SEEN.get(sl.sid, set()) | BODY_NAMED.get(sl.sid, set())
        lost = [(i, k, t) for i, (k, t)
                in enumerate(slidefile.body_blocks(sl)) if i not in said]
        if lost:
            what = "; ".join(
                f"блок {i} вида `{k}`, {len(t)} знаков: «{t[:60].strip()}…»"
                for i, k, t in lost)
            report.warn(
                f"[тело] {sl.sid}: раскладка `{kind}` не нарисовала "
                f"{len(lost)} из {len(slidefile.body_blocks(sl))} блоков "
                f"раздела «Видимый текст слайда» и не отказала по месту "
                f"числом — {what}")
        if sl.meta.get("media_2") and sl.sid not in MEDIA2_SEEN:
            report.warn(f"[кадр] {sl.sid}: `media_2` объявлен, а раскладка "
                        f"`{kind}` его не берёт — второй снимок не "
                        f"нарисован и не отказан по месту. Стопку из двух "
                        f"снимков в боковой колонке умеет только "
                        f"`content`, и только без `media_hero:`; здесь "
                        f"поле либо лишнее, либо кадру нужна другая "
                        f"раскладка")
        n += 1
    metrics.font_gaps()
    # Доля иллюстрации мерится ПО СОБРАННОЙ деке и ДО `p.save`: отчёт
    # печатается сразу после `build`, и замечание, добытое после него,
    # до глаз не доходит.
    check_photo_share(p, sids)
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
