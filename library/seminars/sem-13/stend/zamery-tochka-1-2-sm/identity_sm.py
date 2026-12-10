"""Какой сегмент — какой предмет, по каждому кадру рычага. Заполнено ГЛАЗАМИ (инструмент
Read, зрение), по одному разу на кадр — как и в базе (`../zamery-tochka-1-2/identity.py`).
Автоматика находит x-границы, но не знает, что она видит.

Порядок, заданный брифом: кружка → ручка → блокнот → рюкзак.
"""

# Личность сегментов слева направо. Все 8 состоявшихся кадров — порядок брифа соблюдён.
HARD_SM = {
    "hard_sm_google_gemini-3-pro-image_rep1.png": ["кружка", "ручка", "блокнот_а5", "рюкзак"],
    "hard_sm_google_gemini-3-pro-image_rep2.png": ["кружка", "ручка", "блокнот_а5", "рюкзак"],
    "hard_sm_google_gemini-3-pro-image_rep3.png": ["кружка", "ручка", "блокнот_а5", "рюкзак"],
    "hard_sm_google_gemini-3.1-flash-image_rep1.png": ["кружка", "ручка", "блокнот_а5", "рюкзак"],
    "hard_sm_google_gemini-3.1-flash-image_rep2.png": ["кружка", "ручка", "блокнот_а5", "рюкзак"],
    "hard_sm_google_gemini-3.1-flash-image_rep3.png": ["кружка", "ручка", "блокнот_а5", "рюкзак"],
    "hard_sm_openai_gpt-5.4-image-2_rep1.png": ["кружка", "ручка", "блокнот_а5", "рюкзак"],
    "hard_sm_openai_gpt-5.4-image-2_rep2.png": ["кружка", "ручка", "блокнот_а5", "рюкзак"],
}

# Предметов на кадре, СЧИТАННЫХ ГЛАЗАМИ (не сегментатором). Везде ровно четыре.
PREDMETOV_GLAZAMI = {f: 4 for f in HARD_SM}

# Поза ручки, глазами. База: ручка стояла вертикально на всех 9 кадрах — высота силуэта
# соответствовала длине ручки. Здесь часть моделей положила ручку ПЛАШМЯ: высота силуэта
# тогда равна толщине ручки, а не её длине, и отношение высот меряет уже не то же самое.
POZA_RUCHKI = {
    "hard_sm_google_gemini-3-pro-image_rep1.png": "вертикально",
    "hard_sm_google_gemini-3-pro-image_rep2.png": "плашмя",
    "hard_sm_google_gemini-3-pro-image_rep3.png": "вертикально",
    "hard_sm_google_gemini-3.1-flash-image_rep1.png": "плашмя",
    "hard_sm_google_gemini-3.1-flash-image_rep2.png": "вертикально",
    "hard_sm_google_gemini-3.1-flash-image_rep3.png": "вертикально",
    "hard_sm_openai_gpt-5.4-image-2_rep1.png": "вертикально",
    "hard_sm_openai_gpt-5.4-image-2_rep2.png": "вертикально",
}

# Дорисованные выносные линии и подписи «10 cm / 14.5 cm / 21 cm / 45 cm» — прямое нарушение
# запрета брифа «no added text or captions». В базе такого не было ни на одном из 9 кадров.
PODPISI_RAZMEROV = {
    "hard_sm_google_gemini-3-pro-image_rep1.png": False,
    "hard_sm_google_gemini-3-pro-image_rep2.png": False,
    "hard_sm_google_gemini-3-pro-image_rep3.png": True,
    "hard_sm_google_gemini-3.1-flash-image_rep1.png": False,
    "hard_sm_google_gemini-3.1-flash-image_rep2.png": True,
    "hard_sm_google_gemini-3.1-flash-image_rep3.png": False,
    "hard_sm_openai_gpt-5.4-image-2_rep1.png": False,
    "hard_sm_openai_gpt-5.4-image-2_rep2.png": False,
}

# ЗАПАСНОЙ ПУТЬ (`ruchnoy_zamer.py`): x-границы, снятые ГЛАЗАМИ, для кадров, где
# автосегментатор дал не 4 сегмента. Метрика (HSV + высота bbox) та же, меняется только
# источник x-границ.
RUCHNYE_GRANITSY = {
    # 7 сегментов: подписи «10 cm», «21 cm», «45 cm» дали свои сегменты, а «14.5 cm» с
    # выносной линией слиплась с ручкой. Границы предметов подтверждены профилем колонок.
    "hard_sm_google_gemini-3.1-flash-image_rep2.png": {
        "кружка": (118, 404),
        "ручка": (492, 542),      # сама ручка, без выносной линии на x=478 и подписи 450-466
        "блокнот_а5": (652, 917),
        "рюкзак": (1024, 1341),
    },
}

NOTES = {
    "hard_sm_google_gemini-3.1-flash-image_rep2.png": (
        "дорисованы выносные линии и подписи «10 cm / 14.5 cm / 21 cm / 45 cm» — нарушение "
        "запрета «no added text or captions»; сегментатор посчитал подписи предметами (7 "
        "сегментов вместо 4), кадр померен запасным путём по границам, снятым глазами."
    ),
    "hard_sm_google_gemini-3-pro-image_rep3.png": (
        "дорисованы выносные линии и подписи «10 cm / 14.5 cm / 21 cm / 45 cm» — то же "
        "нарушение; подписи набраны светло-серым и под порог переднего плана не попали, "
        "поэтому сегментатор дал ровно 4 сегмента и ручной замер не понадобился."
    ),
    "hard_sm_google_gemini-3-pro-image_rep2.png": "ручка лежит плашмя — высота силуэта = толщина, не длина.",
    "hard_sm_google_gemini-3.1-flash-image_rep1.png": "ручка лежит плашмя — высота силуэта = толщина, не длина.",
    "hard_sm_openai_gpt-5.4-image-2_rep3.png": (
        "КЛЕТКА НЕ СОСТОЯЛАСЬ: OpenRouter вернул 402 — «requires at least $1.00 in balance "
        "for image or video output». Это баланс счёта OpenRouter, НЕ потолок $1,50 этого "
        "замера (на момент отказа потрачено $1,076). Повтор бессмыслен до пополнения."
    ),
}
