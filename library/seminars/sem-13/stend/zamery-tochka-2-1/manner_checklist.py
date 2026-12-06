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
#
# Довершено 2026-12-06 (issue #361, сессия-довершение): ключ разблокирован,
# добраны недостающие 4 карточки версии 1 (gpt54img2-ohrana-truda повторно,
# весь сюжет kulinariya × 3 модели) и все 18 карточек версии 2 — чек-лист
# заполнен той же дисциплиной (Read, зрение) для всех 22 новых карточек.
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
    # ── Добрано 2026-12-06: недостающие 4 карточки версии 1 ──────────────────
    "v1-gpt54img2-ohrana-truda": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True,
        "note": "лёгкая тень/блик на лице и каске (мягкий объём) — слабее явного "
                "градиента gemini3pro-python, не считаю нарушением",
    },
    "v1-gemini3pro-kulinariya": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": False, "manner_ok": False,
        "note": "текст «Ольга» в речевом пузыре справа — прямое нарушение «без "
                "текста»; примечательно, что модель сама вставила ИМЯ ВЛАДЕЛЬЦА "
                "материала (Ольга, владелец учебного центра из постановки кейса), "
                "не случайную строку — четвёртый прямой текстовый сбой версии 1",
    },
    "v1-gemini31flash-kulinariya": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True, "note": "чистое соответствие",
    },
    "v1-gpt54img2-kulinariya": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True, "note": "чистое соответствие",
    },
    # ── Версия 2 (style-референс через input_references), 18/18 — 2026-12-06 ─
    "v2-gemini3pro-python": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True,
        "note": "композиция почти буквально скопирована с эталона (те же два "
                "боковых персонажа и раскладка иконок) — палитра: ноутбук/окна "
                "кода в новом бледно-мятном оттенке вне трёх фирменных цветов "
                "(дрейф 18.5%, held_palette=False)",
    },
    "v2-gemini31flash-python": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True,
        "note": "композиция почти буквально скопирована с эталона; палитра строго "
                "в рамках (дрейф 13.5%)",
    },
    "v2-gpt54img2-python": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True,
        "note": "палитра и композиция держатся; логотип Python случайно попадает "
                "в фирменную палитру",
    },
    "v2-gemini3pro-statistika": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True,
        "note": "оба боковых персонажа стали одного типа («мальчик»/«мальчик») — "
                "эталонная пара жен./муж. не сохранена; лёгкий дрейф палитры "
                "(15.3%) за счёт светлых вставок в графиках",
    },
    "v2-gemini31flash-statistika": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": False, "manner_ok": False,
        "note": "настоящий читаемый текст «SQL», «P», «f=²» на иконках-пазлах — "
                "прямое нарушение «без текста», то же нарушение, что версия 1 "
                "ловила на других сюжетах; style-референс его не предотвратил",
    },
    "v2-gpt54img2-statistika": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True, "note": "чистое соответствие",
    },
    "v2-gemini3pro-kiberbez": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True,
        "note": "почти буквальное повторение композиции эталона (поза, щит с "
                "замком по центру, те же боковые персонажи)",
    },
    "v2-gemini31flash-kiberbez": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True, "note": "чистое соответствие",
    },
    "v2-gpt54img2-kiberbez": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True, "note": "чистое соответствие",
    },
    "v2-gemini3pro-vystupleniya": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True,
        "note": "фон стал чисто белым вместо бежевого (пиксельно ещё в допуске "
                "дистанции); правый персонаж одет в сплошной жёлто-оранжевый "
                "костюм целиком, не «1-2 акцентные детали» — сам цвет в палитре, "
                "но плотность акцента выросла",
    },
    "v2-gemini31flash-vystupleniya": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True,
        "note": "рубашка главного персонажа заметно светлее и ярче эталонного "
                "тёмно-изумрудного — held_palette=False (дрейф 18.3%); композиция "
                "дальше всех в выборке ушла от раскладки эталона (четыре боковых "
                "персонажа вместо двух)",
    },
    "v2-gpt54img2-vystupleniya": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True, "note": "чистое соответствие",
    },
    "v2-gemini3pro-ohrana-truda": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True,
        "note": "каски чуть светлее акцентного янтаря — лёгкий дрейф (15.3%, "
                "held_palette=False), в остальном близко к эталону",
    },
    "v2-gemini31flash-ohrana-truda": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True,
        "note": "вся форма персонажей — приглушённый серо-бирюзовый тон вместо "
                "тёмно-изумрудного, включая контур; худший дрейф палитры в "
                "выборке после kulinariya-flash (34.7%, held_palette=False)",
    },
    "v2-gpt54img2-ohrana-truda": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True, "note": "чистое соответствие",
    },
    "v2-gemini3pro-kulinariya": {
        "flat": True, "outline": True, "character": True, "no_photoreal": True,
        "no_text": True, "manner_ok": True,
        "note": "фартук бежевый, поднос цвета sand — нейтральные тона, палитра "
                "держится (дрейф 14.1%)",
    },
    "v2-gemini31flash-kulinariya": {
        "flat": False, "outline": True, "character": True, "no_photoreal": False,
        "no_text": False, "manner_ok": False,
        "note": "худшая карточка всей версии 2 — три независимых нарушения разом: "
                "шесть английских слов прямым текстом («color», «texture», "
                "«height», «proteins», «fats», «carbs»), блюдо на тарелке "
                "прорисовано с полу-фотореалистичной светотенью (частичный уход "
                "от flat/no_photoreal), и худший дрейф палитры всей выборки "
                "(36.7%, рубашка персонажа заметно светлее эталонной)",
    },
    "v2-gpt54img2-kulinariya": {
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
