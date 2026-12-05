"""Замер (б).1 Кейса 4 — сгенерировать по картинке рабочей тройкой §0.2 плана ЧЕРЕЗ ШЛЮЗ и
сохранить сырые байты ответа (до какой-либо локальной пересборки Pillow) — чтобы разбор
байтов (`inspect_bytes.py`) смотрел ровно то, что реально пришло с шлюза, а не то, что
получилось после `Image.open().save()` (повторное сохранение само по себе может стереть
метаданные, это отдельный шаг проверки (б).2, не этот).
"""
import base64
import json
import time

from harness_call import call_raw

MODELS = [
    "google/gemini-3-pro-image",
    "google/gemini-3.1-flash-image",
    "openai/gpt-5.4-image-2",
]

PROMPT = (
    "Draw a simple formal certificate image, landscape, approx 1200x800 px, clean design "
    "with a border and the text 'ТЕСТ' centered. Output only the image."
)


def safe_model_name(model):
    return model.replace("/", "_")


def call_once(model, timeout=150):
    body = {
        "model": model,
        "messages": [{"role": "user", "content": PROMPT}],
        "usage": {"include": True},
    }
    r = call_raw("https://openrouter.ai/api/v1/chat/completions", body, timeout=timeout)
    resp = r["response"] or {}
    usage = resp.get("usage", {})
    try:
        images = resp["choices"][0]["message"]["images"]
        data_url = images[0]["image_url"]["url"]
    except Exception:
        data_url = None
    return {"exec_id": r["exec_id"], "wall_s": r["wall_s"], "data_url": data_url,
            "cost": usage.get("cost"), "raw_error": resp.get("error")}


def main():
    log = []
    for model in MODELS:
        mshort = safe_model_name(model)
        attempt, result = 0, None
        while attempt < 2:
            attempt += 1
            try:
                result = call_once(model)
                if result["data_url"]:
                    break
            except Exception as e:
                result = {"exception": str(e)}
            time.sleep(2)
        entry = {"model": model, "attempt": attempt}
        if result and result.get("data_url"):
            header, b64 = result["data_url"].split(",", 1)
            raw_bytes = base64.b64decode(b64)
            path = f"raw/manifest-{mshort}.png"
            with open(path, "wb") as f:
                f.write(raw_bytes)
            entry.update({"ok": True, "path": path, "n_bytes": len(raw_bytes),
                          "header": header, "cost": result["cost"], "wall_s": result["wall_s"]})
            print(f"OK  {model} -> {path} ({len(raw_bytes)} bytes) cost={result['cost']}")
        else:
            entry.update({"ok": False, "error": result})
            print(f"FAIL {model} -> {result}")
        log.append(entry)
        time.sleep(1)
    with open("manifest-gen-log.json", "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)
    print("готово ->  manifest-gen-log.json")


if __name__ == "__main__":
    main()
