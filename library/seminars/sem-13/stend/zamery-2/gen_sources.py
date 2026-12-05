"""
Генерация 10 исходных изображений замера (5 лёгких + 5 трудных), PLAN §2.2.

**Методологическая правка (issue #358, раунд 3).** Исходная версия этого файла ставила
транслит/латиницу на все таблички/доски трудных кадров («VYHOD 2», «PLAN NA PYATNITSU»,
«GRUPPA A», «STOL NO 5») — непроверенная устаревшая предосторожность, не реальное
техническое ограничение. Орхестратор лично прогнал узкую пробу на рабочей тройке моделей
(`google/gemini-3-pro-image`, `google/gemini-3.1-flash-image`, `openai/gpt-5.4-image-2`):
все три нарисовали чистый, нечитаемый без искажений кириллический текст «ПЛАН НА ПЯТНИЦУ»
3/3 без единого искажения буквы. Предосторожность снята: тексты ниже заменены на
кириллицу. Старый (транслитерированный) текст промтов остаётся в git-истории этого файла
(`git log -p -- gen_sources.py`) — это не стирание прошлого прогона, а предъявленная
методологическая правка.

Все генерируются ОДНОЙ моделью рабочей тройки — `google/gemini-3.1-flash-image` (быстрая/
дешёвая), через `images_api.generate`. Промты — ниже, записываются в README дословно.

Лёгкие (5): предмет на однородном фоне, без людей и текста. Текст промтов этих пяти НЕ
менялся (все пять явно требуют «no text» — латиницы/транслита в них никогда не было) —
но все 10 исходников (включая лёгкие) перегенерированы ЗАНОВО в этой сессии, а не
переиспользованы из старого прогона: `raw/json/` (единственный источник байт-в-байт PNG
исходника) не коммитится и физически отсутствует в этом рабочем дереве — перегенерация
даёт самостоятельный, непротиворечивый набор исходников для нового независимого прогона,
не смесь старых и новых байтов.

Трудные (5): сгенерированный (не настоящий) человек крупно в кадре + читаемый текст рядом —
правка (в последующих вариантах A/B/C) ставится рядом и с лицом, и с текстом.

Исходники сохраняются в raw/source-v2/ (НОВАЯ подпапка — `raw/source/*.png` с транслитом
НЕ перезаписывается и остаётся на месте нетронутым: граница кейса, план §0.6/§2.2,
запрещает перезапись исходников постфактум) и больше НИКОГДА не перезаписываются.

**Техническая правка этой сессии:** `save_jpg()` исторически писал на диск ТОЛЬКО `.jpg`
(промежуточный `.png` никогда не сохранялся — см. находку `load_source.py` первой сессии,
которая вынуждена была восстанавливать PNG-байты из `raw/json/`, недоступного в новом
рабочем дереве). Здесь PNG пишется на диск явно, рядом с JPEG — чтобы следующие шаги
(вариант A/B/C/цепочка) могли читать байт-в-байт исходник без обращения к
закэшированному `raw/json/`.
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
        "exactly 'ВЫХОД 2' in bold black Cyrillic letters, sign and face both clearly visible "
        "and sharp, photographic style, no other text in the scene"
    ),
    "hard-02": (
        "A friendly fictional cartoon-stylized person (not a real person, generic illustrated "
        "face, no real identity) standing at a whiteboard, shown large in frame, with a coffee "
        "mug on a small table beside them; the whiteboard has neat handwritten black marker "
        "text reading exactly 'ПЛАН НА ПЯТНИЦУ' in Cyrillic letters, sharp and legible, "
        "photographic style"
    ),
    "hard-03": (
        "A friendly fictional cartoon-stylized person (not a real person, generic illustrated "
        "face, no real identity), shown large head-and-shoulders in frame, wearing a plain "
        "blue scarf around the neck and a lanyard name badge that reads exactly 'ГРУППА А' in "
        "clear bold Cyrillic letters, photographic style, no other text"
    ),
    "hard-04": (
        "A friendly fictional cartoon-stylized person (not a real person, generic illustrated "
        "face, no real identity), shown large in frame, holding a small object in one hand near "
        "their chest, standing next to a wall poster with one large word printed on it reading "
        "exactly 'СТОП' in bold red Cyrillic letters, both face and poster text sharp and "
        "legible, photographic style"
    ),
    "hard-05": (
        "A friendly fictional cartoon-stylized person (not a real person, generic illustrated "
        "face, no real identity), shown large in frame, seated at a small table with a cup and "
        "a plate in front of them, a small table sign standing on the table that reads exactly "
        "'СТОЛ №5' in clear black Cyrillic letters, photographic style, no other text"
    ),
}


def main():
    manifest = {}
    for tag, prompt in PROMPTS.items():
        print(f"=== {tag} ===")
        png, usage, meta = iapi.generate(MODEL, prompt, tag=f"source-{tag}")
        # Явно пишем byte-в-byte PNG на диск (не только JPEG q=90) — чтобы run_variant_a_v2.py
        # и остальные шаги этой сессии могли читать исходник без обращения к raw/json/
        # (см. правку в docstring выше; находка первой сессии — `raw/source/*.png` никогда
        # не существовал на диске, только `.jpg`).
        png_path = OUT / f"{tag}.png"
        png_path.write_bytes(png)
        out_path = save_jpg(png, OUT / f"{tag}.png")
        print(f"  -> {out_path} ({len(png)} bytes PNG from gateway), cost={usage.get('cost')}, wall={meta['wall_s']}s")
        manifest[tag] = {
            "model": MODEL,
            "prompt": prompt,
            "cost": usage.get("cost"),
            "wall_s": meta["wall_s"],
            "file": str(out_path.relative_to(Path(__file__).parent)),
            "png_file": str(png_path.relative_to(Path(__file__).parent)),
        }
    with open(OUT / "manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print("Готово. manifest.json записан.")


if __name__ == "__main__":
    main()
