"""Семинар 13, Блок 2, такт 2.3 («Эмблема партнёра») — issue #361, расширение замера
`zamery-5` трек 4 (находка Н2 прожарки блока 2, `rework/blok-2-prozharka.md` §Н2).

Единственный измеренный провал (`gpt-5.4-image-2` перекрасила контур книги на тёмной
обложке) смешивает ДВЕ переменные: тёмный фон И мелкий размер в углу одновременно.
Этот скрипт разводит фон/размер/геометрию отдельной сеткой — 4 новых сценария × 3
модели = 12 платных вызовов `edit()` — чтобы ответить прямо: виноват фон, размер,
геометрия или именно модель.

Переиспользует `cover1`/`cover2` из `zamery-5` БЕЗ повторной генерации (уже оплачены и
измерены там) — этот скрипт их не трогает, только 4 новых сценария.

Бюджетный потолок $3,00. Останавливается (SystemExit), если очередной вызов провалился
(включая "Key limit exceeded" от шлюза) или текущий бюджет уже исчерпан — не продолжает
молча и не подставляет фейковые данные (no-mock-fallbacks, CLAUDE.md).
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "zamery-2"))
import images_api as iapi  # noqa: E402

RAW = HERE / "raw"
OUT_DIR = RAW / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)

BUDGET_CEILING = 3.00

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

results_path = RAW / "results_tochka23.json"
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
    out_path = OUT_DIR / f"{tag}.png"
    out_path.write_bytes(png)
    cost = usage.get("cost")
    results[tag] = {"kind": "edit", "model": model, "cost": cost, "wall_s": meta["wall_s"],
                     "output_file": str(out_path.relative_to(HERE))}
    print(f"  wall_s={meta['wall_s']} cost={cost} -> {out_path.name}")
    save()
    time.sleep(0.5)


# ── эталон эмблемы (переиспользован из zamery-5, ноль трат) ─────────────────
emblem_bytes = (HERE.parent / "zamery-5" / "final" / "t4-emblem.png").read_bytes()

# ── 4 новых сценария × тройка моделей = 12 вызовов ──────────────────────────
SCENARIOS = {
    # фон=тёмный, размер=крупный, геометрия=прямо — изолирует ФОН
    # (размер/геометрия как в cover1, только фон меняется на тёмный)
    "darklarge": (
        "Нарисуй заставку методички учебного курса: тёмно-синий фон с абстрактным "
        "геометрическим узором по краям, эмблему размести КРУПНО по центру, сохранив "
        "её форму, цвета и детали ТОЧНО без изменений. Текста и других элементов не "
        "добавляй."
    ),
    # фон=светлый, размер=мелкий, геометрия=прямо — изолирует РАЗМЕР
    # (фон как в cover1, размер/позиция как в cover2)
    "lightsmall": (
        "Нарисуй заставку методички учебного курса: тёплый светлый фон с мягким "
        "цветным градиентом, эмблему размести НЕБОЛЬШОГО размера в левом верхнем "
        "углу, сохранив её форму и цвета ТОЧНО без изменений. Текста и других "
        "элементов не добавляй."
    ),
    # фон=светлый, размер=крупный, геометрия=угол+перспектива — изолирует ГЕОМЕТРИЮ
    # на иначе лёгких условиях
    "angle": (
        "Нарисуй заставку методички учебного курса: тёплый светлый фон с мягким "
        "цветным градиентом, эмблему размести крупно по центру, но ПОВЁРНУТОЙ "
        "примерно на 25 градусов и в небольшой перспективе — как наклейка на "
        "обложке, а не плоско встроенная — сохранив форму и цвета ТОЧНО без "
        "изменений. Текста и других элементов не добавляй."
    ),
    # фон=тёмный, размер=мелкий, геометрия=на предмете — самый трудный составной случай
    "darksmall-mug": (
        "Нарисуй фотореалистичную сцену: белая керамическая кружка стоит на тёмном "
        "столе на тёмном фоне, на боковой поверхности кружки нанесена эмблема "
        "небольшого размера, огибающая изгиб кружки (естественная перспектива "
        "предмета), сохранив форму и цвета эмблемы ТОЧНО без изменений. Больше "
        "ничего на кружке и в кадре не добавляй."
    ),
}

for scenario_tag, prompt in SCENARIOS.items():
    for short, model in MODELS.items():
        call_edit(f"t23-{scenario_tag}-{short}", model, prompt, emblem_bytes)

total = running_total()
n_paid = sum(1 for v in results.values() if "error" not in v and v.get("cost"))
print(f"\nГотово: {n_paid} оплаченных вызовов, суммарный расход ${total:.4f} "
      f"(потолок ${BUDGET_CEILING})")
print(f"{results_path} — полный лог; картинки — {OUT_DIR}/*.png")
