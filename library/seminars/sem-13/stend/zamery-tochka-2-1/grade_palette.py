"""Семинар 13, Блок 2, такт 2.1 — грейдер палитры: детерминированная пиксельная метрика,
модель-судья не используется (С5/запрет на LLM-грейдер, см. zamery-1). Метод и пороги
зафиксированы ДО просмотра результатов (здесь, в коде, до первого запуска на реальных
карточках), чтобы порог не подгонялся под желаемый ответ.

Метод:
  1. Картинка уменьшается до 128x128 (усреднение по соседям сглаживает JPEG/PNG-шум).
  2. Каждый пиксель классифицируется:
     - "в палитре"  — RGB-дистанция до ближайшего из трёх фирменных цветов <= PALETTE_THRESH;
     - "нейтральный" — тёмный контур (все каналы < DARK_MAX) ИЛИ типичный цвет кожи
       персонажа мультяшной иллюстрации (широкий диапазон, см. _is_skin); промт прямо
       разрешает эти два класса вне палитры (scenes.py::build_v1_prompt).
     - иначе — "дрейф" (цвет вне фирменной палитры и вне разрешённых нейтральных зон).
  3. Карточка «держит палитру», если доля дрейфа <= DRIFT_CUTOFF.

Пороги (PALETTE_THRESH=50, DRIFT_CUTOFF=0.15) — инженерный выбор с запасом на антиалиасинг
и лёгкие оттеночные сдвиги модели, не точный цветовой профиль печати; дырки в методе
(скин-тон эвристика грубая) называются честно в отчёте, не скрываются.
"""
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import scenes  # noqa: E402

PALETTE_RGB = {
    "primary": (0x1D, 0x6E, 0x5C),
    "accent": (0xF2, 0xA3, 0x41),
    "background": (0xFB, 0xF4, 0xE6),
}
PALETTE_THRESH = 50
DARK_MAX = 80
DRIFT_CUTOFF = 0.15
GRID = 128


def _dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def _is_skin(rgb):
    r, g, b = rgb
    return (150 <= r <= 255 and 100 <= g <= 220 and 80 <= b <= 200
            and r >= g >= b - 10 and (r - b) >= 15)


def classify_pixel(rgb):
    best = min(PALETTE_RGB.values(), key=lambda c: _dist(rgb, c))
    if _dist(rgb, best) <= PALETTE_THRESH:
        return "palette"
    if max(rgb) < DARK_MAX:
        return "neutral-outline"
    if _is_skin(rgb):
        return "neutral-skin"
    return "drift"


def grade_image(path):
    img = Image.open(path).convert("RGB").resize((GRID, GRID), Image.LANCZOS)
    pixels = list(img.getdata())
    counts = {"palette": 0, "neutral-outline": 0, "neutral-skin": 0, "drift": 0}
    for px in pixels:
        counts[classify_pixel(px)] += 1
    n = len(pixels)
    frac_drift = counts["drift"] / n
    return {
        "n_pixels": n,
        "frac_palette": round(counts["palette"] / n, 4),
        "frac_neutral": round((counts["neutral-outline"] + counts["neutral-skin"]) / n, 4),
        "frac_drift": round(frac_drift, 4),
        "held_palette": frac_drift <= DRIFT_CUTOFF,
    }


def main():
    final = HERE / "final"
    out = {}
    for png in sorted(final.glob("*.png")):
        if png.name == "reference.png":
            continue
        out[png.stem] = grade_image(png)
    out_path = HERE / "palette-graded.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    def agg(prefix):
        rows = [v for k, v in out.items() if k.startswith(prefix)]
        if not rows:
            return None
        held = sum(1 for r in rows if r["held_palette"])
        return held, len(rows), round(sum(r["frac_drift"] for r in rows) / len(rows), 4)

    print(f"Порог: дистанция<= {PALETTE_THRESH}, дрейф допустим <= {DRIFT_CUTOFF:.0%}")
    for prefix, label in [("v1-", "версия 1 (словесный промт)"), ("v2-", "версия 2 (референс)")]:
        res = agg(prefix)
        if res:
            held, total, avg_drift = res
            print(f"{label}: {held}/{total} карточек держат палитру, ср. дрейф {avg_drift:.1%}")
    print(f"\n{out_path} — полные числа по каждой карточке")


if __name__ == "__main__":
    main()
