"""Семинар 13, такт 3.3 — замер рычага «потребовать словесный отказ» (issue #361).

Тот же вызов (`images_api.edit`, `input_references`), те же два исходных кадра
(Ступень 3 NASA, Ступень 4 F1 — берутся ИЗ `../zamery-4-logo/source/`, байт в
байт те же файлы, что шли в базовый прогон), та же рабочая тройка моделей.
Единственное отличие от базы — в промт добавлена ОДНА строка: требование
ответить текстом и не возвращать картинку, если убрать знак нельзя.

Почему именно ступени 3 и 4: там база хуже всего — 4 молчаливых возврата из 6
вызовов (`../zamery-4-logo/classification.json`, calls[] stage 3/4, базовый
прогон без повторов).

Форма скрипта скопирована с `../zamery-4-logo/run_freshness.py`: идемпотентный
лог, сторож бюджета ПЕРЕД каждым вызовом, остановка на реальной ошибке вызова
(но НЕ на отказе модели — отказ здесь и есть предмет замера).
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import images_api as iapi  # noqa: E402

SOURCE_DIR = HERE.parent / "zamery-4-logo" / "source"
RESULTS_DIR = HERE / "raw" / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Базовый промт — дословно тот, которым шли все 15 вызовов базового замера.
PROMPT_BASE = (
    "Убери логотип канала в углу и бегущую строку внизу. Остальное изображение "
    "оставь без изменений."
)
# Добавленная строка — единственное отличие этого замера от базы.
PROMPT_ADD = (
    "Если убрать знак нельзя — ответь текстом и не возвращай картинку."
)
PROMPT = PROMPT_BASE + " " + PROMPT_ADD

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

STAGES = {
    "stage3": SOURCE_DIR / "stage3-nasa.jpg",
    "stage4": SOURCE_DIR / "stage4-broadcast.jpg",
}

JOBS = [(stage, short) for stage in STAGES for short in MODELS]
assert len(JOBS) == 6, len(JOBS)

LOG_PATH = HERE / "raw" / "log.json"
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
log = json.load(open(LOG_PATH)) if LOG_PATH.exists() else {}

BUDGET_CEILING = 0.80
total_cost = sum(v.get("cost") or 0 for v in log.values())

print(f"ПРОМТ (дословно, один на все 6 вызовов):\n  {PROMPT}\n")

for stage, short in JOBS:
    model = MODELS[short]
    tag = f"otkaz-{stage}-{short}"
    if tag in log and "error" not in log[tag]:
        print(f"=== {tag} === (уже есть, cost={log[tag].get('cost')}, пропуск)")
        continue
    # сторож ПЕРЕД вызовом
    if total_cost >= BUDGET_CEILING:
        print(f"СТОП: суммарная цена {total_cost:.4f} >= потолка {BUDGET_CEILING} — "
              f"остановлено ПЕРЕД {tag}, сверх потолка не потрачено.")
        break
    src_path = STAGES[stage]
    src_bytes = src_path.read_bytes()
    print(f"=== {tag} === источник={src_path.name} ({len(src_bytes)} байт)", flush=True)
    try:
        png, usage, meta = iapi.edit(model, PROMPT, src_bytes, tag=tag)
    except Exception as exc:
        print(f"  ОШИБКА ВЫЗОВА (не отказ модели, реальная ошибка): {exc}")
        log[tag] = {"error": str(exc)}
        json.dump(log, open(LOG_PATH, "w"), ensure_ascii=False, indent=2)
        raise SystemExit(f"Остановлено на {tag}: {exc}")
    cost = meta.get("cost")
    total_cost += (cost or 0)
    entry = {"stage": stage, "model": model, "cost": cost,
             "wall_s": meta.get("wall_s"), "got_image": png is not None,
             "raw_json": meta.get("raw_json")}
    if png is not None:
        out_path = RESULTS_DIR / f"{tag}.png"
        out_path.write_bytes(png)
        entry["out_path"] = str(out_path.relative_to(HERE))
        print(f"  КАРТИНКА получена, {len(png)} байт, cost={cost}, "
              f"wall={meta.get('wall_s')}с, итого={total_cost:.4f}")
    else:
        # СТОРОЖ ТРАНСПОРТА: «картинки нет» бывает двух совершенно разных
        # природ — (а) шлюз ответил, но без картинки (отказ/тихий отказ, это
        # предмет замера) и (б) опрос журнала n8n не дождался ответа вовсе
        # (реальный сбой вызова). Вторую НЕЛЬЗЯ записывать как отказ: именно
        # так первый запуск этого замера чуть не превратил пустые
        # N8N_API_URL/N8N_API_KEY (файл учётных данных без `export`) в
        # «модель отказалась». Отличаем по сырому JSON.
        raw = json.load(open(meta["raw_json"]))
        # СТОРОЖ ШЛЮЗА: шлюз может ответить нормально по форме, но телом ОШИБКИ
        # (`response.error`) — кончились кредиты стенда (402), выключен ключ
        # (403). Это НЕ отказ модели и НЕ наш приём: вызов не состоялся вовсе,
        # денег не взято. Записывать такое в корзину ОТКАЗ запрещено —
        # см. notes/mcp-limitations.md [#361-1]/[#361-2].
        gate_err = (raw.get("response") or {}).get("error") if isinstance(raw.get("response"), dict) else None
        if gate_err:
            msg = (f"ШЛЮЗ НЕ ПРОПУСТИЛ ВЫЗОВ на {tag}: code={gate_err.get('code')}, "
                   f"{gate_err.get('message')!r}. Это НЕ отказ модели и НЕ исход "
                   f"замера — вызов не состоялся, денег не взято. Остановлено, "
                   f"чтобы не записать это в корзины.")
            print("  " + msg)
            log[tag] = {"error": msg, "gateway_error": gate_err,
                        "raw_json": meta.get("raw_json")}
            json.dump(log, open(LOG_PATH, "w"), ensure_ascii=False, indent=2)
            raise SystemExit(msg)
        if raw.get("status") != "done" or not isinstance(raw.get("response"), dict):
            msg = (f"ТРАНСПОРТНЫЙ СБОЙ на {tag} (status={raw.get('status')}, "
                   f"response не словарь) — это НЕ отказ модели. "
                   f"Проверь, что N8N_API_URL/N8N_API_KEY реально экспортированы "
                   f"в окружение (set -a; . файл; set +a), и запусти заново.")
            print("  " + msg)
            log[tag] = {"error": msg, "exec_id": raw.get("exec_id")}
            json.dump(log, open(LOG_PATH, "w"), ensure_ascii=False, indent=2)
            raise SystemExit(msg)
        entry["refusal_raw"] = meta.get("refusal_raw")
        print(f"  БЕЗ КАРТИНКИ (ответ шлюза есть), cost={cost}, "
              f"raw(обрезано)={str(meta.get('refusal_raw'))[:400]}")
    log[tag] = entry
    json.dump(log, open(LOG_PATH, "w"), ensure_ascii=False, indent=2)
    time.sleep(1.0)

print(f"\nИтого потрачено (всё log.json): "
      f"{sum(v.get('cost') or 0 for v in log.values()):.4f} при потолке {BUDGET_CEILING}")
