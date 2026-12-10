"""Прогон рычага такта 1.2 — трудный бриф + одна строка с габаритами числом. Issue #361.

Настоящие вызовы вебхука s10-raw-openrouter, тот же эндпоинт chat/completions, что у базы —
никаких заглушек (no-mock-fallbacks). 3 модели x 3 повтора = 9 вызовов.

Два отличия от базового `run.py`, оба названы в README:
1. СТОРОЖ ДЕНЕГ перед каждым вызовом (потолок $1,50; ожидаемые цены — фактические из базы).
   Не прошёл сторож — вызов НЕ делается, клетка пишется в журнал как несостоявшаяся.
2. ИДЕМПОТЕНТНОСТЬ: кадр, уже лежащий в raw/, не перезапрашивается (перезапуск после обрыва
   не тратит деньги заново).
Порядок циклов — повтор снаружи, модель внутри: при срабатывании потолка остаётся полная
тройка с меньшим числом повторов.
"""
import base64
import json
import os
import sys
import time

from harness_call import call_raw
from briefs_sm import BRIEF_HARD_SM, MODELS, REPEATS

POTOLOK_USD = 1.50
# Фактические цены за вызов из базы (../zamery-tochka-1-2/run-log.jsonl), с запасом вверх.
OZHIDAEMAYA_CENA = {
    "google/gemini-3.1-flash-image": 0.068,
    "google/gemini-3-pro-image": 0.140,
    "openai/gpt-5.4-image-2": 0.228,
}
BRIEF_NAME = "hard_sm"
LOG = "run-log.jsonl"


def safe_model_name(model):
    return model.replace("/", "_")


def potracheno():
    """Сумма по журналу — источник истины о потраченном, устойчив к перезапуску."""
    if not os.path.exists(LOG):
        return 0.0
    total = 0.0
    with open(LOG) as f:
        for line in f:
            try:
                total += json.loads(line).get("cost") or 0.0
            except Exception:
                continue
    return total


def call_once(model, prompt, timeout=180):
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
        "_resp_no_image": None if data_url else resp,
    }


def save_data_url(data_url, path):
    header, b64 = data_url.split(",", 1)
    with open(path, "wb") as f:
        f.write(base64.b64decode(b64))


def zapisat(entry):
    with open(LOG, "a") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def main():
    only_model = sys.argv[1] if len(sys.argv) > 1 else None
    models = [only_model] if only_model else MODELS
    sdelano = 0
    for rep in range(1, REPEATS + 1):
        for model in models:
            mshort = safe_model_name(model)
            fname = f"{BRIEF_NAME}_{mshort}_rep{rep}.png"
            path = f"raw/{fname}"
            if os.path.exists(path):
                print(f"=== {fname}: уже есть, не перезапрашиваю", flush=True)
                continue
            # --- СТОРОЖ ДЕНЕГ, перед вызовом ---
            spent = potracheno()
            ozhid = OZHIDAEMAYA_CENA.get(model, 0.25)
            if spent + ozhid > POTOLOK_USD:
                print(f"!!! ПОТОЛОК: потрачено ${spent:.4f} + ожидаемо ${ozhid:.3f} "
                      f"> ${POTOLOK_USD:.2f} — клетка {fname} НЕ состоялась", flush=True)
                zapisat({"brief": BRIEF_NAME, "model": model, "rep": rep, "file": fname,
                         "ne_sostoyalas": True, "prichina": "потолок денег",
                         "potracheno_do": round(spent, 4), "ozhidaemaya_cena": ozhid,
                         "potolok": POTOLOK_USD, "cost": None, "has_image": False})
                continue
            print(f"=== {BRIEF_NAME} / {model} / rep {rep} -> {fname} "
                  f"(потрачено ${spent:.4f}, сторож пройден)", flush=True)
            t0 = time.time()
            try:
                out = call_once(model, BRIEF_HARD_SM)
            except Exception as e:
                out = {"raw_error": str(e), "data_url": None}
            entry = {
                "brief": BRIEF_NAME, "model": model, "rep": rep, "file": fname,
                "exec_id": out.get("exec_id"),
                "wall_s": out.get("wall_s"), "node_ms": out.get("node_ms"),
                "cost": out.get("cost"), "prompt_tokens": out.get("prompt_tokens"),
                "completion_tokens": out.get("completion_tokens"),
                "raw_error": out.get("raw_error"), "finish_reason": out.get("finish_reason"),
                "has_image": bool(out.get("data_url")),
                "potracheno_do": round(spent, 4),
            }
            if out.get("data_url"):
                save_data_url(out["data_url"], path)
            else:
                print(f"    БЕЗ КАДРА: {out.get('raw_error')}", flush=True)
                with open(f"raw_responses/{fname}.json", "w", encoding="utf-8") as f:
                    json.dump(out.get("_resp_no_image"), f, ensure_ascii=False, indent=2)
            zapisat(entry)
            sdelano += 1
            print(f"    готово за {time.time()-t0:.1f}s, cost={out.get('cost')}", flush=True)
    print(f"\nВызовов в этом запуске: {sdelano}; потрачено всего ${potracheno():.4f}")


if __name__ == "__main__":
    main()
