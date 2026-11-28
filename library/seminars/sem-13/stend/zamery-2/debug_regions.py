"""Отладочный просмотр: рисует прямоугольник region поверх каждого исходника, чтобы
проверить разметку глазами до дорогого прогона A/B/C. Не часть замера — вывод в /tmp,
в репозиторий не попадает."""
import json
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent
tasks = json.load(open(HERE / "tasks.json"))
out_dir = Path("/tmp/region-check")
out_dir.mkdir(exist_ok=True)

for tag, t in tasks.items():
    if tag.startswith("_"):
        continue
    im = Image.open(HERE / "raw" / "source" / f"{tag}.png").convert("RGB")
    d = ImageDraw.Draw(im)
    x, y, w, h = t["region"]
    d.rectangle([x, y, x + w, y + h], outline=(255, 0, 255), width=6)
    im.save(out_dir / f"{tag}.png")
print("written to", out_dir)
