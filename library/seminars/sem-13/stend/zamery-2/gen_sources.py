"""
Генерация 10 исходных изображений замера (5 лёгких + 5 трудных), PLAN §2.2.

Все генерируются ОДНОЙ моделью рабочей тройки — `google/gemini-3.1-flash-image` (быстрая/
дешёвая), через `images_api.generate`. Промты — ниже, записываются в README дословно.

Лёгкие (5): предмет на однородном фоне, без людей и текста.
Трудные (5): сгенерированный (не настоящий) человек крупно в кадре + читаемый текст рядом —
правка (в последующих вариантах A/B/C) ставится рядом и с лицом, и с текстом.

Исходники сохраняются в raw/source/ один раз и больше НИКОГДА не перезаписываются (граница
кейса, см. план §0.6 и §2.2).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import images_api as iapi
from save_jpg import save_jpg

MODEL = "google/gemini-3.1-flash-image"
OUT = Path(__file__).parent / "raw" / "source"
OUT.mkdir(parents=True, exist_ok=True)

PROMPTS = {
    "light-01": (
        "A single ceramic coffee mug on a plain white table, studio lighting, "
        "no people, no text, simple product photo"
    ),
    "light-02": (
        "A single wooden dining chair standing against a plain light gray wall, "
        "soft even studio lighting, no people, no text, minimalist product photo"
    ),
    "light-03": (
        "A single potted green leafy plant in a terracotta pot on a plain wooden table, "
        "soft daylight, no people, no text, simple still life photo"
    ),
    "light-04": (
        "A single brown leather handbag standing on a plain white table, "
        "studio lighting, no people, no text, simple product photo"
    ),
    "light-05": (
        "A single bicycle helmet resting on a plain wooden shelf against a light wall, "
        "soft studio lighting, no people, no text, simple product photo"
    ),
    "hard-01": (
        "A friendly fictional cartoon-stylized office worker (not a real person, "
        "generic illustrated face, no real identity), shown large head-and-shoulders in frame, "
        "standing in an office hallway, holding a small handwritten paper sign that reads "
        "exactly 'VYHOD 2' in bold black letters, sign and face both clearly visible and sharp, "
        "photographic style, no other text in the scene"
    ),
    "hard-02": (
        "A friendly fictional cartoon-stylized person (not a real person, generic illustrated "
        "face, no real identity) standing at a whiteboard, shown large in frame, with a coffee "
        "mug on a small table beside them; the whiteboard has neat handwritten black marker "
        "text reading exactly 'PLAN NA PYATNITSU', sharp and legible, photographic style"
    ),
    "hard-03": (
        "A friendly fictional cartoon-stylized person (not a real person, generic illustrated "
        "face, no real identity), shown large head-and-shoulders in frame, wearing a plain "
        "blue scarf around the neck and a lanyard name badge that reads exactly 'GRUPPA A' in "
        "clear bold letters, photographic style, no other text"
    ),
    "hard-04": (
        "A friendly fictional cartoon-stylized person (not a real person, generic illustrated "
        "face, no real identity), shown large in frame, holding a small object in one hand near "
        "their chest, standing next to a wall poster with one large word printed on it reading "
        "exactly 'STOP' in bold red letters, both face and poster text sharp and legible, "
        "photographic style"
    ),
    "hard-05": (
        "A friendly fictional cartoon-stylized person (not a real person, generic illustrated "
        "face, no real identity), shown large in frame, seated at a small table with a cup and "
        "a plate in front of them, a small table sign standing on the table that reads exactly "
        "'STOL NO 5' in clear black letters, photographic style, no other text"
    ),
}


def main():
    manifest = {}
    for tag, prompt in PROMPTS.items():
        print(f"=== {tag} ===")
        png, usage, meta = iapi.generate(MODEL, prompt, tag=f"source-{tag}")
        out_path = save_jpg(png, OUT / f"{tag}.png")
        print(f"  -> {out_path} ({len(png)} bytes PNG from gateway), cost={usage.get('cost')}, wall={meta['wall_s']}s")
        manifest[tag] = {
            "model": MODEL,
            "prompt": prompt,
            "cost": usage.get("cost"),
            "wall_s": meta["wall_s"],
            "file": str(out_path.relative_to(Path(__file__).parent)),
        }
    with open(Path(__file__).parent / "raw" / "source" / "manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("Готово. manifest.json записан.")


if __name__ == "__main__":
    main()
