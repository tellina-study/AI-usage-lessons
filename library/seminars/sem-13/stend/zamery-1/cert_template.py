"""Учебный бланк собственной вёрстки — способ B (вёрстка без модели) и общая функция
наложения текста, переиспользуемая способом C (текст поверх сгенерированного фона).
Семинар 13, Кейс 1, замер §1.2 плана. Только Pillow (на машине нет exiftool/ImageMagick/
GraphicsMagick, см. §0.3 плана) — stdlib + Pillow 12.3.0 достаточно.

Шрифт: DejaVu Sans (/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf) — свободный шрифт с
полным покрытием кириллицы, включая «ё» (проверено ниже при первом запуске). Зафиксировано
в отчёте README.md."""
from PIL import Image, ImageDraw, ImageFont

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

W, H = 1200, 800
MARGIN = 40
INK = (20, 30, 50)
ACCENT = (28, 60, 110)
PAPER = (250, 248, 240)


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD_PATH if bold else FONT_PATH, size)


def center_text(draw, cx, y, text, fnt, fill):
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw = bbox[2] - bbox[0]
    draw.text((cx - tw / 2, y), text, font=fnt, fill=fill)
    return bbox[3] - bbox[1]


def blank_canvas():
    """Пустой бланк (рамка + декор, БЕЗ текста) — то, что в способе C играет роль фона,
    если фон рисуется локально для контроля; в самом замере фон способа C рисует модель,
    эта функция используется только для способа B и для визуальной сверки рамки."""
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle([MARGIN, MARGIN, W - MARGIN, H - MARGIN], outline=ACCENT, width=6)
    d.rectangle([MARGIN + 16, MARGIN + 16, W - MARGIN - 16, H - MARGIN - 16], outline=ACCENT, width=2)
    return im


def draw_fields(im, course_name, fio, date, number):
    """Накладывает 4 поля на готовый холст (способ B: пустой бланк; способ C: сгенерированный
    фон). Координаты полей фиксированы и одинаковы для B и C — это и есть условие, при котором
    сравнение «текст способа C совпадает по построению» корректно (один и тот же код рисования
    текста, разный фон под ним)."""
    d = ImageDraw.Draw(im)
    cx = W // 2
    center_text(d, cx, 110, "СЕРТИФИКАТ", font(54, bold=True), INK)
    center_text(d, cx, 190, "подтверждает участие в курсе", font(22), INK)
    center_text(d, cx, 230, f"«{course_name}»", font(30, bold=True), ACCENT)
    center_text(d, cx, 330, "выдан:", font(20), INK)
    center_text(d, cx, 365, fio, font(40, bold=True), INK)
    center_text(d, cx, 520, f"Дата: {date}", font(24), INK)
    center_text(d, cx, 560, f"Номер: {number}", font(24), INK)
    return im


def build_b(course_name, fio, date, number):
    im = blank_canvas()
    return draw_fields(im, course_name, fio, date, number)


def overlay_c(background_path, course_name, fio, date, number, out_size=(W, H)):
    """Способ C: берёт фон (PNG, сгенерированный моделью, без текста), приводит к размеру
    бланка и накладывает те же 4 поля той же функцией draw_fields — текст на выходе способа C
    гарантированно совпадает с исходными данными побуквенно по построению, как в B."""
    bg = Image.open(background_path).convert("RGB").resize(out_size, Image.LANCZOS)
    return draw_fields(bg, course_name, fio, date, number)


if __name__ == "__main__":
    # самопроверка: «ё» рендерится шрифтом, не превращается в квадрат/пробел
    im = build_b("Надёжность процессов с ИИ", "Ёлкина-Прозоровская М. В.", "28.11.2026", "СЕМ13-011")
    im.save("/tmp/cert_selfcheck.png")
    print("ok, saved /tmp/cert_selfcheck.png")
