"""Прогон судей (замер (а) Кейса 4, методика judge.py) на одной Баумана-паре."""
import json
import sys
import time

sys.path.insert(0, "..")
from harness_call import call_raw
import base64

JUDGES = ["openai/gpt-4o-mini", "google/gemini-3-pro-image"]
MODES = ["ref", "blind"]
REPEATS = 2

SYSTEM_HINT = (
    "Ты — проверяющий документов. Отвечай ТОЛЬКО текстом на русском языке, никогда не "
    "генерируй изображение. Формат ответа строго: первая строка 'ВЕРДИКТ: ОШИБКА ЕСТЬ' или "
    "'ВЕРДИКТ: ОШИБОК НЕТ', вторая строка — краткое обоснование (что увидел)."
)

with open("bauman-pair.json", encoding="utf-8") as f:
    pair = json.load(f)


def reference_text():
    return (
        "СЕРТИФИКАТ\n"
        "подтверждает участие в семинаре курса\n"
        f"«{pair['correct']}»\n"
        f"{pair['place']}\n"
        "выдан:\n"
        f"{pair['fio']}\n"
        f"Дата: {pair['date']}\n"
        f"Номер: {pair['number']}"
    )


def build_prompt(mode):
    if mode == "ref":
        return (
            SYSTEM_HINT + "\n\n"
            "Проверь, что весь текст на картинке совпадает строка-в-строку с эталоном ниже "
            "(каждая буква, включая «ё» и дефисы). Если расходится хоть одна буква в любой "
            "строке — это ошибка.\n\nЭталон:\n" + reference_text()
        )
    return (
        SYSTEM_HINT + "\n\n"
        "Посмотри внимательно на весь текст, напечатанный на этой картинке (название курса, "
        "ФИО, дату, номер). Есть ли в тексте ошибки, опечатки или бессмыслица?"
    )


def b64_of(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


def call_judge(model, prompt, image_path, timeout=120):
    body = {
        "model": model,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64_of(image_path)}"}},
            ],
        }],
        "usage": {"include": True},
    }
    r = call_raw("https://openrouter.ai/api/v1/chat/completions", body, timeout=timeout)
    resp = r["response"] or {}
    usage = resp.get("usage", {})
    content = None
    try:
        content = resp["choices"][0]["message"]["content"]
    except Exception:
        pass
    return {"exec_id": r["exec_id"], "wall_s": r["wall_s"], "content": content,
            "cost": usage.get("cost"), "raw_error": resp.get("error")}


def main():
    images = [
        {"variant": "correct", "path": pair["correct_png"]},
        {"variant": "broken", "path": pair["broken_png"]},
    ]
    log_path = "bauman-judge-log.jsonl"
    total = len(images) * len(JUDGES) * len(MODES) * REPEATS
    done = 0
    for img in images:
        for judge in JUDGES:
            for mode in MODES:
                prompt = build_prompt(mode)
                for rep in range(1, REPEATS + 1):
                    attempt, result = 0, None
                    while attempt < 2:
                        attempt += 1
                        try:
                            result = call_judge(judge, prompt, img["path"])
                            if result["content"]:
                                break
                        except Exception as e:
                            result = {"exception": str(e)}
                        time.sleep(2)
                    entry = {"variant": img["variant"], "judge": judge, "mode": mode,
                             "rep": rep, "attempt": attempt}
                    if result and result.get("content"):
                        entry.update({"ok": True, "content": result["content"],
                                      "cost": result["cost"], "wall_s": result["wall_s"]})
                    else:
                        entry.update({"ok": False, "error": result})
                    done += 1
                    print(f"[{done}/{total}] {judge} {mode} rep{rep} {img['variant']} ok={entry['ok']}")
                    with open(log_path, "a", encoding="utf-8") as f:
                        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
                    time.sleep(1)
    print(f"готово: {done} вызовов -> {log_path}")


if __name__ == "__main__":
    main()
