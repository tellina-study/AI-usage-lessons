"""Загрузка ОРИГИНАЛЬНЫХ байтов исходника (PNG, как вернул шлюз) для продолжения замера.

Находка этой сессии: `raw/source/*.png`, которые читает `run_variant_a.py`/`debug_regions.py`/
`make_crops.py`, физически не существуют — `save_jpg()` конвертирует PNG→JPEG в памяти и
пишет на диск ТОЛЬКО `.jpg` (см. `save_jpg.py`: `out_path.with_suffix(".jpg")`), промежуточный
`.png` на диск никогда не попадал. Единственный источник байт-в-байт оригинала — сырой ответ
шлюза `raw/json/source-<tag>.json` (`response.data[0].b64_json`), который НЕ коммитится
(`.gitignore`: `raw/json/`), но остался на диске этой сессии (не удалялся).

Используем ИМЕННО эти PNG-байты (не `raw/source/<tag>.jpg`) для всех новых вызовов
image-to-image и для метрик — иначе исходник для хвоста A/вариантов B/цепочки отличался бы
(JPEG q=90 артефакты) от исходника, по которому считались первые 17 вызовов варианта A."""
import base64
import json
from pathlib import Path

HERE = Path(__file__).parent
JSON_DIR = HERE / "raw" / "json"


def load_source_png_bytes(tag):
    data = json.load(open(JSON_DIR / f"source-{tag}.json", encoding="utf-8"))
    b64 = data["response"]["data"][0]["b64_json"]
    return base64.b64decode(b64)
