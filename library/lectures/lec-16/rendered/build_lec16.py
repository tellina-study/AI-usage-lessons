"""Сборка Л16 на deckkit. Распределения рисуются векторными полосами."""
from dataclasses import replace
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools" / "presentation-build"))
from pptx.dml.color import RGBColor
from deckkit import markup, media, metrics, prims, refdeck, slidefile
from deckkit.theme import DEEP, GOLD, MID, SLIDE_W, SLIDE_H, SURFACE, WHITE
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches

LECTURE = ROOT / "library" / "lectures" / "lec-16"
GEOMETRY = replace(refdeck.G, hero_w=8.6, divider_img_w=6.0)
COLORS = tuple(RGBColor.from_string(c) for c in ("19776E", "B65042", "8A929D", "DCE2E9"))
OUTCOMES = ("Успех", "Провал", "Частично", "Неясно")


def distribution(deck, slide, g):
    shape = prims.blank(deck)
    prims.rect(shape, 0, 0, SLIDE_W, SLIDE_H, WHITE)
    refdeck.heading(shape, slide, g)
    refdeck.gold_tick(shape, slide.sid, g.mx, slide.tick_y, g)
    rows = slide.meta["distribution"]
    slot = min(0.94, 4.12 / len(rows))
    bar_x, bar_w = 3.78, 6.40
    for fraction in (0, .5, 1):
        x = bar_x + bar_w * fraction
        prims.text_box(shape, x - .34, 1.64, .68, .33, f"{fraction:.0%}",
                       size=12, align=PP_ALIGN.CENTER)
        prims.line(shape, x, 1.98, x, 2.0 + slot * (len(rows) - 1) + .36, COLORS[3], 0.6)
    prims.text_box(shape, 10.70, 1.64, 2.05, .33, "Успехи из всех¹", size=12)
    for i, row in enumerate(rows):
        label, counts = row["label"], row["counts"]
        total = sum(counts)
        y = 2.02 + i * slot
        prims.text_box(shape, g.mx, y, 3.12, .43, label, size=16, bold=True)
        x = bar_x
        for color, count in zip(COLORS, counts):
            width = bar_w * count / total
            if count:
                prims.rect(shape, x, y + .02, width, .31, color)
            x += width
        rate = f"{100 * counts[0] / total:.0f}%"
        prims.text_box(shape, 10.70, y, 2.05, .43, f"{rate}   ({counts[0]}/{total})", size=16)
    for i, (color, name) in enumerate(zip(COLORS, OUTCOMES)):
        x = g.mx + i * 2.35
        prims.rect(shape, x, 6.23, .18, .18, color)
        prims.text_box(shape, x + .27, 6.16, 2.03, .37, name, size=13)
    prims.text_box(shape, g.mx, 6.57, g.full_w, .35, "¹ Знаменатель — все записи в показанной группе.", size=12, color=DEEP)
    refdeck.footer(shape, slide, g)
    return shape



def large_text(frame, x, y, w, h, text, high, *, color=DEEP):
    size = metrics.fit_size(text, w, h, hi=high, lo=16, floor=14,
                            bold=True, ls=1.10)
    prims.text_box(frame, x, y, w, h, text, size=size, bold=True,
                   ls=1.10, color=color)


def picture(frame, path, cx, cy, max_w, max_h):
    ratio = media.img_ar(path, path.name)
    w = min(max_w, max_h * ratio)
    h = w / ratio
    frame.shapes.add_picture(str(path), Inches(cx - w / 2), Inches(cy - h / 2),
                             Inches(w), Inches(h))


def evidence(deck, slide, g):
    frame = prims.blank(deck)
    prims.rect(frame, 0, 0, SLIDE_W, SLIDE_H, WHITE)
    refdeck.heading(frame, slide, g)
    refdeck.gold_tick(frame, slide.sid, g.mx, slide.tick_y, g)
    photo = media.media_path(slide.meta, LECTURE, slide.sid)
    w = 5.85 if photo else g.full_w
    if photo:
        second = slide.meta.get("media_2")
        if second:
            picture(frame, photo, 9.7, 2.85, 5.85, 2.35)
            picture(frame, LECTURE / second, 9.7, 5.25, 5.85, 2.35)
        else:
            picture(frame, photo, 9.7, 4.05, 5.85, 4.65)
    strip = slide.meta.get("strip_media", [])
    for n, filename in enumerate(strip):
        picture(frame, LECTURE / filename, g.mx + w * (n + .5) / len(strip),
                4.50, w / len(strip) - .45, 1.52)
    blocks = slide.meta.get("blocks", [])
    steps = slide.meta.get("scheme", {}).get("rows", [{}])[0].get("steps", [])
    body = [text for kind, text in slidefile.body_blocks(slide) if kind != "head"]
    if blocks:
        cols = min(len(blocks), 2) if photo else len(blocks)
        cw = w / cols
        for n, block in enumerate(blocks):
            x = g.mx + n % cols * cw
            y = 2.0 + n // cols * 1.66
            prims.line(frame, x, y, x + .56, y, GOLD, 3)
            prims.text_box(frame, x, y + .16, cw - .16, .60, block["label"], size=15, color=MID)
            large_text(frame, x, y + .76, cw - .25, 1.33, block["value"], 26 if photo or strip else 36 if cols <= 2 else 29)
    if steps:
        rows = bool(photo)
        cw = w if rows else w / len(steps)
        y0 = 5.49 if strip else 4.45 if blocks else 2.48
        for n, step in enumerate(steps):
            x = g.mx if rows else g.mx + n * cw
            y = 1.94 + n * .92 if rows else y0
            prims.rect(frame, x, y, cw - (.22 if rows else .33), .80, SURFACE)
            large_text(frame, x + .14, y + .10, cw - .58, .62, step, 22)
            if n + 1 < len(steps) and not rows:
                prims.arrow(frame, x + cw - .29, y + .32, .24, .12, MID)
    if body:
        y = 5.73 if photo or (blocks and steps) else 5.04 if blocks else 4.22
        prims.text_box(frame, g.mx, y, w, 1.0, "\n".join(body), size=18, color=MID)
    refdeck.footer(frame, slide, g)
    return frame


def hero(deck, slide, g):
    frame = prims.blank(deck)
    prims.rect(frame, 0, 0, SLIDE_W, SLIDE_H, DEEP)
    photo = media.media_path(slide.meta, LECTURE, slide.sid)
    if photo:
        ar = media.img_ar(photo, slide.sid)
        w = 7.38
        h = w / ar
        frame.shapes.add_picture(str(photo), Inches(5.95), Inches((SLIDE_H - h) / 2),
                                 Inches(w), Inches(h))
    refdeck.gold_tick(frame, slide.sid, g.mx, .83, g)
    large_text(frame, g.mx, 1.12, 4.86, 2.68, slide.title, 37, color=WHITE)
    body = "\n".join(text for kind, text in slidefile.body_blocks(slide) if kind != "head")
    prims.text_box(frame, g.mx, 4.1, 4.95, 2.4, body, size=20, color=WHITE)
    prims.text_box(frame, g.mx, 7.0, 5.1, .32, slide.meta.get("media_caption", ""), size=11, color=WHITE)
    return frame


def axes_map(deck, slide, g):
    frame = prims.blank(deck)
    prims.rect(frame, 0, 0, SLIDE_W, SLIDE_H, WHITE)
    refdeck.heading(frame, slide, g)
    refdeck.gold_tick(frame, slide.sid, g.mx, slide.tick_y, g)
    for index, row in enumerate(slide.meta["axes_map"]):
        y = 1.53 + index * 1.24
        prims.rect(frame, g.mx, y, .49, .49, DEEP)
        prims.text_box(frame, g.mx, y + .04, .49, .40, str(index + 1),
                       size=17, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        large_text(frame, 1.22, y, 4.77, .77, row["question"], 22)
        prims.text_box(frame, 6.28, y, 6.34, .43, row["measure"], size=16, bold=True)
        prims.text_box(frame, 6.28, y + .44, 6.34, .64, row["why"], size=15, color=MID)
        prims.line(frame, 1.22, y + 1.08, 12.77, y + 1.08, COLORS[3], 0.6)
    refdeck.footer(frame, slide, g)
    return frame


def timeline(deck, slide, g):
    frame = prims.blank(deck)
    prims.rect(frame, 0, 0, SLIDE_W, SLIDE_H, WHITE)
    refdeck.heading(frame, slide, g)
    refdeck.gold_tick(frame, slide.sid, g.mx, slide.tick_y, g)
    spec = slide.meta["timeline"]
    years = spec["periods"]
    series = spec["series"]
    palette = (COLORS[0], RGBColor.from_string("395E9D"), COLORS[1])
    left, right, top, bottom = 1.32, 12.05, 2.03, 5.85
    xs = [left + .46 + i * (right - left - .92) / (len(years) - 1)
          for i in range(len(years))]
    for tick in (0, 25, 50, 75, 100):
        y = bottom - tick / 100 * (bottom - top)
        prims.line(frame, left, y, right, y, COLORS[3], 0.7)
        prims.text_box(frame, .53, y - .12, .65, .30, f"{tick}%", size=12, color=MID,
                       align=PP_ALIGN.RIGHT)
    for x, year in zip(xs, years):
        prims.text_box(frame, x - .67, 5.98, 1.34, .38, str(year),
                       size=13, align=PP_ALIGN.CENTER)
    for idx, group in enumerate(series):
        color = palette[idx]
        points = [(x, bottom - (bottom - top) * s / n, s, n)
                  for x, (s, n) in zip(xs, group["counts"])]
        for a, b in zip(points, points[1:]):
            prims.line(frame, a[0], a[1], b[0], b[1], color, 2.3)
        for j, (x, y, s, n) in enumerate(points):
            dot = frame.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x - .061),
                                         Inches(y - .061), Inches(.122), Inches(.122))
            dot.fill.solid()
            dot.fill.fore_color.rgb = WHITE if str(years[j]).endswith("*") else color
            dot.line.color.rgb = color
            if len(series) == 1:
                prims.text_box(frame, x - .49, y - .53, .98, .30, f"{s/n:.0%}", size=14,
                               color=color, bold=True, align=PP_ALIGN.CENTER)
                prims.text_box(frame, x - .49, y + .10, .98, .32, f"{s}/{n}", size=12,
                               color=color, align=PP_ALIGN.CENTER)
        loc = 1.22 + idx * 3.75
        prims.line(frame, loc, 6.55, loc + .36, 6.55, color, 2.8)
        prims.text_box(frame, loc + .47, 6.40, 3.23, .36, group["name"], size=14, color=color)
    refdeck.footer(frame, slide, g)
    return frame


def build():
    deck = prims.new_deck()
    for path in slidefile.slide_files(LECTURE / "slides"):
        slide = slidefile.read_slide(path)
        if "axes_map" in slide.meta:
            frame = axes_map(deck, slide, GEOMETRY)
        elif "timeline" in slide.meta:
            frame = timeline(deck, slide, GEOMETRY)
        elif "distribution" in slide.meta:
            frame = distribution(deck, slide, GEOMETRY)
        elif slide.meta["type"] == "cover":
            frame = hero(deck, slide, GEOMETRY)
        elif slide.meta["type"] == "divider":
            frame = refdeck.divider(deck, slide, LECTURE, GEOMETRY)
        else:
            frame = evidence(deck, slide, GEOMETRY)
        markup.notes_with_links(frame, slide.notes)
    deck.save(str(LECTURE / "rendered" / "lec-16.pptx"))
    print(f"Собрано кадров: {len(deck.slides)}")


if __name__ == "__main__":
    build()
