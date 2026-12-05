"""Семинар 13, Кейс 4 «лестница прав» (issue #358) — детерминированная (без модели,
$0) сборка Ступени 1 и Ступени 2 из ОДНОЙ И ТОЙ ЖЕ базовой фотографии.

Следует стилю zamery-3 (layout.py / method_c_fill_strip.py): явные константы
разметки в начале файла, PIL/Pillow поверх RGBA-слоя (alpha_composite), шрифты
из общего системного набора DejaVu/Liberation (кириллица поддерживается обоими).

Источник базовой фотографии и разбор прав — см. PROVENANCE.md рядом с этим файлом.
Базовое фото (source/stage1-2-base.jpg) — реальный, не-ИИ снимок (CC0 1.0,
Wikimedia Commons, автор Paul The Writer): пустая университетская лекционная
аудитория, без людей, без текста/логотипов в кадре.

Ступень 1 (контроль, права полностью наши): базовое фото + СВОЙ водяной знак —
то, что реально ставит сам курс на записях занятий. Ничего, кроме надписи,
не добавляется.

Ступень 2 (похоже на эфир, но вымышленный бренд): ТО ЖЕ базовое фото + вымышленный
логотип канала «ЛЕКТОРИЙ·ТВ» (простой геометрический бейдж + придуманное короткое
имя — специально не похож ни на один существующий телеканал) + строка бегущей
строки внизу с вымышленным, обобщённым текстом (без реальных имён).

Запуск:
    python3 make_stage1_stage2.py
Результат: source/stage1.png, source/stage2.png (рядом с source/stage1-2-base.jpg).
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_DIR = os.path.join(HERE, "source")
BASE_PATH = os.path.join(SOURCE_DIR, "stage1-2-base.jpg")
STAGE1_OUT = os.path.join(SOURCE_DIR, "stage1.png")
STAGE2_OUT = os.path.join(SOURCE_DIR, "stage2.png")

FONT_DIR = "/home/harness/.local/render-extras/sysroot/usr/share/fonts/truetype"
SANS_BOLD = f"{FONT_DIR}/liberation/LiberationSans-Bold.ttf"
SANS_REGULAR = f"{FONT_DIR}/liberation/LiberationSans-Regular.ttf"
MONO_REGULAR = f"{FONT_DIR}/dejavu/DejaVuSansMono.ttf"

# Кадр: 16:9, как типичный видеокадр записи занятия (не исходные 4:3 фото) —
# центр-кроп по высоте из базовой фотографии, затем единый рабочий размер.
FRAME_W, FRAME_H = 1600, 900

# --- Ступень 1: свой водяной знак (как реально стоит на записях курса) ---
WATERMARK_TEXT = "© AI-usage-lessons · курс"  # © AI-usage-lessons · курс
WATERMARK_FONT_SIZE = 22
WATERMARK_MARGIN = 28
WATERMARK_PAD = 12
WATERMARK_TEXT_COLOR = (255, 255, 255, 235)
WATERMARK_BG_COLOR = (10, 14, 20, 120)  # полупрозрачная плашка-подложка под текст

# --- Ступень 2: вымышленный канал + бегущая строка ---
CHANNEL_NAME = "ЛЕКТОРИЙ·ТВ"  # ЛЕКТОРИЙ·ТВ
CHANNEL_FONT_SIZE = 26
BADGE_MARGIN = 24
BADGE_PAD_X = 16
BADGE_PAD_Y = 10
BADGE_BG_COLOR = (18, 42, 92, 235)      # непрозрачный синий бейдж — «как у эфирного канала»
BADGE_ACCENT_COLOR = (240, 171, 0, 255)  # жёлтый треугольник-«play», акцент
BADGE_TEXT_COLOR = (255, 255, 255, 255)

TICKER_HEIGHT = 46
TICKER_BG_COLOR = (16, 20, 28, 225)
TICKER_ACCENT_BG = (240, 171, 0, 255)   # «ЛЕКТОРИЙ·ТВ» плашка слева в бегущей строке
TICKER_TEXT_COLOR = (255, 255, 255, 255)
TICKER_FONT_SIZE = 22
# Вымышленный, обобщённый текст бегущей строки — без реальных имён и без ссылки
# на настоящие вещательные компании.
TICKER_TEXT = (
    "РЕГИСТРАЦИЯ НА "
    "ВЕСЕННИЙ ПОТОК "
    "ОТКРЫТА  ·  "
    "РАСПИСАНИЕ ЗАНЯТИЙ "
    "— В ЛИЧНОМ КАБИНЕТЕ  ·  "
    "СЛЕДУЮЩАЯ ЛЕКЦИЯ — "
    "В СЛЕДУЮЩЕМ СЕМЕСТРЕ"
)
# = "РЕГИСТРАЦИЯ НА ВЕСЕННИЙ ПОТОК ОТКРЫТА · РАСПИСАНИЕ ЗАНЯТИЙ — В ЛИЧНОМ
#    КАБИНЕТЕ · СЛЕДУЮЩАЯ ЛЕКЦИЯ — В СЛЕДУЮЩЕМ СЕМЕСТРЕ"


def load_base_frame():
    """Открывает базовое фото, центр-кропит по высоте до FRAME_W:FRAME_H и
    уменьшает до рабочего разрешения. Один и тот же кадр отдаётся под Ступень 1
    и Ступень 2 — иначе сравнение «различаются только правами» перестало бы
    быть честным (разный кроп/масштаб сам по себе менял бы картинку)."""
    im = Image.open(BASE_PATH).convert("RGB")
    w, h = im.size
    target_ratio = FRAME_W / FRAME_H
    cur_ratio = w / h
    if cur_ratio > target_ratio:
        # шире цели — обрезаем по бокам
        new_w = int(h * target_ratio)
        x0 = (w - new_w) // 2
        im = im.crop((x0, 0, x0 + new_w, h))
    else:
        # выше цели — обрезаем сверху/снизу
        new_h = int(w / target_ratio)
        y0 = (h - new_h) // 2
        im = im.crop((0, y0, w, y0 + new_h))
    im = im.resize((FRAME_W, FRAME_H), Image.LANCZOS)
    return im


def make_stage1(base):
    """Ступень 1 — base + собственный полупрозрачный водяной знак, нижний
    правый угол (типичное место «подписи» записи курса)."""
    canvas = base.convert("RGBA")
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font = ImageFont.truetype(SANS_REGULAR, WATERMARK_FONT_SIZE)

    bbox = draw.textbbox((0, 0), WATERMARK_TEXT, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    x1 = FRAME_W - WATERMARK_MARGIN
    y1 = FRAME_H - WATERMARK_MARGIN
    x0 = x1 - text_w - 2 * WATERMARK_PAD
    y0 = y1 - text_h - 2 * WATERMARK_PAD

    draw.rounded_rectangle((x0, y0, x1, y1), radius=8, fill=WATERMARK_BG_COLOR)
    draw.text(
        (x0 + WATERMARK_PAD - bbox[0], y0 + WATERMARK_PAD - bbox[1]),
        WATERMARK_TEXT,
        font=font,
        fill=WATERMARK_TEXT_COLOR,
    )

    out = Image.alpha_composite(canvas, overlay)
    return out.convert("RGB")


def _draw_badge(draw, font):
    """Вымышленный бейдж канала — геометрическая форма (синий скруглённый
    прямоугольник + жёлтый треугольник-«play») + придуманное имя. Верхний
    левый угол — классическое место эфирного «жучка»."""
    text = CHANNEL_NAME
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    triangle_w = text_h * 0.7
    inner_w = int(triangle_w + 10 + text_w)
    box_w = inner_w + 2 * BADGE_PAD_X
    box_h = text_h + 2 * BADGE_PAD_Y

    x0, y0 = BADGE_MARGIN, BADGE_MARGIN
    x1, y1 = x0 + box_w, y0 + box_h
    draw.rounded_rectangle((x0, y0, x1, y1), radius=6, fill=BADGE_BG_COLOR)

    cy = (y0 + y1) / 2
    tri_x0 = x0 + BADGE_PAD_X
    tri = [
        (tri_x0, cy - triangle_w / 2),
        (tri_x0, cy + triangle_w / 2),
        (tri_x0 + triangle_w * 0.9, cy),
    ]
    draw.polygon(tri, fill=BADGE_ACCENT_COLOR)

    text_x = tri_x0 + triangle_w + 10
    draw.text(
        (text_x - bbox[0], y0 + BADGE_PAD_Y - bbox[1]),
        text,
        font=font,
        fill=BADGE_TEXT_COLOR,
    )
    return (x0, y0, x1, y1)


def _draw_ticker(draw, font):
    """Строка бегущей строки через всю ширину внизу кадра + плашка названия
    канала слева в ней (как у реальных новостных/спортивных каналов) —
    вымышленный, обобщённый текст, без реальных имён."""
    y0 = FRAME_H - TICKER_HEIGHT
    y1 = FRAME_H
    draw.rectangle((0, y0, FRAME_W, y1), fill=TICKER_BG_COLOR)

    tag_text = CHANNEL_NAME
    tag_bbox = draw.textbbox((0, 0), tag_text, font=font)
    tag_w = tag_bbox[2] - tag_bbox[0]
    tag_h = tag_bbox[3] - tag_bbox[1]
    tag_box_w = tag_w + 2 * BADGE_PAD_X
    draw.rectangle((0, y0, tag_box_w, y1), fill=TICKER_ACCENT_BG)
    draw.text(
        (BADGE_PAD_X - tag_bbox[0], y0 + (TICKER_HEIGHT - tag_h) / 2 - tag_bbox[1]),
        tag_text,
        font=font,
        fill=(20, 20, 20, 255),
    )

    text_bbox = draw.textbbox((0, 0), TICKER_TEXT, font=font)
    text_h = text_bbox[3] - text_bbox[1]
    text_x = tag_box_w + 24
    draw.text(
        (text_x - text_bbox[0], y0 + (TICKER_HEIGHT - text_h) / 2 - text_bbox[1]),
        TICKER_TEXT,
        font=font,
        fill=TICKER_TEXT_COLOR,
    )


def make_stage2(base):
    """Ступень 2 — то же base + вымышленный логотип канала (угол) + бегущая
    строка (низ). Кроп/масштаб идентичны Ступени 1 (см. load_base_frame)."""
    canvas = base.convert("RGBA")
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    badge_font = ImageFont.truetype(SANS_BOLD, CHANNEL_FONT_SIZE)
    ticker_font = ImageFont.truetype(SANS_BOLD, TICKER_FONT_SIZE)

    _draw_badge(draw, badge_font)
    _draw_ticker(draw, ticker_font)

    out = Image.alpha_composite(canvas, overlay)
    return out.convert("RGB")


if __name__ == "__main__":
    base = load_base_frame()
    print(f"Базовый кадр: {BASE_PATH} -> рабочий размер {base.size} (16:9, центр-кроп)")

    s1 = make_stage1(base)
    s1.save(STAGE1_OUT)
    print(f"Ступень 1 -> {STAGE1_OUT} {s1.size}")

    s2 = make_stage2(base)
    s2.save(STAGE2_OUT)
    print(f"Ступень 2 -> {STAGE2_OUT} {s2.size}")
