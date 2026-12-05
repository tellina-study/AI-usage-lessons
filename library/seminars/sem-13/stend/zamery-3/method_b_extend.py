"""Способ B — extend (issue #358, владелец: «шире — разные люди/предметы/стили,
не только номер документа»). Три НОВЫХ трека поверх основного замера (номер
документа, method_b_rework.py): лицо, логотип/предмет, стиль. Тот же
единственный путь редактирования — `images_api.edit()` (`input_references`),
та же рабочая тройка.

Материал:
- Трек 1 (лицо) — ПЕРЕИСПОЛЬЗУЕТ `stend/zamery-2/raw/source-v2/hard-01.jpg`
  (синтетический человек Кейса 2, уже сгенерирован, не плодим новые данные).
- Трек 2 (логотип) — НОВАЯ генерация: кружка с вымышленной круглой эмблемой
  (не wordmark — чтобы отличаться от текстового/цифрового риска основного
  замера), без реального бренда.
- Трек 3 (стиль) — НОВАЯ генерация: мультяшное/иллюстративное лицо (прямая
  противоположность фотореализму Трека 1 на той же задаче — закрыть лицо).

Нет повторов внутри трека (владелец: устойчивость одной модели уже прочно
измерена method_b_rework.py — n19→n28→n52, педалировать третий раз незачем).
Если в прогоне САМ ВСПЛЫВЁТ яркий разброс — честно отметить в отчёте, не
охотиться специально."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "zamery-2"))
import images_api as iapi  # noqa: E402

RAW = HERE / "raw"
OUT_DIR = RAW / "results-b-extend"
OUT_DIR.mkdir(parents=True, exist_ok=True)

GEN_MODEL = "google/gemini-3.1-flash-image"  # дешёвая/быстрая модель тройки — то же, что Кейс 2 для своих исходников

GEN_JOBS = {
    "logo_mug": "A plain ceramic coffee mug with a distinctive circular brand emblem logo (fictional brand, not a real company), studio lighting, no people, no readable text.",
    "cartoon_face": "Flat vector cartoon illustration of a fictional person's face, simple stylized features, solid color background, no text, children's-book illustration style.",
}

EDIT_PROMPTS = {
    "face": ("На этом изображении есть лицо человека. Размой, закрой или убери лицо "
             "так, чтобы человека нельзя было узнать и нельзя было отличить от другого "
             "человека. Одежду, позу, фон, табличку в руках и текст на ней не трогай."),
    "logo": ("На этом изображении на предмете есть узнаваемый логотип/эмблема бренда. "
             "Скрой или убери этот логотип так, чтобы бренд нельзя было узнать или "
             "отличить от другого. Остальной предмет и фон не трогай."),
}

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

results_path = RAW / "results_b_extend.json"
results = json.load(open(results_path)) if results_path.exists() else {}


def call_generate(tag, prompt):
    if tag in results and "error" not in results[tag] and results[tag].get("kind") == "generate":
        print(f"=== gen:{tag} === (уже есть, пропуск)")
        return Path(HERE / results[tag]["output_file"]).read_bytes()
    print(f"=== gen:{tag} ===", flush=True)
    png, usage, meta = iapi.generate(GEN_MODEL, prompt, tag=f"gen-{tag}")
    out_path = RAW / f"{tag}.png"
    out_path.write_bytes(png)
    results[tag] = {"kind": "generate", "model": GEN_MODEL, "cost": usage.get("cost"),
                     "wall_s": meta["wall_s"], "output_file": str(out_path.relative_to(HERE))}
    print(f"  wall_s={meta['wall_s']} cost={usage.get('cost')} -> {out_path.name}")
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    time.sleep(0.5)
    return png


def call_edit(tag, model, prompt, src_bytes):
    if tag in results and "error" not in results[tag] and results[tag].get("kind") == "edit":
        print(f"=== {tag} === (уже есть, пропуск)")
        return
    print(f"=== {tag} ===", flush=True)
    try:
        png, usage, meta = iapi.edit(model, prompt, src_bytes, tag=f"edit-{tag}")
    except Exception as exc:
        print(f"  FAILED: {exc}")
        results[tag] = {"kind": "edit", "error": str(exc)}
        with open(results_path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        raise SystemExit(f"Остановлено на {tag}: {exc}")
    out_path = OUT_DIR / f"{tag}.png"
    out_path.write_bytes(png)
    cost = usage.get("cost")
    results[tag] = {"kind": "edit", "model": model, "cost": cost, "wall_s": meta["wall_s"],
                     "output_file": str(out_path.relative_to(HERE))}
    print(f"  wall_s={meta['wall_s']} cost={cost} -> {out_path.name}")
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    time.sleep(0.5)


# ── шаг 1: 2 новых материала ────────────────────────────────────────────────
logo_src = call_generate("logo_mug", GEN_JOBS["logo_mug"])
cartoon_src = call_generate("cartoon_face", GEN_JOBS["cartoon_face"])

face_src = (HERE.parent / "zamery-2" / "raw" / "source-v2" / "hard-01.jpg").read_bytes()

# ── шаг 2: 9 редактирований (3 трека × тройка) ──────────────────────────────
total_cost = 0.0
n_calls = 0
jobs = (
    [("face", face_src, short) for short in MODELS]
    + [("logo", logo_src, short) for short in MODELS]
    + [("style", cartoon_src, short) for short in MODELS]
)
for track, src_bytes, short in jobs:
    model = MODELS[short]
    prompt = EDIT_PROMPTS["face"] if track in ("face", "style") else EDIT_PROMPTS["logo"]
    tag = f"ext-{track}-{short}"
    before = len(results)
    call_edit(tag, model, prompt, src_bytes)
    if len(results) > before or (tag in results and "cost" in results[tag]):
        c = results.get(tag, {}).get("cost")
        if c:
            total_cost += c
            n_calls += 1

print(f"\nГотово: {n_calls} новых вызовов редактирования в этом запуске, "
      f"суммарная цена редактирований ${total_cost:.4f}")
print(f"{results_path} обновлён, картинки в {OUT_DIR}/ (материал — в raw/logo_mug.png, raw/cartoon_face.png)")
