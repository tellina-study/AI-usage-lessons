#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сборка деки круга 4 Лекции 6 ЦЕЛИКОМ: все слайды из `slides-v4/`.

Issue #223. Слайды написаны, а открыть нечего — этот файл даёт PPTX, PDF и
снимки. Ничего в `slides-v4/` не правит: источник истины видимого текста —
файлы слайдов, в сборщике литералов видимого текста нет.

Что НЕ трогается: `build_lec06_p1.py`, `build_lec06_p2.py` (прежняя дека
обязана остаться собираемой) и `probe_v4.py` (на него ссылается отчёт пробы
плотности). Низкоуровневые приёмы берутся из них ИМПОРТОМ:

  * `build_lec06_p1.py` — палитра, мотив-рамка, измерение текста настоящими
    метриками Liberation Sans, подбор кегля, вписывание кадра, разбор
    фронтматтера, предупреждения `[высота]` и `[кегль]`;
  * `probe_v4.py` — измерение абзаца и таблицы, подбор кегля тела,
    отрисовка таблицы, колонка кадра (включая `media_2`).

Чем этот сборщик ПРОЩЕ настоящего (сказано здесь, чтобы отчёт не выглядел
прочнее, чем он есть) — подробно в `BUILD-V4.md`:

1. Раскладка одна на всех: заголовок, золотая черта, тело одним потоком,
   кадр справа (или лентой под текстом), подвал с источником. Карточек,
   чипов, стрелок, иконок и числовых плиток нет.
2. Кегль один на всё тело слайда — наибольший, при котором тело влезает.
3. Полосы-указателя (`nav_bar`) нет: она привязана к прежнему делению на
   девять шагов, у круга 4 деление другое.

Поля фронтматтера, которые сборщик понимает:
  media · media_2 · media_span · media_needed · media_note · layout · type ·
  source

`media_needed` и `media_note` — СЛУЖЕБНЫЕ: задание волне добычи и оговорка о
доказательной силе кадра. На экран они не выводятся ни одной строкой; их
место — отчёт сборки `BUILD-V4.md`. Слайд без кадра отдаёт тексту ширину,
которую освободил отсутствующий кадр, и места под кадр на экране не
обозначает ничем.

Запуск:
  python3 build_v4.py                   — ТОЛЬКО PPTX (поведение по
                                          умолчанию, решение владельца
                                          2026-10-08: «давай пока без pdf и
                                          png, отладимся на pptx»)
  python3 build_v4.py --render          — ещё и PDF с PNG, частями
  python3 build_v4.py --only s14,s101   — собрать и переснять ТОЛЬКО эти
                                          слайды, остальную деку не трогая

Рендер убран из обычного прогона не для удобства. `soffice --convert-to pdf`
на этой деке за одни сутки дважды положил машину: сначала завис на 38 минут,
съел 1,2 ГБ и утащил соседние процессы в ту же cgroup (снимали внешним TERM),
потом стал падать с кодом 255 — `notes/mcp-limitations.md` [#223-6].
Предупреждения `[высота]` и `[кегль]` считаются при сборке PPTX и от рендера
не зависят: отладка раскладок идёт без него.
"""
import hashlib
import importlib.util
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                                  # library/lectures/lec-06


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# probe_v4 сам переключает источник слайдов на slides-v4 и несёт измерение
pr = _load("probe_v4", HERE / "probe_v4.py")
b = pr.b                                            # тот же экземпляр p1
assert b.SLIDES_DIR == ROOT / "slides-v4", b.SLIDES_DIR

OUT = HERE / "lec-06-v4.pptx"
PDF = HERE / "lec-06-v4.pdf"
SNAPS = HERE / "snapshots-v4"
DERIVED = HERE / "_derived-v4"
LO_ENV = "/home/harness/.local/lo-portable-env.sh"


# ============================================================
# правки к импортированным приёмам
# ============================================================

def _no_shadow(shp):
    """Снять тень. В `build_lec06_p1.py` версия старая: пустого effectLst
    мало, автофигура несёт <p:style> со ссылкой на эффект темы, и
    LibreOffice рисует тень по ней — notes/mcp-limitations.md [#223-8]."""
    A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
    el = shp._element
    for e in el.spPr.findall(A + "effectLst"):
        el.spPr.remove(e)
    etree.SubElement(el.spPr, A + "effectLst")
    for st in el.findall(P + "style"):
        el.remove(st)


b.no_shadow = _no_shadow

OKFMT = {"JPEG", "PNG", "GIF", "BMP", "TIFF"}
MAXSIDE = 2200
_NORM = {}


def norm_image(path):
    """Производная кадра: формат из белого списка python-pptx и длинная
    сторона не больше 2200 px. MPO валит сборку, полноразмерные снимки дают
    деку на сотню мегабайт — notes/mcp-limitations.md [#223-9]. Исходник не
    подменяется: производная кладётся в `_derived-v4/`."""
    path = Path(path)
    if path in _NORM:
        return _NORM[path]
    out = path
    if path.exists():
        try:
            with Image.open(path) as im:
                fmt, (iw, ih) = im.format, im.size
                if fmt not in OKFMT or max(iw, ih) > MAXSIDE:
                    jpg = fmt == "JPEG"
                    out = DERIVED / (path.stem + (".jpg" if jpg else ".png"))
                    if (not out.exists()
                            or out.stat().st_mtime < path.stat().st_mtime):
                        DERIVED.mkdir(parents=True, exist_ok=True)
                        k = min(1.0, MAXSIDE / max(iw, ih))
                        im2 = im
                        if im2.mode not in ("RGB", "L"):
                            im2 = im2.convert("RGB")
                        if k < 1.0:
                            im2 = im2.resize((max(1, int(iw * k)),
                                              max(1, int(ih * k))),
                                             Image.LANCZOS)
                        im2.save(out, "JPEG" if jpg else "PNG",
                                 **({"quality": 86} if jpg else {}))
        except Exception as e:                       # noqa: BLE001
            b.WARNINGS.append(f"[кадр] {path.name}: {e}")
            out = path
    _NORM[path] = out
    return out


_add_image = b.add_image
_add_image_cover = b.add_image_cover
b.add_image = lambda s, p, *a, **k: _add_image(s, norm_image(p), *a, **k)
b.add_image_cover = lambda s, p, *a, **k: _add_image_cover(
    s, norm_image(p), *a, **k)


# ============================================================
# холст
# ============================================================
MARGIN_X = 0.55
FULL_W = b.SLIDE_W - 2 * MARGIN_X                   # 12.23"
TITLE_Y, TITLE_H = 0.28, 0.84
RULE_Y = 1.19
BODY_TOP, BODY_BOT = 1.34, 6.97
BODY_H = BODY_BOT - BODY_TOP                        # 5.78"
FOOT_Y, FOOT_H = 7.00, 0.50                         # подвал на три работы
MEDIA_W = 4.45
GAP_COL = 0.25
COL_GAP = 0.40                                      # между колонками тела
GAP = pr.GAP_BLOCK                                  # просвет между блоками
NARROW_W = 10.40                                    # тело без кадра и без
                                                    # заявленной раскладки:
                                                    # 121 знак в строке из
                                                    # зала не читается
SPAN_MAX_H = 2.90                                   # предел полосы кадров
RIBBON_AR = 3.0                                     # шире этого — лента:
                                                    # поперёк слайда под
                                                    # текстом, не в колонку
MIN_IMG_W = 2.20                                    # уже этого кадр в
                                                    # колонке не читается
FOOT_MIN_PT = 8.0                                   # ниже подвал не читается
NO_FILE = []                                        # заявленные кадры, файла
                                                    # которых нет на диске
SHOW_SOURCE = True                                  # строка `source` из
                                                    # фронтматтера в подвале.
                                                    # На слайдах, где работа
                                                    # названа в самом теле,
                                                    # это повтор — выключается
                                                    # здесь одной правкой.
HI = 17.0                                           # верхний кегль тела

_ITALIC = re.compile(r"^\*(?!\*)(.+?)\*$")

# ============================================================
# курсивная строка: подпись к кадру или содержание слайда
# ============================================================
# Формат их не различает — обе набраны одним курсивом. А выводить их надо
# по-разному: подпись без кадра бессмысленна и не выводится вовсе (иначе в
# подвале остаётся «Конструкторское бюро за работой над изделием» под
# слайдом, где никакого бюро не показано — так было на 37 слайдах), а
# СТРОКА СЕТКИ КУРСА («Классификация на тексте. На входе элемент
# спецификации, на выходе метка „требование / не требование“») — это
# содержание разбора, она связывает пример со сквозным языком Лекции 1 и
# обязана стоять на каждом разборе, с кадром он или без.
#
# Различаются две вещи, и обе нужны по отдельности.
#
# 1. ПО МЕСТУ. Подпись по правилам формата стоит ПОД КАДРОМ, то есть в
#    конце видимого текста. Поэтому подписи — только замыкающая череда
#    курсивных строк в самом конце тела (их столько, сколько кадров:
#    `media` и `media_2`). Курсив посреди тела — содержание, и выводится
#    на своём месте в потоке. Одного этого правила хватило бы сегодня:
#    на s13 и s15 строка сетки стоит после «Как решали», а на s18 она
#    стоит там же, и сборщик до сих пор отдавал кадру именно ЕЁ, а
#    настоящую подпись («Конвейер, заменивший модель») ссылал в подвал.
#
# 2. ПО СУЩЕСТВУ. Места мало: на коротком разборе строка сетки может
#    оказаться и последней строкой тела, и тогда правило места её съест —
#    ровно это и случилось с s112 в прежней редакции. Поэтому строка
#    сетки распознаётся и по форме: начинается названием типа задачи из
#    перечня Лекции 1 (классификация · распознавание · поиск · генерация ·
#    прогноз · планирование, допускается пара через «плюс») И называет
#    вход с выходом. Оба условия вместе — иначе подпись «Поиск трещины
#    глазами: деталь под ультрафиолетом» (s76) была бы принята за сетку.
#    На всех 67 курсивных строках деки пара условий даёт ровно 3 строки
#    сетки и ни одной ложной.
#
# Что остаётся честно неразличимым: курсивная строка в конце тела,
# которая не похожа на сетку, на слайде БЕЗ кадра. Сборщик не выводит её
# (возвращать беду 37 слайдов нельзя), но и не теряет молча — она уходит
# предупреждением `[подпись]` в отчёт сборки, где её видно.
_TASK = (r"классификац\w*|распознаван\w*|поиск\w*|генерац\w*"
         r"|прогноз\w*|планирован\w*")
_GRID_HEAD = re.compile(r"^\s*(?:%s)(?:\s*(?:плюс|и|\+)\s*(?:%s))*\b"
                        % (_TASK, _TASK), re.I)
_GRID_IO = re.compile(r"на\s+вход\w*|на\s+выход\w*|^\s*вход\s*[—:-]"
                      r"|выход\s*[—:-]", re.I)


def is_grid_line(text):
    """Строка сетки курса: тип задачи из перечня Лекции 1 плюс вход и
    выход. Это содержание слайда, а не подпись к кадру."""
    t = b.plain(text)
    return bool(_GRID_HEAD.match(t) and _GRID_IO.search(t))


def split_caps(blocks):
    """Отделить подписи от тела: замыкающая череда курсивных строк в конце
    видимого текста. Строка сетки эту череду обрывает — она содержание и
    остаётся в теле."""
    caps = []
    while blocks and blocks[-1][0] == "italic":
        inner = _ITALIC.match(blocks[-1][1]).group(1).strip()
        if is_grid_line(inner):
            break
        caps.insert(0, inner)
        blocks.pop()
    return caps


def orphan_caps(sid, fr, caps):
    """Подпись, которой не к чему относиться: кадра на слайде нет. На
    экран она не идёт — но и не исчезает молча, а называется в отчёте."""
    if fr or not caps:
        return
    for c in caps:
        b.WARNINGS.append(
            f"[подпись] {sid}: кадра на слайде нет — подпись "
            f"«{c[:70]}» не выведена нигде")


# ============================================================
# разбор тела слайда С СОХРАНЕНИЕМ ПОРЯДКА
# ============================================================
# `load_slide_md` раскладывает тело по трём спискам (абзацы, подписи,
# таблица) и порядок теряет. На s78 таблица стоит ПЕРВЫМ блоком — значит
# порядок нужен. Фронтматтер, медиа и заметки по-прежнему берутся из
# `load_slide_md`.

def parse_body(sid):
    files = sorted(b.SLIDES_DIR.glob(f"{sid}-*.md"))
    raw = files[0].read_text(encoding="utf-8")
    body = (raw.split("## Видимый текст слайда")[1]
               .split("## Заметки лектора")[0])
    heading, blocks = None, []
    for ln in (l.strip() for l in body.strip().split("\n")):
        if not ln:
            continue
        if ln.startswith("# "):
            heading = ln[2:].strip()
        elif ln.startswith("|"):
            cells = [c.strip() for c in ln.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue                             # разделительная строка
            if blocks and blocks[-1][0] == "table":
                blocks[-1][1].append(cells)
            else:
                blocks.append(["table", [cells]])
        elif _ITALIC.match(ln):
            blocks.append(["italic", ln])         # разбор — ниже, по месту
        elif ln.startswith(">"):
            t = ln.lstrip("> ").rstrip()
            if blocks and blocks[-1][0] == "quote":
                blocks[-1][1] += "\n" + t
            else:
                blocks.append(["quote", t])
        elif ln.startswith("- ") or ln.startswith("* "):
            blocks.append(["bullet", ln[2:].strip()])
        else:
            blocks.append(["para", ln])
    caps = split_caps(blocks)
    return heading, blocks, caps


# ============================================================
# ширины столбцов таблицы: по содержимому, а не по доле текста
# ============================================================
# `probe_v4.table_geom` делит ширину между столбцами ПРОПОРЦИОНАЛЬНО тому,
# сколько в них текста. Столбцу с коротким словарём достаётся мало — и
# достаётся меньше, чем занимает самое длинное слово в нём. Переноса по
# слогам в деке нет, поэтому LibreOffice рвёт слово там, где кончилась
# ширина: на s20a левый столбец давал «классифика/ция» и «распознава/ние».
# Это читается как брак печати, а не как плотная вёрстка.
#
# Здесь у каждого столбца есть НИЖНИЙ ПРЕДЕЛ — самое длинное слово в нём
# при выбранном кегле плюс поля ячейки. Ширина делится так: столбцу, чья
# пропорциональная доля оказалась меньше предела, отдаётся предел, остаток
# делится между остальными снова пропорционально, и так, пока деление не
# устоится. Сумма пределов шире таблицы — уменьшается КЕГЛЬ ТАБЛИЦЫ
# (`tbl_size`), а не столбец: таблица на полпункта мельче соседнего текста
# читается, разорванное слово — нет. Кегль упёрся в нижний предел, а слово
# всё равно не помещается — это выходит предупреждением `[столбец]`, со
# словом и недостающей шириной, а не прячется в раскладке.
#
# Полей у ячейки два, и это не придирка, а две разные величины. `TBL_PAD`
# — просторные поля, с которыми таблица меряется и обычно и живёт: слово
# не упирается в линейку. `TBL_TIGHT` — последняя уступка перед
# предупреждением: настоящий отступ текста в ячейке, с которым
# `draw_table` её и рисует (`cx + 0.16`, `widths[j] - 0.32`), плюс малый
# запас. Запас нужен: слову, которому досталось ровно по его ширине,
# LibreOffice всё равно находит причину уехать на вторую строку — так на
# s72 ломалась шапка («изображени/е», «структурированны/е»), когда тесный
# предел был взят встык. Порядок уступок поэтому такой: просторные поля →
# кегль мельче → тесные поля → `[столбец]`.
TBL_PAD = 0.44                  # просторные поля, по ним меряются высоты
TBL_TIGHT = 0.38                # 0,32 отступа ячейки плюс запас
TBL_FLOOR = 8.0                 # ниже кегль таблицы не опускается
TBL_DROP = 2.0                  # насколько таблица вправе отстать от тела


def _rows(table):
    """Таблица с выровненным числом ячеек в строках."""
    ncol = max(len(r) for r in table)
    return [list(r) + [""] * (ncol - len(r)) for r in table]


def col_words(rows, j):
    """Все слова столбца. Текст переносится только по пробелам, поэтому
    отдельное слово — неделимый кусок."""
    out = []
    for r in rows:
        out += b.plain(r[j]).split()
    return out


def col_min(rows, size, pad=TBL_PAD):
    """Нижний предел ширины каждого столбца — самое длинное СЛОВО в нём.

    Столбец уже него обязан разорвать слово посреди корня. Меряется
    полужирным: шапка таблицы полужирная, и ячейки с выделением тоже."""
    out = []
    for j in range(len(rows[0])):
        wmax = max([b.text_w(x, size, True) for x in col_words(rows, j)]
                   or [0.0])
        out.append(wmax / 72.0 + pad)
    return out


def col_want(rows, size):
    """Сколько столбец занял бы, умести он самую длинную свою ячейку в одну
    строку. По этой же величине ширину делили и раньше — она осталась
    мерой «сколько в столбце текста», но теперь это ПОЖЕЛАНИЕ, которое
    уступает пределу."""
    return [max(b.text_w(b.plain(r[j]), size, True) for r in rows) / 72.0
            + TBL_PAD for j in range(len(rows[0]))]


def table_widths(rows, size, w):
    """Ширины столбцов: по содержимому, но ни один не уже своего предела."""
    mins, want = col_min(rows, size), col_want(rows, size)
    if sum(mins) >= w:                      # просторные поля не влезли —
        mins = col_min(rows, size, TBL_TIGHT)   # последняя уступка: тесные
    if sum(mins) >= w:                      # не влезли и они —
        k = w / sum(mins)                   # ужимаем пропорционально,
        return [x * k for x in mins]        # зовущий выдаст `[столбец]`
    if sum(want) <= w:                      # места больше, чем нужно
        k = w / sum(want)
        return [x * k for x in want]
    fixed = [False] * len(mins)
    widths = list(want)
    for _ in range(len(mins) + 1):
        taken = sum(mins[j] for j in range(len(mins)) if fixed[j])
        tot = sum(want[j] for j in range(len(want)) if not fixed[j]) or 1.0
        widths = [mins[j] if fixed[j] else (w - taken) * want[j] / tot
                  for j in range(len(mins))]
        hit = [j for j in range(len(mins))
               if not fixed[j] and widths[j] < mins[j] - 1e-9]
        if not hit:
            break
        for j in hit:
            fixed[j] = True
    tot = sum(widths)
    if tot < w - 1e-9:                      # все столбцы на пределе, а
        k = w / tot                         # место осталось — раздаём его:
        widths = [x * k for x in widths]    # вверх двигать пределы можно
    return widths


_TBLSZ = {}


def tbl_size(table, size, w):
    """Кегль таблицы: на полпункта мельче тела — а если при нём пределы
    столбцов не умещаются в ширину, ещё мельче, до `TBL_FLOOR`."""
    rows = _rows(table)
    key = (tuple(tuple(r) for r in rows), round(size, 1), round(w, 3))
    if key not in _TBLSZ:
        f = max(TBL_FLOOR, size - 0.5)
        while f > TBL_FLOOR and sum(col_min(rows, f)) > w:
            f -= 0.5
        _TBLSZ[key] = f
    return _TBLSZ[key]


def tbl_ok(blocks, size, w):
    """Не отстала ли таблица от тела слайда больше, чем на `TBL_DROP`.

    Кегль таблицы подбирается отдельно от тела, и без этой проверки они
    расходятся до нелепого: таблица, ужатая до 8 пт ради целых слов,
    становится короче, свободная высота достаётся тексту, и тело вырастает
    до 17 пт. На s72 это давало ровно такую пару — восьмипунктовая матрица
    рядом с семнадцатипунктовым рассказом. Дека построена на одном кегле
    тела (`BUILD-V4.md`, упрощение 2), таблица на полпункта мельче — её
    единственное послабление; здесь оно и ограничено. Таблице нужно ещё
    мельче — вниз идёт и тело, а не одна таблица."""
    return all(size - tbl_size(v, size, w) <= TBL_DROP + 1e-9
               for k, v in blocks if k == "table")


def _table_geom(table, size, w):
    """Замена `probe_v4.table_geom`: ширины по содержимому, высоты строк
    считаются по ним же — остальное как было."""
    rows = _rows(table)
    widths = table_widths(rows, size, w)
    heights = []
    for r in rows:
        n = max(b.n_lines(b.plain(c), size,
                          max(0.12, widths[j] - TBL_PAD), True)
                for j, c in enumerate(r))
        heights.append(max(0.40, n * size * 1.16 * b.LH / 72.0 * b.SAFE
                           + 0.18))
    return widths, heights, rows


pr.table_geom = _table_geom                 # `pr.draw_table` берёт её же


_COL_WARNED = set()


def check_cols(table, size, w, tag):
    """`[столбец]`: столбец всё равно уже своего самого длинного слова.

    Выдаётся один раз на столбец при ОТРИСОВКЕ, а не при подборе кегля:
    иначе каждый шаг подбора писал бы своё предупреждение."""
    rows = _rows(table)
    widths = table_widths(rows, size, w)
    mins = col_min(rows, size, TBL_TIGHT)   # за этой границей слово рвётся
    for j in range(len(mins)):
        if widths[j] + 1e-6 >= mins[j] or (tag, j) in _COL_WARNED:
            continue
        _COL_WARNED.add((tag, j))
        longest = max(col_words(rows, j),
                      key=lambda x: b.text_w(x, size, True))
        b.WARNINGS.append(
            f"[столбец] {tag}: столбец {j + 1} вышел {widths[j]:.2f}\" при "
            f"{size:.1f} пт, а слову «{longest}» нужно {mins[j]:.2f}\" — "
            f"оно будет разорвано переносом")


# ============================================================
# измерение и поток
# ============================================================

def block_h(kind, val, size, w):
    if kind == "table":
        _, hs, _ = pr.table_geom(val, tbl_size(val, size, w), w)
        return sum(hs)
    return pr.para_h(val, size, pr.blk_width(kind, w))


def blocks_h(blocks, size, w):
    h = sum(block_h(k, v, size, w) for k, v in blocks)
    return h + GAP * max(0, len(blocks) - 1)


def fit_blocks(blocks, w, h, *, tag="", hi=HI):
    """Наибольший кегль, при котором тело влезает в w × h. Предупреждения
    `[высота]` и `[кегль]` — блокирующие, по ним и видно предел плотности."""
    f = hi
    while f > pr.FLOOR:
        if blocks_h(blocks, f, w) <= h and tbl_ok(blocks, f, w):
            break
        f -= 0.5
    if f <= pr.FLOOR:
        over = blocks_h(blocks, pr.FLOOR, w)
        b.WARNINGS.append(
            f"[высота] {tag}: не влезает даже при {pr.FLOOR:.1f} пт — "
            f"{over:.2f}\" против {h:.2f}\" (вылет {over - h:.2f}\")")
    elif f < pr.READABLE:
        b.WARNINGS.append(
            f"[кегль] {tag}: тело ужалось до {f:.1f} пт "
            f"(< {pr.READABLE:.1f})")
    return f


def flow(s, blocks, x, y, w, size, tag):
    """Блоки слайда одним потоком сверху вниз, в порядке файла."""
    cy = y
    for i, (kind, val) in enumerate(blocks):
        if kind == "table":
            ts = tbl_size(val, size, w)
            check_cols(val, ts, w, f"{tag}/таблица{i}")
            cy += pr.draw_table(s, x, cy, val, ts, w,
                                f"{tag}/таблица{i}") + GAP
            continue
        bw = pr.blk_width(kind, w)
        bx = x + (0.42 if kind in ("quote", "bullet") else 0.0)
        bh = pr.para_h(val, size, bw)
        if kind == "quote":
            b.rect(s, x, cy, 0.07, bh, b.GOLD)
        elif kind == "bullet":
            b.rect(s, x + 0.10, cy + size / 72.0 * 0.55, 0.11, 0.11, b.TEAL,
                   radius=True, radius_adj=0.5)
        runs = b.runs_md(val, size=size, color=b.DEEP, accent=b.MID,
                         accent_size=size + 0.5)
        b.text_runs(s, bx, cy, bw, bh, runs, line_spacing=pr.LS,
                    tag=f"{tag}/блок{i}")
        cy += bh + GAP
    return cy - y


def is_head(kind, val):
    """Блок целиком жирный — это вопрос или подзаголовок, а не абзац."""
    return (kind == "para" and val.startswith("**") and val.endswith("**")
            and val.count("**") == 2)


def cuts_of(blocks):
    """Места, где тело можно разрезать на колонки.

    Разрез сразу ПОСЛЕ подзаголовка запрещён: на s102 он оставил вопрос
    «Что от этого стало с работой?» внизу левой колонки, а ответ на него —
    вверху правой. Если запрет не оставил ни одного места, он снимается:
    разрез где-то быть обязан, и выбор наугад (пополам по числу блоков)
    хуже, чем выбор по высотам."""
    ok = [i for i in range(1, len(blocks)) if not is_head(*blocks[i - 1])]
    return ok or list(range(1, len(blocks))) or [1]


def col_pair(hs, i):
    """Высоты левой и правой колонок при разрезе перед блоком `i`."""
    return (sum(hs[:i]) + GAP * (i - 1),
            sum(hs[i:]) + GAP * (len(hs) - i - 1))


def split_two(blocks, size, w, h=None):
    """Где разрезать тело на две колонки — и влезает ли хоть один разрез.

    Разрез ищется ПО ПЕРЕКОСУ, то есть по разнице высот колонок. Сумма
    высот обеих колонок от места разреза не зависит (блоки те же, просветов
    между ними всегда на два меньше, чем блоков), поэтому «высокая колонка
    ниже» и «высоты ближе друг к другу» — одно и то же требование; по
    числу блоков тело не делится никогда.

    `h` — высота места под тело. Задана: сначала отбираются разрезы,
    которые В НЕЁ ВЛЕЗАЮТ, и перекос считается уже среди них. Это и значит
    не мельчить кегль там, где ровный разрез не влез, а соседний влезает.
    Второе значение — нашёлся ли такой разрез вообще."""
    hs = [block_h(k, v, size, w) for k, v in blocks]
    cuts = cuts_of(blocks)
    fit = [i for i in cuts if max(col_pair(hs, i)) <= h] if h else []
    pool = fit or cuts
    best = min(pool, key=lambda i: abs(col_pair(hs, i)[0]
                                       - col_pair(hs, i)[1]))
    return best, (bool(fit) if h else True)


def two_columns(s, blocks, x, y, w, h, tag):
    cw = (w - COL_GAP) / 2
    f = HI
    while f > pr.FLOOR:
        if tbl_ok(blocks, f, cw) and split_two(blocks, f, cw, h)[1]:
            break
        f -= 0.5
    i, ok = split_two(blocks, f, cw, h)
    if not ok:
        over = max(col_pair([block_h(k, v, f, cw) for k, v in blocks], i))
        b.WARNINGS.append(
            f"[высота] {tag}: две колонки не влезают даже при "
            f"{f:.1f} пт — {over:.2f}\" против {h:.2f}\"")
    elif f < pr.READABLE:
        b.WARNINGS.append(
            f"[кегль] {tag}: две колонки ужались до {f:.1f} пт "
            f"(< {pr.READABLE:.1f})")
    flow(s, blocks[:i], x, y, cw, f, f"{tag}/лев")
    flow(s, blocks[i:], x + cw + COL_GAP, y, cw, f, f"{tag}/прав")
    b.rect(s, x + cw + COL_GAP / 2 - 0.005, y, 0.01, h, b.OUTLINE)


# ============================================================
# кадр, дыра под кадр, подвал
# ============================================================

_FRAMES = {}


def frames(md):
    """Кадры слайда, которые ДЕЙСТВИТЕЛЬНО есть на диске: `media` и, если
    задан, `media_2`.

    Отсутствующий файл не превращается в надпись посреди слайда — он идёт в
    отчёт сборки, а слайд собирается как слайд без кадра."""
    if md.sid in _FRAMES:
        return _FRAMES[md.sid]
    want = [Path(md.media)] if md.media is not None else []
    second = str(md.meta.get("media_2") or "").strip()
    if second and want:
        want.append(ROOT / second)
    keep = []
    for p in want:
        if p.exists():
            keep.append(p)
        else:
            NO_FILE.append(f"{md.sid}: нет файла {p}")
    _FRAMES[md.sid] = keep
    return keep


def img_ratio(path):
    """Высота кадра к ширине."""
    try:
        with Image.open(norm_image(path)) as im:
            iw, ih = im.size
        return ih / iw
    except Exception:                                # noqa: BLE001
        b.WARNINGS.append(f"[кадр] {Path(path).name}: пропорция не читается")
        return 0.75


def is_ribbon(md, fr):
    """Лента: заявлено `media_span` ИЛИ сам кадр шире 3:1.

    Лента идёт полосой поперёк слайда под текстом. В боковой колонке 4,45"
    лента 1920×192 даёт полоску в треть дюйма, висящую посреди пустой
    высокой рамки, — ровно тот артефакт, который видно на снимках. Поле
    `media_span` читается, но на него больше ничего не держится: пропорция
    самого файла решает сама, а поле остаётся явным подтверждением."""
    if not fr:
        return False
    if str(md.meta.get("media_span") or "").strip():
        return True
    return any(img_ratio(p) <= 1.0 / RIBBON_AR for p in fr)


CAP_MAX_ROWS = 2        # подпись под кадром — строка-две, не абзац
CAP_GAP = 0.10          # просвет между нижним краем кадра и подписью: без
                        # него подпись упирается в кадр вплотную — на снимке
                        # кадра приказа (s101) она почти касалась последней
                        # строки сканированного текста


def media_box(s, x, y, w, h, image, cap, tag, pad=0.18,
              max_cap=CAP_MAX_ROWS):
    """Кадр в рамке-мотиве, который НИКОГДА не вылезает за отведённое место.

    `media_panel` из `build_lec06_p1.py` подгоняет рамку под пропорции кадра
    сходящимся счётом, и на узкой колонке с длинной подписью счёт расходится:
    на s14 (два кадра в колонке, подпись в две работы) нижняя рамка уехала
    за край слайда и легла поверх подвала. Поэтому здесь свой расчёт с
    жёстким зажимом по высоте, а подпись, которой нужно больше двух строк,
    уходит в подвал целиком вместо того, чтобы рвать раскладку. Две строки —
    это предел: три строки курсива в колонке 4,45\" читаются абзацем и
    отъедают у кадра почти дюйм высоты.

    Возвращает подпись, которая НЕ поместилась (или None)."""
    img = norm_image(image)
    cap = b.plain(cap) if cap else None
    try:
        with Image.open(img) as im:
            iw, ih = im.size
        ratio = ih / iw
    except Exception:                                # noqa: BLE001
        b.MISSING_MEDIA.append(f"{tag}: не читается {Path(image).name}")
        ratio = 0.75
    spill = None
    cap_h, iw_in, ih_in = (0.30 + CAP_GAP if cap else 0.0), w - 2 * pad, 0.0
    for _ in range(4):
        inner = h - 2 * pad - cap_h
        iw_in = max(0.5, min(w - 2 * pad, inner / max(ratio, 0.01)))
        ih_in = iw_in * ratio
        if not cap:
            break
        rows = b.n_lines(cap, 11.5, iw_in)
        if rows > max_cap:                           # подпись в подвал
            spill, cap, cap_h = cap, None, 0.0
            continue
        new = 0.30 * rows + 0.06 + CAP_GAP
        if abs(new - cap_h) < 0.02:
            break
        cap_h = new
    ph = ih_in + 2 * pad + cap_h
    if ph > h:                                       # зажим: место главнее
        k = max(0.0, h - 2 * pad - cap_h) / max(ih_in, 0.01)
        iw_in, ih_in, ph = iw_in * k, ih_in * k, h
    # подпись не вправе стоить кадру читаемый размер: сначала кадр, подпись
    # уходит в подвал на всю ширину слайда
    if cap and iw_in < MIN_IMG_W:
        return media_box(s, x, y, w, h, image, None, tag, pad=pad,
                         max_cap=max_cap) or cap
    if iw_in < MIN_IMG_W:
        b.WARNINGS.append(f"[кадр] {tag}: ширина {iw_in:.2f}\" "
                          f"(< {MIN_IMG_W:.2f}\") — тесное место")
    pw = iw_in + 2 * pad
    px, py = x + (w - pw) / 2, y + (h - ph) / 2
    b.ocean_box(s, px, py, pw, ph, fill=b.WHITE)
    b.add_image(s, img, px + pad, py + pad, iw_in, ih_in, tag=tag)
    if cap:
        b.text_box(s, px + pad, py + ph - pad - cap_h + 0.02, iw_in, cap_h,
                   cap, size=11.5, italic=True, color=b.LIGHT,
                   align=PP_ALIGN.CENTER, line_spacing=1.12,
                   tag=f"{tag}/подпись")
    return spill


def media_column(s, md, fr, caps, x, y, w, h, tag):
    """Колонка кадра: один кадр или два (`media_2`) друг под другом.
    Подпись каждого — своя: первая строка курсива первому, вторая второму.

    Высота двух кадров делится НЕ пополам, а по их собственным пропорциям.
    При ровном делении портрет схлопывается в миниатюру: на s47a второй
    кадр (661×935) выходил 1,04" шириной в колонке 4,45", на s14 — 1,58"."""
    if len(fr) < 2:
        a = media_box(s, x, y, w, h, fr[0], caps[0] if caps else None,
                      f"{tag}/кадр")
        return ([a] if a else []) + [b.plain(z) for z in caps[1:]]
    gap, pad = 0.18, 0.18
    avail = h - gap
    nat = [(w - 2 * pad) * img_ratio(p) + 2 * pad for p in fr]
    k = min(1.0, avail / max(sum(nat), 0.01))
    hs = [n * k for n in nat]
    slack = (avail - sum(hs)) / 2
    hs = [n + slack for n in hs]
    a = media_box(s, x, y, w, hs[0], fr[0], caps[0] if caps else None,
                  f"{tag}/кадр1")
    c = media_box(s, x, y + hs[0] + gap, w, hs[1], fr[1],
                  caps[1] if len(caps) > 1 else None, f"{tag}/кадр2")
    used = min(2, len(caps))
    return [z for z in (a, c) if z] + [b.plain(z) for z in caps[used:]]


def band_h(fr, caps):
    """Высота полосы кадров под текстом — по пропорциям самих кадров, но не
    выше SPAN_MAX_H."""
    cw = FULL_W if len(fr) < 2 else (FULL_W - GAP_COL) / 2
    pad = 0.18
    cap_h = 0.36 if caps else 0.0
    h = max((cw - 2 * pad) * img_ratio(p) + 2 * pad + cap_h for p in fr)
    return min(max(h, 0.80), SPAN_MAX_H)


def media_band(s, fr, caps, y, h, tag):
    """Полоса кадров поперёк слайда под текстом: один кадр во всю ширину
    или два рядом по половине. Два кадра стоят в своих половинах и на
    подпись друг друга не наезжают — каждый зажат своей рамкой."""
    if len(fr) < 2:
        a = media_box(s, MARGIN_X, y, FULL_W, h, fr[0],
                      caps[0] if caps else None, f"{tag}/лента")
        return ([a] if a else []) + [b.plain(z) for z in caps[1:]]
    cw = (FULL_W - GAP_COL) / 2
    a = media_box(s, MARGIN_X, y, cw, h, fr[0], caps[0] if caps else None,
                  f"{tag}/лента1")
    c = media_box(s, MARGIN_X + cw + GAP_COL, y, cw, h, fr[1],
                  caps[1] if len(caps) > 1 else None, f"{tag}/лента2")
    used = min(2, len(caps))
    return [z for z in (a, c) if z] + [b.plain(z) for z in caps[used:]]


# Поля `media_needed` и `media_note` НА ЭКРАН НЕ ВЫВОДЯТСЯ — ни заголовком,
# ни строкой, ни подписью. `media_needed` — задание волне добычи, `media_note`
# — служебная оговорка о том, что кадр доказывает: и то и другое идёт в отчёт
# сборки `BUILD-V4.md`, откуда волна добычи и берёт свой перечень. Слайд без
# кадра просто отдаёт тексту ширину, которую освободил отсутствующий кадр; на
# месте кадра не остаётся ни рамки, ни надписи. Появился `media` во
# фронтматтере — раскладка сама сужает тело, правок текста слайда не нужно.


def footer(s, md, spill):
    """Подвал: подписи, не ушедшие под кадр, и источник из фронтматтера."""
    parts = []
    if spill:
        parts.append(" · ".join(b.plain(c) for c in spill))
    src = str(md.meta.get("source") or "").strip()
    if SHOW_SOURCE and src and src not in ("—", "-", "none", "None"):
        parts.append("Источник: " + src)
    if not parts:
        return
    txt = "   ".join(parts)
    # Подбор по ЧИСЛУ СТРОК с запасом в одну, а не по оценке высоты.
    # `fit_size` считает высоту по своей же оценке переноса, и на s18b эта
    # оценка ошиблась ровно на строку: подвал в три работы вылез за нижний
    # край слайда, и последняя строка срезалась. Нижний край — не то место,
    # где можно ошибаться на строку, поэтому здесь считается запас.
    sz, rows = 9.5, 99
    while sz > 6.5:
        rows = b.n_lines(txt, sz, FULL_W) + 1          # запас в строку
        if rows * sz * 1.10 * b.LH / 72.0 <= FOOT_H:
            break
        sz -= 0.5
    if sz < FOOT_MIN_PT:
        b.WARNINGS.append(
            f"[подвал] {md.sid}: {len(txt)} знаков в подвале, кегль "
            f"{sz:.1f} пт (< {FOOT_MIN_PT:.1f}) — подпись и источник вместе "
            f"длиннее, чем помещается внизу слайда")
    b.text_box(s, MARGIN_X, FOOT_Y, FULL_W, FOOT_H, txt, size=sz,
               italic=True, color=b.SLATE, line_spacing=1.10)


# ============================================================
# типы слайдов
# ============================================================

def content(p, sid):
    """assertion_visual · case · norm · summary — одна раскладка на всех."""
    md = b.load_slide_md(sid)
    _, blocks, caps = parse_body(sid)
    s = b.blank(p)
    b.set_bg(s, b.SURFACE if md.meta.get("type") == "summary" else b.WHITE)
    b.title(s, md.title, y=TITLE_Y, h=TITLE_H, x=MARGIN_X, w=FULL_W,
            size=26, lo=17.0, tag=f"{sid}/заголовок")
    b.rect(s, MARGIN_X, RULE_Y, 1.30, 0.045, b.GOLD)

    lay = str(md.meta.get("layout") or "")
    two = ("two_columns" in lay) or ("две колонки" in lay)
    wide = "во всю ширину" in lay
    fr = frames(md)
    band = is_ribbon(md, fr)
    has_table = any(k == "table" for k, _ in blocks)

    bh, tw, bandh = BODY_H, FULL_W, 0.0
    if band:
        bandh = band_h(fr, caps)
        bh = BODY_H - bandh - 0.18
    elif fr:
        tw = FULL_W - MEDIA_W - GAP_COL
    elif not (two or wide or has_table):
        tw = NARROW_W                                # кадра нет — тело берёт
                                                     # ширину, которую он
                                                     # освободил

    if not blocks:
        b.WARNINGS.append(f"[тело] {sid}: видимого текста нет")
    elif two:
        two_columns(s, blocks, MARGIN_X, BODY_TOP, tw, bh, sid)
    else:
        size = fit_blocks(blocks, tw, bh, tag=sid)
        flow(s, blocks, MARGIN_X, BODY_TOP, tw, size, sid)

    # `caps` здесь — уже только подписи К КАДРУ: содержательный курсив
    # (строка сетки курса) остался в теле и выведен потоком выше, см.
    # `split_caps`. Кадра нет — подписи нет: иначе в подвале остаётся
    # строка «Конструкторское бюро за работой над изделием» под слайдом,
    # где никакого бюро не показано. Придёт кадр — подпись вернётся из
    # того же файла сама, а пока она названа в отчёте сборки.
    orphan_caps(sid, fr, caps)
    spill = []
    if band:
        spill = media_band(s, fr, caps, BODY_BOT - bandh, bandh, sid)
    elif fr:
        spill = media_column(s, md, fr, caps, MARGIN_X + tw + GAP_COL,
                             BODY_TOP, MEDIA_W, BODY_H, sid)
    footer(s, md, spill)
    b.speaker_notes(s, md.notes)
    return s


def divider(p, sid):
    """Разделитель раздела: номер и название, смысл стадии, состав раздела."""
    md = b.load_slide_md(sid)
    heading, blocks, caps = parse_body(sid)
    s = b.blank(p)
    b.set_bg(s, b.SURFACE)
    head = heading or md.title
    fr = frames(md)
    tw = (FULL_W - MEDIA_W - GAP_COL) if fr else FULL_W

    b.text_box(s, MARGIN_X, 0.62, tw, 1.10, head,
               size=b.fit_size(head, tw, 1.10, hi=42.0, lo=24.0,
                               line_spacing=1.08, bold=True,
                               tag=f"{sid}/заголовок"),
               bold=True, color=b.DEEP, line_spacing=1.08,
               tag=f"{sid}/заголовок")
    b.rect(s, MARGIN_X, 1.84, 2.20, 0.06, b.GOLD)

    # «Что в разделе: a · b · c» — перечень состава, если он есть
    ti = next((i for i, (k, v) in enumerate(blocks)
               if k == "para" and v.count("·") >= 3), None)
    frame = [x for i, x in enumerate(blocks) if i != ti]
    band = blocks[ti][1] if ti is not None else None

    fy = 2.14
    fh = (2.80 if band else 4.60)
    if frame:
        size = fit_blocks(frame, tw - 0.30, fh, tag=f"{sid}/рамка", hi=20.0)
        b.rect(s, MARGIN_X, fy, 0.07, fh, b.TEAL)
        flow(s, frame, MARGIN_X + 0.30, fy, tw - 0.30, size, f"{sid}/рамка")
    if band:
        by, bht = 5.14, 1.70
        n = band.count("·") + 1
        if n > 10:
            b.WARNINGS.append(
                f"[перечень] {sid}: {n} пунктов в составе раздела (> 10)")
        bsz = b.fit_size(b.plain(band), tw - 0.60, bht - 0.20, hi=16.0,
                         lo=11.0, line_spacing=1.24, bold=True)
        b.rect(s, MARGIN_X, by, tw, bht, b.GOLD_TINT, stroke=b.GOLD,
               stroke_pt=1.6, radius=True, radius_adj=0.08)
        b.text_box(s, MARGIN_X + 0.26, by + 0.10, tw - 0.52, bht - 0.20,
                   b.plain(band), size=bsz, bold=True, color=b.DEEP,
                   anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.24,
                   tag=f"{sid}/перечень")
    orphan_caps(sid, fr, caps)
    spill = []                                   # подпись без кадра — вон
    if fr:
        spill = media_column(s, md, fr, caps,
                             b.SLIDE_W - MARGIN_X - MEDIA_W, 0.62, MEDIA_W,
                             6.22, sid)
    footer(s, md, spill)
    b.speaker_notes(s, md.notes)
    return s


def cover(p, sid):
    """Обложка: название лекции слева, кадр-герой полосой справа."""
    md = b.load_slide_md(sid)
    _, blocks, caps = parse_body(sid)
    s = b.blank(p)
    b.set_bg(s, b.WHITE)
    fr = frames(md)
    orphan_caps(sid, fr, caps)
    hx, hw = 7.733, 5.60
    if fr:
        b.add_image_cover(s, fr[0], hx, 0, hw, b.SLIDE_H, tag=f"{sid}/герой")
        if caps:
            b.rect(s, hx, 6.72, hw, 0.78, b.DEEP)
            b.text_box(s, hx + 0.25, 6.90, hw - 0.50, 0.42,
                       b.plain(caps[0]), size=12.5, italic=True,
                       color=b.WHITE, align=PP_ALIGN.CENTER)
        b.rect(s, hx - 0.06, 0, 0.06, b.SLIDE_H, b.TEAL)
    # кадра-героя нет — полоса справа остаётся ПУСТОЙ: ни рамки, ни черты,
    # ни надписи. Название забирает освободившуюся ширину. Придёт кадр —
    # полоса вернётся сама, текст обложки править не нужно.
    tw = 6.70 if fr else 11.90

    first = b.plain(blocks[0][1]) if blocks else md.title
    over, _, name = first.partition(".")
    b.text_box(s, 0.70, 0.80, tw - 0.10, 0.40, over.strip().upper(), size=18,
               bold=True, color=b.TEAL, tag=f"{sid}/надзаголовок")
    b.rect(s, 0.72, 1.28, 0.80, 0.055, b.TEAL)
    b.title(s, (name or md.title).strip(), x=0.70, y=1.70, w=tw, h=2.30,
            size=30, lo=20.0, tag=f"{sid}/заголовок")
    rest = blocks[1:]
    if rest:
        b.rect(s, 0.72, 4.20, 0.06, 2.30, b.OUTLINE)
        size = fit_blocks(rest, tw - 0.35, 2.30, tag=f"{sid}/текст", hi=17.5)
        flow(s, rest, 0.98, 4.20, tw - 0.35, size, f"{sid}/текст")
    b.speaker_notes(s, md.notes)
    return s


# ============================================================
# порядок слайдов — диапазоны блоков закреплены в slides-v4/README.md
# ============================================================
BLOCKS = [
    ("Вход", 1, 6),
    ("1. Сбор требований", 7, 20),
    ("2. Проектирование", 21, 32),
    ("3. Моделирование", 33, 49),
    ("4. Прототипирование", 50, 60),
    ("5. Технологическое проектирование", 61, 72),
    ("6. Производство", 73, 87),
    ("7. Контроль производства", 88, 102),
    ("8. Эксплуатация", 103, 117),
    ("Второй виток", 118, 125),
]


def sid_key(sid):
    """s49 → s49a → s49b → s50: буквенный хвост идёт сразу за номером."""
    m = re.match(r"s(\d+)([a-z]*)$", sid)
    if not m:
        raise ValueError(f"непонятный номер слайда: {sid}")
    return (int(m.group(1)), m.group(2))


def all_sids():
    """Номера слайдов по порядку файлов `slides-v4/sNN-*.md`.

    Два файла на один номер — не редкость, когда слайд переписывают: старый
    остаётся рядом с новым. `load_slide_md` берёт первый по алфавиту, то
    есть молча выбирает один из двух. Молчать об этом нельзя: предупреждение
    `[файлы]` называет оба имени и то, которое пошло в деку."""
    files = sorted(b.SLIDES_DIR.glob("s*.md"))
    by_sid = {}
    for f in files:
        by_sid.setdefault(f.name.split("-")[0], []).append(f.name)
    sids = sorted(by_sid, key=sid_key)
    for sid in sids:
        if len(by_sid[sid]) > 1:
            b.WARNINGS.append(
                f"[файлы] {sid}: файлов {len(by_sid[sid])} на один номер — "
                + ", ".join(by_sid[sid])
                + f"; в деку пошёл {by_sid[sid][0]}")
        n = sid_key(sid)[0]
        if not any(lo <= n <= hi for _, lo, hi in BLOCKS):
            b.WARNINGS.append(f"[порядок] {sid}: вне диапазонов блоков")
    return sids


def block_of(sid):
    n = sid_key(sid)[0]
    for name, lo, hi in BLOCKS:
        if lo <= n <= hi:
            return name
    return "вне блоков"


# ============================================================
# рендер: по частям, а не одним куском, и каждый вызов под таймаутом
# ============================================================
# Одним файлом не выходит: на деке целиком (239 слайдов, 41 МБ)
# `--convert-to pdf` либо падает через десять минут с кодом 255 и каталогом
# `crash` в профиле, либо виснет насовсем — 38 минут, 1,2 ГБ и соседние
# процессы, затянутые в ту же cgroup (notes/mcp-limitations.md [#223-6]).
# Поэтому: часть по CHUNK слайдов, КАЖДЫЙ внешний вызов под `timeout`, а
# часть, которая не уложилась или упала, делится пополам — ожидание не
# увеличивается никогда. Части сшиваются `pdfunite`.
CHUNK = 30
SOFF_T = 150                 # на часть в 30 слайдов хватает втрое
TOPPM_T = 120
UNITE_T = 120
SPLIT_MAX = 4                # глубже не делим: пишем в отчёт как сломанное


SKIPPED = []


def build_deck(sids):
    """Дека из перечисленных слайдов. Предупреждения пишутся как обычно.

    Слайд, на котором сборка спотыкается, НЕ роняет всю деку: он называется
    в предупреждении `[слайд]` и пропускается. Иначе одного файла,
    переименованного в соседней сессии посреди прогона, хватает, чтобы
    вместо деки получить `IndexError` и ноль артефактов — так и случилось
    при первом прогоне этой правки."""
    p, built = b.setup_pres(), []
    for sid in sids:
        try:
            md = b.load_slide_md(sid)
            t = str(md.meta.get("type") or "")
            if t == "cover":
                cover(p, sid)
            elif t == "divider":
                divider(p, sid)
            else:
                content(p, sid)
            built.append(sid)
        except Exception as e:                       # noqa: BLE001
            msg = f"[слайд] {sid}: собрать не удалось — {type(e).__name__}: {e}"
            if msg not in SKIPPED:
                SKIPPED.append(msg)
                b.WARNINGS.append(msg)
    return p, built


def _sh(script):
    return subprocess.run(["bash", "-c", "set -e\nsource " + LO_ENV + "\n"
                           + script], cwd=str(HERE),
                          capture_output=True, text=True)


def render_part(tmp, chunk, name, pdfs, broken, depth=0):
    """Часть деки → PDF → снимки. Упала или не уложилась в таймаут — делим
    часть пополам и пробуем половины, а не ждём дольше."""
    f = tmp / f"{name}.pptx"
    saved = list(b.WARNINGS)                 # пересборка части не удваивает
    deck, built = build_deck(chunk)          # предупреждения
    deck.save(str(f))
    b.WARNINGS[:] = saved
    chunk = built or chunk                   # пропущенный слайд не должен
                                             # разворачивать деление части
    prof = f"/tmp/lo-v4-{name}"
    r = _sh(f"rm -rf {prof} && mkdir -p {prof}\n"
            f"timeout -k 5 {SOFF_T} soffice --headless "
            f"-env:UserInstallation=file://{prof} --convert-to pdf "
            f"--outdir {tmp.name} {tmp.name}/{f.name} >/dev/null 2>&1")
    pdf = f.with_suffix(".pdf")
    why = ""
    if r.returncode == 0 and pdf.exists():
        r2 = _sh(f"timeout -k 5 {TOPPM_T} pdftoppm -r 110 -png "
                 f"{tmp.name}/{pdf.name} {tmp.name}/{name}-p")
        pages = sorted(tmp.glob(f"{name}-p-*.png"))
        if len(pages) == len(chunk):
            for page, sid in zip(pages, chunk):
                page.rename(SNAPS / f"{sid}.png")
            pdfs.append(pdf)
            f.unlink(missing_ok=True)
            return
        for pg in pages:
            pg.unlink()
        pdf.unlink(missing_ok=True)
        why = (f"страниц {len(pages)} при {len(chunk)} слайдах "
               f"(pdftoppm код {r2.returncode})")
    else:
        why = "soffice код " + str(r.returncode) + (
            " — таймаут" if r.returncode in (124, 137) else "")
    f.unlink(missing_ok=True)
    if len(chunk) == 1 or depth >= SPLIT_MAX:
        broken.append(f"{chunk[0]}–{chunk[-1]} ({len(chunk)} сл.): {why}")
        return
    half = len(chunk) // 2
    render_part(tmp, chunk[:half], name + "a", pdfs, broken, depth + 1)
    render_part(tmp, chunk[half:], name + "b", pdfs, broken, depth + 1)


def render(sids):
    SNAPS.mkdir(parents=True, exist_ok=True)
    for f in SNAPS.glob("*.png"):
        f.unlink()
    tmp = HERE / "_render-v4"
    tmp.mkdir(parents=True, exist_ok=True)
    for f in tmp.iterdir():
        if f.is_file():
            f.unlink()
    pdfs, broken = [], []
    for i in range(0, len(sids), CHUNK):
        render_part(tmp, sids[i:i + CHUNK], f"part-{i // CHUNK + 1:02d}",
                    pdfs, broken)
    if pdfs:
        r = _sh(f"timeout -k 5 {UNITE_T} pdfunite "
                + " ".join(f"{tmp.name}/{x.name}" for x in pdfs)
                + f" {PDF.name}")
        if r.returncode != 0:
            broken.append(f"pdfunite код {r.returncode}: {r.stderr[:200]}")
    for x in tmp.glob("*.pptx"):
        x.unlink()
    return (sorted(SNAPS.glob("*.png"), key=lambda q: sid_key(q.stem)),
            broken)


def build_only(spec):
    """Точечная сверка глазами: собрать и переснять ТОЛЬКО перечисленные
    слайды. Остальная дека не трогается, сплошной рендер не запускается.

      python3 build_v4.py --only s14,s47,s101

    Это и есть санкционированный способ посмотреть на сборку глазами, пока
    рендер полной деки выключен: десяток слайдов LibreOffice берёт за
    секунды, и зависнуть ему не на чем."""
    want = [x.strip() for x in spec.replace(" ", ",").split(",") if x.strip()]
    if not want:
        print("--only: не названо ни одного слайда")
        return 1
    SNAPS.mkdir(parents=True, exist_ok=True)
    tmp = HERE / "_render-v4"
    tmp.mkdir(parents=True, exist_ok=True)
    pdfs, broken = [], []
    render_part(tmp, want, "only", pdfs, broken)
    for x in tmp.glob("only*.pdf"):
        x.unlink()
    done = [w for w in want if (SNAPS / f"{w}.png").exists()]
    print(f"переснято {len(done)} из {len(want)}: " + ", ".join(done))
    for w in b.WARNINGS:
        print("   ", w)
    for x in broken:
        print("!!! ", x)
    return 0


# ============================================================
# отчёт сборки: перечень слайдов, ждущих кадра, живёт ЗДЕСЬ, не на экране
# ============================================================
REPORT = HERE / "BUILD-V4.md"


_MD5 = {}


def file_md5(path):
    """Отпечаток файла кадра. Считается содержимое, а не имя: один и тот же
    снимок, сохранённый в каталоге активов дважды под разными именами, —
    такой же повтор, как один файл на двух слайдах."""
    p = Path(path)
    if str(p) in _MD5:
        return _MD5[str(p)]
    h = hashlib.md5()
    try:
        with p.open("rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        out = h.hexdigest()
    except Exception:                                # noqa: BLE001
        out = "нечитаем:" + p.name
    _MD5[str(p)] = out
    return out


def frame_reuse(sids):
    """Какой кадр на каких слайдах стоит — и не занят ли он соседом.

    Разделы круга 4 писались параллельно, по сессии на раздел, и о чужих
    кадрах не знали. Значит, ловить повтор обязана сборка: она одна видит
    всю деку сразу. Ревью нашло такие пары вручную (s03/s123, s04/s123a,
    s96a/s119a) — ручная находка здесь и означает, что проверки не хватало.

    Возвращает группы (отпечаток, имена файлов, [(слайд, раздел)], между
    разделами ли) для всего, что стоит больше чем на одном слайде. Повтор
    ВНУТРИ раздела часто осмыслен — это возврат к уже показанному кадру;
    повтор МЕЖДУ разделами почти всегда значит, что кадр занят соседом,
    и только он попадает в предупреждения.

    Слайды при этом не правятся: кому кадр остаётся — решение сессий
    разделов, а не сборщика."""
    groups = {}
    for sid in sids:
        try:
            md = b.load_slide_md(sid)
        except Exception:                            # noqa: BLE001
            continue
        for p in frames(md):
            g = groups.setdefault(file_md5(p), {"files": [], "slides": []})
            if p.name not in g["files"]:
                g["files"].append(p.name)
            row = (sid, block_of(sid))
            if row not in g["slides"]:
                g["slides"].append(row)
    out = []
    for h, g in groups.items():
        if len(g["slides"]) < 2:
            continue
        cross = len({k for _, k in g["slides"]}) > 1
        out.append((h, g["files"], g["slides"], cross))
        if cross:
            b.WARNINGS.append(
                "[кадр-повтор] " + ", ".join(g["files"]) + ": один кадр на "
                "слайдах разных разделов — "
                + " · ".join(f"{x} ({k})" for x, k in g["slides"]))
    out.sort(key=lambda x: (not x[3], -len(x[2])))
    return out


IMG_EXT = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tif", ".tiff", ".webp"}


def asset_dupes(sids):
    """Байт-в-байт одинаковые файлы в каталоге активов, под разными именами.

    `frame_reuse` видит только то, что УЖЕ стоит на слайдах, и пару, из
    которой использовано пока одно имя, пропускает. А это и есть ловушка:
    второе имя лежит в активах и ждёт, пока соседний раздел его выберет, —
    тогда тот же самый кадр окажется в двух разделах, и поймает это уже
    ревью, а не сборка. Поэтому содержимое сверяется по ВСЕМУ каталогу,
    а не только по занятым файлам.

    Возвращает (отпечаток, [файлы], {файл: [слайды]}) для каждой группы
    длиннее одного файла."""
    used = {}
    for sid in sids:
        try:
            md = b.load_slide_md(sid)
        except Exception:                            # noqa: BLE001
            continue
        for p in frames(md):
            used.setdefault(str(p), []).append(sid)
    groups = {}
    root = ROOT / "assets"
    if root.exists():
        for p in sorted(root.rglob("*")):
            if p.is_file() and p.suffix.lower() in IMG_EXT:
                groups.setdefault(file_md5(p), []).append(p)
    out = []
    for h, files in groups.items():
        if len(files) < 2:
            continue
        where = {p.name: used.get(str(p), []) for p in files}
        out.append((h, [p.name for p in files], where))
        if any(where.values()):
            b.WARNINGS.append(
                "[кадр-дубль] " + ", ".join(p.name for p in files)
                + ": один и тот же файл под разными именами; занято — "
                + "; ".join(f"{n}: {', '.join(v)}"
                            for n, v in where.items() if v))
    out.sort(key=lambda x: (not any(x[2].values()), x[1][0]))
    return out


def frame_state(sids):
    """По каждому слайду: кадры, задание на добычу, служебная оговорка."""
    have, waiting, quiet, notes = [], [], [], []
    for sid in sids:
        md = b.load_slide_md(sid)
        fr = frames(md)
        want = str(md.meta.get("media_needed") or "").strip()
        note = str(md.meta.get("media_note") or "").strip()
        if fr:
            have.append((sid, len(fr)))
        elif want:
            waiting.append((sid, block_of(sid), want))
        else:
            quiet.append(sid)
        if note:
            notes.append((sid, block_of(sid), note))
    return have, waiting, quiet, notes


def write_report(sids, have, waiting, quiet, notes, broken, npng,
                 rendered, reuse, dupes):
    """BUILD-V4.md — всё служебное: что собрано, где тесно, каких кадров
    нет. Это и есть готовое задание волне добычи."""
    kinds = Counter(w.split("]")[0] + "]" for w in b.WARNINGS)
    per_block = Counter()
    for w in b.WARNINGS:
        m = re.search(r"\] (s\d+[a-z]*)", w)
        if m:
            per_block[block_of(m.group(1))] += 1
    two = sum(1 for _, n in have if n > 1)
    L = []
    A = L.append
    A("# Сборка деки круга 4 Лекции 6 — отчёт\n")
    A("Собрано `build_v4.py`. Источник видимого текста — `slides-v4/`; "
      "сборщик их не правит.\n")
    A("## Что собрано\n")
    A(f"- слайдов: **{len(sids)}**")
    A(f"- PPTX: `{OUT.name}`"
      + (f" ({OUT.stat().st_size / 1e6:.1f} МБ)" if OUT.exists() else ""))
    if rendered:
        A(f"- PDF: `{PDF.name}`"
          + (f" ({PDF.stat().st_size / 1e6:.1f} МБ)" if PDF.exists() else
             " — **не собран**"))
        A(f"- снимков: {npng} из {len(sids)} в `{SNAPS.name}/`")
    else:
        A("- PDF и PNG — **в этом круге не собирались**")
    A(f"- кадр вставлен: **{len(have)}** слайдов (из них два кадра — {two})")
    A(f"- кадра нет, заявлен полем `media_needed`: **{len(waiting)}**")
    A(f"- кадра нет и не заявлен (так задумано): **{len(quiet)}**\n")
    A("")
    if not rendered:
        A("### Рендера в этом круге нет\n")
        A("Решение владельца 2026-10-08: «давай пока без pdf и png, "
          "отладимся на pptx». `python3 build_v4.py` теперь собирает только "
          "PPTX; сплошной рендер остался за явным флагом `--render`.\n")
        A("Причина, помимо указания: `soffice --convert-to pdf` на этой деке "
          "за сутки дважды положил машину — зависание на 38 минут с 1,2 ГБ и "
          "соседними процессами, затянутыми в ту же cgroup, затем падения с "
          "кодом 255 (`notes/mcp-limitations.md` [#223-6]). Убрав рендер из "
          "обычного прогона, мы убрали и этот риск.\n")
        A("**Что от этого НЕ пострадало:** предупреждения `[высота]` и "
          "`[кегль]` считаются при сборке PPTX настоящими метриками "
          "Liberation Sans и от рендера не зависят — отладка раскладок идёт "
          "без него. Посмотреть глазами на два-три слайда можно точечно: "
          "`python3 build_v4.py --only s14,s101` собирает и снимает только "
          "их.\n")
        if npng:
            A(f"В `{SNAPS.name}/` лежат {npng} снимков, а рядом "
              f"`{PDF.name}` — от проверочного прогона с `--render`, которым "
              "эта правка сверялась глазами, и от точечных пересъёмок "
              "`--only`. **Это снимки прежних сборок, не последней**: "
              "слайды с тех пор правились. Пересчитывать их заново не надо "
              "— нужен один слайд, его снимает `--only`.\n")
    if broken:
        A("### Рендер прошёл не полностью\n")
        for x in broken:
            A(f"- {x}")
        A("")
    if SKIPPED:
        A("### Слайды, которые собрать не удалось\n")
        for x in SKIPPED:
            A(f"- {x}")
        A("\nЧаще всего это файл слайда, переименованный в соседней сессии "
          "посреди прогона. Дека собирается без него; номер страницы при "
          "этом сдвигается — снимки таких частей переснять после того, как "
          "правка слайдов закончится.\n")
    if NO_FILE:
        A("### Заявленный кадр есть во фронтматтере, файла на диске нет\n")
        for x in NO_FILE:
            A(f"- {x}")
        A("\nТакой слайд собран КАК СЛАЙД БЕЗ КАДРА — надписи «файла нет» "
          "на экране не появляется.\n")
    A("## Предупреждения раскладки\n")
    A(f"Всего **{len(b.WARNINGS)}** на {len(sids)} слайдов: "
      + (", ".join(f"`{k}` {v}" for k, v in sorted(kinds.items()))
         or "нет") + ".\n")
    A("`[высота]` — текст не влезает даже на нижнем кегле (блокирующее). "
      "`[кегль]` — тело ужалось ниже читаемого с задних рядов. "
      "`[столбец]` — столбец таблицы уже самого длинного слова в нём, и "
      "слово будет разорвано переносом посреди корня: ширины столбцов "
      "подбираются по содержимому и кегль таблицы снижается до "
      f"{TBL_FLOOR:.0f} пт, лишь бы этого не случилось, — предупреждение "
      "значит, что не хватило и этого. "
      "`[кадр]` — кадру досталось меньше "
      f"{MIN_IMG_W:.2f}\" ширины. `[подвал]` — подвал ужался ниже "
      f"{FOOT_MIN_PT:.0f} пт. `[кадр-повтор]` — один и тот же кадр стоит на "
      "слайдах разных разделов. `[кадр-дубль]` — один файл лежит в активах "
      "под двумя именами. `[файлы]` — два файла на один номер слайда, "
      "в деку пошёл один. `[слайд]` — слайд собрать не удалось.\n")
    if per_block:
        A("| раздел | предупреждений |")
        A("|---|---|")
        for name, n in sorted(per_block.items(), key=lambda kv: -kv[1]):
            A(f"| {name} | {n} |")
        A("")
    if b.WARNINGS:
        A("Полный перечень:\n")
        for w in b.WARNINGS:
            A(f"- {w}")
        A("")
    A("## Слайды, ждущие кадра — задание волне добычи\n")
    A(f"**{len(waiting)}** слайдов. На экране об этом НЕТ НИ СЛОВА: тело "
      "слайда занимает ширину, которую освободил отсутствующий кадр, место "
      "под кадр остаётся пустым. Появился `media:` во фронтматтере — "
      "раскладка сужает тело сама, текст слайда править не нужно.\n")
    cur = None
    for sid, blk, want in waiting:
        if blk != cur:
            cur = blk
            A(f"\n### {blk}\n")
        A(f"- **{sid}** — {want}")
    A("")
    if quiet:
        A("## Слайды без кадра по замыслу\n")
        A("Ни `media`, ни `media_needed` — таблицы, слайды на числах, "
          "двухколонные разборы. Добывать для них нечего.\n")
        A(", ".join(f"`{s}`" for s in quiet) + "\n")
    if notes:
        A("## `media_note` — что кадр доказывает, а что нет\n")
        A(f"**{len(notes)}** слайдов. **На экран не выводится**: это "
          "служебная оговорка о доказательной силе кадра, адресованная не "
          "залу, а тому, кто кадр подбирал и проверял. Строки длиной в "
          "абзац; под кадром в колонке 4,45\" любая из них стала бы тем "
          "самым артефактом, из-за которого эта сборка переделана.\n")
        for sid, blk, note in notes:
            A(f"- **{sid}** ({blk}) — {note}")
        A("")
    A("## Один кадр на нескольких слайдах\n")
    if not reuse:
        A("Таких нет: каждый кадр стоит ровно на одном слайде.\n")
    else:
        cross = [x for x in reuse if x[3]]
        same = [x for x in reuse if not x[3]]
        A(f"Кадров, стоящих больше чем на одном слайде: **{len(reuse)}** — "
          f"между разделами **{len(cross)}**, внутри одного раздела "
          f"{len(same)}.\n")
        A("Разделы писались параллельно и о чужих кадрах не знали, поэтому "
          "ловит это сборка: она одна видит всю деку сразу. Сверяется "
          "СОДЕРЖИМОЕ файла, а не имя, — один снимок, лежащий в активах "
          "дважды под разными именами, это тот же повтор. **Слайды не "
          "правлены**: кому кадр остаётся, решают сессии разделов.\n")
        if cross:
            A("### Между разделами — почти всегда ошибка\n")
            A("Кадр занят соседним разделом. Здесь же он попадает в "
              "предупреждения как `[кадр-повтор]`.\n")
            for _, files, slides, _c in cross:
                A(f"- `{'` = `'.join(files)}` — "
                  + " · ".join(f"**{x}** ({k})" for x, k in slides))
            A("")
        if same:
            A("### Внутри одного раздела — часто осмысленный возврат\n")
            A("Повтор кадра внутри своего раздела обычно намеренный: к уже "
              "показанному кадру возвращаются. Проверить стоит, но ошибкой "
              "это не считается.\n")
            for _, files, slides, _c in same:
                A(f"- `{'` = `'.join(files)}` — "
                  + ", ".join(x for x, _k in slides)
                  + f" ({slides[0][1]})")
            A("")
    A("### Один файл под двумя именами\n")
    if not dupes:
        A("В каталоге активов таких нет: все файлы различны по "
          "содержимому.\n")
    else:
        live = [x for x in dupes if any(x[2].values())]
        A(f"Групп байт-в-байт одинаковых файлов: **{len(dupes)}** (из них "
          f"занятых слайдами — {len(live)}). Сверяется весь каталог "
          "`assets/`, а не только занятые файлы: пара, из которой "
          "использовано пока одно имя, — ловушка на будущее. Второе имя "
          "лежит и ждёт, пока соседний раздел его выберет; тогда тот же "
          "кадр окажется в двух разделах. Лишнее имя стоит убрать "
          "независимо от того, какой слайд оставит кадр.\n")
        for h, files, where in dupes:
            tail = "; ".join(f"`{n}` → {', '.join(v)}"
                             for n, v in where.items() if v) or "не занят"
            A(f"- отпечаток `{h[:12]}` — " + ", ".join(f"`{x}`" for x in files)
              + f" — {tail}")
        A("")
    A("## Как разложены кадры\n")
    A(f"- **колонка справа** (4,45\") — кадр обычной пропорции;")
    A(f"- **полоса поперёк слайда под текстом** — кадр шире "
      f"{RIBBON_AR:.0f}:1 либо заявленный полем `media_span`. Пропорция "
      "файла решает сама: лента 1920×192 в боковой колонке давала полоску "
      "в треть дюйма посреди пустой высокой рамки;")
    A("- **`media_2`, два кадра** — в колонке друг под другом, высоты "
      "делятся по пропорциям самих кадров, а не пополам (при ровном делении "
      "портрет схлопывался в миниатюру 1,04\" шириной); если хоть один из "
      "двух — лента, пара уходит полосой под текст и встаёт рядом по "
      "половине ширины;")
    A(f"- **подпись** — не больше {CAP_MAX_ROWS} строк под кадром, своя у "
      "каждого из двух кадров. Подпись, которой нужно больше, ИЛИ подпись, "
      f"которая сжала бы кадр ниже {MIN_IMG_W:.2f}\", целиком уходит в "
      "подвал на всю ширину слайда: место кадра важнее.\n")
    A("## Чем эта сборка проще настоящей\n")
    A("1. Раскладка одна на все содержательные слайды: заголовок, золотая "
      "черта, тело одним потоком, кадр справа или полосой под текстом, "
      "подвал с источником. Карточек, чипов, стрелок, иконок и числовых "
      "плиток нет.")
    A("2. Кегль один на всё тело слайда — наибольший, при котором тело "
      "влезает. Единственное послабление — таблица: она на полпункта "
      "мельче тела, а если при этом кегле столбец оказывается уже самого "
      "длинного слова в нём, мельче ещё, но не больше чем на "
      f"{TBL_DROP:.0f} пт — дальше вниз идёт и тело.")
    A("3. Полосы-указателя (`nav_bar`) нет: она привязана к прежнему "
      "делению на девять шагов, у круга 4 деление другое.")
    A("4. Рендера в обычном прогоне нет (см. выше). По флагу `--render` он "
      f"идёт частями по {CHUNK} слайдов, каждый внешний вызов под `timeout` "
      f"({SOFF_T} с на часть), а часть, которая не уложилась или упала, "
      "делится пополам — ожидание не растёт никогда. Полную деку LibreOffice "
      "не берёт ни при каких таймаутах.\n")
    REPORT.write_text("\n".join(L), encoding="utf-8")


def main():
    if "--only" in sys.argv:
        return build_only(sys.argv[sys.argv.index("--only") + 1])
    sids = all_sids()
    deck, built = build_deck(sids)
    deck.save(str(OUT))
    sids = built or sids
    print(f"собрано слайдов: {len(sids)}   файл: {OUT}")

    have, waiting, quiet, notes = frame_state(sids)
    reuse = frame_reuse(sids)
    dupes = asset_dupes(sids)
    print(f"кадр есть: {len(have)} · кадра нет, заявлен: {len(waiting)} · "
          f"кадра нет и не заявлен: {len(quiet)}")
    _x = sum(1 for r in reuse if r[3])
    print(f"кадр на нескольких слайдах: {len(reuse)} "
          f"(между разделами {_x}, внутри раздела {len(reuse) - _x})")
    _d = sum(1 for d in dupes if any(d[2].values()))
    print(f"один файл под разными именами: групп {len(dupes)}, "
          f"занятых слайдами {_d}")
    if NO_FILE:
        print("\n!!! ЗАЯВЛЕН КАДР, ФАЙЛА НЕТ:")
        for m in NO_FILE:
            print("   ", m)
    if b.MISSING_MEDIA:
        print("\n!!! ОТСУТСТВУЮЩЕЕ МЕДИА:")
        for m in b.MISSING_MEDIA:
            print("   ", m)

    kinds = Counter(w.split("]")[0] + "]" for w in b.WARNINGS)
    print(f"\nпредупреждения раскладки ({len(b.WARNINGS)}): "
          + (", ".join(f"{k} {v}" for k, v in sorted(kinds.items()))
             or "нет"))
    for w in b.WARNINGS:
        print("   ", w)
    print(f"PPTX: {OUT} ({OUT.stat().st_size / 1e6:.1f} МБ)")

    pngs, broken = [], []
    rendered = "--render" in sys.argv
    if rendered:
        pngs, broken = render(sids)
        print(f"снимков: {len(pngs)} из {len(sids)}  в {SNAPS}")
        if PDF.exists():
            print(f"PDF: {PDF} ({PDF.stat().st_size / 1e6:.1f} МБ)")
        if broken:
            print("!!! рендер прошёл не полностью:")
            for x in broken:
                print("   ", x)
    if not rendered:
        pngs = sorted(SNAPS.glob("*.png"))        # от прежнего прогона
    write_report(sids, have, waiting, quiet, notes, broken, len(pngs),
                 rendered, reuse, dupes)
    print(f"отчёт: {REPORT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
