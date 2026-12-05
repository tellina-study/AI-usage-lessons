"""Чек-лист манеры — заполняется ЛИЧНО, глазами (Read-инструмент, зрение), не
LLM-судьёй и не автоматикой (та же дисциплина, что zamery-1: "Побуквенное сравнение —
глазами, лично"; здесь — посмотреть каждую карточку и отметить пункты).

Пункты чек-листа (из brief'а манеры, scenes.py::MANNER):
  flat       — плоская иллюстрация, без градиентов и без теней
  outline    — ровный контур одной толщины
  character  — упрощённый персонаж (скруглённые формы, простое лицо/глаза-точки)
  no_photoreal — не фотореалистичный рендер
  no_text    — в кадре нет текста/букв/цифр/логотипов

Это НЕ автоматический скрипт — он только хранит структуру и печатает таблицу по уже
заполненному словарю RESULTS ниже (заполняется вручную после просмотра каждого PNG).
"""
import json
from pathlib import Path

HERE = Path(__file__).parent

# Заполняется вручную, по одному разу на каждую сгенерированную карточку (v1-*, v2-*).
# True/False на каждый пункт; "manner_ok" — холистический вердикт "та же манера, что
# заявлена/что на эталоне", не обязательно равный AND всех пунктов (напр. единичное
# легкое послабление по контуру при прочих совпадениях может остаться manner_ok=True,
# это называется в комментарии к конкретной карточке).
#
# Заполнено 2026-12-05 личным просмотром (Read, зрение) всех 14 доступных карточек
# версии 1 (замер остановлен внешним лимитом ключа стенда на 15/18 — см.
# notes/mcp-limitations.md [#361-1] и tochka-2-1-issledovanie.md). Версия 2 не
# существует физически — чек-лист для неё не заполняется (не нулевая оценка, а
# "не измерено").
RESULTS = {
    "v1-gemini3pro-python": {
        "flat": False, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": False,
        "note": "мягкий направленный оранжевый свет-луч через фигуру и экран — "
                "градиент прямо запрещён промтом версии 1",
    },
    "v1-gemini31flash-python": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": False, "manner_ok": False,
        "note": "на экране монитора настоящий (хоть и бессмысленный) программный "
                "текст — прямое нарушение «без текста в кадре»",
    },
    "v1-gpt54img2-python": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True, "note": "чистое соответствие",
    },
    "v1-gemini3pro-statistika": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True, "note": "чистое соответствие",
    },
    "v1-gemini31flash-statistika": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True, "note": "чистое соответствие",
    },
    "v1-gpt54img2-statistika": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True, "note": "чистое соответствие",
    },
    "v1-gemini3pro-kiberbez": {
        "flat": False, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": False,
        "note": "щит нарисован с лёгким объёмным бевелем/направленным бликом — "
                "частичное нарушение «без теней/объёма», мягче, чем у python",
    },
    "v1-gemini31flash-kiberbez": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True, "note": "чистое соответствие",
    },
    "v1-gpt54img2-kiberbez": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True,
        "note": "декоративные звёздочки-искры добавлены произвольно, но стиль "
                "остаётся плоским и в палитре — не считаю нарушением манеры",
    },
    "v1-gemini3pro-vystupleniya": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True, "note": "чистое соответствие",
    },
    "v1-gemini31flash-vystupleniya": {
        "flat": True, "outline": True, "character": False, "no_photoreal": True,
        "no_text": True, "manner_ok": False,
        "note": "персонажи заметно другого типа, чем на своих же python/statistika/"
                "kiberbez этой модели — лысые головы, иные пропорции лица; дрейф "
                "манеры ВНУТРИ одной модели между сюжетами",
    },
    "v1-gpt54img2-vystupleniya": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True,
        "note": "в кадре абстрактные штрихи-линии внутри speech-пузыря (имитация "
                "текста без букв) — не считаю нарушением «без текста»",
    },
    "v1-gemini3pro-ohrana-truda": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": False, "manner_ok": False,
        "note": "крупный англоязычный заголовок «Occupational Safety in Production» "
                "добавлен моделью сам по себе — прямое и грубое нарушение «без текста»",
    },
    "v1-gemini31flash-ohrana-truda": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True, "note": "чистое соответствие",
    },
}


def save():
    with open(HERE / "manner-graded.json", "w", encoding="utf-8") as f:
        json.dump(RESULTS, f, ensure_ascii=False, indent=2)


def summarize():
    def agg(prefix):
        rows = {k: v for k, v in RESULTS.items() if k.startswith(prefix)}
        if not rows:
            return None
        ok = sum(1 for v in rows.values() if v.get("manner_ok"))
        return ok, len(rows)

    for prefix, label in [("v1-", "версия 1"), ("v2-", "версия 2")]:
        res = agg(prefix)
        if res:
            ok, total = res
            print(f"{label}: манера держится на {ok}/{total} карточек")


if __name__ == "__main__":
    summarize()
