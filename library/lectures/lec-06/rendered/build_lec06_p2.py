"""
Вторая половина деки Лекции 6 — слайды s36–s70 (issue #223, Phase 6).

Источники (не переписываются этим скриптом, только читаются):
  library/lectures/lec-06/deck-part2.yaml   — каркас s25–s52 (берём s36–s52)
  library/lectures/lec-06/deck-part3.yaml   — каркас s53–s70
  library/lectures/lec-06/slides/sNN-*.md   — видимый текст и заметки лектора

Палитра LOCKED: Ocean Gradient (#21295C / #065A82 / #1C7293) + бирюзовый
#028090 + золотой #F0AB00 (не меньше раза на слайд — фоном выноски, полосой
акцента или активным сегментом полосы разделов; золотым МЕЛКИМ ТЕКСТОМ не
пишем: 1,9:1 на белом не проходит контраст).
Мотив: «океанская скруглённая рамка» (радиус 12 pt, подложка #F4F7FA,
обводка #1C7293 1,5 pt) — на каждом содержательном слайде.

Холст 13,333 × 7,5 дюйма (16:9).

Сборка:  python3 build_lec06_p2.py
Выход:   rendered/lec-06-p2.pptx
"""
import math
import re
from pathlib import Path

import yaml
from PIL import Image
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ── палитра ───────────────────────────────────────────────────────────────
DEEP = RGBColor(0x21, 0x29, 0x5C)
MID = RGBColor(0x06, 0x5A, 0x82)
LIGHT = RGBColor(0x1C, 0x72, 0x93)
TEAL = RGBColor(0x02, 0x80, 0x90)
SURFACE = RGBColor(0xF4, 0xF7, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GOLD = RGBColor(0xF0, 0xAB, 0x00)
SLATE = RGBColor(0x55, 0x61, 0x70)
OUTLINE = RGBColor(0xD9, 0xE2, 0xEC)
GOLD_TINT = RGBColor(0xFE, 0xF5, 0xE0)
TEAL_TINT = RGBColor(0xE6, 0xF2, 0xF4)

SLIDE_W, SLIDE_H = 13.333, 7.5
FONT = "Arial"

HERE = Path(__file__).resolve().parent
LEC = HERE.parent
SLIDES_DIR = LEC / "slides"
OUT = HERE / "lec-06-p2.pptx"

# поля и полосы
MX = 0.55                      # левое/правое поле
MW = SLIDE_W - 2 * MX          # 12.233 — рабочая ширина
BODY_TOP = 1.78
BODY_BOT = 6.98

IDS = [f"s{i}" for i in range(36, 71)]


# ── чтение источников ─────────────────────────────────────────────────────
def load_deck():
    spec = {}
    for name in ("deck-part2.yaml", "deck-part3.yaml"):
        data = yaml.safe_load((LEC / name).read_text(encoding="utf-8"))
        for s in data.get("slides", []):
            spec[s["id"]] = s
    return spec


def load_slide_md(sid):
    files = sorted(SLIDES_DIR.glob(f"{sid}-*.md"))
    if not files:
        raise FileNotFoundError(sid)
    raw = files[0].read_text(encoding="utf-8")
    fm = re.match(r"---\n(.*?)\n---\n", raw, re.S).group(1)
    meta = yaml.safe_load(fm)
    body = raw.split("## Видимый текст слайда")[1].split("## Заметки лектора")[0]
    notes = raw.split("## Заметки лектора")[1].strip()
    paras = [p.strip() for p in body.strip().split("\n") if p.strip()]
    lines, caps = [], []
    for p in paras:
        if p.startswith("*") and p.endswith("*") and not p.startswith("**"):
            caps.append(p.strip("*").strip())
        else:
            lines.append(p)
    return meta, lines, caps, notes


def media_paths(sp):
    """Пути изображений/видео слайда в порядке каркаса."""
    out = []
    m = sp.get("media") or {}
    if m.get("kind") == "video" and m.get("path"):
        out.append({"kind": "video", "path": m["path"], "poster": m.get("poster")})
    elif m.get("paths"):
        for p in m["paths"]:
            out.append({"kind": "image", "path": p})
    elif m.get("path"):
        out.append({"kind": "image", "path": m["path"]})
    for e in sp.get("media_extra") or []:
        if e.get("kind") == "video" and e.get("path"):
            out.append({"kind": "video", "path": e["path"], "poster": e.get("poster")})
        elif e.get("path"):
            out.append({"kind": "image", "path": e["path"]})
    return out


# ── примитивы ─────────────────────────────────────────────────────────────
def new_pres():
    p = Presentation()
    p.slide_width = Inches(SLIDE_W)
    p.slide_height = Inches(SLIDE_H)
    return p


def blank(p):
    return p.slides.add_slide(p.slide_layouts[6])


def set_bg(slide, color):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = color


def no_shadow(shp):
    """Снять тень. Пустого effectLst мало: автофигура несёт <p:style> со
    ссылкой на эффект темы, и LibreOffice рисует тень по ней."""
    A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
    el = shp._element
    spPr = el.spPr
    for e in spPr.findall(A + "effectLst"):
        spPr.remove(e)
    etree.SubElement(spPr, A + "effectLst")
    for st in el.findall(P + "style"):
        el.remove(st)


def rich_runs(text):
    """'a **b** c' → [(a,False),(b,True),(c,False)]"""
    out = []
    for part in re.split(r"(\*\*[^*]+\*\*)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            out.append((part[2:-2], True))
        else:
            out.append((part, False))
    return out


def tbox(slide, x, y, w, h, *, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    return tb, tf


def put(slide, x, y, w, h, text, *, size=16, bold=False, italic=False,
        color=DEEP, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, ls=1.20,
        bold_color=None, rich=False):
    tb, tf = tbox(slide, x, y, w, h, anchor=anchor)
    par = tf.paragraphs[0]
    par.alignment = align
    par.line_spacing = ls
    chunks = rich_runs(text) if rich else [(text, bold)]
    for txt, bd in chunks:
        r = par.add_run()
        r.text = txt
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bd or bold
        r.font.italic = italic
        r.font.color.rgb = (bold_color or color) if (bd and bold_color) else color
    return tb


def paras(slide, x, y, w, h, items, *, size=16, color=DEEP, ls=1.24,
          gap_pt=None, bullet=None, bold_color=MID, align=PP_ALIGN.LEFT,
          anchor=MSO_ANCHOR.MIDDLE, italic=False):
    """Несколько абзацев в одной рамке, с разбором **жирного**."""
    tb, tf = tbox(slide, x, y, w, h, anchor=anchor)
    gap = gap_pt if gap_pt is not None else size * 0.52
    for i, item in enumerate(items):
        par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        par.alignment = align
        par.line_spacing = ls
        if i:
            par.space_before = Pt(gap)
        if bullet:
            r = par.add_run()
            r.text = bullet
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.bold = True
            r.font.color.rgb = LIGHT
        for txt, bd in rich_runs(item):
            r = par.add_run()
            r.text = txt
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.bold = bd
            r.font.italic = italic
            r.font.color.rgb = bold_color if bd else color
    return tb


# ── измерение текста по настоящим метрикам Liberation Sans ────────────────
_LO = Path("/home/harness/.local/libreoffice-portable/share/fonts/truetype")
_TTF = {False: _LO / "LiberationSans-Regular.ttf",
        True: _LO / "LiberationSans-Bold.ttf"}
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


def n_lines(text, size, w_in, bold=False, prefix=""):
    """Сколько строк займёт абзац в рамке шириной w_in дюймов."""
    maxw = w_in * 72.0
    plain = prefix + re.sub(r"\*\*", "", text)
    words = plain.split()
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


def need_h(items, size, w_in, *, ls=1.24, gap_ratio=0.52, bullet_len=0,
           bold=False):
    """Высота блока абзацев в дюймах."""
    pre = " " * bullet_len
    n = sum(n_lines(it, size, w_in, bold, pre) for it in items)
    return (n * size * ls * LH
            + max(0, len(items) - 1) * size * gap_ratio) / 72.0 * SAFE


WARN = []
MISSING = []


def fit(items, w, h, *, lo=11.0, hi=18.0, ls=1.24, bullet_len=0,
        gap_ratio=0.52, bold=False, floor=9.0, tag=""):
    """Кегль, при котором абзацы точно укладываются в рамку w × h (дюймы).
    Ниже `lo` опускаемся только чтобы не вылезти за рамку, и записываем это
    в WARN — такие места надо перекладывать руками, а не мельчить."""
    f = hi
    while f > floor:
        if need_h(items, f, w, ls=ls, gap_ratio=gap_ratio,
                  bullet_len=bullet_len, bold=bold) <= h:
            if f < lo and tag:
                WARN.append(f"{tag}: кегль {f:.1f} < {lo:.1f} — тесно")
            return round(f, 1)
        f -= 0.25
    if tag:
        WARN.append(f"{tag}: НЕ ВЛЕЗАЕТ даже при {floor:.1f}")
    return floor


def obox(slide, x, y, w, h, *, fill=SURFACE, stroke=LIGHT, pt=1.5, radius=12.0):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                 Inches(x), Inches(y), Inches(w), Inches(h))
    try:
        shp.adjustments[0] = max(0.03, min(0.26,
                                           (radius / 72.0) / max(min(w, h) / 2.0, 0.4)))
    except Exception:
        pass
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if stroke is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = stroke
        shp.line.width = Pt(pt)
    no_shadow(shp)
    return shp


def rect(slide, x, y, w, h, fill, *, stroke=None, pt=1.2, radius=False,
         adj=0.14):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if stroke is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = stroke
        shp.line.width = Pt(pt)
    if radius:
        try:
            shp.adjustments[0] = adj
        except Exception:
            pass
    no_shadow(shp)
    return shp


def arrow(slide, x, y, w, h, *, fill=MID, shape=MSO_SHAPE.RIGHT_ARROW):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    no_shadow(shp)
    return shp


def callout(slide, x, y, w, h, text, *, size=None, tint=GOLD_TINT, edge=GOLD,
            bar=GOLD, bold=True, min_size=12.0, max_size=18.0):
    """Выноска: подложка-тинт, обводка, вертикальная полоса-акцент слева."""
    rect(slide, x, y, w, h, tint, stroke=edge, pt=1.5, radius=True, adj=0.12)
    rect(slide, x + 0.14, y + 0.14, 0.08, h - 0.28, bar)
    inner_w = w - 0.68
    size = size or fit([text], inner_w, h - 0.30, lo=min_size, hi=max_size,
                       ls=1.22, bold=bold)
    put(slide, x + 0.40, y + 0.12, inner_w, h - 0.24, text, size=size,
        bold=bold, color=DEEP, anchor=MSO_ANCHOR.MIDDLE, ls=1.22, rich=True,
        bold_color=DEEP)


def notes_of(slide, text):
    slide.notes_slide.notes_text_frame.text = text


# ── картинки ──────────────────────────────────────────────────────────────
DERIVED = HERE / "assets" / "derived"


MAX_PX = 2200          # длинная сторона; на 6" это ещё ~360 ppi


def prep_image(path):
    """Путь к файлу, пригодному для вставки.

    Делает ровно две вещи и обе — с ТЕМ ЖЕ изображением, никогда не подменяя
    его другим:
      * MPO (мультикадровый JPEG с Викисклада) python-pptx не принимает —
        перекладываем кадр в PNG;
      * снимок длиннее 2200 px по длинной стороне ужимаем до 2200. На слайде
        13,3" рисунок шире 6" не бывает, то есть это всё ещё около 360 ppi,
        а дека из полноразмерных снимков весит под сотню мегабайт.
    Производные лежат рядом, в rendered/assets/derived; исходники не трогаем.
    """
    p = Path(path)
    if not p.exists():
        return p
    try:
        with Image.open(p) as im:
            fmt, (w, h) = im.format, im.size
            ok_fmt = fmt in ("JPEG", "PNG", "GIF", "BMP", "TIFF")
            big = max(w, h) > MAX_PX
            if ok_fmt and not big:
                return p
            DERIVED.mkdir(parents=True, exist_ok=True)
            ext = ".png" if (fmt == "PNG" or not ok_fmt) else ".jpg"
            out = DERIVED / (p.stem + ext)
            if out.exists():
                return out
            img = im
            if big:
                k = MAX_PX / max(w, h)
                img = im.resize((round(w * k), round(h * k)), Image.LANCZOS)
            if ext == ".jpg":
                img.convert("RGB").save(out, "JPEG", quality=88, optimize=True)
            else:
                img.save(out, "PNG", optimize=True)
            return out
    except Exception:
        return p


def img_ratio(path):
    try:
        with Image.open(path) as im:
            return im.size[0] / im.size[1]
    except Exception:
        return 4 / 3


def framed_image(slide, path, x, y, w, h, *, frame=True, pad=0.10):
    """Рисунок внутри океанской рамки, пропорции сохранены."""
    p = LEC / path if not str(path).startswith("/") else Path(path)
    p = prep_image(p)
    if not p.exists():
        obox(slide, x, y, w, h, fill=WHITE, stroke=OUTLINE, pt=1.5)
        put(slide, x + 0.2, y + 0.2, w - 0.4, h - 0.4,
            "место под изображение — файла нет",
            size=11, italic=True, color=SLATE, align=PP_ALIGN.CENTER,
            anchor=MSO_ANCHOR.MIDDLE)
        MISSING.append(str(path))
        return (x, y, w, h)
    iw, ih = w - 2 * pad, h - 2 * pad
    r = img_ratio(p)
    if r > iw / ih:
        aw, ah = iw, iw / r
    else:
        ah, aw = ih, ih * r
    ax, ay = x + (w - aw) / 2, y + (h - ah) / 2
    if frame:
        obox(slide, ax - pad, ay - pad, aw + 2 * pad, ah + 2 * pad,
             fill=WHITE, stroke=LIGHT, pt=1.5)
    slide.shapes.add_picture(str(p), Inches(ax), Inches(ay),
                             width=Inches(aw), height=Inches(ah))
    return (ax - pad, ay - pad, aw + 2 * pad, ah + 2 * pad)


def framed_video(slide, path, poster, x, y, w, h, *, pad=0.10):
    """Ролик с постером. Без постера не вставляем — ограничение каркаса."""
    vp = LEC / path
    pp = prep_image(LEC / poster) if poster else None
    if not vp.exists() or pp is None or not pp.exists():
        return framed_image(slide, path if vp.exists() else "", x, y, w, h)
    iw, ih = w - 2 * pad, h - 2 * pad
    r = img_ratio(pp)
    if r > iw / ih:
        aw, ah = iw, iw / r
    else:
        ah, aw = ih, ih * r
    ax, ay = x + (w - aw) / 2, y + (h - ah) / 2
    obox(slide, ax - pad, ay - pad, aw + 2 * pad, ah + 2 * pad,
         fill=WHITE, stroke=LIGHT, pt=1.5)
    slide.shapes.add_movie(str(vp), Inches(ax), Inches(ay),
                           Inches(aw), Inches(ah),
                           poster_frame_image=str(pp), mime_type="video/mp4")
    return (ax - pad, ay - pad, aw + 2 * pad, ah + 2 * pad)


def caption(slide, x, y, w, h, text, *, size=10.5, align=PP_ALIGN.LEFT):
    if not text:
        return
    s = fit([text], w, h, lo=8.5, hi=size, ls=1.14)
    put(slide, x, y, w, h, text, size=s, italic=True, color=LIGHT,
        align=align, ls=1.14, anchor=MSO_ANCHOR.TOP)


# ── шапка слайда ──────────────────────────────────────────────────────────
SECTION_EYEBROW = {
    "Фаза ④. Изготовление и подготовка производства": "ФАЗА ④ · ИЗГОТОВЛЕНИЕ И ПОДГОТОВКА ПРОИЗВОДСТВА",
    "Фаза ⑤. Испытания и измерения — на железе": "ФАЗА ⑤ · ИСПЫТАНИЯ И ИЗМЕРЕНИЯ, НА ЖЕЛЕЗЕ",
    "Фаза ⑥. Модель внутри поставленного изделия": "ФАЗА ⑥ · МОДЕЛЬ ВНУТРИ ПОСТАВЛЕННОГО ИЗДЕЛИЯ",
    "Сборка сквозного вопроса": "СБОРКА СКВОЗНОГО ВОПРОСА",
    "Закрытие": "ЗАКРЫТИЕ",
}


def head(slide, sp, *, title_size=26.0):
    """Надзаголовок раздела, заголовок-утверждение, золотая полоса-акцент.
    Возвращает нижнюю границу шапки."""
    eyebrow = SECTION_EYEBROW.get(sp.get("section", ""), "")
    if eyebrow:
        put(slide, MX, 0.32, MW, 0.28, eyebrow, size=12, bold=True,
            color=TEAL, ls=1.0)
    title = sp["title"]
    size = title_size
    while size > 18.0 and n_lines(title, size, MW, True) > 2:
        size -= 0.5
    nl = n_lines(title, size, MW, True)
    h = nl * size * 1.12 * LH / 72.0 * 1.03
    put(slide, MX, 0.66, MW, h, title, size=size, bold=True, color=DEEP,
        ls=1.12)
    ry = 0.66 + h + 0.14
    rect(slide, MX, ry, 1.15, 0.055, GOLD)
    return ry + 0.055


# ── полоса разделов (только на разделителях) ───────────────────────────────
NAV = ["Вход", "Требования", "Модель", "Расчёт", "Изготовление",
       "Испытания", "В изделии", "Вопрос", "Закрытие"]


def nav_bar(slide, here):
    y, ch = 6.78, 0.38
    gap = 0.07
    cw = (MW - gap * (len(NAV) - 1)) / len(NAV)
    for i, label in enumerate(NAV):
        x = MX + i * (cw + gap)
        if i == here:
            rect(slide, x, y, cw, ch, GOLD, stroke=GOLD, pt=1.4, radius=True,
                 adj=0.30)
            col, bold = DEEP, True
        elif i < here:
            rect(slide, x, y, cw, ch, TEAL_TINT, stroke=TEAL, pt=1.0,
                 radius=True, adj=0.30)
            col, bold = TEAL, False
        else:
            rect(slide, x, y, cw, ch, WHITE, stroke=OUTLINE, pt=1.0,
                 radius=True, adj=0.30)
            col, bold = SLATE, False
        put(slide, x + 0.03, y + 0.015, cw - 0.06, ch - 0.03, label,
            size=9.5, bold=bold, color=col, align=PP_ALIGN.CENTER,
            anchor=MSO_ANCHOR.MIDDLE, ls=1.0)


# ══════════════════════════════════════════════════════════════════════════
#  РАСКЛАДКИ
# ══════════════════════════════════════════════════════════════════════════
def lay_divider(p, sp, md, nav_idx):
    """Разделитель раздела: медиа слева, крупный заголовок справа, полоса разделов."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, SURFACE)
    # ── левая половина: ролик (с постером) или фактура
    mw, mh = 6.30, 4.20
    mx, my = MX, 1.24
    items = media_paths(sp)
    cap_list = CAPTIONS.get(sp["id"], caps)
    if items:
        it = items[0]
        if it["kind"] == "video":
            box = framed_video(s, it["path"], it.get("poster"), mx, my, mw, mh)
        else:
            box = framed_image(s, it["path"], mx, my, mw, mh)
        cy_ = box[1] + box[3] + 0.14 if box else my + mh + 0.14
        caption(s, mx + 0.06, cy_, mw - 0.12, 0.74,
                cap_list[0] if cap_list else None, size=11.0)
    # ── правая половина: надзаголовок, заголовок, рамка смысла, тег
    tx = MX + mw + 0.52
    tw = SLIDE_W - tx - MX
    title = lines[0].strip("*").strip()
    tag = lines[-1] if "·" in lines[-1] else None
    rest = lines[1:-1] if tag else lines[1:]
    if "." in title:
        pre, _, post = title.partition(".")
        eyebrow, big = pre.upper(), post.strip()
    else:
        eyebrow, big = "РАЗДЕЛ", title
    put(s, tx, 1.26, tw, 0.36, eyebrow, size=16, bold=True, color=TEAL,
        ls=1.0)
    tsz = fit([big], tw, 1.82, lo=24.0, hi=38.0, ls=1.10)
    put(s, tx, 1.72, tw, 1.86, big, size=tsz, bold=True, color=DEEP, ls=1.10)
    rect(s, tx, 3.72, 0.085, 1.42, TEAL)
    fsz = fit(rest, tw - 0.32, 1.42, lo=13.0, hi=17.5, ls=1.26)
    paras(s, tx + 0.30, 3.72, tw - 0.30, 1.42, rest, size=fsz, color=MID,
          ls=1.26, bold_color=DEEP)
    if tag:
        tagw = min(tw, 0.105 * len(tag) + 0.80)
        rect(s, tx, 5.38, tagw, 0.58, GOLD_TINT, stroke=GOLD, pt=1.6,
             radius=True, adj=0.26)
        put(s, tx + 0.26, 5.38, tagw - 0.52, 0.58, tag, size=14.0, bold=True,
            color=DEEP, anchor=MSO_ANCHOR.MIDDLE, ls=1.0)
    nav_bar(s, nav_idx)
    notes_of(s, notes)
    return s


def media_stack(s, sp, x, y, w, h, caps, *, items=None):
    """Колонка медиа: 1–3 блока по вертикали, под каждым подпись."""
    items = items if items is not None else media_paths(sp)
    n = max(1, len(items))
    cap_h = max([need_h([caps[i]], 10.5, w - 0.12, ls=1.14) + 0.12
                 for i in range(min(n, len(caps))) if caps[i]] or [0.30])
    gap = 0.14
    bh = (h - (n - 1) * gap - n * cap_h) / n
    for i, it in enumerate(items):
        by = y + i * (bh + cap_h + gap)
        if it["kind"] == "video":
            box = framed_video(s, it["path"], it.get("poster"), x, by, w, bh)
        else:
            box = framed_image(s, it["path"], x, by, w, bh)
        c = caps[i] if i < len(caps) else None
        cy_ = (box[1] + box[3] + 0.10) if box else (by + bh + 0.08)
        caption(s, x + 0.04, min(cy_, by + bh + 0.08), w - 0.08,
                cap_h + (by + bh - cy_) + 0.06, c, size=10.5)


def lay_split(p, sp, md, *, rev=False, text_frac=0.52, gold="auto"):
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    gold_idx = resolve_gold(sp["id"], lines, gold)
    body = [l for i, l in enumerate(lines) if i != gold_idx]
    gline = lines[gold_idx] if gold_idx is not None else None
    tw = MW * text_frac
    mw = MW - tw - 0.50
    tx = MX if not rev else MX + mw + 0.50
    mx = MX + tw + 0.50 if not rev else MX
    h = BODY_BOT - y0
    gh = 0.0
    if gline:
        gh = max(0.72, min(1.30, fit_block_height(gline, tw - 0.70)))
    bh = h - (gh + 0.22 if gline else 0)
    obox(s, tx, y0, tw, bh)
    fsz = fit(body, tw - 0.90, bh - 0.46, lo=12.0, hi=18.0, ls=1.26,
              bullet_len=3, tag=f"{sp['id']}/текст")
    paras(s, tx + 0.42, y0 + 0.23, tw - 0.80, bh - 0.46, body, size=fsz,
          ls=1.26, bullet="•  ")
    if gline:
        callout(s, tx, y0 + bh + 0.22, tw, gh, gline)
    cap_list = CAPTIONS.get(sp["id"], caps)
    media_stack(s, sp, mx, y0, mw, h, cap_list)
    notes_of(s, notes)
    return s


def callout_h(text, w, *, size=15.5, lo=1.00, hi=1.60, bold=True):
    """Высота золотой выноски под одну фразу, по настоящим метрикам."""
    h = need_h([text], size, w - 0.76, ls=1.22, bold=bold) + 0.34
    return max(lo, min(hi, h))


def fit_block_height(text, w):
    return callout_h(text, w)


def lay_topstrip(p, sp, md, *, gold="auto", strip_items=None,
                 text_frac=0.605):
    """Текст сверху во всю ширину, полоса изображений снизу."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    gold_idx = resolve_gold(sp["id"], lines, gold)
    body = [l for i, l in enumerate(lines) if i != gold_idx]
    gline = lines[gold_idx] if gold_idx is not None else None
    items = strip_items if strip_items is not None else media_paths(sp)
    n = max(1, len(items))
    avail = BODY_BOT - y0
    tw = MW * text_frac if gline else MW
    # высота текста — из содержания при целевом кегле 14 пт
    th = need_h(body, 14.0, tw - 0.90, ls=1.26, bullet_len=3) + 0.50
    cap_h = max(need_h([c], 10.5, (MW - 0.26 * (n - 1)) / n - 0.08, ls=1.14)
                for c in (CAPTIONS.get(sp["id"], caps) or [""])) + 0.12
    th = max(1.60, min(th, avail - 1.45 - cap_h - 0.30))
    if gline:
        obox(s, MX, y0, tw, th)
        fsz = fit(body, tw - 0.90, th - 0.46, lo=12.0, hi=16.0, ls=1.26,
                  bullet_len=3, tag=f"{sp['id']}/текст")
        paras(s, MX + 0.42, y0 + 0.23, tw - 0.84, th - 0.46, body, size=fsz,
              ls=1.26, bullet="•  ")
        gx = MX + tw + 0.30
        callout(s, gx, y0, MW - tw - 0.30, th, gline, max_size=19.0)
    else:
        obox(s, MX, y0, MW, th)
        fsz = fit(body, MW - 0.90, th - 0.46, lo=12.0, hi=16.0, ls=1.26,
                  bullet_len=3, tag=f"{sp['id']}/текст")
        paras(s, MX + 0.42, y0 + 0.23, MW - 0.84, th - 0.46, body, size=fsz,
              ls=1.26, bullet="•  ")
    sy = y0 + th + 0.30
    gap = 0.26
    cw = (MW - gap * (n - 1)) / n
    cap_list = CAPTIONS.get(sp["id"], caps)
    ih = BODY_BOT - sy - cap_h
    for i, it in enumerate(items):
        x = MX + i * (cw + gap)
        if it["kind"] == "video":
            box = framed_video(s, it["path"], it.get("poster"), x, sy, cw, ih)
        else:
            box = framed_image(s, it["path"], x, sy, cw, ih)
        cy_ = min(box[1] + box[3] + 0.10, sy + ih + 0.08) if box \
            else sy + ih + 0.08
        caption(s, x + 0.04, cy_, cw - 0.08,
                (sy + ih + cap_h) - cy_ - 0.02,
                cap_list[i] if i < len(cap_list) else None, size=10.5)
    notes_of(s, notes)
    return s


def lay_full(p, sp, md, *, gold="auto"):
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    gold_idx = resolve_gold(sp["id"], lines, gold)
    body = [l for i, l in enumerate(lines) if i != gold_idx]
    gline = lines[gold_idx] if gold_idx is not None else None
    h = BODY_BOT - y0
    gh = 1.05 if gline else 0
    bh = h - (gh + 0.26 if gline else 0)
    obox(s, MX, y0, MW, bh)
    fsz = fit(body, MW - 1.0, bh - 0.52, lo=13.0, hi=19.0, ls=1.30,
              bullet_len=3, tag=f"{sp['id']}/текст")
    paras(s, MX + 0.46, y0 + 0.26, MW - 0.92, bh - 0.52, body, size=fsz,
          ls=1.30, bullet="•  ")
    if gline:
        callout(s, MX, y0 + bh + 0.26, MW, gh, gline, max_size=19.0)
    notes_of(s, notes)
    return s


# индекс строки под золотую выноску (по смыслу, не механически)
GOLD_IDX = {
    "s36": 2, "s37": 3, "s38": 3, "s39": 4, "s41": 3, "s43": 4, "s46": 4,
    "s47": 3, "s48": 4, "s50": 4, "s52": 3, "s54": 4, "s55": 4, "s56": 4,
    "s57": 4, "s58": 4, "s59": 4, "s64": 3, "s67": 4, "s69": 4,
}


def resolve_gold(sid, lines, mode):
    if mode is None:
        return None
    if isinstance(mode, int):
        return mode if 0 <= mode < len(lines) else None
    idx = GOLD_IDX.get(sid)
    if idx is not None and 0 <= idx < len(lines):
        return idx
    return len(lines) - 1 if lines else None


# ══════════════════════════════════════════════════════════════════════════
#  ПОДПИСИ К ИЗОБРАЖЕНИЯМ
#  Порядок соответствует порядку медиа в каркасе (media, затем media_extra).
#  Там, где каркас требует оговорки («подпись обязана это сказать»), она здесь.
# ══════════════════════════════════════════════════════════════════════════
CAPTIONS = {
    "s36": ["Графический абстракт публикации: снимки слоя порошка, конвейер "
            "сети, таблицы показателей. Исследовательский набор, не цех"],
    "s37": ["Снимок частиц металлического порошка на электронном микроскопе — "
            "само измерение, по которому считают погрешность",
            "Двигатель — изделие, в которое идут проверяемые томографией "
            "лопатки. Кадр самого контроля на фотографии не изображён"],
    "s38": ["Рисунки публикации рядом: предсказанная пористость против "
            "настоящей, порознь для малых и крупных образцов. На малых облако "
            "точек отрывается от диагонали"],
    "s39": ["Рисунок того же обзора, откуда взята цитата. Отдельного графика "
            "именно с этой матрицей ошибок в источнике нет: фраза дана "
            "текстом, на рисунке соседний разбор того же документа"],
    "s40": ["Раздельные доли обнаружения дефектов в томографических объёмах "
            "литья. Это не сама журнальная статья (закрыта платным доступом), "
            "а открытая конференционная работа тех же ведущих авторов про тот "
            "же конвейер",
            "Головка блока цилиндров — класс литой детали, которую "
            "просвечивают томографом. Объём из разбираемой работы на "
            "фотографии не изображён"],
    "s41": ["Направляющая лопатка турбины с перфорацией плёночного охлаждения "
            "— деталь, в которую к моменту обнаружения уже вложены оснастка и "
            "партия"],
    "s42": ["Испытание до разрушения: обшивка рвётся, разлетаются фрагменты. "
            "NASA, общественное достояние"],
    "s43": ["Вибростенд с поясняющей надписью. Момента тряски в источнике "
            "нет — взят фрагмент с надписью. NASA Goddard, общественное "
            "достояние"],
    "s44": [],
    "s45": [],
    "s46": ["Предсказание сигнала датчика против истинного сигнала с "
            "внесёнными выбросами, с увеличенным врезом: предложенная кривая "
            "идёт гладко там, где в сигнале выброс",
            "Пуск на лётных испытаниях — откуда берётся телеметрия, в которой "
            "потом ищут пропуски. Аппарат того же класса; изделие из "
            "разбираемой работы не изображено"],
    "s47": ["Матрица ошибок классификатора на тестовом наборе из 32 снимков: "
            "диагональ почти полностью заполнена, одна ошибка видна глазом"],
    "s48": ["График: одна запись вибростенда в двух видах — записанные "
            "отсчёты и выход обработки контроллера. Подписи осей внутри "
            "рисунка английские: по горизонтали частота, по вертикали "
            "спектральная плотность мощности",
            "Вибростенд — класс оборудования. Стенд и испытание из "
            "разбираемого случая на фотографии не изображены"],
    "s49": ["Реальные каналы тестовых записей: записанный сигнал и "
            "восстановление модели. Восстановление сглаживает форму и "
            "смещает уровень, то есть измерению не равно",
            "Шасси-динамометрический стенд — класс испытания, откуда берутся "
            "записи с пропусками"],
    "s50": ["Испытательный стенд: верхняя ступень опускается краном в "
            "тестовый бокс. Та же площадка и тот же класс криогенных "
            "испытаний, но не тот самый стенд из разбираемого случая"],
    "s51": ["Фото того самого прожига: хвостовая часть с работающими "
            "двигателями. ABL Space Systems, июль 2024",
            "Залипший датчик: два избыточных термодатчика одного испытания "
            "идут вместе, потом один уходит на постоянное значение и там "
            "остаётся. Алгоритм выдал это как «аномалию». Разбор стендовых "
            "записей, NASA, 2009"],
    "s52": ["Обледенение лопасти крупным планом — физическое явление, по "
            "которому диагностика даёт ложные срабатывания. Фотоиллюстрация "
            "явления, не кадр из разбираемой работы"],
    "s53": ["Стенд с факелом, общий план — изделие под нагрузкой. NASA, "
            "общественное достояние"],
    "s54": ["Двигатель на крыле самолёта — изделие, внутри которого работает "
            "модель",
            "Грузовик на дороге: телематика передаёт данные, а решение "
            "принимается на борту"],
    "s55": ["Таблицы рецензируемой публикации: точность на бортовом чипе 92% "
            "и ложноположительных 1,03% — те самые два числа",
            "Навигационный снимок слева и цветная карта классификации "
            "рельефа справа",
            "Плата бортового вычислителя в руке — настоящее железо"],
    "s56": ["Собственный слайд компании от 23.06.2016: прогноз софтверной "
            "выручки 5 → 6+ → около 15 млрд",
            "Интерфейс платформы мониторинга парка: исправность и заявки на "
            "обслуживание. Результат выражен состоянием, а не предсказаниями",
            "Контрпример: каскадная диаграмма с базовым сценарием и тремя "
            "вкладами — +20% к ценности выработки против названной базы"],
    "s57": ["Навигационный кадр с выбранной целью слева и комбинированный "
            "снимок с девятью точками спектрометра на цели справа. NASA JPL",
            "Гладкая рябь песчаной поверхности — визуально однородный "
            "бесструктурный рельеф, который сломал навигацию"],
    "s58": ["Гистограммы распределения признаков по годам из отчёта самого "
            "инженера — дрейф данных между периодами виден глазом",
            "Техники обслуживают двигатель в ангаре. Фотоиллюстрация жанра; "
            "парк и записи разбираемого случая не изображены"],
    "s59": ["Экскаватор на стройплощадке — парк техники, разговор о котором "
            "идёт в Лекции 12",
            "Дверцы лифта крупным планом — второй парк того же разговора"],
    "s60": ["Полярное сияние над океаном, снято с орбиты: штормовой период "
            "2024 года. Не точная дата бури из разбираемого случая"],
    "s61": ["Лопатки газовой турбины с отверстиями плёночного охлаждения "
            "крупным планом"],
    "s62": [],
    "s63": ["График поставщика услуги: временной ряд вибрации, диагностика "
            "против обычной системы контроля состояния, размеченное окно "
            "опережения 27 дней. Это заявление вендора"],
    "s64": ["Уже показанный случай: прерванное огневое испытание",
            "Уже показанный случай: навигация вертолёта на однородном песке",
            "Уже показанный случай: отчёт с выдуманными ссылками"],
    "s65": ["", "", ""],
    "s66": [],
    "s67": ["Пульт управления реактора — место, где правильный инструмент это "
            "регламент и человек. Музейный пульт той же лаборатории, не "
            "текущий рабочий"],
    "s68": [],
    "s69": [],
    "s70": ["Полномасштабный тренировочный симулятор пульта управления "
            "станции. Это учебный симулятор, а не кадр происшествия"],
}


# ══════════════════════════════════════════════════════════════════════════
#  ОСОБЫЕ СЛАЙДЫ
# ══════════════════════════════════════════════════════════════════════════
def strip_dot(t):
    return t.rstrip(". ").strip()


def card_font(bodies, w, h, *, lo=10.5, hi=14.0, ls=1.20, gap_ratio=0.34,
              tag=""):
    """Один кегль на все карточки ряда — иначе колонки выглядят разнокалиберно."""
    return min(fit(b, w, h, lo=lo, hi=hi, ls=ls, gap_ratio=gap_ratio,
                   tag=f"{tag}/карточка{i + 1}")
               for i, b in enumerate(bodies))


def tinted(slide, x, y, w, h, text, *, tint=TEAL_TINT, edge=TEAL, bar=TEAL,
           size=None, lo=11.0, hi=15.5, bold=True, pad=0.40):
    """Рамка-оговорка: подложка-тинт, обводка, полоса-акцент слева."""
    rect(slide, x, y, w, h, tint, stroke=edge, pt=1.6, radius=True, adj=0.12)
    rect(slide, x + 0.14, y + 0.14, 0.08, h - 0.28, bar)
    s = size or fit([text], w - pad - 0.30, h - 0.26, lo=lo, hi=hi, ls=1.20,
                    bold=bold)
    put(slide, x + pad, y + 0.13, w - pad - 0.26, h - 0.26, text, size=s,
        bold=bold, color=DEEP, anchor=MSO_ANCHOR.MIDDLE, ls=1.20, rich=True,
        bold_color=MID if not bold else DEEP)


def build_s40(p, sp, md):
    """Доли порознь: знаменатель, две доли крупно, порог, вывод."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.24)
    tw = 7.90
    mx, mw = MX + tw + 0.45, MW - tw - 0.45
    avail = BODY_BOT - y0
    lead = lines[0]
    denom = "Знаменатель назван: 6 новых объёмов, 301 размеченный дефект"
    subcap = "Доли приведены порознь — примерно каждое восьмое срабатывание ложное"
    thr = ["У обнаружителя одна настройка — порог. Он двигает обе доли "
           "одновременно и в одну сторону.",
           "Поднять обнаружение, не подняв ложные тревоги, при фиксированном "
           "методе нельзя."]
    concl = "Выбирая рабочую точку, вы выбираете, чем платите."
    gap = 0.15
    h_lead = need_h([lead], 13.5, tw, ls=1.20) + 0.10
    h_den = need_h([denom], 14.0, tw - 0.72, ls=1.14, bold=True) + 0.32
    h_sub = need_h([subcap], 12.5, tw - 0.20, ls=1.16) + 0.10
    h_con = callout_h(concl, tw, size=16.5, lo=0.70, hi=0.96)
    h_thr = need_h(thr, 12.0, tw - 0.86, ls=1.22, gap_ratio=0.40,
                   bullet_len=3) + 0.40
    h_tiles = avail - (h_lead + h_den + h_sub + h_thr + h_con + 5 * gap)
    if h_tiles < 1.00:                       # не хватило — ужимаем порог
        h_thr = max(0.72, h_thr + h_tiles - 1.00)
        h_tiles = 1.00
    h_tiles = min(h_tiles, 1.55)
    y = y0
    put(s, MX, y, tw, h_lead, lead, size=13.5, color=DEEP, ls=1.20, rich=True,
        bold_color=MID)
    y += h_lead + gap
    tinted(s, MX, y, tw, h_den, denom, size=14.0, bold=True, pad=0.42)
    y += h_den + gap
    tw2, tg = (tw - 0.26) / 2, 0.26
    for i, (num, lab, col) in enumerate([("99%", "найдено", MID),
                                         ("87%", "точности находок", TEAL)]):
        x = MX + i * (tw2 + tg)
        obox(s, x, y, tw2, h_tiles)
        put(s, x + 0.10, y + 0.08, tw2 - 0.20, h_tiles * 0.56, num,
            size=min(50, h_tiles * 34), bold=True, color=col,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, ls=1.0)
        put(s, x + 0.10, y + h_tiles * 0.62, tw2 - 0.20, h_tiles * 0.32, lab,
            size=15.5, bold=True, color=DEEP, align=PP_ALIGN.CENTER, ls=1.04)
    y += h_tiles + gap
    put(s, MX + 0.10, y, tw - 0.20, h_sub, subcap, size=12.5, italic=True,
        color=LIGHT, ls=1.16)
    y += h_sub + gap
    obox(s, MX, y, tw, h_thr)
    fs = fit(thr, tw - 0.86, h_thr - 0.40, lo=11.0, hi=12.5, ls=1.22,
             gap_ratio=0.40, bullet_len=3, tag="s40/порог")
    paras(s, MX + 0.40, y + 0.20, tw - 0.80, h_thr - 0.40, thr, size=fs,
          ls=1.22, bullet="•  ", gap_pt=fs * 0.40)
    y += h_thr + gap
    callout(s, MX, y, tw, h_con, concl, size=16.5)
    media_stack(s, sp, mx, y0, mw, avail, CAPTIONS["s40"])
    notes_of(s, notes)
    return s


def build_s44(p, sp, md):
    """Три величины, сливающиеся в «точность» — три карточки и два следствия."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    avail = BODY_BOT - y0
    terms = []
    for ln in lines[:3]:
        m = re.match(r"\*\*(.+?)\*\*\s*(.*)$", ln)
        terms.append((m.group(1), m.group(2).lstrip("— ").strip()))
    h_gold = callout_h(lines[4], MW, size=16.0, lo=0.74, hi=1.10)
    h_note = need_h([lines[3]], 15.5, MW - 1.0, ls=1.26, bullet_len=3) + 0.46
    ch = avail - h_gold - h_note - 0.60
    ch = max(2.10, min(2.70, ch))
    gap = 0.30
    cw = (MW - 2 * gap) / 3
    cols = [MID, TEAL, DEEP]
    fs = card_font([[d] for _, d in terms], cw - 0.60, ch - 1.10, lo=12.0,
                   hi=15.5, ls=1.26, tag="s44")
    for i, (t, d) in enumerate(terms):
        x = MX + i * (cw + gap)
        obox(s, x, y0, cw, ch)
        rect(s, x, y0, cw, 0.66, cols[i], radius=True, adj=0.10)
        rect(s, x, y0 + 0.56, cw, 0.10, cols[i])
        put(s, x + 0.16, y0, cw - 0.32, 0.62, t, size=19, bold=True,
            color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
            ls=1.0)
        put(s, x + 0.30, y0 + 0.84, cw - 0.60, ch - 1.00, d, size=fs,
            color=DEEP, ls=1.26, anchor=MSO_ANCHOR.MIDDLE)
        if i < 2:
            arrow(s, x + cw + 0.04, y0 + ch / 2 - 0.16, gap - 0.08, 0.32,
                  fill=LIGHT)
    ny = y0 + ch + 0.30
    obox(s, MX, ny, MW, h_note)
    fn = fit([lines[3]], MW - 1.0, h_note - 0.46, lo=13.0, hi=16.5, ls=1.26,
             bullet_len=3, tag="s44/следствие")
    paras(s, MX + 0.46, ny + 0.22, MW - 0.92, h_note - 0.44, [lines[3]],
          size=fn, ls=1.26, bullet="•  ")
    callout(s, MX, ny + h_note + 0.30, MW, h_gold, lines[4], size=16.0)
    notes_of(s, notes)
    return s


def build_s45(p, sp, md):
    """Протокол как устройство прибора: перечень полей и два следствия."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    h = BODY_BOT - y0
    dw = 6.70
    obox(s, MX, y0, dw, h, fill=WHITE, stroke=LIGHT, pt=1.5)
    rect(s, MX, y0, dw, 0.60, MID, radius=True, adj=0.10)
    rect(s, MX, y0 + 0.50, dw, 0.10, MID)
    put(s, MX + 0.30, y0, dw - 0.60, 0.58, "ЧТО ОБЯЗАН СОДЕРЖАТЬ ПРОТОКОЛ",
        size=14.5, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE, ls=1.0)
    rows = lines[:3]
    ry = y0 + 0.78
    rh = (h - 0.78 - 0.20) / len(rows)
    fs = min(fit([r], dw - 1.30, rh - 0.20, lo=12.0, hi=15.5, ls=1.24,
                 tag="s45/строка") for r in rows)
    for i, r in enumerate(rows):
        yy = ry + i * rh
        if i:
            rect(s, MX + 0.34, yy - 0.02, dw - 0.68, 0.012, OUTLINE)
        rect(s, MX + 0.34, yy + rh / 2 - 0.17, 0.34, 0.34, TEAL_TINT,
             stroke=TEAL, pt=1.2, radius=True, adj=0.3)
        put(s, MX + 0.34, yy + rh / 2 - 0.17, 0.34, 0.34, str(i + 1),
            size=13, bold=True, color=TEAL, align=PP_ALIGN.CENTER,
            anchor=MSO_ANCHOR.MIDDLE, ls=1.0)
        put(s, MX + 0.84, yy, dw - 1.18, rh, r, size=fs, color=DEEP, ls=1.24,
            anchor=MSO_ANCHOR.MIDDLE, rich=True, bold_color=MID)
    rx = MX + dw + 0.46
    rw = SLIDE_W - rx - MX
    h_gold = callout_h(lines[4], rw, size=16.0, lo=1.30, hi=2.60)
    h_top = h - h_gold - 0.28
    obox(s, rx, y0, rw, h_top)
    ft = fit([lines[3]], rw - 0.90, h_top - 0.46, lo=13.0, hi=17.0, ls=1.28,
             bullet_len=3, tag="s45/следствие")
    paras(s, rx + 0.42, y0 + 0.22, rw - 0.84, h_top - 0.44, [lines[3]],
          size=ft, ls=1.28, bullet="•  ")
    callout(s, rx, y0 + h_top + 0.28, rw, h_gold, lines[4], max_size=18.0)
    notes_of(s, notes)
    return s


def build_s48(p, sp, md):
    """График слева крупно, русское объяснение осей рядом; текст справа."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    gw = 6.35
    avail = BODY_BOT - y0
    axis = ("Подписи осей внутри рисунка английские: по горизонтали частота, "
            "по вертикали спектральная плотность мощности. Две кривые — "
            "записанные отсчёты и выход обработки контроллера")
    h_axis = need_h([axis], 12.5, gw - 0.56, ls=1.22) + 0.30
    h_thumb = 1.26
    gh_ = 3.0
    gh_ = avail - h_axis - h_thumb - 0.32
    framed_image(s, sp["media"]["path"], MX, y0, gw, gh_)
    ay = y0 + gh_ + 0.16
    tinted(s, MX, ay, gw, h_axis, axis, size=12.5, bold=False, pad=0.36)
    ty = ay + h_axis + 0.16
    framed_image(s, sp["media_extra"][0]["path"], MX, ty, 2.60, h_thumb)
    caption(s, MX + 2.76, ty + 0.02, gw - 2.76, h_thumb - 0.04,
            CAPTIONS["s48"][1], size=10.5)
    rx = MX + gw + 0.44
    rw = SLIDE_W - rx - MX
    body, gline = lines[:4], lines[4]
    h_gold = callout_h(gline, rw, size=15.0, lo=0.95, hi=1.35)
    bh = avail - h_gold - 0.22
    obox(s, rx, y0, rw, bh)
    fs = fit(body, rw - 0.86, bh - 0.46, lo=12.0, hi=15.5, ls=1.24,
             bullet_len=3, tag="s48/текст")
    paras(s, rx + 0.40, y0 + 0.23, rw - 0.80, bh - 0.46, body, size=fs,
          ls=1.24, bullet="•  ")
    callout(s, rx, y0 + bh + 0.22, rw, h_gold, gline, max_size=15.5)
    notes_of(s, notes)
    return s


def build_s49(p, sp, md):
    """Свидетельство и оговорка, что числа с этого случая не берутся."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    avail = BODY_BOT - y0
    tw = 7.35
    body, gline, last = lines[:3], lines[3], lines[4]
    h_gold = callout_h(gline, tw, size=14.5, lo=0.95, hi=1.35)
    h_last = need_h([last], 13.0, tw - 0.86, ls=1.24, bullet_len=3) + 0.40
    bh = avail - h_gold - h_last - 0.44
    obox(s, MX, y0, tw, bh)
    fs = fit(body, tw - 0.86, bh - 0.46, lo=12.0, hi=15.0, ls=1.24,
             bullet_len=3, tag="s49/текст")
    paras(s, MX + 0.40, y0 + 0.23, tw - 0.80, bh - 0.46, body, size=fs,
          ls=1.24, bullet="•  ")
    callout(s, MX, y0 + bh + 0.22, tw, h_gold, gline, max_size=14.5)
    ly = y0 + bh + 0.22 + h_gold + 0.22
    obox(s, MX, ly, tw, h_last, fill=WHITE, stroke=LIGHT)
    fl = fit([last], tw - 0.86, h_last - 0.42, lo=12.0, hi=14.5, ls=1.24,
             bullet_len=3, tag="s49/хвост")
    paras(s, MX + 0.40, ly + 0.20, tw - 0.80, h_last - 0.40, [last], size=fl,
          ls=1.24, bullet="•  ")
    # правая колонка
    rx = MX + tw + 0.44
    rw = SLIDE_W - rx - MX
    warn = ("Случай в статусе кандидата: полный текст публикации не открылся, "
            "сверка не пройдена. Числа с него не берутся — рисунок показывает "
            "механизм, показателя не даёт")
    h_warn = need_h([warn], 12.0, rw - 0.70, ls=1.20) + 0.32
    h_cap1 = need_h([caps[0]], 10.5, rw - 0.12, ls=1.14) + 0.10
    h_small = 1.05
    h_img = avail - h_cap1 - h_warn - h_small - 0.46
    framed_image(s, sp["media"]["path"], rx, y0, rw, h_img)
    caption(s, rx + 0.04, y0 + h_img + 0.10, rw - 0.08, h_cap1, caps[0],
            size=10.5)
    cy = y0 + h_img + 0.10 + h_cap1 + 0.16
    tinted(s, rx, cy, rw, h_warn, warn, size=12.0, bold=True, pad=0.38)
    ty = cy + h_warn + 0.18
    framed_image(s, sp["media_extra"][0]["path"], rx, ty, 2.05, h_small)
    caption(s, rx + 2.22, ty + 0.02, rw - 2.22, h_small - 0.04,
            CAPTIONS["s49"][1], size=10.0)
    notes_of(s, notes)
    return s


def build_s51(p, sp, md):
    """Прибор сработал, но показал не то: два свидетельства и числа с базой."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    avail = BODY_BOT - y0
    tw = 7.30
    body = [lines[0], lines[1], lines[3]]
    gline, concl = lines[2], lines[4]
    h_gold = callout_h(gline, tw, size=15.0, lo=0.90, hi=1.25)
    h_con = need_h([concl], 13.5, tw - 0.72, ls=1.20) + 0.32
    bh = avail - h_gold - h_con - 0.46
    obox(s, MX, y0, tw, bh)
    fs = fit(body, tw - 0.86, bh - 0.44, lo=12.0, hi=14.5, ls=1.22,
             bullet_len=3, tag="s51/текст")
    paras(s, MX + 0.40, y0 + 0.22, tw - 0.80, bh - 0.44, body, size=fs,
          ls=1.22, bullet="•  ")
    callout(s, MX, y0 + bh + 0.22, tw, h_gold, gline, max_size=15.0)
    cy = y0 + bh + 0.22 + h_gold + 0.24
    tinted(s, MX, cy, tw, h_con, concl, size=None, lo=11.5, hi=14.0,
           bold=False, tint=SURFACE)
    rx = MX + tw + 0.44
    rw = SLIDE_W - rx - MX
    c1 = need_h([caps[0]], 10.5, rw - 0.12, ls=1.14) + 0.10
    c2 = need_h([caps[1]], 10.0, rw - 0.12, ls=1.14) + 0.10
    free = avail - c1 - c2 - 0.32
    h1, h2 = free * 0.52, free * 0.48
    framed_image(s, sp["media"]["path"], rx, y0, rw, h1)
    caption(s, rx + 0.04, y0 + h1 + 0.08, rw - 0.08, c1, caps[0], size=10.5)
    y2 = y0 + h1 + 0.08 + c1 + 0.12
    framed_image(s, sp["media_extra"][0]["path"], rx, y2, rw, h2)
    caption(s, rx + 0.04, y2 + h2 + 0.08, rw - 0.08, c2, caps[1], size=10.0)
    notes_of(s, notes)
    return s


def build_s60(p, sp, md):
    """Замыкание: три правки — три требования, петля справа налево в фазу ①."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.24)
    avail = BODY_BOT - y0
    tw = 7.60
    ix = MX + tw + 0.44
    iw = SLIDE_W - ix - MX
    h_top = need_h([lines[0]], 15.0, tw - 0.80, ls=1.22) + 0.34
    h_loop = need_h([lines[4]], 15.0, tw + iw - 1.10, ls=1.20) + 0.34
    obox(s, MX, y0, tw, h_top)
    put(s, MX + 0.40, y0 + 0.10, tw - 0.80, h_top - 0.20, lines[0], size=15.0,
        color=DEEP, anchor=MSO_ANCHOR.MIDDLE, ls=1.22, rich=True,
        bold_color=MID)
    cy = y0 + h_top + 0.26
    ch = avail - h_top - h_loop - 0.52
    # фактура — во всю высоту правой колонки, вровень с карточками
    cap_h = need_h([CAPTIONS["s60"][0]], 10.0, iw - 0.12, ls=1.14) + 0.12
    framed_image(s, sp["media"]["path"], ix, y0, iw, ch + h_top + 0.26 - cap_h
                 - 0.10)
    caption(s, ix + 0.04, cy + ch - cap_h, iw - 0.08, cap_h,
            CAPTIONS["s60"][0], size=10.0)
    gap = 0.26
    cw = (tw - 2 * gap) / 3
    heads = ["требование к измерению", "требование к области применимости",
             "требование к приёмке"]
    cols = [MID, TEAL, LIGHT]
    bodies = []
    for i in range(3):
        src_ = lines[i + 1]
        lead = src_.split("лечится", 1)[0].strip().rstrip(",")
        tail = src_.split("лечится", 1)[1] if "лечится" in src_ else src_
        tail = re.sub(r"^\s*\*\*[^*]+\*\*\s*:?\s*", "", tail).strip()
        bodies.append([lead, tail])
    hh = 0.86
    fs = card_font(bodies, cw - 0.52, ch - hh - 0.28, lo=10.5, hi=13.0,
                   ls=1.22, gap_ratio=0.40, tag="s60")
    for i in range(3):
        x = MX + i * (cw + gap)
        obox(s, x, cy, cw, ch)
        rect(s, x, cy, cw, hh, cols[i], radius=True, adj=0.10)
        rect(s, x, cy + hh - 0.10, cw, 0.10, cols[i])
        put(s, x + 0.14, cy, cw - 0.28, hh, heads[i], size=12.5, bold=True,
            color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
            ls=1.08)
        paras(s, x + 0.26, cy + hh + 0.14, cw - 0.52, ch - hh - 0.28,
              bodies[i], size=fs, ls=1.22, gap_pt=fs * 0.40, color=DEEP,
              bold_color=MID, anchor=MSO_ANCHOR.TOP)
    ly = cy + ch + 0.26
    rect(s, MX, ly, tw + 0.44 + iw, h_loop, GOLD_TINT, stroke=GOLD, pt=1.6,
         radius=True, adj=0.14)
    arrow(s, MX + 0.22, ly + h_loop / 2 - 0.17, 0.80, 0.34, fill=GOLD,
          shape=MSO_SHAPE.LEFT_ARROW)
    put(s, MX + 1.18, ly + 0.08, tw + iw - 0.86, h_loop - 0.16, lines[4],
        size=15.0, bold=True, color=DEEP, anchor=MSO_ANCHOR.MIDDLE, ls=1.20,
        rich=True, bold_color=DEEP)
    notes_of(s, notes)
    return s


def build_s62(p, sp, md):
    """Вопрос целиком — крупная типографика."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, SURFACE)
    q = lines[0].lstrip("# ").strip()
    rest = lines[1:]
    put(s, MX, 0.46, MW, 0.32, SECTION_EYEBROW["Сборка сквозного вопроса"],
        size=12, bold=True, color=TEAL, ls=1.0)
    qh = 2.76
    obox(s, MX, 1.08, MW, qh, fill=GOLD_TINT, stroke=GOLD, pt=2.0)
    rect(s, MX + 0.34, 1.42, 0.12, qh - 0.68, GOLD)
    qs = fit([q], MW - 1.40, qh - 0.50, lo=28.0, hi=44.0, ls=1.14, bold=True,
             tag="s62/вопрос")
    put(s, MX + 0.74, 1.08, MW - 1.16, qh, q, size=qs, bold=True, color=DEEP,
        anchor=MSO_ANCHOR.MIDDLE, ls=1.14)
    by = 1.08 + qh + 0.32
    bh = BODY_BOT - by
    gap = 0.28
    cw = (MW - 2 * gap) / 3
    fs = min(fit([ln], cw - 0.70, bh - 0.50, lo=12.5, hi=16.5, ls=1.26,
                 tag="s62/карточка") for ln in rest)
    for i, ln in enumerate(rest):
        x = MX + i * (cw + gap)
        obox(s, x, by, cw, bh, fill=WHITE)
        put(s, x + 0.34, by + 0.22, cw - 0.68, bh - 0.44, ln, size=fs,
            color=DEEP, ls=1.26, rich=True, bold_color=MID,
            anchor=MSO_ANCHOR.MIDDLE)
    notes_of(s, notes)
    return s


def build_s63(p, sp, md):
    """Две лестницы и свидетельство: прибор — три ступени, стадия — четыре."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.20)
    avail = BODY_BOT - y0
    lw = 6.90
    rx = MX + lw + 0.44
    rw = SLIDE_W - rx - MX
    dev = [("Независимый",
            "томография детали · фактические отказы в эксплуатации · "
            "физическая модель как эталон · внешний читатель с каталогом"),
           ("Зависимый",
            "качество на отложенной части той же выборки · тесты, написанные "
            "той же моделью, что код"),
           ("Прибора нет",
            "резервная копия, не проверенная обратным восстановлением · "
            "допущение, заложенное в алгоритм")]
    st = [("До материализации", "расчёт, модель, документ"),
          ("На образце", "одна деталь, одна оснастка, один прогон"),
          ("На партии", "серия и настроенный процесс"),
          ("У заказчика", "весь выпуск")]
    vcap = "График поставщика: размеченное окно опережения 27 дней. Заявление вендора"
    bot = [lines[2], lines[3], lines[4]]
    bcw = (MW - 2 * 0.28) / 3
    h_bot = max(need_h([t], 11.5, bcw - 0.74, ls=1.20) for t in bot) + 0.34
    h_bot = max(1.00, min(1.55, h_bot))
    top_h = avail - h_bot - 0.26
    lab_h = 0.30
    # ── левая лестница: прибор, подпись слева в цветной плашке
    put(s, MX, y0, lw, lab_h, "ПРИБОР — ТРИ СТУПЕНИ", size=11.5, bold=True,
        color=TEAL, ls=1.0)
    rh = (top_h - lab_h) / 3
    cols = [MID, LIGHT, SLATE]
    fd = min(fit([d], lw - 2.60, rh - 0.30, lo=9.5, hi=13.0, ls=1.20,
                 tag="s63/прибор") for _, d in dev)
    for i, (t, d) in enumerate(dev):
        yy = y0 + lab_h + i * rh
        bh = rh - 0.14
        obox(s, MX, yy, lw, bh)
        rect(s, MX, yy, 2.10, bh, cols[i], radius=True, adj=0.10)
        rect(s, MX + 1.90, yy, 0.20, bh, cols[i])
        put(s, MX + 0.14, yy, 1.82, bh, t, size=13.0, bold=True, color=WHITE,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, ls=1.06)
        put(s, MX + 2.30, yy, lw - 2.56, bh, d, size=fd, color=DEEP,
            anchor=MSO_ANCHOR.MIDDLE, ls=1.20)
    # ── правая лестница: стадия, однострочные ступени
    put(s, rx, y0, rw, lab_h, "СТАДИЯ — ЧЕТЫРЕ СТУПЕНИ", size=11.5, bold=True,
        color=TEAL, ls=1.0)
    srh = 0.44
    tints = [WHITE, TEAL_TINT, GOLD_TINT, GOLD_TINT]
    edges = [LIGHT, TEAL, GOLD, GOLD]
    for i, (t, d) in enumerate(st):
        yy = y0 + lab_h + i * srh
        ind = i * 0.16
        obox(s, rx + ind, yy, rw - ind, srh - 0.08, fill=tints[i],
             stroke=edges[i], pt=1.4)
        put(s, rx + ind + 0.18, yy, 1.70, srh - 0.08, t, size=11.5, bold=True,
            color=DEEP, anchor=MSO_ANCHOR.MIDDLE, ls=1.0)
        put(s, rx + ind + 1.94, yy, rw - ind - 2.12, srh - 0.08, d, size=9.5,
            color=SLATE, anchor=MSO_ANCHOR.MIDDLE, ls=1.08)
    iy = y0 + lab_h + 4 * srh + 0.14
    h_vcap = need_h([vcap], 9.5, rw - 0.12, ls=1.12) + 0.10
    h_vimg = max(0.70, (y0 + top_h) - iy - h_vcap - 0.06)
    framed_image(s, sp["media"]["path"], rx, iy, rw, h_vimg)
    caption(s, rx + 0.04, iy + h_vimg + 0.06, rw - 0.08, h_vcap, vcap,
            size=9.5)
    # ── нижняя полоса: три оставшиеся строки видимого текста
    by = y0 + top_h + 0.26
    fb = min(fit([t], bcw - 0.74, h_bot - 0.30, lo=10.0, hi=12.5, ls=1.20,
                 tag="s63/низ") for t in bot)
    for i, t in enumerate(bot):
        x = MX + i * (bcw + 0.28)
        gold_card = (i == 2)
        rect(s, x, by, bcw, h_bot, GOLD_TINT if gold_card else SURFACE,
             stroke=GOLD if gold_card else LIGHT,
             pt=1.8 if gold_card else 1.5, radius=True, adj=0.12)
        rect(s, x + 0.14, by + 0.14, 0.08, h_bot - 0.28,
             GOLD if gold_card else TEAL)
        put(s, x + 0.40, by + 0.12, bcw - 0.66, h_bot - 0.24, t, size=fb,
            color=DEEP, anchor=MSO_ANCHOR.MIDDLE, ls=1.20, rich=True,
            bold_color=MID)
    notes_of(s, notes)
    return s


def build_s65(p, sp, md):
    """Тест по трём провалам: карточка на случай, с миниатюрой свидетельства."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.22)
    h_q = need_h([lines[0]], 14.5, MW - 0.86, ls=1.12) + 0.26
    h_gold = callout_h(lines[4], MW, size=14.5, lo=0.62, hi=0.84)
    obox(s, MX, y0, MW, h_q, fill=TEAL_TINT, stroke=TEAL)
    put(s, MX + 0.42, y0, MW - 0.84, h_q, lines[0], size=14.5, bold=True,
        color=DEEP, anchor=MSO_ANCHOR.MIDDLE, ls=1.12)
    cy = y0 + h_q + 0.22
    ch = BODY_BOT - cy - h_gold - 0.22
    gap, cw = 0.28, (MW - 0.56) / 3
    items = media_paths(sp)
    titles, bodies = [], []
    for i in range(3):
        m = re.match(r"\*\*(.+?)\*\*\s*(.*)$", lines[i + 1])
        titles.append(strip_dot(m.group(1)))
        bodies.append([r.strip() for r in m.group(2).split(".") if r.strip()])
    hh = 0.66
    ith = 1.14
    th = ch - hh - ith - 0.30
    fs = card_font(bodies, cw - 0.56, th, lo=10.0, hi=12.5, ls=1.20,
                   gap_ratio=0.30, tag="s65")
    for i in range(3):
        x = MX + i * (cw + gap)
        obox(s, x, cy, cw, ch)
        rect(s, x, cy, cw, hh, MID, radius=True, adj=0.10)
        rect(s, x, cy + hh - 0.10, cw, 0.10, MID)
        put(s, x + 0.14, cy, cw - 0.28, hh, titles[i], size=12.5, bold=True,
            color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
            ls=1.06)
        if i < len(items):
            framed_image(s, items[i]["path"], x + 0.22, cy + hh + 0.10,
                         cw - 0.44, ith, frame=False, pad=0.0)
        paras(s, x + 0.28, cy + hh + ith + 0.18, cw - 0.56, th, bodies[i],
              size=fs, ls=1.20, gap_pt=fs * 0.30, color=DEEP, bold_color=MID,
              anchor=MSO_ANCHOR.TOP)
    callout(s, MX, BODY_BOT - h_gold, MW, h_gold, lines[4], size=15.0)
    notes_of(s, notes)
    return s


def build_s66(p, sp, md):
    """Три успеха и седьмая пара из нашей работы — промашка."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.20)
    avail = BODY_BOT - y0
    gap, cw = 0.28, (MW - 0.56) / 3
    titles, bodies = [], []
    for i in range(3):
        m = re.match(r"\*\*(.+?)\*\*\s*(.*)$", lines[i])
        titles.append(strip_dot(m.group(1)))
        bodies.append([strip_dot(r) for r in m.group(2).split(". ")
                       if r.strip()])
    m7 = re.match(r"\*\*(.+?)\*\*\s*(.*)$", lines[3])
    t7 = strip_dot(m7.group(1))
    b7 = [strip_dot(r) for r in m7.group(2).split(". ") if r.strip()]
    # низ: итог одной фразой и контрфактуал
    h_bot = max(need_h([lines[5]], 12.0, 7.30, ls=1.22) + 0.30, 0.82)
    # седьмая пара — поперёк: имя слева, строки в двух колонках справа
    h7 = max(need_h(b7[:2], 12.5, 4.30, ls=1.20, gap_ratio=0.34),
             need_h(b7[2:], 12.5, 4.30, ls=1.20, gap_ratio=0.34)) + 0.46
    h7 = max(1.00, min(1.30, h7))
    ch = avail - h7 - h_bot - 0.54
    ch = max(1.95, min(2.65, ch))
    hh = 0.66
    fs = card_font(bodies, cw - 0.56, ch - hh - 0.24, lo=9.5, hi=12.5,
                   ls=1.20, gap_ratio=0.30, tag="s66")
    for i in range(3):
        x = MX + i * (cw + gap)
        obox(s, x, y0, cw, ch)
        rect(s, x, y0, cw, hh, TEAL, radius=True, adj=0.10)
        rect(s, x, y0 + hh - 0.10, cw, 0.10, TEAL)
        put(s, x + 0.14, y0, cw - 0.28, hh, titles[i], size=12.5, bold=True,
            color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
            ls=1.06)
        paras(s, x + 0.28, y0 + hh + 0.12, cw - 0.56, ch - hh - 0.24,
              bodies[i], size=fs, ls=1.20, gap_pt=fs * 0.30, color=DEEP,
              bold_color=MID, anchor=MSO_ANCHOR.TOP)
    sy = y0 + ch + 0.26
    rect(s, MX, sy, MW, h7, GOLD_TINT, stroke=GOLD, pt=2.0, radius=True,
         adj=0.10)
    rect(s, MX + 0.16, sy + 0.14, 0.10, h7 - 0.28, GOLD)
    put(s, MX + 0.44, sy, 3.10, h7, t7, size=16.0, bold=True, color=DEEP,
        anchor=MSO_ANCHOR.MIDDLE, ls=1.08)
    colw = (MW - 3.70 - 0.30) / 2
    half = (len(b7) + 1) // 2
    f7 = min(fit(part, colw - 0.20, h7 - 0.30, lo=10.5, hi=12.5, ls=1.20,
                 gap_ratio=0.34, tag="s66/седьмая")
             for part in (b7[:half], b7[half:]) if part)
    for j, part in enumerate((b7[:half], b7[half:])):
        if not part:
            continue
        paras(s, MX + 3.70 + j * (colw + 0.30), sy + 0.14, colw - 0.16,
              h7 - 0.28, part, size=f7, ls=1.20, gap_pt=f7 * 0.34,
              color=DEEP, bold_color=MID)
    ry = sy + h7 + 0.26
    rh = BODY_BOT - ry
    lwid = 4.30
    obox(s, MX, ry, lwid, rh, fill=SURFACE, stroke=LIGHT, pt=1.8)
    fl = fit([lines[4]], lwid - 0.52, rh - 0.22, lo=13.0, hi=17.0, ls=1.08,
             bold=True, tag="s66/итог")
    put(s, MX + 0.26, ry, lwid - 0.52, rh, lines[4], size=fl, bold=True,
        color=DEEP, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, ls=1.08)
    cx = MX + lwid + 0.30
    ccw = SLIDE_W - MX - cx
    obox(s, cx, ry, ccw, rh, fill=WHITE, stroke=TEAL, pt=1.8)
    fc = fit([lines[5]], ccw - 0.76, rh - 0.26, lo=11.0, hi=13.0, ls=1.22,
             tag="s66/контрфактуал")
    put(s, cx + 0.38, ry, ccw - 0.74, rh, lines[5], size=fc, color=DEEP,
        ls=1.22, rich=True, bold_color=MID, anchor=MSO_ANCHOR.MIDDLE)
    notes_of(s, notes)
    return s


def build_s68(p, sp, md):
    """Чем заменить: пять строк «место — подходящий инструмент»."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    h = BODY_BOT - y0
    rows = []
    for ln in lines:
        left, _, right = ln.partition(" — ")
        rows.append((left.strip(), right.strip()))
    put(s, MX + 0.42, y0, 4.30, 0.32, "МЕСТО", size=11.5, bold=True,
        color=TEAL, ls=1.0)
    put(s, MX + 4.96, y0, MW - 4.96, 0.32, "ПОДХОДЯЩИЙ ИНСТРУМЕНТ",
        size=11.5, bold=True, color=TEAL, ls=1.0)
    ry = y0 + 0.38
    rh = (h - 0.38 - (len(rows) - 1) * 0.14) / len(rows)
    lf = min(fit([a], 4.10, rh - 0.22, lo=11.5, hi=15.0, ls=1.18, bold=True,
                 tag="s68/место") for a, _ in rows)
    rf = min(fit([b], MW - 5.22, rh - 0.22, lo=11.0, hi=14.5, ls=1.20,
                 tag="s68/инструмент") for _, b in rows)
    for i, (lft, rgt) in enumerate(rows):
        yy = ry + i * (rh + 0.14)
        gold_row = (i == len(rows) - 1)
        obox(s, MX, yy, MW, rh,
             fill=GOLD_TINT if gold_row else SURFACE,
             stroke=GOLD if gold_row else LIGHT,
             pt=1.8 if gold_row else 1.5)
        rect(s, MX + 0.16, yy + 0.14, 0.08, rh - 0.28,
             GOLD if gold_row else MID)
        put(s, MX + 0.42, yy, 4.20, rh, lft, size=lf, bold=True, color=DEEP,
            anchor=MSO_ANCHOR.MIDDLE, ls=1.18)
        rect(s, MX + 4.78, yy + 0.18, 0.014, rh - 0.36, OUTLINE)
        put(s, MX + 4.96, yy, MW - 5.20, rh, rgt, size=rf, color=DEEP,
            anchor=MSO_ANCHOR.MIDDLE, ls=1.20, rich=True, bold_color=MID)
    notes_of(s, notes)
    return s


def build_s70(p, sp, md):
    """Закрытие: hero не меньше 40% площади слайда."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    hx, hw = SLIDE_W - 6.10, 6.10          # 6,10 × 7,50 = 45,8% площади
    p_img = prep_image(LEC / sp["media"]["path"])
    cap_h = 1.10
    if p_img.exists():
        r = img_ratio(p_img)
        if r > hw / SLIDE_H:
            ah, aw = SLIDE_H, SLIDE_H * r
            s.shapes.add_picture(str(p_img), Inches(hx - (aw - hw) / 2),
                                 Inches(0), width=Inches(aw), height=Inches(ah))
        else:
            aw, ah = hw, hw / r
            s.shapes.add_picture(str(p_img), Inches(hx),
                                 Inches((SLIDE_H - ah) / 2), width=Inches(aw),
                                 height=Inches(ah))
        rect(s, 0, 0, hx, SLIDE_H, WHITE)
        rect(s, hx - 0.07, 0, 0.07, SLIDE_H, GOLD)
        rect(s, hx, SLIDE_H - cap_h, hw, cap_h, DEEP)
        put(s, hx + 0.30, SLIDE_H - cap_h, hw - 0.60, cap_h,
            CAPTIONS["s70"][0], size=11.5, italic=True, color=WHITE,
            anchor=MSO_ANCHOR.MIDDLE, ls=1.20)
    tx, tw = MX, hx - MX - 0.50
    put(s, tx, 0.50, tw, 0.30, SECTION_EYEBROW["Закрытие"], size=12,
        bold=True, color=TEAL, ls=1.0)
    ts = fit([sp["title"]], tw, 0.72, lo=24.0, hi=34.0, ls=1.10, bold=True,
             tag="s70/заголовок")
    put(s, tx, 0.88, tw, 0.76, sp["title"], size=ts, bold=True, color=DEEP,
        ls=1.10)
    rect(s, tx, 1.72, 1.15, 0.055, GOLD)
    body, gline = lines[:4], lines[4]
    by = 2.00
    bot = SLIDE_H - 0.44
    h_gold = callout_h(gline, tw, size=16.0, lo=0.90, hi=1.40)
    bh = bot - by - h_gold - 0.26
    obox(s, tx, by, tw, bh)
    fs = fit(body, tw - 0.86, bh - 0.46, lo=12.0, hi=15.5, ls=1.26,
             bullet_len=3, tag="s70/текст")
    paras(s, tx + 0.40, by + 0.23, tw - 0.80, bh - 0.46, body, size=fs,
          ls=1.26, bullet="•  ")
    callout(s, tx, by + bh + 0.26, tw, h_gold, gline, max_size=16.0)
    notes_of(s, notes)
    return s


# ══════════════════════════════════════════════════════════════════════════
#  РЕЕСТР РАСКЛАДОК
# ══════════════════════════════════════════════════════════════════════════
PLAN = {
    "s36": ("split", {"rev": True, "text_frac": 0.46}),
    "s37": ("split", {"text_frac": 0.58}),
    "s38": ("split", {"rev": True, "text_frac": 0.47}),
    "s39": ("split", {"text_frac": 0.52}),
    "s40": ("custom", build_s40),
    "s41": ("split", {"text_frac": 0.60}),
    "s42": ("divider", {"nav": 5}),
    "s43": ("split", {"rev": True, "text_frac": 0.56}),
    "s44": ("custom", build_s44),
    "s45": ("custom", build_s45),
    "s46": ("topstrip", {}),
    "s47": ("split", {"rev": True, "text_frac": 0.52}),
    "s48": ("custom", build_s48),
    "s49": ("custom", build_s49),
    "s50": ("split", {"text_frac": 0.56}),
    "s51": ("custom", build_s51),
    "s52": ("split", {"text_frac": 0.60}),
    "s53": ("divider", {"nav": 6}),
    "s54": ("split", {"text_frac": 0.56}),
    "s55": ("topstrip", {}),
    "s56": ("topstrip", {}),
    "s57": ("split", {"text_frac": 0.54}),
    "s58": ("split", {"text_frac": 0.56}),
    "s59": ("split", {"text_frac": 0.58}),
    "s60": ("custom", build_s60),
    "s61": ("divider", {"nav": 7}),
    "s62": ("custom", build_s62),
    "s63": ("custom", build_s63),
    "s64": ("topstrip", {}),
    "s65": ("custom", build_s65),
    "s66": ("custom", build_s66),
    "s67": ("split", {"text_frac": 0.58}),
    "s68": ("custom", build_s68),
    "s69": ("full", {}),
    "s70": ("custom", build_s70),
}


def main():
    spec = load_deck()
    p = new_pres()
    built = []
    for sid in IDS:
        sp = spec[sid]
        md = load_slide_md(sid)
        kind, arg = PLAN[sid]
        if kind == "custom":
            arg(p, sp, md)
        elif kind == "divider":
            lay_divider(p, sp, md, arg["nav"])
        elif kind == "split":
            lay_split(p, sp, md, **arg)
        elif kind == "topstrip":
            lay_topstrip(p, sp, md, **arg)
        elif kind == "full":
            lay_full(p, sp, md, **arg)
        else:
            raise ValueError(kind)
        built.append(sid)
    p.save(str(OUT))
    print(f"собрано слайдов: {len(built)} → {OUT}")
    if MISSING:
        print("МЕДИА НЕ НАЙДЕНО (оставлено пустое место):")
        for m in sorted(set(MISSING)):
            print("  ", m)
    if WARN:
        print("тесные места (проверить глазами):")
        for w in WARN:
            print("  ", w)


if __name__ == "__main__":
    main()
