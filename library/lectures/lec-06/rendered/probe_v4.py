#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ПРОБА круга 4: влезает ли текст новых слайдов на экран.

Issue #223. Отдельный файл: действующие сборщики `build_lec06_p1.py` /
`build_lec06_p2.py` и каталог `slides/` не трогаются вовсе.

Зачем. Круг 4 написан без каркаса. Замер `check_slide_density.py` даёт
медиану ~21 оценочной строки против 6 у прежней деки и максимум 33. Жёсткий
предел «3–5 строк» снят владельцем; остался физический: текст не должен
наезжать сам на себя при рендере. Проверить его нечем, пока нет раскладок.
Эта проба собирает шесть слайдов разной тяжести настоящими приёмами деки и
даёт на них посмотреть глазами.

Чем проба ОТЛИЧАЕТСЯ от настоящего сборщика (сказано здесь, чтобы отчёт не
выглядел прочнее, чем он есть):

1. **Раскладка одна на всех, а не своя у каждого слайда.** Настоящая дека
   раскладывает каждый слайд руками: карточки, колонки, чипы, стрелки,
   числовые плитки. Проба раскладывает текст одним потоком в одну колонку
   (с кадром справа, если кадр есть). Поток — самая щадящая раскладка из
   возможных: у него нет внутренних рамок, в которые текст упирается. Если
   текст не влезает ДАЖЕ в поток, в карточках он не влезет тем более.
   Обратное неверно: слайд, прошедший пробу, может сломаться в карточках.
2. **Кегль один на всё тело слайда.** Подбирается наибольший, при котором
   тело целиком укладывается в отведённую высоту. Настоящий сборщик даёт
   каждому блоку свой кегль; это косметика, на вопрос «влезает ли» она
   влияет слабо.
3. **Дивайдер без полосы-указателя** (`nav_bar` прежней деки привязан к
   старому делению на девять шагов; у круга 4 деление другое).
4. **Иконок, стрелок и числовых плиток нет.** Они отнимают место; проба их
   не ставит, то есть даёт тексту больше места, чем будет на самом деле.

Все низкоуровневые приёмы — измерение текста настоящими метриками Liberation
Sans, подбор кегля, мотив-рамка, вписывание кадра, предупреждения `[высота]`
и `[кегль]` — взяты из `build_lec06_p1.py` импортом, а не переписаны.

Запуск:  python3 probe_v4.py   →  rendered/probe_v4.pptx
"""
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                       # library/lectures/lec-06

# ── приёмы настоящего сборщика берём импортом ────────────────────────────
_spec = importlib.util.spec_from_file_location("lec06p1", HERE / "build_lec06_p1.py")
b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(b)

# источник слайдов переводим на круг 4
b.SLIDES_DIR = ROOT / "slides-v4"
b._MD_CACHE.clear()

from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

OUT = HERE / "probe_v4.pptx"

# холст и поля
MARGIN_X = 0.55
FULL_W = b.SLIDE_W - 2 * MARGIN_X          # 12.23"
BODY_TOP = 1.30
BODY_BOT = 7.12
BODY_H = BODY_BOT - BODY_TOP               # 5.82"
MEDIA_W = 4.55                             # колонка кадра
GAP_COL = 0.25
GAP_BLOCK = 0.16                           # просвет между блоками
LS = 1.24                                  # межстрочный
READABLE = 13.0                            # ниже — «с задних рядов не читается»
FLOOR = 8.0                                # ниже не опускаемся: будет вылет


# ============================================================
# измерение
# ============================================================

def blk_kind(text):
    if text.startswith(">"):
        return "quote"
    if text.startswith("- ") or text.startswith("* "):
        return "bullet"
    return "para"


def blk_text(text):
    t = text
    if t.startswith(">"):
        t = "\n".join(l.lstrip("> ").rstrip() for l in t.split("\n"))
    return t


def blk_width(kind, w):
    return w - 0.42 if kind in ("quote", "bullet") else w


def para_h(text, size, w):
    """Высота абзаца теми же метриками, что у настоящего сборщика."""
    bold = "**" in text
    flat = b.plain(blk_text(text))
    # мерим по акцентному кеглю: жирное на полпункта крупнее (#223-10)
    return b._est_height(flat, size + (0.5 if bold else 0.0), w, LS, bold)


def table_geom(table, size, w):
    """Ширины колонок и высоты строк таблицы при данном кегле."""
    ncol = max(len(r) for r in table)
    rows = [r + [""] * (ncol - len(r)) for r in table]
    raw = [max(b.text_w(b.plain(r[j]), size, True) for r in rows)
           for j in range(ncol)]
    tot = sum(raw) or 1.0
    pad = 0.44
    avail = w - ncol * pad
    widths = [max(0.9, avail * x / tot) + pad for x in raw]
    scale = w / sum(widths)
    widths = [x * scale for x in widths]
    heights = []
    for r in rows:
        n = max(b.n_lines(b.plain(c), size, widths[j] - pad, True)
                for j, c in enumerate(r))
        heights.append(max(0.40, n * size * 1.16 * b.LH / 72.0 * b.SAFE + 0.18))
    return widths, heights, rows


def body_height(blocks, table, size, w):
    h = 0.0
    n = 0
    for t in blocks:
        h += para_h(t, size, blk_width(blk_kind(t), w))
        n += 1
    if table:
        _, hs, _ = table_geom(table, size - 0.5, w)
        h += sum(hs)
        n += 1
    return h + GAP_BLOCK * max(0, n - 1)


def fit_body(blocks, table, w, h, *, hi=17.0, tag=""):
    """Наибольший кегль, при котором всё тело слайда влезает в w × h."""
    f = hi
    while f > FLOOR:
        if body_height(blocks, table, f, w) <= h:
            break
        f -= 0.5
    if f <= FLOOR:
        over = body_height(blocks, table, FLOOR, w)
        b.WARNINGS.append(
            f"[высота] {tag}: не влезает даже при {FLOOR:.1f} пт — "
            f"{over:.2f}\" против {h:.2f}\" (вылет {over - h:.2f}\")")
    elif f < READABLE:
        b.WARNINGS.append(
            f"[кегль] {tag}: тело ужалось до {f:.1f} пт (< {READABLE:.1f})")
    return f


# ============================================================
# раскладка-поток
# ============================================================

def draw_table(s, x, y, table, size, w, tag):
    widths, heights, rows = table_geom(table, size, w)
    cy = y
    for i, r in enumerate(rows):
        cx = x
        for j, cell in enumerate(r):
            head = (i == 0)
            if head:
                b.rect(s, cx, cy, widths[j], heights[i], b.MID)
                col, bold = b.WHITE, True
            else:
                b.rect(s, cx, cy, widths[j], heights[i],
                       b.WHITE if i % 2 else b.SURFACE,
                       stroke=b.OUTLINE, stroke_pt=1.0)
                col = b.DEEP
                bold = "**" in cell
            b.text_box(s, cx + 0.16, cy, widths[j] - 0.32, heights[i],
                       b.plain(cell), size=size, bold=bold, color=col,
                       anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.16,
                       tag=f"{tag}/ячейка")
            cx += widths[j]
        cy += heights[i]
    return cy - y


def flow(s, md, x, y, w, h, size, *, tag):
    """Блоки слайда одним потоком сверху вниз."""
    cy = y
    placed_table = False
    for i, t in enumerate(md.lines):
        kind = blk_kind(t)
        bw = blk_width(kind, w)
        bx = x + (0.42 if kind in ("quote", "bullet") else 0.0)
        bh = para_h(t, size, bw)
        if kind == "quote":
            b.rect(s, x, cy, 0.07, bh, b.GOLD)
        elif kind == "bullet":
            b.rect(s, x + 0.08, cy + size / 72.0 * 0.55, 0.11, 0.11, b.TEAL,
                   radius=True, radius_adj=0.5)
        runs = b.runs_md(b.plain(blk_text(t)) if kind == "quote"
                         else blk_text(t),
                         size=size, color=b.DEEP, accent=b.TEAL,
                         accent_size=size + 0.5)
        b.text_runs(s, bx, cy, bw, bh, runs, line_spacing=LS,
                    tag=f"{tag}/блок{i}")
        cy += bh + GAP_BLOCK
        # таблицу ставим там, где она стояла в файле: сразу после первого блока
        if md.table and not placed_table and i == 0:
            cy += draw_table(s, x, cy, md.table, size - 0.5, w,
                             f"{tag}/таблица") + GAP_BLOCK
            placed_table = True
    if md.table and not placed_table:
        draw_table(s, x, cy, md.table, size - 0.5, w, f"{tag}/таблица")


def media_column(s, md, x, y, w, h, *, tag):
    """Кадр (или два) в правой колонке, приёмом настоящего сборщика."""
    second = str(md.meta.get("media_2") or "").strip()
    if second:
        gap = 0.18
        hh = (h - gap) / 2
        b.media_panel(s, x, y, w, hh, image=md.media, cap=None,
                      tag=f"{tag}/кадр1")
        b.media_panel(s, x, y + hh + gap, w, hh, image=ROOT / second,
                      cap=md.cap(), tag=f"{tag}/кадр2")
    else:
        b.media_panel(s, x, y, w, h, image=md.media, cap=md.cap(),
                      tag=f"{tag}/кадр")


def content(p, sid, *, reserve_media=False):
    """Содержательный слайд круга 4 одним потоком."""
    md = b.load_slide_md(sid)
    s = b.blank(p)
    b.set_bg(s, b.WHITE)
    b.title(s, md.title, y=0.30, h=0.86, x=MARGIN_X, w=FULL_W, size=27,
            lo=20.0, tag=f"{sid}/заголовок")
    b.rect(s, MARGIN_X, 1.18, 1.30, 0.045, b.GOLD)
    has_media = (md.media is not None) or reserve_media
    tw = FULL_W - MEDIA_W - GAP_COL if has_media else FULL_W
    size = fit_body(md.lines, md.table, tw, BODY_H, tag=sid)
    flow(s, md, MARGIN_X, BODY_TOP, tw, BODY_H, size, tag=sid)
    if md.media is not None:
        media_column(s, md, MARGIN_X + tw + GAP_COL, BODY_TOP, MEDIA_W,
                     BODY_H, tag=sid)
    elif reserve_media:
        mx = MARGIN_X + tw + GAP_COL
        b.ocean_box(s, mx, BODY_TOP, MEDIA_W, BODY_H, fill=b.SURFACE,
                    stroke=b.OUTLINE)
        b.text_box(s, mx + 0.3, BODY_TOP + BODY_H / 2 - 0.5, MEDIA_W - 0.6,
                   1.0, "место под кадр,\nзаявленный полем\nmedia_needed",
                   size=14, italic=True, color=b.SLATE,
                   align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    elif md.caps:
        b.caption(s, MARGIN_X, BODY_BOT + 0.04, FULL_W, b.plain(md.cap()),
                  tag=f"{sid}/подпись")
    b.speaker_notes(s, md.notes)
    return s


def divider(p, sid):
    """Разделитель раздела: заголовок, рамка смысла, перечень, кадр."""
    md = b.load_slide_md(sid)
    s = b.blank(p)
    b.set_bg(s, b.SURFACE)
    head = md.heading or md.title
    tagline = next((l for l in md.lines if "·" in l), None)
    frame = [l for l in md.lines if l is not tagline]
    has_media = md.media is not None
    tw = (b.SLIDE_W - 2 * MARGIN_X - MEDIA_W - GAP_COL) if has_media else FULL_W
    b.text_box(s, MARGIN_X, 0.70, tw, 1.10, head,
               size=b.fit_size(head, tw, 1.10, hi=42.0, lo=26.0,
                               line_spacing=1.08, bold=True,
                               tag=f"{sid}/заголовок"),
               bold=True, color=b.DEEP, line_spacing=1.08,
               tag=f"{sid}/заголовок")
    b.rect(s, MARGIN_X, 1.90, 2.20, 0.06, b.GOLD)
    fy, fh = 2.20, 2.70
    ftext = "\n".join(b.plain(l) for l in frame)
    fsz = b.fit_size(ftext, tw - 0.30, fh, hi=20.0, lo=13.0, line_spacing=1.30,
                     tag=f"{sid}/рамка")
    b.rect(s, MARGIN_X, fy, 0.07, fh, b.TEAL)
    b.text_box(s, MARGIN_X + 0.28, fy, tw - 0.28, fh, ftext, size=fsz,
               color=b.MID, line_spacing=1.30, tag=f"{sid}/рамка")
    if tagline:
        ty, th = 5.20, 1.50
        tsz = b.fit_size(b.plain(tagline), tw - 0.60, th - 0.20, hi=16.0,
                         lo=12.0, line_spacing=1.24, bold=True,
                         tag=f"{sid}/перечень")
        b.rect(s, MARGIN_X, ty, tw, th, b.GOLD_TINT, stroke=b.GOLD,
               stroke_pt=1.6, radius=True, radius_adj=0.08)
        b.text_box(s, MARGIN_X + 0.26, ty + 0.10, tw - 0.52, th - 0.20,
                   b.plain(tagline), size=tsz, bold=True, color=b.DEEP,
                   anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.24,
                   tag=f"{sid}/перечень")
    if has_media:
        b.media_panel(s, b.SLIDE_W - MARGIN_X - MEDIA_W, 0.70, MEDIA_W, 6.00,
                      image=md.media, cap=md.cap(), tag=f"{sid}/кадр")
    b.speaker_notes(s, md.notes)
    return s


# ============================================================
# ВЫБОРКА
# ============================================================
# s49  — 33 строки, предельная тяжесть круга: вывод раздела «Моделирование»
# s49m — тот же слайд, но с местом под кадр, заявленным его media_needed
# s96  — 31 строка, разбор с ДВУМЯ кадрами (узкая колонка текста)
# s101 — 31 строка, норматив с цитатой-врезкой и одним кадром
# s94  — 21 строка (медиана круга), разбор с таблицей на 6 строк и кадром
# s34  — 13 строк, лёгкий слайд заземления с кадром
# s88  — дивайдер с кадром и перечнем раздела на 10 пунктов

def sweep():
    """Пересчёт всего круга 4: оценочные строки → кегль, который вышел.

    Отвечает на вопрос о пороге в тех же единицах, которыми мерит
    `check_slide_density.py`: при какой оценочной тяжести тело слайда
    перестаёт держать читаемый кегль. Считается ТОЙ ЖЕ раскладкой-потоком,
    что и собранные слайды, — то есть по самой щадящей из возможных.
    """
    sys.path.insert(0, str(ROOT.parent.parent.parent /
                           "tools/presentation-build"))
    import importlib.util as iu
    sp = iu.spec_from_file_location(
        "dens", ROOT.parent.parent.parent /
        "tools/presentation-build/check_slide_density.py")
    dens = iu.module_from_spec(sp)
    sp.loader.exec_module(dens)

    rows = []
    for f in sorted(b.SLIDES_DIR.glob("s*.md"),
                    key=lambda x: int(re.match(r"s(\d+)", x.name).group(1))):
        sid = f.name.split("-")[0]
        raw = f.read_text(encoding="utf-8")
        est = sum(dens.est_lines(x) for x in dens.visible_blocks(raw))
        md = b.load_slide_md(sid)
        if md.meta.get("type") == "divider":
            rows.append((sid, est, None, None, "дивайдер"))
            continue
        saved = list(b.WARNINGS)
        narrow = fit_body(md.lines, md.table, FULL_W - MEDIA_W - GAP_COL,
                          BODY_H, tag=sid)
        wide = fit_body(md.lines, md.table, FULL_W, BODY_H, tag=sid)
        b.WARNINGS[:] = saved
        kind = "кадр есть" if md.media is not None else (
            "кадр заявлен" if md.meta.get("media_needed") else "без кадра")
        rows.append((sid, est, narrow, wide, kind))

    print(f"{'слайд':<7}{'строк':>7}{'кегль с кадром':>17}"
          f"{'кегль во всю ширину':>22}  состояние кадра")
    for sid, est, narrow, wide, kind in rows:
        if narrow is None:
            print(f"{sid:<7}{est:>7}{'—':>17}{'—':>22}  {kind}")
            continue
        mark = "  ← ниже читаемого" if narrow < READABLE else ""
        print(f"{sid:<7}{est:>7}{narrow:>17.1f}{wide:>22.1f}  {kind}{mark}")
    return 0


def main():
    if "--sweep" in sys.argv:
        return sweep()
    p = b.setup_pres()
    content(p, "s49")
    content(p, "s49", reserve_media=True)
    content(p, "s96")
    content(p, "s101")
    content(p, "s94")
    content(p, "s34")
    divider(p, "s88")
    p.save(str(OUT))
    print(f"файл: {OUT}")
    if b.MISSING_MEDIA:
        print("\n!!! ОТСУТСТВУЮЩЕЕ МЕДИА:")
        for m in b.MISSING_MEDIA:
            print("   ", m)
    if b.WARNINGS:
        print(f"\nпредупреждения раскладки ({len(b.WARNINGS)}):")
        for w in b.WARNINGS:
            print("   ", w)
    else:
        print("\nпредупреждений раскладки нет")
    return 0


if __name__ == "__main__":
    sys.exit(main())
