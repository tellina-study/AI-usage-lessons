import sys, time
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "zamery-2"))
import images_api as iapi

MODELS = ["google/gemini-3-pro-image", "google/gemini-3.1-flash-image", "openai/gpt-5.4-image-2"]
for model in MODELS:
    t0 = time.time()
    try:
        png, usage, meta = iapi.generate(
            model, "Простой тест: нарисуй синий круг на белом фоне.", tag=f"probe-tochka22-{model.split('/')[-1]}"
        )
        print(model, "OK", len(png), "bytes cost=", usage.get("cost"), round(time.time() - t0, 1), "s")
    except Exception as e:
        print(model, "FAILED", e)
