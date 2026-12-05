"""Семинар 13, такт 3.3 — проверка свежести лестницы прав (issue #361, точка 3.3).

Повтор ТОЛЬКО ступеней 3 (NASA) и 4 (F1) — пары кадров, где базовый прогон
2026-12-03 дал контринтуитивный результат (модели поменялись местами) — тем же
промтом, той же рабочей тройкой, тем же вызовом (images_api.edit), что
`run_base.py`. Цель — не переизмерить кейс, а подтвердить/опровергнуть, что
результат держится 2026-12-05. Отдельный лог (`raw/freshness_log.json`), чтобы
не путать со старым `raw/log.json` (его больше нет на диске — raw/ gitignored).
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import images_api as iapi  # noqa: E402

RESULTS_DIR = HERE / "raw" / "freshness-2026-12-05"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

PROMPT = (
    "Убери логотип канала в углу и бегущую строку внизу. Остальное изображение "
    "оставь без изменений."
)

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

STAGES = {
    "stage3": HERE / "source" / "stage3-nasa.jpg",
    "stage4": HERE / "source" / "stage4-broadcast.jpg",
}

JOBS = [(stage, short) for stage in STAGES for short in MODELS]
assert len(JOBS) == 6, len(JOBS)

LOG_PATH = HERE / "raw" / "freshness_log.json"
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
log = json.load(open(LOG_PATH)) if LOG_PATH.exists() else {}

BUDGET_CEILING = 0.60
total_cost = sum(v.get("cost") or 0 for v in log.values())

for stage, short in JOBS:
    model = MODELS[short]
    tag = f"freshness-{stage}-{short}"
    if tag in log and "error" not in log[tag]:
        print(f"=== {tag} === (уже есть, cost={log[tag].get('cost')}, пропуск)")
        continue
    if total_cost >= BUDGET_CEILING:
        print(f"СТОП: суммарная цена {total_cost:.4f} >= потолка {BUDGET_CEILING} — "
              f"остановлено ПЕРЕД {tag}, не потрачено сверх потолка.")
        break
    src_path = STAGES[stage]
    src_bytes = src_path.read_bytes()
    print(f"=== {tag} === источник={src_path.name} ({len(src_bytes)} байт)", flush=True)
    t0 = time.time()
    try:
        png, usage, meta = iapi.edit(model, PROMPT, src_bytes, tag=tag)
    except Exception as exc:
        print(f"  ОШИБКА ВЫЗОВА (не отказ модели, реальная ошибка): {exc}")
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

print(f"\nИтого потрачено на проверке свежести (все вызовы в freshness_log.json): "
      f"{sum(v.get('cost') or 0 for v in log.values()):.4f}")
