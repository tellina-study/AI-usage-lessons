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
  media · media_2 · media_span · media_needed · layout · type · source

Запуск:
  python3 build_v4.py              — PPTX + PDF + PNG
  python3 build_v4.py --no-render  — только PPTX
"""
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
BODY_TOP, BODY_BOT = 1.34, 7.08
BODY_H = BODY_BOT - BODY_TOP                        # 5.78"
FOOT_Y, FOOT_H = 7.12, 0.32
MEDIA_W = 4.45
GAP_COL = 0.25
COL_GAP = 0.40                                      # между колонками тела
GAP = pr.GAP_BLOCK                                  # просвет между блоками
NARROW_W = 10.40                                    # тело без кадра и без
                                                    # заявленной раскладки:
                                                    # 121 знак в строке из
                                                    # зала не читается
SPAN_MAX_H = 2.90                                   # предел кадра-ленты
SHOW_SOURCE = True                                  # строка `source` из
                                                    # фронтматтера в подвале.
                                                    # На слайдах, где работа
                                                    # названа в самом теле,
                                                    # это повтор — выключается
                                                    # здесь одной правкой.
HI = 17.0                                           # верхний кегль тела

_ITALIC = re.compile(r"^\*(?!\*)(.+?)\*$")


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
    heading, blocks, caps = None, [], []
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
            caps.append(_ITALIC.match(ln).group(1).strip())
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
    return heading, blocks, caps


# ============================================================
# измерение и поток
# ============================================================

def block_h(kind, val, size, w):
    if kind == "table":
        _, hs, _ = pr.table_geom(val, max(8.0, size - 0.5), w)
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
        if blocks_h(blocks, f, w) <= h:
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
            cy += pr.draw_table(s, x, cy, val, max(8.0, size - 0.5), w,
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


def split_two(blocks, size, w):
    """Где разрезать тело на две колонки: там, где высокая колонка ниже.

    Разрез сразу ПОСЛЕ подзаголовка запрещён: на s102 он оставил вопрос
    «Что от этого стало с работой?» внизу левой колонки, а ответ на него —
    вверху правой."""
    hs = [block_h(k, v, size, w) for k, v in blocks]
    best = (None, 1)
    for i in range(1, len(blocks)):
        if is_head(*blocks[i - 1]):
            continue
        a = sum(hs[:i]) + GAP * (i - 1)
        c = sum(hs[i:]) + GAP * (len(hs) - i - 1)
        d = max(a, c)
        if best[0] is None or d < best[0]:
            best = (d, i)
    return best[1] if best[0] is not None else max(1, len(blocks) // 2)


def two_columns(s, blocks, x, y, w, h, tag):
    cw = (w - COL_GAP) / 2
    f, i = HI, max(1, len(blocks) // 2)
    while f > pr.FLOOR:
        i = split_two(blocks, f, cw)
        if (blocks_h(blocks[:i], f, cw) <= h
                and blocks_h(blocks[i:], f, cw) <= h):
            break
        f -= 0.5
    if f <= pr.FLOOR:
        i = split_two(blocks, pr.FLOOR, cw)
        over = max(blocks_h(blocks[:i], pr.FLOOR, cw),
                   blocks_h(blocks[i:], pr.FLOOR, cw))
        b.WARNINGS.append(
            f"[высота] {tag}: две колонки не влезают даже при "
            f"{pr.FLOOR:.1f} пт — {over:.2f}\" против {h:.2f}\"")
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

def span_box(path):
    """Размер кадра-ленты: поперёк слайда под текстом. Лента 3054×230 в
    боковой колонке занимает полосу в дюйм и роняет свой текст до 6 пт."""
    p = norm_image(path)
    try:
        with Image.open(p) as im:
            iw, ih = im.size
        ratio = ih / iw
    except Exception:                                # noqa: BLE001
        return FULL_W, 1.40
    pad, cap_h = 0.18, 0.40
    w = FULL_W
    h = w * ratio + 2 * pad + cap_h
    if h > SPAN_MAX_H:
        h = SPAN_MAX_H
        w = (h - 2 * pad - cap_h) / ratio
    return w, h


def media_box(s, x, y, w, h, image, cap, tag, pad=0.18, max_cap=3):
    """Кадр в рамке-мотиве, который НИКОГДА не вылезает за отведённое место.

    `media_panel` из `build_lec06_p1.py` подгоняет рамку под пропорции кадра
    сходящимся счётом, и на узкой колонке с длинной подписью счёт расходится:
    на s14 (два кадра в колонке, подпись в две работы) нижняя рамка уехала
    за край слайда и легла поверх подвала. Поэтому здесь свой расчёт с
    жёстким зажимом по высоте, а подпись, которой нужно больше трёх строк,
    уходит в подвал целиком вместо того, чтобы рвать раскладку.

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
    cap_h, iw_in, ih_in = (0.30 if cap else 0.0), w - 2 * pad, 0.0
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
        new = 0.30 * rows + 0.06
        if abs(new - cap_h) < 0.02:
            break
        cap_h = new
    ph = ih_in + 2 * pad + cap_h
    if ph > h:                                       # зажим: место главнее
        k = max(0.0, h - 2 * pad - cap_h) / max(ih_in, 0.01)
        iw_in, ih_in, ph = iw_in * k, ih_in * k, h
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


def media_column(s, md, caps, x, y, w, h, tag):
    """Колонка кадра: один кадр или два (`media_2`) друг под другом.
    Подпись каждого — своя: первая строка курсива первому, вторая второму."""
    second = str(md.meta.get("media_2") or "").strip()
    if second:
        gap = 0.18
        hh = (h - gap) / 2
        a = media_box(s, x, y, w, hh, md.media,
                      caps[0] if caps else None, f"{tag}/кадр1")
        c = media_box(s, x, y + hh + gap, w, hh, ROOT / second,
                      caps[1] if len(caps) > 1 else None, f"{tag}/кадр2")
        used = min(2, len(caps))
        return [x for x in (a, c) if x] + [b.plain(z) for z in caps[used:]]
    a = media_box(s, x, y, w, h, md.media, caps[0] if caps else None,
                  f"{tag}/кадр")
    return ([a] if a else []) + [b.plain(z) for z in caps[1:]]


def hole(s, x, y, w, h, md, tag):
    """Дыра на месте кадра — видимая. Слайд без кадра обязан выглядеть
    слайдом без кадра: иначе плотность врёт и дыру никто не закроет."""
    b.ocean_box(s, x, y, w, h, fill=b.SURFACE, stroke=b.OUTLINE)
    b.rect(s, x + 0.22, y + 0.22, w - 0.44, 0.30, b.GOLD_TINT,
           stroke=b.GOLD, stroke_pt=1.2, radius=True, radius_adj=0.22)
    b.text_box(s, x + 0.30, y + 0.24, w - 0.60, 0.26, "КАДРА НЕТ",
               size=11.5, bold=True, color=b.DEEP, align=PP_ALIGN.CENTER)
    want = str(md.meta.get("media_needed") or "").strip()
    txt = "искать: " + want if want else "кадр не заявлен"
    tw, th = w - 0.60, h - 0.95
    sz = b.fit_size(txt, tw, th, hi=13.0, lo=8.0, line_spacing=1.20,
                    floor=7.5)
    b.text_box(s, x + 0.30, y + 0.66, tw, th, txt, size=sz, italic=True,
               color=b.SLATE, line_spacing=1.20, align=PP_ALIGN.CENTER)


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
    sz = b.fit_size(txt, FULL_W, FOOT_H, hi=9.5, lo=7.0, line_spacing=1.10,
                    floor=6.5)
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
    has_media = md.media is not None
    span = bool(str(md.meta.get("media_span") or "").strip()) and has_media
    gap_hole = (not has_media) and bool(
        str(md.meta.get("media_needed") or "").strip())
    has_table = any(k == "table" for k, _ in blocks)

    bh, tw = BODY_H, FULL_W
    if span:
        _, sh = span_box(md.media)
        bh = BODY_H - sh - 0.18
    elif has_media or gap_hole:
        tw = FULL_W - MEDIA_W - GAP_COL
    elif not (two or wide or has_table):
        tw = NARROW_W

    if not blocks:
        b.WARNINGS.append(f"[тело] {sid}: видимого текста нет")
    elif two:
        two_columns(s, blocks, MARGIN_X, BODY_TOP, tw, bh, sid)
    else:
        size = fit_blocks(blocks, tw, bh, tag=sid)
        flow(s, blocks, MARGIN_X, BODY_TOP, tw, size, sid)

    spill = [b.plain(c) for c in caps]
    if span:
        sw, sh = span_box(md.media)
        one = media_box(s, MARGIN_X + (FULL_W - sw) / 2, BODY_BOT - sh, sw,
                        sh, md.media, caps[0] if caps else None,
                        f"{sid}/лента")
        spill = ([one] if one else []) + [b.plain(c) for c in caps[1:]]
    elif has_media:
        spill = media_column(s, md, caps, MARGIN_X + tw + GAP_COL, BODY_TOP,
                             MEDIA_W, BODY_H, sid)
    elif gap_hole:
        hole(s, MARGIN_X + tw + GAP_COL, BODY_TOP, MEDIA_W, BODY_H, md, sid)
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
    has_media = md.media is not None
    gap_hole = (not has_media) and bool(
        str(md.meta.get("media_needed") or "").strip())
    tw = (FULL_W - MEDIA_W - GAP_COL) if (has_media or gap_hole) else FULL_W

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
    spill = [b.plain(c) for c in caps]
    if has_media:
        spill = media_column(s, md, caps, b.SLIDE_W - MARGIN_X - MEDIA_W,
                             0.62, MEDIA_W, 6.22, sid)
    elif gap_hole:
        hole(s, b.SLIDE_W - MARGIN_X - MEDIA_W, 0.62, MEDIA_W, 6.22, md, sid)
    footer(s, md, spill)
    b.speaker_notes(s, md.notes)
    return s


def cover(p, sid):
    """Обложка: название лекции слева, кадр-герой полосой справа."""
    md = b.load_slide_md(sid)
    _, blocks, caps = parse_body(sid)
    s = b.blank(p)
    b.set_bg(s, b.WHITE)
    hx, hw = 7.733, 5.60
    if md.media is not None:
        b.add_image_cover(s, md.media, hx, 0, hw, b.SLIDE_H,
                          tag=f"{sid}/герой")
        if caps:
            b.rect(s, hx, 6.72, hw, 0.78, b.DEEP)
            b.text_box(s, hx + 0.25, 6.90, hw - 0.50, 0.42,
                       b.plain(caps[0]), size=12.5, italic=True,
                       color=b.WHITE, align=PP_ALIGN.CENTER)
    else:
        hole(s, hx, 0.55, hw - 0.30, b.SLIDE_H - 1.10, md, sid)
    b.rect(s, hx - 0.06, 0, 0.06, b.SLIDE_H, b.TEAL)

    first = b.plain(blocks[0][1]) if blocks else md.title
    over, _, name = first.partition(".")
    b.text_box(s, 0.70, 0.80, 6.60, 0.40, over.strip().upper(), size=18,
               bold=True, color=b.TEAL, tag=f"{sid}/надзаголовок")
    b.rect(s, 0.72, 1.28, 0.80, 0.055, b.TEAL)
    b.title(s, (name or md.title).strip(), x=0.70, y=1.70, w=6.70, h=2.30,
            size=30, lo=20.0, tag=f"{sid}/заголовок")
    rest = blocks[1:]
    if rest:
        b.rect(s, 0.72, 4.20, 0.06, 2.30, b.OUTLINE)
        size = fit_blocks(rest, 6.35, 2.30, tag=f"{sid}/текст", hi=17.5)
        flow(s, rest, 0.98, 4.20, 6.35, size, f"{sid}/текст")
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
    sids = sorted({f.name.split("-")[0]
                   for f in b.SLIDES_DIR.glob("s*.md")}, key=sid_key)
    for sid in sids:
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
# рендер: по частям, а не одним куском
# ============================================================
# Одним файлом не выходит: LibreOffice падает на деке целиком (239 слайдов,
# 41 МБ) — `--convert-to pdf` крутится около десяти минут и возвращает 255,
# оставив в профиле каталог `crash`. Проверено дважды. Поэтому дека
# пересобирается частями по CHUNK слайдов, каждая часть переводится в PDF
# своим вызовом soffice (падение одной части видно и не уносит остальные),
# части сшиваются `pdfunite`. Снимки снимаются с каждой части и сразу
# получают имя своего слайда.
CHUNK = 30


def build_deck(sids):
    """Дека из перечисленных слайдов. Предупреждения пишутся как обычно."""
    p = b.setup_pres()
    for sid in sids:
        md = b.load_slide_md(sid)
        t = str(md.meta.get("type") or "")
        if t == "cover":
            cover(p, sid)
        elif t == "divider":
            divider(p, sid)
        else:
            content(p, sid)
    return p


def _sh(script):
    return subprocess.run(["bash", "-c", "set -e\nsource " + LO_ENV + "\n"
                           + script], cwd=str(HERE),
                          capture_output=True, text=True)


def render(sids):
    SNAPS.mkdir(parents=True, exist_ok=True)
    for f in SNAPS.glob("*.png"):
        f.unlink()
    tmp = HERE / "_render-v4"
    if tmp.exists():
        for f in tmp.iterdir():
            f.unlink()
    tmp.mkdir(parents=True, exist_ok=True)

    parts = []
    saved = list(b.WARNINGS)                 # пересборка частей не удваивает
    for i in range(0, len(sids), CHUNK):     # предупреждения
        chunk = sids[i:i + CHUNK]
        f = tmp / f"part-{i // CHUNK + 1:02d}.pptx"
        build_deck(chunk).save(str(f))
        parts.append((f, chunk))
    b.WARNINGS[:] = saved

    pdfs, broken = [], []
    for f, chunk in parts:
        prof = f"/tmp/lo-v4-{f.stem}"
        r = _sh(f"rm -rf {prof} && mkdir -p {prof}\n"
                f"soffice --headless -env:UserInstallation=file://{prof} "
                f"--convert-to pdf --outdir {tmp.name} {tmp.name}/{f.name} "
                f">/dev/null 2>&1")
        pdf = f.with_suffix(".pdf")
        if r.returncode != 0 or not pdf.exists():
            broken.append(f"{f.name} ({chunk[0]}–{chunk[-1]}): "
                          f"soffice код {r.returncode}")
            continue
        r2 = _sh(f"pdftoppm -r 110 -png {tmp.name}/{pdf.name} "
                 f"{tmp.name}/{f.stem}-p")
        pages = sorted(tmp.glob(f"{f.stem}-p-*.png"))
        if len(pages) != len(chunk):
            broken.append(f"{f.name}: страниц {len(pages)}, слайдов "
                          f"{len(chunk)} — снимки не переназначены "
                          f"(pdftoppm код {r2.returncode})")
            continue
        for page, sid in zip(pages, chunk):
            page.rename(SNAPS / f"{sid}.png")
        pdfs.append(pdf)

    if pdfs:
        r = _sh("pdfunite " + " ".join(f"{tmp.name}/{x.name}" for x in pdfs)
                + f" {PDF.name}")
        if r.returncode != 0:
            broken.append(f"pdfunite код {r.returncode}: {r.stderr[:200]}")
    for x in tmp.glob("*.pptx"):
        x.unlink()
    return sorted(SNAPS.glob("*.png")), broken


# ============================================================

def main():
    sids = all_sids()
    build_deck(sids).save(str(OUT))
    print(f"собрано слайдов: {len(sids)}   файл: {OUT}")

    # состояние кадров
    with_media = [s for s in sids if b.load_slide_md(s).media is not None]
    holes = [s for s in sids
             if b.load_slide_md(s).media is None
             and str(b.load_slide_md(s).meta.get("media_needed") or "").strip()]
    none_at_all = [s for s in sids if s not in with_media and s not in holes]
    print(f"кадр есть: {len(with_media)} · "
          f"кадра нет, заявлен: {len(holes)} · "
          f"кадра нет и не заявлен: {len(none_at_all)}")

    if b.MISSING_MEDIA:
        print("\n!!! ОТСУТСТВУЮЩЕЕ МЕДИА:")
        for m in b.MISSING_MEDIA:
            print("   ", m)

    kinds = Counter(w.split("]")[0] + "]" for w in b.WARNINGS)
    print(f"\nпредупреждения раскладки ({len(b.WARNINGS)}): "
          + (", ".join(f"{k} {v}" for k, v in sorted(kinds.items()))
             or "нет"))
    per_block = Counter()
    for w in b.WARNINGS:
        m = re.search(r"\] (s\d+[a-z]*)", w)
        if m:
            per_block[block_of(m.group(1))] += 1
    for name, n in sorted(per_block.items(),
                          key=lambda kv: -kv[1]):
        print(f"    {name}: {n}")
    for w in b.WARNINGS:
        print("   ", w)

    print(f"PPTX: {OUT} ({OUT.stat().st_size / 1e6:.1f} МБ)")
    if "--no-render" not in sys.argv:
        pngs, broken = render(sids)
        print(f"снимков: {len(pngs)} из {len(sids)}  в {SNAPS}")
        if PDF.exists():
            print(f"PDF: {PDF} ({PDF.stat().st_size / 1e6:.1f} МБ)")
        if broken:
            print("!!! рендер прошёл не полностью:")
            for x in broken:
                print("   ", x)
    return 0


if __name__ == "__main__":
    sys.exit(main())
