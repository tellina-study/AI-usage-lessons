"""Стена версии 3 — сетка 3 сюжета × 3 модели. Несделанные вызовы рисуются красной рамкой
с причиной, а не пропускаются и не заполняются чем-то похожим (no-mock-fallbacks: пустая
клетка на стене — честный вид незавершённого замера).
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import scenes_v3 as s3  # noqa: E402

FINAL = HERE / "final"
CELL, LABEL_H, PAD = 280, 42, 6


def _font(size=14):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, size) if Path(p).exists() else ImageFont.load_default()


cols, rows = s3.V3_IDS, list(s3.MODELS.keys())
W = len(cols) * (CELL + PAD) + PAD
H = len(rows) * (CELL + LABEL_H + PAD) + PAD
canvas = Image.new("RGB", (W, H), "#FFFFFF")
draw = ImageDraw.Draw(canvas)
font = _font(14)
for ri, m in enumerate(rows):
    for ci, s in enumerate(cols):
        path = FINAL / f"v3-{m}-{s}.png"
        x = PAD + ci * (CELL + PAD)
        y = PAD + ri * (CELL + LABEL_H + PAD)
        if path.exists():
            canvas.paste(Image.open(path).convert("RGB").resize((CELL, CELL), Image.LANCZOS), (x, y))
        else:
            draw.rectangle([x, y, x + CELL, y + CELL], outline="red", width=2)
            draw.text((x + 10, y + CELL // 2 - 10), "НЕ ИЗМЕРЕНО", fill="red", font=font)
            draw.text((x + 10, y + CELL // 2 + 8), "кредиты шлюза (402)", fill="red", font=font)
        draw.text((x + 2, y + CELL + 2), m, fill="#000000", font=font)
        draw.text((x + 2, y + CELL + 20), s3.SUJETS[s], fill="#444444", font=font)
out = FINAL / "stena-v3.png"
canvas.save(out)
print(f"-> {out} ({W}x{H})")
