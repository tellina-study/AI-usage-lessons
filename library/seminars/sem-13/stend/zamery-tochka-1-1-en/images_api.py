"""
Вызов OpenRouter Images API (`POST /api/v1/images`) через стенд n8n (вебхук
`s10-raw-openrouter`, workflow `S4AMVj1hVmcs4fe8`) — тот же универсальный сырой вызов,
что С10-С12 (`harness_call.py`), но на НОВЫЙ выделенный эндпоинт картиночных моделей,
а не на `/api/v1/chat/completions`.

Форма запроса и ответа установлена пробным вызовом 2026-11-28 (не угадана из документации
"на слово"): прямое чтение `https://openrouter.ai/docs/guides/overview/multimodal/image-generation`
назвало `POST /api/v1/images` с полями `model`/`prompt`/`response_format`/`input_references`
(image-to-image), и пробный вызов (сохранён в `raw/json/probe-*.json`) подтвердил форму ответа:

    {"created": ..., "data": [{"b64_json": "...", "media_type": "image/png"}], "usage": {...}}

Рабочая тройка §0.2 плана присутствует и в каталоге этого эндпоинта (`/api/v1/images/models`,
прочитан прямым curl 2026-11-28) — с теми же `supported_parameters` без `mask`/`markup`,
что подтверждает вывод обзор-сессии (`kejs-2-obzor.md` §3) и через этот отдельный путь.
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
    """Сырой JSON ответа — на диск, под именем вызова, глазами не теряется (§0.1)."""
    path = RAW_JSON_DIR / f"{tag}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    return path


def generate(model, prompt, tag, aspect_ratio=None, timeout=150):
    """Текст → картинка (генерация исходника). tag — имя файла сырого ответа."""
    body = {"model": model, "prompt": prompt, "response_format": "b64_json"}
    if aspect_ratio:
        body["aspect_ratio"] = aspect_ratio
    t0 = time.time()
    res = hc.call_raw(IMAGES_URL, body, timeout=timeout)
    res["_wall_total_s"] = round(time.time() - t0, 2)
    _save_raw(tag, res)
    return _unpack(res, tag)


def edit(model, prompt, image_bytes, tag, timeout=150):
    """Картинка (image_bytes, PNG) + инструкция → отредактированная картинка (image-to-image,
    `input_references`, единственный задокументированный путь редактирования у шлюза —
    см. kejs-2-obzor.md §3: штатной маски нет ни у одной модели тройки)."""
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
    _save_raw(tag, res)
    return _unpack(res, tag)


def _unpack(res, tag):
    """Возвращает (png_bytes, usage_dict, meta). Бросает исключение с полным откликом,
    если форма неожиданная — не угадываем молча (§0.4 духом)."""
    resp = res.get("response")
    if not isinstance(resp, dict) or "data" not in resp or not resp["data"]:
        raise RuntimeError(f"[{tag}] неожиданная форма ответа шлюза: {json.dumps(res, ensure_ascii=False)[:2000]}")
    entry = resp["data"][0]
    b64 = entry.get("b64_json")
    if not b64:
        raise RuntimeError(f"[{tag}] нет b64_json в ответе: {json.dumps(entry, ensure_ascii=False)[:1000]}")
    png_bytes = base64.b64decode(b64)
    usage = resp.get("usage", {})
    meta = {
        "tag": tag,
        "wall_s": res.get("_wall_total_s"),
        "node_ms": res.get("node_ms"),
        "cost": usage.get("cost"),
        "media_type": entry.get("media_type"),
    }
    return png_bytes, usage, meta
