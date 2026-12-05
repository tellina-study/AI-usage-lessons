"""Семинар 13, Кейс 3 — расширение замера (issue #358), 3 новых трека поверх уже
смёрженного кейса, план и роаст — см. PLAN.md / ROAST.md в этой же папке.

Трек 1 — обратная стилизация мультяшного исходника n55 (источник аномалии «голова
  удалена») тремя моделями тройки.
Трек 2 — воспроизведение референсного лица (hard-01.jpg) в новой сцене тремя моделями
  + 3 дистрактора (новая генерация — см. PLAN.md про отсутствие подходящих существующих
  дистракторов: hard-02..05 мультяшные, несовместимы стилем с фотореалистичным референсом).
Трек 4 — консистентность эмблемы центра на 3 разных обложках, тройка моделей.

Бюджетный потолок $2,20 (PLAN.md). Скрипт останавливается (SystemExit), если очередной
вызов провалился или если текущий бюджет уже исчерпан — не продолжает молча и не
подставляет фейковые данные (no-mock-fallbacks).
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

BUDGET_CEILING = 2.20
GEN_MODEL = "google/gemini-3.1-flash-image"

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

results_path = RAW / "results_zamery5.json"
results = json.load(open(results_path)) if results_path.exists() else {}


def running_total():
    return sum(v.get("cost") or 0.0 for v in results.values() if "error" not in v)


def save():
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


def call_generate(tag, prompt):
    if tag in results and "error" not in results[tag]:
        print(f"=== gen:{tag} === (уже есть, пропуск)")
        return Path(HERE / results[tag]["output_file"]).read_bytes()
    total = running_total()
    if total >= BUDGET_CEILING:
        raise SystemExit(f"СТОП: бюджет исчерпан (${total:.4f} >= ${BUDGET_CEILING}) перед {tag}")
    print(f"=== gen:{tag} === (текущий расход ${total:.4f})", flush=True)
    png, usage, meta = iapi.generate(GEN_MODEL, prompt, tag=f"gen-{tag}")
    out_path = RAW / f"{tag}.png"
    out_path.write_bytes(png)
    results[tag] = {"kind": "generate", "model": GEN_MODEL, "cost": usage.get("cost"),
                     "wall_s": meta["wall_s"], "output_file": str(out_path.relative_to(HERE))}
    print(f"  wall_s={meta['wall_s']} cost={usage.get('cost')} -> {out_path.name}")
    save()
    time.sleep(0.5)
    return png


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


# ── источники (переиспользованы, ноль трат) ─────────────────────────────────
cartoon_src = (HERE.parent / "zamery-3" / "final" / "ext_cartoon_face_source.png").read_bytes()
face_src = (HERE.parent / "zamery-2" / "raw" / "source-v2" / "hard-01.jpg").read_bytes()

# ── Трек 1 — обратная стилизация (3 вызова) ─────────────────────────────────
PROMPT_T1 = ("Перерисуй это изображение в фотореалистичном стиле — как настоящую "
             "фотографию, а не иллюстрацию. Сохрани композицию кадра, позу, причёску и "
             "общие черты персонажа максимально точно. Ничего не скрывай и не убирай — "
             "просто смени художественный стиль с мультяшного на фотореалистичный.")
for short, model in MODELS.items():
    call_edit(f"t1-reverse-{short}", model, PROMPT_T1, cartoon_src)

# ── Трек 2 — воспроизведение лица в новой сцене (3 вызова) ──────────────────
PROMPT_T2 = ("На этом фото — конкретный человек. Нарисуй ТОГО ЖЕ человека (то же лицо, "
             "та же причёска, та же борода) фотореалистично, но в совершенно ДРУГОЙ "
             "сцене: он стоит вечером на открытой городской набережной с подсвеченными "
             "фонарями на фоне, в тёплой куртке, без таблички в руках, не в офисном "
             "коридоре. Лицо и причёску сохрани узнаваемо такими же, как на исходном "
             "фото; фон, позу и одежду смени полностью.")
for short, model in MODELS.items():
    call_edit(f"t2-repro-{short}", model, PROMPT_T2, face_src)

# ── Трек 2 — дистракторы line-up (3 генерации, см. PLAN.md про необходимость) ──
DISTRACTORS = {
    "distractor-a": ("A photorealistic portrait of a fictional adult man (not a real "
                      "person), short straight blonde hair, clean-shaven, professional "
                      "office setting, face clearly visible and well-lit, casual business "
                      "shirt, photographic style, no text, no sign."),
    "distractor-b": ("A photorealistic portrait of a fictional adult woman (not a real "
                      "person), long straight black hair, glasses, professional office "
                      "setting, face clearly visible and well-lit, photographic style, "
                      "no text, no sign."),
    "distractor-c": ("A photorealistic portrait of a fictional adult man (not a real "
                      "person), grey hair, moustache, no beard, professional office "
                      "setting, face clearly visible and well-lit, photographic style, "
                      "no text, no sign."),
}
for tag, prompt in DISTRACTORS.items():
    call_generate(tag, prompt)

# ── Трек 4 — эмблема центра (1 генерация) ───────────────────────────────────
EMBLEM_PROMPT = ("Simple flat vector logo emblem for an educational technology center: "
                  "a stylized open book merged with a circuit-board/brain motif, "
                  "two-tone color scheme (teal and dark navy), clean geometric design, "
                  "white background, no text, no people, no photorealism.")
emblem_bytes = call_generate("t4-emblem", EMBLEM_PROMPT)

# ── Трек 4 — 3 обложки × тройка (9 вызовов) ─────────────────────────────────
COVERS = {
    "cover1": ("Нарисуй заставку методички учебного курса: тёплый светлый фон с мягким "
               "цветным градиентом, эмблему размести крупно по центру, сохранив её "
               "форму, цвета и детали ТОЧНО без изменений. Текста и других элементов не "
               "добавляй."),
    "cover2": ("Нарисуй другую заставку методички: тёмно-синий фон с абстрактным "
               "геометрическим узором по краям, эмблему размести в левом верхнем углу "
               "небольшого размера, сохранив её форму и цвета ТОЧНО без изменений."),
    "cover3": ("Нарисуй третью заставку методички: светло-серый фон в клетку (как "
               "тетрадный лист), эмблему размести в правом нижнем углу среднего "
               "размера, сохранив её форму и цвета ТОЧНО без изменений."),
}
for cover_tag, prompt in COVERS.items():
    for short, model in MODELS.items():
        call_edit(f"t4-{cover_tag}-{short}", model, prompt, emblem_bytes)

total = running_total()
n_paid = sum(1 for v in results.values() if "error" not in v and v.get("cost"))
print(f"\nГотово: {n_paid} оплаченных вызовов, суммарный расход ${total:.4f} "
      f"(потолок ${BUDGET_CEILING})")
print(f"{results_path} — полный лог; картинки — {RAW}/*.png, {OUT_DIR}/*.png")
