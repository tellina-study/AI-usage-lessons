"""Семинар 13, Блок 2, такт 2.1 — эталонный кадр версии 2 (1 вызов).

Ольга рисует одну карточку (сюжет REFERENCE_SUJET_ID, промт — версия 1) лучшей моделью
тройки и принимает её как эталон; дальше все вызовы версии 2 ссылаются на этот же PNG.
no-mock-fallbacks: вызов настоящий, при ошибке скрипт останавливается, а не подставляет
заглушку.
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import images_api as iapi  # noqa: E402
import scenes  # noqa: E402

FINAL = HERE / "final"
FINAL.mkdir(parents=True, exist_ok=True)
LOG = HERE / "reference-log.json"

if LOG.exists():
    print(f"=== эталон уже есть ({LOG}), пропуск генерации ===")
    sys.exit(0)

prompt = scenes.build_reference_prompt()
print(f"=== reference (модель={scenes.REFERENCE_MODEL}, сюжет={scenes.SUJETS[scenes.REFERENCE_SUJET_ID]!r}) ===")
t0 = time.time()
png, usage, meta = iapi.generate(scenes.REFERENCE_MODEL, prompt, tag="reference")
out_path = FINAL / "reference.png"
out_path.write_bytes(png)
record = {
    "sujet_id": scenes.REFERENCE_SUJET_ID,
    "sujet_name": scenes.SUJETS[scenes.REFERENCE_SUJET_ID],
    "model": scenes.REFERENCE_MODEL,
    "prompt": prompt,
    "cost": usage.get("cost"),
    "wall_s": meta["wall_s"],
    "output_file": str(out_path.relative_to(HERE)),
}
with open(LOG, "w", encoding="utf-8") as f:
    json.dump(record, f, ensure_ascii=False, indent=2)
print(f"  wall_s={meta['wall_s']} cost={usage.get('cost')} -> {out_path}")
