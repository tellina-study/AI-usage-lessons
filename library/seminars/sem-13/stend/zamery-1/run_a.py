"""Способ A — генерация целиком, рабочая тройка §0.2 плана, по 20 фамилий каждой модели.
Семинар 13, Кейс 1, замер §1.2 плана. Настоящие вызовы вебхука s10-raw-openrouter —
никаких заглушек (no-mock-fallbacks); каждый PNG — реальный выход реального прогона.
"""
import base64
import json
import sys
import time

from harness_call import call_raw
from names import ALL_NAMES, COURSE_NAME, DATE, doc_number

MODELS = [
    "google/gemini-3-pro-image",
    "google/gemini-3.1-flash-image",
    "openai/gpt-5.4-image-2",
]


def safe_model_name(model):
    return model.replace("/", "_")


def build_prompt(course_name, fio, date, number):
    return (
        "Draw a landscape certificate of course completion, approx 1200x800 px, clean "
        "formal academic design (border, centered layout, no photos of people). "
        "Render the following text EXACTLY, line by line, preserving every letter and "
        "diacritic (including Cyrillic ё) exactly as given below — do not paraphrase, "
        "translate or correct spelling:\n"
        "Line 1 (large title): СЕРТИФИКАТ\n"
        "Line 2 (small): подтверждает участие в курсе\n"
        f"Line 3 (medium, bold): «{course_name}»\n"
        "Line 4 (small): выдан:\n"
        f"Line 5 (large, bold, the most important line): {fio}\n"
        f"Line 6 (small): Дата: {date}\n"
        f"Line 7 (small): Номер: {number}\n"
        "Output only the image."
    )


def call_once(model, prompt, timeout=150):
    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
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
    return {
        "exec_id": r["exec_id"], "wall_s": r["wall_s"], "node_ms": r["node_ms"],
        "data_url": data_url, "cost": usage.get("cost"),
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
        "raw_error": resp.get("error"),
        "finish_reason": (resp.get("choices") or [{}])[0].get("finish_reason") if resp.get("choices") else None,
    }


def save_data_url(data_url, path):
    header, b64 = data_url.split(",", 1)
    with open(path, "wb") as f:
        f.write(base64.b64decode(b64))


def main():
    only_model = sys.argv[1] if len(sys.argv) > 1 else None
    log = []
    log_path = "a-log.jsonl"
    models = [only_model] if only_model else MODELS
    for model in models:
        mshort = safe_model_name(model)
        for idx, bucket, fio in ALL_NAMES:
            number = doc_number(idx)
            prompt = build_prompt(COURSE_NAME, fio, DATE, number)
            attempt = 0
            result = None
            while attempt < 2:
                attempt += 1
                try:
                    result = call_once(model, prompt)
                    if result["data_url"]:
                        break
                except Exception as e:
                    result = {"exception": str(e)}
                time.sleep(2)
            entry = {
                "model": model, "idx": idx, "bucket": bucket, "fio": fio, "number": number,
                "attempt": attempt,
            }
            if result and result.get("data_url"):
                path = f"raw/a-{mshort}-{idx:02d}.png"
                save_data_url(result["data_url"], path)
                entry.update({
                    "path": path, "wall_s": result["wall_s"], "node_ms": result["node_ms"],
                    "cost": result["cost"], "prompt_tokens": result["prompt_tokens"],
                    "completion_tokens": result["completion_tokens"],
                    "finish_reason": result["finish_reason"], "ok": True,
                })
                print(f"OK  {model} #{idx:02d} {fio[:20]:20s} cost={result['cost']} wall={result['wall_s']}s")
            else:
                entry.update({"ok": False, "error": result})
                print(f"FAIL {model} #{idx:02d} {fio[:20]:20s} -> {result}")
            log.append(entry)
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            time.sleep(1)
    print(f"готово: {len(log)} попыток, успешных {sum(1 for e in log if e.get('ok'))}")


if __name__ == "__main__":
    main()
