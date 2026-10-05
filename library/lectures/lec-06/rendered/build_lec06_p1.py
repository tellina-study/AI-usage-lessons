"""
Лекция 6 «Инженерное изделие: от требования до отказа в поле» — ПЕРВАЯ ПОЛОВИНА
деки: слайды s01–s35 (Раздел 0 · Фазы ①–④ до s35 включительно).

Issue #223 · ветка issue-223-lec-06-rework · Phase 6.
Вторую половину (s36–s70) собирает `build_lec06_p2.py` отдельной сессией;
сведение двух половин в один файл — работа оркестратора.

Source-of-truth:
  deck.yaml        — каркас s01–s24
  deck-part2.yaml  — каркас s25–s52 (здесь используются s25–s35)
  slides/sNN-*.md  — видимый текст слайда + заметки лектора (НЕ переписываются)

Палитра Ocean (LOCKED): #21295C / #065A82 / #1C7293 + бирюзовый #028090
вторым + золотой #F0AB00 подсветкой ≥1 раза на слайд.
Мотив: «океанская скруглённая рамка» — радиус 12 pt, поверхность #F4F7FA,
обводка #1C7293 1,5 pt — на каждом содержательном слайде.

Холст 13,333 × 7,5 дюйма (16:9).

Сборка:  python3 build_lec06_p1.py   →  rendered/lec-06-p1.pptx
"""
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt
from lxml import etree
from PIL import Image

# === Палитра (LOCKED) ===
DEEP    = RGBColor(0x21, 0x29, 0x5C)
MID     = RGBColor(0x06, 0x5A, 0x82)
LIGHT   = RGBColor(0x1C, 0x72, 0x93)
TEAL    = RGBColor(0x02, 0x80, 0x90)
SURFACE = RGBColor(0xF4, 0xF7, 0xFA)
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
GOLD    = RGBColor(0xF0, 0xAB, 0x00)
SLATE   = RGBColor(0x55, 0x60, 0x70)
OUTLINE = RGBColor(0xD9, 0xE2, 0xEC)
GOLD_TINT = RGBColor(0xFE, 0xF5, 0xE0)
TEAL_TINT = RGBColor(0xE6, 0xF2, 0xF4)

SLIDE_W = 13.333
SLIDE_H = 7.5

ROOT = Path(__file__).resolve().parent.parent          # library/lectures/lec-06
RENDERED = ROOT / "rendered"
ICONS = RENDERED / "assets/icons"
SHOTS = ROOT / "assets/screenshots"
VIDEO = ROOT / "assets/video"
SLIDES_DIR = ROOT / "slides"
OUT = RENDERED / "lec-06-p1.pptx"

FONT = "Arial"

WARNINGS = []
MISSING_MEDIA = []


# ============================================================
# Низкоуровневые помощники
# ============================================================

def setup_pres():
    p = Presentation()
    p.slide_width = Inches(SLIDE_W)
    p.slide_height = Inches(SLIDE_H)
    return p


def blank(p):
    return p.slides.add_slide(p.slide_layouts[6])


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def no_shadow(shp):
    sppr = shp._element.spPr
    ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    for el in sppr.findall(ns + "effectLst"):
        sppr.remove(el)
    etree.SubElement(sppr, ns + "effectLst")


def _est_height(text, size, width_in, line_spacing):
    """Консервативная оценка высоты текстового блока в дюймах.

    Ширина среднего знака ≈ 0,50 кегля; LibreOffice рисует строку примерно
    на 20% выше наивной мерки (см. notes/mcp-limitations.md [#211-1]).
    """
    if width_in <= 0:
        return 0.0
    per_line = max(1, int(width_in * 72 / (0.545 * size)))
    lines = 0
    for para in text.split("\n"):
        lines += max(1, -(-len(para) // per_line))
    return lines * size * line_spacing * 1.20 / 72


def text_box(slide, x, y, w, h, text, *, size=16, bold=False, italic=False,
             color=DEEP, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
             line_spacing=1.18, tag=None):
    est = _est_height(text, size, w, line_spacing)
    if est > h + 0.02:
        WARNINGS.append(
            f"[высота] {tag or '?'}: блок {w:.2f}x{h:.2f}\" кегль {size} — "
            f"оценка {est:.2f}\" > {h:.2f}\"  «{text[:46]}…»")
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = Inches(0.0)
    tf.margin_top = tf.margin_bottom = Inches(0.0)
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for i, line in enumerate(text.split("\n")):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        para.line_spacing = line_spacing
        r = para.add_run()
        r.text = line
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def text_runs(slide, x, y, w, h, runs, *, align=PP_ALIGN.LEFT,
              anchor=MSO_ANCHOR.TOP, line_spacing=1.18, tag=None):
    """runs = список словарей: text, size, bold, italic, color, newpara, align."""
    paras, cur, cur_sz = [], "", 0.0
    for c in runs:
        if c.get("newpara") and (cur or cur_sz):
            paras.append((cur, cur_sz)); cur, cur_sz = "", 0.0
        cur += c["text"]; cur_sz = max(cur_sz, c.get("size", 16))
    paras.append((cur, cur_sz or 16))
    est = sum(_est_height(t, sz, w, line_spacing) for t, sz in paras)
    big = max(sz for _, sz in paras)
    if est > h + 0.02:
        WARNINGS.append(
            f"[высота] {tag or '?'}: прогон {w:.2f}x{h:.2f}\" кегль {big} — "
            f"оценка {est:.2f}\" > {h:.2f}\"  «{paras[0][0][:46]}…»")
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = Inches(0.0)
    tf.margin_top = tf.margin_bottom = Inches(0.0)
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    para = tf.paragraphs[0]
    para.alignment = align
    para.line_spacing = line_spacing
    for cfg in runs:
        if cfg.get("newpara"):
            para = tf.add_paragraph()
            para.alignment = cfg.get("align", align)
            para.line_spacing = cfg.get("line_spacing", line_spacing)
            if cfg.get("space_before"):
                para.space_before = Pt(cfg["space_before"])
        r = para.add_run()
        r.text = cfg["text"]
        r.font.name = FONT
        r.font.size = Pt(cfg.get("size", 16))
        r.font.bold = cfg.get("bold", False)
        r.font.italic = cfg.get("italic", False)
        r.font.color.rgb = cfg.get("color", DEEP)
    return tb


def ocean_box(slide, x, y, w, h, *, fill=SURFACE, stroke=LIGHT, stroke_pt=1.5,
              radius_pt=12.0):
    """Мотив деки: океанская скруглённая рамка."""
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                 Inches(x), Inches(y), Inches(w), Inches(h))
    try:
        shp.adjustments[0] = max(0.03, min(0.25,
                                 (radius_pt / 72.0) / max(min(w, h) / 2.0, 0.4)))
    except Exception:
        pass
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.color.rgb = stroke
    shp.line.width = Pt(stroke_pt)
    no_shadow(shp)
    return shp


def rect(slide, x, y, w, h, fill, *, stroke=None, stroke_pt=0.0,
         radius=False, radius_adj=0.14):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if stroke is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = stroke
        shp.line.width = Pt(stroke_pt)
    if radius:
        try:
            shp.adjustments[0] = radius_adj
        except Exception:
            pass
    no_shadow(shp)
    return shp


def arrow_r(slide, x, y, w, h, fill=MID):
    shp = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                 Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    no_shadow(shp)
    return shp


def arrow_lr(slide, x, y, w, h, fill=TEAL):
    shp = slide.shapes.add_shape(MSO_SHAPE.LEFT_RIGHT_ARROW,
                                 Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    no_shadow(shp)
    return shp


def arrow_d(slide, x, y, w, h, fill=MID):
    shp = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW,
                                 Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    no_shadow(shp)
    return shp


def chip(slide, x, y, w, h, text, *, fill=MID, stroke=None, color=WHITE,
         size=13, bold=True, tag=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                 Inches(x), Inches(y), Inches(w), Inches(h))
    try:
        shp.adjustments[0] = 0.42
    except Exception:
        pass
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if stroke is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = stroke
        shp.line.width = Pt(1.3)
    tf = shp.text_frame
    tf.margin_left = tf.margin_right = Inches(0.07)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.word_wrap = True
    for i, line in enumerate(text.split("\n")):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = PP_ALIGN.CENTER
        para.line_spacing = 1.05
        r = para.add_run()
        r.text = line
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    no_shadow(shp)
    est = _est_height(text, size, w - 0.14, 1.05)
    if est > h + 0.02:
        WARNINGS.append(f"[чип] {tag or '?'}: «{text[:36]}…» оценка "
                        f"{est:.2f}\" > {h:.2f}\"")
    return shp


def icon_path(name, color="blue"):
    p = ICONS / f"{name}-{color}.png"
    if not p.exists():
        WARNINGS.append(f"[иконка] нет файла {p.name}")
        return None
    return p


def add_icon(slide, name, x, y, size_in, color="blue"):
    p = icon_path(name, color)
    if p is None:
        return
    slide.shapes.add_picture(str(p), Inches(x), Inches(y),
                             width=Inches(size_in), height=Inches(size_in))


def fit(path, box_w, box_h):
    """Вписать изображение в рамку без искажения → (x_off, y_off, w, h)."""
    with Image.open(path) as im:
        iw, ih = im.size
    ar = iw / ih
    if ar > box_w / box_h:
        w = box_w
        h = box_w / ar
    else:
        h = box_h
        w = box_h * ar
    return ((box_w - w) / 2, (box_h - h) / 2, w, h)


def add_image(slide, path, x, y, box_w, box_h, *, tag=None):
    """Вписанное изображение, по центру рамки. Возвращает (x, y, w, h)."""
    path = Path(path)
    if not path.exists():
        MISSING_MEDIA.append(f"{tag or '?'}: нет файла {path}")
        ocean_box(slide, x, y, box_w, box_h, fill=WHITE, stroke=OUTLINE)
        text_box(slide, x + 0.2, y + box_h / 2 - 0.3, box_w - 0.4, 0.6,
                 "место под изображение —\nфайла нет на диске", size=13,
                 italic=True, color=SLATE, align=PP_ALIGN.CENTER,
                 anchor=MSO_ANCHOR.MIDDLE, tag=tag)
        return (x, y, box_w, box_h)
    dx, dy, w, h = fit(path, box_w, box_h)
    slide.shapes.add_picture(str(path), Inches(x + dx), Inches(y + dy),
                             width=Inches(w), height=Inches(h))
    return (x + dx, y + dy, w, h)


def add_image_cover(slide, path, x, y, w, h, *, tag=None):
    """Изображение заполняет рамку целиком с обрезкой по длинной стороне."""
    path = Path(path)
    if not path.exists():
        MISSING_MEDIA.append(f"{tag or '?'}: нет файла {path}")
        rect(slide, x, y, w, h, OUTLINE)
        return None
    with Image.open(path) as im:
        iw, ih = im.size
    src = iw / ih
    dst = w / h
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y),
                                   width=Inches(w), height=Inches(h))
    if src > dst:                       # источник шире — срезать по бокам
        keep = dst / src
        cut = (1 - keep) / 2
        pic.crop_left = cut
        pic.crop_right = cut
    elif src < dst:                     # источник выше — срезать верх и низ
        keep = src / dst
        cut = (1 - keep) / 2
        pic.crop_top = cut
        pic.crop_bottom = cut
    return pic


def add_video(slide, mp4, poster, x, y, box_w, box_h, *, tag=None):
    """Ролик с постером. Рамка ролика подогнана под пропорции постера.

    Без постера ролик не вставляется (в PDF и на сайте от него остаётся
    только постер — см. notes/mcp-limitations.md [#223-2]).
    """
    mp4, poster = Path(mp4), Path(poster)
    if not mp4.exists() or not poster.exists():
        MISSING_MEDIA.append(
            f"{tag or '?'}: ролик/постер отсутствует ({mp4.name} / {poster.name})")
        ocean_box(slide, x, y, box_w, box_h, fill=WHITE, stroke=OUTLINE)
        text_box(slide, x + 0.2, y + box_h / 2 - 0.3, box_w - 0.4, 0.6,
                 "место под ролик —\nфайла нет на диске", size=13, italic=True,
                 color=SLATE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
                 tag=tag)
        return (x, y, box_w, box_h)
    dx, dy, w, h = fit(poster, box_w, box_h)
    slide.shapes.add_movie(str(mp4), Inches(x + dx), Inches(y + dy),
                           Inches(w), Inches(h),
                           poster_frame_image=str(poster),
                           mime_type="video/mp4")
    return (x + dx, y + dy, w, h)


def caption(slide, x, y, w, text, *, align=PP_ALIGN.LEFT, size=12, tag=None):
    text_box(slide, x, y, w, 0.34 if "\n" not in text else 0.60, text,
             size=size, italic=True, color=LIGHT, align=align, tag=tag)


def title(slide, text, *, y=0.40, h=0.95, x=0.55, w=12.25, size=28,
          color=DEEP, align=PP_ALIGN.LEFT, tag=None):
    text_box(slide, x, y, w, h, text, size=size, bold=True, color=color,
             align=align, line_spacing=1.12, tag=tag)


def gold_band(slide, x, y, w, h, text, *, size=17, bold=True,
              align=PP_ALIGN.LEFT, tag=None):
    rect(slide, x, y, w, h, GOLD_TINT, stroke=GOLD, stroke_pt=1.6,
         radius=True, radius_adj=0.12)
    rect(slide, x, y, 0.07, h, GOLD)
    text_box(slide, x + 0.30, y + 0.05, w - 0.58, h - 0.10, text, size=size,
             bold=bold, color=DEEP, anchor=MSO_ANCHOR.MIDDLE, align=align,
             line_spacing=1.20, tag=tag)


def card(slide, x, y, w, h, head, body, *, icon=None, accent=MID,
         head_size=16, body_size=14, fill=SURFACE, stroke=LIGHT,
         icon_color="blue", body_anchor=MSO_ANCHOR.TOP, tag=None):
    ocean_box(slide, x, y, w, h, fill=fill, stroke=stroke)
    pad = 0.24
    ty = y + pad
    if icon:
        add_icon(slide, icon, x + pad, ty, 0.42, color=icon_color)
        hx, hw = x + pad + 0.58, w - 2 * pad - 0.58
    else:
        hx, hw = x + pad, w - 2 * pad
    if head:
        hh = max(0.44, _est_height(head, head_size, hw, 1.12))
        text_box(slide, hx, ty, hw, hh, head, size=head_size, bold=True,
                 color=accent, line_spacing=1.12,
                 anchor=MSO_ANCHOR.MIDDLE if icon else MSO_ANCHOR.TOP,
                 tag=tag)
        ty += hh + 0.14
    if body:
        text_box(slide, x + pad, ty, w - 2 * pad, y + h - pad - ty, body,
                 size=body_size, color=DEEP, line_spacing=1.24,
                 anchor=body_anchor, tag=tag)


def stat_tile(slide, x, y, w, h, value, label, *, accent=GOLD, value_size=30,
              label_size=13, fill=GOLD_TINT, stroke=GOLD, tag=None):
    ocean_box(slide, x, y, w, h, fill=fill, stroke=stroke)
    vh = max(0.42, _est_height(value, value_size, w - 0.30, 1.06))
    text_box(slide, x + 0.15, y + 0.11, w - 0.30, vh, value, size=value_size,
             bold=True, color=accent if accent != GOLD else DEEP,
             align=PP_ALIGN.CENTER, line_spacing=1.06, tag=tag)
    ly = y + 0.11 + vh + 0.06
    text_box(slide, x + 0.15, ly, w - 0.30, y + h - 0.10 - ly, label,
             size=label_size, color=DEEP, align=PP_ALIGN.CENTER,
             line_spacing=1.18, tag=tag)


def speaker_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def load_notes(sid):
    files = sorted(SLIDES_DIR.glob(f"{sid}-*.md"))
    if not files:
        WARNINGS.append(f"[заметки] нет файла слайда {sid}")
        return ""
    md = files[0].read_text(encoding="utf-8")
    m = re.search(r"^##\s+Заметки лектора\s*\n(.*)\Z", md,
                  re.DOTALL | re.MULTILINE)
    if not m:
        WARNINGS.append(f"[заметки] в {files[0].name} нет раздела «Заметки лектора»")
        return ""
    body = m.group(1).strip()
    body = re.sub(r"\n{3,}", "\n\n", body)
    words = len(body.split())
    if words < 200:
        WARNINGS.append(f"[заметки] {sid}: всего {words} слов")
    return body


# ============================================================
# Разделитель раздела — девять шагов изделия (источник: s02)
# Полоса-указатель только на дивайдерах и обложке.
# ============================================================

NAV = [
    ("0", "Вход"),
    ("①", "Требования\nи концепт"),
    ("②", "Модель"),
    ("③", "Расчёт\nи симуляция"),
    ("④", "Изготовление"),
    ("⑤", "Испытания\nи измерения"),
    ("⑥", "Модель\nв изделии"),
    ("⑦", "Сборка\nвопроса"),
    ("⑧", "Закрытие"),
]


def nav_bar(slide, here, *, y=6.30, x=0.55, total_w=12.25, h=0.82):
    n = len(NAV)
    gap = 0.09
    cw = (total_w - gap * (n - 1)) / n
    for i, (num, label) in enumerate(NAV):
        cx = x + i * (cw + gap)
        if i == here:
            ocean_box(slide, cx, y, cw, h, fill=GOLD, stroke=GOLD, stroke_pt=2.0)
            nc, tc = WHITE, WHITE
        elif i < here:
            ocean_box(slide, cx, y, cw, h, fill=TEAL_TINT, stroke=TEAL,
                      stroke_pt=1.1)
            nc, tc = TEAL, MID
        else:
            ocean_box(slide, cx, y, cw, h, fill=WHITE, stroke=LIGHT,
                      stroke_pt=1.0)
            nc, tc = LIGHT, SLATE
        text_box(slide, cx, y + 0.05, cw, 0.30, num, size=15, bold=True,
                 color=nc, align=PP_ALIGN.CENTER, line_spacing=1.0)
        text_box(slide, cx + 0.03, y + 0.36, cw - 0.06, h - 0.40, label,
                 size=8, bold=(i == here), color=tc, align=PP_ALIGN.CENTER,
                 line_spacing=1.10)


def divider(p, *, sid, here, head, frame, tag, media, cap, media_box,
            head_w=5.15, cap_lines=1, head_size=30):
    """media = ("video", mp4, poster) | ("image", path). media_box = (x,y,w,h)."""
    s = blank(p)
    set_bg(s, SURFACE)
    text_box(s, 0.40, 0.60, 2.50, 3.40, NAV[here][0], size=190, bold=True,
             color=OUTLINE, align=PP_ALIGN.CENTER, line_spacing=1.0)
    text_box(s, 2.95, 1.46, head_w, 1.90, head, size=head_size, bold=True,
             color=DEEP, line_spacing=1.10, tag=sid + "/заголовок")
    rect(s, 2.95, 3.46, 0.06, 1.30, TEAL)
    text_box(s, 3.18, 3.46, head_w - 0.23, 1.34, frame, size=16, color=MID,
             line_spacing=1.28, tag=sid + "/рамка")
    chip(s, 2.95, 5.00, 3.90, 0.48, tag, fill=GOLD, color=DEEP, size=14.5,
         tag=sid + "/метка")
    bx, by, bw, bh = media_box
    if media[0] == "video":
        media_panel(s, bx, by, bw, bh, video=media[1], poster=media[2],
                    cap=cap, cap_lines=cap_lines, tag=sid)
    else:
        media_panel(s, bx, by, bw, bh, image=media[1], cap=cap,
                    cap_lines=cap_lines, tag=sid)
    nav_bar(s, here)
    speaker_notes(s, load_notes(sid))


def media_panel(slide, x, y, w, h, *, image=None, video=None, poster=None,
                cap=None, cap_lines=1, tag=None, fill=WHITE, pad=0.18):
    """Рамка-мотив с вписанным медиа и подписью по нижнему краю."""
    ocean_box(slide, x, y, w, h, fill=fill)
    cap_h = 0.0 if not cap else 0.30 * cap_lines + 0.08
    iw = w - 2 * pad
    ih = h - 2 * pad - cap_h
    if video:
        box = add_video(slide, video, poster, x + pad, y + pad, iw, ih, tag=tag)
    else:
        box = add_image(slide, image, x + pad, y + pad, iw, ih, tag=tag)
    if cap:
        text_box(slide, x + pad, y + h - pad - cap_h + 0.02, iw, cap_h, cap,
                 size=11.5, italic=True, color=LIGHT, align=PP_ALIGN.CENTER,
                 line_spacing=1.12, tag=(tag or "") + "/подпись")
    return box


# ============================================================
# РАЗДЕЛ 0 — ВХОД
# ============================================================

def build_s01(p):
    """Обложка-герой: кронштейн, который показывают как работу нейросети."""
    s = blank(p)
    set_bg(s, WHITE)
    # Герой — правая полоса во всю высоту: 5,60 x 7,50 = 42 кв. дюйма = 42%.
    hx, hw = 7.733, 5.60
    add_image_cover(s, SHOTS / "f2-auto-gm-seat-bracket.jpg", hx, 0, hw, SLIDE_H,
                    tag="s01/герой")
    rect(s, hx, 6.72, hw, 0.78, DEEP)
    text_box(s, hx + 0.25, 6.90, hw - 0.50, 0.42,
             "Кронштейн сиденья, General Motors и Autodesk, 2018",
             size=12.5, italic=True, color=WHITE, align=PP_ALIGN.CENTER,
             tag="s01/подпись")
    rect(s, hx - 0.06, 0, 0.06, SLIDE_H, TEAL)
    # Левая колонка
    text_box(s, 0.70, 0.80, 6.60, 0.40, "ЛЕКЦИЯ 6", size=18, bold=True,
             color=TEAL, tag="s01/надзаголовок")
    rect(s, 0.72, 1.28, 0.80, 0.055, TEAL)
    text_box(s, 0.70, 1.72, 6.70, 1.90,
             "Инженерное изделие:\nот требования до отказа в поле",
             size=30, bold=True, color=DEEP, line_spacing=1.10,
             tag="s01/заголовок")
    rect(s, 0.72, 3.95, 0.06, 2.45, OUTLINE)
    text_runs(s, 0.98, 3.95, 6.35, 2.50, [
        {"text": "Подпись под этой фотографией почти всегда сообщает: "
                 "деталь спроектировал искусственный интеллект.", "size": 16},
        {"newpara": True, "space_before": 12,
         "text": "Форму дал детерминированный оптимизатор: минимум массы при "
                 "заданных нагрузках, опорах и ограничении по напряжениям.",
         "size": 16},
        {"newpara": True, "space_before": 12,
         "text": "Постановка этой задачи записана в ", "size": 16},
        {"text": "1904 году", "size": 16, "bold": True, "color": GOLD},
        {"text": ". Обученных на данных параметров внутри — ни одного.",
         "size": 16},
    ], line_spacing=1.26, tag="s01/текст")
    speaker_notes(s, load_notes("s01"))


def build_s02(p):
    """Карта лекции — девять шагов изделия."""
    s = blank(p)
    title(s, "Девять шагов изделия", size=30, tag="s02/заголовок")
    steps = [
        "Вход", "① Требования\nи концепт", "② Модель",
        "③ Расчёт\nи симуляция", "④ Изготовление", "⑤ Испытания\nи измерения",
        "⑥ Модель внутри\nпоставленного изделия", "Сборка\nсквозного вопроса",
        "Закрытие",
    ]
    gx, gy, cw, ch, gap = 0.55, 1.18, 2.42, 1.32, 0.15
    for i, label in enumerate(steps):
        col, row = i % 3, i // 3
        x = gx + col * (cw + gap)
        y = gy + row * (ch + 0.14)
        ocean_box(s, x, y, cw, ch, fill=SURFACE if i else TEAL_TINT,
                  stroke=LIGHT if i else TEAL)
        text_box(s, x + 0.10, y + 0.08, cw - 0.20, ch - 0.16, label, size=14,
                 bold=True, color=DEEP, align=PP_ALIGN.CENTER,
                 anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.16,
                 tag=f"s02/шаг{i + 1}")
        if col < 2:
            arrow_r(s, x + cw + 0.015, y + ch / 2 - 0.09, 0.12, 0.18, fill=LIGHT)
    rx, rw = 8.30, 4.50
    media_panel(s, rx, 1.18, rw, 3.05,
                video=VIDEO / "s0-mission-wall.mp4",
                poster=VIDEO / "s0-mission-wall-poster.png",
                cap="Сборочный зал, NASA/JPL-Caltech, 2023", tag="s02/ролик")
    ocean_box(s, rx, 4.40, rw, 1.42, fill=TEAL_TINT, stroke=TEAL)
    add_icon(s, "git-fork", rx + 0.22, 4.60, 0.38, color="teal")
    text_box(s, rx + 0.70, 4.58, rw - 0.92, 1.05,
             "Дешёвый путь исправления отказа в поле ведёт обратно "
             "в требование.", size=15, color=DEEP, line_spacing=1.22,
             tag="s02/петля")
    gold_band(s, 0.55, 6.05, 12.25, 1.00,
              "На каждом шаге — один и тот же вопрос: каким прибором и на "
              "какой самой ранней стадии ты узнаешь, что модель ошиблась?",
              size=19, tag="s02/вопрос")
    speaker_notes(s, load_notes("s02"))


def build_s03(p):
    """Что курс уже дал и какой вопрос остался."""
    s = blank(p)
    title(s, "Что курс уже дал и какой вопрос остался", size=29,
          tag="s03/заголовок")
    cx, cy, cw, chh, gap = 0.55, 1.25, 3.93, 3.90, 0.23
    # 1 — три оси
    ocean_box(s, cx, cy, cw, chh)
    add_icon(s, "list-checks", cx + 0.24, cy + 0.24, 0.42)
    text_box(s, cx + 0.82, cy + 0.24, cw - 1.06, 0.44, "Уже есть", size=17,
             bold=True, color=MID, anchor=MSO_ANCHOR.MIDDLE, tag="s03/к1")
    axes = ["вероятность ошибки", "влияние", "обнаружимость"]
    ay = cy + 1.00
    for j, ax in enumerate(axes):
        chip(s, cx + 0.34, ay, cw - 0.68, 0.62, ax, fill=MID, size=15,
             tag=f"s03/ось{j}")
        ay += 0.62
        if j < 2:
            text_box(s, cx + 0.34, ay + 0.01, cw - 0.68, 0.40, "×", size=19,
                     bold=True, color=TEAL, align=PP_ALIGN.CENTER)
            ay += 0.42
    # 2 — наблюдаемость
    x2 = cx + cw + gap
    card(s, x2, cy, cw, chh, "Уже сказано",
         "начинайте с наблюдаемости — если бы вывод модели оказался неверным, "
         "кто и как быстро узнал бы об этом фактически.",
         icon="scan-eye", accent=MID, head_size=17, body_size=16,
         body_anchor=MSO_ANCHOR.MIDDLE, tag="s03/к2")
    # 3 — предупреждение
    x3 = x2 + cw + gap
    card(s, x3, cy, cw, chh, "Уже предупреждено",
         "зелёный конвейер без обнаружения дефектов — самая дорогая иллюзия.",
         icon="alert-triangle", accent=TEAL, head_size=17, body_size=16,
         icon_color="teal", body_anchor=MSO_ANCHOR.MIDDLE, tag="s03/к3")
    gold_band(s, 0.55, 5.45, 12.25, 1.30,
              "Остался вопрос: что делать, когда прибор нельзя поставить "
              "раньше, чем появится вещество?", size=23, tag="s03/вопрос")
    speaker_notes(s, load_notes("s03"))


def build_s04(p):
    """Keystone — шкала задержки обнаружения, два ряда."""
    s = blank(p)
    title(s, "Шкала задержки обнаружения: два ряда", size=28, y=0.32, h=0.70,
          tag="s04/заголовок")
    text_box(s, 0.55, 1.04, 12.25, 0.60,
             "Шкала размечена стадиями обнаружения — не сроками. "
             "Универсального инженерного срока «через сколько» отрасль "
             "не сообщает.", size=14.5, bold=True, color=MID,
             tag="s04/оговорка")
    cols = [("Стадия обнаружения", 3.30, "gauge"),
            ("Информационная система", 4.45, "terminal"),
            ("Изделие", 4.50, "cog")]
    rows = [
        ("на своём рабочем месте", "упавший тест, проверка типов",
         "расчёт до выпуска модели"),
        ("на сборке", "красная сборка, статический анализ",
         "нормоконтроль, технологичность"),
        ("на предварительном контуре", "теневой запуск", "испытание образца"),
        ("в работе", "просевшая метрика, оповещение",
         "испытание изделия, приёмка"),
        ("у заказчика", "отчёт об ошибке, инцидент", "отказ в эксплуатации"),
        ("при разборе много позже", "аудит, расследование",
         "расследование отказа, отзыв партии"),
    ]
    tx, ty, hh, rh = 0.55, 1.76, 0.56, 0.60
    x = tx
    for name, w, ic in cols:
        rect(s, x, ty, w, hh, MID)
        add_icon(s, ic, x + 0.16, ty + 0.11, 0.34, color="white")
        text_box(s, x + 0.60, ty, w - 0.72, hh, name, size=15, bold=True,
                 color=WHITE, anchor=MSO_ANCHOR.MIDDLE, tag="s04/шапка")
        x += w
    for i, row in enumerate(rows):
        y = ty + hh + i * rh
        x = tx
        for j, (val, (_, w, _)) in enumerate(zip(row, cols)):
            if j == 0:
                rect(s, x, y, w, rh, TEAL_TINT, stroke=WHITE, stroke_pt=1.2)
                text_box(s, x + 0.22, y, w - 0.40, rh, val, size=14.5,
                         bold=True, color=DEEP, anchor=MSO_ANCHOR.MIDDLE,
                         tag="s04/стадия")
            else:
                rect(s, x, y, w, rh, WHITE if i % 2 == 0 else SURFACE,
                     stroke=OUTLINE, stroke_pt=1.0)
                text_box(s, x + 0.22, y, w - 0.40, rh, val, size=14.5,
                         color=DEEP, anchor=MSO_ANCHOR.MIDDLE, tag="s04/ячейка")
            x += w
    gold_band(s, 0.55, 6.02, 12.25, 0.88,
              "Цена читается в конце задержки, а не в начале.", size=21,
              tag="s04/вывод")
    speaker_notes(s, load_notes("s04"))


def build_s05(p):
    """В разработке задержка распределена — три хвоста с источниками."""
    s = blank(p)
    title(s, "В разработке задержка распределена, и граница проходит "
             "не по железу", size=27, y=0.30, h=1.00, tag="s05/заголовок")
    text_box(s, 0.55, 1.42, 12.25, 0.44,
             "Медиана разработки — секунды. Хвост — вот он:", size=19,
             bold=True, color=MID, tag="s05/лид")
    items = [
        ("вредоносная зависимость в популярном пакете найдена ",
         "примерно через 2,5 месяца",
         " — человеком вручную, при разборе чужой ошибки",
         "разбор инцидента event-stream, 2018", "box"),
        ("утечка базы учётных данных вскрылась ", "через 4 года",
         " — на теневом рынке", "подтверждение компании, 2016", "server"),
        ("ошибки разметки эталонных наборов разобраны ", "спустя более 10 лет",
         " — посторонним аудитом", "исследование тестовых наборов, 2021",
         "file-stack"),
    ]
    y = 1.94
    for pre, num, post, src, ic in items:
        ocean_box(s, 0.55, y, 12.25, 1.22)
        add_icon(s, ic, 0.80, y + 0.38, 0.44)
        text_runs(s, 1.42, y + 0.16, 11.20, 0.76, [
            {"text": pre, "size": 16},
            {"text": num, "size": 18, "bold": True, "color": GOLD},
            {"text": post, "size": 16},
        ], line_spacing=1.20, tag="s05/строка")
        text_box(s, 1.42, y + 0.86, 11.20, 0.28, f"({src})", size=12,
                 italic=True, color=LIGHT, tag="s05/источник")
        y += 1.30
    ocean_box(s, 0.55, 5.90, 12.25, 0.96, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, 0.90, 6.00, 11.55, 0.76, [
        {"text": "Границу не проводит железо: ", "size": 18, "bold": True,
         "color": TEAL},
        {"text": "отчёт с выдуманными ссылками — чистый текст, и задержка "
                 "в нём та же.", "size": 18, "color": DEEP},
    ], anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.20, tag="s05/вывод")
    speaker_notes(s, load_notes("s05"))


def build_s06(p):
    """Прибор нельзя поставить раньше, чем появится вещество."""
    s = blank(p)
    title(s, "Прибор, который нельзя поставить раньше, чем появится вещество",
          size=27, y=0.30, h=1.06, tag="s06/заголовок")
    ocean_box(s, 0.55, 1.44, 6.55, 1.80)
    text_box(s, 0.85, 1.64, 5.95, 1.40,
             "Испытание до разрушения требует изготовленной детали. Контроль "
             "геометрии требует детали. Неразрушающий контроль ищет дефект "
             "в теле, которого ещё нет.", size=16.5, color=DEEP,
             line_spacing=1.26, tag="s06/верх")
    gold_band(s, 0.55, 3.40, 6.55, 0.95,
              "Это не плохая настройка наблюдаемости. Это свойство предмета.",
              size=18, tag="s06/золото")
    media_panel(s, 7.50, 1.44, 5.28, 2.91,
                video=VIDEO / "s0-cleanroom-scale.mp4",
                poster=VIDEO / "s0-cleanroom-scale-poster.png",
                cap="Чистая комната, NASA/JPL-Caltech, 2023", tag="s06/ролик")
    text_box(s, 0.55, 4.48, 12.25, 0.40, "Два рычага, которые остались:",
             size=17, bold=True, color=MID, tag="s06/рычаги")
    lev = [
        ("scan-eye", "— поставить более ранний прибор на то, что существует "
                     "раньше вещества: постановку, расчёт, документ;"),
        ("trending-down", "— уменьшить то, что накапливается до срабатывания "
                          "прибора: не изготавливать серию до подтверждения "
                          "на образце."),
    ]
    for i, (ic, body) in enumerate(lev):
        x = 0.55 + i * 6.23
        ocean_box(s, x, 4.95, 6.02, 1.50)
        add_icon(s, ic, x + 0.26, 5.18, 0.46, color="teal")
        text_box(s, x + 0.90, 5.12, 4.90, 1.20, body, size=15.5, color=DEEP,
                 line_spacing=1.24, tag=f"s06/рычаг{i + 1}")
    speaker_notes(s, load_notes("s06"))


def build_s07(p):
    """Линза: решает заданное уравнение или угадывает по примерам."""
    s = blank(p)
    title(s, "Решает заданное уравнение или угадывает по выученным примерам",
          size=27, y=0.30, h=1.06, tag="s07/заголовок")
    lx, rx, cw = 0.55, 6.78, 6.02
    ty, hh, rh = 1.50, 0.66, 0.74
    for x, head, ic, col in [
        (lx, "Решает заданное уравнение", "function-square", MID),
        (rx, "Угадывает по выученным примерам", "brain", TEAL),
    ]:
        rect(s, x, ty, cw, hh, col, radius=True, radius_adj=0.10)
        add_icon(s, ic, x + 0.20, ty + 0.13, 0.40, color="white")
        text_box(s, x + 0.70, ty, cw - 0.88, hh, head, size=16, bold=True,
                 color=WHITE, anchor=MSO_ANCHOR.MIDDLE, tag="s07/шапка")
    pairs = [
        ("физический закон записан явно", "закона внутри нет", None, None),
        ("те же входные — тот же ответ", "ответ похож на обучающие данные",
         None, None),
        ("видно, какое ограничение активно", "«не уверена» не говорит",
         None, None),
        ("безупречно решает неполную постановку",
         "уверенно отвечает вне своей области", "ломается так: ",
         "ломается так: "),
        ("перечитать постановку", "только сравнением с другим путём",
         "ловится: ", "ловится: "),
    ]
    for i, (l, r, lp, rp) in enumerate(pairs):
        y = ty + hh + i * rh
        tint = SURFACE if lp else WHITE
        for x, val, pref, col in [(lx, l, lp, MID), (rx, r, rp, TEAL)]:
            rect(s, x, y, cw, rh, tint, stroke=OUTLINE, stroke_pt=1.0)
            if pref:
                text_runs(s, x + 0.26, y, cw - 0.48, rh, [
                    {"text": pref, "size": 15.5, "bold": True, "color": col},
                    {"text": val, "size": 15.5, "color": DEEP},
                ], anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.18, tag="s07/пара")
            else:
                text_box(s, x + 0.26, y, cw - 0.48, rh, val, size=15.5,
                         color=DEEP, anchor=MSO_ANCHOR.MIDDLE, tag="s07/пара")
    gold_band(s, 0.55, 6.04, 12.25, 0.88,
              "Между ними — суррогат: угадывает, но обучен на честном расчёте.",
              size=19, tag="s07/суррогат")
    speaker_notes(s, load_notes("s07"))


# ============================================================
# ФАЗА ① — ТРЕБОВАНИЯ И КОНЦЕПТ
# ============================================================

def build_s08(p):
    divider(
        p, sid="s08", here=1,
        head="Фаза ①.\nТребования и концепт",
        frame="Единственная фаза, где ошибка исправляется правкой текста. "
              "И одна из самых поздних по обнаружению.",
        tag="3 рабочих случая · 2 провала",
        media=("video", VIDEO / "f1-fairing-fit-check.mp4",
               VIDEO / "f1-fairing-fit-check-poster.png"),
        cap="Примерка обтекателя,\nNASA/KSC, 2022", cap_lines=2,
        media_box=(9.60, 0.95, 3.20, 5.05), head_w=6.30, head_size=30)


def build_s09(p):
    """База фазы: четыре понятия + свидетельство."""
    s = blank(p)
    title(s, "База фазы: требование, случай загружения, допуск, сертификация",
          size=27, y=0.30, h=1.06, tag="s09/заголовок")
    gx, gy, cw, chh, gap = 0.55, 1.46, 3.95, 2.24, 0.18
    # 1 — требование (золотая подсветка клаузулы, в которой и состоит контракт)
    ocean_box(s, gx, gy, cw, chh)
    add_icon(s, "file-check", gx + 0.24, gy + 0.22, 0.42)
    text_box(s, gx + 0.82, gy + 0.22, cw - 1.06, 0.44, "Требование", size=16.5,
             bold=True, color=MID, anchor=MSO_ANCHOR.MIDDLE, tag="s09/к1")
    text_runs(s, gx + 0.24, gy + 0.78, cw - 0.48, 1.20, [
        {"text": "— утверждение, о котором заранее известно, ", "size": 14},
        {"text": "чем и при каких условиях будет проверяться", "size": 14,
         "bold": True, "color": GOLD},
        {"text": ". Величина, условия, способ подтверждения.", "size": 14},
    ], line_spacing=1.22, tag="s09/т1")
    cards = [
        (1, 0, "Случай загружения", "layers",
         "— одна ситуация из жизни изделия. Перечень не вычисляется, "
         "его составляет человек."),
        (0, 1, "Допуск", "ruler",
         "— назначенный интервал. Решение инженера с ценой, а не свойство "
         "производства."),
        (1, 1, "Сертификация", "badge-check",
         "— внешний барьер. Требует повторяемости и прослеживаемости."),
    ]
    for col, row, head, ic, body in cards:
        x = gx + col * (cw + gap)
        y = gy + row * (chh + gap)
        card(s, x, y, cw, chh, head, body, icon=ic, accent=MID,
             head_size=16.5, body_size=14, body_anchor=MSO_ANCHOR.MIDDLE,
             tag=f"s09/{head}")
    # ВНИМАНИЕ. Файл `f1-ru-nanosoft-nsr-specification.png` на диске есть, но
    # показывает НЕ то, что обещает каркас: это групповая фотография стенда
    # компании, а не нормативное требование в машиночитаемом виде. Реестр это
    # косвенно подтверждает — поле `image` у записи не заполнено (единственный
    # такой случай из 55). Подставлять его как свидетельство нельзя, подменять
    # другим — тоже. Место оставлено пустым, вынесено в отчёт.
    MISSING_MEDIA.append(
        "s09: f1-ru-nanosoft-nsr-specification.png показывает групповое фото "
        "стенда, а не нормативное требование — как свидетельство не годится")
    px, py, pw, ph = 8.85, gy, 3.95, 2 * chh + gap
    ocean_box(s, px, py, pw, ph, fill=WHITE, stroke=OUTLINE)
    add_icon(s, "file-search", px + pw / 2 - 0.34, py + ph / 2 - 0.86, 0.68)
    text_box(s, px + 0.30, py + ph / 2 - 0.02, pw - 0.60, 0.90,
             "место под свидетельство:\nнормативное требование "
             "в машиночитаемом виде", size=14, italic=True, color=SLATE,
             align=PP_ALIGN.CENTER, tag="s09/слот")
    speaker_notes(s, load_notes("s09"))


def build_s10(p):
    """Что ИИ в этой фазе действительно умеет."""
    s = blank(p)
    title(s, "Что искусственный интеллект в этой фазе действительно умеет",
          size=27, y=0.30, h=0.78, tag="s10/заголовок")
    cw, gap = 3.93, 0.23
    blocks = [
        ("Работает", "badge-check", TEAL, TEAL_TINT, TEAL,
         "свести требования из технического задания, переписки, протоколов "
         "и нормативов разных лет в один список. Результат проверяется "
         "сличением с источником — той же операцией."),
        ("Не работает", "ban", MID, SURFACE, LIGHT,
         "решить, какое из двух несовместимых требований главнее. У этого "
         "вопроса нет носителя истины внутри документов."),
        ("Патентный поиск —\nдва разных вопроса.", "file-search", DEEP,
         GOLD_TINT, GOLD,
         "«Что уже придумано» терпит лишние находки. «Не нарушаем ли чей-то "
         "патент» не терпит пропусков вообще."),
    ]
    for i, (head, ic, accent, fill, stroke, body) in enumerate(blocks):
        x = 0.55 + i * (cw + gap)
        card(s, x, 1.14, cw, 2.74, head, body, icon=ic, accent=accent,
             fill=fill, stroke=stroke, head_size=16, body_size=13.5,
             icon_color="teal" if i == 0 else ("gold" if i == 2 else "blue"),
             body_anchor=MSO_ANCHOR.MIDDLE, tag=f"s10/к{i + 1}")
    media_panel(s, 0.95, 3.98, 5.60, 3.02,
                image=SHOTS / "f1-ru-oak-tflex-rm-labse.png",
                cap="Интерфейс управления требованиями: коэффициент подобия\n"
                    "и подсвеченные расхождения формулировок", cap_lines=2,
                tag="s10/свид1")
    media_panel(s, 6.80, 3.98, 5.55, 3.02,
                image=SHOTS / "f1-space-ecss-requirements-rag.png",
                cap="Схема конвейера: стандарты и документ миссии →\n"
                    "сгенерированные требования", cap_lines=2, tag="s10/свид2")
    speaker_notes(s, load_notes("s10"))


def build_s11(p):
    """Успехи с названной базой."""
    s = blank(p)
    title(s, "Успехи с названной базой", size=30, tag="s11/заголовок")
    lx, lw = 0.55, 6.35
    ocean_box(s, lx, 1.28, lw, 1.92)
    text_runs(s, lx + 0.28, 1.40, lw - 0.56, 1.68, [
        {"text": "92% против 70%", "size": 24, "bold": True, "color": GOLD},
        {"newpara": True, "space_before": 4,
         "text": "— точность извлечения рисковых пунктов из тендерной "
                 "документации против ручной выборки тех же инженеров. "
                 "Второй модуль той же работы: 88% против 86%, то есть "
                 "выигрыша нет.", "size": 14},
    ], line_spacing=1.22, tag="s11/б1")
    ocean_box(s, lx, 3.26, lw, 1.30)
    text_runs(s, lx + 0.28, 3.40, lw - 0.56, 1.02, [
        {"text": "750 документов за 3 недели", "size": 20, "bold": True,
         "color": GOLD},
        {"newpara": True, "space_before": 4,
         "text": "против 4–5 документов в месяц вручную "
                 "(клиентский кейс консультанта, заявление заказчика).",
         "size": 14},
    ], line_spacing=1.22, tag="s11/б2")
    ocean_box(s, lx, 4.68, lw, 1.48, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, lx + 0.28, 4.82, lw - 0.56, 1.20, [
        {"text": "И два пилота без результата: ", "size": 14.5, "bold": True,
         "color": TEAL},
        {"text": "проект с названной суммой финансирования и без единого "
                 "опубликованного числа; конвейер по космическим стандартам, "
                 "где авторы сами пишут, что точность и полнота не измерены.",
         "size": 14.5},
    ], line_spacing=1.22, tag="s11/б3")
    media_panel(s, 7.15, 1.28, 5.63, 4.88,
                image=SHOTS / "f1-epc-nlp-risk-clause-extraction-evidence.png",
                cap="Вывод модуля на тестовом контракте: частоты рисковых "
                    "меток,\nоблако терминов, размеченный текст", cap_lines=2,
                tag="s11/свидетельство")
    gold_band(s, 0.55, 6.30, 12.25, 0.78,
              "Пилот запущен — это не то же, что эффект подтверждён.",
              size=19, tag="s11/вывод")
    speaker_notes(s, load_notes("s11"))

def build_s12(p):
    """Граница метода: норматив не бывает «примерно»."""
    s = blank(p)
    title(s, "Граница метода: норматив не бывает «примерно»", size=28,
          tag="s12/заголовок")
    lx, lw = 0.55, 6.10
    ocean_box(s, lx, 1.32, lw, 1.72)
    text_runs(s, lx + 0.26, 1.48, lw - 0.52, 1.44, [
        {"text": "Пункт норматива либо существует с таким номером "
                 "и содержанием, либо нет. ", "size": 15.5},
        {"text": "Ответ, похожий на пункт норматива, стоит ровно ноль.",
         "size": 16.5, "bold": True, "color": GOLD},
    ], line_spacing=1.24, tag="s12/б1")
    ocean_box(s, lx, 3.16, lw, 1.42)
    text_box(s, lx + 0.26, 3.32, lw - 0.52, 1.14,
             "Ответ модели уверен настолько же, насколько он неверен: верный "
             "и выдуманный номер приходят в одинаково аккуратном абзаце.",
             size=15.5, color=DEEP, line_spacing=1.24, tag="s12/б2")
    ocean_box(s, lx, 4.70, lw, 1.70, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, lx + 0.26, 4.86, lw - 0.52, 1.42, [
        {"text": "Отдельные модели теряют до 6,6 процентных пункта",
         "size": 16.5, "bold": True, "color": TEAL},
        {"text": " от переписанного другими словами условия — при неизменной "
                 "задаче. Техническое задание переформулируют постоянно.",
         "size": 15.5},
    ], line_spacing=1.24, tag="s12/б3")
    media_panel(s, 6.95, 1.32, 5.85, 5.08,
                image=SHOTS / "f1-fail-engibench-llm-engineering-reasoning.png",
                cap="Точность на исходной и возмущённой формулировке,\n"
                    "15 моделей, 3 категории задач", cap_lines=2,
                tag="s12/свидетельство")
    speaker_notes(s, load_notes("s12"))


def build_s13(p):
    """Провал фазы: выдуманные ссылки в отчёте для государственного заказчика."""
    s = blank(p)
    title(s, "Провал фазы: выдуманные ссылки в отчёте для государственного "
             "заказчика", size=27, y=0.30, h=1.05, tag="s13/заголовок")
    lx, lw = 0.55, 8.10
    ocean_box(s, lx, 1.50, lw, 1.28)
    text_box(s, lx + 0.28, 1.64, lw - 0.56, 1.02,
             "Отчёт о правовой базе автоматизированных начислений — документ, "
             "задающий требования к системе, которая применяет к людям "
             "правовые последствия.", size=16, color=DEEP, line_spacing=1.24,
             tag="s13/б1")
    ocean_box(s, lx, 2.90, lw, 1.02)
    text_runs(s, lx + 0.28, 3.04, lw - 0.56, 0.78, [
        {"text": "Около двадцати", "size": 19, "bold": True, "color": GOLD},
        {"text": " ссылок на несуществующие работы и сочинённая цитата "
                 "из судебного решения.", "size": 16},
    ], anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22, tag="s13/б2")
    gold_band(s, lx, 4.04, lw, 1.02,
              "A$440 тысяч — цена контракта. Размер частичного возврата "
              "не раскрыт ни в одном источнике.", size=16.5, tag="s13/б3")
    ocean_box(s, lx, 5.18, lw, 1.10, fill=TEAL_TINT, stroke=TEAL)
    add_icon(s, "user-x", lx + 0.26, 5.47, 0.44, color="teal")
    text_runs(s, lx + 0.90, 5.32, lw - 1.20, 0.82, [
        {"text": "Нашёл сторонний правовед", "size": 16.5, "bold": True,
         "color": TEAL},
        {"text": ", читавший опубликованный отчёт. Ни заказчик, "
                 "ни исполнитель.", "size": 16},
    ], line_spacing=1.22, tag="s13/б4")
    media_panel(s, 8.95, 1.50, 3.85, 4.78,
                image=SHOTS /
                      "f1-fail-deloitte-ai-hallucinated-compliance-report.png",
                cap="Страница отчёта:\nприложение со списком литературы",
                cap_lines=2, tag="s13/свидетельство")
    speaker_notes(s, load_notes("s13"))


def build_s14(p):
    """Выдумывается не достижение, а его база."""
    s = blank(p)
    title(s, "Выдумывается не достижение, а его база", size=29,
          tag="s14/заголовок")
    lx, lw = 0.55, 6.30
    ocean_box(s, lx, 1.30, lw, 1.68)
    text_runs(s, lx + 0.26, 1.44, lw - 0.52, 1.40, [
        {"text": "Семь наборов чисел, пойманных при работе над этой лекцией. "
                 "Во всех семи выдумана ", "size": 15.5},
        {"text": "база", "size": 17, "bold": True, "color": GOLD},
        {"text": " — знаменатель, точка отсчёта, то, против чего сравнивают.",
         "size": 15.5},
    ], line_spacing=1.24, tag="s14/б1")
    ocean_box(s, lx, 3.12, lw, 1.28)
    text_box(s, lx + 0.26, 3.26, lw - 0.52, 1.02,
             "Числитель обычно существует: его кто-то измерил. Знаменатель "
             "теряется при пересказе первым и достраивается правдоподобно.",
             size=15.5, color=DEEP, line_spacing=1.24, tag="s14/б2")
    gold_band(s, lx, 4.54, lw, 0.86,
              "Проверяйте базу первой, а не достижение.", size=19,
              tag="s14/б3")
    ocean_box(s, lx, 5.54, lw, 1.30, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, lx + 0.26, 5.68, lw - 0.52, 1.04, [
        {"text": "75% — средний балл студентов.", "size": 17, "bold": True,
         "color": TEAL},
        {"text": " Это и есть база на рисунке; без неё точность моделей "
                 "не читается вовсе.", "size": 15.5},
    ], line_spacing=1.24, tag="s14/б4")
    media_panel(s, 7.10, 1.30, 5.70, 5.54,
                image=SHOTS / "f1-fail-llm-statics-load-calculations.png",
                cap="Точность моделей по стилям постановки задачи\n"
                    "против человеческой базовой линии", cap_lines=2,
                tag="s14/свидетельство")
    speaker_notes(s, load_notes("s14"))


def build_s15(p):
    """Задержка фазы ①: большая при дешёвой правке."""
    s = blank(p)
    title(s, "Задержка фазы ①: большая при дешёвой правке", size=29,
          tag="s15/заголовок")
    lx, lw = 0.55, 6.35
    ocean_box(s, lx, 1.30, lw, 1.00)
    text_box(s, lx + 0.26, 1.42, lw - 0.52, 0.78,
             "Правка требования — абзац и подпись. Обнаружение — приёмка. "
             "Между ними весь жизненный цикл.", size=15, color=DEEP,
             line_spacing=1.24, tag="s15/б1")
    gold_band(s, lx, 2.40, lw, 0.90,
              "Платит не фаза ①. Платят изготовление, испытания "
              "и эксплуатация.", size=16.5, tag="s15/б2")
    ocean_box(s, lx, 3.40, lw, 2.08, fill=TEAL_TINT, stroke=TEAL)
    text_box(s, lx + 0.26, 3.50, lw - 0.52, 0.54,
             "Три прибора, которые здесь можно сдвинуть к самому началу:",
             size=13.5, bold=True, color=TEAL, line_spacing=1.18,
             tag="s15/лид3")
    for j, t in enumerate(["сверка каждого пункта с первоисточником",
                           "нормоконтроль",
                           "прослеживаемость до подтверждающего доказательства"]):
        chip(s, lx + 0.26, 4.10 + j * 0.44, lw - 0.52, 0.38, t, fill=WHITE,
             stroke=TEAL, color=DEEP, size=13, tag=f"s15/прибор{j + 1}")
    ocean_box(s, lx, 5.54, lw, 1.44)
    text_runs(s, lx + 0.26, 5.64, lw - 0.52, 1.24, [
        {"text": "208 страниц черновика за сутки", "size": 16, "bold": True,
         "color": GOLD},
        {"text": " против четырёх-шести недель командой людей — при этом "
                 "независимой оценки качества документа в пилоте не было.",
         "size": 14},
    ], line_spacing=1.22, tag="s15/б4")
    media_panel(s, 7.15, 1.30, 5.65, 5.68,
                image=SHOTS / "f1-energy-nuclear-licensing-llm.png",
                cap="Инструмент разрешительной документации,\n"
                    "отчёт национальной лаборатории", cap_lines=2,
                tag="s15/свидетельство")
    speaker_notes(s, load_notes("s15"))

# ============================================================
# ФАЗА ② — МОДЕЛЬ
# ============================================================

def build_s16(p):
    divider(
        p, sid="s16", here=2,
        head="Фаза ②.\nМодель",
        frame="Прибор есть, автоматический, отвечает за секунды. "
              "И проверяет построенное против прежнего замысла.",
        tag="4 рабочих случая · 2 провала",
        media=("image",
               SHOTS / "f2-ru-nornickel-generative-design-buildings.jpg"),
        cap="Промышленная площадка компании,\nкейс которой разбирается "
            "в этой фазе", cap_lines=2,
        media_box=(8.30, 1.90, 4.55, 3.15), head_size=34)


def build_s17(p):
    """База: параметрическая модель, замысел конструктора, допуск и посадка."""
    s = blank(p)
    title(s, "База: параметрическая модель, замысел конструктора, допуск "
             "и посадка", size=27, y=0.28, h=1.10, tag="s17/заголовок")
    lx, lw = 0.55, 6.65
    for i, (head, body) in enumerate([
        ("Геометрия", "— что получилось."),
        ("История построения", "— как получилось и от каких величин зависит."),
    ]):
        x = lx + i * 3.43
        ocean_box(s, x, 1.50, 3.22, 1.40)
        text_box(s, x + 0.22, 1.64, 2.78, 0.44, head, size=16, bold=True,
                 color=MID, tag=f"s17/пара{i}")
        text_box(s, x + 0.22, 2.12, 2.78, 0.66, body, size=14.5, color=DEEP,
                 line_spacing=1.22, tag=f"s17/пара{i}т")
    ocean_box(s, lx, 3.02, lw, 1.58)
    text_runs(s, lx + 0.26, 3.14, lw - 0.52, 1.34, [
        {"text": "Замысел конструктора", "size": 16, "bold": True,
         "color": MID},
        {"text": " — это и есть вторая форма: что ведущее, что следует, "
                 "где симметрия. Привязал отверстие к оси, а не к краю — "
                 "записал утверждение о мире.", "size": 15},
    ], line_spacing=1.24, tag="s17/замысел")
    gold_band(s, lx, 4.74, lw, 1.06,
              "Посадка живёт в сопряжении, а не в детали. Прибор, смотрящий "
              "на одну деталь, к ошибке в посадке слеп по построению.",
              size=16, tag="s17/посадка")
    ocean_box(s, lx, 5.92, lw, 1.00, fill=TEAL_TINT, stroke=TEAL)
    text_box(s, lx + 0.26, 6.04, lw - 0.52, 0.78,
             "Результат генеративного инструмента — форма. Форма не содержит "
             "ни одного допуска и ни одной посадки.", size=15, color=DEEP,
             line_spacing=1.22, tag="s17/форма")
    # Правая схема: посадка — свойство пары, прибор видит одну деталь
    px, pw = 7.50, 5.28
    ocean_box(s, px, 1.50, pw, 5.42, fill=WHITE)
    chip(s, px + 1.74, 1.78, 1.80, 0.46, "ПОСАДКА", fill=GOLD, color=DEEP,
         size=14, tag="s17/посадка-чип")
    arrow_lr(s, px + 1.98, 2.70, 1.32, 0.40, fill=GOLD)
    for i, (lab, col) in enumerate([("ВАЛ", MID), ("ОТВЕРСТИЕ", TEAL)]):
        x = px + 0.34 + i * 2.96
        rect(s, x, 2.40, 1.64, 1.00, col, radius=True, radius_adj=0.10)
        text_box(s, x, 2.40, 1.64, 1.00, lab, size=15, bold=True, color=WHITE,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        rect(s, x + 0.10, 3.54, 1.44, 0.04, LIGHT)
        rect(s, x + 0.10, 3.48, 0.04, 0.16, LIGHT)
        rect(s, x + 1.50, 3.48, 0.04, 0.16, LIGHT)
        text_box(s, x, 3.66, 1.64, 0.32, "допуск", size=12.5, italic=True,
                 color=LIGHT, align=PP_ALIGN.CENTER)
    # Прибор смотрит только на одну деталь
    slide_dashed_frame(s, px + 0.20, 2.22, 1.92, 1.92)
    add_icon(s, "scan-eye", px + 0.30, 4.46, 0.44)
    text_box(s, px + 0.92, 4.38, pw - 1.30, 0.70,
             "прибор видит одну деталь —\nи пары не видит", size=13.5,
             italic=True, color=SLATE, line_spacing=1.20, tag="s17/прибор")
    text_box(s, px + 0.30, 5.34, pw - 0.60, 1.40,
             "Геометрия пары задана двумя решениями в двух разных деталях. "
             "Ни одно из них из формы не читается.", size=14, color=DEEP,
             line_spacing=1.24, tag="s17/схемаподпись")
    speaker_notes(s, load_notes("s17"))


def slide_dashed_frame(slide, x, y, w, h, color=SLATE):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                 Inches(x), Inches(y), Inches(w), Inches(h))
    try:
        shp.adjustments[0] = 0.08
    except Exception:
        pass
    shp.fill.background()
    shp.line.color.rgb = color
    shp.line.width = Pt(1.5)
    shp.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    no_shadow(shp)
    return shp


def build_s18(p):
    """Генеративный дизайн — это топологическая оптимизация."""
    s = blank(p)
    title(s, "Генеративный дизайн — это топологическая оптимизация", size=28,
          y=0.30, h=0.78, tag="s18/заголовок")
    lx, lw = 0.55, 6.30
    ocean_box(s, lx, 1.22, lw, 1.18)
    text_box(s, lx + 0.26, 1.34, lw - 0.52, 0.96,
             "Задают область, где разрешено размещать материал. Опоры "
             "и нагрузки. Запретные объёмы. Цель. Ограничение.", size=15.5,
             color=DEEP, line_spacing=1.24, tag="s18/б1")
    ocean_box(s, lx, 2.50, lw, 1.52)
    text_box(s, lx + 0.26, 2.60, lw - 0.52, 1.32,
             "Алгоритм распределяет материал так, чтобы цель достигалась при "
             "соблюдении ограничений. Материал остаётся по линиям передачи "
             "усилия, недогруженный выброшен.", size=15.5, color=DEEP,
             line_spacing=1.24, tag="s18/б2")
    text_box(s, lx, 4.06, lw, 0.58,
             "Шесть пунктов постановки, и ни одного из них алгоритм "
             "не достраивает:", size=14, bold=True, color=TEAL,
             line_spacing=1.18, tag="s18/лид")
    pts = ["область", "запреты", "опоры", "полный набор\nслучаев загружения",
           "цель и ограничения\nпорознь", "способ изготовления"]
    for i, t in enumerate(pts):
        x = lx + (i % 3) * 2.15
        y = 4.68 + (i // 3) * 0.54
        chip(s, x, y, 2.00, 0.50, t, fill=WHITE, stroke=TEAL, color=DEEP,
             size=11.5, tag=f"s18/пункт{i + 1}")
    media_panel(s, 7.10, 1.22, 5.70, 4.54,
                video=VIDEO / "f2-topology-optimization.mp4",
                poster=VIDEO / "f2-topology-optimization-poster.png",
                cap="Итерации оптимизации, CC0", tag="s18/ролик")
    gold_band(s, 0.55, 5.94, 12.25, 0.98,
              "Результат содержит ровно столько инженерного смысла, сколько "
              "было в этих шести пунктах.", size=20, tag="s18/вывод")
    speaker_notes(s, load_notes("s18"))


def build_s19(p):
    """Терминологическая ловушка: нейросети здесь нет."""
    s = blank(p)
    title(s, "Терминологическая ловушка: нейросети здесь нет", size=28,
          tag="s19/заголовок")
    lx, lw = 0.55, 7.55
    text_box(s, lx, 1.26, lw, 0.62,
             "Инженер, считающий, что форму придумал искусственный интеллект, "
             "делает две ошибки сразу:", size=16, color=DEEP,
             line_spacing=1.20, tag="s19/лид")
    for i, (ic, body) in enumerate([
        ("trending-down", "недооценивает свою ответственность\nза постановку"),
        ("trending-up", "переоценивает творческие\nспособности инструмента"),
    ]):
        x = lx + i * 3.92
        ocean_box(s, x, 1.96, 3.63, 1.46)
        add_icon(s, ic, x + 0.24, 2.46, 0.46)
        text_box(s, x + 0.86, 2.08, 2.55, 1.22, body, size=14.5, bold=True,
                 color=MID, line_spacing=1.22, anchor=MSO_ANCHOR.MIDDLE,
                 tag=f"s19/ошибка{i + 1}")
    ocean_box(s, lx, 3.58, lw, 1.22)
    text_box(s, lx + 0.26, 3.72, lw - 0.52, 0.96,
             "Ловушка работает и обратно: узнав, что генеративный дизайн — "
             "не нейросеть, легко расслабиться там, где внутри как раз "
             "обученная модель.", size=15.5, color=DEEP, line_spacing=1.24,
             tag="s19/б2")
    media_panel(s, 8.35, 1.26, 4.45, 3.54,
                image=SHOTS / "f2-ru-severstal-proekt-ai-revizor.jpg",
                cap="Иллюстрация к публикации: не раскрыто,\n"
                    "обученная это модель или проверка по правилам",
                cap_lines=2, tag="s19/фактура")
    gold_band(s, 0.55, 4.92, 12.25, 0.92,
              "Вид инструмента определяется не названием продукта, а тем, "
              "что внутри.", size=20, tag="s19/золото")
    ocean_box(s, 0.55, 6.02, 12.25, 0.94, fill=TEAL_TINT, stroke=TEAL)
    add_icon(s, "help-circle", 0.82, 6.26, 0.44, color="teal")
    text_box(s, 1.44, 6.14, 11.10, 0.72,
             "Публикация не раскрывает, обученная это модель или проверка "
             "по правилам. Правильная реакция — не догадка, а запрос "
             "технического описания.", size=15.5, color=DEEP,
             line_spacing=1.22, tag="s19/б4")
    speaker_notes(s, load_notes("s19"))


def build_s20(p):
    """Помощники внутри систем проектирования и генерация модели по описанию."""
    s = blank(p)
    title(s, "Копайлоты поверх систем проектирования и генерация модели "
             "по описанию", size=24, y=0.28, h=0.98, tag="s20/заголовок")
    cw, gap = 6.05, 0.15
    blocks = [
        (0, 1.38, 1.52, "bot-message-square", MID, SURFACE, LIGHT, "blue",
         "Помощник внутри системы",
         " — вызывает команды по просьбе на обычном языке. Полезен на рутине, "
         "которую легко описать словами и трудно щелчками мыши."),
        (1, 1.38, 1.52, "alert-triangle", DEEP, GOLD_TINT, GOLD, "gold",
         "Что воспроизведено:",
         " модель уверенно предлагала метод экспорта, которого в текущей "
         "версии интерфейса нет. Процесс падал, лицензия вешалась."),
        (0, 3.02, 1.94, "git-fork", TEAL, TEAL_TINT, TEAL, "teal",
         "Вторая половина механизма:",
         " при сбое та же модель бралась исправлять собственные обёртки. "
         "Проверяющим выступал тот, кто ошибся."),
        (1, 3.02, 1.94, "pen-tool", MID, SURFACE, LIGHT, "blue",
         "Генерация модели по описанию:",
         " фраза «кронштейн с двумя отверстиями под болт и полкой "
         "под датчик» не определяет геометрию однозначно даже для человека. "
         "Всё, чего в ней нет, модель достроит значением по умолчанию "
         "и не сообщит об этом."),
    ]
    for col, y, hh, ic, accent, fill, stroke, icol, head, body in blocks:
        x = 0.55 + col * (cw + gap)
        ocean_box(s, x, y, cw, hh, fill=fill, stroke=stroke)
        add_icon(s, ic, x + 0.24, y + 0.22, 0.44, color=icol)
        text_runs(s, x + 0.82, y + 0.18, cw - 1.06, hh - 0.36, [
            {"text": head, "size": 14, "bold": True, "color": accent},
            {"text": body, "size": 13.5},
        ], line_spacing=1.22, tag=f"s20/{head}")
    media_panel(s, 4.47, 5.02, 4.40, 2.18,
                image=SHOTS / "f2-ru-tflex-llm-agent-hallucination.png",
                cap="Кадр интерфейса из отчёта интегратора:\n"
                    "чертёж слева, трёхмерная модель справа", cap_lines=2,
                tag="s20/свидетельство")
    speaker_notes(s, load_notes("s20"))


def build_s21(p):
    """Два кронштейна с названной базой."""
    s = blank(p)
    title(s, "Два кронштейна с названной базой", size=29, tag="s21/заголовок")
    cw, gap = 3.93, 0.23
    cells = [
        ("918 → 326 граммов,\nминус 64%", GOLD, GOLD_TINT, GOLD,
         "Кронштейн навески: обе абсолютные величины названы "
         "в первоисточнике, жёсткость сохранена. Часть выигрыша дала смена "
         "стали на титановый сплав — разделить два вклада по источнику "
         "нельзя."),
        ("8 деталей в одну,\nмасса −40%, жёсткость +20%", DEEP, SURFACE, LIGHT,
         "База названа явно: серийный узел из восьми деталей. Главный "
         "выигрыш не в процентах, а в консолидации."),
        ("−70% массы\nв открытом конкурсе", TEAL, TEAL_TINT, TEAL,
         "— и абсолютных значений первоисточник не даёт вовсе. Один класс "
         "кейсов, два качества источника."),
    ]
    for i, (val, vcol, fill, stroke, body) in enumerate(cells):
        x = 0.55 + i * (cw + gap)
        ocean_box(s, x, 1.18, cw, 3.16, fill=fill, stroke=stroke)
        text_box(s, x + 0.22, 1.32, cw - 0.44, 1.10, val, size=18, bold=True,
                 color=vcol if vcol is not GOLD else DEEP,
                 align=PP_ALIGN.CENTER, line_spacing=1.10, tag=f"s21/число{i}")
        rect(s, x + 1.20, 2.54, cw - 2.40, 0.03, stroke)
        text_box(s, x + 0.22, 2.66, cw - 0.44, 1.64, body, size=13,
                 color=DEEP, line_spacing=1.24, tag=f"s21/текст{i}")
    media_panel(s, 0.55, 4.48, 6.02, 2.46,
                image=SHOTS / "f2-aero-a320-hinge.png",
                cap="Поле напряжений\nоптимизированной петли навески",
                cap_lines=2, tag="s21/свид1")
    media_panel(s, 6.78, 4.48, 6.02, 2.46,
                image=SHOTS / "f2-aero-ge-bracket.png",
                cap="Независимый разбор того же конкурса:\nрезультат "
                    "оптимизации и зоны высоких напряжений", cap_lines=2,
                tag="s21/свид2")
    speaker_notes(s, load_notes("s21"))


def build_s22(p):
    """Граница метода: модель планирует вычисление, но не выполняет его."""
    s = blank(p)
    title(s, "Граница метода: модель планирует вычисление, но не выполняет "
             "его", size=28, y=0.30, h=1.10, tag="s22/заголовок")
    cw, gap = 3.93, 0.23
    trio = [
        ("git-branch", "Ход решения модель\nвыстраивает.", TEAL, TEAL_TINT,
         TEAL, "teal"),
        ("equal-not", "Счёт портит\nмеханически.", MID, SURFACE, LIGHT, "blue"),
        ("ban", "«Не знаю»\nпочти не говорит.", DEEP, SURFACE, LIGHT, "blue"),
    ]
    for i, (ic, t, col, fill, stroke, icol) in enumerate(trio):
        x = 0.55 + i * (cw + gap)
        ocean_box(s, x, 1.46, cw, 1.42, fill=fill, stroke=stroke)
        add_icon(s, ic, x + 0.26, 1.94, 0.48, color=icol)
        text_box(s, x + 0.90, 1.62, cw - 1.16, 1.10, t, size=15.5, bold=True,
                 color=col, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.20,
                 tag=f"s22/трио{i}")
    ocean_box(s, 0.55, 3.02, 12.25, 1.10)
    text_runs(s, 0.90, 3.16, 11.55, 0.84, [
        {"text": "Ошибка приходит не как отказ и не как очевидная выдумка, "
                 "а как ", "size": 17},
        {"text": "правдоподобное число нужного порядка", "size": 18,
         "bold": True, "color": GOLD},
        {"text": ".", "size": 17},
    ], anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22, tag="s22/б2")
    gold_band(s, 0.55, 4.26, 12.25, 0.95,
              "Там, где есть допуск, «почти верно» равно «неверно» — а по "
              "самому ответу не видно, какой у вас случай.", size=18,
              tag="s22/б3")
    ocean_box(s, 0.55, 5.36, 12.25, 1.52, fill=TEAL_TINT, stroke=TEAL)
    text_box(s, 0.90, 5.50, 11.55, 0.40,
             "Отсюда узкий и твёрдый вывод: модель нельзя ставить источником "
             "истины по", size=16.5, bold=True, color=TEAL, tag="s22/лид4")
    for j, t in enumerate(["маркам материалов", "нормативным значениям",
                           "посадкам", "допускам"]):
        chip(s, 0.90 + j * 2.92, 6.04, 2.75, 0.56, t, fill=WHITE, stroke=TEAL,
             color=DEEP, size=14, tag=f"s22/запрет{j}")
    speaker_notes(s, load_notes("s22"))


def build_s23(p):
    """Провал фазы: мусор на входе — оптимальный мусор на выходе."""
    s = blank(p)
    title(s, "Провал фазы: мусор на входе — оптимальный мусор на выходе",
          size=26, y=0.30, h=1.02, tag="s23/заголовок")
    ocean_box(s, 0.55, 1.42, 12.25, 0.98)
    text_runs(s, 0.90, 1.56, 11.55, 0.72, [
        {"text": "Здесь нет выдумки. Метод детерминирован и честен.",
         "size": 18, "bold": True, "color": TEAL},
        {"text": "  Провал в том, что безупречно решена не та задача.",
         "size": 17},
    ], anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22, tag="s23/лид")
    stages = [
        ("Шаг 1", "постановка неполна", None),
        ("Шаг 2", "алгоритм сходится к оптимуму неполной постановки без "
                  "единого предупреждения", "alert-triangle"),
        ("Шаг 3", "результат выглядит убедительно", None),
        ("Шаг 4", "форма уходит дальше по фазам", None),
    ]
    y, hh = 2.56, 2.36
    aw = 0.46
    sw = (12.25 - 3 * aw) / 4
    for i, (head, body, ic) in enumerate(stages):
        x = 0.55 + i * (sw + aw)
        gold = (i == 1)
        ocean_box(s, x, y, sw, hh, fill=GOLD_TINT if gold else SURFACE,
                  stroke=GOLD if gold else LIGHT, stroke_pt=2.0 if gold else 1.5)
        rect(s, x + 0.18, y + 0.18, sw - 0.36, 0.50, GOLD if gold else MID,
             radius=True, radius_adj=0.22)
        text_box(s, x + 0.18, y + 0.18, sw - 0.36, 0.50, head, size=15,
                 bold=True, color=DEEP if gold else WHITE,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        if ic:
            add_icon(s, ic, x + sw / 2 - 0.22, y + 0.80, 0.44, color="gold")
            ty = y + 1.32
        else:
            ty = y + 0.86
        text_box(s, x + 0.22, ty, sw - 0.44, y + hh - 0.20 - ty, body,
                 size=12, color=DEEP, align=PP_ALIGN.CENTER,
                 line_spacing=1.24, tag=f"s23/шаг{i + 1}")
        if i < 3:
            arrow_r(s, x + sw + 0.05, y + hh / 2 - 0.20, aw - 0.10, 0.40,
                    fill=MID)
    ocean_box(s, 0.55, 5.08, 12.25, 1.00, fill=TEAL_TINT, stroke=TEAL)
    text_box(s, 0.90, 5.22, 11.55, 0.74,
             "Прямая переутяжелённая полка вызвала бы вопросы. Изящная "
             "оптимизированная вилка их не вызывает.", size=16.5, color=DEEP,
             anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22, tag="s23/контраст")
    gold_band(s, 0.55, 6.18, 12.25, 0.84,
              "«Оптимум найден» не равно «задача была та».", size=22,
              tag="s23/вывод")
    speaker_notes(s, load_notes("s23"))


def build_s24(p):
    """Задержка фазы ②: прибор есть, и он слеп."""
    s = blank(p)
    title(s, "Задержка фазы ②: прибор есть, и он слеп", size=29,
          tag="s24/заголовок")
    lx, lw = 0.55, 7.15
    ocean_box(s, lx, 1.25, lw, 1.32)
    text_runs(s, lx + 0.26, 1.37, lw - 0.52, 1.10, [
        {"text": "Задержка — секунды. Прибор — пересчёт модели. Градация "
                 "прибора — ", "size": 15.5},
        {"text": "зависимый", "size": 17, "bold": True, "color": GOLD},
        {"text": ": он построен на той же модели, которую проверяет.",
         "size": 15.5},
    ], line_spacing=1.24, tag="s24/б1")
    ocean_box(s, lx, 2.69, lw, 1.00)
    text_box(s, lx + 0.26, 2.81, lw - 0.52, 0.78,
             "Зелёный результат означает «новая геометрия согласована с тем, "
             "что я уже думал».", size=15.5, color=DEEP, line_spacing=1.24,
             tag="s24/б2")
    gold_band(s, lx, 3.83, lw, 1.15,
              "Нулевая задержка при нулевой чувствительности к той ошибке, "
              "которая здесь и совершается.", size=17, tag="s24/б3")
    media_panel(s, 7.95, 1.25, 4.85, 3.73,
                image=SHOTS / "e-f2-ge-proml-ideas-blade.png",
                cap="Расчёт, которым проверяют расчёт:\n"
                    "поле течения рядом с моделью лопатки", cap_lines=2,
                tag="s24/свидетельство")
    ocean_box(s, 0.55, 5.56, 12.25, 1.26, fill=TEAL_TINT, stroke=TEAL)
    add_icon(s, "help-circle", 0.85, 5.96, 0.48, color="teal")
    text_runs(s, 1.50, 5.74, 10.95, 0.92, [
        {"text": "Спрашивать быстрый прибор надо не «прошло ли», а ",
         "size": 17},
        {"text": "что именно он способен уронить", "size": 18, "bold": True,
         "color": TEAL},
        {"text": ".", "size": 17},
    ], anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22, tag="s24/б4")
    speaker_notes(s, load_notes("s24"))


# ============================================================
# ФАЗА ③ — РАСЧЁТ И СИМУЛЯЦИЯ, ДО ЖЕЛЕЗА
# ============================================================

def build_s25(p):
    divider(
        p, sid="s25", here=3,
        head="Фаза ③.\nРасчёт и симуляция —\nдо железа",
        frame="Первая фаза, где модель проверяют против физического закона. "
              "И последняя, где проверка не требует вещества.",
        tag="3 рабочих случая · 2 провала",
        media=("video", VIDEO / "f3-cfd-wing-sim.mp4",
               VIDEO / "f3-cfd-wing-sim-poster.png"),
        cap="Поле течения, настоящий расчёт, NASA",
        media_box=(8.30, 1.95, 4.55, 3.05))


def build_s26(p):
    """База: конечно-элементный расчёт и модель материала."""
    s = blank(p)
    title(s, "База: конечно-элементный расчёт и модель материала", size=28,
          tag="s26/заголовок")
    text_box(s, 0.55, 1.14, 12.25, 0.42,
             "Три свойства решателя, которые теряются при замене его "
             "обученной моделью:", size=16.5, bold=True, color=MID,
             tag="s26/лид")
    cw, gap = 3.93, 0.23
    trio = [
        ("ответ привязан к закону,\nа не к похожим случаям", "anchor",
         "— непохожая деталь не ухудшает качество ответа;"),
        ("погрешность измерима", "ruler",
         "— две сетки, и видно, относится ли число к детали или к сетке;"),
        ("результат прослеживаем", "git-commit-vertical",
         "— видно, из какого уравнения, сетки, материала и краевых условий "
         "он получился."),
    ]
    for i, (head, ic, body) in enumerate(trio):
        x = 0.55 + i * (cw + gap)
        card(s, x, 1.64, cw, 2.42, head, body, icon=ic, accent=MID,
             head_size=15.5, body_size=14.5, body_anchor=MSO_ANCHOR.MIDDLE,
             tag=f"s26/св{i + 1}")
    gold_band(s, 0.55, 4.76, 7.50, 1.42,
              "Число в отчёте — свойство пары «деталь плюс модель "
              "материала», а не свойство детали.", size=19, tag="s26/вывод")
    media_panel(s, 8.35, 4.26, 4.45, 2.62,
                image=SHOTS / "f3-energy-siemens-gamesa-wake-superres.jpg",
                cap="Объект, который считают, —\nофшорный ветропарк",
                cap_lines=2, tag="s26/фактура")
    speaker_notes(s, load_notes("s26"))


def build_s27(p):
    """База: краевые условия — главный источник ошибки."""
    s = blank(p)
    title(s, "База: краевые условия — главный источник ошибки", size=28,
          tag="s27/заголовок")
    ocean_box(s, 0.55, 1.18, 12.25, 1.46)
    text_runs(s, 0.90, 1.30, 11.55, 1.22, [
        {"text": "Расчёт с неверными краевыми условиями сходится.",
         "size": 18, "bold": True, "color": GOLD},
        {"text": " Сетка мельчится, величина стабилизируется, внутренняя "
                 "проверка говорит «решение получено» — и она права. Решение "
                 "получено. Для другой задачи.", "size": 16.5},
    ], line_spacing=1.24, tag="s27/б1")
    text_box(s, 0.55, 2.78, 12.25, 0.38, "Типовые ошибки:", size=16.5,
             bold=True, color=MID, tag="s27/лид2")
    errs = [
        ("anchor", "жёстко зажато то,\nчто сидит с зазором"),
        ("zap", "сила приложена\nв точку"),
        ("network", "склеено то, что\nможет разойтись"),
        ("filter", "посчитан не\nопределяющий режим"),
    ]
    for i, (ic, t) in enumerate(errs):
        x = 0.55 + i * 3.10
        ocean_box(s, x, 3.20, 2.95, 1.28)
        add_icon(s, ic, x + 0.22, 3.58, 0.44, color="teal")
        text_box(s, x + 0.78, 3.36, 1.95, 0.96, t, size=13.5, color=DEEP,
                 anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.20,
                 tag=f"s27/ошибка{i + 1}")
    ocean_box(s, 0.55, 4.62, 12.25, 1.30, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, 0.90, 4.76, 11.55, 1.02, [
        {"text": "Связанная задача не равна сумме отдельных.", "size": 17.5,
         "bold": True, "color": TEAL},
        {"text": " Там, где связь усиливающая, раздельный расчёт даёт "
                 "не «приблизительно верный», а качественно неверный ответ.",
         "size": 16.5},
    ], anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.24, tag="s27/б3")
    gold_band(s, 0.55, 6.02, 12.25, 0.90,
              "Грубая оценка на салфетке до запуска расчёта стоит пять минут "
              "и независима от решателя.", size=19, tag="s27/б4")
    speaker_notes(s, load_notes("s27"))


def build_s28(p):
    """Что даёт искусственный интеллект: суррогатная модель."""
    s = blank(p)
    title(s, "Что даёт искусственный интеллект: суррогатная модель", size=28,
          tag="s28/заголовок")
    lx, lw = 0.55, 6.05
    ocean_box(s, lx, 1.20, lw, 1.30)
    text_runs(s, lx + 0.26, 1.30, lw - 0.52, 1.12, [
        {"text": "288 расчётов течения", "size": 18, "bold": True,
         "color": GOLD},
        {"text": " — цена обучения. 244 на обучение, 20 на проверку, "
                 "20 на тест.", "size": 15},
    ], line_spacing=1.22, tag="s28/б1")
    ocean_box(s, lx, 2.56, lw, 1.26)
    text_runs(s, lx + 0.26, 2.68, lw - 0.52, 1.06, [
        {"text": "4,88% средней относительной ошибки", "size": 17,
         "bold": True, "color": GOLD},
        {"text": " по полному сопротивлению. ", "size": 15},
        {"text": "Около восьми секунд", "size": 16, "bold": True,
         "color": TEAL},
        {"text": " на одно предсказание.", "size": 15},
    ], line_spacing=1.22, tag="s28/б2")
    ocean_box(s, lx, 3.94, lw, 1.66, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, lx + 0.26, 4.06, lw - 0.52, 1.42, [
        {"text": "Вторая опора: ", "size": 15, "bold": True, "color": TEAL},
        {"text": "подбор диаметров и толщин трубчатых элементов опорной "
                 "конструкции — ", "size": 15},
        {"text": "масса 4 344 → 2 702, минус 38%", "size": 16, "bold": True,
         "color": DEEP},
        {"text": ", ошибка самого суррогата по девяти переменным ",
         "size": 15},
        {"text": "0,13–1,51%", "size": 16, "bold": True, "color": DEEP},
        {"text": ".", "size": 15},
    ], line_spacing=1.22, tag="s28/б3")
    media_panel(s, 6.85, 1.20, 5.95, 2.08,
                image=SHOTS / "f3-shipbuilding-ansys-simai-hull.png",
                cap="Предсказание суррогата против цели расчёта:\n"
                    "поле давления на корпусе", cap_lines=2, tag="s28/свид1")
    media_panel(s, 6.85, 3.40, 5.95, 2.50,
                image=SHOTS / "f3-oilgas-offshore-jacket-surrogate.png",
                cap="Исходный против оптимального проекта\n"
                    "по девяти трубчатым элементам", cap_lines=2,
                tag="s28/свид2")
    gold_band(s, 0.55, 6.02, 12.25, 0.92,
              "Суррогат не решает уравнение — он предсказывает его решение "
              "по архиву. Надёжен внутри области, из которой архив взят.",
              size=18, tag="s28/вывод")
    speaker_notes(s, load_notes("s28"))


def build_s29(p):
    """Границы: молчаливая ошибка и пропавший знаменатель."""
    s = blank(p)
    title(s, "Границы: молчаливая ошибка и пропавший знаменатель", size=28,
          tag="s29/заголовок")
    lx, lw = 0.55, 6.35
    ocean_box(s, lx, 1.18, lw, 1.62)
    text_runs(s, lx + 0.26, 1.32, lw - 0.52, 1.34, [
        {"text": "Решатель, которому задали бессмыслицу, не сходится или "
                 "выдаёт явно нефизичный результат. ", "size": 15},
        {"text": "Обученная модель всегда что-то возвращает — и возвращаемое "
                 "выглядит как правдоподобное поле.", "size": 16, "bold": True,
         "color": GOLD},
    ], line_spacing=1.24, tag="s29/б1")
    ocean_box(s, lx, 2.86, lw, 1.50)
    text_box(s, lx + 0.26, 2.98, lw - 0.52, 1.26,
             "Границу обучающей области нельзя надёжно определить снаружи: "
             "деталь, геометрически похожая на прошлые, может выпасть за неё "
             "из-за одного соотношения размеров.", size=15, color=DEEP,
             line_spacing=1.24, tag="s29/б2")
    ocean_box(s, lx, 4.48, lw, 1.52, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, lx + 0.26, 4.60, lw - 0.52, 1.28, [
        {"text": "«В сто тысяч раз» — пример отсутствующего знаменателя:",
         "size": 15, "bold": True, "color": TEAL},
        {"text": " быстрее какого решателя, на каком железе, при какой "
                 "требуемой точности? Проверяемая часть того же кейса — "
                 "коэффициент детерминации выше 0,97.", "size": 14.5},
    ], line_spacing=1.24, tag="s29/б3")
    media_panel(s, 7.15, 1.18, 5.65, 4.82,
                image=SHOTS / "f3-oilgas-shell-physicsnemo-ccs.png",
                cap="Панели вендора: ошибка и разброс\n"
                    "«суррогат против численной симуляции»", cap_lines=2,
                tag="s29/свидетельство")
    ocean_box(s, 0.55, 6.14, 12.25, 0.92, fill=GOLD_TINT, stroke=GOLD)
    rect(s, 0.55, 6.14, 0.07, 0.92, GOLD)
    text_box(s, 0.90, 6.24, 3.60, 0.72,
             "Три вопроса к любому\nускорению:", size=15.5, bold=True,
             color=DEEP, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.18,
             tag="s29/лид4")
    for j, t in enumerate(["относительно чего", "на каком классе задач",
                           "входит ли в счёт\nобучающий архив"]):
        chip(s, 4.60 + j * 2.76, 6.32, 2.60, 0.56, t, fill=WHITE, stroke=GOLD,
             color=DEEP, size=13, tag=f"s29/вопрос{j}")
    speaker_notes(s, load_notes("s29"))


def build_s30(p):
    """Физически-информированные сети: разбор ожиданий."""
    s = blank(p)
    title(s, "Физически-информированные сети: разбор ожиданий", size=28,
          tag="s30/заголовок")
    lx, lw = 0.55, 6.25
    ocean_box(s, lx, 1.18, lw, 1.18)
    text_box(s, lx + 0.26, 1.30, lw - 0.52, 0.96,
             "Идея: в функцию потерь добавляют штраф за невязку уравнения. "
             "Подача: «нейросеть, которая знает физику».", size=15,
             color=DEEP, line_spacing=1.24, tag="s30/б1")
    ocean_box(s, lx, 2.48, lw, 1.64, fill=GOLD_TINT, stroke=GOLD)
    rect(s, lx, 2.48, 0.07, 1.64, GOLD)
    text_runs(s, lx + 0.30, 2.60, lw - 0.60, 1.40, [
        {"text": "Наличие физики в функции потерь не равно решению "
                 "уравнения.", "size": 16.5, "bold": True},
        {"text": " Штраф — мягкое пожелание рядом с другими слагаемыми, "
                 "а не ограничение, которое обязано выполняться.", "size": 15},
    ], line_spacing=1.24, tag="s30/б2")
    text_box(s, lx, 4.24, lw, 0.38, "Ошибка на уравнении конвекции:",
             size=15.5, bold=True, color=MID, tag="s30/лид3")
    for j, (val, lab) in enumerate([("75,0%", "при коэффициенте 20"),
                                    ("89,7%", "при 30"),
                                    ("96,1%", "при 40")]):
        stat_tile(s, lx + j * 2.12, 4.66, 1.96, 1.24, val, lab,
                  value_size=23, label_size=11.5, tag=f"s30/число{j}")
    ocean_box(s, lx, 6.02, lw, 0.92, fill=SURFACE, stroke=LIGHT)
    text_box(s, lx + 0.26, 6.12, lw - 0.52, 0.72,
             "Авторы формулируют границу прямо: ошибка близка к ста процентам "
             "при коэффициенте выше примерно десяти.", size=14, color=DEEP,
             line_spacing=1.22, tag="s30/б4")
    media_panel(s, 7.05, 1.18, 5.75, 4.08,
                image=SHOTS / "f3-fail-pinn-convection-reaction-diffusion.png",
                cap="Предсказание при коэффициенте 30:\n"
                    "почти постоянное поле вместо бегущей волны", cap_lines=2,
                tag="s30/свидетельство")
    ocean_box(s, 7.05, 5.44, 5.75, 1.12, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, 7.35, 5.56, 5.15, 0.92, [
        {"text": "Настоящая ниша есть и она узкая: ", "size": 14.5,
         "bold": True, "color": TEAL},
        {"text": "обратные задачи, разреженные данные, согласование модели "
                 "с измерениями.", "size": 14},
    ], line_spacing=1.22, tag="s30/ниша")
    speaker_notes(s, load_notes("s30"))


def build_s31(p):
    """Провал фазы: отказы на эталонных задачах гидродинамики."""
    s = blank(p)
    title(s, "Провал фазы: отказы на эталонных задачах гидродинамики",
          size=28, tag="s31/заголовок")
    lx, lw = 0.55, 6.70
    ocean_box(s, lx, 1.15, lw, 1.56, fill=GOLD_TINT, stroke=GOLD)
    rect(s, lx, 1.15, 0.07, 1.56, GOLD)
    text_runs(s, lx + 0.32, 1.28, lw - 0.64, 1.32, [
        {"text": "32 часа обучения", "size": 21, "bold": True, "color": DEEP},
        {"text": " на современном ускорителе — и точность грубой сетки "
                 "шестнадцать на шестнадцать.", "size": 15},
    ], line_spacing=1.24, tag="s31/б1")
    ocean_box(s, lx, 2.82, lw, 1.44, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, lx + 0.28, 2.94, lw - 0.56, 1.22, [
        {"text": "Менее 20 секунд", "size": 19, "bold": True, "color": TEAL},
        {"text": " у традиционного решателя на ту же точность, на заметно "
                 "более слабом железе.", "size": 15},
    ], line_spacing=1.24, tag="s31/б2")
    ocean_box(s, lx, 4.38, lw, 1.58)
    text_runs(s, lx + 0.28, 4.50, lw - 0.56, 1.36, [
        {"text": "Срыв вихрей сеть не развила вовсе", "size": 16.5,
         "bold": True, "color": MID},
        {"text": " — выдала установившуюся картину там, где физика "
                 "нестационарна по существу. Коэффициент сопротивления "
                 "недооценён примерно на треть.", "size": 15},
    ], line_spacing=1.24, tag="s31/б3")
    media_panel(s, 7.50, 1.15, 5.30, 4.34,
                image=SHOTS / "f3-fail-pinn-cfd-barba-chuang.png",
                cap="Коэффициенты во времени: решатель развивает\n"
                    "периодический срыв, сеть остаётся плоской линией",
                cap_lines=2, tag="s31/свидетельство")
    ocean_box(s, 7.50, 5.62, 5.30, 1.34, fill=SURFACE, stroke=LIGHT)
    add_icon(s, "scan-eye", 7.74, 6.00, 0.44)
    text_box(s, 8.36, 5.72, 4.16, 1.14,
             "Отказ обнаружен только потому, что был эталон. На реальной "
             "детали он выглядел бы как цветная картина с правдоподобными "
             "значениями.", size=13, color=DEEP, line_spacing=1.22,
             tag="s31/б4")
    speaker_notes(s, load_notes("s31"))


def build_s32(p):
    """Задержка фазы ③: расчёт проверяется расчётом."""
    s = blank(p)
    title(s, "Задержка фазы ③: расчёт проверяется расчётом", size=29,
          tag="s32/заголовок")
    # Цепочка: независимость появляется только на испытании
    chain = [
        ("суррогат", "проверяют\nрешателем", MID),
        ("сеть", "проверяют\nрасчётом", MID),
        ("расчёт", "собой на другой\nсетке", MID),
        ("испытание", "первый независимый\nприбор", GOLD),
    ]
    y, hh = 1.22, 1.70
    aw = 0.46
    sw = (12.25 - 3 * aw) / 4
    for i, (head, body, col) in enumerate(chain):
        x = 0.55 + i * (sw + aw)
        gold = col is GOLD
        ocean_box(s, x, y, sw, hh, fill=GOLD_TINT if gold else SURFACE,
                  stroke=GOLD if gold else LIGHT, stroke_pt=2.0 if gold else 1.5)
        text_box(s, x + 0.20, y + 0.20, sw - 0.40, 0.46, head, size=18,
                 bold=True, color=DEEP if gold else MID, align=PP_ALIGN.CENTER,
                 tag=f"s32/звено{i}")
        text_box(s, x + 0.20, y + 0.76, sw - 0.40, 0.76, body, size=14,
                 color=DEEP, align=PP_ALIGN.CENTER, line_spacing=1.20,
                 tag=f"s32/звено{i}т")
        if i < 3:
            arrow_r(s, x + sw + 0.05, y + hh / 2 - 0.18, aw - 0.10, 0.36,
                    fill=LIGHT if i < 2 else GOLD)
    text_box(s, 0.55, 3.04, 12.25, 0.38,
             "Задержка: часы, в худшем случае дни.", size=16, bold=True,
             color=MID, tag="s32/задержка")
    ocean_box(s, 0.55, 3.50, 12.25, 1.46, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, 0.90, 3.64, 11.55, 1.18, [
        {"text": "Прибор зависимый:", "size": 17.5, "bold": True,
         "color": TEAL},
        {"text": " он разделяет с проверяемым геометрию, модель материала, "
                 "набор нагрузок и те же краевые условия. Если ошибка там — "
                 "оба расчёта ошибутся согласованно, и совпадение прочтут "
                 "как подтверждение.", "size": 16},
    ], line_spacing=1.24, tag="s32/б2")
    gold_band(s, 0.55, 5.12, 12.25, 0.98,
              "Задержка определяется не быстродействием ближайшего прибора, "
              "а расстоянием до первого независимого.", size=19,
              tag="s32/б3")
    ocean_box(s, 0.55, 6.24, 12.25, 0.90)
    add_icon(s, "ban", 0.85, 6.47, 0.44)
    text_box(s, 1.46, 6.34, 11.10, 0.70,
             "Проверять суррогат вторым суррогатом не работает: обученные "
             "на одном архиве, они экстраполируют в одну сторону.", size=15.5,
             color=DEEP, line_spacing=1.22, tag="s32/б4")
    speaker_notes(s, load_notes("s32"))


# ============================================================
# ФАЗА ④ — ИЗГОТОВЛЕНИЕ И ПОДГОТОВКА ПРОИЗВОДСТВА
# ============================================================

def build_s33(p):
    divider(
        p, sid="s33", here=4,
        head="Фаза ④.\nИзготовление и подготовка производства",
        frame="Прибор здесь настоящий и независимый. И срабатывает он "
              "на изготовленной детали.",
        tag="4 рабочих случая · 3 провала",
        media=("video", VIDEO / "f4-metal-printing.mp4",
               VIDEO / "f4-metal-printing-poster.png"),
        cap="Ванна расплава под лучом, NASA/JPL-Caltech",
        media_box=(8.30, 1.45, 4.55, 3.85), head_size=26)


def build_s34(p):
    """Фаза, которую легко пропустить, — и технологичность."""
    s = blank(p)
    title(s, "Фаза, которую легко пропустить, — и технологичность", size=28,
          tag="s34/заголовок")
    lx, lw = 0.55, 8.15
    ocean_box(s, lx, 1.18, lw, 1.64)
    text_runs(s, lx + 0.28, 1.30, lw - 0.56, 1.40, [
        {"text": "Технологичность относительна:", "size": 16.5, "bold": True,
         "color": GOLD},
        {"text": " деталь технологична по отношению к конкретному способу "
                 "и конкретному производству. Технологичная для литья может "
                 "быть нетехнологичной для фрезерования.", "size": 15.5},
    ], line_spacing=1.24, tag="s34/б1")
    for i, (head, ic, body) in enumerate([
        ("Литьё", "flask-conical",
         "— ломается не геометрия, а числа: допустимая стенка зависит "
         "от сплава и производства, а справочное значение выдаётся уверенно "
         "и без указания, для чего оно получено."),
        ("Механическая обработка", "cog",
         "— проверка геометрическая и точная: доступность поверхности "
         "инструментом заданного диаметра вычисляется, а не угадывается."),
    ]):
        x = lx + i * 4.15
        card(s, x, 2.94, 3.95, 2.42, head, body, icon=ic, accent=MID,
             head_size=16, body_size=13, body_anchor=MSO_ANCHOR.MIDDLE,
             tag=f"s34/{head}")
    media_panel(s, 9.00, 1.18, 3.80, 5.72,
                image=SHOTS / "s-f4-relativity-stargate-flaw.jpg",
                cap="Печатающая головка металлического\nпринтера: дуга "
                    "процесса и слоистая поверхность", cap_lines=2,
                tag="s34/фактура")
    gold_band(s, 0.55, 5.50, 8.15, 1.40,
              "Прибор, который скажет «эту геометрию наше производство "
              "не держит», — первая изготовленная деталь. Всё, что раньше, "
              "работает по накопленному опыту и разговору с технологом.",
              size=17, tag="s34/вывод")
    speaker_notes(s, load_notes("s34"))


def build_s35(p):
    """База: оснастка, усадка, чем измеряют деталь."""
    s = blank(p)
    title(s, "База: оснастка, усадка, чем измеряют деталь", size=29,
          tag="s35/заголовок")
    lx, lw = 0.55, 8.25
    ocean_box(s, lx, 1.18, lw, 0.96)
    text_runs(s, lx + 0.28, 1.30, lw - 0.56, 0.74, [
        {"text": "Оснастка", "size": 17, "bold": True, "color": MID},
        {"text": " — дорогая, долгая и привязанная к детали. Универсальной "
                 "пресс-формы под новую геометрию не существует.", "size": 15},
    ], line_spacing=1.22, tag="s35/б1")
    ocean_box(s, lx, 2.26, lw, 1.56, fill=GOLD_TINT, stroke=GOLD)
    rect(s, lx, 2.26, 0.07, 1.56, GOLD)
    text_runs(s, lx + 0.32, 2.38, lw - 0.64, 1.34, [
        {"text": "Деталь, изготовленная по безупречной модели, не совпадает "
                 "с моделью.", "size": 16.5, "bold": True},
        {"text": " Усадка при затвердевании и остаточные напряжения "
                 "от неравномерного охлаждения. Деталь уходит от размера "
                 "в момент, когда её освобождают.", "size": 15},
    ], line_spacing=1.22, tag="s35/б2")
    media_panel(s, 9.10, 1.18, 3.70, 2.50,
                image=SHOTS / "f4-ru-odk-pd8-blade-vision.jpg",
                cap="Роботизированный контроль\nдеталей двигателя",
                cap_lines=2, tag="s35/фактура")
    text_box(s, 0.55, 3.98, 12.25, 0.38, "Три прибора фазы:", size=16.5,
             bold=True, color=MID, tag="s35/лид3")
    tools = [
        ("ruler", "координатная машина", "геометрия снаружи"),
        ("scan-eye", "томография", "внутренние дефекты,\nне разрушая"),
        ("flask-conical", "металлография", "структура, разрушая образец"),
    ]
    for i, (ic, head, body) in enumerate(tools):
        x = 0.55 + i * 4.11
        ocean_box(s, x, 4.40, 3.91, 1.46)
        add_icon(s, ic, x + 0.24, 4.60, 0.46, color="teal")
        text_box(s, x + 0.86, 4.56, 2.80, 0.44, head, size=15.5, bold=True,
                 color=TEAL, anchor=MSO_ANCHOR.MIDDLE, tag=f"s35/прибор{i}")
        text_box(s, x + 0.28, 5.06, 3.35, 0.68, body, size=13.5, color=DEEP,
                 line_spacing=1.20, tag=f"s35/прибор{i}т")
    gold_band(s, 0.55, 5.98, 12.25, 0.96,
              "Все три работают на существующей детали. Томография не скажет, "
              "какие режимы дадут пористость; она скажет, есть ли пористость "
              "в том, что напечатано.", size=17, tag="s35/вывод")
    speaker_notes(s, load_notes("s35"))


# ============================================================
# Сборка
# ============================================================

ORDER = [
    build_s01, build_s02, build_s03, build_s04, build_s05, build_s06,
    build_s07, build_s08, build_s09, build_s10, build_s11, build_s12,
    build_s13, build_s14, build_s15, build_s16, build_s17, build_s18,
    build_s19, build_s20, build_s21, build_s22, build_s23, build_s24,
    build_s25, build_s26, build_s27, build_s28, build_s29, build_s30,
    build_s31, build_s32, build_s33, build_s34, build_s35,
]


def main():
    p = setup_pres()
    for fn in ORDER:
        fn(p)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    p.save(str(OUT))
    print(f"собрано слайдов: {len(p.slides.__iter__.__self__._sldIdLst)}"
          if False else f"собрано слайдов: {len(ORDER)}")
    print(f"файл: {OUT}")
    if MISSING_MEDIA:
        print("\n!!! ОТСУТСТВУЮЩЕЕ МЕДИА:")
        for m in MISSING_MEDIA:
            print("   ", m)
    if WARNINGS:
        print(f"\nпредупреждения раскладки ({len(WARNINGS)}):")
        for w in WARNINGS:
            print("   ", w)
    else:
        print("\nпредупреждений раскладки нет")
    return 0


if __name__ == "__main__":
    sys.exit(main())
