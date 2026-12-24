"""Сборка Л16 на deckkit. Графики остаются редактируемыми объектами PPTX."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools" / "presentation-build"))

from deckkit import markup, media, metrics, prims, slidefile
from deckkit.theme import DEEP, GOLD, MID, SLIDE_W, SLIDE_H, SURFACE, WHITE
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches

LECTURE = ROOT / "library" / "lectures" / "lec-16"
MARGIN = .55
WIDTH = SLIDE_W - 2 * MARGIN
COLORS = tuple(map(RGBColor.from_string, ("19776E", "B65042", "8A929D", "DCE2E9")))
OUTCOMES = ("Успех", "Провал", "Частично", "Неясно")
SCALE = (30, 23, 19, 15)


def text(frame, x, y, w, h, value, size=19, *, color=DEEP, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    if not value:
        return
    selected = next((pt for pt in SCALE if pt <= size and
                     metrics.est_h(value, pt, w, 1.04, bold) <= h), 15)
    return prims.text_box(frame, x, y, w, h, value, size=selected, bold=bold,
                          color=color, align=align, anchor=anchor, ls=1.04)


def background(deck, color=WHITE):
    frame = prims.blank(deck)
    prims.rect(frame, 0, 0, SLIDE_W, SLIDE_H, color)
    return frame


def heading(frame, slide):
    text(frame, MARGIN, .39, WIDTH, 1.05, slide.title, 30, bold=True)
    prims.rect(frame, MARGIN, 1.49, .72, .045, GOLD)


def footer(frame, slide, *, color=MID):
    source = str(slide.meta.get("source", ""))
    link = re.search(r"https?://[^\s]+", source)
    label = source[:link.start()].strip(" ·;") if link else source
    if not label and link:
        label = "Источник"
    if label:
        box = text(frame, MARGIN, 7.02, WIDTH - .60, .35, label, 15, color=color)
        if link:
            box.click_action.hyperlink.address = link.group()
    text(frame, 12.22, 7.02, .55, .35, slide.sid[1:], 15, color=color,
         align=PP_ALIGN.RIGHT)


def body_text(slide):
    return "\n".join(value for kind, value in slidefile.body_blocks(slide) if kind != "head")


def picture(frame, path, cx, cy, max_w, max_h, *, fill=False):
    ratio = media.img_ar(path, path.name)
    if fill:
        shape = frame.shapes.add_picture(str(path), Inches(cx - max_w / 2),
                                         Inches(cy - max_h / 2), Inches(max_w), Inches(max_h))
        wanted = max_w / max_h
        if ratio > wanted:
            shape.crop_left = shape.crop_right = (1 - wanted / ratio) / 2
        else:
            shape.crop_top = shape.crop_bottom = (1 - ratio / wanted) / 2
    else:
        w = min(max_w, max_h * ratio)
        h = w / ratio
        frame.shapes.add_picture(str(path), Inches(cx - w / 2), Inches(cy - h / 2),
                                 Inches(w), Inches(h))


def distribution(deck, slide):
    frame = background(deck)
    heading(frame, slide)
    rows = slide.meta["distribution"]
    text(frame, MARGIN, 1.72, WIDTH, .40,
         "Полосы: все исходы группы. Справа: успехи среди успехов и провалов.", 19)
    bar_x, bar_w = 3.65, 6.05
    for fraction in (0, .5, 1):
        x = bar_x + bar_w * fraction
        text(frame, x - .34, 2.28, .68, .34, f"{fraction:.0%}", 15, align=PP_ALIGN.CENTER)
        prims.line(frame, x, 2.65, x, 6.00, COLORS[3], 0.7)
    for i, row in enumerate(rows):
        label, counts = row["label"], row["counts"]
        total = sum(counts)
        y = 2.70 + i * min(.75, 3.20 / len(rows))
        text(frame, MARGIN, y, 2.96, .44, label, 19, bold=True)
        x = bar_x
        for color, count in zip(COLORS, counts):
            w = bar_w * count / total
            if count:
                prims.rect(frame, x, y + .02, w, .36, color)
            x += w
        n = sum(counts[:2])
        result = f"{counts[0]/n:.0%}   {counts[0]}/{n}" if n else "—"
        text(frame, 10.25, y, 2.52, .43, result, 19)
    for i, (color, name) in enumerate(zip(COLORS, OUTCOMES)):
        x = MARGIN + i * 2.60
        prims.rect(frame, x, 6.38, .20, .20, color)
        text(frame, x + .30, 6.30, 2.22, .39, name, 15)
    footer(frame, slide)
    return frame


def axes_map(deck, slide):
    frame = background(deck)
    heading(frame, slide)
    for i, row in enumerate(slide.meta["axes_map"]):
        y = 1.72 + i * 1.25
        prims.rect(frame, MARGIN, y, .49, .49, DEEP)
        text(frame, MARGIN, y + .06, .49, .36, str(i + 1), 19, color=WHITE,
             bold=True, align=PP_ALIGN.CENTER)
        text(frame, 1.20, y, 4.82, .72, row["question"], 23, bold=True)
        text(frame, 6.18, y, 6.55, .45, row["measure"], 19, bold=True)
        text(frame, 6.18, y + .48, 6.55, .53, row["why"], 15, color=MID)
        prims.line(frame, 1.20, y + 1.06, 12.77, y + 1.06, COLORS[3], 0.6)
    footer(frame, slide)
    return frame


def timeline(deck, slide):
    frame = background(deck)
    heading(frame, slide)
    spec = slide.meta["timeline"]
    years, series = spec["periods"], spec["series"]
    text(frame, MARGIN, 1.71, WIDTH, .39,
         "Успехи среди успехов и провалов · разные кейсы по годам · * неполный год", 19)
    gap = .25
    panel = (WIDTH - gap * (len(series) - 1)) / len(series)
    top, bottom = 3.10, 5.94
    for i, group in enumerate(series):
        x0 = MARGIN + i * (panel + gap)
        x1 = x0 + panel
        ink = (COLORS[0], RGBColor.from_string("395E9D"), COLORS[1])[i]
        text(frame, x0, 2.25, panel, .40, group["name"], 19, color=ink, bold=True,
             align=PP_ALIGN.CENTER)
        left, right = x0 + .72, x1 - .16
        xs = [left + .30 + j * (right - left - .60) / (len(years) - 1)
              for j in range(len(years))]
        for t in (0, 50, 100):
            y = bottom - t / 100 * (bottom - top)
            prims.line(frame, left, y, right, y, COLORS[3], .8)
            text(frame, x0, y - .12, .68, .34, f"{t}%", 15, color=MID, align=PP_ALIGN.RIGHT)
        points = [(x, bottom - (bottom - top) * s / n, s, n)
                  for x, (s, n) in zip(xs, group["counts"])]
        for a, b in zip(points, points[1:]):
            prims.line(frame, a[0], a[1], b[0], b[1], ink, 2.3)
        for year, (x, y, s, n) in zip(years, points):
            dot = frame.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x - .061),
                                         Inches(y - .061), Inches(.122), Inches(.122))
            dot.fill.solid()
            dot.fill.fore_color.rgb = WHITE if str(year).endswith("*") else ink
            dot.line.color.rgb = ink
            text(frame, x - .44, y - .38, .88, .33, f"{s/n:.0%}", 15,
                 color=ink, bold=True, align=PP_ALIGN.CENTER)
            text(frame, x - .46, 6.02, .92, .33, str(year), 15, align=PP_ALIGN.CENTER)
            text(frame, x - .46, 6.37, .92, .35, f"{s}/{n}", 15, color=MID, align=PP_ALIGN.CENTER)
    footer(frame, slide)
    return frame


def columns(frame, items, x0, y, w, *, step=False, arrows=False):
    gap = .27
    cw = (w - gap * (len(items) - 1)) / len(items)
    for i, item in enumerate(items):
        x = x0 + i * (cw + gap)
        if step:
            prims.rect(frame, x, y, cw, 1.12, SURFACE)
            text(frame, x + .12, y + .05, cw - .24, 1.02, item, 23, bold=True,
                 anchor=MSO_ANCHOR.MIDDLE)
            if arrows and i + 1 < len(items):
                prims.arrow(frame, x + cw + .025, y + .48, .22, .13, MID)
        else:
            prims.rect(frame, x, y, .52, .045, GOLD)
            text(frame, x, y + .14, cw, .54, item["label"], 15, color=MID)
            text(frame, x, y + .72, cw, 1.20, item["value"], 30, bold=True)


CASE_AXES = {
    "task": ("Сложность задачи", ("Узкая", "Составная", "Сложная")),
    "environment": ("Среда", ("Задана", "Изменчива", "Открыта")),
    "human": ("Участие человека", ("Задаёт цель", "Решает", "Проверяет")),
    "feedback": ("Срок обратной связи", ("Сразу", "Дни", "Месяцы", "Сезон и дольше")),
    "evidence": ("Связь показателя с целью", ("Косвенная", "Прямая")),
    "impact": ("Последствия ошибки", ("Локальные", "Серьёзные", "Тяжёлые")),
    "reversibility": ("Обратимость действия", ("Можно отменить", "Трудно отменить", "Не отменить")),
}


def case_scale(frame, row, x, width):
    """Равные интервалы разделяют качественные категории, а не задают баллы."""
    axis, ticks = CASE_AXES[row["axis"]]
    title = f'{row["case"]} · {axis}' if row.get("case") else axis
    text(frame, x + .13, 5.66, width - .26, .29, title, 15, color=MID, bold=True)
    label_w = (width - .20) / len(ticks)
    centers = [x + .10 + (i + .5) * label_w for i in range(len(ticks))]
    y = 6.19
    prims.line(frame, centers[0], y, centers[-1], y, COLORS[2], 1.3)
    marks = {entry["at"]: entry.get("name", "") for entry in row["marks"]}
    for i, label in enumerate(ticks):
        cx = centers[i]
        active = i in marks
        radius = .080 if active else .038
        dot = frame.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - radius),
                                     Inches(y - radius), Inches(2 * radius), Inches(2 * radius))
        dot.fill.solid()
        dot.fill.fore_color.rgb = GOLD if active else COLORS[2]
        dot.line.color.rgb = DEEP if active else COLORS[2]
        if marks.get(i):
            text(frame, cx - label_w / 2, 5.91, label_w, .28, marks[i], 15,
                 bold=True, align=PP_ALIGN.CENTER)
        text(frame, cx - label_w / 2, 6.32, label_w, .43, label, 15,
             color=DEEP if active else MID, bold=active, align=PP_ALIGN.CENTER)


def case_panel(frame, axes, effect):
    gap = .22
    count = len(axes) + bool(effect)
    width = (WIDTH - gap * (count - 1)) / count
    for i, row in enumerate(axes):
        x = MARGIN + i * (width + gap)
        prims.rect(frame, x, 5.57, width, 1.24, SURFACE)
        case_scale(frame, row, x, width)
    if effect:
        x = MARGIN + len(axes) * (width + gap)
        prims.rect(frame, x, 5.57, width, 1.24, SURFACE)
        text(frame, x + .13, 5.66, width - .26, .29, "Как это влияет", 15,
             color=MID, bold=True)
        text(frame, x + .13, 5.99, width - .26, .73, effect, 15)


def evidence(deck, slide):
    frame = background(deck)
    heading(frame, slide)
    photo = media.media_path(slide.meta, LECTURE, slide.sid)
    second = slide.meta.get("media_2")
    axes = slide.meta.get("case_axes", [])
    w = 5.55 if photo else WIDTH
    strip = slide.meta.get("strip_media", [])
    blocks = slide.meta.get("blocks", [])
    scheme = slide.meta.get("scheme", {})
    steps = scheme.get("rows", [{}])[0].get("steps", [])
    body = body_text(slide)
    if axes:
        # Подводка знакомит с задачей, затем зритель читает схему и шкалы.
        if body:
            text(frame, MARGIN, 1.77, w, 1.45 if photo else .99, body, 19, color=DEEP)
        if photo and second:
            picture(frame, photo, 9.56, 2.72, 5.75, 1.75)
            picture(frame, LECTURE / second, 9.56, 4.54, 5.75, 1.75)
        elif photo:
            picture(frame, photo, 9.56, 3.48, 5.75, 3.35)
            text(frame, 6.68, 5.21, 5.75, .32, slide.meta.get("image_label", ""),
                 15, color=MID, align=PP_ALIGN.CENTER)
        if blocks:
            columns(frame, blocks, MARGIN, 2.07 if strip else 3.25 if photo else 3.04, w)
        if strip:
            for i, filename in enumerate(strip):
                picture(frame, LECTURE / filename, MARGIN + WIDTH * (i + .5) / len(strip),
                        4.57, WIDTH / len(strip) - .42, 1.46)
        if steps and photo:
            for i, step in enumerate(steps):
                y = 3.20 + i * .73
                prims.rect(frame, MARGIN, y, w, .62, SURFACE)
                text(frame, MARGIN + .12, y + .02, w - .24, .58, step, 19, bold=True,
                     anchor=MSO_ANCHOR.MIDDLE)
        elif steps:
            columns(frame, steps, MARGIN, 3.34, w, step=True, arrows=scheme.get("arrows", True))
        case_panel(frame, axes, slide.meta.get("case_effect"))
    else:
        if blocks:
            columns(frame, blocks, MARGIN, 2.04, w)
        if steps:
            columns(frame, steps, MARGIN, 2.58, w, step=True, arrows=scheme.get("arrows", True))
        if body:
            y = 4.64 if blocks or steps else 2.1
            text(frame, MARGIN, y, w, 6.85 - y, body, 19, color=MID)
    footer(frame, slide)
    return frame


def divider(deck, slide):
    frame = background(deck, DEEP)
    photo = media.media_path(slide.meta, LECTURE, slide.sid)
    if photo:
        picture(frame, photo, 9.82, 3.74, 6.52, 5.55)
    prims.rect(frame, MARGIN, .92, .72, .045, GOLD)
    text(frame, MARGIN, 1.17, 5.55, 1.55, slide.title, 30, color=WHITE, bold=True)
    body = body_text(slide).replace("**", "")
    text(frame, MARGIN, 3.05, 5.48, 3.20, body, 19, color=WHITE)
    footer(frame, slide, color=WHITE)
    return frame


def hero(deck, slide):
    frame = background(deck, DEEP)
    photo = media.media_path(slide.meta, LECTURE, slide.sid)
    if photo:
        picture(frame, photo, 9.78, 3.74, 7.12, 6.14, fill=True)
    prims.rect(frame, MARGIN, .83, .72, .045, GOLD)
    text(frame, MARGIN, 1.12, 5.25, 2.45, slide.title, 30, color=WHITE, bold=True)
    text(frame, MARGIN, 3.87, 5.25, 2.85, body_text(slide), 19, color=WHITE)
    footer(frame, slide, color=WHITE)
    return frame


def build():
    deck = prims.new_deck()
    for path in slidefile.slide_files(LECTURE / "slides"):
        slide = slidefile.read_slide(path)
        if "axes_map" in slide.meta:
            frame = axes_map(deck, slide)
        elif "timeline" in slide.meta:
            frame = timeline(deck, slide)
        elif "distribution" in slide.meta:
            frame = distribution(deck, slide)
        elif slide.meta["type"] == "cover":
            frame = hero(deck, slide)
        elif slide.meta["type"] == "divider":
            frame = divider(deck, slide)
        else:
            frame = evidence(deck, slide)
        markup.notes_with_links(frame, slide.notes)
    deck.save(str(LECTURE / "rendered" / "lec-16.pptx"))
    print(f"Собрано кадров: {len(deck.slides)}")


if __name__ == "__main__":
    build()
