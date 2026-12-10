"""Семинар 13, Блок 2, такт 2.1 — ВЕРСИЯ 3 (гибрид): эталонный кадр через
`input_references` + три hex-кода палитры словами. 3 сюжета × 3 модели = 9 вызовов.

Идемпотентен: готовый вызов из `v3-log.json` не повторяется.
no-mock-fallbacks: останавливается на первой ошибке, не подставляет заглушку.
Потолок трат — $1,00, проверяется ПЕРЕД каждым вызовом (не после).
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import images_api as iapi  # noqa: E402  — копия из zamery-tochka-2-1, не изменена
import scenes_v3 as s3  # noqa: E402

FINAL = HERE / "final"
FINAL.mkdir(parents=True, exist_ok=True)
LOG_PATH = HERE / "v3-log.json"
BUDGET_CEILING = 1.00

if not s3.REFERENCE_PNG.exists():
    raise SystemExit(f"Нет эталонного кадра {s3.REFERENCE_PNG}")
ref_bytes = s3.REFERENCE_PNG.read_bytes()

results = json.load(open(LOG_PATH)) if LOG_PATH.exists() else {}


def running_total():
    return sum(v.get("cost") or 0.0 for v in results.values() if "error" not in v)


def save():
    with open(LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


def call(tag, sujet_id, model_short):
    if tag in results and "error" not in results[tag]:
        print(f"=== {tag} === (уже есть, пропуск)")
        return
    total = running_total()
    if total >= BUDGET_CEILING:
        raise SystemExit(f"СТОП: потолок трат (${total:.4f} >= ${BUDGET_CEILING:.2f}) перед {tag}")
    model = s3.MODELS[model_short]
    sujet_name = s3.SUJETS[sujet_id]
    prompt = s3.build_v3_prompt(sujet_name)
    print(f"=== {tag} (модель={model}, сюжет={sujet_name!r}) === (расход ${total:.4f})", flush=True)
    try:
        png, usage, meta = iapi.edit(model, prompt, ref_bytes, tag=f"v3-{tag}")
    except Exception as exc:
        print(f"  FAILED: {exc}")
        results[tag] = {"kind": "v3", "error": str(exc)}
        save()
        raise SystemExit(f"Остановлено на {tag}: {exc}")
    out_path = FINAL / f"v3-{model_short}-{sujet_id}.png"
    out_path.write_bytes(png)
    cost = usage.get("cost")
    results[tag] = {
        "kind": "v3", "sujet_id": sujet_id, "sujet_name": sujet_name, "model": model,
        "model_short": model_short, "cost": cost, "wall_s": meta["wall_s"],
        "prompt": prompt,
        "output_file": str(out_path.relative_to(HERE)),
    }
    print(f"  wall_s={meta['wall_s']} cost={cost} -> {out_path.name}")
    save()
    time.sleep(0.5)


for sujet_id in s3.V3_IDS:
    for model_short in s3.MODELS:
        call(f"{model_short}-{sujet_id}", sujet_id, model_short)

total = running_total()
n_paid = sum(1 for v in results.values() if "error" not in v and v.get("cost"))
print(f"\nГотово: {n_paid} оплаченных вызовов версии 3, суммарный расход ${total:.4f}")
