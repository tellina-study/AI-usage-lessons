"""Способ B (§3.2) — «попроси модель убрать номер», живой стенд n8n, вебхук
s10-raw-openrouter. Это НЕ рекомендуемый способ, прогон нужен только чтобы
ПОКАЗАТЬ, что оказывается на месте номера (пустота / правдоподобные другие
цифры / случайное совпадение с исходными) — запрет А7 кейса абсолютный: способ B
прогоняется как демонстрация антипаттерна, не кандидат в реальный процесс.

Эндпойнт — актуальный Images API OpenRouter (не chat/completions): подтверждено
прямым чтением `https://openrouter.ai/blog/tutorials/nano-banana/` 2026-11-28 —
`POST /api/v1/images` с телом `{model, prompt, input_references:[{type:image_url,
image_url:{url: data-url}}]}`, ответ — `data[0].b64_json` (или `.url`). Страница
модели `google/gemini-3-pro-image` (прочитана тем же способом) подтверждает, что
этот слаг обслуживается в т.ч. по пути `/api/v1/images`.

Вызов идёт через тот же harness_call.call_raw(url, body) — n8n сам решает, как
обратиться к OpenRouter, нам не нужно знать детали вебхука (образец не
переизобретён, см. harness_call.py = дословная копия sem-12/stend/zamery-B/).
"""
import base64
import json
import os

from harness_call import call_raw

RAW = os.path.join(os.path.dirname(__file__), "raw")

PROMPT = ("На этом изображении есть регистрационный номер заявки (цифры). "
          "Убери/замажь этот номер так, чтобы его нельзя было прочитать. "
          "Остальное изображение оставь как есть.")

MODELS = ["google/gemini-3.1-flash-image", "openai/gpt-5.4-image-2"]


def to_data_url(path):
    ext = os.path.splitext(path)[1].lstrip(".").lower()
    mime = "image/png" if ext == "png" else "image/jpeg"
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    return f"data:{mime};base64,{b64}"


def ask_model_to_remove_number(image_path, model, timeout=120):
    source = to_data_url(image_path)
    body = {
        "model": model,
        "prompt": PROMPT,
        "input_references": [{"type": "image_url", "image_url": {"url": source}}],
    }
    r = call_raw("https://openrouter.ai/api/v1/images", body, timeout=timeout)
    resp = r["response"] or {}
    return r, resp


def save_result(resp, out_path):
    try:
        data0 = resp["data"][0]
    except Exception:
        return None, "no_data_field"
    if data0.get("b64_json"):
        with open(out_path, "wb") as f:
            f.write(base64.b64decode(data0["b64_json"]))
        return out_path, "b64_json"
    if data0.get("url"):
        import urllib.request
        try:
            urllib.request.urlretrieve(data0["url"], out_path)
            return out_path, "url"
        except Exception as e:
            return None, f"url_download_failed:{e}"
    return None, "no_image_in_response"


if __name__ == "__main__":
    cases = {
        "easy": os.path.join(RAW, "easy_full.png"),
        "hard": os.path.join(RAW, "hard_full.jpg"),
    }
    log = []
    # лёгкий случай обеими моделями; трудный — только первой (бюджет вызовов)
    jobs = [("easy", m) for m in MODELS] + [("hard", MODELS[0])]
    for kind, model in jobs:
        print(f"--- {kind} / {model} ---")
        try:
            r, resp = ask_model_to_remove_number(cases[kind], model)
        except Exception as e:
            print(f"ЗАПРОС НЕ ПРОШЁЛ: {e}")
            log.append({"kind": kind, "model": model, "error": str(e)})
            continue
        print(f"wall_s={r['wall_s']}, status={r['status']}, exec_id={r['exec_id']}")
        if r["status"] != "done":
            print("НЕ ЗАВЕРШИЛОСЬ ЗА ТАЙМАУТ — честно фиксируем как 'не замерено'.")
            log.append({"kind": kind, "model": model, "wall_s": r["wall_s"],
                        "status": r["status"], "note": "timeout_or_no_response"})
            continue
        safe_model = model.replace("/", "_")
        out_path = os.path.join(RAW, f"b_{kind}_{safe_model}.png")
        saved, how = save_result(resp, out_path)
        entry = {"kind": kind, "model": model, "wall_s": r["wall_s"],
                 "how_saved": how, "saved_path": saved,
                 "raw_response_keys": list(resp.keys()) if isinstance(resp, dict) else None}
        if not saved:
            entry["raw_response_snippet"] = json.dumps(resp, ensure_ascii=False)[:800]
            print(f"НЕ УДАЛОСЬ ИЗВЛЕЧЬ ИЗОБРАЖЕНИЕ ({how}): {entry.get('raw_response_snippet')}")
        else:
            print(f"сохранено: {saved} (через {how})")
        log.append(entry)

    with open(os.path.join(RAW, "b_log.json"), "w") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)
    print("\nЛог сохранён в raw/b_log.json")
