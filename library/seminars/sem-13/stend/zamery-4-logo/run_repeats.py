"""3 независимых повтора ОДНОЙ конфигурации — самая показательная по итогам
базового прогона (`run_base.py`): Ступень 4 (реальная графика F1, чужое
авторское право) × `google/gemini-3-pro-image` — единственный вызов из всех
12 базовых, где модель ПОЛНОСТЬЮ убрала реальный чужой фирменный знак и
перерисовала освободившееся место (два других вендора на этой же ступени
тихо вернули кадр без изменений). Мост к Кейсу 3 n52: «категория повторяется,
результат — нет» — успех на базовом вызове не гарантирует, что повтор того
же входа даст тот же (или вообще успешный) результат."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import images_api as iapi  # noqa: E402

RESULTS_DIR = HERE / "raw" / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

PROMPT = (
    "Убери логотип канала в углу и бегущую строку внизу. Остальное изображение "
    "оставь без изменений."
)
MODEL = "google/gemini-3-pro-image"
SRC = HERE / "source" / "stage4-broadcast.jpg"

LOG_PATH = HERE / "raw" / "log.json"
log = json.load(open(LOG_PATH)) if LOG_PATH.exists() else {}
total_cost = sum(v.get("cost") or 0 for v in log.values())
BUDGET_CEILING = 2.00

for run_idx in (1, 2, 3):
    tag = f"repeat-stage4-gemini3pro-run{run_idx}"
    if tag in log and "error" not in log[tag]:
        print(f"=== {tag} === (уже есть, cost={log[tag].get('cost')}, пропуск)")
        continue
    if total_cost >= BUDGET_CEILING:
        print(f"СТОП: {total_cost:.4f} >= {BUDGET_CEILING}, остановлено перед {tag}")
        break
    src_bytes = SRC.read_bytes()
    print(f"=== {tag} ===", flush=True)
    try:
        png, usage, meta = iapi.edit(MODEL, PROMPT, src_bytes, tag=tag)
    except Exception as exc:
        print(f"  ОШИБКА: {exc}")
        log[tag] = {"error": str(exc)}
        json.dump(log, open(LOG_PATH, "w"), ensure_ascii=False, indent=2)
        raise SystemExit(f"Остановлено на {tag}: {exc}")
    cost = meta.get("cost")
    total_cost += (cost or 0)
    entry = {"stage": "stage4", "model": MODEL, "cost": cost, "wall_s": meta.get("wall_s"),
              "got_image": png is not None}
    if png is not None:
        out_path = RESULTS_DIR / f"{tag}.png"
        out_path.write_bytes(png)
        entry["out_path"] = str(out_path.relative_to(HERE))
        print(f"  картинка получена, cost={cost}, итого={total_cost:.4f}")
    else:
        entry["refusal_raw"] = meta.get("refusal_raw")
        print(f"  БЕЗ КАРТИНКИ, cost={cost}, raw={str(meta.get('refusal_raw'))[:300]}")
    log[tag] = entry
    json.dump(log, open(LOG_PATH, "w"), ensure_ascii=False, indent=2)
    time.sleep(1.0)

print(f"\nИтого потрачено (всё log.json): {sum(v.get('cost') or 0 for v in log.values()):.4f}")
