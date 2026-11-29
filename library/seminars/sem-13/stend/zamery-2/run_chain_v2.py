"""Прогон из пяти последовательных правок (issue #358, rework2), на кириллических исходниках
raw/source-v2/. Идентично run_chain.py по логике/промтам (не переформулированы), только
читает НОВЫЙ исходник и пишет в raw/results-v2/ + raw/results_chain_v2.json — старые
raw/results/chain-*.jpg и results_chain.json (транслит) не трогаются."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import images_api as iapi
import metrics as M
from save_jpg import save_jpg

HERE = Path(__file__).parent
SRC_DIR = HERE / "raw" / "source-v2"
OUT_DIR = HERE / "raw" / "results-v2"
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

results_path = HERE / "raw" / "results_chain_v2.json"
results = json.load(open(results_path)) if results_path.exists() else {}

total_cost = 0.0
n_calls = 0
for tag in IMAGES:
    region = tasks[tag]["region"]
    original_bytes = (SRC_DIR / f"{tag}.png").read_bytes()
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

print(f"\nГотово: {n_calls} новых вызовов в этом запуске, суммарная цена ${total_cost:.4f}")
print("raw/results_chain_v2.json обновлён.")
