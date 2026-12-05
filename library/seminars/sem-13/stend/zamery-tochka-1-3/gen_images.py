"""Семинар 13, Блок 1, Такт 1.3 «Визуализация аудитории под согласование» (issue #361) —
замер: рабочая тройка моделей рисует аудиторию по текстовому ТЗ (без референсного
изображения), счёт и позиции на рендере сверяются глазами против ТЗ-схемы, нарисованной
кодом (`make_blueprint.py`, НЕ моделью — CLAUDE.md «схемы рисуются кодом»).

Механика вызова — копия `zamery-4/gen_for_manifest.py`: `POST
https://openrouter.ai/api/v1/chat/completions`, тело `{"model", "messages":[{"role":"user",
"content": PROMPT}], "usage":{"include": true}}`, картинка — `choices[0].message.images[0]
.image_url.url` (data URL base64). Выбран ИМЕННО этот эндпоинт (не `/api/v1/images`,
которым пользуются `zamery-2`/`zamery-4-logo`), т.к. задача — чистая генерация по тексту без
`input_references`, и это образец, на который прямо ссылается задание такта.

Идемпотентный лог по образцу `zamery-4-logo/run_repeats.py`: `raw/log.json`, уже
выполненные теги пропускаются, бюджетный потолок проверяется ПЕРЕД каждым новым вызовом
(ориентир — ~$1,5 на весь замер, см. README).

Два случая (§8.11 канона — ноль не считается результатом, пока не назван трудный случай):
  - лёгкий (контрольный): 1 вызов × 3 модели = 3
  - трудный (основной): 3 повтора × 3 модели = 9
Порядок вызовов: сначала лёгкий случай целиком (проверка, что замер в принципе работает),
затем трудный случай, повторы ПЕРЕМЕШАНЫ по моделям (rep1: все 3 модели, затем rep2, rep3)
— если бюджет кончится раньше времени, у каждой модели в логе будет хотя бы один трудный
прогон, а не 3 прогона одной модели и 0 у двух других.
"""
import base64
import json
import time
from pathlib import Path

from harness_call import call_raw

HERE = Path(__file__).parent
RAW_JSON_DIR = HERE / "raw" / "json"
RAW_RENDERS_DIR = HERE / "raw" / "renders"
RAW_JSON_DIR.mkdir(parents=True, exist_ok=True)
RAW_RENDERS_DIR.mkdir(parents=True, exist_ok=True)
LOG_PATH = HERE / "raw" / "log.json"

BUDGET_CEILING = 1.50  # ориентир из §5 дизайна блока (строка «Б1-3 аудитория»)

MODELS = [
    "google/gemini-3-pro-image",
    "google/gemini-3.1-flash-image",
    "openai/gpt-5.4-image-2",
]

# Дословный текст ТЗ (CLAUDE.md/задание такта) — не перефразирован.
TZ_HARD = (
    "Четыре ряда по три стола (12 столов), экран на левой стене, два окна справа, "
    "проектор под потолком, проход посередине."
)
TZ_EASY = "Один ряд из трёх столов и один экран на стене."

PROMPT_HARD = (
    "Нарисуй реалистичную фотографию интерьера учебной аудитории по этому техническому "
    f"заданию (ТЗ): {TZ_HARD} Строго соблюди все перечисленные количества и расположения "
    "предметов — это ТЗ на закупку и переоборудование, по которому согласуют мебель. "
    "Общий стиль — современная университетская аудитория, дневной свет, нейтральные тона, "
    "вид от входа. Выведи только изображение."
)
PROMPT_EASY = (
    "Нарисуй реалистичную фотографию интерьера учебной аудитории по этому техническому "
    f"заданию (ТЗ): {TZ_EASY} Строго соблюди количество и расположение предметов. "
    "Общий стиль — современная университетская аудитория, дневной свет, нейтральные тона, "
    "вид от входа. Выведи только изображение."
)


def safe_model_name(model):
    return model.replace("/", "_").replace(".", "")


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
        "exec_id": r["exec_id"], "wall_s": r["wall_s"], "data_url": data_url,
        "cost": usage.get("cost"), "raw_response": resp,
    }


def load_log():
    return json.load(open(LOG_PATH, encoding="utf-8")) if LOG_PATH.exists() else {}


def save_log(log):
    json.dump(log, open(LOG_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def current_total(log):
    return sum(v.get("cost") or 0 for v in log.values())


def run_tag(tag, model, prompt, log, case):
    if tag in log and log[tag].get("ok"):
        print(f"=== {tag} === (уже есть, cost={log[tag].get('cost')}, пропуск)")
        return log
    total = current_total(log)
    if total >= BUDGET_CEILING:
        print(f"СТОП: потрачено {total:.4f} >= потолка {BUDGET_CEILING} — не начинаю {tag}")
        raise SystemExit(f"Бюджетный потолок достигнут перед {tag}")
    print(f"=== {tag} === (модель={model}, случай={case})", flush=True)
    try:
        result = call_once(model, prompt)
    except Exception as exc:
        print(f"  ОШИБКА вызова: {exc}")
        log[tag] = {"model": model, "case": case, "error": str(exc)}
        save_log(log)
        raise
    # сырой JSON ответа шлюза — полностью, на диск, до какой-либо локальной пересборки
    with open(RAW_JSON_DIR / f"{tag}.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    entry = {"model": model, "case": case, "cost": result["cost"], "wall_s": result["wall_s"]}
    if result["data_url"]:
        header, b64 = result["data_url"].split(",", 1)
        raw_bytes = base64.b64decode(b64)
        out_path = RAW_RENDERS_DIR / f"{tag}.png"
        out_path.write_bytes(raw_bytes)
        entry.update({"ok": True, "path": str(out_path.relative_to(HERE)), "n_bytes": len(raw_bytes)})
        print(f"  OK -> {out_path.name} ({len(raw_bytes)} bytes), cost={result['cost']}")
    else:
        err = (result.get("raw_response") or {}).get("error")
        entry.update({"ok": False, "refusal_or_error": err})
        print(f"  БЕЗ КАРТИНКИ (отказ/ошибка модели) — raw={str(err)[:300]}")
    log[tag] = entry
    save_log(log)
    time.sleep(1.0)
    return log


def main():
    log = load_log()

    # --- Лёгкий случай: 1 вызов × 3 модели = 3 ---
    for model in MODELS:
        tag = f"easy-{safe_model_name(model)}"
        log = run_tag(tag, model, PROMPT_EASY, log, case="light")

    # --- Трудный случай: 3 повтора × 3 модели = 9, повторы перемешаны по моделям ---
    for run_idx in (1, 2, 3):
        for model in MODELS:
            tag = f"hard-{safe_model_name(model)}-run{run_idx}"
            log = run_tag(tag, model, PROMPT_HARD, log, case="hard")

    total = current_total(log)
    print(f"\nИтого потрачено (всё raw/log.json): {total:.4f} из потолка {BUDGET_CEILING}")


if __name__ == "__main__":
    main()
