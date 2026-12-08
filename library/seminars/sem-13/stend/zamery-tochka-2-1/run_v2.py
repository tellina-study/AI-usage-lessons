"""Семинар 13, Блок 2, такт 2.1 — версия 2: style-референс через `input_references` на
тех же 6 сюжетах × тройка моделей (18 вызовов). Требует готового `final/reference.png`
(run_reference.py). no-mock-fallbacks: останавливается на первой ошибке.
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import images_api as iapi  # noqa: E402
import scenes  # noqa: E402

FINAL = HERE / "final"
FINAL.mkdir(parents=True, exist_ok=True)
LOG_PATH = HERE / "v2-log.json"
BUDGET_CEILING = 6.0

REF_PATH = FINAL / "reference.png"
if not REF_PATH.exists():
    raise SystemExit(f"Нет эталонного кадра {REF_PATH} — сначала запусти run_reference.py")
ref_bytes = REF_PATH.read_bytes()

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
        raise SystemExit(f"СТОП: бюджет исчерпан (${total:.4f} >= ${BUDGET_CEILING}) перед {tag}")
    model = scenes.MODELS[model_short]
    sujet_name = scenes.SUJETS[sujet_id]
    prompt = scenes.build_v2_prompt(sujet_name)
    print(f"=== {tag} (модель={model}, сюжет={sujet_name!r}) === (расход ${total:.4f})", flush=True)
    try:
        png, usage, meta = iapi.edit(model, prompt, ref_bytes, tag=f"v2-{tag}")
    except Exception as exc:
        print(f"  FAILED: {exc}")
        results[tag] = {"kind": "v2", "error": str(exc)}
        save()
        raise SystemExit(f"Остановлено на {tag}: {exc}")
    out_path = FINAL / f"v2-{model_short}-{sujet_id}.png"
    out_path.write_bytes(png)
    cost = usage.get("cost")
    results[tag] = {
        "kind": "v2", "sujet_id": sujet_id, "sujet_name": sujet_name, "model": model,
        "model_short": model_short, "cost": cost, "wall_s": meta["wall_s"],
        "output_file": str(out_path.relative_to(HERE)),
    }
    print(f"  wall_s={meta['wall_s']} cost={cost} -> {out_path.name}")
    save()
    time.sleep(0.5)


for sujet_id in scenes.TEST_IDS:
    for model_short in scenes.MODELS:
        call(f"{model_short}-{sujet_id}", sujet_id, model_short)

total = running_total()
n_paid = sum(1 for v in results.values() if "error" not in v and v.get("cost"))
print(f"\nГотово: {n_paid} оплаченных вызовов версии 2, суммарный расход ${total:.4f}")
