"""Два брифа такта 1.2 (предметный кадр мерч-набора), issue #361.

Лёгкий — два предмета контрастных размеров (кружка vs рюкзак).
Трудный — все четыре предмета, заданная раскладка (порядок слева направо named),
запрет лишних предметов. Текст брифа — вариант списком-в-словах (без явных см, без
референс-фото) — это ровно тот способ, который Ольга просит по умолчанию
(`PLAN-PEREDELKI-3-KEYSA.md` §«Вариант 1.2»), и который такт 2 разбирает как провальный.
"""

MODELS = [
    "google/gemini-3-pro-image",
    "google/gemini-3.1-flash-image",
    "openai/gpt-5.4-image-2",
]

BRIEF_LIGHT = (
    "Product photography on a plain light background: a coffee mug and a backpack from a "
    "learning center's merch set, placed side by side, at their real scale relative to each "
    "other. Brand colors: dark navy blue and teal. Nothing else in the frame — only these "
    "two objects, no extra items, no text, no logos of other brands."
)

BRIEF_HARD = (
    "Product photography for an online shop card, plain light background: a learning "
    "center's merch set — a coffee mug, a pen, an A5 notebook, and a backpack — exactly "
    "four objects, arranged in a single row from left to right in this exact order: mug, "
    "pen, notebook, backpack. All four objects must be shown at their real scale relative "
    "to each other. Brand colors: dark navy blue and teal. Nothing else in the frame — no "
    "extra objects, no other brand logos, no added text or captions."
)

BRIEFS = {"light": BRIEF_LIGHT, "hard": BRIEF_HARD}
REPEATS = 3
