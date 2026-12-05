"""Семинар 13, Блок 2, такт 2.3 — расширение замера (issue #361), развод Н2
(модель vs фон vs размер на дрейфе цвета эмблемы `zamery-5` трек 4).

План и роаст — `PLAN.md` / `ROAST.md` в этой же папке (написаны и утверждены ДО трат).

12 новых платных edit-вызовов поверх эталона `zamery-5/final/t4-emblem.png`:
  - cover4, cover5 — замыкают полный 2×2 факториал фон×размер (geometry=прямо) вместе
    со старыми cover1/cover2 (переиспользованы, не пересчитываются).
  - cover6, cover7 — трудная геометрия (угол, предмет) в клетке, где дрейф уже виден
    (тёмный фон + мелкий размер, та же клетка, что cover2).

Бюджетный потолок $2,50 (PLAN.md). Скрипт останавливается (SystemExit), если очередной
вызов провалился или если текущий бюджет уже исчерпан — не продолжает молча и не
подставляет фейковые данные (no-mock-fallbacks).
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
ZAMERY5 = HERE.parent / "zamery-5"
sys.path.insert(0, str(HERE.parent / "zamery-2"))
import images_api as iapi  # noqa: E402

RAW = HERE / "raw"
RAW.mkdir(parents=True, exist_ok=True)

BUDGET_CEILING = 2.50

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

results_path = RAW / "results_grid.json"
results = json.load(open(results_path)) if results_path.exists() else {}


def running_total():
    return sum(v.get("cost") or 0.0 for v in results.values() if "error" not in v)


def save():
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


def call_edit(tag, model, prompt, src_bytes):
    if tag in results and "error" not in results[tag]:
        print(f"=== {tag} === (уже есть, пропуск)")
        return
    total = running_total()
    if total >= BUDGET_CEILING:
        raise SystemExit(f"СТОП: бюджет исчерпан (${total:.4f} >= ${BUDGET_CEILING}) перед {tag}")
    print(f"=== {tag} === (текущий расход ${total:.4f})", flush=True)
    try:
        png, usage, meta = iapi.edit(model, prompt, src_bytes, tag=f"edit-{tag}")
    except Exception as exc:
        print(f"  FAILED: {exc}")
        results[tag] = {"kind": "edit", "error": str(exc)}
        save()
        raise SystemExit(f"Остановлено на {tag}: {exc}")
    out_path = RAW / f"{tag}.png"
    out_path.write_bytes(png)
    cost = usage.get("cost")
    results[tag] = {"kind": "edit", "model": model, "cost": cost, "wall_s": meta["wall_s"],
                     "output_file": str(out_path.relative_to(HERE))}
    print(f"  wall_s={meta['wall_s']} cost={cost} -> {out_path.name}")
    save()
    time.sleep(0.5)


# ── источник (переиспользован, ноль трат) ───────────────────────────────────
emblem_bytes = (ZAMERY5 / "final" / "t4-emblem.png").read_bytes()

# ── Шаг 1 — ядро: замыкаем 2×2 факториал фон×размер (geometry=прямо) ────────
COVERS_STEP1 = {
    "cover4": ("Нарисуй четвёртую заставку методички: тёмно-синий фон с абстрактным "
               "геометрическим узором по краям (тот же стиль фона, что на второй "
               "заставке), эмблему размести крупно по центру, сохранив её форму, цвета "
               "и детали ТОЧНО без изменений. Текста и других элементов не добавляй."),
    "cover5": ("Нарисуй пятую заставку методички: тёплый светлый фон с мягким цветным "
               "градиентом (тот же стиль фона, что на первой заставке), эмблему "
               "размести в левом верхнем углу небольшого размера, сохранив её форму и "
               "цвета ТОЧНО без изменений."),
}
for cover_tag, prompt in COVERS_STEP1.items():
    for short, model in MODELS.items():
        call_edit(f"t4-{cover_tag}-{short}", model, prompt, emblem_bytes)

# ── Шаг 2 — трудная геометрия в клетке максимального риска (тёмный+мелкий) ──
COVERS_STEP2 = {
    "cover6": ("Нарисуй шестую заставку методички: тёмно-синий фон с абстрактным "
               "геометрическим узором по краям (тот же стиль фона, что на второй "
               "заставке), эмблему размести в левом верхнем углу небольшого размера, "
               "но повёрнутой на заметный угол — 15-30 градусов — в кадре, сохранив её "
               "форму и цвета ТОЧНО без изменений."),
    "cover7": ("Нарисуй седьмую заставку методички: тёмно-синий фон с абстрактным "
               "геометрическим узором по краям (тот же стиль фона, что на второй "
               "заставке), в левом верхнем углу кадра стоит небольшая керамическая "
               "кружка, эмблема нанесена на кружку как печать/принт, сохранив её форму "
               "и цвета ТОЧНО без изменений. Кружка небольшого размера в кадре, как и "
               "эмблема на второй заставке."),
}
for cover_tag, prompt in COVERS_STEP2.items():
    for short, model in MODELS.items():
        call_edit(f"t4-{cover_tag}-{short}", model, prompt, emblem_bytes)

total = running_total()
n_paid = sum(1 for v in results.values() if "error" not in v and v.get("cost"))
print(f"\nГотово: {n_paid} оплаченных вызовов, суммарный расход ${total:.4f} "
      f"(потолок ${BUDGET_CEILING})")
print(f"{results_path} — полный лог; картинки — {RAW}/*.png")
