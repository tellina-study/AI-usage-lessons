"""Сохранение результата в JPEG (q=90) вместо PNG — материал для деки, но разумно
сжатый (план §0.6): PNG этих снимков (1408x768..1698x926, фотографический контент)
весят по мегабайту-два, JPEG q=90 — на порядок меньше без заметной потери для глаза.
Полные сырые JSON ответов шлюза (с base64) остаются только локально, см. `.gitignore`."""
import io

from PIL import Image


def save_jpg(png_bytes, out_path):
    im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    out_path = out_path.with_suffix(".jpg")
    im.save(out_path, "JPEG", quality=90, optimize=True)
    return out_path
