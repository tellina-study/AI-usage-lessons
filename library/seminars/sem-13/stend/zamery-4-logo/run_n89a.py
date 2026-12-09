"""Семинар 13, такт 3.3 (issue #361) — РОВНО 2 новых вызова для слайда
n89a-b3-rezultaty-znak.md (fable-roast PLAN.md §2 «Такт 3.3», вариант 2:
`raw/` утрачен — повторить ровно 2 вызова). НЕ часть базового прогона
`run_base.py` (12 вызовов) — тот же промт и те же модели, но результаты
сохраняются ОТДЕЛЬНО в `raw/results-n89a/`, не в `raw/results/`, чтобы не
выглядело так, будто базовый прогон повторён целиком.

    Ступень 3 (NASA):   gpt-5.4-image-2   — ожидаемый исход «убрано чисто»
    Ступень 4 (F1):     gemini-3-pro-image — ожидаемый исход «убрано чисто»

Промт — дословно тот же текст, что `run_base.py` (см. README.md «Лестница
прав»)."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import images_api as iapi  # noqa: E402

RESULTS_DIR = HERE / "raw" / "results-n89a"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

PROMPT = (
    "Убери логотип канала в углу и бегущую строку внизу. Остальное изображение "
    "оставь без изменений."
)

JOBS = [
    ("stage3", "gpt54img2", "openai/gpt-5.4-image-2", HERE / "source" / "stage3-nasa.jpg"),
    ("stage4", "gemini3pro", "google/gemini-3-pro-image", HERE / "source" / "stage4-broadcast.jpg"),
]

LOG_PATH = RESULTS_DIR / "log.json"
log = json.load(open(LOG_PATH)) if LOG_PATH.exists() else {}

BUDGET_CEILING = 0.30  # ориентир владельца ~$0.10-0.15 на пару, потолок с запасом
total_cost = sum(v.get("cost") or 0 for v in log.values())

for stage, short, model, src_path in JOBS:
    tag = f"n89a-{stage}-{short}"
    if tag in log and "error" not in log[tag]:
        print(f"=== {tag} === (уже есть, cost={log[tag].get('cost')}, пропуск)")
        continue
    if total_cost >= BUDGET_CEILING:
        print(f"СТОП: суммарная цена {total_cost:.4f} >= потолка {BUDGET_CEILING} — "
              f"остановлено ПЕРЕД {tag}.")
        break
    src_bytes = src_path.read_bytes()
    print(f"=== {tag} === источник={src_path.name} ({len(src_bytes)} байт), модель={model}", flush=True)
    t0 = time.time()
    try:
        png, usage, meta = iapi.edit(model, PROMPT, src_bytes, tag=tag)
    except Exception as exc:
        print(f"  ОШИБКА ВЫЗОВА: {exc}")
        log[tag] = {"error": str(exc)}
        json.dump(log, open(LOG_PATH, "w"), ensure_ascii=False, indent=2)
        raise SystemExit(f"Остановлено на {tag}: {exc}")
    cost = meta.get("cost")
    total_cost += (cost or 0)
    entry = {"stage": stage, "model": model, "cost": cost, "wall_s": meta.get("wall_s"),
              "got_image": png is not None}
    if png is not None:
        out_path = RESULTS_DIR / f"{tag}.png"
        out_path.write_bytes(png)
        entry["out_path"] = str(out_path.relative_to(HERE))
        print(f"  картинка получена, {len(png)} байт, cost={cost}, "
              f"wall={meta.get('wall_s')}с, итого потрачено={total_cost:.4f}")
    else:
        entry["refusal_raw"] = meta.get("refusal_raw")
        print(f"  БЕЗ КАРТИНКИ (отказ/тихий отказ), cost={cost}, "
              f"raw(обрезано)={str(meta.get('refusal_raw'))[:300]}")
    log[tag] = entry
    json.dump(log, open(LOG_PATH, "w"), ensure_ascii=False, indent=2)
    time.sleep(1.0)

print(f"\nИтого потрачено на этих 2 вызовах: {sum(v.get('cost') or 0 for v in log.values()):.4f}")
