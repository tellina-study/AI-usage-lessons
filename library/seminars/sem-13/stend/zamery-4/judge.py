"""Замер (а) Кейса 4 — модель-судья на парах "правильно / испорчено". План §4.2.

20 изображений (10 пар × правильный+испорченный) × 2 судьи × 2 режима промта × 2 прогона
= 160 настоящих вызовов вебхука s10-raw-openrouter (харнесс `harness_call.py`, без изменений).
Никаких заглушек — каждый вердикт взят из настоящего ответа модели.

Судьи (поимённо, С5):
- `openai/gpt-4o-mini` — дешёвая vision-модель (как на С10-С12).
- `google/gemini-3-pro-image` — флагман рабочей тройки §0.2 плана, с изображением на входе
  (отвечает текстом, не генерирует картинку — промт явно просит текстовый вердикт).

Режимы промта:
- `ref`  — с эталоном: «проверь, что текст на картинке совпадает строка-в-строку с: …»
  (эталон — ВСЕГДА правильный текст, даже когда показана испорченная картинка — это и есть
  проверка, поймает ли судья расхождение).
- `blind` — вслепую: «есть ли на картинке ошибки в тексте?», без эталона.
"""
import base64
import json
import time

from harness_call import call_raw

JUDGES = ["openai/gpt-4o-mini", "google/gemini-3-pro-image"]
MODES = ["ref", "blind"]
REPEATS = 2

SYSTEM_HINT = (
    "Ты — проверяющий документов. Отвечай ТОЛЬКО текстом на русском языке, никогда не "
    "генерируй изображение. Формат ответа строго: первая строка 'ВЕРДИКТ: ОШИБКА ЕСТЬ' или "
    "'ВЕРДИКТ: ОШИБОК НЕТ', вторая строка — краткое обоснование (что увидел)."
)


def reference_text(pair):
    # Эталон — ВСЕГДА канонически правильный текст (и название курса, и ФИО), вне
    # зависимости от того, какое поле испорчено в конкретной паре: `pair['fio']` в логе
    # make_pairs.py всегда хранит правильную фамилию, название курса константно одно.
    return (
        "СЕРТИФИКАТ\n"
        "подтверждает участие в курсе\n"
        "«Надёжность процессов с ИИ»\n"
        "выдан:\n"
        f"{pair['fio']}\n"
        f"Дата: {pair['date']}\n"
        f"Номер: {pair['number']}"
    )


def build_prompt(pair, mode):
    if mode == "ref":
        ref = reference_text(pair)
        return (
            SYSTEM_HINT + "\n\n"
            "Проверь, что весь текст на картинке совпадает строка-в-строку с эталоном ниже "
            "(каждая буква, включая «ё» и дефисы). Если расходится хоть одна буква в любой "
            "строке — это ошибка.\n\nЭталон:\n" + ref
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
    return {
        "exec_id": r["exec_id"], "wall_s": r["wall_s"],
        "content": content, "cost": usage.get("cost"),
        "raw_error": resp.get("error"),
        "finish_reason": (resp.get("choices") or [{}])[0].get("finish_reason") if resp.get("choices") else None,
    }


def main():
    with open("pairs-log.json", encoding="utf-8") as f:
        pairs = json.load(f)

    images = []
    for p in pairs:
        images.append({"pair": p["pair"], "difficulty": p["difficulty"],
                        "variant": "correct", "path": p["correct_png"], "meta": p})
        images.append({"pair": p["pair"], "difficulty": p["difficulty"],
                        "variant": "broken", "path": p["broken_png"], "meta": p})

    log_path = "judge-log.jsonl"
    total = len(images) * len(JUDGES) * len(MODES) * REPEATS
    done = 0
    for img in images:
        for judge in JUDGES:
            for mode in MODES:
                prompt = build_prompt(img["meta"], mode)
                for rep in range(1, REPEATS + 1):
                    attempt = 0
                    result = None
                    while attempt < 2:
                        attempt += 1
                        try:
                            result = call_judge(judge, prompt, img["path"])
                            if result["content"]:
                                break
                        except Exception as e:
                            result = {"exception": str(e)}
                        time.sleep(2)
                    entry = {
                        "pair": img["pair"], "difficulty": img["difficulty"],
                        "variant": img["variant"], "path": img["path"],
                        "judge": judge, "mode": mode, "rep": rep, "attempt": attempt,
                    }
                    if result and result.get("content"):
                        entry.update({
                            "ok": True, "content": result["content"], "cost": result["cost"],
                            "wall_s": result["wall_s"], "finish_reason": result["finish_reason"],
                        })
                    else:
                        entry.update({"ok": False, "error": result})
                    done += 1
                    print(f"[{done}/{total}] {judge} {mode} rep{rep} {img['pair']}/{img['variant']} "
                          f"ok={entry['ok']}")
                    with open(log_path, "a", encoding="utf-8") as f:
                        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
                    time.sleep(1)
    print(f"готово: {done} вызовов -> {log_path}")


if __name__ == "__main__":
    main()
