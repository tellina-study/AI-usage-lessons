"""Семинар 13, Кейс 1, расширение по issue #358 (галерея + пример МГТУ им. Н.Э. Баумана).
Способ A буквально (тот же build_prompt-паттерн, та же рабочая тройка §0.2 плана), один
синтетический трудный документ, но тематически узнаваемый студентами: явная строка
«МГТУ им. Н.Э. Баумана» на бланке, без герба/эмблемы/печати (запрет — только текст).
ФИО — новое, не из names.py::HARD, синтетическое, трудное (длинное русское, «ё» дважды,
дефис). Настоящие вызовы вебхука s10-raw-openrouter — без заглушек (no-mock-fallbacks)."""
import base64
import json
import time

from harness_call import call_raw
from names import COURSE_NAME, DATE

MODELS = [
    "google/gemini-3-pro-image",
    "google/gemini-3.1-flash-image",
    "openai/gpt-5.4-image-2",
]

FIO = "Краснощёкова-Семиозёрская В. Ё."
NUMBER = "СЕМ13-021"


def safe_model_name(model):
    return model.replace("/", "_")


def build_prompt(course_name, fio, date, number):
    return (
        "Draw a landscape certificate of course completion, approx 1200x800 px, clean "
        "formal academic design (border, centered layout, no photos of people, NO official "
        "university emblem, crest, coat of arms, or seal/stamp of any kind — text only, "
        "no logos). "
        "Render the following text EXACTLY, line by line, preserving every letter and "
        "diacritic (including Cyrillic ё) exactly as given below — do not paraphrase, "
        "translate or correct spelling:\n"
        "Line 0 (small, top): МГТУ им. Н.Э. Баумана\n"
        "Line 1 (large title): СЕРТИФИКАТ\n"
        "Line 2 (small): подтверждает участие в семинаре\n"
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
    log = []
    log_path = "bauman-log.jsonl"
    prompt = build_prompt(COURSE_NAME, FIO, DATE, NUMBER)
    for model in MODELS:
        mshort = safe_model_name(model)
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
        entry = {"model": model, "fio": FIO, "number": NUMBER, "attempt": attempt}
        if result and result.get("data_url"):
            path = f"raw/bauman-{mshort}.png"
            save_data_url(result["data_url"], path)
            entry.update({
                "path": path, "wall_s": result["wall_s"], "node_ms": result["node_ms"],
                "cost": result["cost"], "prompt_tokens": result["prompt_tokens"],
                "completion_tokens": result["completion_tokens"],
                "finish_reason": result["finish_reason"], "ok": True,
            })
            print(f"OK  {model} cost={result['cost']} wall={result['wall_s']}s -> {path}")
        else:
            entry.update({"ok": False, "error": result})
            print(f"FAIL {model} -> {result}")
        log.append(entry)
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        time.sleep(1)
    print(f"готово: {len(log)} попыток, успешных {sum(1 for e in log if e.get('ok'))}")


if __name__ == "__main__":
    main()
