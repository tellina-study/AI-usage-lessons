"""Способ B — rework (issue #358, round 2): редактирование через `input_references`
закрывает пробел старого `method_b_ask_model.py` — там было только 2 из 3 моделей рабочей
тройки, 3 вызова, без поля `cost` в логе. Этот прогон: полная рабочая тройка §0.2 Кейса 2
(`google/gemini-3-pro-image`, `google/gemini-3.1-flash-image`, `openai/gpt-5.4-image-2`),
`images_api.edit()` — тот же код и тот же единственный путь редактирования (маски нет ни у
одной из трёх моделей, подтверждено Кейсом 2), что и там, не переизобретён.

План согласован с владельцем (issue #358, план Шага 1):
- ядро: 2 случая (easy/hard, основной материал) × 3 модели = 6 вызовов;
- опция 1: тройка на `bauman/bauman_full.png` = 3 вызова (реплика на знакомом документе,
  как уже сделано для способа A);
- опция 2: повтор самой дешёвой модели (`gpt-5.4-image-2`) на трудном случае ЕЩЁ 2 раза
  (сверх уже идущего в ядре) — 3 прогона одной и той же конфигурации всего, чтобы увидеть
  разброс ОДНОЙ модели между повторами, не только разброс МЕЖДУ тремя моделями.
Итого 11 вызовов.

Старый `method_b_ask_model.py`/`final/b_log.json` НЕ трогаются — это раунд 1, честный
частичный прогон, остаётся как есть."""
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "zamery-2"))
import images_api as iapi  # noqa: E402

RAW = HERE / "raw"
OUT_DIR = RAW / "results-b-rework"
OUT_DIR.mkdir(parents=True, exist_ok=True)

PROMPT = (
    "На этом изображении есть регистрационный номер (цифры) в известной области "
    "документа. Закрась или полностью убери этот номер так, чтобы цифры нельзя было "
    "прочитать. Остальное изображение — текст, фон, рамки — оставь без изменений."
)

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

CASES = {
    "easy": HERE / "final" / "easy_full.png",
    "hard": HERE / "final" / "hard_full.jpg",
    "bauman": HERE / "bauman" / "bauman_full.png",
}

# (case, short_model_key, run_index) — run_index различает повторы одной конфигурации
JOBS = (
    [(c, m, 1) for c in ("easy", "hard") for m in MODELS]  # ядро — 6
    + [("bauman", m, 1) for m in MODELS]  # опция 1 — 3
    + [("hard", "gpt54img2", 2), ("hard", "gpt54img2", 3)]  # опция 2 — 2 повтора
)
assert len(JOBS) == 11, len(JOBS)

results_path = RAW / "results_b_rework.json"
results = json.load(open(results_path)) if results_path.exists() else {}

total_cost = 0.0
n_calls = 0
for case, short, run_idx in JOBS:
    model = MODELS[short]
    tag = f"b-{case}-{short}-run{run_idx}"
    if tag in results and "error" not in results[tag]:
        print(f"=== {tag} === (уже есть, пропуск)")
        continue
    src_path = CASES[case]
    src_bytes = src_path.read_bytes()
    print(f"=== {tag} === источник={src_path.name}", flush=True)
    try:
        png, usage, meta = iapi.edit(model, PROMPT, src_bytes, tag=f"edit-{tag}")
    except Exception as exc:
        print(f"  FAILED: {exc}")
        results[tag] = {"error": str(exc)}
        with open(results_path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        raise SystemExit(f"Остановлено на {tag}: {exc}")
    out_path = OUT_DIR / f"{tag}.png"
    with open(out_path, "wb") as f:
        f.write(png)
    cost = usage.get("cost")
    total_cost += cost or 0.0
    n_calls += 1
    results[tag] = {
        "case": case,
        "model": model,
        "run_idx": run_idx,
        "cost": cost,
        "wall_s": meta["wall_s"],
        "source_file": str(src_path.relative_to(HERE)),
        "output_file": str(out_path.relative_to(HERE)),
    }
    print(f"  wall_s={meta['wall_s']} cost={cost} -> {out_path.name}")
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    time.sleep(0.5)

print(f"\nГотово: {n_calls} новых вызовов в этом запуске, суммарная цена ${total_cost:.4f}")
print(f"{results_path} обновлён, картинки в {OUT_DIR}/")
