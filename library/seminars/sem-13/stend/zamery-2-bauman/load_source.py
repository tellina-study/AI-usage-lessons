"""Загрузка ОРИГИНАЛЬНЫХ PNG-байтов исходника (как вернул шлюз), не JPEG-пересжатых.

Тот же нюанс, что `zamery-2/load_source.py` зафиксировал для хвоста варианта A:
`raw/source/<tag>.jpg` — это уже JPEG q=90 (`save_jpg.py`), а для image-to-image
вызовов и для метрик нужен байт-в-байт оригинал, который лежит только в сыром
JSON ответа шлюза (`raw/json/source-<tag>.json`, не коммитится, см. `.gitignore`)."""
import base64
import json
from pathlib import Path

HERE = Path(__file__).parent
JSON_DIR = HERE / "raw" / "json"


def load_source_png_bytes(tag):
    data = json.load(open(JSON_DIR / f"source-{tag}.json", encoding="utf-8"))
    b64 = data["response"]["data"][0]["b64_json"]
    return base64.b64decode(b64)
