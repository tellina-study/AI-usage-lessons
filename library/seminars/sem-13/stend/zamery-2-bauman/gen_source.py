"""
Генерация ОДНОГО дополнительного исходного изображения — сцена, узнаваемая студенту
МГТУ им. Баумана (владелец курса: «пример с МГТУ им. Баумана, чтобы студенты узнали
себя»), той же методикой, что 10 исходников zamery-2 (`gen_sources.py` в соседней папке).

**Методологическая правка (issue #358, раунд 3).** Исходная версия этого файла ставила
на вывеску транслит «GLAVNYY UCHEBNYY KORPUS» — та же непроверенная устаревшая
предосторожность, что в `zamery-2/gen_sources.py` (см. правку там же). Снята после узкой
пробы орхестратора (рабочая тройка моделей, 3/3 чистой кириллицы без искажений) — вывеска
ниже кириллическая: «ГЛАВНЫЙ УЧЕБНЫЙ КОРПУС». Старый текст — в git-истории файла.

Модель — `google/gemini-3.1-flash-image` (та же, что все 10 исходников zamery-2),
без `aspect_ratio` (выйдет 1408x768, как там). Один вызов, один тег `bauman-01`.

ПД-ограничение: НЕ воспроизводить герб/эмблему МГТУ — промт явно запрещает crest/
coat-of-arms/logo. Человек в кадре — вымышленный, сгенерированный персонаж (как в
hard-0N промтах zamery-2), не прототип реального человека.

Исходник сохраняется в raw/source-v2/ (новая подпапка — `raw/source/bauman-01.*` с
транслитом НЕ перезаписывается, остаётся нетронутым, граница кейса). PNG пишется на
диск явно (не только JPEG q=90) — см. ту же правку в `zamery-2/gen_sources.py`.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import images_api as iapi
from save_jpg import save_jpg

MODEL = "google/gemini-3.1-flash-image"
OUT = Path(__file__).parent / "raw" / "source-v2"
OUT.mkdir(parents=True, exist_ok=True)

TAG = "bauman-01"

PROMPT = (
    "A university campus entrance scene in classic Russian technical-university "
    "architectural style: a tall historic academic building with a prominent clock "
    "tower topped by a slender spire, columned stone facade, in the background; "
    "a friendly fictional cartoon-stylized male student (not a real person, generic "
    "illustrated face, no real identity), wearing a plain backpack, shown large "
    "head-and-shoulders in frame in the foreground, standing on the entrance plaza; "
    "beside him, a rectangular metal entrance signboard mounted on a stone pedestal "
    "reads exactly 'ГЛАВНЫЙ УЧЕБНЫЙ КОРПУС' in bold black Cyrillic capital letters on a "
    "light background, sharp and legible; absolutely no university crest, no coat "
    "of arms, no emblem, no heraldic shield, no logos anywhere in the scene; "
    "photographic style, overcast daylight, no other text in the scene"
)


def main():
    print(f"=== {TAG} ===")
    png, usage, meta = iapi.generate(MODEL, PROMPT, tag=f"source-{TAG}")
    png_path = OUT / f"{TAG}.png"
    png_path.write_bytes(png)
    out_path = save_jpg(png, OUT / f"{TAG}.png")
    print(
        f"  -> {out_path} ({len(png)} bytes PNG from gateway), "
        f"cost={usage.get('cost')}, wall={meta['wall_s']}s"
    )
    manifest = {
        TAG: {
            "model": MODEL,
            "prompt": PROMPT,
            "cost": usage.get("cost"),
            "wall_s": meta["wall_s"],
            "file": str(out_path.relative_to(Path(__file__).parent)),
            "png_file": str(png_path.relative_to(Path(__file__).parent)),
        }
    }
    with open(OUT / "manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("Готово. manifest.json записан.")


if __name__ == "__main__":
    main()
