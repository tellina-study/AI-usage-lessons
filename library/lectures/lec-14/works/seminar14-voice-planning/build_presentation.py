#!/usr/bin/env python3
"""Build the local seminar 14 PowerPoint from seminar14.deck.yaml."""
from pathlib import Path
import yaml
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
DATA = yaml.safe_load((ROOT / "seminar14.deck.yaml").read_text(encoding="utf-8"))
OUT = ROOT / "seminar14.pptx"

NAVY = RGBColor(20, 38, 58)
INK = RGBColor(30, 45, 59)
MUTED = RGBColor(89, 107, 124)
OCEAN = RGBColor(19, 130, 142)
PALE = RGBColor(236, 245, 246)
GOLD = RGBColor(218, 164, 71)
WHITE = RGBColor(255, 255, 255)
LIGHT = RGBColor(248, 250, 252)
RED = RGBColor(181, 78, 70)
GREEN = RGBColor(61, 130, 100)
W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
blank = prs.slide_layouts[6]


def rect(slide, x, y, w, h, color, radius=False, line=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                                   Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb = color
    shape.line.fill.background() if line is None else None
    if line is not None:
        shape.line.color.rgb = line
    if radius:
        try: shape.adjustments[0] = 0.08
        except Exception: pass
    return shape


def textbox(slide, x, y, w, h, text, size=20, color=INK, bold=False, align=None,
            font="Aptos", margin=0.05, valign=MSO_ANCHOR.MIDDLE):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear(); tf.word_wrap = True
    tf.margin_left = Inches(margin); tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin); tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    if align is not None: p.alignment = align
    run = p.add_run(); run.text = str(text)
    run.font.name = font; run.font.size = Pt(size); run.font.bold = bold; run.font.color.rgb = color
    return box


def add_title(slide, title, time, index, total):
    rect(slide, 0, 0, W, 0.12, OCEAN)
    textbox(slide, 0.72, 0.38, 11.92, 0.9, title, 30, NAVY, True, valign=MSO_ANCHOR.TOP)
    rect(slide, 0.72, 1.38, 0.72, 0.055, GOLD)
    textbox(slide, 0.72, 7.08, 10.1, 0.22, "СЕМИНАР 14  ·  СИНТЕЗ РЕЧИ И ОБУЧЕНИЕ", 9, MUTED, True)
    textbox(slide, 10.15, 7.04, 1.95, 0.27, time, 11, OCEAN, True, PP_ALIGN.RIGHT)
    textbox(slide, 12.18, 7.04, 0.85, 0.27, f"{index:02}/{total:02}", 9, MUTED, False, PP_ALIGN.RIGHT)


def add_notes(slide, data):
    notes = data.get("notes", "")
    media = data.get("media", "")
    slide.notes_slide.notes_text_frame.text = (notes + ("\n\nМедиа: " + media if media else "")).strip()


def draw_points(slide, points, x=0.9, y=1.75, w=11.5, card_h=0.72, gap=0.20, size=22):
    for i, point in enumerate(points):
        yy = y + i * (card_h + gap)
        rect(slide, x, yy, 0.12, card_h, OCEAN if i % 2 == 0 else GOLD)
        rect(slide, x + 0.12, yy, w - 0.12, card_h, PALE, radius=True)
        textbox(slide, x + 0.34, yy + 0.04, w - 0.60, card_h - 0.08, point, size, INK,
                valign=MSO_ANCHOR.MIDDLE)


def card_columns(slide, columns, points, y=2.0, highlight=None):
    n = len(columns); gap = 0.22; x0 = 0.72; total = 11.9
    cw = (total - gap * (n - 1)) / n
    for i, label in enumerate(columns):
        x = x0 + i * (cw + gap)
        selected = label == highlight
        rect(slide, x, y, cw, 0.82 if selected else 0.72,
             OCEAN if selected else NAVY, radius=True, line=GOLD if selected else None)
        textbox(slide, x + 0.08, y + 0.07, cw - 0.16, 0.54, label, 20 if selected else 19,
                WHITE, True, PP_ALIGN.CENTER)
    draw_points(slide, points, x=0.9, y=y + 1.18, w=11.5, card_h=0.78, gap=0.17, size=20)


def draw_flow(slide, points):
    n = len(points); x0 = 0.76; gap = 0.17; total = 11.8; cw = (total-gap*(n-1))/n
    for i, text in enumerate(points):
        x = x0 + i*(cw+gap)
        rect(slide, x, 2.15, cw, 2.35, PALE, radius=True)
        rect(slide, x, 2.15, cw, 0.62, OCEAN if i % 2 == 0 else NAVY, radius=True)
        textbox(slide, x+0.12, 2.20, cw-0.24, 0.52, f"ШАГ {i+1}", 13, WHITE, True, PP_ALIGN.CENTER)
        textbox(slide, x+0.18, 2.95, cw-0.36, 1.25, text, 17, INK, True, PP_ALIGN.CENTER)
        if i < n-1:
            textbox(slide, x+cw-0.02, 3.05, gap+0.06, 0.5, "→", 23, GOLD, True, PP_ALIGN.CENTER)


def draw_table(slide, columns, rows, width=11.9, row_height=0.9, row_gap=0.14):
    x, y, w = 0.72, 1.85, width
    weights = DATA.get("_current_table_widths")
    n = len(columns)
    widths = [w * v for v in weights] if weights and len(weights) == n else [w/n] * n
    edges = [x]
    for cw0 in widths: edges.append(edges[-1] + cw0)
    for i, label in enumerate(columns):
        cw = widths[i]
        rect(slide, edges[i], y, cw-0.04, 0.62, NAVY, radius=True)
        textbox(slide, edges[i]+0.08, y+0.04, cw-0.20, 0.5, label, 15, WHITE, True, PP_ALIGN.CENTER)
    rh = row_height
    for ri, row in enumerate(rows):
        yy = y+0.76+ri*(rh+row_gap)
        for ci, value in enumerate(row):
            cw = widths[ci]
            rect(slide, edges[ci], yy, cw-0.05, rh, PALE if ri%2==0 else LIGHT, radius=True)
            cell_size = DATA.get("_current_table_font_size") or (15 if ci else 16)
            textbox(slide, edges[ci]+0.12, yy+0.05, cw-0.28, rh-0.1, value, cell_size, INK, ci==0,
                    PP_ALIGN.CENTER if ci else None)
    footer = DATA.get("_current_table_footer")
    if footer:
        textbox(slide, 0.85, y+0.82+len(rows)*(rh+row_gap), 11.6, 0.78, footer, 11, MUTED,
                False, valign=MSO_ANCHOR.TOP)


def draw_bars(slide, bars, chart_title, caveat=None):
    textbox(slide, 0.9, 1.58, 11.4, 0.45, chart_title, 16, MUTED, True)
    val = lambda value: float(str(value).replace(",", "."))
    maxv = max(val(v) for _,v in bars) or 1
    y0 = 2.15; row_h = min(0.72, 3.9/len(bars))
    for i,(label,value) in enumerate(bars):
        yy = y0+i*row_h
        textbox(slide, 0.9, yy, 2.35, 0.42, label, 15, INK, True)
        rect(slide, 3.28, yy+0.08, 7.75, 0.27, PALE, radius=True)
        rect(slide, 3.28, yy+0.08, 7.75*val(value)/maxv, 0.27, OCEAN if i else GOLD, radius=True)
        textbox(slide, 11.15, yy-0.02, 1.15, 0.42, str(value), 16, NAVY, True, PP_ALIGN.RIGHT)
    if caveat:
        rect(slide, 0.9, 6.0, 11.45, 0.7, RGBColor(255,247,231), radius=True)
        textbox(slide, 1.08, 6.08, 11.08, 0.52, caveat, 11, MUTED, False)


def draw_kpis(slide, data):
    metrics = data.get("metrics", [])
    n=len(metrics); x0=0.75; gap=0.18; total=11.85; cw=(total-gap*(n-1))/n
    for i,m in enumerate(metrics):
        label, base, adapted, direction = m
        x=x0+i*(cw+gap)
        rect(slide,x,2.1,cw,2.7,PALE,radius=True)
        textbox(slide,x+0.14,2.30,cw-0.28,0.42,label,17,NAVY,True,PP_ALIGN.CENTER)
        textbox(slide,x+0.15,2.96,cw-0.3,0.37,"БАЗА",11,MUTED,True,PP_ALIGN.CENTER)
        textbox(slide,x+0.15,3.32,cw-0.3,0.48,base,24,OCEAN,True,PP_ALIGN.CENTER)
        textbox(slide,x+0.15,3.85,cw-0.3,0.32,"ШАГ 90",11,MUTED,True,PP_ALIGN.CENTER)
        textbox(slide,x+0.15,4.18,cw-0.3,0.48,adapted,24,RED,True,PP_ALIGN.CENTER)
        textbox(slide,x+0.1,4.55,cw-0.2,0.2,direction,10,MUTED,False,PP_ALIGN.CENTER)
    caveat=data.get("caveat","")
    rect(slide,0.82,5.25,11.55,0.85,RGBColor(255,247,231),radius=True)
    textbox(slide,1.02,5.34,11.14,0.65,caveat,13,MUTED)


def draw_statcards(slide, stats):
    n=len(stats); x0=0.72; gap=0.18; total=11.9; cw=(total-gap*(n-1))/n
    for i,(label,value,detail) in enumerate(stats):
        x=x0+i*(cw+gap)
        rect(slide,x,2.1,cw,2.75,PALE,radius=True)
        textbox(slide,x+0.14,2.30,cw-0.28,0.58,label,15,NAVY,True,PP_ALIGN.CENTER)
        textbox(slide,x+0.14,3.04,cw-0.28,0.72,value,29,OCEAN if i==0 else RED,True,PP_ALIGN.CENTER)
        textbox(slide,x+0.18,3.88,cw-0.36,0.58,detail,13,MUTED,False,PP_ALIGN.CENTER)
    caveat=data.get("caveat","")
    rect(slide,0.82,5.28,11.55,0.83,RGBColor(255,247,231),radius=True)
    textbox(slide,1.02,5.37,11.14,0.62,caveat,13,MUTED)


def draw_audio(slide, data):
    rect(slide, 1.05, 2.0, 11.15, 2.6, NAVY, radius=True)
    textbox(slide, 1.4, 2.22, 10.1, 0.48, "АУДИО · в PPTX нажмите значок WAV справа; PDF статичен", 15, RGBColor(187,218,224), True)
    media = str(data.get("media", ""))
    textbox(slide, 1.4, 2.9, 10.1, 0.62 if data.get("prompt") else 0.9, media,
            17 if data.get("prompt") else 19, WHITE, True)
    if data.get("prompt"):
        textbox(slide, 1.4, 3.58, 10.1, 0.82, data["prompt"], 16,
                RGBColor(220,232,238), False, valign=MSO_ANCHOR.TOP)
    draw_points(slide, data.get("points", []), x=1.0, y=4.95, w=11.2, card_h=0.55, gap=0.12, size=16)


def draw_paired_audio(slide, data):
    labels = data.get("pair_labels", [])
    for i, label in enumerate(labels):
        x = 0.9 + i*6.02
        rect(slide,x,2.0,5.75,1.08,PALE,radius=True)
        textbox(slide,x+0.78,2.12,4.76,0.82,label,17,NAVY,True)
    textbox(slide,0.9,3.28,11.45,0.34,"В PPTX нажмите значок WAV у карточки; PDF статичен.",13,MUTED,True,PP_ALIGN.CENTER)
    draw_points(slide, data.get("points", []), x=1.0, y=3.78, w=11.2, card_h=0.62, gap=0.16, size=16)


def draw_prompts(slide, data):
    columns = data.get("columns", [])
    prompts = data.get("prompts", [])
    gap = 0.22; x0 = 0.72; total = 11.9
    cw = (total-gap*(len(columns)-1))/len(columns)
    if data.get("shared_line"):
        textbox(slide,0.9,1.56,11.5,0.45,data["shared_line"],16,OCEAN,True,PP_ALIGN.CENTER)
    for i, (label, prompt) in enumerate(zip(columns, prompts)):
        x = x0+i*(cw+gap)
        rect(slide,x,2.14,cw,0.72,OCEAN if i==0 else NAVY,radius=True,
             line=GOLD if i==0 else None)
        textbox(slide,x+0.12,2.19,cw-0.24,0.58,label,18,WHITE,True,PP_ALIGN.CENTER)
        rect(slide,x,2.98,cw,2.72,PALE,radius=True)
        textbox(slide,x+0.72,3.16,cw-0.94,2.38,prompt,17,INK,False,
                valign=MSO_ANCHOR.TOP)
    textbox(slide,0.9,5.98,11.5,0.56,
            "Одна реплика и один движок; меняется инструкция. В PPTX клип запускается значком WAV у карточки; PDF статичен.",
            13,MUTED,True,PP_ALIGN.CENTER)


def draw_section(slide, data, index, total):
    rect(slide,0,0,W,H,NAVY)
    rect(slide,0.85,1.08,0.13,4.9,GOLD)
    textbox(slide,1.28,1.45,10.8,0.55,data.get("eyebrow","СЛЕДУЮЩАЯ ЧАСТЬ"),14,GOLD,True)
    textbox(slide,1.28,2.18,10.6,1.6,data["headline"],34,WHITE,True,valign=MSO_ANCHOR.TOP)
    textbox(slide,1.3,4.24,10.5,0.95,data.get("subhead",""),21,RGBColor(195,218,225),False,valign=MSO_ANCHOR.TOP)
    textbox(slide,0.72,7.08,8.5,0.22,"СЕМИНАР 14  ·  СИНТЕЗ РЕЧИ И ОБУЧЕНИЕ",9,RGBColor(195,218,225),True)
    textbox(slide,10.15,7.04,1.95,0.27,data["time"],11,GOLD,True,PP_ALIGN.RIGHT)
    textbox(slide,12.18,7.04,0.85,0.27,f"{index:02}/{total:02}",9,RGBColor(195,218,225),False,PP_ALIGN.RIGHT)


def draw_training(slide, data):
    lanes = data.get("lanes", [])
    for li, lane in enumerate(lanes):
        y = 1.78 + li * 2.12
        textbox(slide, 0.9, y, 11.5, 0.34, lane["label"], 16, OCEAN, True)
        steps = lane["steps"]
        gap = 0.36; x0 = 0.9; total = 11.5; cw = (total-gap*(len(steps)-1))/len(steps)
        for i, step in enumerate(steps):
            x = x0+i*(cw+gap)
            rect(slide,x,y+0.45,cw,1.08,PALE,radius=True)
            textbox(slide,x+0.12,y+0.53,cw-0.24,0.92,step,15,INK,True,PP_ALIGN.CENTER)
            if i < len(steps)-1:
                textbox(slide,x+cw,y+0.65,gap,0.48,"→",22,GOLD,True,PP_ALIGN.CENTER)
    textbox(slide,0.92,6.12,11.4,0.55,data.get("validation_line",""),15,NAVY,True,PP_ALIGN.CENTER)


def draw_clone(slide, data):
    rect(slide, 1.05, 1.88, 11.15, 2.08, NAVY, radius=True)
    textbox(slide, 1.4, 2.1, 10.1, 0.42, "АУДИО · в PPTX нажмите значок WAV справа; PDF статичен", 15, RGBColor(187,218,224), True)
    textbox(slide, 1.4, 2.62, 10.1, 0.9, data.get("media", ""), 17, WHITE, True)
    steps = data.get("points", [])
    gap = 0.18; x0 = 0.82; total = 11.72; cw = (total-gap)/2
    for i, step in enumerate(steps):
        col = i%2; row=i//2; x=x0+col*(cw+gap); y=4.22+row*0.88
        rect(slide,x,y,cw,0.72,PALE,radius=True)
        textbox(slide,x+0.16,y+0.06,cw-0.32,0.60,step,14,INK,True)
    textbox(slide,0.9,6.14,11.5,0.42,"Референс задаёт голосовые характеристики, но не обновляет веса модели.",15,OCEAN,True,PP_ALIGN.CENTER)


def draw_cards(slide, points):
    n=len(points); gap=0.2; x0=0.8; wtotal=11.75; cw=(wtotal-gap*(n-1))/n
    for i,text in enumerate(points):
        x=x0+i*(cw+gap)
        rect(slide,x,2.3,cw,2.75,PALE,radius=True)
        rect(slide,x,2.3,cw,0.18,OCEAN if i%2==0 else GOLD)
        textbox(slide,x+0.22,2.65,cw-0.44,2.05,text,19,NAVY,True,PP_ALIGN.CENTER)


def draw_summary(slide, points):
    rect(slide,0.85,2.1,11.7,2.6,NAVY,radius=True)
    textbox(slide,1.3,2.3,10.8,1.9,points[0],26,WHITE,True,PP_ALIGN.CENTER)
    if len(points) > 1:
        draw_points(slide, points[1:], x=1.0, y=5.0, w=11.2, card_h=0.48, gap=0.12, size=15)

for i, data in enumerate(DATA["slides"], start=1):
    slide=prs.slides.add_slide(blank)
    slide.background.fill.solid(); slide.background.fill.fore_color.rgb = LIGHT
    if i == 1:
        rect(slide,0,0,W,H,NAVY)
        rect(slide,0.85,1.05,0.13,4.8,GOLD)
        textbox(slide,1.25,1.35,9.9,2.2,DATA["title"],38,WHITE,True,valign=MSO_ANCHOR.TOP)
        textbox(slide,1.28,3.62,9.75,0.85,DATA["subtitle"],21,RGBColor(195,218,225),False,valign=MSO_ANCHOR.TOP)
        audience_task = DATA.get("audience_task")
        if audience_task:
            textbox(slide,1.3,4.7,8.2,0.62,audience_task,16,GOLD,True,valign=MSO_ANCHOR.TOP)
        textbox(slide,9.95,5.05,2.65,1.6,"14",88,RGBColor(67,94,116),True,PP_ALIGN.RIGHT)
        textbox(slide,1.28,6.65,7,0.35,"ПРАКТИЧЕСКАЯ ИСТОРИЯ СИНТЕЗА РЕЧИ",12,GOLD,True)
        add_notes(slide,data); continue
    mode=data.get("mode")
    if mode=="section":
        draw_section(slide,data,i,len(DATA["slides"]))
        add_notes(slide,data)
        continue
    add_title(slide,data["title"],data["time"],i,len(DATA["slides"]))
    if mode=="prompts": draw_prompts(slide,data)
    elif mode=="training": draw_training(slide,data)
    elif mode=="clone": draw_clone(slide,data)
    elif mode=="paired_audio": draw_paired_audio(slide,data)
    elif mode=="cards": draw_cards(slide,data.get("points",[]))
    elif mode in ("comparison",): card_columns(slide,data.get("columns",[]),data.get("points",[]),highlight=data.get("highlight_column"))
    elif mode in ("process","flow"):
        draw_flow(slide,data.get("points",[]))
    elif mode=="audio": draw_audio(slide,data)
    elif mode=="table":
        DATA["_current_table_widths"] = data.get("table_widths")
        DATA["_current_table_footer"] = data.get("table_footer")
        DATA["_current_table_font_size"] = data.get("table_font_size")
        draw_table(slide,data.get("columns",[]),data.get("rows",[]),
                   width=data.get("table_width",11.9),
                   row_height=data.get("row_height",0.9),
                   row_gap=data.get("row_gap",0.14))
        DATA.pop("_current_table_widths", None)
        DATA.pop("_current_table_footer", None)
        DATA.pop("_current_table_font_size", None)
    elif mode=="bars": draw_bars(slide,data.get("bars",[]),data.get("chart_title",""),data.get("caveat"))
    elif mode=="metrics": draw_kpis(slide,data)
    elif mode=="statcards": draw_statcards(slide,data.get("stats",[]))
    elif mode=="summary": draw_summary(slide,data.get("points",[]))
    else: draw_points(slide,data.get("points",[]))
    add_notes(slide,data)

prs.core_properties.title = DATA["title"]
prs.core_properties.subject = "Семинар 14 · 90 минут · VoxCPM2, TTS и дообучение"
prs.core_properties.author = "AI-usage-lessons"
prs.save(OUT)
print(f"saved {OUT} ({len(prs.slides)} slides)")
