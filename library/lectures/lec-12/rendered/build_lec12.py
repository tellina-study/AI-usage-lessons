#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Дека Лекции 12 («Цифровой двойник: от корабля NASA до целого города»,
issue #359) на общем ядре `deckkit` (issue #229).

ПРЕДЫСТОРИЯ. Прежний `rendered/` (ось A0-A3 «шкала автономии», issue #338)
удалён целиком 2026-11-28: несовместим с новым содержанием главы.

ПОЧЕМУ РАСКЛАДКА ЗДЕСЬ, А НЕ В ПОЛЯХ ФРОНТМАТТЕРА. Секции «Visible content»
файлов `slides/sNN-*.md` написаны как дизайнерский БРИФ (словесное описание
того, что должно стоять на кадре — «Плашка gold: …», «Два столбца под
противопоставление …»), а не как итоговый экранный текст, и фронтматтер не
несёт структурных полей ядра (`blocks:`/`scheme:`/`table:`/`columns:`).
Поэтому вся раскладка — здесь, в словаре `SPECS` по `sid`, транскрибированном
из брифов вручную (та же практика, что `build_lec11.py` использует для своих
кадров `s05`/`s43`/`s44` — раскладка решения про материал, не про ядро).
Содержание (текст/числа/заметки) не придумывается — только визуальная форма.

Заголовки секций файлов — АНГЛИЙСКИЕ (`## Visible content` / `## Speaker
notes`), не русские, которые ожидает `slidefile.read_slide`
(`## Видимый текст слайда` / `## Заметки лектора`). Поэтому здесь свой лёгкий
загрузчик `load_slide()` — читает фронтматтер и секцию заметок напрямую,
без `slidefile`. `title` кадра = поле `assertion:` (своего `title:` нет).

Запуск:
  python3 build_lec12.py                — собрать PPTX
  python3 build_lec12.py --render       — ещё PDF и PNG (soffice+pdftoppm)
  python3 build_lec12.py --only s01,s05 — собрать только эти кадры в
                                           отдельный файл lec-12-partial.pptx
"""
import argparse
import re
import sys
from pathlib import Path

import yaml
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn

HERE = Path(__file__).resolve().parent             # .../lec-12/rendered
LEC_ROOT = HERE.parent                              # .../lec-12
REPO_ROOT = HERE.parents[3]
sys.path.insert(0, str(REPO_ROOT / "tools" / "presentation-build"))

from deckkit import (floor, ikonki, markup, media, metrics, plates, prims,  # noqa: E402
                    report, scheme, tables, timeline)
from deckkit.theme import (DEEP, GOLD, GOLD_TINT, LIGHT, LIGHT_TINT, MID,  # noqa: E402
                           OUTLINE, SLIDE_H, SLIDE_W, SURFACE, TEAL,
                           TEAL_TINT, WHITE)
from deckkit.markup import inline_runs  # noqa: E402

tables.CELL_RUNS = True      # inline ** внутри ячеек — частичная полужирность

SLIDES_DIR = LEC_ROOT / "slides"
OUT = HERE / "lec-12.pptx"
SNAPS = HERE / "snapshots"
ICON_DIR = HERE / "assets" / "icons"


# ════════════════════════════════════════════════════════════════════
# геометрия этой деки (копия числовой базы refdeck/лекций 9-11 —
# материал того же класса плотности: плашки + таблицы + фото-экспозиции)
# ════════════════════════════════════════════════════════════════════
class Geometry:
    mx = 0.55
    title_y = 0.34
    title_h = 1.12
    body_top = 1.56
    foot_y = 6.94
    foot_h = 0.50
    media_w = 4.30
    col_gap = 0.34
    gap = 0.20
    hero_top = 0.15


G = Geometry()
G.full_w = SLIDE_W - 2 * G.mx
G.body_bot = G.foot_y - 0.12

ROADMAP = ["Введение", "Аэрокосмос", "Производство", "Удалённые механизмы",
          "Города", "Закрытие"]


# ════════════════════════════════════════════════════════════════════
# загрузчик файла кадра (заголовки секций — английские, см. docstring)
# ════════════════════════════════════════════════════════════════════
_FRONT = re.compile(r"^---\n(.*?)\n---\n?(.*)$", re.S)
_VIS = re.compile(r"##\s*Visible content\s*\r?\n(.*?)(?=\n##\s|\Z)", re.S)
_NOTES = re.compile(r"##\s*Speaker notes\s*\r?\n(.*?)(?=\n##\s|\Z)", re.S)
_SRC = re.compile(r"(?:^|\n)\s*Источник[а-яё]*:\s*(.+?)(?:\n\s*\n|\Z)", re.S)


def load_slide(path):
    raw = Path(path).read_text(encoding="utf-8")
    m = _FRONT.match(raw)
    if not m:
        report.warn(f"[файл] {path.name}: нет фронтматтера")
        return None
    meta = yaml.safe_load(m.group(1)) or {}
    rest = m.group(2)
    nm = _NOTES.search(rest)
    notes = (nm.group(1) if nm else "").strip()
    if not notes:
        report.warn(f"[заметки] {meta.get('id')}: раздела заметок нет")
    title = str(meta.get("assertion") or "").strip()
    # «§N» — служебная ссылка на раздел деки, просочившаяся в поле
    # `assertion` (источник её не различает frontmatter/speaker_notes —
    # экранный заголовок — от служебных полей; см. CLAUDE.md Pre-USER-GATE
    # §5 designer-extras grep, `§[0-9]` — именно в видимом теле). Рендер
    # меняет ТОЛЬКО то, что идёт на экран, — сам файл кадра не трогается.
    # «в §N» требует предложного падежа («в разделе N»), не родительного —
    # разбираем этот случай отдельно до общей замены (иначе «в раздела 1»,
    # см. REVIEW-deck-v1-fable.md §7 P1-1).
    def _de_section(t):
        t = re.sub(r"([Вв]) §(\d+)", r"\1 разделе \2", t)
        return re.sub(r"§(\d+)", r"раздела \1", t)
    title = _de_section(title)
    notes = _de_section(notes)
    return {"sid": str(meta.get("id")), "meta": meta, "title": title,
            "notes": notes}


def extract_source(notes):
    matches = [m for m in _SRC.findall(notes or "") if "http" in m]
    if not matches:
        return ""
    return re.sub(r"\s+", " ", matches[-1]).strip()


# ════════════════════════════════════════════════════════════════════
# примитивы раскладки общего назначения
# ════════════════════════════════════════════════════════════════════
def gold_tick(s, sid, x, y):
    prims.rect(s, x, y, 1.05, 0.055, GOLD, count="акцент")
    report.GOLD_SEEN.add(sid)


def footer(s, sid, notes):
    src = extract_source(notes)
    if not src:
        return
    parts = markup.source_parts(src)
    runs = [{"text": vis, "size": 11.0, "italic": True,
             "color": MID if url else LIGHT, "url": url}
            for vis, url in parts if vis]
    if not runs:
        return
    flat = "".join(r["text"] for r in runs)
    e = metrics.est_h(flat, 11.0, G.full_w, 1.12, italic=True)
    tag = f"{sid}/подвал"
    if e > G.foot_h + 0.02:
        report.warn(f"[высота] {tag}: источник не влезает в подвал — "
                    f"оценка {e:.2f}\" против {G.foot_h:.2f}\"")
    prims.text_runs(s, G.mx, G.foot_y, G.full_w, G.foot_h, runs, ls=1.12,
                    tag=tag, quiet=True)


def heading(s, sid, title, *, width=None):
    w = G.full_w if width is None else width
    if not title:
        report.warn(f"[заголовок] {sid}: поле `assertion` пусто")
        return G.body_top
    tag = f"{sid}/заголовок"
    sz = metrics.fit_size(title, w, G.title_h, hi=27.0, lo=16.0, floor=14.0,
                          bold=True, ls=1.08, tag=tag)
    prims.text_box(s, G.mx, G.title_y, w, G.title_h, title, size=sz,
                   bold=True, color=DEEP, ls=1.08, tag=tag)
    # Безопасный запас на расхождение между МЕРОЙ числа строк и тем, как их
    # реально разложит LibreOffice (README deckkit, «Что всё ещё
    # приближение» п.4): на длинных заголовках-ассерциях этой деки мера
    # предсказывала 2 строки там, где рендер даёт 3 — одна лишняя строка
    # кегля `sz` добавлена в бюджет на всякий случай, а не по счёту меры.
    one_line = sz * 1.08 * metrics.LH / 72.0 * metrics.SAFE
    bottom = G.title_y + metrics.est_h(title, sz, w, 1.08, True) + one_line
    gold_tick(s, sid, G.mx, bottom + 0.09)
    return max(G.body_top, bottom + 0.09 + 0.20)


def draw_roadmap(s, active):
    n = len(ROADMAP)
    y, h, gap = SLIDE_H - 0.52, 0.42, 0.10
    w = (G.full_w - gap * (n - 1)) / n
    x = G.mx
    for name in ROADMAP:
        on = (name == active)
        prims.chip(s, x, y, w, h, name, fill=GOLD if on else MID,
                   color=DEEP if on else WHITE, size=10.5, tag="roadmap")
        x += w + gap
    if active:
        report.GOLD_SEEN.add("roadmap")


# ── блоки тела (items) ──────────────────────────────────────────────
def draw_text(s, sid, x, y, w, avail, md, tag):
    paras = [p for p in re.split(r"\n\s*\n", md.strip()) if p.strip()]
    runs = []
    for i, para in enumerate(paras):
        pieces = inline_runs(para.strip().replace("\n", " "), 15.0, DEEP)
        if i:
            pieces[0]["newpara"] = True
            pieces[0]["space_before"] = 8
        runs.extend(pieces)
    if not runs:
        return 0.0
    metrics.fit_runs(runs, w - 0.28, max(0.3, avail), ls=1.26, tag=tag,
                     proj_base=15.0)
    floor.check_runs(runs, tag)
    h = metrics.runs_h(runs, w - 0.28, 1.26)
    prims.ocean_box(s, x - 0.14, y - 0.10, w + 0.28, h + 0.20)
    prims.text_runs(s, x + 0.04, y, w - 0.08, h, runs, ls=1.26, tag=tag,
                    quiet=True)
    return h + 0.10


def draw_gold(s, sid, x, y, w, md, tag):
    runs = inline_runs(md.strip(), 15.0, DEEP)
    metrics.fit_runs(runs, w - 0.28, 10.0, ls=1.22, tag=tag, hi=1.0, lo=0.6,
                     proj_base=15.0)
    floor.check_runs(runs, tag)
    h = metrics.runs_h(runs, w - 0.28, 1.22)
    qh = h + 0.20
    prims.tint_box(s, x, y, w, qh, tone="gold")
    prims.text_runs(s, x + 0.14, y + 0.10, w - 0.28, h, runs, ls=1.22,
                    tag=tag, quiet=True)
    report.GOLD_SEEN.add(sid)
    return qh


def draw_bullets(s, sid, x, y, w, items, tag):
    runs = []
    for i, text in enumerate(items):
        pieces = inline_runs("•  " + text, 15.0, DEEP)
        if i:
            pieces[0]["newpara"] = True
            pieces[0]["space_before"] = 7
        runs.extend(pieces)
    if not runs:
        return 0.0
    metrics.fit_runs(runs, w - 0.28, 10.0, ls=1.24, tag=tag, proj_base=15.0)
    floor.check_runs(runs, tag)
    h = metrics.runs_h(runs, w - 0.28, 1.24)
    prims.ocean_box(s, x - 0.14, y - 0.10, w + 0.28, h + 0.20)
    prims.text_runs(s, x + 0.04, y, w - 0.08, h, runs, ls=1.24, tag=tag,
                    quiet=True)
    return h + 0.10


def draw_cards(s, sid, x, y, w, cards, tag):
    n = len(cards)
    gap = 0.18
    cw = (w - gap * (n - 1)) / n
    runs_list = []
    for c in cards:
        runs = []
        if c.get("title"):
            t = inline_runs(c["title"], 13.5, DEEP)
            for r in t:
                r["bold"] = True
            runs.extend(t)
            runs.append({"text": "", "size": 12.5, "newpara": True,
                        "space_before": 4})
        body_runs = inline_runs(c["body"], 12.5, DEEP)
        if runs:
            body_runs[0]["newpara"] = True
            body_runs[0]["space_before"] = 4
        runs.extend(body_runs)
        runs_list.append(runs)
    hs = []
    for runs in runs_list:
        metrics.fit_runs(runs, cw - 0.24, 10.0, ls=1.18, tag=f"{tag}/карточка",
                         hi=1.0, lo=0.55)
        hs.append(metrics.runs_h(runs, cw - 0.24, 1.18))
    h = max(hs) if hs else 0.6
    cx = x
    for runs in runs_list:
        prims.ocean_box(s, cx, y, cw, h + 0.24)
        prims.text_runs(s, cx + 0.12, y + 0.12, cw - 0.24, h, runs, ls=1.18,
                        tag=f"{tag}/карточка", quiet=True)
        cx += cw + gap
    return h + 0.24


# ── «петля двойника» (сквозной мотив, issue #359 — ядро своей формы для
# кольца/цикла не несёт, README-formy.md ядра: «Кольцо... заводить форму
# ради одного-двух кадров значило бы код, который никто не зовёт» — здесь
# мотив повторяется 8+ раз, но сама форма — четыре бокса схемы-ряда plus
# свой «обратный» ход, рисуемый на prims тем же приёмом «колено», что
# timeline._lead) ──────────────────────────────────────────────────────
LOOP_STATES = {"twin", "shadow", "manual"}


def draw_loop(s, sid, nodes, x, y, w, *, state="twin", tag=None):
    """4-узловая петля «объект → данные → модель → действие», с обратной
    стрелкой «действие → объект» под рядом. `state`: twin (обе стрелки
    сплошные) · shadow (обратная стрелка разорвана) · manual (обе стрелки
    подписаны «вручную»). Возвращает занятую высоту."""
    tag = tag or f"{sid}/петля"
    n = len(nodes)
    box_h, gap, arrow_w = 0.52, 0.26, 0.20
    bw = (w - (n - 1) * gap) / n
    cx = x
    centers = []
    for i, label in enumerate(nodes):
        prims.ocean_box(s, cx, y, bw, box_h, fill=SURFACE, stroke=LIGHT,
                        stroke_pt=1.2)
        prims.text_box(s, cx + 0.05, y, bw - 0.10, box_h, label, size=11.0,
                       bold=True, color=DEEP, align=PP_ALIGN.CENTER,
                       anchor=prims.MSO_ANCHOR.MIDDLE, ls=1.03,
                       tag=f"{tag}/{i + 1}")
        centers.append(cx + bw / 2)
        if i < n - 1:
            prims.arrow(s, cx + bw + 0.02, y + box_h / 2 - arrow_w / 2.6,
                       gap - 0.04, arrow_w / 1.3, LIGHT)
        cx += bw + gap
    if state == "manual":
        prims.text_box(s, x, y + box_h + 0.01, w, 0.20, "вручную", size=9.5,
                       italic=True, color=MID, align=PP_ALIGN.CENTER,
                       ls=1.0, tag=f"{tag}/вручную-вперёд", quiet=True)
    ret_y0 = y + box_h + (0.22 if state == "manual" else 0.04)
    drop, line_w = 0.18, 0.028
    ret_color = GOLD if state == "manual" else (LIGHT if state == "twin"
                                                 else OUTLINE)
    x_first, x_last = centers[0], centers[-1]
    prims.rect(s, x_last - line_w / 2, y + box_h, line_w, drop, ret_color,
              count="петля")
    if state == "shadow":
        seg, xx = 0.13, x_first
        while xx < x_last - seg / 2:
            prims.rect(s, xx, ret_y0 - line_w / 2, seg, line_w, OUTLINE,
                      count="петля")
            xx += seg * 1.9
    else:
        prims.rect(s, x_first, ret_y0 - line_w / 2, x_last - x_first, line_w,
                  ret_color, count="петля")
    prims.rect(s, x_first - line_w / 2, ret_y0, line_w, drop, ret_color,
              count="петля")
    head = prims.arrow(s, x_first - 0.09, ret_y0 + drop - 0.065, 0.16, 0.13,
                       ret_color)
    head.rotation = 180
    bottom = ret_y0 + drop + 0.04
    if state == "manual":
        prims.text_box(s, x, bottom, w, 0.20, "вручную", size=9.5,
                       italic=True, color=MID, align=PP_ALIGN.CENTER,
                       ls=1.0, tag=f"{tag}/вручную-назад", quiet=True)
        bottom += 0.22
    report.PRIM["петля"] += 1
    return bottom - y


LOOP_H = 0.52 + 0.04 + 0.18 + 0.04 + 0.04       # twin/shadow, без подписей
LOOP_H_MANUAL = LOOP_H + 0.21 + 0.22            # с «вручную» дважды


def loop_h(state):
    return LOOP_H_MANUAL if state == "manual" else LOOP_H


# ── вердикт-глиф — миниатюра той же петли рядом с плашкой вердикта
# (v1 §5.2). Отдельная строка тела кадра, а не вставка внутрь плашки: общий
# модуль `plates.py` этой деке не принадлежит, править его ради одного
# глифа значило бы двигать все остальные деки курса на том же ядре. ───────
GLYPH_STATES = {"twin": LIGHT, "shadow": OUTLINE, "manual": GOLD}


def draw_verdict_glyph(s, sid, x, y, w, state, tag=None):
    tag = tag or f"{sid}/глиф"
    color = GLYPH_STATES.get(state, LIGHT)
    gh, gw = 0.30, 0.46
    prims.ocean_box(s, x, y, gw, gh, fill=WHITE, stroke=GOLD, stroke_pt=1.3)
    prims.arrow(s, x + 0.05, y + 0.045, 0.22, 0.09, color)
    tail = prims.arrow(s, x + 0.19, y + gh - 0.045 - 0.09, 0.22, 0.09,
                       OUTLINE if state == "shadow" else color)
    tail.rotation = 180
    report.PRIM["глиф"] += 1
    return gh


# ── «кольцо петли» (issue #359 v4 — главная объяснительная картинка
# лекции, s03a). Четыре узла на углах прямоугольника, поток идёт по часовой
# стрелке через три стороны, четвёртая (левая) сторона — «действие назад к
# объекту», та же смысловая роль, что возвратный ход у `draw_loop`: сплошная
# для twin, разорванная для shadow, подписанная «вручную» дважды для
# manual. Это закрытый контур («кольцо»), а не ряд боксов — по форме, а не
# по буквальной окружности: диагональные дуги python-pptx не даёт собрать
# надёжно без freeform-риска, периметр прямоугольника даёт тот же замкнутый
# цикл с предсказуемой геометрией. Используется как для главного кадра
# (крупно), так и как мини-кольцо в углу кадров-механизмов (s09c/s18b/s27d)
# и кадра s08d (мини-петля «вручную» у засечки 1970). ──────────────────────
def draw_ring(s, sid, nodes, x, y, w, h, *, state="twin", highlight=None,
             question=False, small=False, tag=None):
    tag = tag or f"{sid}/кольцо"
    nw, nh = (1.15, 0.46) if not small else (0.66, 0.32)
    corners = {
        "TL": (x + nw / 2, y + nh / 2),
        "TR": (x + w - nw / 2, y + nh / 2),
        "BR": (x + w - nw / 2, y + h - nh / 2),
        "BL": (x + nw / 2, y + h - nh / 2),
    }
    order = ["TL", "TR", "BR", "BL"]
    ret_color = GOLD if state == "manual" else (LIGHT if state == "twin"
                                                 else OUTLINE)
    for i, key in enumerate(order):
        px, py = corners[key]
        bx, by = px - nw / 2, py - nh / 2
        hi = (highlight is not None and i == highlight)
        if hi:
            prims.tint_box(s, bx, by, nw, nh, tone="gold", stroke_pt=1.4)
        else:
            prims.ocean_box(s, bx, by, nw, nh, fill=SURFACE, stroke=LIGHT,
                            stroke_pt=1.1)
        label = nodes[i] if i < len(nodes) else ""
        hi_lo, hi_hi = (6.5, 9.5) if not small else (5.5, 7.0)
        fs = metrics.fit_size(label, nw - 0.06, nh, hi=hi_hi, lo=hi_lo,
                              floor=hi_lo, bold=True, ls=1.0,
                              tag=f"{tag}/{i + 1}")
        prims.text_box(s, bx + 0.03, by, nw - 0.06, nh, label, size=fs,
                       bold=True, color=GOLD if hi else DEEP,
                       align=PP_ALIGN.CENTER,
                       anchor=prims.MSO_ANCHOR.MIDDLE, ls=1.0,
                       tag=f"{tag}/{i + 1}", quiet=True)
        if hi and question:
            bs = 0.22 if not small else 0.18
            qx, qy = bx + nw - bs * 0.6, by - bs * 0.4
            prims.rect(s, qx, qy, bs, bs, WHITE, stroke=GOLD, stroke_pt=1.3,
                      radius=True, radius_adj=0.5, count="петля-вопрос")
            prims.text_box(s, qx, qy - 0.01, bs, bs, "?", size=fs - 0.5,
                           bold=True, color=GOLD, align=PP_ALIGN.CENTER,
                           anchor=prims.MSO_ANCHOR.MIDDLE, ls=1.0,
                           tag=f"{tag}/вопрос", quiet=True)
    lw = 0.026 if not small else 0.020
    # верхняя сторона: TL → TR
    (tlx, tly), (trx, try_) = corners["TL"], corners["TR"]
    prims.rect(s, tlx + nw / 2, tly - lw / 2, (trx - nw / 2) - (tlx + nw / 2),
              lw, LIGHT, count="петля")
    head = prims.arrow(s, trx - nw / 2 - 0.14, tly - 0.065, 0.16, 0.13, LIGHT)
    # правая сторона: TR → BR
    (brx, bry) = corners["BR"]
    prims.rect(s, trx - lw / 2, tly + nh / 2, lw,
              (bry - nh / 2) - (tly + nh / 2), LIGHT, count="петля")
    head = prims.arrow(s, brx - 0.065, bry - nh / 2 - 0.14, 0.13, 0.16, LIGHT)
    head.rotation = 90
    # нижняя сторона: BR → BL (справа налево)
    (blx, bly) = corners["BL"]
    prims.rect(s, blx + nw / 2, bry - lw / 2, (brx - nw / 2) - (blx + nw / 2),
              lw, LIGHT, count="петля")
    head = prims.arrow(s, blx + nw / 2 - 0.02, bry - 0.065, 0.16, 0.13, LIGHT)
    head.rotation = 180
    # левая сторона (возврат): BL → TL — сплошная/разорванная/«вручную»
    y0, y1 = tly + nh / 2, bly - nh / 2
    if state == "shadow":
        seg, yy = 0.11, y1
        while yy > y0 + seg / 2:
            prims.rect(s, blx - lw / 2, yy - seg, lw, seg, ret_color,
                      count="петля")
            yy -= seg * 1.9
    else:
        prims.rect(s, blx - lw / 2, y0, lw, y1 - y0, ret_color, count="петля")
    head = prims.arrow(s, blx - 0.065, y0 - 0.02, 0.13, 0.16, ret_color)
    head.rotation = 270
    if state == "manual":
        prims.text_box(s, blx - nw / 2 - 0.05, (y0 + y1) / 2 - 0.11, nw + 0.1,
                       0.22, "вручную", size=fs - 1.0, italic=True, color=MID,
                       align=PP_ALIGN.CENTER, ls=1.0,
                       tag=f"{tag}/вручную", quiet=True)
    report.PRIM["петля"] += 1
    return h


# ── иконографический пакет v4 (issue #359): карточки с иконкой (s03),
# пиктограмма-решётка N клеток (s15/s39/s41), строки глоссария с мини-петлёй
# (s04), 3×3-решётка мест ИИ (s05). ──────────────────────────────────────
def draw_icon_cards(s, sid, x, y, w, cards, tag):
    n = len(cards)
    gap = 0.18
    cw = (w - gap * (n - 1)) / n
    icon_size = 0.38
    title_h = 0.30
    runs_list = []
    for c in cards:
        runs = inline_runs(c["body"], 12.5, DEEP)
        metrics.fit_runs(runs, cw - 0.24, 10.0, ls=1.18,
                         tag=f"{tag}/карточка", hi=1.0, lo=0.55)
        runs_list.append(runs)
    hs = [metrics.runs_h(r, cw - 0.24, 1.18) for r in runs_list]
    body_h = max(hs) if hs else 0.6
    h = icon_size + 0.10 + title_h + body_h + 0.30
    cx = x
    for i, c in enumerate(cards):
        ctag = f"{tag}/карточка{i + 1}"
        prims.ocean_box(s, cx, y, cw, h)
        ikonki.draw_icon(s, ICON_DIR, c.get("icon"), cx + 0.14, y + 0.14,
                         icon_size, tag=ctag)
        ty = y + 0.14 + icon_size + 0.08
        prims.text_box(s, cx + 0.14, ty, cw - 0.28, title_h, c["title"],
                       size=13.0, bold=True, color=DEEP, ls=1.05, tag=ctag)
        prims.text_runs(s, cx + 0.14, ty + title_h + 0.04, cw - 0.28,
                        hs[i], runs_list[i], ls=1.18, tag=ctag, quiet=True)
        cx += cw + gap
    return h


def draw_pictogram_grid(s, sid, x, y, w, data, tag):
    total, filled = data["total"], data.get("filled", 0)
    bright = data.get("bright", 0)
    cols = data.get("cols") or min(16, total)
    rows = -(-total // cols)
    gap = 0.045
    cell = min(0.26, (w - gap * (cols - 1)) / cols)
    grid_w = cell * cols + gap * (cols - 1)
    x0 = x + (w - grid_w) / 2
    for i in range(total):
        r, c = divmod(i, cols)
        cx, cy = x0 + c * (cell + gap), y + r * (cell + gap)
        if i < bright:
            fill = GOLD
        elif i < filled:
            fill = TEAL
        else:
            fill = OUTLINE
        prims.rect(s, cx, cy, cell, cell, fill, count="пиктограмма-клетка")
    grid_h = rows * cell + (rows - 1) * gap
    h = grid_h
    cap = data.get("caption")
    if cap:
        cap_y = y + grid_h + 0.10
        cap_h = metrics.est_h(cap, 12.5, w, 1.18)
        prims.text_box(s, x, cap_y, w, cap_h, cap, size=12.5, color=MID,
                       align=PP_ALIGN.CENTER, ls=1.18, tag=f"{tag}/подпись")
        h += 0.10 + cap_h
    return h


def draw_glossary_rows(s, sid, x, y, w, rows, tag):
    gap = 0.065
    left_w = 0.60
    yy = y
    for i, row in enumerate(rows):
        rtag = f"{tag}/{i + 1}"
        term_runs = inline_runs(row["term"], 12.0, DEEP)
        for r in term_runs:
            r["bold"] = True
        body_runs = inline_runs(row["text"], 11.0, DEEP)
        body_runs[0]["newpara"] = True
        body_runs[0]["space_before"] = 1
        runs = term_runs + body_runs
        tw = w - left_w - 0.26
        metrics.fit_runs(runs, tw, 10.0, ls=1.08, tag=rtag, hi=1.0, lo=0.50)
        rh = metrics.runs_h(runs, tw, 1.08)
        box_h = max(rh + 0.12, 0.44)
        prims.ocean_box(s, x, yy, w, box_h)
        glyph = row.get("glyph")
        icon = row.get("icon")
        if glyph:
            draw_verdict_glyph(s, sid, x + 0.10, yy + box_h / 2 - 0.15,
                              left_w - 0.2, glyph, tag=f"{rtag}/глиф")
        elif icon:
            ikonki.draw_icon(s, ICON_DIR, icon, x + 0.13,
                             yy + box_h / 2 - 0.15, 0.30,
                             tag=f"{rtag}/иконка")
        prims.text_runs(s, x + left_w + 0.06, yy + 0.06, tw, rh, runs,
                        ls=1.08, tag=rtag, quiet=True)
        yy += box_h + gap
    return yy - y - gap


def draw_ai_grid(s, sid, x, y, w, data, tag):
    row_glyphs, row_labels = data["row_glyphs"], data["row_labels"]
    col_icons, col_labels = data["col_icons"], data["col_labels"]
    cells, verdicts = data["cells"], data.get("verdicts")
    label_w, header_h, row_h, gap = 1.45, 0.58, 0.72, 0.07
    ncols = len(col_labels)
    hx = x + label_w + gap
    col_w = (w - label_w - gap * ncols) / ncols
    for j in range(ncols):
        cx0 = hx + j * (col_w + gap)
        ikonki.draw_icon(s, ICON_DIR, col_icons[j], cx0 + col_w / 2 - 0.15,
                         y, 0.30, tag=f"{tag}/колонка{j + 1}/иконка")
        sz = metrics.fit_size(col_labels[j], col_w, 0.28, hi=10.5, lo=8.0,
                              floor=7.5, bold=True, ls=1.0,
                              tag=f"{tag}/колонка{j + 1}")
        prims.text_box(s, cx0, y + 0.32, col_w, 0.26, col_labels[j], size=sz,
                       bold=True, color=MID, align=PP_ALIGN.CENTER, ls=1.0,
                       tag=f"{tag}/колонка{j + 1}", quiet=True)
    yy = y + header_h
    for i in range(len(row_labels)):
        rtag = f"{tag}/строка{i + 1}"
        draw_verdict_glyph(s, sid, x, yy + row_h / 2 - 0.15, label_w - 0.5,
                          row_glyphs[i], tag=f"{rtag}/глиф")
        prims.text_box(s, x, yy + row_h / 2 + 0.18, label_w, 0.30,
                       row_labels[i], size=11.0, bold=True, color=DEEP,
                       align=PP_ALIGN.CENTER, ls=1.0, tag=rtag, quiet=True)
        for j in range(ncols):
            cx0 = hx + j * (col_w + gap)
            verdict = verdicts[i][j] if verdicts else None
            if verdict == "teal":
                fillc, strokec = TEAL_TINT, TEAL
            elif verdict == "grey":
                fillc, strokec = LIGHT_TINT, OUTLINE
            else:
                fillc, strokec = WHITE, OUTLINE
            prims.rect(s, cx0, yy, col_w, row_h, fillc, stroke=strokec,
                      stroke_pt=1.0, radius=True, radius_adj=0.10,
                      count="решётка-клетка")
            txt = cells[i][j]
            if txt:
                sz = metrics.fit_size(txt, col_w - 0.12, row_h - 0.10,
                                      hi=10.0, lo=7.5, floor=7.0, ls=1.05,
                                      tag=f"{tag}/клетка{i + 1}-{j + 1}")
                prims.text_box(s, cx0 + 0.06, yy + 0.05, col_w - 0.12,
                               row_h - 0.10, txt, size=sz, color=DEEP,
                               align=PP_ALIGN.CENTER,
                               anchor=prims.MSO_ANCHOR.MIDDLE, ls=1.05,
                               tag=f"{tag}/клетка{i + 1}-{j + 1}", quiet=True)
        yy += row_h + gap
    return yy - y - gap


# Выноска-callout на фото (issue #359 v4, часть А.1): короткая подпись
# прямо на снимке, якорь — нижний левый угол его рамки. Непрозрачный DEEP
# чип (не полупрозрачное затемнение всей фото-полосы, как у дивайдеров —
# тут снимок маленький, и свет/тень кадра непредсказуемы под текстом).
def draw_photo_callout(s, sid, img_x, img_bot, img_w, texts, tag):
    yy = img_bot - 0.08
    tw = max(1.6, min(img_w - 0.16, 3.7))
    for i, t in enumerate(reversed(texts)):
        runs = inline_runs(t, 10.0, WHITE)
        for r in runs:
            r["bold"] = True
        metrics.fit_runs(runs, tw - 0.22, 0.9, ls=1.08, tag=f"{tag}/{i}",
                         hi=0.6, lo=0.35)
        th = metrics.runs_h(runs, tw - 0.22, 1.08)
        ch = th + 0.14
        yy -= ch
        prims.rect(s, img_x + 0.08, yy, tw, ch, DEEP, count="фото-выноска")
        prims.text_runs(s, img_x + 0.08 + 0.11, yy + 0.07, tw - 0.22, th,
                        runs, ls=1.08, tag=f"{tag}/{i}", quiet=True)
        yy -= 0.07


def draw_gradient_bar(s, sid, x, y, w, caption, tag):
    h = 0.30
    stops = [LIGHT_TINT, TEAL_TINT, TEAL, MID]
    seg_w = w / len(stops)
    for i, c in enumerate(stops):
        prims.rect(s, x + i * seg_w, y, seg_w + 0.01, h, c,
                  count="градиент-бар")
    cap_h = metrics.est_h(caption, 12.0, w, 1.10)
    prims.text_box(s, x, y + h + 0.08, w, cap_h, caption, size=12.0,
                   bold=True, color=MID, align=PP_ALIGN.CENTER, ls=1.10,
                   tag=tag)
    return h + 0.08 + cap_h


def draw_table_item(s, sid, x, y, w, avail, data, tag):
    tbl = [data["headers"]] + data["rows"]
    size = tables.fit_height(tbl, 16.0, max(0.5, avail), w)
    tables.check_cols(tbl, size, w, tag)
    return tables.draw_table(s, x, y, tbl, size, w, tag)


def draw_items(s, sid, x, y, w, items):
    for idx, item in enumerate(items):
        avail = G.body_bot - y
        if avail < 0.30:
            report.warn(f"[высота] {sid}/блок{idx}: места под «{item['kind']}» "
                        "не осталось")
            break
        kind = item["kind"]
        tag = f"{sid}/{kind}{idx}"
        if kind == "plates":
            h = plates.draw_plates(s, sid, item["data"], x, y, w,
                                   plates.DEFAULT, tag)
        elif kind == "table":
            h = draw_table_item(s, sid, x, y, w, avail, item["data"], tag)
        elif kind == "text":
            h = draw_text(s, sid, x, y, w, avail, item["data"], tag)
        elif kind == "gold":
            h = draw_gold(s, sid, x, y, w, item["data"], tag)
        elif kind == "bullets":
            h = draw_bullets(s, sid, x, y, w, item["data"], tag)
        elif kind == "cards":
            h = draw_cards(s, sid, x, y, w, item["data"], tag)
        elif kind == "loop":
            d = item["data"]
            h = draw_loop(s, sid, d["nodes"], x, y, w, state=d["state"],
                         tag=tag)
        elif kind == "glyph":
            d = item["data"]
            label = d.get("label", "")
            gh = draw_verdict_glyph(s, sid, x, y, d.get("w", 0.46), d["state"],
                                   tag=tag)
            if label:
                prims.text_box(s, x + 0.56, y, w - 0.56, gh, label, size=11.5,
                               bold=True, color=MID, anchor=prims.MSO_ANCHOR.MIDDLE,
                               ls=1.05, tag=f"{tag}/подпись", quiet=True)
            h = gh
        elif kind == "timeline":
            d = item["data"]
            timeline.check_timeline(sid, d, w)
            h = timeline.draw_timeline(s, sid, d, x, y, w, tag=tag)
        elif kind == "scheme_rows":
            sch = item["data"]
            scheme.check_scheme(sid, sch, w)
            h = scheme.draw_scheme(s, sid, sch, x, y, w, tag=tag)
        elif kind == "ring":
            d = item["data"]
            rh = d.get("h", 1.9)
            h = draw_ring(s, sid, d["nodes"], x, y, d.get("w", w), rh,
                         state=d.get("state", "twin"),
                         highlight=d.get("highlight"),
                         question=bool(d.get("question")),
                         small=bool(d.get("small")), tag=tag)
        elif kind == "icon_cards":
            h = draw_icon_cards(s, sid, x, y, w, item["data"], tag)
        elif kind == "pictogram_grid":
            h = draw_pictogram_grid(s, sid, x, y, w, item["data"], tag)
        elif kind == "glossary_rows":
            h = draw_glossary_rows(s, sid, x, y, w, item["data"], tag)
        elif kind == "ai_grid":
            h = draw_ai_grid(s, sid, x, y, w, item["data"], tag)
        elif kind == "gradient_bar":
            h = draw_gradient_bar(s, sid, x, y, w, item["data"], tag)
        else:
            h = 0.0
        y += h + G.gap
    return y


def P(label, value, note="", key=False):
    return {"label": label, "value": value, "note": note, "key": key}


# ════════════════════════════════════════════════════════════════════
# раскладки по типу кадра
# ════════════════════════════════════════════════════════════════════
def build_cover(p):
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, SURFACE, count="фон")
    prims.text_box(s, G.mx, 0.45, 2.6, 1.6, "12", size=110, bold=True,
                   color=OUTLINE, ls=1.0, tag="s02/номер", quiet=True)
    title = "Цифровой двойник: от корабля NASA до целого города"
    sz = metrics.fit_size(title, G.full_w, 1.9, hi=44.0, lo=30.0, floor=26.0,
                          bold=True, ls=1.08, tag="s02/заголовок")
    y = 2.35
    prims.text_box(s, G.mx, y, G.full_w, 1.9, title, size=sz, bold=True,
                   color=DEEP, ls=1.08, tag="s02/заголовок")
    th = metrics.est_h(title, sz, G.full_w, 1.08, True)
    y += th + 0.18
    prims.text_box(s, G.mx, y, G.full_w, 0.6,
                   "Лекция 12 · Курс «Применение AI в инженерии»", size=20,
                   color=MID, ls=1.14, tag="s02/подзаголовок")
    y += 0.55
    prims.rect(s, G.mx, y, 1.6, 0.07, GOLD, count="акцент")
    report.GOLD_SEEN.add("s02")
    y += 0.30
    # Фото-полоса масштаба (issue #359 v4, часть Б §2): 4 уже добытых
    # ассета, повторно используемых — не новая добыча. Нарастание масштаба
    # «двигатель → цех → FPSO → город» становится видимым, не декларативным.
    scale_photos = [
        ("assets/screenshots/s09-ge-engine.jpg", "Двигатель"),
        ("assets/screenshots/s17-norsk-hydro-karmoy.jpg", "Цех"),
        ("assets/screenshots/s27a-shell-bonga.jpg", "FPSO"),
        ("assets/screenshots/s34a-singapore-marina-bay.jpg", "Город"),
    ]
    n = len(scale_photos)
    gap = 0.18
    strip_h = 1.55
    cw = (G.full_w - gap * (n - 1)) / n
    cx = G.mx
    for photo, label in scale_photos:
        img = HERE / photo
        if img.exists():
            prims.add_image_cover(s, img, cx, y, cw, strip_h,
                                  tag=f"s02/полоса/{label}")
        else:
            report.MISSING_MEDIA.append(f"s02: {photo} (полоса масштаба — "
                                        "не найдено)")
            prims.rect(s, cx, y, cw, strip_h, OUTLINE, count="полоса-рамка")
        prims.text_box(s, cx, y + strip_h + 0.04, cw, 0.24, label, size=10.5,
                       bold=True, color=MID, align=PP_ALIGN.CENTER, ls=1.0,
                       tag=f"s02/полоса/{label}/подпись", quiet=True)
        cx += cw + gap
    draw_roadmap(s, "Введение")
    return s


def _set_alpha(shp, pct):
    srgb = shp.fill.fore_color._xFill.find(qn("a:srgbClr"))
    if srgb is None:
        return
    srgb.append(srgb.makeelement(qn("a:alpha"), {"val": str(int(pct * 1000))}))


# Фото-полоса разделителя (issue #359 v4, часть Б): нижняя треть кадра,
# затемнение под Ocean — generic-тематическое фото раздела, не кейсовый
# ассет. Источник — отдельной строкой НА полосе (credit), не в общем
# `footer()`: у этих 4 кадров `## Speaker notes` не несёт своей строки
# «Источник:» (дивайдер — не факт-кадр), подвал свободен.
DIVIDER_STRIP_H = 2.15


def draw_divider_photo(s, sid, photo, credit):
    img = HERE / photo
    y = SLIDE_H - DIVIDER_STRIP_H
    if not img.exists():
        report.MISSING_MEDIA.append(
            f"{sid}: {photo} (фото-полоса дивайдера — не найдено, кадр "
            "собран без полосы)")
        return
    prims.add_image_cover(s, img, 0, y, SLIDE_W, DIVIDER_STRIP_H,
                          tag=f"{sid}/фото-полоса")
    shade = prims.rect(s, 0, y, SLIDE_W, DIVIDER_STRIP_H, DEEP,
                       count="полоса-темнение")
    _set_alpha(shade, 48)
    if credit:
        # кредит стоит НАД строкой roadmap-чипов (чипы рисуются поверх
        # фото-полосы последними, в y=[SLIDE_H-0.52, SLIDE_H-0.10])
        prims.text_box(s, SLIDE_W - 5.2, SLIDE_H - 0.80, 5.0,
                       0.22, credit, size=10.0, italic=True, color=WHITE,
                       align=PP_ALIGN.RIGHT, ls=1.0,
                       tag=f"{sid}/фото-кредит", quiet=True)


def build_divider(p, sid, data, notes):
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    prims.rect(s, 0, 0, 0.17, SLIDE_H, MID, count="полоса")
    body_x, body_w = G.mx + 0.22, G.full_w - 0.22
    y = 0.95
    sz = metrics.fit_size(data["title"], body_w, 1.30, hi=29.0, lo=20.0,
                          floor=16.0, bold=True, ls=1.10,
                          tag=f"{sid}/дивайдер-имя")
    h = metrics.est_h(data["title"], sz, body_w, 1.10, True)
    prims.text_box(s, body_x, y, body_w, h, data["title"], size=sz,
                   bold=True, color=DEEP, ls=1.10, tag=f"{sid}/дивайдер-имя")
    y += h + 0.10
    gold_tick(s, sid, body_x, y)
    y += 0.30
    photo = data.get("photo")
    bottom = (SLIDE_H - DIVIDER_STRIP_H - 0.18) if photo else (G.foot_y - 0.2)
    runs = []
    for i, (name, desc) in enumerate(data["items"]):
        line = f"**{name}** — {desc}" if desc else f"**{name}**"
        pieces = inline_runs(line, 16.5, DEEP)
        if i:
            pieces[0]["newpara"] = True
            pieces[0]["space_before"] = 11
        runs.extend(pieces)
    avail = bottom - y
    metrics.fit_runs(runs, body_w, avail, ls=1.26, tag=f"{sid}/перечень",
                     proj_base=16.5)
    floor.check_runs(runs, f"{sid}/перечень")
    h2 = metrics.runs_h(runs, body_w, 1.26)
    prims.text_runs(s, body_x, y, body_w, h2, runs, ls=1.26,
                    tag=f"{sid}/перечень", quiet=True)
    if photo:
        draw_divider_photo(s, sid, photo, data.get("credit", ""))
    else:
        footer(s, sid, notes)
    draw_roadmap(s, data["active"])
    return s


def build_hero(p, sid, data, notes):
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    img = HERE / data["image"]
    body_w = G.full_w
    if img.exists():
        x_box, bot, _top = media.place_hero_centered(
            s, sid, {}, img, SLIDE_W - G.mx, G.hero_top, G.body_bot,
            target=data.get("hero_target", 0.45),
            w_cap=data.get("hero_w_cap", 8.6))
        body_w = x_box - G.col_gap - G.mx
        if data.get("callout"):
            texts = data["callout"]
            texts = texts if isinstance(texts, list) else [texts]
            draw_photo_callout(s, sid, x_box, bot, SLIDE_W - G.mx - x_box,
                               texts, f"{sid}/выноска")
    else:
        report.MISSING_MEDIA.append(f"{sid}: {data['image']} (не найдено — "
                                    "кадр собран без hero-иллюстрации)")
    y = 1.00
    runs = inline_runs(data["quote"], 26.0, DEEP)
    for r in runs:
        r["bold"] = True
    metrics.fit_runs(runs, body_w, 1.6, ls=1.14, tag=f"{sid}/цитата",
                     hi=1.0, lo=0.5)
    h = metrics.runs_h(runs, body_w, 1.14)
    prims.text_runs(s, G.mx, y, body_w, h, runs, ls=1.14, tag=f"{sid}/цитата",
                    quiet=True)
    y += h + 0.22
    if data.get("subtitle"):
        avail = max(0.5, G.body_bot - y - 0.3)
        sz = metrics.fit_size(data["subtitle"], body_w, avail, hi=20.0,
                              lo=16.0, floor=14.0, ls=1.16,
                              tag=f"{sid}/подзаголовок")
        sh = metrics.est_h(data["subtitle"], sz, body_w, 1.16)
        prims.text_box(s, G.mx, y, body_w, sh, data["subtitle"], size=sz,
                       color=MID, ls=1.16, tag=f"{sid}/подзаголовок")
        y += sh + 0.22
    if data.get("gold"):
        y += draw_gold(s, sid, G.mx, y, body_w, data["gold"],
                       f"{sid}/gold") + 0.15
    footer(s, sid, notes)
    return s


def build_qa(p, sid, title, notes):
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    prims.rect(s, 0, 0, 0.17, SLIDE_H, MID, count="полоса")
    sz = 44.0
    h = metrics.est_h(title, sz, G.full_w, 1.10, True)
    y = (SLIDE_H - h) / 2 - 0.3
    prims.text_box(s, G.mx, y, G.full_w, h, title, size=sz, bold=True,
                   color=DEEP, align=PP_ALIGN.CENTER, ls=1.10,
                   tag=f"{sid}/qa")
    prims.rect(s, SLIDE_W / 2 - 0.8, y + h + 0.28, 1.6, 0.07, GOLD,
              count="акцент")
    report.GOLD_SEEN.add(sid)
    footer(s, sid, notes)
    return s


def build_content(p, sid, title, notes, spec):
    s = prims.blank(p)
    prims.rect(s, 0, 0, SLIDE_W, SLIDE_H, WHITE, count="фон")
    photo = spec.get("photo")
    img = None
    if photo:
        cand = HERE / photo
        if cand.exists():
            img = cand
        else:
            report.MISSING_MEDIA.append(f"{sid}: {photo} (не найдено — "
                                        "кадр собран текстом, без фото)")
    y0 = heading(s, sid, title)
    body_w = G.full_w
    draw_img = None
    if img:
        ar = media.img_ar(img, sid)
        mw, mh = media.media_box_size(ar, G.media_w, min(3.2, G.body_bot - y0))
        body_w = G.full_w - mw - G.col_gap
        draw_img = (G.mx + body_w + G.col_gap, y0, mw, mh)
    draw_items(s, sid, G.mx, y0, body_w, spec["items"])
    if draw_img:
        media.draw_media(s, sid, img, *draw_img)
        if spec.get("callout"):
            ix, iy, iw, ih = draw_img
            texts = spec["callout"]
            texts = texts if isinstance(texts, list) else [texts]
            draw_photo_callout(s, sid, ix, iy + ih, iw, texts,
                               f"{sid}/выноска")
    footer(s, sid, notes)
    return s


# данные конкретных кадров: DIVIDERS / HERO / SPECS — см. lec12_specs.py
from lec12_specs import DIVIDERS, HERO, SPECS  # noqa: E402


def build(*, only=None):
    deck_yaml = yaml.safe_load((LEC_ROOT / "deck.yaml").read_text(encoding="utf-8"))
    p = prims.new_deck()
    n = 0
    want = {x.strip() for x in only.split(",")} if only else None
    for item in deck_yaml["slides"]:
        sid = item["id"]
        if want and sid not in want:
            continue
        path = LEC_ROOT / item["file"]
        sl = load_slide(path)
        if sl is None:
            continue
        title, notes = sl["title"], sl["notes"]
        if sid == "s02":
            s = build_cover(p)
        elif sid in DIVIDERS:
            s = build_divider(p, sid, DIVIDERS[sid], notes)
        elif sid in HERO:
            s = build_hero(p, sid, HERO[sid], notes)
        elif sid == "s44":
            s = build_qa(p, sid, title or "Вопросы и ответы", notes)
        elif sid in SPECS:
            s = build_content(p, sid, title, notes, SPECS[sid])
        else:
            report.warn(f"[спек] {sid}: нет записи в SPECS/DIVIDERS/HERO — "
                        "кадр пропущен")
            continue
        markup.notes_with_links(s, notes)
        if sid not in report.GOLD_SEEN:
            report.warn(f"[золото] {sid}: золотого акцента на кадре нет")
        n += 1
    metrics.font_gaps()
    out = OUT if not only else HERE / "lec-12-partial.pptx"
    p.save(str(out))
    return n, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--only", default=None)
    args = ap.parse_args()
    n, out = build(only=args.only)
    code = report.report(n, out.name)
    if args.render:
        from deckkit import render as rnd
        rnd.render(out, SNAPS)
        rnd.verify_links(out)
    return code


if __name__ == "__main__":
    sys.exit(main())
