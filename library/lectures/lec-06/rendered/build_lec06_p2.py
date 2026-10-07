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
BODY_TOP = 1.52                # 1,78 минус высота снятого надзаголовка
BODY_BOT = 6.98

# Порядок слайдов задаётся ЗДЕСЬ, а не порядком в deck*.yaml.
# s71-s73 (механизм цикла, осознанный выбор узкого места, чем держать) встают
# МЕЖДУ s68 и s69: системное утверждение делается до переноса наружу.
# Идентификаторы s69/s70 намеренно НЕ переименованы — на них ссылаются маркеры
# [for-slide-sNN] в главе, переименование разорвало бы связь. Добавлено 2026-10-06.
# Перестановка фазы ⑥ 2026-10-07: s55 и s56 поменяны местами. Необратимость
# («отсюда не отыграть») вынесена в начало фазы на s54 — это рамка, внутри
# которой читаются выигрыши; счёт за них приходит сразу следующим слайдом,
# а не через три. Раскладки едут с идентификаторами: s56 рисует кадр слева,
# s55 справа, чередование сторон сохраняется.
IDS = ([f"s{i}" for i in range(36, 55)] + ["s56", "s55"]
       + [f"s{i}" for i in range(57, 69)] + ["s71", "s72", "s73", "s69", "s70"])


# ── чтение источников ─────────────────────────────────────────────────────
def load_deck():
    spec = {}
    for name in ("deck-part2.yaml", "deck-part3.yaml"):
        data = yaml.safe_load((LEC / name).read_text(encoding="utf-8"))
        for s in data.get("slides", []):
            spec[s["id"]] = s
    return spec


_MD_CACHE = {}


def load_slide_md(sid):
    if sid in _MD_CACHE:
        return _MD_CACHE[sid]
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
    out = (meta, lines, caps, notes)
    _MD_CACHE[sid] = out
    return out


def media_paths(sp):
    """Медиа слайда — из поля `media` ЕГО ФАЙЛА, а не из каркаса.

    Источник истины — файл слайда: отзыв владельца снял ролики и нечитаемые
    свидетельства именно там, и каркас местами отстал (s40, s53, s64, s65 —
    картинка в каркасе есть, в файле слайда `media: none`; s55 — в каркасе
    другой снимок; s56, s57 — второй снимок снят). Поэтому каркас здесь
    больше не спрашивают, и `media_extra` не читают вовсе: у файла слайда
    поле ровно одно, второго изображения не бывает по построению.

    Возвращает список из нуля или одного элемента — вызывающие раскладки
    рассчитаны на список и работают при пустом.
    """
    sid = sp["id"] if isinstance(sp, dict) else str(sp)
    meta = load_slide_md(sid)[0]
    m = str(meta.get("media") or "none").strip()
    if m in ("", "none", "None"):
        return []
    if m.endswith(".mp4"):
        # Кадр-постер по умолчанию зовётся как ролик с хвостом «-poster»;
        # поле `poster` файла слайда перекрывает это имя. Так обрезанный
        # постер (s42 — остаток тайм-кода, s43 — впечатанная английская
        # подпись) живёт отдельным файлом, а исходный не трогается.
        return [{"kind": "video", "path": m,
                 "poster": str(meta.get("poster") or "").strip()
                 or m.replace(".mp4", "-poster.png")}]
    return [{"kind": "image", "path": m}]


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
#
# Надзаголовка с названием фазы («ФАЗА ⑤ · ИСПЫТАНИЯ И ИЗМЕРЕНИЯ, НА ЖЕЛЕЗЕ»)
# здесь больше нет. Он стоял над заголовком на всех 35 содержательных слайдах
# этой половины, а первая половина его не несла вовсе — на стыке s35 → s36 это
# было видно сразу. Снято у второй половины, а не добавлено первой: постоянная
# навигационная полоса на содержательном слайде — антипаттерн курса
# (CLAUDE.md), допустимый только на разделителях и обложке. Название фазы
# по-прежнему называется на разделителе, крупно и в заголовке.
#
# TITLE_Y = 0.40 — та же высота заголовка, что у первой половины
# (`build_lec06_p1.title`), поэтому при перелистывании строка не прыгает.
# BODY_TOP опущен ровно на высоту снятого надзаголовка (0,26): весь слайд
# поднялся на эту величину целиком, просвет между заголовком и телом остался
# прежним, а тело выиграло 0,26 высоты.

TITLE_Y = 0.40


def head(slide, sp, *, title_size=26.0):
    """Заголовок-утверждение и золотая полоса-акцент.
    Возвращает нижнюю границу шапки."""
    title = sp["title"]
    size = title_size
    while size > 18.0 and n_lines(title, size, MW, True) > 2:
        size -= 0.5
    nl = n_lines(title, size, MW, True)
    h = nl * size * 1.12 * LH / 72.0 * 1.03
    put(slide, MX, TITLE_Y, MW, h, title, size=size, bold=True, color=DEEP,
        ls=1.12)
    ry = TITLE_Y + h + 0.14
    # золотая черта под заголовком снята: последнее отличие шапки от первой половины (сведение 2026-10-05)
    # rect(slide, MX, ry, 1.15, 0.055, GOLD)
    return ry + 0.055


# ── полоса разделов (только на разделителях) ───────────────────────────────
NAV = ["Вход", "Требования", "Модель", "Расчёт", "Изготовление",
       "Испытания", "В изделии", "Сборка", "Закрытие"]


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
#  Разделитель — один вид на все семь
#
#  Половины рисовали его зеркально: первая — призрачная цифра фазы слева,
#  текст по центру, медиа справа, тег залит золотом; вторая — бирюзовый
#  надзаголовок, медиа слева, текст справа, тег золотым контуром. Выбран вид
#  первой половины, и здесь он воспроизведён её же мерами (0,40/2,50/190 для
#  цифры, 2,95/1,46 для заголовка, 3,46 для рамки смысла), чтобы семь
#  разделителей сведённой деки совпадали не «на глаз», а по числам.
#
#  Почему он, а не свой: цифра фазы повторяет нумерацию указателя разделов
#  внизу и держит левую половину слайда, когда медиа нет (s53) — вариант этой
#  половины оставлял там пустое место; залитый золотом тег даёт слайду
#  обязательный золотой якорь; и вид первой половины не требует бирюзового
#  надзаголовка, который с содержательных слайдов как раз снят.
#
#  Низ текстовой колонки держим выше 6,30: в сведённой деке разделители
#  рисует указатель первой половины, занимающий полосу 6,30–7,12.

NUMERAL = ["0", "①", "②", "③", "④", "⑤", "⑥", "⑦", "⑧"]

#  Место под медиа — то же, что у разделителей первой половины (s16).
DIVIDER_MEDIA_BOX = (8.10, 1.60, 4.70, 3.70)


def lay_divider(p, sp, md, nav_idx, *, head_size=30.0, media_box=None):
    """Разделитель раздела: призрачная цифра фазы слева, заголовок и рамка
    смысла по центру, медиа справа, указатель разделов внизу."""
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, SURFACE)

    items = media_paths(sp)
    # Заголовок дивайдера приходит в двух формах: «**Фаза ⑥. …**» и
    # «# Фаза ⑤. …». Снимаем обе, иначе решётка разметки уезжает на
    # экран к студенту — так и было на s42 до 2026-10-06.
    title = lines[0].lstrip("#").strip("*").strip()
    tag = lines[-1] if "·" in lines[-1] else None
    rest = lines[1:-1] if tag else lines[1:]

    # «Фаза ⑤. Испытания и измерения» → две строки: номер фазы и её имя.
    m = re.match(r"^(Фаза\s+[①-⑨]\.)\s+(.+)$", title)
    head_lines = [m.group(1), m.group(2)] if m else [title]

    mbox = media_box or DIVIDER_MEDIA_BOX
    if items:
        num_x, num_w, num_size = 0.40, 2.50, 190
        hx, hy = 2.95, 1.46
        hw = mbox[0] - hx - 0.45
        head_hi, frame_hi, frame_y, fh = head_size, 17.0, 3.46, 1.34
        tag_sz, tag_h = 14.5, 0.48
    else:
        # Медиа нет — цифра и текстовая колонка укрупняются и занимают
        # всю ширину, иначе правая половина слайда остаётся пустой.
        num_x, num_w, num_size = 0.55, 3.10, 230
        hx, hy = 3.95, 1.30
        hw = SLIDE_W - hx - 0.70
        head_hi, frame_hi, frame_y, fh = head_size + 8, 21.0, 3.62, 1.50
        tag_sz, tag_h = 17.0, 0.64

    # призрачная цифра фазы
    # Рамка цифры прижата по верху, как у первой половины: при выравнивании
    # по середине глиф садится на полдюйма ниже, и семь разделителей
    # перестают совпадать.
    put(s, num_x, 0.55, num_w, 4.10, NUMERAL[nav_idx], size=num_size,
        bold=True, color=OUTLINE, align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.TOP, ls=1.0)

    # заголовок
    bold_lines = [f"**{ln}**" for ln in head_lines]
    hsz = fit(bold_lines, hw, 2.00, lo=24.0, hi=head_hi, ls=1.10,
              gap_ratio=0.0, bold=True, tag=f"{sp['id']}/заголовок")
    paras(s, hx, hy, hw, 2.00, bold_lines, size=hsz, ls=1.10, gap_pt=0,
          color=DEEP, bold_color=DEEP, anchor=MSO_ANCHOR.TOP)

    # рамка смысла. Высота по умолчанию — как у первой половины; если текст
    # раздела длиннее её (s61 — два абзаца), рамка растёт вниз, но не ниже
    # 5,90: тег-плашка под ней обязана остаться выше указателя разделов,
    # который в сведённой деке начинается на 6,30.
    fh_max = 5.90 - tag_h - 0.26 - frame_y
    need = need_h(rest, 13.0, hw - 0.30, ls=1.28)
    if need > fh:
        fh = min(need + 0.06, max(fh, fh_max))
    rect(s, hx, frame_y, 0.06, fh, TEAL)
    fsz = fit(rest, hw - 0.30, fh, lo=13.0, hi=frame_hi, ls=1.28,
              tag=f"{sp['id']}/рамка")
    paras(s, hx + 0.26, frame_y, hw - 0.26, fh, rest, size=fsz, ls=1.28,
          color=MID, bold_color=DEEP, anchor=MSO_ANCHOR.TOP)

    # тег раздела — залит золотом
    if tag:
        tagw = min(hw, text_w(tag.replace("**", ""), tag_sz, True) / 72.0 + 0.80)
        rect(s, hx, frame_y + fh + 0.26, tagw, tag_h, GOLD, radius=True,
             adj=0.42)
        put(s, hx + 0.08, frame_y + fh + 0.26, tagw - 0.16, tag_h, tag,
            size=tag_sz, bold=True, color=DEEP, align=PP_ALIGN.CENTER,
            anchor=MSO_ANCHOR.MIDDLE, ls=1.05)

    # медиа справа
    if items:
        mx, my, mw, mh = mbox
        it = items[0]
        if it["kind"] == "video":
            box = framed_video(s, it["path"], it.get("poster"), mx, my, mw, mh)
        else:
            box = framed_image(s, it["path"], mx, my, mw, mh)
        if caps:
            cy_ = box[1] + box[3] + 0.12 if box else my + mh + 0.12
            caption(s, mx + 0.06, cy_, mw - 0.12, 0.60, caps[0], size=11.0,
                    align=PP_ALIGN.CENTER)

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
    # Снимок у слайда сняли (s38, s55, s58 — нечитаемые свидетельства) —
    # колонку под него держать не за что: текст идёт во всю ширину. Та же
    # развилка, что у разделителя выше, только здесь она отдаёт работу
    # готовой раскладке, а не повторяет её.
    if not media_paths(sp):
        return lay_full(p, sp, md, gold=gold)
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
    cap_list = caps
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
    if len(items) < 2:
        # Полоса из одного снимка — это не полоса: он уезжает маркой на дно
        # слайда, а текст висит над пустотой. Такой слайд собирает раскладка
        # «текст и медиа колонками».
        return lay_split(p, sp, md, gold=gold, text_frac=text_frac)
    n = max(1, len(items))
    avail = BODY_BOT - y0
    tw = MW * text_frac if gline else MW
    # высота текста — из содержания при целевом кегле 14 пт
    th = need_h(body, 14.0, tw - 0.90, ls=1.26, bullet_len=3) + 0.50
    cap_h = max(need_h([c], 10.5, (MW - 0.26 * (n - 1)) / n - 0.08, ls=1.14)
                for c in (caps or [""])) + 0.12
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
    cap_list = caps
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
    # Индекс строки под золотую выноску — по смыслу, не механически.
    # Пересчитано после сокращения видимого текста: у части слайдов строк
    # стало меньше, и прежние индексы указывали за конец списка (тогда
    # выноску молча получала последняя строка — иногда не та).
    "s36": 3, "s37": 2, "s38": 3, "s39": 3, "s41": 3, "s43": 3, "s46": 3,
    "s50": 3, "s52": 3, "s54": 4, "s55": 4, "s56": 4, "s57": 4, "s58": 3,
    "s59": 4, "s67": 4, "s69": 4,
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
    """Доли порознь: текст слева, числа крупно справа, вывод золотом.

    Правую колонку занимают сами числа отчёта — знаменатель полосой и две
    доли плитками, теперь рядом, а не одна под другой. Освободившейся
    высоты хватило на обещанную фактуру: полоса головки блока цилиндров
    под числами — то самое алюминиевое литьё, о контроле которого слайд.
    Все слова здесь взяты из строк слайда.
    """
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.24)
    avail = BODY_BOT - y0
    lead, nums, thr, concl = lines[0], lines[1], lines[2], lines[3]
    bolds = re.findall(r"\*\*(.+?)\*\*", nums)
    den = bolds[0].replace(", ", " · ") if bolds else ""
    tiles = []
    for b in bolds[1:]:
        m = re.match(r"^([\d.,]+\s*%)\s*(.*)$", b)
        if m:
            tiles.append((m.group(1), m.group(2).strip()))
    tw = 7.45
    rx = MX + tw + 0.46
    rw = SLIDE_W - rx - MX
    h_cap = (need_h([caps[0]], 11.0, rw - 0.20, ls=1.14) + 0.08) if caps else 0.0
    h_con = callout_h(concl, MW, size=17.5, lo=0.80, hi=1.14)
    body_h = avail - h_con - 0.28
    obox(s, MX, y0, tw, body_h)
    fs = fit([lead, thr], tw - 0.90, body_h - 0.50, lo=12.5, hi=19.0, ls=1.28,
             bullet_len=3, tag="s40/текст")
    paras(s, MX + 0.42, y0 + 0.25, tw - 0.84, body_h - 0.50, [lead, thr],
          size=fs, ls=1.28, bullet="•  ")
    # правая колонка: знаменатель полосой, под ним две доли рядом,
    # под ними — фактура того самого литья
    h_den = need_h([den], 13.0, rw - 0.80, ls=1.16, bold=True) + 0.34
    tinted(s, rx, y0, rw, h_den, den, size=13.0, bold=True, pad=0.40)
    ty = y0 + h_den + 0.16
    n = max(1, len(tiles))
    tail = nums.rsplit("—", 1)[-1].strip() if "—" in nums else ""
    h_tail = (need_h([tail], 12.0, rw - 0.36, ls=1.18) + 0.10) if tail else 0.0
    th = 1.18
    gap = 0.18
    cw = (rw - gap * (n - 1)) / n
    for i, (num, lab) in enumerate(tiles):
        xx = rx + i * (cw + gap)
        col = MID if i == 0 else TEAL
        obox(s, xx, ty, cw, th)
        put(s, xx + 0.10, ty + 0.06, cw - 0.20, th * 0.52, num,
            size=min(46.0, th * 34), bold=True, color=col,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, ls=1.0)
        put(s, xx + 0.08, ty + th * 0.56, cw - 0.16, th * 0.40, lab,
            size=13.5, bold=True, color=DEEP, align=PP_ALIGN.CENTER, ls=1.06)
    my = ty + th + 0.10
    if tail:
        put(s, rx + 0.14, my, rw - 0.28, h_tail, tail, size=12.0, italic=True,
            color=LIGHT, align=PP_ALIGN.CENTER, ls=1.18)
        my += h_tail + 0.10
    items = media_paths(sp)
    mh = y0 + body_h - my - h_cap - (0.10 if caps else 0.0)
    box = None
    if items and mh > 0.60:
        box = framed_image(s, items[0]["path"], rx, my, rw, mh)
    if caps:
        cy_ = (box[1] + box[3] + 0.10) if box else my
        caption(s, rx + 0.10, min(cy_, y0 + body_h - h_cap), rw - 0.20,
                h_cap + 0.06, caps[0], size=11.0, align=PP_ALIGN.CENTER)
    callout(s, MX, y0 + body_h + 0.28, MW, h_con, concl, size=17.5)
    notes_of(s, notes)
    return s


def build_s44(p, sp, md):
    """Три величины — три карточки, следствие и вывод золотом.

    Слайд сократили, и три определения теперь живут в двух абзацах, а не в
    трёх: пары «термин — определение» вынимаются из жирных кусков, сколько бы
    строк под них ни было отведено.
    """
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    avail = BODY_BOT - y0
    terms = []
    for ln in lines:
        for t, d in re.findall(r"\*\*(.+?)\*\*\s*—\s*([^*]+)", ln):
            terms.append((t.strip(), d.strip()))
    note, gline = lines[-2], lines[-1]
    h_gold = callout_h(gline, MW, size=16.5, lo=0.76, hi=1.14)
    h_note = need_h([note], 15.5, MW - 1.0, ls=1.26, bullet_len=3) + 0.46
    ch = avail - h_gold - h_note - 0.60
    ch = max(2.10, min(2.80, ch))
    gap = 0.30
    n = max(1, len(terms))
    cw = (MW - (n - 1) * gap) / n
    cols = [MID, TEAL, DEEP, LIGHT][:n]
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
        if i < n - 1:
            arrow(s, x + cw + 0.04, y0 + ch / 2 - 0.16, gap - 0.08, 0.32,
                  fill=LIGHT)
    ny = y0 + ch + 0.30
    obox(s, MX, ny, MW, h_note)
    fn = fit([note], MW - 1.0, h_note - 0.46, lo=13.0, hi=16.5, ls=1.26,
             bullet_len=3, tag="s44/следствие")
    paras(s, MX + 0.46, ny + 0.22, MW - 0.92, h_note - 0.44, [note],
          size=fn, ls=1.26, bullet="•  ")
    callout(s, MX, ny + h_note + 0.30, MW, h_gold, gline, size=16.5)
    notes_of(s, notes)
    return s

def build_s45(p, sp, md):
    """Перечень полей протокола слева, вопрос золотом справа во всю высоту.

    Строк на слайде стало четыре вместо пяти: отдельного «следствия» больше
    нет, и правая колонка целиком отдана вопросу — иначе над ним осталась бы
    пустая рамка.
    """
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    h = BODY_BOT - y0
    dw = 7.05
    obox(s, MX, y0, dw, h, fill=WHITE, stroke=LIGHT, pt=1.5)
    rect(s, MX, y0, dw, 0.60, MID, radius=True, adj=0.10)
    rect(s, MX, y0 + 0.50, dw, 0.10, MID)
    put(s, MX + 0.30, y0, dw - 0.60, 0.58, "ЧТО ОБЯЗАН СОДЕРЖАТЬ ПРОТОКОЛ",
        size=14.5, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE, ls=1.0)
    rows = lines[:-1]
    ry = y0 + 0.78
    rh = (h - 0.78 - 0.20) / len(rows)
    fs = min(fit([r], dw - 1.30, rh - 0.20, lo=12.0, hi=16.0, ls=1.24,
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
    callout(s, rx, y0, rw, h, lines[-1], max_size=22.0)
    notes_of(s, notes)
    return s

def build_s47(p, sp, md):
    """Три карточки и вывод золотом — снимка у слайда больше нет.

    Раньше это была раскладка «текст слева, матрица ошибок справа»; снимок
    сняли по отзыву владельца, и правая колонка осталась бы пустой. Текст
    разложен в три карточки во всю ширину, вывод — золотой полосой внизу.
    Шапок у карточек нет намеренно: своих слов для них слайд не даёт, а
    выдумывать ярлыки — добавлять содержание, которого в источнике нет.
    """
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    avail = BODY_BOT - y0
    body, gline = lines[:-1], lines[-1]
    h_gold = callout_h(gline, MW, size=17.0, lo=0.92, hi=1.34)
    ch = avail - h_gold - 0.32
    n = len(body)
    gap = 0.30
    cw = (MW - (n - 1) * gap) / n
    cols = [MID, TEAL, LIGHT, DEEP][:n]
    fs = card_font([[t] for t in body], cw - 0.82, ch - 0.46, lo=13.0,
                   hi=18.0, ls=1.30, tag="s47")
    for i, t in enumerate(body):
        x = MX + i * (cw + gap)
        obox(s, x, y0, cw, ch)
        rect(s, x + 0.20, y0 + 0.22, 0.10, ch - 0.44, cols[i])
        put(s, x + 0.50, y0 + 0.22, cw - 0.78, ch - 0.44, t, size=fs,
            color=DEEP, ls=1.30, anchor=MSO_ANCHOR.MIDDLE, rich=True,
            bold_color=MID)
    callout(s, MX, y0 + ch + 0.32, MW, h_gold, gline, size=17.0)
    notes_of(s, notes)
    return s

def build_s48(p, sp, md):
    """График слева во всю высоту, текст справа, вывод золотом.

    Второй снимок (фотография стенда) и абзац про английские подписи осей
    сняты: первого больше нет в файле слайда, второй был нашим текстом, а не
    текстом слайда. График занял освободившуюся высоту.
    """
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    avail = BODY_BOT - y0
    items = media_paths(sp)
    gw = 6.55
    h_cap = (need_h([caps[0]], 11.0, gw - 0.16, ls=1.14) + 0.10) if caps else 0.0
    box = None
    if items:
        box = framed_image(s, items[0]["path"], MX, y0, gw, avail - h_cap -
                           (0.12 if caps else 0.0))
    if caps:
        cy = (box[1] + box[3] + 0.12) if box else y0 + avail - h_cap
        caption(s, MX + 0.08, min(cy, y0 + avail - h_cap), gw - 0.16,
                h_cap + 0.06, caps[0], size=11.0)
    rx = MX + gw + 0.46
    rw = SLIDE_W - rx - MX
    body, gline = lines[:-1], lines[-1]
    h_gold = callout_h(gline, rw, size=15.5, lo=1.00, hi=1.50)
    bh = avail - h_gold - 0.24
    obox(s, rx, y0, rw, bh)
    fs = fit(body, rw - 0.86, bh - 0.46, lo=12.0, hi=16.5, ls=1.26,
             bullet_len=3, tag="s48/текст")
    paras(s, rx + 0.40, y0 + 0.23, rw - 0.80, bh - 0.46, body, size=fs,
          ls=1.26, bullet="•  ")
    callout(s, rx, y0 + bh + 0.24, rw, h_gold, gline, max_size=16.0)
    notes_of(s, notes)
    return s

def build_s49(p, sp, md):
    """Текст и правила слева, свидетельство справа во всю высоту.

    Второй снимок снят, наш трёхстрочный абзац-оговорка — тоже: у слайда
    теперь своя однострочная подпись, она и стоит под рисунком.
    """
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    avail = BODY_BOT - y0
    tw = 7.05
    body, gline = lines[:-1], lines[-1]
    h_gold = callout_h(gline, tw, size=15.0, lo=1.10, hi=1.70)
    bh = avail - h_gold - 0.26
    obox(s, MX, y0, tw, bh)
    fs = fit(body, tw - 0.86, bh - 0.46, lo=12.5, hi=17.0, ls=1.28,
             bullet_len=3, tag="s49/текст")
    paras(s, MX + 0.40, y0 + 0.23, tw - 0.80, bh - 0.46, body, size=fs,
          ls=1.28, bullet="•  ")
    callout(s, MX, y0 + bh + 0.26, tw, h_gold, gline, max_size=16.0)
    rx = MX + tw + 0.46
    rw = SLIDE_W - rx - MX
    items = media_paths(sp)
    h_cap = (need_h([caps[0]], 11.0, rw - 0.16, ls=1.14) + 0.10) if caps else 0.0
    if items:
        box = framed_image(s, items[0]["path"], rx, y0, rw,
                           avail - h_cap - (0.12 if caps else 0.0))
        if caps:
            cy = box[1] + box[3] + 0.12
            caption(s, rx + 0.08, min(cy, y0 + avail - h_cap), rw - 0.16,
                    h_cap + 0.06, caps[0], size=11.0)
    notes_of(s, notes)
    return s

def build_s51(p, sp, md):
    """Текст слева, фотография того же прожига справа во всю высоту.

    Второй снимок (график залипшего датчика) снят по отзыву владельца —
    мелкие кривые на половине колонки не читались. Оставшаяся фотография
    заняла всю высоту, подпись к ней — однострочная, из файла слайда.
    """
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    avail = BODY_BOT - y0
    tw = 7.15
    body, gline = lines[:-1], lines[-1]
    h_gold = callout_h(gline, tw, size=15.5, lo=1.00, hi=1.50)
    bh = avail - h_gold - 0.26
    obox(s, MX, y0, tw, bh)
    fs = fit(body, tw - 0.86, bh - 0.46, lo=12.0, hi=16.5, ls=1.26,
             bullet_len=3, tag="s51/текст")
    paras(s, MX + 0.40, y0 + 0.23, tw - 0.80, bh - 0.46, body, size=fs,
          ls=1.26, bullet="•  ")
    callout(s, MX, y0 + bh + 0.26, tw, h_gold, gline, max_size=16.0)
    rx = MX + tw + 0.46
    rw = SLIDE_W - rx - MX
    items = media_paths(sp)
    h_cap = (need_h([caps[0]], 11.0, rw - 0.16, ls=1.14) + 0.10) if caps else 0.0
    if items:
        box = framed_image(s, items[0]["path"], rx, y0, rw,
                           avail - h_cap - (0.12 if caps else 0.0))
        if caps:
            cy = box[1] + box[3] + 0.12
            caption(s, rx + 0.08, min(cy, y0 + avail - h_cap), rw - 0.16,
                    h_cap + 0.06, caps[0], size=11.0)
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
    # фактура — во всю высоту правой колонки, вровень с карточками.
    # Подписи у неё больше нет (владелец снял абзацные подписи), и
    # освободившуюся полосу забирает сам рисунок.
    items = media_paths(sp)
    if items:
        framed_image(s, items[0]["path"], ix, y0, iw, ch + h_top + 0.26)
    gap = 0.26
    cw = (tw - 2 * gap) / 3
    cols = [MID, TEAL, LIGHT]
    heads, bodies = [], []
    for ln in lines[1:4]:
        m = re.match(r"(.*?)\*\*(.+?)\*\*\s*:?\s*(.*)$", ln, re.S)
        if not m:
            heads.append("")
            bodies.append([ln])
            continue
        lead = re.sub(r"(,|—|-)?\s*лечится\s*$", "", m.group(1).strip())
        lead = lead.strip().rstrip(",—- ").strip()
        # В строке слайда требование стоит в творительном («лечится
        # требованием к приёмке»); шапкой карточки оно идёт в именительном.
        heads.append(m.group(2).strip().replace("требованием", "требование"))
        tail = m.group(3).strip()
        if tail:
            tail = tail[0].upper() + tail[1:]
        bodies.append([t for t in (lead, tail) if t])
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
    # Надзаголовок снят вместе с остальными; рамка вопроса поднята на его
    # высоту, чтобы сверху не осталось пустой полосы.
    qy = 0.82
    qh = 2.76
    obox(s, MX, qy, MW, qh, fill=GOLD_TINT, stroke=GOLD, pt=2.0)
    rect(s, MX + 0.34, qy + 0.34, 0.12, qh - 0.68, GOLD)
    qs = fit([q], MW - 1.40, qh - 0.50, lo=28.0, hi=44.0, ls=1.14, bold=True,
             tag="s62/вопрос")
    put(s, MX + 0.74, qy, MW - 1.16, qh, q, size=qs, bold=True, color=DEEP,
        anchor=MSO_ANCHOR.MIDDLE, ls=1.14)
    by = qy + qh + 0.32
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
    """Две лестницы: чем проверяешь — три степени, на каком шаге — четыре.

    Снимок (график поставщика с окном опережения) снят по отзыву владельца, и
    правая лестница заняла всю освободившуюся высоту. Содержание ступеней
    больше не записано в этом файле: три степени читаются из первой строки
    слайда, четыре шага — из второй, то есть правка слайда доходит до схемы
    сама.
    """
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.20)
    avail = BODY_BOT - y0
    lw = 7.30
    rx = MX + lw + 0.44
    rw = SLIDE_W - rx - MX
    # три степени — из первой строки: «Не зависит от модели: … Зависит: …
    # Проверки нет: …»
    first = re.sub(r"^\*\*[^*]+\*\*\s*", "", lines[0]).strip()
    keys = ["Не зависит от модели", "Зависит", "Проверки нет"]
    dev = []
    for i, k in enumerate(keys):
        start = first.find(k + ":")
        if start < 0:
            continue
        start += len(k) + 1
        nxt = len(first)
        for k2 in keys[i + 1:]:
            j = first.find(k2 + ":", start)
            if j > 0:
                nxt = min(nxt, j)
        body = first[start:nxt].strip().rstrip(".").strip()
        dev.append((k, re.sub(r";\s*", " · ", body)))
    # четыре шага — из второй строки, после жирной шапки
    second = re.sub(r"^\*\*[^*]+\*\*\s*", "", lines[1]).strip().rstrip(".")
    st = [x.strip().capitalize() for x in second.split("·") if x.strip()]
    bot = lines[2:]
    bcw = (MW - (len(bot) - 1) * 0.28) / len(bot)
    h_bot = max(need_h([t], 12.5, bcw - 0.74, ls=1.20) for t in bot) + 0.36
    h_bot = max(1.00, min(1.60, h_bot))
    top_h = avail - h_bot - 0.26
    lab_h = 0.32
    put(s, MX, y0, lw, lab_h, "ЧЕМ ПРОВЕРЯЕШЬ — ТРИ СТЕПЕНИ", size=11.5,
        bold=True, color=TEAL, ls=1.0)
    n = max(1, len(dev))
    rh = (top_h - lab_h) / n
    cols = [MID, LIGHT, SLATE]
    fd = min(fit([d], lw - 3.10, rh - 0.30, lo=10.5, hi=14.5, ls=1.20,
                 tag="s63/степень") for _, d in dev)
    for i, (t, d) in enumerate(dev):
        yy = y0 + lab_h + i * rh
        bh = rh - 0.16
        obox(s, MX, yy, lw, bh)
        rect(s, MX, yy, 2.60, bh, cols[i], radius=True, adj=0.10)
        rect(s, MX + 2.40, yy, 0.20, bh, cols[i])
        put(s, MX + 0.14, yy, 2.32, bh, t, size=13.0, bold=True, color=WHITE,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, ls=1.06)
        put(s, MX + 2.80, yy, lw - 3.06, bh, d, size=fd, color=DEEP,
            anchor=MSO_ANCHOR.MIDDLE, ls=1.20)
    put(s, rx, y0, rw, lab_h, "НА КАКОМ ШАГЕ ВИДНО — ЧЕТЫРЕ", size=11.5,
        bold=True, color=TEAL, ls=1.0)
    m = max(1, len(st))
    srh = (top_h - lab_h) / m
    tints = [WHITE, TEAL_TINT, GOLD_TINT, GOLD_TINT]
    edges = [LIGHT, TEAL, GOLD, GOLD]
    fsz = min(fit([t], rw - 0.80, srh - 0.26, lo=12.0, hi=18.0, ls=1.08,
                  bold=True, tag="s63/шаг") for t in st)
    for i, t in enumerate(st):
        yy = y0 + lab_h + i * srh
        ind = i * 0.22
        obox(s, rx + ind, yy, rw - ind, srh - 0.14, fill=tints[i % 4],
             stroke=edges[i % 4], pt=1.5)
        put(s, rx + ind + 0.26, yy, rw - ind - 0.52, srh - 0.14, t, size=fsz,
            bold=True, color=DEEP, anchor=MSO_ANCHOR.MIDDLE, ls=1.08)
        if i < m - 1:
            arrow(s, rx + ind + (rw - ind) / 2 - 0.16, yy + srh - 0.16, 0.32,
                  0.14, fill=LIGHT, shape=MSO_SHAPE.DOWN_ARROW)
    by = y0 + top_h + 0.26
    fb = min(fit([t], bcw - 0.74, h_bot - 0.30, lo=10.5, hi=13.5, ls=1.20,
                 tag="s63/низ") for t in bot)
    for i, t in enumerate(bot):
        x = MX + i * (bcw + 0.28)
        gold_card = (i == len(bot) - 1)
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

def build_s64(p, sp, md):
    """Опровержение прежней формулировки: что утверждали, что проверили, что вышло.

    Полоса из трёх уже показанных снимков снята по отзыву владельца (мелким
    планом они не читались), и слайд собран без медиа: сверху — прежнее
    утверждение, под ним две карточки проверки, затем вывод золотом и
    оговорка о выборке.
    """
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.26)
    avail = BODY_BOT - y0
    claim, gline, caveat = lines[0], lines[-2], lines[-1]
    mid = lines[1:-2]
    h_claim = need_h([claim], 15.0, MW - 0.90, ls=1.22) + 0.36
    h_gold = callout_h(gline, MW, size=17.5, lo=0.84, hi=1.24)
    h_cav = need_h([caveat], 13.0, MW - 0.90, ls=1.20) + 0.34
    ch = avail - h_claim - h_gold - h_cav - 0.78
    ch = max(1.40, ch)
    tinted(s, MX, y0, MW, h_claim, claim, size=15.0, bold=False,
           tint=SURFACE, edge=LIGHT, bar=LIGHT, pad=0.44)
    cy = y0 + h_claim + 0.26
    n = max(1, len(mid))
    gap = 0.30
    cw = (MW - (n - 1) * gap) / n
    cols = [TEAL, MID, LIGHT][:n]
    fs = card_font([[t] for t in mid], cw - 0.82, ch - 0.44, lo=12.5, hi=17.0,
                   ls=1.28, tag="s64")
    for i, t in enumerate(mid):
        x = MX + i * (cw + gap)
        obox(s, x, cy, cw, ch)
        rect(s, x + 0.20, cy + 0.20, 0.10, ch - 0.40, cols[i])
        put(s, x + 0.50, cy + 0.20, cw - 0.78, ch - 0.40, t, size=fs,
            color=DEEP, ls=1.28, anchor=MSO_ANCHOR.MIDDLE, rich=True,
            bold_color=MID)
    gy = cy + ch + 0.28
    callout(s, MX, gy, MW, h_gold, gline, size=17.5)
    vy = gy + h_gold + 0.24
    rect(s, MX, vy, MW, h_cav, WHITE, stroke=TEAL, pt=1.5, radius=True,
         adj=0.12)
    rect(s, MX + 0.16, vy + 0.12, 0.08, h_cav - 0.24, TEAL)
    put(s, MX + 0.44, vy + 0.10, MW - 0.70, h_cav - 0.20, caveat, size=13.0,
        color=DEEP, anchor=MSO_ANCHOR.MIDDLE, ls=1.20, rich=True,
        bold_color=MID)
    notes_of(s, notes)
    return s


def build_s65(p, sp, md):
    """Тест по трём провалам: вопрос золотом сверху, карточка на случай.

    Миниатюры свидетельств сняты (мелким планом они не читались), и строк на
    слайде стало четыре вместо пяти: отдельного итога внизу больше нет.
    Карточки забрали всю освободившуюся высоту, а золото держит сам вопрос.
    """
    meta, lines, caps, notes = md
    s = blank(p)
    set_bg(s, WHITE)
    y0 = max(BODY_TOP, head(s, sp) + 0.22)
    h_q = need_h([lines[0]], 15.5, MW - 0.92, ls=1.14) + 0.34
    rect(s, MX, y0, MW, h_q, GOLD_TINT, stroke=GOLD, pt=2.0, radius=True,
         adj=0.12)
    rect(s, MX + 0.16, y0 + 0.14, 0.10, h_q - 0.28, GOLD)
    put(s, MX + 0.46, y0, MW - 0.90, h_q, lines[0], size=15.5, bold=True,
        color=DEEP, anchor=MSO_ANCHOR.MIDDLE, ls=1.14)
    cy = y0 + h_q + 0.28
    ch = BODY_BOT - cy
    cases = lines[1:]
    n = max(1, len(cases))
    gap = 0.28
    cw = (MW - (n - 1) * gap) / n
    titles, bodies = [], []
    for ln in cases:
        m = re.match(r"\*\*(.+?)\*\*\s*(.*)$", ln)
        if m:
            titles.append(strip_dot(m.group(1)))
            bodies.append([r.strip() for r in m.group(2).split(".")
                           if r.strip()])
        else:
            titles.append("")
            bodies.append([ln])
    hh = 0.80
    fs = card_font(bodies, cw - 0.56, ch - hh - 0.34, lo=11.5, hi=18.0,
                   ls=1.24, gap_ratio=0.34, tag="s65")
    for i in range(n):
        x = MX + i * (cw + gap)
        obox(s, x, cy, cw, ch)
        rect(s, x, cy, cw, hh, MID, radius=True, adj=0.10)
        rect(s, x, cy + hh - 0.10, cw, 0.10, MID)
        put(s, x + 0.16, cy, cw - 0.32, hh, titles[i], size=13.5, bold=True,
            color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
            ls=1.08)
        paras(s, x + 0.28, cy + hh + 0.18, cw - 0.56, ch - hh - 0.34,
              bodies[i], size=fs, ls=1.24, gap_pt=fs * 0.34, color=DEEP,
              bold_color=MID, anchor=MSO_ANCHOR.TOP)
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
    # низ: итог одной фразой во всю ширину (контрфактуальной шестой строки
    # у слайда больше нет — она ушла при сокращении текста)
    last = lines[-1]
    h_bot = max(need_h([last], 13.0, MW - 0.80, ls=1.22) + 0.34, 0.86)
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
    obox(s, MX, ry, MW, rh, fill=SURFACE, stroke=LIGHT, pt=1.8)
    rect(s, MX + 0.18, ry + 0.14, 0.09, rh - 0.28, TEAL)
    fl = fit([last], MW - 0.90, rh - 0.26, lo=13.0, hi=18.0, ls=1.18,
             tag="s66/итог")
    put(s, MX + 0.48, ry, MW - 0.92, rh, last, size=fl, color=DEEP,
        anchor=MSO_ANCHOR.MIDDLE, ls=1.18, rich=True, bold_color=MID)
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
    items = media_paths(sp)
    p_img = prep_image(LEC / items[0]["path"]) if items else Path("/nonexistent")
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
        # Подписи под hero больше нет: владелец снял абзацные подписи, и в
        # файле слайда её нет. Если слайд её вернёт — она встанет сюда.
        if caps:
            rect(s, hx, SLIDE_H - cap_h, hw, cap_h, DEEP)
            put(s, hx + 0.30, SLIDE_H - cap_h, hw - 0.60, cap_h, caps[0],
                size=11.5, italic=True, color=WHITE,
                anchor=MSO_ANCHOR.MIDDLE, ls=1.20)
    tx, tw = MX, hx - MX - 0.50
    # Надзаголовок «ЗАКРЫТИЕ» снят вместе с остальными; шапка и тело подняты
    # на его высоту, заголовок встал на 0,40 — там же, где у первой половины.
    ts = fit([sp["title"]], tw, 0.72, lo=24.0, hi=34.0, ls=1.10, bold=True,
             tag="s70/заголовок")
    put(s, tx, TITLE_Y, tw, 0.76, sp["title"], size=ts, bold=True, color=DEEP,
        ls=1.10)
    rect(s, tx, 1.24, 1.15, 0.055, GOLD)
    body, gline = lines[:4], lines[4]
    by = 1.52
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
    # 0,52 → 0,46: обрезанная панель кривых идёт полосой 2,4 : 1, и в
    # колонке 5,4 дюйма она выходила вдвое ниже текстового блока рядом.
    "s39": ("split", {"text_frac": 0.46}),
    "s40": ("custom", build_s40),
    "s41": ("split", {"text_frac": 0.60}),
    "s42": ("divider", {"nav": 5, "head_size": 30.0}),
    "s43": ("split", {"rev": True, "text_frac": 0.56}),
    "s44": ("custom", build_s44),
    "s45": ("custom", build_s45),
    "s46": ("split", {"text_frac": 0.56}),
    "s47": ("custom", build_s47),
    "s48": ("custom", build_s48),
    "s49": ("custom", build_s49),
    "s50": ("split", {"text_frac": 0.56}),
    "s51": ("custom", build_s51),
    # 0,60 → 0,55: кадр обледеневшей лопасти на 4,2 дюйма читался серым
    # пятном; ширина колонки под него поднята за счёт текстовой.
    "s52": ("split", {"text_frac": 0.55}),
    "s53": ("divider", {"nav": 6, "head_size": 26.0}),
    "s54": ("split", {"text_frac": 0.56}),
    "s55": ("split", {"text_frac": 0.56}),
    "s56": ("split", {"rev": True, "text_frac": 0.56}),
    "s57": ("split", {"text_frac": 0.54}),
    "s58": ("split", {"text_frac": 0.56}),
    "s59": ("split", {"text_frac": 0.58}),
    "s60": ("custom", build_s60),
    "s61": ("divider", {"nav": 7, "head_size": 34.0,
                        "media_box": (8.86, 1.60, 3.94, 3.70)}),
    "s62": ("custom", build_s62),
    "s63": ("custom", build_s63),
    "s64": ("custom", build_s64),
    "s65": ("custom", build_s65),
    "s66": ("custom", build_s66),
    "s67": ("split", {"text_frac": 0.58}),
    "s68": ("custom", build_s68),
    # ── уровень цикла, добавлено 2026-10-06 (план v17) ──
    # Доли колонок подогнаны под пропорции кадров: s71 — 1500x1165 (почти
    # квадрат), s72 — 1920x1220 (широкий), s73 — 1434x1920 (ВЕРТИКАЛЬНЫЙ,
    # поэтому колонка под него узкая, а текста больше). Стороны чередуются,
    # чтобы три слайда подряд не читались одной полосой.
    "s71": ("split", {"rev": True, "text_frac": 0.56}),
    "s72": ("split", {"text_frac": 0.54}),
    "s73": ("split", {"rev": True, "text_frac": 0.62}),
    "s69": ("full", {}),
    "s70": ("custom", build_s70),
}


def build_one(p, sid, spec=None):
    """Собрать ОДИН слайд второй половины в уже существующую презентацию.

    Вынесено из main() 2026-10-07, чтобы сводный сборщик мог чередовать слайды
    двух половин. До этого он прогонял первую половину целиком, затем вторую, и
    порядок показа упирался в границу файлов: фаза ④ разрезана между ними
    (s33-s35 в первой, s36-s41 во второй), поэтому камера сгорания не могла
    встать вторым слайдом фазы, как того требует рассказ.
    """
    if spec is None:
        spec = load_deck()
    sp = spec[sid]
    md = load_slide_md(sid)
    _md_title = (md[0] or {}).get("title")
    if _md_title and _md_title != sp.get("title"):
        sp = {**sp, "title": _md_title}
    kind, arg = PLAN[sid]
    if kind == "custom":
        arg(p, sp, md)
    elif kind == "divider":
        a = dict(arg)
        lay_divider(p, sp, md, a.pop("nav"), **a)
    elif kind == "split":
        lay_split(p, sp, md, **arg)
    elif kind == "topstrip":
        lay_topstrip(p, sp, md, **arg)
    elif kind == "full":
        lay_full(p, sp, md, **arg)
    else:
        raise ValueError(kind)


def main():
    spec = load_deck()
    p = new_pres()
    built = []
    for sid in IDS:
        sp = spec[sid]
        md = load_slide_md(sid)
        # Заголовок — из файла слайда, а не из каркаса: слайды правит стилист,
        # каркас отстаёт. Первая половина так делала с самого начала (md.title),
        # вторая брала sp["title"] — из-за этого девять правленых заголовков
        # не доезжали до экрана. Исправлено 2026-10-06.
        _md_title = (md[0] or {}).get("title")
        if _md_title and _md_title != sp.get("title"):
            sp = {**sp, "title": _md_title}
        kind, arg = PLAN[sid]
        if kind == "custom":
            arg(p, sp, md)
        elif kind == "divider":
            a = dict(arg)
            lay_divider(p, sp, md, a.pop("nav"), **a)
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
