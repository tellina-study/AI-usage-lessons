# -*- coding: utf-8 -*-
"""
Семинар 13, Блок 1, такт 1.1 — замер рычага «тот же трудный бриф на английском»
(issue #361).

Закрывает допущение, записанное стендом такта 1.2 и там НЕ измеренное: «рабочая тройка
стабильнее следует детальным брифам на английском»
(`../zamery-tochka-1-2/README.md` §«Материал»).

Корпус: `briefs.HARD_BRIEF_EN` × рабочая тройка × 3 повтора = 9 вызовов. Тот же стенд,
тот же эндпоинт, та же тройка, тот же порядок вызовов, что базовый русский замер
(`../zamery-tochka-1-1/run_zamer.py`) — меняется ровно одна переменная: язык брифа.

Свои копии вызова шлюза (`harness_call.py`, `images_api.py`) лежат в этой папке, так что
сырые JSON пишутся в `raw/json/` этого стенда, а не подмешиваются в чужой
(`images_api.py` адресует `Path(__file__).parent`).

Бюджетный потолок $1,00 — сторож проверяется ПЕРЕД каждым вызовом; в расход включён и
пробный вызов связности (`probe.py`), а не только корпус. При исчерпании или ошибке —
`SystemExit` без заглушек (no-mock-fallbacks); `raw/log.json` инкрементальный, повторный
запуск пропускает уже оплаченные вызовы по тегу.
"""
import json
import sys
import time
from pathlib import Path

import images_api as iapi
from briefs import HARD_BRIEF_EN
from save_jpg import save_jpg

HERE = Path(__file__).parent
RAW = HERE / "raw"
RENDERS = RAW / "renders"
FINAL = HERE / "final"
for d in (RAW, RENDERS, FINAL, RAW / "json"):
    d.mkdir(parents=True, exist_ok=True)

BUDGET_CEILING = 1.00

# Пробный вызов связности (probe.py, протокол [#361-1]) — учитывается в расходе.
PROBE_COST = 0.006966

MODELS = {
    "gemini3pro": "google/gemini-3-pro-image",
    "gemini31flash": "google/gemini-3.1-flash-image",
    "gpt54img2": "openai/gpt-5.4-image-2",
}

log_path = RAW / "log.json"
log = json.load(open(log_path, encoding="utf-8")) if log_path.exists() else {}


def running_total():
    return PROBE_COST + sum(v.get("cost") or 0.0 for v in log.values() if "error" not in v)


def save():
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)


def call(tag, model, prompt):
    if tag in log and "error" not in log[tag]:
        print(f"=== {tag} === (уже есть, пропуск)")
        return
    total = running_total()
    if total >= BUDGET_CEILING:
        raise SystemExit(f"СТОП: бюджет исчерпан (${total:.4f} >= ${BUDGET_CEILING:.2f}) ПЕРЕД {tag}")
    print(f"=== {tag} === (текущий расход ${total:.4f})", flush=True)
    try:
        png, usage, meta = iapi.generate(model, prompt, tag=tag)
    except Exception as exc:
        print(f"  FAILED: {exc}")
        log[tag] = {"error": str(exc), "model": model}
        save()
        raise
    png_path = RENDERS / f"{tag}.png"
    png_path.write_bytes(png)
    jpg_path = save_jpg(png, FINAL / tag)
    log[tag] = {
        "kind": "generate",
        "model": model,
        "case": "hard-en",
        "brief_lang": "en",
        "cost": usage.get("cost"),
        "wall_s": meta["wall_s"],
        "png": str(png_path.relative_to(HERE)),
        "jpg": str(jpg_path.relative_to(HERE)),
    }
    print(f"  wall_s={meta['wall_s']} cost={usage.get('cost')} -> {jpg_path.name}")
    save()
    time.sleep(0.5)


def main():
    for rep in range(1, 4):
        for key, model in MODELS.items():
            call(f"en-hard-{key}-r{rep}", model, HARD_BRIEF_EN)
    done = [t for t, v in log.items() if "error" not in v]
    print(f"\nВызовов корпуса: {len(done)} из 9. Расход с пробным вызовом: ${running_total():.4f}")


if __name__ == "__main__":
    main()
