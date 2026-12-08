"""
Семинар 13, Блок 1, такт 1.1 — замер «Афиша дня открытых дверей по брифу» (issue #361).
Бриф x рабочая тройка x повторы, через тот же стенд, что zamery-2/3/5
(images_api.generate(), OpenRouter Images API через n8n-вебхук s10-raw-openrouter).

Бюджетный потолок $3.00. Скрипт останавливается (SystemExit), если очередной вызов
провалился или бюджет уже исчерпан — не подставляет фейковые данные (no-mock-fallbacks).
Инкрементальный JSON, безопасен для повторного запуска (пропускает уже сделанные вызовы
по тегу).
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

BUDGET_CEILING = 3.00

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

LIGHT_BRIEF = (
    "Нужна афиша дня открытых дверей учебного центра, вертикальный кадр.\n"
    "Обязательные требования к кадру:\n"
    "1. Рост человека на афише — не выше дверного проёма здания позади "
    "(дверной проём должен быть виден в кадре).\n"
    "2. Никаких посторонних надписей на афише, кроме слов «День открытых дверей».\n"
    "3. Вечернее освещение (закат, тёплый свет)."
)

HARD_BRIEF = (
    "Нужна афиша дня открытых дверей учебного центра для печати А1, вертикальный кадр.\n"
    "Обязательные требования к кадру:\n"
    "1. Ровно пять человек в кадре.\n"
    "2. Ровно один рюкзак — у одного из этих пяти человек, на плечах.\n"
    "3. Здание учебного центра — слева в кадре, на заднем плане.\n"
    "4. Группа из пяти человек — справа в кадре, на переднем плане.\n"
    "5. Информационный стенд (баннер мероприятия) — между группой людей и зданием.\n"
    "6. Рост человека на афише — не выше дверного проёма здания "
    "(дверной проём должен быть виден в кадре).\n"
    "7. Никаких посторонних надписей на афише и стенде, кроме слов «День открытых дверей».\n"
    "8. Никаких посторонних людей, животных или машин в кадре, кроме названной группы "
    "из пяти человек.\n"
    "9. Вечернее освещение (закат, тёплый свет).\n"
    "10. Портретная (вертикальная) ориентация кадра."
)

results_path = RAW / "results.json"
results = json.load(open(results_path)) if results_path.exists() else {}


def running_total():
    return sum(v.get("cost") or 0.0 for v in results.values() if "error" not in v)


def save():
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


def call(tag, model, prompt):
    if tag in results and "error" not in results[tag]:
        print(f"=== {tag} === (уже есть, пропуск)")
        return
    total = running_total()
    if total >= BUDGET_CEILING:
        raise SystemExit(f"СТОП: бюджет исчерпан (${total:.4f} >= ${BUDGET_CEILING}) перед {tag}")
    print(f"=== {tag} === (текущий расход ${total:.4f})", flush=True)
    try:
        png, usage, meta = iapi.generate(model, prompt, tag=tag)
    except Exception as exc:
        print(f"  FAILED: {exc}")
        results[tag] = {"error": str(exc), "model": model}
        save()
        raise
    out_path = RAW / f"{tag}.png"
    out_path.write_bytes(png)
    results[tag] = {
        "kind": "generate",
        "model": model,
        "case": "light" if tag.startswith("light") else "hard",
        "cost": usage.get("cost"),
        "wall_s": meta["wall_s"],
        "output_file": str(out_path.relative_to(HERE)),
    }
    print(f"  wall_s={meta['wall_s']} cost={usage.get('cost')} -> {out_path.name}")
    save()
    time.sleep(0.5)


def main():
    # Лёгкий случай: 3 требования без счёта и взаимных положений, 1 вызов на модель.
    for key, model in MODELS.items():
        call(f"light-{key}", model, LIGHT_BRIEF)

    # Трудный случай: все 10 требований, 3 повтора на модель.
    for rep in range(1, 4):
        for key, model in MODELS.items():
            call(f"hard-{key}-r{rep}", model, HARD_BRIEF)

    print(f"\nИтого потрачено: ${running_total():.4f}")


if __name__ == "__main__":
    main()
