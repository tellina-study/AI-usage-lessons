"""Собирает 'стену' версии 1 и 'стену' версии 2 — сетку 6 сюжетов × 3 модели — в один PNG
каждая, для кадра деки («две стены карточек рядом — разнобой против серии»). Чисто
механическая сборка (PIL), без обращения к модели.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import scenes  # noqa: E402

FINAL = HERE / "final"
CELL = 280
LABEL_H = 42
PAD = 6


def _font(size=16):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def build_wall(prefix, out_name):
    # Сюжеты по столбцам (6), модели по строкам (3) — широкая раскладка, а не
    # вытянутая башня: при 3 столбцах × 6 строк стена получается 864×1974
    # (аспект 0,44), и на слайде деки её приходится ужимать в полоску.
    # Перестановка не меняет содержание карточек — только геометрию компоновки.
    cols = scenes.TEST_IDS
    rows = list(scenes.MODELS.keys())
    W = len(cols) * (CELL + PAD) + PAD
    H = len(rows) * (CELL + LABEL_H + PAD) + PAD
    canvas = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(canvas)
    font = _font(14)
    for ri, model_short in enumerate(rows):
        for ci, sujet_id in enumerate(cols):
            path = FINAL / f"{prefix}-{model_short}-{sujet_id}.png"
            x = PAD + ci * (CELL + PAD)
            y = PAD + ri * (CELL + LABEL_H + PAD)
            if path.exists():
                img = Image.open(path).convert("RGB").resize((CELL, CELL), Image.LANCZOS)
                canvas.paste(img, (x, y))
            else:
                draw.rectangle([x, y, x + CELL, y + CELL], outline="red", width=2)
                draw.text((x + 10, y + CELL // 2), "НЕТ ФАЙЛА", fill="red", font=font)
            draw.text((x + 2, y + CELL + 2), model_short, fill="#000000", font=font)
            draw.text((x + 2, y + CELL + 20), scenes.SUJETS[sujet_id], fill="#444444", font=font)
    out_path = FINAL / out_name
    canvas.save(out_path)
    print(f"-> {out_path} ({W}x{H})")


if __name__ == "__main__":
    build_wall("v1", "stena-v1.png")
    build_wall("v2", "stena-v2.png")
