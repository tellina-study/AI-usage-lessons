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

import yaml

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


# ── измерение текста настоящими метриками Liberation Sans ─────────────
# (`Arial` в PPTX рендерится Liberation Sans — метрически совместим;
#  см. notes/mcp-limitations.md [#223-10])
_LO_FONTS = Path("/home/harness/.local/libreoffice-portable/share/fonts/truetype")
_TTF = {False: _LO_FONTS / "LiberationSans-Regular.ttf",
        True: _LO_FONTS / "LiberationSans-Bold.ttf"}
_FCACHE = {}
LH = 1.19          # натуральная высота строки Liberation Sans, в кеглях
SAFE = 1.04        # запас на расхождение разметки с измерением


def _font(bold):
    if bold not in _FCACHE:
        from PIL import ImageFont
        _FCACHE[bold] = ImageFont.truetype(str(_TTF[bold]), 200)
    return _FCACHE[bold]


def text_w(text, size, bold=False):
    """Ширина строки в пунктах."""
    return _font(bold).getlength(text) / 200.0 * size


def n_lines(text, size, w_in, bold=False):
    """Сколько строк займёт абзац в рамке шириной w_in дюймов."""
    maxw = w_in * 72.0
    words = text.split()
    if not words:
        return 1
    lines, cur = 1, words[0]
    for wd in words[1:]:
        t = cur + " " + wd
        if text_w(t, size, bold) <= maxw:
            cur = t
        else:
            lines += 1
            cur = wd
    return lines


def _est_height(text, size, width_in, line_spacing, bold=False):
    """Высота текстового блока в дюймах по настоящим метрикам шрифта."""
    if width_in <= 0:
        return 0.0
    rows = sum(n_lines(p, size, width_in, bold) for p in text.split("\n"))
    return rows * size * line_spacing * LH / 72.0 * SAFE


def fit_size(text, w, h, *, hi=18.0, lo=11.0, line_spacing=1.22, bold=False,
             floor=9.0, tag=None):
    """Крупнейший кегль, при котором текст укладывается в рамку w × h."""
    f = round(hi * 2) / 2
    while f > floor:
        if _est_height(text, f, w, line_spacing, bold) <= h:
            if f < lo and tag:
                WARNINGS.append(f"[кегль] {tag}: {f:.1f} < {lo:.1f} — тесно")
            return f
        f -= 0.5
    if tag:
        WARNINGS.append(f"[кегль] {tag}: не влезает даже при {floor:.1f}")
    return floor


def text_box(slide, x, y, w, h, text, *, size=16, bold=False, italic=False,
             color=DEEP, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
             line_spacing=1.18, tag=None):
    est = _est_height(text, size, w, line_spacing, bold)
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
    paras, cur, cur_sz, cur_bd = [], "", 0.0, False
    for c in runs:
        if c.get("newpara") and (cur or cur_sz):
            paras.append((cur, cur_sz, cur_bd))
            cur, cur_sz, cur_bd = "", 0.0, False
        cur += c["text"]
        cur_sz = max(cur_sz, c.get("size", 16))
        cur_bd = cur_bd or bool(c.get("bold"))
    paras.append((cur, cur_sz or 16, cur_bd))
    est = sum(_est_height(t, sz, w, line_spacing, bd)
              for t, sz, bd in paras)
    big = max(sz for _, sz, _ in paras)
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
    est = _est_height(text, size, w - 0.14, 1.05, bold)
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
          color=DEEP, align=PP_ALIGN.LEFT, tag=None, lo=22.0):
    """Заголовок-утверждение. Кегль подбирается под длину строки из файла
    слайда: заголовки правятся в `slides/`, и подгонять их руками нельзя."""
    size = fit_size(text, w, h, hi=size, lo=lo, line_spacing=1.12, bold=True,
                    tag=tag)
    text_box(slide, x, y, w, h, text, size=size, bold=True, color=color,
             align=align, line_spacing=1.12, tag=tag)
    return size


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
# ИСТОЧНИК ИСТИНЫ ВИДИМОГО ТЕКСТА — slides/sNN-*.md
# Заголовок берётся из поля `title` вступления файла, видимые абзацы и
# подписи — из раздела «## Видимый текст слайда», заметки — из «## Заметки
# лектора», медиа — из поля `media`. В сборщике литералов видимого текста
# быть не должно: правка файла слайда обязана доходить до деки.
# ============================================================

_ITALIC = re.compile(r"^\*(?!\*)(.+?)\*$")


class SlideMD:
    """Разобранный файл слайда."""

    def __init__(self, sid, meta, heading, lines, caps, table, notes):
        self.sid = sid
        self.meta = meta
        self.title = (meta.get("title") or "").strip()
        self.heading = heading          # «# Фаза ①. …» у дивайдеров
        self.lines = lines              # видимые абзацы по порядку
        self.caps = caps               # *курсивные* строки: подписи и источники
        self.table = table             # [[ячейка, …], …] — первая строка шапка
        self.notes = notes
        m = str(meta.get("media") or "none").strip()
        if m in ("", "none", "None"):
            self.media_kind, self.media, self.poster = None, None, None
        elif m.endswith(".mp4"):
            self.media_kind = "video"
            self.media = ROOT / m
            self.poster = ROOT / m.replace(".mp4", "-poster.png")
        else:
            self.media_kind, self.media, self.poster = "image", ROOT / m, None

    def cap(self, i=0, default=""):
        return self.caps[i] if i < len(self.caps) else default


_MD_CACHE = {}


def load_slide_md(sid):
    if sid in _MD_CACHE:
        return _MD_CACHE[sid]
    files = sorted(SLIDES_DIR.glob(f"{sid}-*.md"))
    if not files:
        raise FileNotFoundError(f"нет файла слайда {sid}")
    raw = files[0].read_text(encoding="utf-8")
    fm = re.match(r"---\n(.*?)\n---\n", raw, re.S)
    meta = yaml.safe_load(fm.group(1)) if fm else {}
    if "## Видимый текст слайда" not in raw:
        raise ValueError(f"{files[0].name}: нет раздела «Видимый текст слайда»")
    body = raw.split("## Видимый текст слайда")[1].split("## Заметки лектора")[0]
    notes = load_notes(sid)
    heading, lines, caps, table = None, [], [], []
    for p in (l.strip() for l in body.strip().split("\n")):
        if not p:
            continue
        if p.startswith("# "):
            heading = p[2:].strip()
        elif p.startswith("|"):
            cells = [c.strip() for c in p.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue                      # разделительная строка таблицы
            table.append(cells)
        elif _ITALIC.match(p):
            caps.append(_ITALIC.match(p).group(1).strip())
        else:
            lines.append(p)
    md = SlideMD(sid, meta, heading, lines, caps, table, notes)
    _MD_CACHE[sid] = md
    return md


# ── разбор разметки абзаца ────────────────────────────────────────────────

def md_chunks(text):
    """'a **b** *c*' → [(текст, жирный, курсив), …]."""
    out = []
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            out.append((part[2:-2], True, False))
        elif part.startswith("*") and part.endswith("*"):
            out.append((part[1:-1], False, True))
        elif part.startswith("`") and part.endswith("`"):
            out.append((part[1:-1], False, False))
        else:
            out.append((part, False, False))
    return out


def plain(text):
    """Снять разметку, оставив слова."""
    return "".join(t for t, _, _ in md_chunks(text))


def runs_md(text, *, size=16, color=DEEP, accent=GOLD, accent_size=None,
            italic_color=None):
    """Абзац файла слайда → прогоны для text_runs: **жирное** акцентом."""
    out = []
    for t, bold, italic in md_chunks(text):
        cfg = {"text": t, "size": size}
        if bold:
            cfg.update(size=accent_size or size, bold=True, color=accent)
        elif italic:
            cfg.update(italic=True, color=italic_color or LIGHT)
        else:
            cfg["color"] = color
        out.append(cfg)
    return out


def runs_hl(text, frag, *, size=16, color=DEEP, accent=GOLD, accent_size=None):
    """Тот же абзац, но акцент ставится на названном куске текста."""
    flat = plain(text)
    i = flat.find(frag)
    if i < 0:
        WARNINGS.append(f"[акцент] «{frag}» не найден в «{flat[:40]}…»")
        return [{"text": flat, "size": size, "color": color}]
    out = []
    if flat[:i]:
        out.append({"text": flat[:i], "size": size, "color": color})
    out.append({"text": frag, "size": accent_size or size, "bold": True,
                "color": accent})
    if flat[i + len(frag):]:
        out.append({"text": flat[i + len(frag):], "size": size,
                    "color": color})
    return out


def bold_head(text):
    """'**Шапка:** тело' → ('Шапка:', 'тело'). Жирного нет → (None, текст)."""
    ch = md_chunks(text)
    if ch and ch[0][1]:
        rest = "".join(t for t, _, _ in ch[1:]).strip()
        return ch[0][0].strip(), rest
    return None, text.strip()


def after_colon(text):
    """'Лид: a · b · c' → ('Лид:', 'a · b · c') по первому двоеточию."""
    head, rest = bold_head(text)
    if head and head.rstrip().endswith(":"):
        return head, rest
    flat = plain(text)
    i = flat.find(":")
    if i < 0:
        return None, flat
    return flat[:i + 1], flat[i + 1:].strip()


def items(text, sep=" · "):
    """Перечисление через точку-разделитель → список кусков."""
    return [t.strip(" .") for t in text.split(sep.strip()) if t.strip(" .")]


def sentences(text, n=None):
    """Абзац → предложения (разметка снята). n задаёт ожидаемое число."""
    flat = plain(text).strip()
    parts = [s.strip() for s in re.split(r"(?<=[.!?])\s+", flat) if s.strip()]
    if n is not None and len(parts) != n:
        WARNINGS.append(f"[разбор] ожидалось {n} предложений, вышло "
                        f"{len(parts)}: «{flat[:50]}…»")
    return parts


def runs_in(text, w, h, *, hi=18.0, lo=13.0, accent=GOLD, accent_delta=1.0,
            color=DEEP, line_spacing=1.24, tag=None):
    """Прогоны абзаца с кеглем, подобранным под рамку w × h.
    Мерим по акцентному (увеличенному и жирному) кеглю — иначе промах,
    см. notes/mcp-limitations.md [#223-10]."""
    bold = "**" in text
    d = accent_delta if bold else 0.0
    flat = plain(text)
    sz = round(hi * 2) / 2
    while sz > 9.0:
        if _est_height(flat, sz + d, w, line_spacing, bold) <= h:
            break
        sz -= 0.5
    if sz < lo and tag:
        WARNINGS.append(f"[кегль] {tag}: {sz:.1f} < {lo:.1f} — тесно")
    return runs_md(text, size=sz, color=color, accent=accent,
                   accent_size=sz + d)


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
    ("⑦", "Сборка"),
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


def divider(p, *, sid, here, media_box=None, head_w=None, head_size=30,
            cap_lines=None):
    """Разделитель раздела. Весь текст — из файла слайда: заголовок берётся
    из «# …», рамка смысла — из абзацев, тег — из строки с разделителем «·»,
    подпись — из курсивной строки. Медиа — из поля `media` того же файла.
    Без медиа текстовая колонка идёт во всю ширину и крупнее."""
    md = load_slide_md(sid)
    s = blank(p)
    set_bg(s, SURFACE)
    head = md.heading or md.title
    head = re.sub(r"^(Фаза\s+[①-⑨]\.)\s+", r"\1\n", head)
    tag = next((l for l in md.lines if "·" in l), None)
    frame = "\n".join(plain(l) for l in md.lines if l is not tag)
    has_media = md.media_kind is not None and media_box is not None
    if has_media:
        num_x, num_w, num_size = 0.40, 2.50, 190
        hx, hy = 2.95, 1.46
        hw = head_w or (media_box[0] - hx - 0.45)
        head_hi, frame_hi, frame_y = head_size, 17.0, 3.46
    else:
        num_x, num_w, num_size = 0.55, 3.10, 230
        hx, hy = 3.95, 1.30
        hw = head_w or (SLIDE_W - hx - 0.70)
        head_hi, frame_hi, frame_y = head_size + 8, 21.0, 3.62
    text_box(s, num_x, 0.55, num_w, 4.10, NAV[here][0], size=num_size,
             bold=True, color=OUTLINE, align=PP_ALIGN.CENTER, line_spacing=1.0)
    hsize = fit_size(head, hw, 2.00, hi=head_hi, lo=24.0, line_spacing=1.10,
                     bold=True, tag=sid + "/заголовок")
    text_box(s, hx, hy, hw, 2.00, head, size=hsize, bold=True, color=DEEP,
             line_spacing=1.10, tag=sid + "/заголовок")
    fh = 1.34 if has_media else 1.50
    rect(s, hx, frame_y, 0.06, fh, TEAL)
    fsize = fit_size(frame, hw - 0.30, fh, hi=frame_hi, lo=13.0,
                     line_spacing=1.28, tag=sid + "/рамка")
    text_box(s, hx + 0.26, frame_y, hw - 0.26, fh, frame, size=fsize,
             color=MID, line_spacing=1.28, tag=sid + "/рамка")
    if tag:
        tsz = 14.5 if has_media else 17.0
        tagw = text_w(plain(tag), tsz, True) / 72.0 + 0.80
        chip(s, hx, frame_y + fh + 0.26, min(hw, tagw), 0.48 + (0 if has_media
             else 0.16), plain(tag), fill=GOLD, color=DEEP, size=tsz,
             tag=sid + "/метка")
    if has_media:
        bx, by, bw, bh = media_box
        if md.media_kind == "video":
            media_panel(s, bx, by, bw, bh, video=md.media, poster=md.poster,
                        cap=md.cap(), cap_lines=cap_lines, tag=sid)
        else:
            media_panel(s, bx, by, bw, bh, image=md.media, cap=md.cap(),
                        cap_lines=cap_lines, tag=sid)
    nav_bar(s, here)
    speaker_notes(s, md.notes)
    return s


def media_panel(slide, x, y, w, h, *, image=None, video=None, poster=None,
                cap=None, cap_lines=None, tag=None, fill=WHITE, pad=0.18):
    """Рамка-мотив с медиа и подписью. Рамка подгоняется под пропорции
    самого файла и центрируется в отведённом месте — иначе широкий кадр
    висит в пустой высокой рамке (видно на первом проходе s10/s20/s28)."""
    cap = plain(cap) if cap else None
    src = Path(poster if video else image) if (video or image) else None
    ratio = None
    if src and src.exists():
        try:
            with Image.open(src) as im:
                iw, ih = im.size
            ratio = ih / iw
        except Exception:
            ratio = None
    cap_h = 0.36 if cap else 0.0
    if ratio:
        # высота подписи зависит от ширины рамки, а ширина — от высоты
        # под картинку: сходимся за два-три шага, рамка не выходит за место
        iw_in = ih_in = 0.0
        for _ in range(4):
            bh = h - 2 * pad - cap_h
            iw_in = min(w - 2 * pad, max(0.6, bh) / ratio)
            ih_in = iw_in * ratio
            rows = cap_lines or (n_lines(cap, 11.5, iw_in) if cap else 0)
            new_cap = (0.30 * rows + 0.06) if cap else 0.0
            if abs(new_cap - cap_h) < 0.01:
                break
            cap_h = new_cap
        pw = iw_in + 2 * pad
        ph = ih_in + 2 * pad + cap_h
        px = x + (w - pw) / 2
        py = y + (h - ph) / 2
    else:
        pw, ph, px, py = w, h, x, y
        if cap:
            rows = cap_lines or n_lines(cap, 11.5, pw - 2 * pad)
            cap_h = 0.30 * rows + 0.06
    ocean_box(slide, px, py, pw, ph, fill=fill)
    iw_box, ih_box = pw - 2 * pad, ph - 2 * pad - cap_h
    if video:
        box = add_video(slide, video, poster, px + pad, py + pad, iw_box,
                        ih_box, tag=tag)
    else:
        box = add_image(slide, image, px + pad, py + pad, iw_box, ih_box,
                        tag=tag)
    if cap:
        text_box(slide, px + pad, py + ph - pad - cap_h + 0.02, iw_box, cap_h,
                 cap, size=11.5, italic=True, color=LIGHT,
                 align=PP_ALIGN.CENTER, line_spacing=1.12,
                 tag=(tag or "") + "/подпись")
    return box


def slide_media(slide, md, x, y, w, h, *, cap=None, cap_lines=None, tag=None):
    """Кадр слайда в отведённом ему месте — тем же приёмом, что у дивайдера:
    ролик идёт с постером, снимок вписывается в рамку-мотив.

    Вызывать только когда кадр у слайда задан (`if md.media:`). Место под
    кадр всюду необязательное: без кадра раскладка обязана идти прежней
    широкой колонкой, а не оставлять пустую коробку. 2026-10-06.
    """
    if md.media_kind == "video":
        return media_panel(slide, x, y, w, h, video=md.media, poster=md.poster,
                           cap=cap, cap_lines=cap_lines, tag=tag)
    return media_panel(slide, x, y, w, h, image=md.media, cap=cap,
                       cap_lines=cap_lines, tag=tag)


# ============================================================
# РАЗДЕЛ 0 — ВХОД
# ============================================================

def build_s01(p):
    """Обложка-герой: кронштейн, который показывают как работу нейросети."""
    md = load_slide_md("s01")
    s = blank(p)
    set_bg(s, WHITE)
    # Герой — правая полоса во всю высоту: 5,60 x 7,50 = 42 кв. дюйма = 42%.
    hx, hw = 7.733, 5.60
    add_image_cover(s, md.media, hx, 0, hw, SLIDE_H, tag="s01/герой")
    rect(s, hx, 6.72, hw, 0.78, DEEP)
    text_box(s, hx + 0.25, 6.90, hw - 0.50, 0.42, md.cap(), size=12.5,
             italic=True, color=WHITE, align=PP_ALIGN.CENTER,
             tag="s01/подпись")
    rect(s, hx - 0.06, 0, 0.06, SLIDE_H, TEAL)
    # Левая колонка: надзаголовок и название — из первой строки файла слайда
    over, _, name = plain(md.lines[0]).partition(".")
    text_box(s, 0.70, 0.80, 6.60, 0.40, over.strip().upper(), size=18,
             bold=True, color=TEAL, tag="s01/надзаголовок")
    rect(s, 0.72, 1.28, 0.80, 0.055, TEAL)
    title(s, name.strip().replace(": ", ":\n"), x=0.70, y=1.72, w=6.70,
          h=1.90, size=30, lo=24.0, tag="s01/заголовок")
    rect(s, 0.72, 3.80, 0.06, 2.70, OUTLINE)
    runs = runs_md(md.lines[1], size=17.5)
    tail = runs_hl(md.lines[2], "1904 году", size=17.5)
    tail[0] = dict(tail[0], newpara=True, space_before=14)
    text_runs(s, 0.98, 3.80, 6.35, 2.70, runs + tail, line_spacing=1.28,
              tag="s01/текст")
    speaker_notes(s, md.notes)


def build_s02(p):
    """Карта лекции — девять шагов изделия. Ролик снят, сетка во всю ширину."""
    md = load_slide_md("s02")
    s = blank(p)
    title(s, md.title, size=30, tag="s02/заголовок")
    steps = items(md.lines[0]) + items(md.lines[1]) + items(md.lines[2])
    if len(steps) != 9:
        WARNINGS.append(f"[s02] шагов вышло {len(steps)}, ожидалось 9")
    gx, gy, cw, ch, gap = 0.55, 1.30, 3.93, 1.20, 0.19
    for i, label in enumerate(steps):
        col, row = i % 3, i // 3
        x = gx + col * (cw + gap)
        y = gy + row * (ch + gap)
        ocean_box(s, x, y, cw, ch, fill=SURFACE if i else TEAL_TINT,
                  stroke=LIGHT if i else TEAL)
        sz = fit_size(label, cw - 0.44, ch - 0.26, hi=17.0, lo=13.0,
                      line_spacing=1.16, bold=True, tag=f"s02/шаг{i + 1}")
        text_box(s, x + 0.22, y + 0.10, cw - 0.44, ch - 0.20, label, size=sz,
                 bold=True, color=DEEP, align=PP_ALIGN.CENTER,
                 anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.16,
                 tag=f"s02/шаг{i + 1}")
        if col < 2:
            arrow_r(s, x + cw + 0.015, y + ch / 2 - 0.09, 0.16, 0.18,
                    fill=LIGHT)
    # Полоса замыкания петли — необязательный элемент: если пятой строки в
    # слайде нет, полоса не рисуется, золотая врезка остаётся на своём месте
    # и над ней просто больше воздуха. Прежде отсутствие строки роняло сборку
    # с IndexError. Переделка под новую ось сняла эту строку ради бюджета в
    # пять строк, и оказалось, что раскладка жёстко требовала ровно пяти.
    # 2026-10-06.
    if len(md.lines) > 4:
        loop = plain(md.lines[4])
        ocean_box(s, 0.55, 5.42, 12.25, 0.84, fill=TEAL_TINT, stroke=TEAL)
        add_icon(s, "git-fork", 0.85, 5.62, 0.44, color="teal")
        text_box(s, 1.50, 5.52, 10.90, 0.64, loop, size=17, color=DEEP,
                 anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.20, tag="s02/петля")
    else:
        WARNINGS.append("[s02] пятой строки нет — полоса замыкания петли не "
                        "нарисована; проверить, не нужна ли она под новой осью")
    q = plain(md.lines[3])
    gold_band(s, 0.55, 6.34, 12.25, 0.90, q,
              size=fit_size(q, 11.60, 0.42, hi=19.0, lo=15.0,
                            line_spacing=1.20, bold=True, tag="s02/вопрос"),
              tag="s02/вопрос")
    speaker_notes(s, md.notes)


def build_s03(p):
    """Заземление: из чего состоит работа над изделием и чем её держат.

    Три равные карточки. Прежде первая строилась стопкой чипов через «×» —
    форма под произведение «вероятность × влияние × обнаружимость» из
    Лекции 4. Под новой осью произведения нет, в карточке оставался один
    чип, и она читалась полупустой рядом с двумя залитыми текстом.
    Выровнено 2026-10-06: все три карточки идут одним и тем же приёмом.
    """
    md = load_slide_md("s03")
    s = blank(p)
    # Заголовок в одну строку: карточки начинаются с 1.25", и второй ряд
    # заголовка уходил под них. Предупреждения при этом не было — по высоте
    # своей рамки заголовок укладывался. Поймано осмотром снимка.
    title(s, md.title, size=29, h=0.84, tag="s03/заголовок")
    # Место под кадр — приёмом s26: нижняя врезка ужимается до левой колонки,
    # кадр встаёт справа от неё теми же числами (врезка 7,50 — кадр с 8,35
    # шириной 4,45). Карточки при кадре поднимаются на четверть дюйма: под
    # заголовком в одну строку этот запас всё равно пустует, а кадру он даёт
    # высоту. Без кадра всё остаётся как было. 2026-10-06.
    cx, cw, gap = 0.55, 3.93, 0.23
    cy, chh = (1.10 if md.media else 1.32), 3.39
    for i, (line, ic, accent, icol) in enumerate([
        (md.lines[0], "list-checks", MID, "blue"),
        (md.lines[1], "scan-eye", MID, "blue"),
        (md.lines[2], "alert-triangle", TEAL, "teal"),
    ]):
        head, body = bold_head(line)
        x = cx + i * (cw + gap)
        bsz = fit_size(plain(body), cw - 0.48, chh - 1.30, hi=20.0, lo=15.0,
                       line_spacing=1.24, tag=f"s03/к{i + 1}")
        card(s, x, cy, cw, chh, (head or "").rstrip(":"), body, icon=ic,
             accent=accent, head_size=17, body_size=bsz, icon_color=icol,
             body_anchor=MSO_ANCHOR.MIDDLE, tag=f"s03/к{i + 1}")
    q = plain(md.lines[3])
    if md.media:
        gold_band(s, 0.55, 4.86, 7.50, 1.56, q,
                  size=fit_size(q, 6.92, 1.46, hi=26.0, lo=18.0,
                                line_spacing=1.20, bold=True, tag="s03/вопрос"),
                  tag="s03/вопрос")
        slide_media(s, md, 8.35, 4.64, 4.45, 2.78, cap=md.cap() or None,
                    tag="s03/кадр")
    else:
        gold_band(s, 0.55, 5.14, 12.25, 1.56, q, size=26, tag="s03/вопрос")
    speaker_notes(s, md.notes)


def build_s04(p):
    """Keystone — шкала задержки обнаружения, два ряда. Таблица из файла."""
    md = load_slide_md("s04")
    s = blank(p)
    title(s, md.title, size=28, y=0.32, h=0.70, tag="s04/заголовок")
    text_box(s, 0.55, 1.04, 12.25, 0.60, plain(md.lines[0]), size=14.5,
             bold=True, color=MID, line_spacing=1.20, tag="s04/оговорка")
    heads, rows = md.table[0], md.table[1:]
    # Место под кадр — приёмом s34: таблица ужимается до левой колонки
    # (8,25 дюйма), кадр встаёт правее теми же числами (с 9,00 шириной 3,80)
    # и по высоте идёт вровень с таблицей. Шапка в узких колонках переходит
    # на две строки — поэтому при кадре она выше. Оговорка над таблицей и
    # золотая врезка под ней остаются во всю ширину. Без кадра таблица
    # прежняя. 2026-10-06.
    if md.media:
        widths, hh = [2.55, 2.90, 2.80], 0.72
    else:
        widths, hh = [3.30, 4.45, 4.50], 0.56
    icons = ["gauge", "terminal", "cog"]
    tx, ty, rh = 0.55, 1.76, 0.60
    x = tx
    for name, w, ic in zip(heads, widths, icons):
        rect(s, x, ty, w, hh, MID)
        add_icon(s, ic, x + 0.16, ty + 0.11, 0.34, color="white")
        text_box(s, x + 0.60, ty, w - 0.72, hh, name, size=15, bold=True,
                 color=WHITE, anchor=MSO_ANCHOR.MIDDLE, tag="s04/шапка")
        x += w
    for i, row in enumerate(rows):
        y = ty + hh + i * rh
        x = tx
        for j, (val, w) in enumerate(zip(row, widths)):
            if j == 0:
                rect(s, x, y, w, rh, TEAL_TINT, stroke=WHITE, stroke_pt=1.2)
                text_box(s, x + 0.22, y, w - 0.40, rh, val, size=14.5,
                         bold=True, color=DEEP, anchor=MSO_ANCHOR.MIDDLE,
                         tag="s04/стадия")
            else:
                rect(s, x, y, w, rh, WHITE if i % 2 == 0 else SURFACE,
                     stroke=OUTLINE, stroke_pt=1.0)
                text_box(s, x + 0.22, y, w - 0.40, rh, val, size=14.5,
                         color=DEEP, anchor=MSO_ANCHOR.MIDDLE,
                         tag="s04/ячейка")
            x += w
    if md.media:
        slide_media(s, md, 9.00, ty, 3.80, hh + len(rows) * rh,
                    cap=md.cap() or None, tag="s04/кадр")
    gold_band(s, 0.55, 6.02, 12.25, 0.88, plain(md.lines[1]), size=21,
              tag="s04/вывод")
    speaker_notes(s, md.notes)


_NUM_SPAN = re.compile(
    r"((?:больше|около|примерно|менее)?\s?\d+[,.]?\d*\s+"
    r"(?:секунд\w*|минут\w*|час\w*|сут\w*|дня|дней|недел\w*|месяц\w*|год\w*|лет))")


def build_s05(p):
    """В разработке задержка распределена — три хвоста с источниками."""
    md = load_slide_md("s05")
    s = blank(p)
    title(s, md.title, size=27, y=0.30, h=1.00, tag="s05/заголовок")
    # Место под кадр. Строки-случаи сузить нечем: в каждой по две строки
    # текста, и отъём двух с лишним дюймов ширины переводит их на три —
    # поэтому кадр идёт приёмом s26, справа от нижней врезки. Высоту ему
    # отдаёт полоса под заголовком: заголовок в одну строку, и до лида там
    # пустует почти полдюйма — при кадре лид и строки поднимаются на 0,44.
    # Без кадра всё остаётся как было. 2026-10-06.
    lead, tail = bold_head(md.lines[0])
    lead_y, y = (1.00, 1.50) if md.media else (1.42, 1.94)
    text_box(s, 0.55, lead_y, 12.25, 0.44, lead, size=19, bold=True, color=MID,
             tag="s05/лид")
    rows = items(tail)
    srcs = items(plain(md.cap()))
    icons = ["box", "server", "file-stack"]
    for i, row in enumerate(rows):
        ocean_box(s, 0.55, y, 12.25, 1.22)
        add_icon(s, icons[i % len(icons)], 0.80, y + 0.38, 0.44)
        m = _NUM_SPAN.search(row)
        if m:
            runs = runs_hl(row, m.group(1).strip(), size=16, accent_size=18)
        else:
            runs = runs_md(row, size=16)
        text_runs(s, 1.42, y + 0.16, 11.20, 0.76, runs, line_spacing=1.20,
                  tag=f"s05/строка{i + 1}")
        if i < len(srcs):
            text_box(s, 1.42, y + 0.86, 11.20, 0.28, f"({srcs[i]})", size=12,
                     italic=True, color=LIGHT, tag="s05/источник")
        y += 1.30
    by, bw = (5.42, 7.50) if md.media else (5.90, 12.25)
    ocean_box(s, 0.55, by, bw, 0.96, fill=TEAL_TINT, stroke=TEAL)
    text_box(s, 0.90, by + 0.10, bw - 0.70, 0.76, plain(md.lines[1]), size=18,
             bold=True, color=DEEP, anchor=MSO_ANCHOR.MIDDLE,
             line_spacing=1.20, tag="s05/вывод")
    if md.media:
        # Курсивная строка слайда — список источников к трём случаям, он уже
        # разобран выше построчно; подписью к кадру она быть не может.
        # Подпись кадра — отдельная, вторая курсивная строка файла слайда.
        slide_media(s, md, 8.35, 5.42, 4.45, 2.00, cap=md.cap(1) or None,
                    tag="s05/кадр")
    speaker_notes(s, md.notes)


def build_s06(p):
    """Проверить нечем, пока деталь не изготовлена.

    Ролик чистой комнаты снят (решение владельца 2026-10-05), на его место
    и файл слайда, и каркас ставят снимок двигателя крупным планом: вещество,
    которое уже появилось, — пока его нет, проверять нечего. Сборщик этот
    снимок не вставлял, и слайд оставался единственным местом деки, где
    объявленное медиа не доходило до показа. Снимок занимает правую колонку
    нижней полосы, а два рычага встали друг под другом во всю её ширину."""
    md = load_slide_md("s06")
    s = blank(p)
    title(s, md.title, size=30, tag="s06/заголовок")
    tops = sentences(md.lines[0], 3)
    cw, gap = 3.93, 0.23
    for i, t in enumerate(tops):
        x = 0.55 + i * (cw + gap)
        ocean_box(s, x, 1.50, cw, 1.56)
        add_icon(s, ["factory", "ruler", "scan-eye"][i % 3], x + 0.24, 1.70,
                 0.44, color="blue")
        sz = fit_size(t, cw - 0.48, 0.86, hi=16.5, lo=13.0,
                      line_spacing=1.24, tag=f"s06/верх{i + 1}")
        text_box(s, x + 0.24, 2.18, cw - 0.48, 0.86, t, size=sz, color=DEEP,
                 line_spacing=1.24, tag=f"s06/верх{i + 1}")
    gold_band(s, 0.55, 3.26, 12.25, 1.00, plain(md.lines[1]), size=21,
              tag="s06/золото")
    lead, rest = after_colon(md.lines[2])
    lw = 8.30                               # левая колонка нижней полосы
    text_box(s, 0.55, 4.48, lw, 0.40, lead, size=17, bold=True, color=MID,
             tag="s06/рычаги")
    lev = [t.strip(" .;").lstrip("и ") for t in rest.split(";") if t.strip()]
    for i, body in enumerate(lev):
        y = 4.98 + i * 0.92
        ocean_box(s, 0.55, y, lw, 0.86)
        add_icon(s, ["scan-eye", "trending-down"][i % 2], 0.81, y + 0.20,
                 0.46, color="teal")
        sz = fit_size(body, lw - 1.18, 0.70, hi=17.0, lo=13.5,
                      line_spacing=1.24, tag=f"s06/рычаг{i + 1}")
        text_box(s, 1.47, y + 0.08, lw - 1.18, 0.70, body, size=sz,
                 color=DEEP, line_spacing=1.24, anchor=MSO_ANCHOR.MIDDLE,
                 tag=f"s06/рычаг{i + 1}")
    # Вещество, которое уже появилось: снимок из файла слайда — в правой
    # колонке той же полосы, правым краем вровень с золотой выноской.
    media_panel(s, 9.08, 4.48, 3.72, 2.28, image=md.media, tag="s06/медиа")
    speaker_notes(s, md.notes)


def build_s07(p):
    """Линза: решает заданное уравнение или угадывает по примерам.
    Обе колонки — таблица из файла слайда."""
    md = load_slide_md("s07")
    s = blank(p)
    title(s, md.title, size=27, y=0.30, h=1.06, tag="s07/заголовок")
    # Место под кадр: обе колонки таблицы сужаются, кадр встаёт третьей
    # колонкой справа и по высоте идёт вровень с таблицей (приём s34).
    # Ячейки здесь короткие — при 4,30 дюйма ни одна не выходит за строку
    # таблицы, поэтому ужимается именно таблица, а не кегль. Золотая
    # врезка внизу остаётся во всю ширину. Без кадра всё как было.
    # 2026-10-06.
    heads, rows = md.table[0], md.table[1:]
    if md.media:
        lx, rx, cw = 0.55, 5.05, 4.30
    else:
        lx, rx, cw = 0.55, 6.78, 6.02
    ty, hh, rh = 1.50, 0.66, 0.74
    cols = [(lx, MID, "function-square"), (rx, TEAL, "brain")]
    for (x, col, ic), head in zip(cols, heads):
        rect(s, x, ty, cw, hh, col, radius=True, radius_adj=0.10)
        add_icon(s, ic, x + 0.20, ty + 0.13, 0.40, color="white")
        text_box(s, x + 0.70, ty, cw - 0.88, hh, head, size=16, bold=True,
                 color=WHITE, anchor=MSO_ANCHOR.MIDDLE, tag="s07/шапка")
    for i, row in enumerate(rows):
        y = ty + hh + i * rh
        marked = any("**" in c for c in row)
        for (x, col, _), cell in zip(cols, row):
            rect(s, x, y, cw, rh, SURFACE if marked else WHITE,
                 stroke=OUTLINE, stroke_pt=1.0)
            text_runs(s, x + 0.26, y, cw - 0.48, rh,
                      runs_md(cell, size=15.5, accent=col), anchor=MSO_ANCHOR.MIDDLE,
                      line_spacing=1.18, tag=f"s07/пара{i + 1}")
    if md.media:
        slide_media(s, md, 9.65, ty, 3.15, hh + len(rows) * rh,
                    cap=md.cap() or None, tag="s07/кадр")
    gold_band(s, 0.55, 6.04, 12.25, 0.88, plain(md.lines[0]), size=19,
              tag="s07/суррогат")
    speaker_notes(s, md.notes)


# ============================================================
# ФАЗА ① — ТРЕБОВАНИЯ И КОНЦЕПТ
# ============================================================

def build_s08(p):
    # Ролик примерки обтекателя снят (решение владельца 2026-10-05), но место
    # под кадр у дивайдера фазы ① теперь есть — ровно то же, что у дивайдера
    # фазы ② (s16). Пока в файле слайда `media: "none"`, `divider` сам уводит
    # раскладку в широкую колонку: номер крупнее, заголовок и рамка смысла во
    # всю ширину — то есть без кадра слайд остаётся прежним.
    #
    # Рамка кадра у́же, чем у s16 (3,60 против 4,70, правым краем вровень):
    # рамка смысла у этого дивайдера несёт два абзаца против одного у s16 —
    # 191 знак против 96. При колонке кадра в 4,70 текстовой колонке
    # достаётся 5,00, и кегль рамки падает до 12 пунктов (предупреждение
    # «тесно»); при 3,60 текст идёт в 13,5. Отступление от образца здесь
    # ради читаемости, а не ради вкуса. 2026-10-06.
    divider(p, sid="s08", here=1, head_size=34,
            media_box=(9.20, 1.60, 3.60, 3.70))


def build_s09(p):
    """База фазы: четыре понятия. Изображение снято (на диске лежало
    групповое фото вместо заявленного требования) — сетка 2×2 во всю ширину.

    Место под кадр — широкая полоса внизу. Четыре карточки здесь плотно
    набраны текстом: сузить их на колонку нельзя (кегль тела падает до 11,5),
    а ужать по высоте можно лишь на четверть дюйма. Поэтому кадр идёт не
    рамкой-мотивом, вписанной по пропорциям файла — в полосе такой высоты она
    схлопнулась бы до полутора дюймов ширины, — а полосой с обрезкой по
    длинной стороне, тем же приёмом, которым на обложке стоит герой (s01).
    Высоту полосе отдаёт запас под заголовком: он в одну строку, и при кадре
    сетка поднимается на 0,40. Без кадра сетка стоит как прежде. 2026-10-06.
    """
    md = load_slide_md("s09")
    s = blank(p)
    title(s, md.title, size=27, y=0.30, h=1.00, tag="s09/заголовок")
    gx, cw, chh, gap = 0.55, 6.02, 2.32, 0.24
    gy = 1.06 if md.media else 1.46
    icons = ["file-check", "layers", "ruler", "badge-check"]
    accent_frag = "чем и при каких условиях будет проверяться"
    for i, line in enumerate(md.lines[:4]):
        head, body = bold_head(line)
        col, row = i % 2, i // 2
        x = gx + col * (cw + gap)
        y = gy + row * (chh + gap)
        ocean_box(s, x, y, cw, chh)
        add_icon(s, icons[i], x + 0.26, y + 0.24, 0.44)
        text_box(s, x + 0.86, y + 0.24, cw - 1.12, 0.46, head or "", size=18,
                 bold=True, color=MID, anchor=MSO_ANCHOR.MIDDLE,
                 tag=f"s09/шапка{i + 1}")
        bw, bh = cw - 0.52, chh - 1.04
        sz = fit_size(plain(body), bw, bh, hi=19.0, lo=14.0,
                      line_spacing=1.26, bold=True,
                      tag=f"s09/тело{i + 1}")
        if accent_frag in body:
            runs = runs_hl(body, accent_frag, size=sz)
        else:
            runs = runs_md(body, size=sz)
        text_runs(s, x + 0.26, y + 0.84, bw, bh, runs, line_spacing=1.26,
                  anchor=MSO_ANCHOR.MIDDLE, tag=f"s09/тело{i + 1}")
    if md.media:
        cap = plain(md.cap())
        band_y = gy + 2 * chh + gap + 0.12
        band_h = 7.30 - band_y - (0.40 if cap else 0.0)
        add_image_cover(s, md.media, gx, band_y, 12.25, band_h, tag="s09/полоса")
        if cap:
            caption(s, gx, band_y + band_h + 0.06, 12.25, cap,
                    align=PP_ALIGN.RIGHT, size=11.5, tag="s09/подпись")
    speaker_notes(s, md.notes)



def build_s09a(p):
    """База фазы, вторая половина: против чего считают прочность.

    ДОГОВОР РАСКЛАДКИ — пять блоков видимого текста, по номерам:
      lines[0..2] — три карточки в ряд, каждая формы «**Шапка** тело»
                    (жирная шапка в начале абзаца, остальное телом);
      lines[3]    — бирюзовая полоса, формы «**Лид:** тело» (жирный лид
                    с двоеточием; без двоеточия лид уйдёт в тело целиком);
      lines[4]    — золотая врезка, одна короткая фраза без разметки.
    Подписей у слайда нет: строка источников не нужна (содержание базовое,
    называемой работы под ним не стоит), и первая *курсивная* строка,
    если она появится, пойдёт подписью к кадру.

    Карточки собраны вручную, а не `card()`: шапка здесь полужирная, а
    `card()` отмеряет ей высоту по светлому начертанию и на двухстрочной
    шапке режет текст (поймано на первом прогоне s11b). Высота шапки тут
    мерится тем же начертанием, которым рисуется, и тело встаёт под неё.

    Место под кадр необязательное, приёмом s14/s15: бирюзовая полоса
    ужимается до левой колонки 7,50 и становится глубже (на узкой колонке
    её абзац идёт на строку длиннее), кадр встаёт справа от неё во всю её
    высоту, а золотая врезка уходит под обоих во всю ширину. Карточки при
    кадре ниже на 0,50 — высоту отдаёт им запас, который иначе съела бы
    пустота под врезкой. Без кадра карточки выше, полоса и врезка идут во
    всю ширину. 2026-10-07.
    """
    md = load_slide_md("s09a")
    s = blank(p)
    title(s, md.title, size=27, y=0.30, h=0.74, tag="s09a/заголовок")
    has = bool(md.media)
    gx, cw, gap = 0.55, 3.93, 0.23
    cy, chh = 1.10, (2.70 if has else 3.20)
    style = [("layers", MID, SURFACE, LIGHT, "blue"),
             ("scale", TEAL, TEAL_TINT, TEAL, "teal"),
             ("circle-alert", DEEP, GOLD_TINT, GOLD, "gold")]
    parts, heads = [], []
    for line in md.lines[:3]:
        head, body = bold_head(line)
        head = (head or "").rstrip(":")
        hh = max(0.44, _est_height(head, 17.0, cw - 1.06, 1.14, bold=True))
        parts.append((head, plain(body), hh))
        heads.append(hh)
    body_h = chh - 0.22 - max(heads) - 0.12 - 0.22
    body_sz = min(fit_size(b, cw - 0.48, body_h, hi=16.0, lo=12.5,
                           line_spacing=1.24) for _, b, _ in parts)
    for i, (head, body, hh) in enumerate(parts):
        ic, accent, fill, stroke, icol = style[i]
        x = gx + i * (cw + gap)
        ocean_box(s, x, cy, cw, chh, fill=fill, stroke=stroke)
        add_icon(s, ic, x + 0.24, cy + 0.22, 0.42, color=icol)
        text_box(s, x + 0.78, cy + 0.22, cw - 1.06, hh, head, size=17,
                 bold=True, color=accent, anchor=MSO_ANCHOR.MIDDLE,
                 line_spacing=1.14, tag=f"s09a/шапка{i + 1}")
        by = cy + 0.22 + max(heads) + 0.12
        text_box(s, x + 0.24, by, cw - 0.48, cy + chh - 0.22 - by, body,
                 size=body_sz, color=DEEP, line_spacing=1.24,
                 tag=f"s09a/тело{i + 1}")
    # полоса: забытый случай коэффициентом запаса не закрывается
    ty = cy + chh + 0.14
    tw = 7.50 if has else 12.25
    th = 1.98 if has else 1.60
    ocean_box(s, gx, ty, tw, th, fill=TEAL_TINT, stroke=TEAL)
    lead, rest = after_colon(md.lines[3])
    lead = lead or ""
    lh = max(0.44, _est_height(lead, 18.0, tw - 0.64, 1.18, bold=True))
    text_box(s, gx + 0.32, ty + 0.16, tw - 0.64, lh, lead, size=18,
             bold=True, color=TEAL, line_spacing=1.18, tag="s09a/лид4")
    rb_y = ty + 0.16 + lh + 0.10
    rb_h = ty + th - 0.14 - rb_y
    sz = fit_size(rest, tw - 0.64, rb_h, hi=17.0, lo=13.0, line_spacing=1.26,
                  tag="s09a/тело4")
    text_box(s, gx + 0.32, rb_y, tw - 0.64, rb_h, rest, size=sz, color=DEEP,
             line_spacing=1.26, tag="s09a/тело4")
    if has:
        slide_media(s, md, 8.35, ty, 4.45, th, cap=md.cap() or None,
                    tag="s09a/кадр")
    # врезка: мусор на входе — оптимальный мусор на выходе
    gy = ty + th + 0.14
    gh = min(0.96, 7.26 - gy)
    q = plain(md.lines[4])
    gold_band(s, gx, gy, 12.25, gh, q,
              size=fit_size(q, 11.67, gh - 0.10, hi=24.0, lo=18.0,
                            line_spacing=1.20, bold=True, tag="s09a/вывод"),
              tag="s09a/вывод")
    speaker_notes(s, md.notes)


def build_s09b(p):
    """Сертификационный базис и три формы подтверждения соответствия.

    ДОГОВОР РАСКЛАДКИ — шесть блоков видимого текста, по номерам:
      lines[0]    — верхняя рамка-лид во всю ширину, свободный абзац
                    (**жирное** внутри подхватывается бирюзовым акцентом);
      lines[1..3] — три карточки в ряд; шапка каждой обязана быть формы
                    «**Название · стадия**» — часть до точки-разделителя
                    идёт названием формы, часть после встаёт плашкой
                    стадии («до материализации» · «на образце» · «чужое
                    прошлое»). Без разделителя плашка не рисуется, и тело
                    поднимается на её место;
      lines[4]    — золотая врезка, одна фраза без разметки;
      lines[5]    — бирюзовая полоса, формы «**Лид:** тело».
    Подписей у слайда нет по той же причине, что у s09a; первая
    *курсивная* строка, если появится, пойдёт подписью к кадру.

    Место под кадр необязательное, приёмом s12: золотая врезка и
    бирюзовая полоса ужимаются до левой колонки 8,25, кадр встаёт справа
    от них узкой колонкой 3,80 во всю их высоту. Колонка здесь 8,25, а не
    7,50, как у соседей: на 7,50 полоса остатка переходит на пятую строку
    и кегль падает до десяти пунктов. Карточки при кадре ниже на 0,20 —
    четвёртая строка полосы берёт высоту у них. Без кадра врезка и полоса
    идут во всю ширину. 2026-10-07.
    """
    md = load_slide_md("s09b")
    s = blank(p)
    title(s, md.title, size=28, y=0.28, h=0.74, tag="s09b/заголовок")
    has = bool(md.media)
    gx, lw = 0.55, 12.25
    # лид: внешний барьер и два условия к инструменту
    ly, lh = 1.08, 1.46
    ocean_box(s, gx, ly, lw, lh, fill=WHITE, stroke=LIGHT)
    add_icon(s, "shield-check", gx + 0.32, ly + (lh - 0.52) / 2, 0.52)
    # Кегль подбирается по акцентному прогону (`runs_in`), а не по голому
    # тексту: в лиде два полужирных куска, и подбор по светлому начертанию
    # обещает три строки там, где выходит четыре (поймано прогоном).
    text_runs(s, gx + 1.06, ly + 0.15, lw - 1.50, lh - 0.30,
              runs_in(md.lines[0], lw - 1.50, lh - 0.30, hi=17.0, lo=13.0,
                      accent=TEAL, accent_delta=0.0, line_spacing=1.24,
                      tag="s09b/лид"),
              line_spacing=1.24, anchor=MSO_ANCHOR.MIDDLE, tag="s09b/лид")
    # три формы подтверждения: название, плашка стадии, тело
    cy, chh, cw, gap = ly + lh + 0.14, (2.30 if has else 2.46), 3.93, 0.23
    style = [("function-square", MID, SURFACE, LIGHT, "blue"),
             ("flask-conical", TEAL, TEAL_TINT, TEAL, "teal"),
             ("git-branch", DEEP, GOLD_TINT, GOLD, "gold")]
    parts = []
    for line in md.lines[1:4]:
        head, body = bold_head(line)
        name, _, stage = (head or "").partition("·")
        parts.append((name.strip(), stage.strip(), plain(body)))
    chip_h = 0.36 if any(st for _, st, _ in parts) else 0.0
    # Плашка стадии идёт ПОД названием формы, не поверх него: название
    # занимает свои 0,42 от 0,20, и плашка начинается с 0,70. На первом
    # прогоне она стояла на 0,46 и наезжала на название и значок.
    body_h = chh - 0.70 - (chip_h + 0.06 if chip_h else 0.0) - 0.42
    body_sz = min(fit_size(b, cw - 0.48, body_h, hi=15.5, lo=12.0,
                           line_spacing=1.24) for _, _, b in parts)
    for i, (name, stage, body) in enumerate(parts):
        ic, accent, fill, stroke, icol = style[i]
        x = gx + i * (cw + gap)
        ocean_box(s, x, cy, cw, chh, fill=fill, stroke=stroke)
        add_icon(s, ic, x + 0.24, cy + 0.20, 0.40, color=icol)
        text_box(s, x + 0.76, cy + 0.20, cw - 1.00, 0.42, name, size=17,
                 bold=True, color=accent, anchor=MSO_ANCHOR.MIDDLE,
                 tag=f"s09b/форма{i + 1}")
        by = cy + 0.70
        if stage:
            chip(s, x + 0.24, by, cw - 0.48, chip_h, stage, fill=WHITE,
                 stroke=accent, color=DEEP, size=12,
                 tag=f"s09b/стадия{i + 1}")
            by += chip_h + 0.06
        text_box(s, x + 0.24, by, cw - 0.48, cy + chh - 0.26 - by, body,
                 size=body_sz, color=DEEP, line_spacing=1.24,
                 tag=f"s09b/тело{i + 1}")
    # вывод про непригодность и остаток запрета
    nw = 8.25 if has else lw
    gy, gh = cy + chh + 0.14, 0.80
    q = plain(md.lines[4])
    gold_band(s, gx, gy, nw, gh, q,
              size=fit_size(q, nw - 0.58, gh - 0.10, hi=21.0, lo=15.0,
                            line_spacing=1.20, bold=True, tag="s09b/вывод"),
              tag="s09b/вывод")
    ty = gy + gh + 0.14
    th = 7.26 - ty
    ocean_box(s, gx, ty, nw, th, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, gx + 0.32, ty + 0.13, nw - 0.64, th - 0.26,
              runs_in(md.lines[5], nw - 0.64, th - 0.26, hi=16.5, lo=12.5,
                      accent=TEAL, line_spacing=1.24, tag="s09b/остаток"),
              anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.24, tag="s09b/остаток")
    if has:
        slide_media(s, md, 9.00, gy, 3.80, ty + th - gy,
                    cap=md.cap() or None, tag="s09b/кадр")
    speaker_notes(s, md.notes)

def build_s10(p):
    """Что ИИ в этой фазе действительно умеет. Второе изображение снято
    по разгрузке — остался один кадр интерфейса, шире и ниже.

    Место под кадр здесь было, но схлопывалось. Рамка 9,75 × 3,32 вдвое
    шире своей высоты, а кадр (788 × 543) — в полтора; рамка подгоняется
    под пропорции файла, упирается в высоту, и из девяти с лишним дюймов
    ширины кадру доставалось два с половиной. Хуже того, подпись в узкой
    рамке переносится на большее число строк, от этого рамка под кадр ещё
    ниже, а подпись ещё длиннее: сходимость в `media_panel` на четвёртом
    шаге обрывается, и подписи отводится 1,26 дюйма при нужных 0,89 —
    отсюда пустая коробка под текстом. Лечится местом, а не кодом: рамка
    сужена до 6,90 и углублена до 3,90 (пропорции, близкие к кадру),
    карточки над ней ужаты до своей же измеренной высоты. Кадр выходит
    3,80 × 2,62 вместо 2,47 × 1,70 — вдвое с лишним по площади, подпись
    укладывается в три строки и сходимость доходит до конца. 2026-10-06.
    """
    md = load_slide_md("s10")
    s = blank(p)
    title(s, md.title, size=27, y=0.30, h=0.78, tag="s10/заголовок")
    cw, gap = 3.93, 0.23
    # Средняя карточка несла границу («запрещено»), под новой осью несёт
    # выигрыш — иконка сменена на file-text. Палитра не тронута намеренно:
    # выбор цвета — решение дизайнера, не оркестратора. 2026-10-06.
    style = [("badge-check", TEAL, TEAL_TINT, TEAL, "teal"),
             ("file-text", MID, SURFACE, LIGHT, "blue"),
             ("file-search", DEEP, GOLD_TINT, GOLD, "gold")]
    body_sz = min(fit_size(plain(bold_head(l)[1]), cw - 0.48, 1.18, hi=14.5,
                           lo=11.5, line_spacing=1.24) for l in md.lines[:3])
    for i, line in enumerate(md.lines[:3]):
        head, body = bold_head(line)
        ic, accent, fill, stroke, icol = style[i]
        x = 0.55 + i * (cw + gap)
        card(s, x, 1.14, cw, (2.24 if md.media else 2.42),
             (head or "").rstrip(":"), body, icon=ic,
             accent=accent, fill=fill, stroke=stroke, head_size=16,
             body_size=body_sz, icon_color=icol, body_anchor=MSO_ANCHOR.MIDDLE,
             tag=f"s10/к{i + 1}")
    if md.media:
        slide_media(s, md, 3.20, 3.50, 6.90, 3.90, cap=md.cap() or None,
                    tag="s10/свидетельство")
    speaker_notes(s, md.notes)


def build_s11(p):
    """Успехи с названной базой. Свидетельство снято как нечитаемое —
    числа остались, источник назван словами в подписи."""
    md = load_slide_md("s11")
    s = blank(p)
    title(s, md.title, size=30, tag="s11/заголовок")
    lw, rw, gap = 6.90, 5.35, 0.21
    lx, rx = 0.55, 0.55 + 6.90 + 0.21
    # слева — два измеренных результата, справа — два пилота без результата
    for i, (line, y, hh) in enumerate([(md.lines[0], 1.28, 2.42),
                                       (md.lines[1], 3.88, 1.72)]):
        head, body = bold_head(line)
        ocean_box(s, lx, y, lw, hh)
        hsz = 26 if i == 0 else 22
        text_box(s, lx + 0.30, y + 0.16, lw - 0.60, 0.62, head, size=hsz,
                 bold=True, color=GOLD, tag=f"s11/число{i + 1}")
        sz = fit_size(plain(body), lw - 0.60, hh - 1.00, hi=16.5, lo=13.5,
                      line_spacing=1.24, tag=f"s11/тело{i + 1}")
        text_runs(s, lx + 0.30, y + 0.86, lw - 0.60, hh - 1.02,
                  runs_md(body, size=sz, accent=DEEP), line_spacing=1.24,
                  anchor=MSO_ANCHOR.MIDDLE, tag=f"s11/тело{i + 1}")
    head3, body3 = bold_head(md.lines[2])
    ocean_box(s, rx, 1.28, rw, 4.32, fill=TEAL_TINT, stroke=TEAL)
    add_icon(s, "circle-slash", rx + 0.32, 1.54, 0.50, color="teal")
    text_box(s, rx + 0.32, 2.26, rw - 0.64, 0.56, (head3 or "").rstrip(":"),
             size=19, bold=True, color=TEAL, line_spacing=1.16,
             tag="s11/пилоты")
    sz = fit_size(plain(body3), rw - 0.64, 2.30, hi=17.0, lo=14.0,
                  line_spacing=1.26, tag="s11/пилоты-тело")
    text_box(s, rx + 0.32, 2.96, rw - 0.64, 2.40, plain(body3), size=sz,
             color=DEEP, line_spacing=1.26, tag="s11/пилоты-тело")
    # Место под кадр — приёмом s26, справа от нижней врезки. Три блока над
    # ней сузить нечем: левые держат по числу с разбором, правый — честный
    # остаток на 280 знаков, и при узкой колонке он уходит за десять строк.
    # Поэтому кадру достаётся нижняя полоса: врезка вывода и строка
    # источников ужимаются до левой колонки, кадр встаёт правее.
    # Строка источников при этом переходит на две строки — ей отводится
    # своя высота, за подпись к кадру она не выдаётся. Без кадра врезка и
    # источники идут во всю ширину, как прежде. 2026-10-06.
    q = plain(md.lines[3])
    if md.media:
        gold_band(s, 0.55, 5.78, 7.50, 0.94, q,
                  size=fit_size(q, 6.92, 0.84, hi=22.0, lo=16.0,
                                line_spacing=1.20, bold=True, tag="s11/вывод"),
                  tag="s11/вывод")
        text_box(s, 0.55, 6.82, 7.50, 0.56, plain(md.cap()), size=12.5,
                 italic=True, color=LIGHT, align=PP_ALIGN.RIGHT,
                 tag="s11/источники")
        slide_media(s, md, 8.35, 5.60, 4.45, 1.82, cap=md.cap(1) or None,
                    tag="s11/кадр")
    else:
        gold_band(s, 0.55, 5.78, 12.25, 0.94, q, size=22, tag="s11/вывод")
        caption(s, 0.55, 6.86, 12.25, plain(md.cap()), align=PP_ALIGN.RIGHT,
                size=12.5, tag="s11/источники")
    speaker_notes(s, md.notes)



def build_s11a(p):
    """Разбор своим слайдом: 208 страниц за сутки — и что уехало вправо.

    ДОГОВОР РАСКЛАДКИ — пять блоков видимого текста, по номерам:
      lines[0]    — левая плитка числа, формы «**Число** тело»: жирная
                    шапка идёт крупно в золотой рамке, остальное телом;
      lines[1]    — верхняя полоса правой колонки, свободный абзац с
                    **жирным** началом (кегль подбирается по акценту);
      lines[2..4] — три полосы правой колонки, каждая формы
                    «**Шапка** тело». Полос ровно три: высота ряда
                    делится на их число, четвёртая не поместится.
      caps[0]     — строка источников внизу во всю ширину, обязательна:
                    число на этом слайде несёт свидетельство словами;
      caps[1]     — подпись под кадром, когда кадр появится.

    Место под кадр необязательное и живёт в левой колонке, под числом:
    плитка числа ужимается по высоте с 5,42 до 2,60, кадр встаёт под ней
    теми же 5,00 ширины. Правая колонка от кадра не зависит вовсе — три
    полосы разбора стоят на своих местах в обоих случаях, и переносить
    их незачем: сужать колонку разбора ради кадра значило бы разменять
    разбор на фактуру. Без кадра плитка идёт во всю высоту колонки.
    2026-10-07.
    """
    md = load_slide_md("s11a")
    s = blank(p)
    title(s, md.title, size=28, y=0.30, h=0.88, tag="s11a/заголовок")
    has = bool(md.media)
    lx, lw = 0.55, 5.00
    rx, rw = 5.78, 7.02
    top, bot = 1.36, 6.78
    # левая колонка: число с названной базой
    nh = 2.60 if has else (bot - top)
    head, body = bold_head(md.lines[0])
    ocean_box(s, lx, top, lw, nh, fill=GOLD_TINT, stroke=GOLD, stroke_pt=1.8)
    rect(s, lx, top, 0.08, nh, GOLD)
    hsz = fit_size(head, lw - 0.74, 0.74, hi=31.0, lo=21.0, line_spacing=1.10,
                   bold=True, tag="s11a/число")
    text_box(s, lx + 0.36, top + 0.18, lw - 0.74, 0.74, head, size=hsz,
             bold=True, color=DEEP, line_spacing=1.10, tag="s11a/число")
    bh = nh - 1.12
    bsz = fit_size(plain(body), lw - 0.74, bh, hi=17.0, lo=13.0,
                   line_spacing=1.26, tag="s11a/тело-числа")
    text_box(s, lx + 0.36, top + 1.00, lw - 0.74, bh, plain(body), size=bsz,
             color=DEEP, line_spacing=1.26, anchor=MSO_ANCHOR.MIDDLE,
             tag="s11a/тело-числа")
    if has:
        slide_media(s, md, lx, top + nh + 0.18, lw, bot - (top + nh + 0.18),
                    cap=md.cap(1) or None, tag="s11a/кадр")
    # правая колонка: шапка разбора и три пункта уехавшей нагрузки
    hh = 0.90
    ocean_box(s, rx, top, rw, hh, fill=TEAL_TINT, stroke=TEAL)
    add_icon(s, "trending-down", rx + 0.28, top + (hh - 0.44) / 2, 0.44,
             color="teal")
    text_runs(s, rx + 0.90, top + 0.12, rw - 1.24, hh - 0.24,
              runs_in(md.lines[1], rw - 1.24, hh - 0.24, hi=16.0, lo=12.5,
                      accent=TEAL, line_spacing=1.22, tag="s11a/шапка"),
              anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22, tag="s11a/шапка")
    parts = [bold_head(l) for l in md.lines[2:5]]
    n = max(1, len(parts))
    sgap = 0.10
    sy = top + hh + 0.12
    sh = (bot - sy - (n - 1) * sgap) / n
    bsz = min(fit_size(plain(b), rw - 0.64, sh - 0.78, hi=16.0, lo=12.5,
                       line_spacing=1.24) for _, b in parts)
    for i, (h3, b3) in enumerate(parts):
        y = sy + i * (sh + sgap)
        ocean_box(s, rx, y, rw, sh)
        text_box(s, rx + 0.32, y + 0.14, rw - 0.64, 0.44,
                 (h3 or "").rstrip(":"), size=17, bold=True, color=MID,
                 anchor=MSO_ANCHOR.MIDDLE, tag=f"s11a/п{i + 1}")
        text_box(s, rx + 0.32, y + 0.62, rw - 0.64, sh - 0.78, plain(b3),
                 size=bsz, color=DEEP, line_spacing=1.24,
                 tag=f"s11a/т{i + 1}")
    # строка источников: две строки, поэтому не `caption()` (там одна)
    text_box(s, lx, 6.90, 12.25, 0.54, plain(md.cap()), size=12.0,
             italic=True, color=LIGHT, align=PP_ALIGN.RIGHT,
             line_spacing=1.16, tag="s11a/источники")
    speaker_notes(s, md.notes)


def build_s11b(p):
    """Честный остаток фазы: три успеха, ни одной независимой проверки.

    ДОГОВОР РАСКЛАДКИ — шесть блоков видимого текста, по номерам:
      lines[0]    — рамка-лид во всю ширину, свободный абзац в одну-две
                    строки;
      lines[1..3] — три карточки в ряд, каждая формы «**Шапка** тело»;
      lines[4]    — ряд полос «пилот без результата»: форма обязательна,
                    «**Лид:** пункт · пункт» — лид идёт подписью над
                    рядом, пункты становятся полосами, и их столько,
                    сколько кусков между точками-разделителями;
      lines[5]    — золотая врезка, одна-две короткие фразы.
    Подписи у слайда нет: все пять источников названы прямо в карточках и
    полосах, отдельная строка источников дублировала бы их. Первая
    *курсивная* строка, если появится, пойдёт подписью к кадру.

    Карточки собраны вручную, а не `card()`: см. ту же причину в s09a —
    `card()` мерит полужирную шапку светлым начертанием и на двухстрочной
    шапке режет текст («Работа за платным доступом» — ровно такая).

    Место под кадр необязательное, приёмом s12: подпись ряда, полосы и
    золотая врезка ужимаются до левой колонки 8,25, кадр встаёт справа от
    них узкой колонкой 3,80 во всю их высоту. Полосы при этом остаются
    рядом и становятся глубже: на колонке 4,01 вместо 6,01 их абзацы идут
    в пять строк вместо трёх. Столбцом их ставить нельзя — тогда ряду не
    хватает высоты и кегль врезки падает. Карточки трёх успехов от кадра
    не зависят вовсе. Без кадра полосы идут во всю ширину. 2026-10-07.
    """
    md = load_slide_md("s11b")
    s = blank(p)
    title(s, md.title, size=27, y=0.28, h=0.74, tag="s11b/заголовок")
    has = bool(md.media)
    gx, lw = 0.55, 12.25
    ly, lh = 1.06, 0.64
    ocean_box(s, gx, ly, lw, lh, fill=WHITE, stroke=LIGHT)
    sz = fit_size(plain(md.lines[0]), lw - 0.64, lh - 0.18, hi=18.0, lo=14.0,
                  line_spacing=1.20, tag="s11b/лид")
    text_box(s, gx + 0.32, ly + 0.09, lw - 0.64, lh - 0.18,
             plain(md.lines[0]), size=sz, color=DEEP, line_spacing=1.20,
             anchor=MSO_ANCHOR.MIDDLE, tag="s11b/лид")
    # три успеха: число с базой и причина, по которой проверки нет
    cy, chh, cw, gap = ly + lh + 0.12, 2.68, 3.93, 0.23
    # Значки читают ПРИЧИНУ, по которой проверки нет: закрытый доступ,
    # интерес стороны, показавшей результат, и неизмеренное качество.
    style = [("ban", MID, SURFACE, LIGHT, "blue"),
             ("building-2", TEAL, TEAL_TINT, TEAL, "teal"),
             ("help-circle", DEEP, GOLD_TINT, GOLD, "gold")]
    parts, heads = [], []
    for line in md.lines[1:4]:
        head, body = bold_head(line)
        head = (head or "").rstrip(":")
        hh = max(0.42, _est_height(head, 16.0, cw - 1.02, 1.14, bold=True))
        parts.append((head, plain(body), hh))
        heads.append(hh)
    body_h = chh - 0.20 - max(heads) - 0.10 - 0.22
    bsz = min(fit_size(b, cw - 0.48, body_h, hi=15.0, lo=12.0,
                       line_spacing=1.22) for _, b, _ in parts)
    for i, (head, body, hh) in enumerate(parts):
        ic, accent, fill, stroke, icol = style[i]
        x = gx + i * (cw + gap)
        ocean_box(s, x, cy, cw, chh, fill=fill, stroke=stroke)
        add_icon(s, ic, x + 0.24, cy + 0.20, 0.38, color=icol)
        text_box(s, x + 0.74, cy + 0.20, cw - 1.02, hh, head, size=16,
                 bold=True, color=accent, anchor=MSO_ANCHOR.MIDDLE,
                 line_spacing=1.14, tag=f"s11b/шапка{i + 1}")
        by = cy + 0.20 + max(heads) + 0.10
        text_box(s, x + 0.24, by, cw - 0.48, cy + chh - 0.22 - by, body,
                 size=bsz, color=DEEP, line_spacing=1.22,
                 tag=f"s11b/тело{i + 1}")
    # два проекта без опубликованного результата
    nw = 8.25 if has else lw
    lead, rest = after_colon(md.lines[4])
    cap_y = cy + chh + 0.12
    text_box(s, gx, cap_y, nw, 0.32, lead or "", size=16, bold=True,
             color=TEAL, tag="s11b/подпись-ряда")
    rows = items(rest)
    m = max(1, len(rows))
    ry = cap_y + 0.36
    rh = 1.20 if has else 1.04
    bw = (nw - (m - 1) * 0.23) / m
    boxes = [(gx + i * (bw + 0.23), ry, bw, rh) for i in range(m)]
    rsz = min(fit_size(t, bx[2] - 0.64, bx[3] - 0.22, hi=14.5, lo=11.5,
                       line_spacing=1.22) for t, bx in zip(rows, boxes))
    for t, (bx, by, bww, bhh) in zip(rows, boxes):
        ocean_box(s, bx, by, bww, bhh, fill=TEAL_TINT, stroke=TEAL)
        text_box(s, bx + 0.32, by + 0.11, bww - 0.64, bhh - 0.22, t,
                 size=rsz, color=DEEP, line_spacing=1.22,
                 anchor=MSO_ANCHOR.MIDDLE, tag="s11b/полоса")
    gy = max(by + bhh for _, by, _, bhh in boxes) + 0.12
    gh = min(0.86, 7.26 - gy)
    q = plain(md.lines[5])
    gold_band(s, gx, gy, nw, gh, q,
              size=fit_size(q, nw - 0.58, gh - 0.10, hi=20.0, lo=15.0,
                            line_spacing=1.20, bold=True, tag="s11b/вывод"),
              tag="s11b/вывод")
    if has:
        slide_media(s, md, 9.00, cap_y, 3.80, gy + gh - cap_y,
                    cap=md.cap() or None, tag="s11b/кадр")
    speaker_notes(s, md.notes)

def build_s12(p):
    """Граница метода: норматив не бывает «примерно». Тепловая карта снята
    как нечитаемая — числа остались, источник назван словами внизу."""
    md = load_slide_md("s12")
    s = blank(p)
    title(s, md.title, size=28, tag="s12/заголовок")
    # Место под кадр — приёмом s34: три полосы ужимаются до левой колонки
    # (8,25 дюйма), кадр встаёт правее теми же числами (с 9,00 шириной 3,80)
    # и идёт во всю их высоту. Третья полоса при этом глубже: её тело на
    # узкой колонке переходит с трёх строк на четыре. Кегли подбираются
    # теми же `fit_size`, что и прежде, второй полосе он теперь тоже нужен —
    # на 12,25 она укладывалась в две строки при жёстких 19 пунктах.
    # Строка источника остаётся внизу во всю ширину — подписью к кадру она
    # не становится. Без кадра все три полосы идут во всю ширину.
    # 2026-10-06.
    lx, lw = 0.55, (8.25 if md.media else 12.25)
    b3_h, b3_body_h = (2.40, 1.54) if md.media else (1.86, 1.00)
    # 1 — пункт норматива либо есть, либо нет (золотой акцент внутри строки)
    ocean_box(s, lx, 1.40, lw, 1.56)
    sz = fit_size(plain(md.lines[0]), lw - 0.64, 1.16, hi=21.0, lo=16.0,
                  line_spacing=1.24, tag="s12/б1")
    text_runs(s, lx + 0.32, 1.56, lw - 0.64, 1.24,
              runs_md(md.lines[0], size=sz, accent_size=sz + 1),
              line_spacing=1.24, tag="s12/б1")
    # 2 — верный и выдуманный номер приходят одинаково аккуратными
    ocean_box(s, lx, 3.16, lw, 1.18, fill=WHITE, stroke=LIGHT)
    add_icon(s, "equal-not", lx + 0.32, 3.44, 0.50)
    text_box(s, lx + 1.00, 3.26, lw - 1.36, 0.98, plain(md.lines[1]),
             size=fit_size(plain(md.lines[1]), lw - 1.36, 0.98, hi=19.0,
                           lo=15.0, line_spacing=1.22, tag="s12/б2"),
             color=DEEP, anchor=MSO_ANCHOR.MIDDLE,
             line_spacing=1.22, tag="s12/б2")
    # 3 — переформулировка условия сбивает точность
    ocean_box(s, lx, 4.54, lw, b3_h, fill=TEAL_TINT, stroke=TEAL)
    head, body = bold_head(md.lines[2])
    text_box(s, lx + 0.32, 4.74, lw - 0.64, 0.52, head, size=22, bold=True,
             color=TEAL, tag="s12/б3")
    sz = fit_size(plain(body), lw - 0.64, b3_body_h, hi=19.0, lo=15.0,
                  line_spacing=1.24, tag="s12/б3т")
    text_box(s, lx + 0.32, 5.36, lw - 0.64, b3_body_h, plain(body), size=sz,
             color=DEEP, line_spacing=1.24, tag="s12/б3т")
    if md.media:
        slide_media(s, md, 9.00, 1.40, 3.80, 4.54 + b3_h - 1.40,
                    cap=md.cap(1) or None, tag="s12/кадр")
    caption(s, lx, (7.06 if md.media else 6.62), 12.25, md.cap(),
            align=PP_ALIGN.RIGHT, size=12.5, tag="s12/источник")
    speaker_notes(s, md.notes)


def build_s13(p):
    """Провал фазы: выдуманные ссылки в отчёте для государственного
    заказчика. Страница отчёта снята как нечитаемая."""
    md = load_slide_md("s13")
    s = blank(p)
    title(s, md.title, size=27, y=0.30, h=1.05, tag="s13/заголовок")
    # Место под кадр — приёмом s26, но высокое: завязка остаётся во всю
    # ширину, а три полосы под ней (два числа случая и строка «уехало
    # вправо») ужимаются до левой колонки 7,50, и кадр встаёт справа от них
    # во всю их высоту. Числа в полосах короткие, узкая колонка их не ломает;
    # последняя полоса при кадре на четверть дюйма глубже — её строка на
    # узкой колонке идёт в три строки вместо двух. Колонка здесь 7,80, а не
    # 7,50, как на соседних слайдах: на 7,50 тело первого числа переходит на
    # вторую строку и кегль падает до 14 («тесно»), на 7,80 остаётся одной
    # строкой в 15. Без кадра все четыре полосы во всю ширину. 2026-10-06.
    lx, lw = 0.55, 12.25
    nw = 7.80 if md.media else lw
    ocean_box(s, lx, 1.54, lw, 1.18)
    sz = fit_size(plain(md.lines[0]), lw - 0.64, 0.86, hi=19.0, lo=15.0,
                  line_spacing=1.24, tag="s13/б1")
    text_box(s, lx + 0.32, 1.66, lw - 0.64, 0.94, plain(md.lines[0]),
             size=sz, color=DEEP, anchor=MSO_ANCHOR.MIDDLE,
             line_spacing=1.24, tag="s13/б1")
    # два числа случая — рядом, крупно
    for i, (line, y, hh) in enumerate([(md.lines[1], 2.92, 1.34),
                                       (md.lines[2], 4.42, 1.34)]):
        head, body = bold_head(line)
        gold = (i == 1)
        ocean_box(s, lx, y, nw, hh, fill=GOLD_TINT if gold else SURFACE,
                  stroke=GOLD if gold else LIGHT, stroke_pt=1.8 if gold else 1.5)
        if gold:
            rect(s, lx, y, 0.07, hh, GOLD)
        hsz = fit_size(head, nw - 0.70, 0.56, hi=22.0, lo=16.0,
                       line_spacing=1.14, bold=True,
                       tag=f"s13/число{i + 1}")
        text_box(s, lx + 0.34, y + 0.14, nw - 0.70, 0.56, head, size=hsz,
                 bold=True, color=DEEP if gold else GOLD,
                 tag=f"s13/число{i + 1}")
        sz = fit_size(plain(body), nw - 0.70, 0.56, hi=18.0, lo=14.5,
                      line_spacing=1.22, tag=f"s13/тело{i + 1}")
        text_box(s, lx + 0.34, y + 0.76, nw - 0.70, 0.50, plain(body),
                 size=sz, color=DEEP, line_spacing=1.22,
                 tag=f"s13/тело{i + 1}")
    b4_h = 1.38 if md.media else 1.14
    ocean_box(s, lx, 5.92, nw, b4_h, fill=TEAL_TINT, stroke=TEAL)
    add_icon(s, "user-x", lx + 0.32, 6.21 + (b4_h - 1.14) / 2, 0.48,
             color="teal")
    text_runs(s, lx + 1.00, 6.04, nw - 1.40, b4_h - 0.22,
              runs_in(md.lines[3], nw - 1.40, b4_h - 0.22, hi=18.0, lo=15.0,
                      accent=TEAL, line_spacing=1.22, tag="s13/б4"),
              anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22, tag="s13/б4")
    if md.media:
        slide_media(s, md, 8.65, 2.92, 4.15, 5.92 + b4_h - 2.92,
                    cap=md.cap() or None, tag="s13/кадр")
    speaker_notes(s, md.notes)



def build_s13a(p):
    """Вторая половина разбора: какой шаг должен был стоять.

    ДОГОВОР РАСКЛАДКИ — четыре блока видимого текста, по номерам:
      lines[0]    — верхняя рамка-лид во всю ширину, свободный абзац;
      lines[1]    — ряд шагов: форма обязательна, «**Лид:** шаг · шаг ·
                    шаг · шаг». Лид идёт подписью над рядом, каждый кусок
                    между точками-разделителями становится карточкой с
                    номерной плашкой — карточек ровно столько, сколько
                    кусков, ряд считается от их числа, не от четвёрки;
      lines[2]    — золотая врезка, одна фраза без разметки;
      lines[3]    — бирюзовая полоса, формы «**Лид:** тело» (внутри тела
                    допускается второе **жирное** — акцент).
      caps[0]     — строка источников внизу во всю ширину, обязательна:
                    атрибуция находки и исправленной версии отчёта;
      caps[1]     — подпись под кадром, когда кадр появится.

    Место под кадр необязательное, приёмом s13: лид и ряд шагов остаются
    во всю ширину, а золотая врезка и бирюзовая полоса ужимаются до
    левой колонки 7,50; кадр встаёт справа от них во всю их высоту.
    Высота полосы одна в обоих случаях и отмерена по узкой колонке —
    там абзац идёт в четыре строки против трёх на всю ширину; ряд шагов
    и врезка отдали ей по 0,08 и 0,06 соответственно. Без кадра врезка и
    полоса идут во всю ширину. 2026-10-07.
    """
    md = load_slide_md("s13a")
    s = blank(p)
    title(s, md.title, size=28, y=0.28, h=0.82, tag="s13a/заголовок")
    has = bool(md.media)
    gx, lw = 0.55, 12.25
    # лид: три свойства пропущенной операции и место, где её можно поставить
    ly, lh = 1.16, 1.12
    ocean_box(s, gx, ly, lw, lh, fill=WHITE, stroke=LIGHT)
    add_icon(s, "book-open", gx + 0.32, ly + (lh - 0.50) / 2, 0.50)
    sz = fit_size(plain(md.lines[0]), lw - 1.46, lh - 0.28, hi=16.5, lo=13.0,
                  line_spacing=1.24, tag="s13a/лид")
    text_box(s, gx + 1.04, ly + 0.14, lw - 1.46, lh - 0.28,
             plain(md.lines[0]), size=sz, color=DEEP, line_spacing=1.24,
             anchor=MSO_ANCHOR.MIDDLE, tag="s13a/лид")
    # ряд шагов: подпись над рядом, карточки с номерными плашками
    lead, rest = after_colon(md.lines[1])
    cap_y = ly + lh + 0.12
    text_box(s, gx, cap_y, lw, 0.32, lead or "", size=16, bold=True,
             color=TEAL, tag="s13a/подпись-шагов")
    steps = items(rest)
    n = max(1, len(steps))
    sw = (lw - (n - 1) * 0.18) / n
    sy, sh = cap_y + 0.36, 1.58
    ssz = min(fit_size(t, sw - 0.44, sh - 0.88, hi=15.0, lo=11.5,
                       line_spacing=1.22) for t in steps)
    for i, t in enumerate(steps):
        x = gx + i * (sw + 0.18)
        ocean_box(s, x, sy, sw, sh)
        chip(s, x + 0.22, sy + 0.16, 0.40, 0.40, str(i + 1), fill=MID,
             color=WHITE, size=16, tag=f"s13a/номер{i + 1}")
        text_box(s, x + 0.22, sy + 0.66, sw - 0.44, sh - 0.88, t, size=ssz,
                 color=DEEP, line_spacing=1.22, anchor=MSO_ANCHOR.MIDDLE,
                 tag=f"s13a/шаг{i + 1}")
    # вывод и честный пробел знаменателя
    nw = 7.50 if has else lw
    gy, gh = sy + sh + 0.14, 0.74
    q = plain(md.lines[2])
    gold_band(s, gx, gy, nw, gh, q,
              size=fit_size(q, nw - 0.58, gh - 0.10, hi=21.0, lo=15.0,
                            line_spacing=1.20, bold=True, tag="s13a/вывод"),
              tag="s13a/вывод")
    ty = gy + gh + 0.14
    th = 6.84 - ty
    ocean_box(s, gx, ty, nw, th, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, gx + 0.32, ty + 0.13, nw - 0.64, th - 0.26,
              runs_in(md.lines[3], nw - 0.64, th - 0.26, hi=16.0, lo=12.5,
                      accent=TEAL, line_spacing=1.24, tag="s13a/пробел"),
              anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.24, tag="s13a/пробел")
    if has:
        slide_media(s, md, 8.35, gy, 4.45, ty + th - gy,
                    cap=md.cap(1) or None, tag="s13a/кадр")
    # строка источников: две строки, поэтому не `caption()` (там одна)
    text_box(s, gx, 6.92, 12.25, 0.52, plain(md.cap()), size=12.0,
             italic=True, color=LIGHT, align=PP_ALIGN.RIGHT,
             line_spacing=1.16, tag="s13a/источники")
    speaker_notes(s, md.notes)

def build_s14(p):
    """Выдумывается не достижение, а его база. Рисунок статьи снят —
    база (75%) названа словами в последней строке."""
    md = load_slide_md("s14")
    s = blank(p)
    title(s, md.title, size=30, tag="s14/заголовок")
    lx, lw = 0.55, 12.25
    cw = (lw - 0.24) / 2
    # верхний ряд: что именно выдумано и почему теряется знаменатель
    top_sz = min(fit_size(plain(l), cw - 0.64, 1.46, hi=18.0, lo=13.0,
                          line_spacing=1.26, bold=True)
                 for l in md.lines[:2])
    for i, line in enumerate(md.lines[:2]):
        x = lx + i * (cw + 0.24)
        ocean_box(s, x, 1.34, cw, 2.42)
        add_icon(s, ["circle-alert", "trending-down"][i], x + 0.30, 1.56,
                 0.48, color="blue")
        text_runs(s, x + 0.32, 2.16, cw - 0.64, 1.46,
                  runs_md(line, size=top_sz, accent_size=top_sz),
                  line_spacing=1.26, anchor=MSO_ANCHOR.MIDDLE,
                  tag=f"s14/б{i + 1}")
    # Место под кадр — приёмом s26: верхний ряд карточек остаётся во всю
    # ширину, а вывод и полоса с базой ужимаются до левой колонки 7,50,
    # и кадр встаёт справа от них во всю их высоту. Кегль вывода при этом
    # подбирается, а не задаётся жёстко: на 7,50 двадцать шесть пунктов
    # выходят за рамку. Без кадра обе полосы идут во всю ширину.
    # 2026-10-06.
    nw = 7.50 if md.media else lw
    q = plain(md.lines[2])
    gold_band(s, lx, 3.98, nw, 1.16, q,
              size=fit_size(q, nw - 0.58, 1.06, hi=26.0, lo=18.0,
                            line_spacing=1.20, bold=True, tag="s14/вывод"),
              tag="s14/вывод")
    # база, названная в самом кейсе
    ocean_box(s, lx, 5.38, nw, 1.56, fill=TEAL_TINT, stroke=TEAL)
    add_icon(s, "ruler", lx + 0.34, 5.90, 0.52, color="teal")
    # Кегль подбирается по акцентному прогону (`runs_in`), а не по голому
    # тексту: акцент здесь на два пункта крупнее, и на узкой колонке разница
    # решает — подбор по голому тексту давал 16,5 при акценте 18,5 и строку
    # в полтора раза выше рамки. На всю ширину выходит тот же кегль 20, что
    # и прежде. 2026-10-06.
    text_runs(s, lx + 1.06, 5.56, nw - 1.50, 1.18,
              runs_in(md.lines[3], nw - 1.50, 1.18, hi=20.0, lo=15.0,
                      accent=TEAL, accent_delta=2.0, line_spacing=1.26,
                      tag="s14/б4"),
              anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.26, tag="s14/б4")
    if md.media:
        slide_media(s, md, 8.35, 3.90, 4.45, 3.50, cap=md.cap() or None,
                    tag="s14/кадр")
    speaker_notes(s, md.notes)


def build_s15(p):
    """Задержка фазы ①: большая при дешёвой правке. Интерфейс инструмента
    разрешительной документации снят — числа остались в тексте."""
    md = load_slide_md("s15")
    s = blank(p)
    title(s, md.title, size=30, tag="s15/заголовок")
    lx, lw = 0.55, 12.25
    cw = (lw - 0.24) / 2
    ocean_box(s, lx, 1.34, cw, 1.30)
    sz = fit_size(plain(md.lines[0]), cw - 0.64, 1.02, hi=17.0, lo=14.0,
                  line_spacing=1.24, tag="s15/б1")
    text_box(s, lx + 0.32, 1.48, cw - 0.64, 1.02, plain(md.lines[0]),
             size=sz, color=DEEP, line_spacing=1.24, tag="s15/б1")
    gold_band(s, lx + cw + 0.24, 1.34, cw, 1.30, plain(md.lines[1]),
              size=19, tag="s15/б2")
    # Место под кадр — приёмом s26: верхний ряд (польза и граница рядом)
    # остаётся во всю ширину, а две нижние полосы ужимаются до левой колонки
    # 7,50, и кадр встаёт справа от них во всю их высоту. На узкой колонке
    # лид полосы практик переходит на две строки, а разбор цены правки — на
    # три: обе полосы при кадре глубже на четверть дюйма, чипы и число
    # сдвигаются следом. Без кадра всё остаётся как было. 2026-10-06.
    nw = 7.50 if md.media else lw
    tl_h, lead_h = (2.10, 0.80) if md.media else (1.86, 0.46)
    bt_y, bt_h, body_h = (5.10, 1.90, 1.00) if md.media else (4.96, 1.70, 0.80)
    # что здесь можно сдвинуть к началу
    lead, rest = after_colon(md.lines[2])
    ocean_box(s, lx, 2.88, nw, tl_h, fill=TEAL_TINT, stroke=TEAL)
    text_box(s, lx + 0.32, 3.02, nw - 0.64, lead_h, lead, size=18, bold=True,
             color=TEAL, line_spacing=1.18, tag="s15/лид3")
    tools = items(rest, ", ")
    tw = (nw - 0.64 - 2 * 0.18) / 3
    # Кегль чипов на узкой колонке меньше. Здесь мало отмерить высоту: в
    # чипе 2,17 дюйма шириной «прослеживаемость» (1,99 в пятнадцати пунктах)
    # по мерке проходит с запасом в сорок сотых, а на снимке разорвано
    # посередине слова — у скруглённого прямоугольника LibreOffice оставляет
    # тексту меньше, чем просят поля. В тринадцати слово занимает 1,60, и
    # запас перестаёт быть на грани. Поймано осмотром снимка. 2026-10-06.
    chip_sz = 13 if md.media else 15
    for j, t in enumerate(tools):
        chip(s, lx + 0.32 + j * (tw + 0.18), 3.02 + lead_h + 0.10, tw, 0.96, t,
             fill=WHITE, stroke=TEAL, color=DEEP, size=chip_sz,
             tag=f"s15/сдвиг{j + 1}")
    # пилот с названным выигрышем и неназванным качеством
    head, body = bold_head(md.lines[3])
    ocean_box(s, lx, bt_y, nw, bt_h)
    text_box(s, lx + 0.32, bt_y + 0.18, nw - 0.64, 0.58, head, size=24,
             bold=True, color=GOLD, tag="s15/число")
    sz = fit_size(plain(body), nw - 0.64, body_h + 0.06, hi=18.0, lo=14.5,
                  line_spacing=1.24, tag="s15/тело")
    text_runs(s, lx + 0.32, bt_y + 0.84, nw - 0.64, body_h,
              runs_md(body, size=sz, accent=DEEP), line_spacing=1.24,
              tag="s15/тело")
    if md.media:
        slide_media(s, md, 8.35, 2.88, 4.45, bt_y + bt_h - 2.88,
                    cap=md.cap() or None, tag="s15/кадр")
    speaker_notes(s, md.notes)


# ============================================================
# ФАЗА ② — МОДЕЛЬ
# ============================================================

def build_s16(p):
    divider(p, sid="s16", here=2, head_size=34,
            media_box=(8.10, 1.60, 4.70, 3.70))


def _dash_split(text):
    """'Геометрия — что получилось' → ('Геометрия', '— что получилось')."""
    m = re.match(r"\s*(.+?)\s+—\s+(.+)", plain(text))
    return (m.group(1), "— " + m.group(2)) if m else (None, plain(text))


def build_s17(p):
    """База: параметрическая модель, замысел конструктора, допуск и посадка."""
    md = load_slide_md("s17")
    s = blank(p)
    title(s, md.title, size=27, y=0.28, h=1.10, tag="s17/заголовок")
    lx, lw = 0.55, 6.65
    for i, part in enumerate(sentences(md.lines[0], 2)):
        head, body = _dash_split(part)
        x = lx + i * 3.43
        ocean_box(s, x, 1.50, 3.22, 1.40)
        text_box(s, x + 0.22, 1.64, 2.78, 0.44, head or "", size=16,
                 bold=True, color=MID, tag=f"s17/пара{i}")
        sz = fit_size(body, 2.78, 0.62, hi=15.0, lo=12.5, line_spacing=1.22,
                      tag=f"s17/пара{i}т")
        text_box(s, x + 0.22, 2.12, 2.78, 0.66, body, size=sz, color=DEEP,
                 line_spacing=1.22, tag=f"s17/пара{i}т")
    ocean_box(s, lx, 3.02, lw, 1.58)
    text_runs(s, lx + 0.26, 3.14, lw - 0.52, 1.34,
              runs_in(md.lines[1], lw - 0.52, 1.34, hi=15.5, lo=13.0,
                      accent=MID, line_spacing=1.24, tag="s17/замысел"),
              line_spacing=1.24, tag="s17/замысел")
    fit_head, fit_rest = bold_head(md.lines[2])
    gold_band(s, lx, 4.74, lw, 1.06, fit_head, size=18, tag="s17/посадка")
    ocean_box(s, lx, 5.92, lw, 1.00, fill=TEAL_TINT, stroke=TEAL)
    text_box(s, lx + 0.26, 6.04, lw - 0.52, 0.78, plain(md.lines[3]),
             size=15, color=DEEP, line_spacing=1.22, tag="s17/форма")
    # Правая схема: посадка — свойство пары, проверка смотрит одну деталь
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
    slide_dashed_frame(s, px + 0.20, 2.22, 1.92, 1.92)
    add_icon(s, "scan-eye", px + 0.30, 4.42, 0.46)
    sz = fit_size(fit_rest, pw - 1.34, 1.24, hi=15.0, lo=12.5,
                  line_spacing=1.22, tag="s17/слепота")
    text_box(s, px + 0.96, 4.30, pw - 1.34, 1.30, fit_rest, size=sz,
              color=DEEP, line_spacing=1.22, anchor=MSO_ANCHOR.MIDDLE,
              tag="s17/слепота")
    speaker_notes(s, md.notes)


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
    md = load_slide_md("s18")
    s = blank(p)
    title(s, md.title, size=28, y=0.30, h=0.78, tag="s18/заголовок")
    lx, lw = 0.55, 6.30
    ocean_box(s, lx, 1.22, lw, 1.46)
    sz = fit_size(plain(md.lines[0]), lw - 0.52, 1.12, hi=16.5, lo=13.5,
                  line_spacing=1.24, tag="s18/б1")
    text_box(s, lx + 0.26, 1.34, lw - 0.52, 1.22, plain(md.lines[0]),
             size=sz, color=DEEP, line_spacing=1.24, tag="s18/б1")
    ocean_box(s, lx, 2.78, lw, 1.08)
    text_box(s, lx + 0.26, 2.90, lw - 0.52, 0.84, plain(md.lines[1]),
             size=16.5, color=DEEP, line_spacing=1.24, tag="s18/б2")
    lead, rest = after_colon(md.lines[2])
    text_box(s, lx, 3.98, lw, 0.58, lead, size=14.5, bold=True, color=TEAL,
             line_spacing=1.18, tag="s18/лид")
    pts = items(rest)
    for i, t in enumerate(pts):
        x = lx + (i % 3) * 2.15
        y = 4.64 + (i // 3) * 0.60
        chip(s, x, y, 2.02, 0.56, t, fill=WHITE, stroke=TEAL, color=DEEP,
             size=11.5, tag=f"s18/пункт{i + 1}")
    media_panel(s, 7.10, 1.22, 5.70, 4.62, video=md.media, poster=md.poster,
                cap=md.cap(), tag="s18/ролик")
    gold_band(s, 0.55, 5.98, 12.25, 0.96, plain(md.lines[3]), size=20,
              tag="s18/вывод")
    speaker_notes(s, md.notes)


def build_s19(p):
    """Терминологическая ловушка: нейросети здесь нет."""
    md = load_slide_md("s19")
    s = blank(p)
    title(s, md.title, size=28, tag="s19/заголовок")
    lx, lw = 0.55, 7.55
    lead, _ = after_colon(md.lines[0])
    sz = fit_size(lead, lw, 0.62, hi=16.0, lo=13.5, line_spacing=1.20,
                  tag="s19/лид")
    text_box(s, lx, 1.26, lw, 0.62, lead, size=sz, color=DEEP,
             line_spacing=1.20, tag="s19/лид")
    errs = [t for t, bold, _ in md_chunks(md.lines[0]) if bold]
    for i, body in enumerate(errs[:2]):
        x = lx + i * 3.92
        ocean_box(s, x, 1.96, 3.63, 1.46)
        add_icon(s, ["trending-down", "trending-up"][i], x + 0.24, 2.46, 0.46)
        sz = fit_size(body, 2.55, 1.18, hi=15.0, lo=12.5, line_spacing=1.22,
                      bold=True, tag=f"s19/ошибка{i + 1}")
        text_box(s, x + 0.86, 2.08, 2.55, 1.22, body, size=sz, bold=True,
                 color=MID, line_spacing=1.22, anchor=MSO_ANCHOR.MIDDLE,
                 tag=f"s19/ошибка{i + 1}")
    ocean_box(s, lx, 3.58, lw, 1.22)
    sz = fit_size(plain(md.lines[1]), lw - 0.52, 0.96, hi=16.0, lo=13.5,
                  line_spacing=1.24, tag="s19/б2")
    text_box(s, lx + 0.26, 3.72, lw - 0.52, 0.96, plain(md.lines[1]),
             size=sz, color=DEEP, line_spacing=1.24, tag="s19/б2")
    media_panel(s, 8.35, 1.26, 4.45, 3.54, image=md.media, cap=md.cap(),
                tag="s19/фактура")
    head, rest = bold_head(md.lines[2])
    gold_band(s, 0.55, 4.92, 12.25, 0.92, head, size=20, tag="s19/золото")
    ocean_box(s, 0.55, 6.02, 12.25, 0.94, fill=TEAL_TINT, stroke=TEAL)
    add_icon(s, "help-circle", 0.82, 6.26, 0.44, color="teal")
    text_box(s, 1.44, 6.14, 11.10, 0.72, plain(rest), size=16.5, color=DEEP,
             anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22, tag="s19/б4")
    speaker_notes(s, md.notes)


def build_s20(p):
    """Помощник внутри системы проектирования и генерация модели
    по описанию.

    Раскладка переставлена с «карточки в ряд, снимок полосой снизу» на
    «карточки столбцом, снимок колонкой справа». Снимок обрезан до правого
    окна трёхмерной модели (разбор читаемости, §1 s20) и стал почти
    квадратным: в прежней нижней полосе высотой 2,58 дюйма он выходил
    шириной 2,6 дюйма вместо 5,1 — то есть обрезка ради читаемости сама
    бы её и съела. Колонкой справа он идёт в 4,5 дюйма.
    """
    md = load_slide_md("s20")
    s = blank(p)
    title(s, md.title, size=26, y=0.28, h=0.98, tag="s20/заголовок")
    # Третья карточка несла снятый тезис «модель по описанию» (опоры в
    # реестрах нет), теперь несёт самопочинку обёрток — «перо» сменено на
    # нейтральный механизм. Палитра не тронута: цвет — решение дизайнера.
    style = [("bot-message-square", MID, SURFACE, LIGHT, "blue"),
             ("alert-triangle", DEEP, GOLD_TINT, GOLD, "gold"),
             ("cog", TEAL, TEAL_TINT, TEAL, "teal")]
    # Без кадра карточки разворачиваются на всю ширину: иначе справа
    # остаётся пять дюймов пустоты. Кадр у s20 снят оркестратором —
    # добытый снимок 1993 года со шлемом виртуальной реальности уводил
    # к другой технологии, а приблизительный кадр хуже его отсутствия.
    # 2026-10-06.
    _has_media = bool(md.media)
    lx, lw, gap, top, bot = 0.55, (7.05 if _has_media else 12.25), 0.12, 1.34, 6.92
    parts = [bold_head(l) for l in md.lines[:3]]
    room = bot - top - 2 * gap
    # Высоты карточек — из их содержания: у трёх блоков оно разной длины,
    # и равная высота либо режет второй, либо дарит пустоту третьему.
    for head_sz, body_sz in ((16.5, 15.0), (16.0, 14.0), (15.0, 13.0),
                             (14.0, 12.0), (13.0, 11.5)):
        need = []
        for head, body in parts:
            hh = max(0.44, _est_height((head or "").rstrip(":"), head_sz,
                                       lw - 1.06, 1.12, bold=True))
            bh = _est_height(plain(body), body_sz, lw - 0.48, 1.24)
            need.append(0.48 + hh + 0.14 + bh)
        if sum(need) <= room:
            break
    extra = max(0.0, room - sum(need)) / len(need)
    y = top
    for i, (head, body) in enumerate(parts):
        ic, accent, fill, stroke, icol = style[i]
        ch = need[i] + extra
        card(s, lx, y, lw, ch, (head or "").rstrip(":"), plain(body),
             icon=ic, accent=accent, fill=fill, stroke=stroke,
             head_size=head_sz, body_size=body_sz, icon_color=icol,
             tag=f"s20/к{i + 1}")
        y += ch + gap
    if _has_media:
        media_panel(s, 7.90, 1.34, 4.88, 5.56, image=md.media, cap=md.cap(),
                tag="s20/свидетельство")
    speaker_notes(s, md.notes)


def build_s21(p):
    """Два кронштейна с названной базой. Конкурсный кронштейн снят
    по разгрузке — остался кадр постпроцессора петли навески."""
    md = load_slide_md("s21")
    s = blank(p)
    title(s, md.title, size=30, tag="s21/заголовок")
    cw, gap = 3.93, 0.23
    style = [(GOLD_TINT, GOLD, DEEP), (SURFACE, LIGHT, DEEP),
             (TEAL_TINT, TEAL, TEAL)]
    for i, line in enumerate(md.lines[:3]):
        head, body = bold_head(line)
        fill, stroke, vcol = style[i]
        x = 0.55 + i * (cw + gap)
        ocean_box(s, x, 1.22, cw, 2.46, fill=fill, stroke=stroke)
        vsz = fit_size(head or "", cw - 0.44, 1.10, hi=20.0, lo=15.0,
                       line_spacing=1.12, bold=True, tag=f"s21/число{i}")
        text_box(s, x + 0.22, 1.38, cw - 0.44, 1.10, head or "", size=vsz,
                 bold=True, color=vcol, align=PP_ALIGN.CENTER,
                 line_spacing=1.12, tag=f"s21/число{i}")
        rect(s, x + 1.20, 2.40, cw - 2.40, 0.03, stroke)
        bsz = fit_size(plain(body), cw - 0.44, 1.14, hi=15.0, lo=12.0,
                       line_spacing=1.24, tag=f"s21/текст{i}")
        text_box(s, x + 0.22, 2.52, cw - 0.44, 1.14, plain(body), size=bsz,
                 color=DEEP, line_spacing=1.24, tag=f"s21/текст{i}")
    # Снимок обрезан до самой детали (легенда поля напряжений и служебные
    # строки сняты) и стал почти квадратным — место под него поднято и
    # углублено, иначе деталь выходит мельче, чем была до обрезки.
    media_panel(s, 2.40, 3.80, 8.55, 3.24, image=md.media, cap=md.cap(),
                tag="s21/свидетельство")
    speaker_notes(s, md.notes)


def build_s22(p):
    """Граница метода: модель планирует вычисление, но не выполняет его."""
    md = load_slide_md("s22")
    s = blank(p)
    title(s, md.title, size=28, y=0.30, h=1.10, tag="s22/заголовок")
    cw, gap = 3.93, 0.23
    style = [("git-branch", TEAL, TEAL_TINT, TEAL, "teal"),
             ("equal-not", MID, SURFACE, LIGHT, "blue"),
             ("ban", DEEP, SURFACE, LIGHT, "blue")]
    for i, t in enumerate(sentences(md.lines[0], 3)):
        ic, col, fill, stroke, icol = style[i]
        x = 0.55 + i * (cw + gap)
        ocean_box(s, x, 1.46, cw, 1.42, fill=fill, stroke=stroke)
        add_icon(s, ic, x + 0.26, 1.94, 0.48, color=icol)
        sz = fit_size(t, cw - 1.16, 1.10, hi=16.5, lo=13.0, line_spacing=1.20,
                      bold=True, tag=f"s22/трио{i}")
        text_box(s, x + 0.90, 1.62, cw - 1.16, 1.10, t, size=sz, bold=True,
                 color=col, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.20,
                 tag=f"s22/трио{i}")
    ocean_box(s, 0.55, 3.02, 12.25, 1.10)
    text_runs(s, 0.90, 3.16, 11.55, 0.84,
              runs_md(md.lines[1], size=18, accent_size=19),
              anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22, tag="s22/б2")
    gold_band(s, 0.55, 4.26, 12.25, 0.98, plain(md.lines[2]), size=19,
              tag="s22/б3")
    flat = plain(md.lines[3])
    lead, _, rest = flat.partition(" по ")
    ocean_box(s, 0.55, 5.38, 12.25, 1.52, fill=TEAL_TINT, stroke=TEAL)
    text_box(s, 0.90, 5.52, 11.55, 0.42, lead + " по", size=17, bold=True,
             color=TEAL, tag="s22/лид4")
    bans = items(re.sub(r"\s+и\s+", ", ", rest), ", ")
    bw = (11.55 - 3 * 0.17) / 4
    for j, t in enumerate(bans):
        chip(s, 0.90 + j * (bw + 0.17), 6.08, bw, 0.60, t, fill=WHITE,
             stroke=TEAL, color=DEEP, size=14, tag=f"s22/запрет{j}")
    speaker_notes(s, md.notes)


def build_s23(p):
    """Провал фазы: мусор на входе — оптимальный мусор на выходе."""
    md = load_slide_md("s23")
    s = blank(p)
    title(s, md.title, size=26, y=0.30, h=1.02, tag="s23/заголовок")
    ocean_box(s, 0.55, 1.42, 12.25, 1.02)
    text_runs(s, 0.90, 1.56, 11.55, 0.76,
              runs_md(md.lines[0], size=18, accent=TEAL, accent_size=18),
              anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22, tag="s23/лид")
    stages = []
    for part in sentences(md.lines[1]):
        head, body = _dash_split(part)
        stages.append((head or part, body.lstrip("— ").rstrip(".")))
    y, hh = 2.60, 2.30
    aw = 0.46
    sw = (12.25 - (len(stages) - 1) * aw) / len(stages)
    for i, (head, body) in enumerate(stages):
        x = 0.55 + i * (sw + aw)
        gold = (i == 1)
        ocean_box(s, x, y, sw, hh, fill=GOLD_TINT if gold else SURFACE,
                  stroke=GOLD if gold else LIGHT,
                  stroke_pt=2.0 if gold else 1.5)
        rect(s, x + 0.18, y + 0.18, sw - 0.36, 0.50, GOLD if gold else MID,
             radius=True, radius_adj=0.22)
        text_box(s, x + 0.18, y + 0.18, sw - 0.36, 0.50, head, size=15,
                 bold=True, color=DEEP if gold else WHITE,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        if gold:
            add_icon(s, "alert-triangle", x + sw / 2 - 0.22, y + 0.80, 0.44,
                     color="gold")
            ty = y + 1.32
        else:
            ty = y + 0.86
        bh = y + hh - 0.20 - ty
        sz = fit_size(body, sw - 0.44, bh, hi=14.0, lo=11.5,
                      line_spacing=1.24, tag=f"s23/шаг{i + 1}")
        text_box(s, x + 0.22, ty, sw - 0.44, bh, body, size=sz, color=DEEP,
                 align=PP_ALIGN.CENTER, line_spacing=1.24,
                 tag=f"s23/шаг{i + 1}")
        if i < len(stages) - 1:
            arrow_r(s, x + sw + 0.05, y + hh / 2 - 0.20, aw - 0.10, 0.40,
                    fill=MID)
    ocean_box(s, 0.55, 5.08, 12.25, 1.04, fill=TEAL_TINT, stroke=TEAL)
    text_box(s, 0.90, 5.22, 11.55, 0.76, plain(md.lines[2]), size=17.5,
             color=DEEP, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22,
             tag="s23/контраст")
    gold_band(s, 0.55, 6.24, 12.25, 0.86, plain(md.lines[3]), size=22,
              tag="s23/вывод")
    speaker_notes(s, md.notes)


def build_s24(p):
    """Задержка фазы ②: пересчёт быстр и слеп."""
    md = load_slide_md("s24")
    s = blank(p)
    title(s, md.title, size=30, tag="s24/заголовок")
    lx, lw = 0.55, 7.15
    ocean_box(s, lx, 1.25, lw, 1.42)
    sz = fit_size(plain(md.lines[0]), lw - 0.52, 1.08, hi=17.0, lo=14.0,
                  line_spacing=1.24, tag="s24/б1")
    text_runs(s, lx + 0.26, 1.39, lw - 0.52, 1.14,
              runs_md(md.lines[0], size=sz, accent_size=sz + 1),
              line_spacing=1.24, tag="s24/б1")
    ocean_box(s, lx, 2.79, lw, 1.06)
    text_box(s, lx + 0.26, 2.91, lw - 0.52, 0.82, plain(md.lines[1]),
             size=16, color=DEEP, line_spacing=1.24, tag="s24/б2")
    gold_band(s, lx, 3.97, lw, 1.20, plain(md.lines[2]), size=18,
              tag="s24/б3")
    media_panel(s, 7.95, 1.25, 4.85, 3.92, image=md.media, cap=md.cap(),
                tag="s24/свидетельство")
    ocean_box(s, 0.55, 5.56, 12.25, 1.30, fill=TEAL_TINT, stroke=TEAL)
    add_icon(s, "help-circle", 0.85, 5.98, 0.48, color="teal")
    text_runs(s, 1.50, 5.74, 10.95, 0.94,
              runs_md(md.lines[3], size=18, accent=TEAL, accent_size=19),
              anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22, tag="s24/б4")
    speaker_notes(s, md.notes)


# ============================================================
# ФАЗА ③ — РАСЧЁТ И СИМУЛЯЦИЯ, ДО ЖЕЛЕЗА
# ============================================================

def build_s25(p):
    # Ролик обтекания крыла снят (решение владельца 2026-10-05) — медиа
    # у слайда в файле больше нет.
    divider(p, sid="s25", here=3, head_size=32)


def build_s26(p):
    """База: конечно-элементный расчёт и модель материала."""
    md = load_slide_md("s26")
    s = blank(p)
    title(s, md.title, size=28, tag="s26/заголовок")
    lead, rest = after_colon(md.lines[0])
    text_box(s, 0.55, 1.18, 12.25, 0.46, lead, size=17.5, bold=True,
             color=MID, line_spacing=1.20, tag="s26/лид")
    cw, gap = 3.93, 0.23
    icons = ["anchor", "ruler", "git-commit-vertical"]
    for i, body in enumerate(items(rest)):
        x = 0.55 + i * (cw + gap)
        ocean_box(s, x, 1.76, cw, 2.34)
        add_icon(s, icons[i % 3], x + 0.26, 1.98, 0.46)
        sz = fit_size(body, cw - 0.52, 1.44, hi=17.0, lo=13.5,
                      line_spacing=1.24, tag=f"s26/св{i + 1}")
        text_box(s, x + 0.26, 2.58, cw - 0.52, 1.40, body, size=sz,
                 color=DEEP, line_spacing=1.24, anchor=MSO_ANCHOR.MIDDLE,
                 tag=f"s26/св{i + 1}")
    gold_band(s, 0.55, 4.34, 7.50, 1.46, plain(md.lines[1]), size=20,
              tag="s26/вывод")
    media_panel(s, 8.35, 4.20, 4.45, 2.68, image=md.media, cap=md.cap(),
                tag="s26/фактура")
    speaker_notes(s, md.notes)


def build_s27(p):
    """База: краевые условия — главный источник ошибки."""
    md = load_slide_md("s27")
    s = blank(p)
    title(s, md.title, size=28, tag="s27/заголовок")
    ocean_box(s, 0.55, 1.18, 12.25, 1.46)
    text_runs(s, 0.90, 1.30, 11.55, 1.22,
              runs_md(md.lines[0], size=17, accent_size=18.5),
              line_spacing=1.24, tag="s27/б1")
    lead, rest = after_colon(md.lines[1])
    text_box(s, 0.55, 2.78, 12.25, 0.38, lead, size=16.5, bold=True,
             color=MID, tag="s27/лид2")
    errs = items(rest)
    icons = ["anchor", "zap", "network", "filter"]
    ew = (12.25 - 3 * 0.15) / 4
    for i, t in enumerate(errs):
        x = 0.55 + i * (ew + 0.15)
        ocean_box(s, x, 3.20, ew, 1.28)
        add_icon(s, icons[i % 4], x + 0.22, 3.58, 0.44, color="teal")
        sz = fit_size(t, ew - 1.06, 0.96, hi=14.5, lo=11.5,
                      line_spacing=1.20, tag=f"s27/ошибка{i + 1}")
        text_box(s, x + 0.78, 3.36, ew - 1.06, 0.96, t, size=sz, color=DEEP,
                 anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.20,
                 tag=f"s27/ошибка{i + 1}")
    ocean_box(s, 0.55, 4.62, 12.25, 1.30, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, 0.90, 4.76, 11.55, 1.02,
              runs_md(md.lines[2], size=17, accent=TEAL, accent_size=18),
              anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.24, tag="s27/б3")
    gold_band(s, 0.55, 6.02, 12.25, 0.90, plain(md.lines[3]), size=19,
              tag="s27/б4")
    speaker_notes(s, md.notes)


def build_s28(p):
    """Что даёт искусственный интеллект: суррогатная модель.
    Изображений у слайда больше нет — он держится на числах."""
    md = load_slide_md("s28")
    s = blank(p)
    title(s, md.title, size=28, tag="s28/заголовок")
    lx, lw = 0.55, 6.10
    ocean_box(s, lx, 1.20, lw, 1.96)
    text_runs(s, lx + 0.28, 1.36, lw - 0.56, 1.64,
              runs_in(md.lines[0], lw - 0.56, 1.44, hi=18.0, lo=14.0,
                      accent_delta=2.0, line_spacing=1.22, tag="s28/б1"),
              line_spacing=1.22, anchor=MSO_ANCHOR.MIDDLE, tag="s28/б1")
    ocean_box(s, lx, 3.40, lw, 1.96)
    text_runs(s, lx + 0.28, 3.56, lw - 0.56, 1.64,
              runs_in(md.lines[1], lw - 0.56, 1.44, hi=18.0, lo=14.0,
                      accent_delta=1.0, line_spacing=1.22, tag="s28/б2"),
              line_spacing=1.22, anchor=MSO_ANCHOR.MIDDLE, tag="s28/б2")
    # Полоса предсказания суррогата снята (разбор читаемости, §2 s28:
    # пропорция 5,4 : 1, обе панели по-английски, поле давления тёмное на
    # тёмном). Правую колонку целиком занимает третий блок — иначе на её
    # месте осталась бы пустая рамка.
    rx, rw = 6.90, 5.88
    ocean_box(s, rx, 1.20, rw, 4.16, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, rx + 0.32, 1.44, rw - 0.64, 3.68,
              runs_in(md.lines[2], rw - 0.64, 3.68, hi=19.5, lo=14.0,
                      accent=TEAL, line_spacing=1.26, tag="s28/б3"),
              line_spacing=1.26, anchor=MSO_ANCHOR.MIDDLE, tag="s28/б3")
    gold_band(s, 0.55, 5.62, 12.25, 1.24, plain(md.lines[3]), size=22,
              tag="s28/вывод")
    speaker_notes(s, md.notes)


def build_s29(p):
    """Границы: молчаливая ошибка и пропавший знаменатель. Панели вендора
    сняты как нечитаемые — числа и три вопроса остались текстом."""
    md = load_slide_md("s29")
    s = blank(p)
    title(s, md.title, size=28, tag="s29/заголовок")
    lx, lw = 0.55, 12.25
    cw = (lw - 0.24) / 2
    ocean_box(s, lx, 1.26, cw, 2.26)
    text_runs(s, lx + 0.28, 1.40, cw - 0.56, 1.90,
              runs_in(md.lines[0], cw - 0.56, 1.90, hi=18.0, lo=14.0,
                      line_spacing=1.24, tag="s29/б1"),
              line_spacing=1.24, tag="s29/б1")
    x2 = lx + cw + 0.24
    ocean_box(s, x2, 1.26, cw, 2.26, fill=WHITE, stroke=LIGHT)
    add_icon(s, "circle-alert", x2 + 0.28, 1.48, 0.48)
    sz = fit_size(plain(md.lines[1]), cw - 0.56, 1.46, hi=18.0, lo=14.0,
                  line_spacing=1.24, tag="s29/б2")
    text_box(s, x2 + 0.28, 2.02, cw - 0.56, 1.46, plain(md.lines[1]),
             size=sz, color=DEEP, line_spacing=1.24, tag="s29/б2")
    ocean_box(s, lx, 3.68, lw, 1.44, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, lx + 0.32, 3.82, lw - 0.64, 1.16,
              runs_md(md.lines[2], size=17, accent=TEAL, accent_size=18),
              anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.24, tag="s29/б3")
    lead, rest = after_colon(md.lines[3])
    ocean_box(s, lx, 5.28, lw, 1.62, fill=GOLD_TINT, stroke=GOLD)
    rect(s, lx, 5.28, 0.07, 1.62, GOLD)
    text_box(s, lx + 0.34, 5.44, lw - 0.68, 0.46, lead, size=18, bold=True,
             color=DEEP, tag="s29/лид4")
    qs = items(rest)
    qw = (lw - 0.68 - 2 * 0.18) / 3
    for j, t in enumerate(qs):
        chip(s, lx + 0.34 + j * (qw + 0.18), 6.02, qw, 0.70, t, fill=WHITE,
             stroke=GOLD, color=DEEP, size=14.5, tag=f"s29/вопрос{j}")
    speaker_notes(s, md.notes)


def build_s30(p):
    """Физически-информированные сети: разбор ожиданий."""
    md = load_slide_md("s30")
    s = blank(p)
    title(s, md.title, size=28, tag="s30/заголовок")
    lx, lw = 0.55, 6.25
    ocean_box(s, lx, 1.18, lw, 1.18)
    text_box(s, lx + 0.26, 1.30, lw - 0.52, 0.96, plain(md.lines[0]),
             size=15.5, color=DEEP, line_spacing=1.24, tag="s30/б1")
    ocean_box(s, lx, 2.48, lw, 1.52, fill=GOLD_TINT, stroke=GOLD)
    rect(s, lx, 2.48, 0.07, 1.52, GOLD)
    sz = fit_size(plain(md.lines[1]), lw - 0.60, 1.18, hi=17.0, lo=14.0,
                  line_spacing=1.24, bold=True, tag="s30/б2")
    text_box(s, lx + 0.30, 2.60, lw - 0.60, 1.30, plain(md.lines[1]),
             size=sz, bold=True, color=DEEP, line_spacing=1.24,
             anchor=MSO_ANCHOR.MIDDLE, tag="s30/б2")
    head, rest = bold_head(md.lines[2])
    lead, nums = after_colon(head)
    text_box(s, lx, 4.14, lw, 0.40, lead, size=15.5, bold=True, color=MID,
             tag="s30/лид3")
    tiles = items(nums)
    for j, t in enumerate(tiles):
        m = re.match(r"([\d,]+%)\s*(.*)", t)
        val, lab = (m.group(1), m.group(2)) if m else (t, "")
        stat_tile(s, lx + j * 2.12, 4.60, 1.96, 1.24, val, lab,
                  value_size=23, label_size=11.5, tag=f"s30/число{j}")
    ocean_box(s, lx, 5.98, lw, 0.92, fill=SURFACE, stroke=LIGHT)
    text_box(s, lx + 0.26, 6.08, lw - 0.52, 0.72, plain(rest), size=14,
             color=DEEP, line_spacing=1.22, tag="s30/б4")
    media_panel(s, 7.05, 1.18, 5.75, 4.08, image=md.media, cap=md.cap(),
                tag="s30/свидетельство")
    ocean_box(s, 7.05, 5.44, 5.75, 1.46, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, 7.35, 5.58, 5.15, 1.18,
              runs_md(md.lines[3], size=15, accent=TEAL, accent_size=16),
              anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22, tag="s30/ниша")
    speaker_notes(s, md.notes)


def build_s31(p):
    """Провал фазы: отказы на эталонных задачах гидродинамики."""
    md = load_slide_md("s31")
    s = blank(p)
    title(s, md.title, size=28, tag="s31/заголовок")
    lx, lw = 0.55, 6.70
    # 32 часа обучения против менее 20 секунд у решателя
    for i, (line, y, hh, fill, stroke, acc) in enumerate([
        (md.lines[0], 1.18, 1.66, GOLD_TINT, GOLD, DEEP),
        (md.lines[1], 2.98, 1.56, TEAL_TINT, TEAL, TEAL),
    ]):
        ocean_box(s, lx, y, lw, hh, fill=fill, stroke=stroke)
        if i == 0:
            rect(s, lx, y, 0.07, hh, GOLD)
        head, body = bold_head(line)
        text_box(s, lx + 0.32, y + 0.14, lw - 0.64, 0.50, head, size=21,
                 bold=True, color=acc, tag=f"s31/число{i + 1}")
        bh = hh - 0.84
        sz = fit_size(plain(body), lw - 0.64, bh, hi=16.5, lo=13.0,
                      line_spacing=1.24, tag=f"s31/тело{i + 1}")
        text_box(s, lx + 0.32, y + 0.70, lw - 0.64, bh, plain(body),
                 size=sz, color=DEEP, line_spacing=1.24,
                 tag=f"s31/тело{i + 1}")
    ocean_box(s, lx, 4.66, lw, 1.26)
    text_runs(s, lx + 0.30, 4.78, lw - 0.60, 1.02,
              runs_in(md.lines[2], lw - 0.60, 1.02, hi=16.5, lo=13.0,
                      accent=MID, line_spacing=1.24, tag="s31/б3"),
              line_spacing=1.24, tag="s31/б3")
    media_panel(s, 7.50, 1.18, 5.30, 4.74, image=md.media, cap=md.cap(),
                tag="s31/свидетельство")
    ocean_box(s, 0.55, 6.06, 12.25, 0.94, fill=SURFACE, stroke=LIGHT)
    add_icon(s, "scan-eye", 0.85, 6.29, 0.46)
    text_box(s, 1.50, 6.16, 10.95, 0.76, plain(md.lines[3]), size=16.5,
             color=DEEP, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22,
             tag="s31/б4")
    speaker_notes(s, md.notes)


def build_s32(p):
    """Задержка фазы ③: расчёт проверяется расчётом."""
    md = load_slide_md("s32")
    s = blank(p)
    title(s, md.title, size=30, tag="s32/заголовок")
    # цепочка «кого чем проверяют» и строка задержки — из первой строки файла
    parts = sentences(md.lines[0])
    delay = parts[-1] if parts[-1].startswith("Задержка") else None
    chain = parts[:-1] if delay else parts
    y, hh = 1.30, 1.66
    aw = 0.50
    sw = (12.25 - (len(chain) - 1) * aw) / len(chain)
    for i, part in enumerate(chain):
        head, body = _dash_split(part)
        if head is None:                      # «Суррогат проверяют решателем»
            head, _, body = part.partition(" ")
        x = 0.55 + i * (sw + aw)
        ocean_box(s, x, y, sw, hh)
        head = head.rstrip(".")
        hsz = fit_size(head, sw - 0.40, 0.50, hi=19.0, lo=14.0,
                       line_spacing=1.14, bold=True, tag=f"s32/звено{i}")
        text_box(s, x + 0.20, y + 0.22, sw - 0.40, 0.50, head, size=hsz,
                 bold=True, color=MID, align=PP_ALIGN.CENTER,
                 tag=f"s32/звено{i}")
        body = body.lstrip("— ").rstrip(".")
        sz = fit_size(body, sw - 0.40, 0.72, hi=15.0, lo=12.0,
                      line_spacing=1.20, tag=f"s32/звено{i}т")
        text_box(s, x + 0.20, y + 0.82, sw - 0.40, 0.74, body, size=sz,
                 color=DEEP, align=PP_ALIGN.CENTER, line_spacing=1.20,
                 tag=f"s32/звено{i}т")
        if i < len(chain) - 1:
            arrow_r(s, x + sw + 0.06, y + hh / 2 - 0.18, aw - 0.12, 0.36,
                    fill=LIGHT)
    if delay:
        text_box(s, 0.55, 3.12, 12.25, 0.40, delay, size=17, bold=True,
                 color=MID, tag="s32/задержка")
    ocean_box(s, 0.55, 3.60, 12.25, 1.46, fill=TEAL_TINT, stroke=TEAL)
    text_runs(s, 0.90, 3.74, 11.55, 1.18,
              runs_md(md.lines[1], size=17, accent=TEAL, accent_size=18),
              anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.24, tag="s32/б2")
    gold_band(s, 0.55, 5.20, 12.25, 1.06, plain(md.lines[2]), size=20,
              tag="s32/б3")
    ocean_box(s, 0.55, 6.40, 12.25, 0.94)
    add_icon(s, "ban", 0.85, 6.63, 0.46)
    text_box(s, 1.50, 6.50, 10.95, 0.76, plain(md.lines[3]), size=16.5,
             color=DEEP, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.22,
             tag="s32/б4")
    speaker_notes(s, md.notes)


# ============================================================
# ФАЗА ④ — ИЗГОТОВЛЕНИЕ И ПОДГОТОВКА ПРОИЗВОДСТВА
# ============================================================

def build_s33(p):
    divider(p, sid="s33", here=4, head_size=28,
            media_box=(8.55, 1.05, 4.25, 5.00))


def build_s34(p):
    """Фаза, которую легко пропустить, — и технологичность."""
    md = load_slide_md("s34")
    s = blank(p)
    title(s, md.title, size=28, tag="s34/заголовок")
    lx, lw = 0.55, 8.15
    ocean_box(s, lx, 1.18, lw, 1.30)
    text_runs(s, lx + 0.28, 1.32, lw - 0.56, 1.02,
              runs_md(md.lines[0], size=17, accent_size=18),
              line_spacing=1.24, tag="s34/б1")
    icons = ["flask-conical", "cog"]
    for i, line in enumerate(md.lines[1:3]):
        head, body = bold_head(line)
        x = lx + i * 4.15
        card(s, x, 2.62, 3.95, 2.62, head, plain(body), icon=icons[i],
             accent=MID, head_size=17, body_size=14,
             body_anchor=MSO_ANCHOR.MIDDLE, tag=f"s34/к{i + 1}")
    media_panel(s, 9.00, 1.18, 3.80, 5.72, image=md.media, cap=md.cap(),
                tag="s34/фактура")
    gold_band(s, lx, 5.42, lw, 1.48, plain(md.lines[3]), size=19,
              tag="s34/вывод")
    speaker_notes(s, md.notes)


def build_s35(p):
    """База: оснастка, усадка, чем измеряют деталь."""
    md = load_slide_md("s35")
    s = blank(p)
    title(s, md.title, size=30, tag="s35/заголовок")
    lx, lw = 0.55, 8.25
    ocean_box(s, lx, 1.18, lw, 1.04)
    text_runs(s, lx + 0.28, 1.30, lw - 0.56, 0.80,
              runs_md(md.lines[0], size=16, accent=MID, accent_size=17),
              line_spacing=1.22, tag="s35/б1")
    ocean_box(s, lx, 2.36, lw, 1.56, fill=GOLD_TINT, stroke=GOLD)
    rect(s, lx, 2.36, 0.07, 1.56, GOLD)
    text_runs(s, lx + 0.32, 2.50, lw - 0.64, 1.28,
              runs_in(md.lines[1], lw - 0.64, 1.28, hi=16.5, lo=13.5,
                      accent=DEEP, line_spacing=1.22, tag="s35/б2"),
              line_spacing=1.22, tag="s35/б2")
    media_panel(s, 9.10, 1.18, 3.70, 2.74, image=md.media, cap=md.cap(),
                tag="s35/фактура")
    lead, rest = after_colon(md.lines[2])
    text_box(s, 0.55, 4.08, 12.25, 0.40, lead, size=17, bold=True, color=MID,
             tag="s35/лид3")
    tools = items(rest)
    tw = (12.25 - 2 * 0.20) / 3
    for i, t in enumerate(tools):
        head, body = _dash_split(t)
        x = 0.55 + i * (tw + 0.20)
        ocean_box(s, x, 4.56, tw, 1.50)
        add_icon(s, ["ruler", "scan-eye", "flask-conical"][i % 3], x + 0.26,
                 4.76, 0.46, color="teal")
        text_box(s, x + 0.88, 4.72, tw - 1.14, 0.46, head or t, size=16.5,
                 bold=True, color=TEAL, anchor=MSO_ANCHOR.MIDDLE,
                 tag=f"s35/средство{i}")
        body = body.lstrip("— ")
        sz = fit_size(body, tw - 0.56, 0.70, hi=15.0, lo=12.5,
                      line_spacing=1.20, tag=f"s35/средство{i}т")
        text_box(s, x + 0.28, 5.26, tw - 0.56, 0.72, body, size=sz,
                 color=DEEP, line_spacing=1.20, tag=f"s35/средство{i}т")
    gold_band(s, 0.55, 6.20, 12.25, 0.88, plain(md.lines[3]), size=21,
              tag="s35/вывод")
    speaker_notes(s, md.notes)


# ============================================================
# Сборка
# ============================================================

# Порядок ПОКАЗА, а не нумерации. Идентификаторы слайдов намеренно не
# переименованы при перестановке: на них ссылаются маркеры [for-slide-sNN] в
# главе и ключи file: в каркасе, а раскладка привязана к идентификатору и
# едет вместе со слайдом.
#
# Перестановка 2026-10-07 — слом метронома. Все шесть фаз шли одной машиной
# (заставка → база → что даёт ИИ → … → провал → чем держат), длины 8/9/8/9/11/8,
# нарастания не было. Теперь каждая фаза входит по-своему, и вход задаёт её
# драматическую роль:
#   фаза ① — холодный вход с провала (s13, s14), затем отмотка к заземлению;
#   фаза ② — чистая череда выигрышей (s18, s21 подряд), счёт съехал в хвост.
ORDER = [
    build_s01, build_s02, build_s03, build_s04, build_s05, build_s06,
    build_s07,
    # фаза ①: ДИВ → ПРОВАЛ → механизм провала → заземление → даёт → успех → граница → держат
    build_s08, build_s13, build_s14, build_s13a, build_s09, build_s09a,
    build_s09b, build_s10, build_s11, build_s11a, build_s11b,
    build_s12, build_s15,
    # фаза ②: ДИВ → база → ДАЁТ → УСПЕХ подряд → что внутри → помощник → счёт
    build_s16, build_s17, build_s18, build_s21, build_s19, build_s20,
    build_s22, build_s23, build_s24,
    # фаза ③: вход со страха (s31), разбор метода закрывает вход (s30)
    build_s25, build_s31, build_s26, build_s27, build_s28, build_s29,
    build_s30, build_s32,
    build_s33, build_s34, build_s35,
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
