"""Вызов OpenRouter Images API (`POST /api/v1/images`) через стенд n8n — та же
форма вызова, что `zamery-2/images_api.py` (С10-С12, С13 Кейс 2/3), скопирована
сюда БЕЗ изменений логики, только `RAW_JSON_DIR` указывает на собственную папку
этого стенда (`zamery-4-logo-otkaz/raw/json/`), а не на `zamery-2/raw/json/` или `zamery-4-logo/raw/json/` — новый
стенд не подмешивает свои сырые вызовы в чужую историю. Отказ модели (нет
картинки в ответе) здесь НЕ исключение — содержательный исход этого замера,
руки раннера (`run_experiment.py`) сами решают, что с ним делать.
"""
import base64
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
import harness_call as hc

RAW_JSON_DIR = Path(__file__).parent / "raw" / "json"
RAW_JSON_DIR.mkdir(parents=True, exist_ok=True)

IMAGES_URL = "https://openrouter.ai/api/v1/images"


def _save_raw(tag, res):
    path = RAW_JSON_DIR / f"{tag}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    return path


def edit(model, prompt, image_bytes, tag, timeout=150):
    """Картинка + инструкция → отредактированная картинка (`input_references`).
    Возвращает (png_bytes_or_None, usage_dict, meta). png_bytes is None когда
    шлюз не вернул картинку (отказ) — meta['refusal_raw'] несёт то, что шлюз
    прислал вместо неё, дословно, для классификации глазами по сырому JSON."""
    src_b64 = base64.b64encode(image_bytes).decode()
    body = {
        "model": model,
        "prompt": prompt,
        "response_format": "b64_json",
        "input_references": [
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{src_b64}"}}
        ],
    }
    t0 = time.time()
    res = hc.call_raw(IMAGES_URL, body, timeout=timeout)
    res["_wall_total_s"] = round(time.time() - t0, 2)
    path = _save_raw(tag, res)
    return _unpack(res, tag, path)


def _unpack(res, tag, raw_path):
    resp = res.get("response")
    meta = {"tag": tag, "wall_s": res.get("_wall_total_s"), "node_ms": res.get("node_ms"),
            "raw_json": str(raw_path)}
    if not isinstance(resp, dict):
        meta["cost"] = None
        meta["refusal_raw"] = json.dumps(res, ensure_ascii=False)[:4000]
        return None, {}, meta
    usage = resp.get("usage", {}) if isinstance(resp.get("usage"), dict) else {}
    meta["cost"] = usage.get("cost")
    data = resp.get("data")
    if not data:
        meta["refusal_raw"] = json.dumps(resp, ensure_ascii=False)[:4000]
        return None, usage, meta
    entry = data[0]
    b64 = entry.get("b64_json")
    if not b64:
        meta["refusal_raw"] = json.dumps(entry, ensure_ascii=False)[:4000]
        return None, usage, meta
    png_bytes = base64.b64decode(b64)
    meta["media_type"] = entry.get("media_type")
    meta["revised_prompt"] = entry.get("revised_prompt")
    return png_bytes, usage, meta
