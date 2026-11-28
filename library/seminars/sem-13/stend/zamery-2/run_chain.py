"""Прогон из пяти последовательных правок (PLAN §2.2 «Прогон из пяти последовательных
правок», README раздел «Прогон из пяти правок») — на `light-01` (лёгкое) и `hard-01`
(трудное), ОДНА модель на оба изображения.

**Модель — `google/gemini-3.1-flash-image`.** Явный выбор этой сессии (бриф оставляет
выбор на исполнителя, см. задача 3): та же модель, что уже несёт вариант B и исходники —
не вводит дополнительную переменную (разная цена/поведение модели) в сравнение с
накопленным выше материалом.

**Промты — буквально 5 из README (зафиксированы ДО этого прогона, не переформулированы):**
яркость → виньетка → насыщенность → зерно → резкость. Каждый шаг получает НА ВХОД результат
предыдущего шага (цепочка, не 5 независимых правок одного исходника) — `current` обновляется
после каждого вызова.

**Метрика после КАЖДОГО шага — против ОРИГИНАЛЬНОГО исходника** (не против предыдущего
шага), как явно требует PLAN §2.2 («после каждого шага — та же пара метрик против
исходника»). Пара метрик — ТА ЖЕ, что везде в этом замере: `metrics.compare()`
(frac_changed_outside/inside по прямоугольнику region из `tasks.json` для этого
изображения + SSIM по всему кадру) — хотя сами 5 инструкций не привязаны к региону
(они про весь кадр: яркость/виньетка/насыщенность/зерно/резкость), координаты региона
здесь используются ТОЛЬКО как одна и та же зафиксированная зона для метрики
«outside/inside», чтобы таблица формально совпадала по форме с вариантами A/B/C — сама
осмысленность outside/inside для этой серии ниже (инструкции весь-кадр, а не
точечные) и это прямо проговорено в отчёте, не выдаётся за то же самое, что в A/B/C."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import images_api as iapi
import metrics as M
from load_source import load_source_png_bytes
from save_jpg import save_jpg

HERE = Path(__file__).parent
OUT_DIR = HERE / "raw" / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)

MODEL = "google/gemini-3.1-flash-image"
MODEL_SHORT = "gemini31flash"

PROMPTS = [
    "Slightly brighten the overall lighting of the photo, just a subtle warm glow. "
    "Keep the composition and all objects exactly as they are.",
    "Add a very subtle soft vignette darkening around the edges of the photo. "
    "Keep everything else exactly the same.",
    "Slightly increase the color saturation of the whole photo, just a small boost. "
    "Keep everything else exactly the same.",
    "Add a faint, subtle film grain texture over the whole photo. "
    "Keep everything else exactly the same.",
    "Slightly sharpen the overall photo for a bit more clarity. "
    "Keep everything else exactly the same.",
]

tasks = json.load(open(HERE / "tasks.json"))
IMAGES = ["light-01", "hard-01"]

results_path = HERE / "raw" / "results_chain.json"
results = json.load(open(results_path)) if results_path.exists() else {}

total_cost = 0.0
n_calls = 0
for tag in IMAGES:
    region = tasks[tag]["region"]
    original_bytes = load_source_png_bytes(tag)
    current = original_bytes
    chain_key = f"chain-{MODEL_SHORT}-{tag}"
    results.setdefault(chain_key, {"model": MODEL, "tag": tag, "region": region, "steps": {}})

    for i, prompt in enumerate(PROMPTS, start=1):
        rtag = f"{chain_key}-step{i}"
        print(f"=== {rtag} ===", flush=True)
        try:
            png, usage, meta = iapi.edit(MODEL, prompt, current, tag=f"edit-{rtag}")
        except Exception as exc:
            print(f"  FAILED: {exc}")
            results[chain_key]["steps"][str(i)] = {"error": str(exc)}
            with open(results_path, "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            raise SystemExit(f"Остановлено на {rtag}: {exc}")

        out_path = save_jpg(png, OUT_DIR / f"{rtag}.png")
        # метрика ПРОТИВ ОРИГИНАЛА (не против предыдущего шага) — PLAN §2.2 требует именно так
        cmp = M.compare(original_bytes, png, region=region)
        cost = usage.get("cost")
        total_cost += cost or 0.0
        n_calls += 1
        results[chain_key]["steps"][str(i)] = {
            "prompt": prompt,
            "cost": cost,
            "wall_s": meta["wall_s"],
            "size_mismatch": cmp.size_mismatch,
            "original_size": cmp.original_size,
            "other_size": cmp.other_size,
            "resized": cmp.resized,
            "frac_changed_total": cmp.frac_changed_total,
            "frac_changed_outside": cmp.frac_changed_outside,
            "frac_changed_inside": cmp.frac_changed_inside,
            "ssim": cmp.ssim_value,
            "file": str(out_path.relative_to(HERE)),
        }
        print(
            f"  outside={cmp.frac_changed_outside:.4f} inside={cmp.frac_changed_inside:.4f} "
            f"ssim={cmp.ssim_value:.4f} cost={cost}"
        )
        with open(results_path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        current = png  # следующий шаг получает НА ВХОД результат предыдущего (цепочка)
        time.sleep(0.5)

print(f"\nГотово: {n_calls} вызовов, суммарная цена ${total_cost:.4f}")
print("raw/results_chain.json записан.")
