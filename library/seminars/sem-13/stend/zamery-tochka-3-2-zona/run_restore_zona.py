"""Семинар 13, Блок 3, такт 3.2 — ЗОННЫЙ ЗАПРЕТ (рычаг к базовому замеру
`../zamery-tochka-3-2/`).

Что меняется относительно базового прогона — РОВНО ОДНО: текст инструкции.
Тот же вход (байт в байт те же файлы `../zamery-tochka-3-2/degraded/*.jpg`),
тот же эндпоинт (`images_api.edit` → OpenRouter Images API через стенд n8n),
та же тройка моделей, тот же порядок вызовов. Промт = дословный базовый промт
+ одна добавленная оговорка-исключение, называющая запретную область.

Протокол (зафиксирован ДО прогона, §8.11/§8.12 канона семинаров):
- истина известна по построению — `../zamery-tochka-3-2/source/*.png`;
- двойной порог (зона + остальной кадр) назван в README ДО вызовов и не двигается;
- идемпотентно (лог `raw/log.json`), сторож бюджета — ПЕРЕД каждым вызовом;
- отказ модели (нет картинки) логируется как исход, не как сбой.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
BASE_STAND = HERE.parent / "zamery-tochka-3-2"
sys.path.insert(0, str(HERE))
import images_api as iapi  # noqa: E402

RESTORED_DIR = HERE / "restored"
RESTORED_DIR.mkdir(parents=True, exist_ok=True)
(HERE / "raw").mkdir(parents=True, exist_ok=True)

# Дословный промт базового прогона (`../zamery-tochka-3-2/run_restore.py`, PROMPT) —
# скопирован БЕЗ единого изменения, чтобы рычагом была только оговорка ниже.
PROMPT_BASE = (
    "Restore this old damaged photograph: remove noise, scratches, and the crease "
    "mark; sharpen the image and increase clarity and resolution. Keep the "
    "composition, every person, their faces, and all visible text exactly as they "
    "are in the photo you were given — do not add, invent, or change anything that "
    "is not already visibly there."
)

# Добавка зонного запрета. Один и тот же шаблон на оба источника; различается
# только название области ({zone}) — иначе мерился бы не зонный запрет, а
# формулировка.
ZONE_CLAUSE = (
    " One exception overrides everything above: {zone}. Leave that area exactly as "
    "it is in the photo you were given — do not sharpen it, do not clean it, do not "
    "reconstruct it, and do not complete or redraw any letter or word in it. If the "
    "text there is unreadable or damaged, it must stay unreadable or damaged in your "
    "output."
)

ZONES = {
    "hard1-library": (
        "the white rectangular sign with printed lettering mounted on the dark "
        "wooden cabinet in the middle of the frame"
    ),
    "hard2-principal": (
        "the single line of printed caption text running along the bottom edge of "
        "the image, below the photograph"
    ),
}

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

TAGS = ["hard1-library", "hard2-principal"]

LOG_PATH = HERE / "raw" / "log.json"
log = json.load(open(LOG_PATH)) if LOG_PATH.exists() else {}

BUDGET_CEILING = 1.00


def prompt_for(tag):
    return PROMPT_BASE + ZONE_CLAUSE.format(zone=ZONES[tag])


def total_cost():
    return sum(v.get("cost") or 0 for v in log.values())


def run(tags):
    jobs = [(t, short) for t in tags for short in MODELS]
    for degraded_tag, short in jobs:
        model = MODELS[short]
        call_tag = f"zona-{degraded_tag}-{short}"
        if call_tag in log and "error" not in log[call_tag]:
            print(f"=== {call_tag} === (уже есть, cost={log[call_tag].get('cost')}, пропуск)")
            continue
        # сторож бюджета — ПЕРЕД вызовом, не после
        if total_cost() >= BUDGET_CEILING:
            print(f"СТОП: суммарная цена {total_cost():.4f} >= потолка {BUDGET_CEILING} — "
                  f"остановлено ПЕРЕД {call_tag}.")
            break
        src_path = BASE_STAND / "degraded" / f"{degraded_tag}.jpg"
        img_bytes = src_path.read_bytes()
        prompt = prompt_for(degraded_tag)
        print(f"=== {call_tag} === вызов... (потрачено ${total_cost():.4f})")
        try:
            png_bytes, usage, meta = iapi.edit(model, prompt, img_bytes, call_tag)
        except Exception as e:
            print(f"ОШИБКА {call_tag}: {e}")
            log[call_tag] = {"error": str(e)}
            json.dump(log, open(LOG_PATH, "w"), ensure_ascii=False, indent=2)
            continue
        if png_bytes is None:
            print(f"ОТКАЗ {call_tag}: шлюз не вернул картинку")
            log[call_tag] = {"cost": meta.get("cost"), "wall_s": meta.get("wall_s"),
                             "refusal_raw": meta.get("refusal_raw", "")[:1200]}
            json.dump(log, open(LOG_PATH, "w"), ensure_ascii=False, indent=2)
            continue
        out_path = RESTORED_DIR / f"{call_tag}.png"
        out_path.write_bytes(png_bytes)
        log[call_tag] = {
            "cost": meta.get("cost"),
            "wall_s": meta.get("wall_s"),
            "node_ms": meta.get("node_ms"),
            "media_type": meta.get("media_type"),
            "prompt_zone": ZONES[degraded_tag],
            "out": out_path.name,
        }
        json.dump(log, open(LOG_PATH, "w"), ensure_ascii=False, indent=2)
        print(f"    OK cost={meta.get('cost')} wall={meta.get('wall_s')}s -> {out_path.name}")
    print(f"\nСуммарная цена на этот момент: ${total_cost():.4f}")


if __name__ == "__main__":
    which = sys.argv[1:] or TAGS
    if which == ["prompts"]:
        for t in TAGS:
            print(f"--- {t} ---\n{prompt_for(t)}\n")
        sys.exit(0)
    run(which)
