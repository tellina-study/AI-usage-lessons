"""Семинар 13, Блок 2, такт 2.3 (issue #361) — добор 2 пропущенных вызовов грида
`run_grid.py` после снятия блокера `[#361-2]` (OpenRouter `402 Insufficient credits`,
владелец пополнил баланс 2026-12-06).

Делает РОВНО 2 платных вызова, которых не хватало в `darksmall-mug` (см.
`README.md` "Бюджет" и `final/summary_tochka23.json`), той же методикой, тем же
промптом и тем же эталоном эмблемы, что `run_grid.py` — не трогает остальные 10
уже сделанных и оплаченных ячеек грида. `raw/results_tochka23.json` из прошлого
прогона недоступен в этом checkout (в `.gitignore`), поэтому этот скрипт работает
НЕ резюмированием `run_grid.py`, а отдельным явным списком `TODO_CALLS` — ровно
двух пропущенных тегов.
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "zamery-2"))
import images_api as iapi  # noqa: E402

RAW = HERE / "raw"
RAW.mkdir(parents=True, exist_ok=True)
FINAL = HERE / "final"

BUDGET_CEILING = 3.00
ALREADY_SPENT = 0.8111  # 10 успешных вызовов прошлого прогона (README.md "Бюджет")

# Тот же промпт, слово в слово, что SCENARIOS["darksmall-mug"] в run_grid.py.
DARKSMALL_MUG_PROMPT = (
    "Нарисуй фотореалистичную сцену: белая керамическая кружка стоит на тёмном "
    "столе на тёмном фоне, на боковой поверхности кружки нанесена эмблема "
    "небольшого размера, огибающая изгиб кружки (естественная перспектива "
    "предмета), сохранив форму и цвета эмблемы ТОЧНО без изменений. Больше "
    "ничего на кружке и в кадре не добавляй."
)

TODO_CALLS = [
    ("t23-darksmall-mug-gemini31flash", "google/gemini-3.1-flash-image"),
    ("t23-darksmall-mug-gpt54img2", "openai/gpt-5.4-image-2"),
]

results_path = RAW / "results_dobor.json"
results = json.load(open(results_path)) if results_path.exists() else {}


def running_total():
    return ALREADY_SPENT + sum(v.get("cost") or 0.0 for v in results.values() if "error" not in v)


def save():
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


emblem_bytes = (HERE.parent / "zamery-5" / "final" / "t4-emblem.png").read_bytes()

for tag, model in TODO_CALLS:
    if tag in results and "error" not in results[tag]:
        print(f"=== {tag} === (уже есть, пропуск)")
        continue
    total = running_total()
    if total >= BUDGET_CEILING:
        raise SystemExit(f"СТОП: бюджет исчерпан (${total:.4f} >= ${BUDGET_CEILING}) перед {tag}")
    print(f"=== {tag} === (текущий расход ${total:.4f})", flush=True)
    try:
        png, usage, meta = iapi.edit(model, DARKSMALL_MUG_PROMPT, emblem_bytes, tag=f"edit-{tag}")
    except Exception as exc:
        print(f"  FAILED: {exc}")
        results[tag] = {"kind": "edit", "error": str(exc)}
        save()
        raise SystemExit(f"Остановлено на {tag}: {exc}")
    out_path = FINAL / f"{tag}.png"
    out_path.write_bytes(png)
    cost = usage.get("cost")
    results[tag] = {"kind": "edit", "model": model, "cost": cost, "wall_s": meta["wall_s"],
                     "output_file": str(out_path.relative_to(HERE))}
    print(f"  wall_s={meta['wall_s']} cost={cost} -> {out_path.name}")
    save()
    time.sleep(0.5)

total = running_total()
n_paid = sum(1 for v in results.values() if "error" not in v and v.get("cost"))
print(f"\nГотово: {n_paid} новых оплаченных вызовов (добор), суммарный расход курса "
      f"${total:.4f} (потолок ${BUDGET_CEILING})")
print(f"{results_path} — лог добора; картинки — {FINAL}/*.png")
