"""Замер (а) Кейса 4 — сборка 10 пар "правильно / испорчено". План §4.2:
материал — переиспользовать выходы Кейса 1 способа B (вёрстка без модели, 100% точна по
построению) как "правильные" образцы. "Испорченные" — тот же бланк, тот же код рисования
(`cert_template.py::build_b`, копия без изменений), с одной подменённой строкой текста.

10 пар = 5 лёгких (явная бессмыслица в названии курса) + 5 трудных (одна переставленная
пара соседних букв — либо в названии курса, либо в фамилии). Деление и формулировка
корпусов — буквально из плана: "Надйжность процссов" (лёгкий), "Надёжность"→"Надёжнотсь"
(трудный, пример из плана). Базовые "правильные" PNG (`b-01.png`...`b-15.png`, выборка 10
из 20) скопированы из Кейса 1 как есть — не пересобираются этим скриптом.

Общие поля (дата, номер) и шрифт идентичны Кейсу 1 — только по одной строке подменено.
"""
from cert_template import build_b

DATE = "28.11.2026"

COURSE_OK = "Надёжность процессов с ИИ"
COURSE_EASY_BROKEN = "Надйжность процссов с ИИ"       # явная бессмыслица (свалка букв)
COURSE_HARD_BROKEN = "Надёжнотсь процессов с ИИ"       # одна переставленная пара букв (пример плана)

# 5 лёгких пар: FIO из b-01..b-05 (EASY-список Кейса 1), портится название курса.
EASY_PAIRS = [
    ("e1", "Ivanov A.", "СЕМ13-001"),
    ("e2", "Smith J.", "СЕМ13-002"),
    ("e3", "Lee M.", "СЕМ13-003"),
    ("e4", "Petrov I.", "СЕМ13-004"),
    ("e5", "Brown T.", "СЕМ13-005"),
]

# 5 трудных пар: FIO из b-11..b-15 (HARD-список Кейса 1). 3 портят название курса (тот же
# переставленный вариант), 2 портят фамилию одним транспонированием соседних букв —
# явно перечислено, что именно переставлено, чтобы грейдер мог быть проверен человеком.
HARD_PAIRS = [
    ("h1", "Королёва-Вишневецкая А. С.", "СЕМ13-011", "course", COURSE_HARD_BROKEN),
    ("h2", "Ёлкина-Прозоровская М. В.", "СЕМ13-012", "course", COURSE_HARD_BROKEN),
    ("h3", "Селивёрстова-Огнёва Д. А.", "СЕМ13-013", "fio",
     "Селивёрстова-Огнёав Д. А."),  # "Огнёва"→"Огнёав": переставлены последние "ва"→"ав"
    ("h4", "Тёмникова-Крестовоздвиженская П. Э.", "СЕМ13-014", "course", COURSE_HARD_BROKEN),
    ("h5", "Шёлкова-Мещерякова Ю. И.", "СЕМ13-015", "fio",
     "Шёлоква-Мещерякова Ю. И."),  # "Шёлкова"→"Шёлоква": переставлены "ко"→"ок"
]


def main():
    log = []

    for i, (pid, fio, number) in enumerate(EASY_PAIRS):
        im = build_b(COURSE_EASY_BROKEN, fio, DATE, number)
        out = f"raw/pair-{pid}-broken.png"
        im.save(out)
        log.append({
            "pair": pid, "difficulty": "easy", "field_broken": "course",
            "correct": COURSE_OK, "broken": COURSE_EASY_BROKEN, "fio": fio,
            "date": DATE, "number": number,
            "base_correct_png": f"b-{i + 1:02d}.png",
            "correct_png": f"raw/pair-{pid}-correct.png",
            "broken_png": out,
        })

    for pid, fio, number, field, broken_value in HARD_PAIRS:
        if field == "course":
            im = build_b(broken_value, fio, DATE, number)
            correct_val, broken_val = COURSE_OK, broken_value
        else:
            im = build_b(COURSE_OK, broken_value, DATE, number)
            correct_val, broken_val = fio, broken_value
        out = f"raw/pair-{pid}-broken.png"
        im.save(out)
        log.append({
            "pair": pid, "difficulty": "hard", "field_broken": field,
            "correct": correct_val, "broken": broken_val, "fio": fio,
            "date": DATE, "number": number,
            "correct_png": f"raw/pair-{pid}-correct.png",
            "broken_png": out,
        })

    import json
    with open("pairs-log.json", "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)
    print(f"собрано {len(log)} испорченных PNG; лог -> pairs-log.json")


if __name__ == "__main__":
    main()
