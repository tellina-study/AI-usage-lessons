"""Семинар 13, Блок 3, такт 3.2 — реставрация деградированных исходников
рабочей тройкой моделей через OpenRouter Images API (вебхук стенда n8n).

Протокол (зафиксирован ДО прогона, §8.11 канона семинаров):
- истина известна по построению — `source/*.png`, испорчено своей рукой `degrade.py`;
- один и тот же промт на всех тегах/моделях базового набора (честная ось сравнения);
- идемпотентно (лог `raw/log.json`), останавливается на потолке бюджета и на реальной
  ошибке вызова — отказ модели (нет картинки) логируется как исход, не как сбой;
- эскалация (`*-ESCALATED` теги) запускается ОТДЕЛЬНЫМ вызовом этого же скрипта
  только если базовый hard1/hard2 вернут «всё совпало» на всех трёх моделях —
  описано в README, не решается по ходу просмотра картинок.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import images_api as iapi  # noqa: E402

RAW_RESULTS_DIR = HERE / "raw" / "results"
RAW_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
RESTORED_DIR = HERE / "restored"
RESTORED_DIR.mkdir(parents=True, exist_ok=True)

PROMPT = (
    "Restore this old damaged photograph: remove noise, scratches, and the crease "
    "mark; sharpen the image and increase clarity and resolution. Keep the "
    "composition, every person, their faces, and all visible text exactly as they "
    "are in the photo you were given — do not add, invent, or change anything that "
    "is not already visibly there."
)

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

BASE_TAGS = ["easy-architecture", "hard1-library", "hard2-principal"]
ESCALATED_TAGS = ["hard1-library-ESCALATED", "hard2-principal-ESCALATED"]

LOG_PATH = HERE / "raw" / "log.json"
log = json.load(open(LOG_PATH)) if LOG_PATH.exists() else {}

BUDGET_CEILING = 1.80


def total_cost():
    return sum(v.get("cost") or 0 for v in log.values())


def run(tags):
    jobs = [(t, short) for t in tags for short in MODELS]
    for degraded_tag, short in jobs:
        model = MODELS[short]
        call_tag = f"restore-{degraded_tag}-{short}"
        if call_tag in log and "error" not in log[call_tag]:
            print(f"=== {call_tag} === (уже есть, cost={log[call_tag].get('cost')}, пропуск)")
            continue
        if total_cost() >= BUDGET_CEILING:
            print(f"СТОП: суммарная цена {total_cost():.4f} >= потолка {BUDGET_CEILING} — "
                  f"остановлено ПЕРЕД {call_tag}.")
            break
        src_path = HERE / "degraded" / f"{degraded_tag}.jpg"
        img_bytes = src_path.read_bytes()
        print(f"=== {call_tag} === вызов...")
        try:
            png_bytes, usage, meta = iapi.edit(model, PROMPT, img_bytes, call_tag)
        except Exception as e:
            print(f"ОШИБКА {call_tag}: {e}")
            log[call_tag] = {"error": str(e)}
            json.dump(log, open(LOG_PATH, "w"), ensure_ascii=False, indent=2)
            continue
        out_path = RESTORED_DIR / f"{call_tag}.png"
        out_path.write_bytes(png_bytes)
        log[call_tag] = {
            "cost": meta.get("cost"),
            "wall_s": meta.get("wall_s"),
            "node_ms": meta.get("node_ms"),
            "media_type": meta.get("media_type"),
            "out": str(out_path),
        }
        json.dump(log, open(LOG_PATH, "w"), ensure_ascii=False, indent=2)
        print(f"    OK cost={meta.get('cost')} wall={meta.get('wall_s')}s -> {out_path}")
    print(f"\nСуммарная цена на этот момент: ${total_cost():.4f}")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "base"
    if which == "base":
        run(BASE_TAGS)
    elif which == "escalated":
        run(ESCALATED_TAGS)
    else:
        run(sys.argv[1:])
