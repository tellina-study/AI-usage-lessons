"""Доп. пример Кейса 4 — пара «правильно/испорчено» на теме, знакомой студентам
(МГТУ им. Н.Э. Баумана), той же методикой, что make_pairs.py: вёрстка Pillow
(cert_template.build_b, без изменений), одна переставленная пара букв в названии
курса — трудный случай, та же подмена, что в основном замере («Надёжность»→«Надёжнотсь»).
Только текст, без копирования официальной эмблемы/герба/печати университета.
Синтетическое ФИО (не настоящий человек).
"""
import sys
sys.path.insert(0, "..")
from cert_template import build_b

DATE = "28.11.2026"
FIO = "Твёрдохлебова-Ямпольская Э. Ю."  # синтетическое, из списка Кейса 1 (трудный случай)
NUMBER = "СЕМ13-БАУМАН-001"

COURSE_OK = "Надёжность процессов с ИИ — МГТУ им. Н.Э. Баумана"
COURSE_BROKEN = "Надёжнотсь процессов с ИИ — МГТУ им. Н.Э. Баумана"

im_correct = build_b(COURSE_OK, FIO, DATE, NUMBER)
im_correct.save("bauman-correct.png")

im_broken = build_b(COURSE_BROKEN, FIO, DATE, NUMBER)
im_broken.save("bauman-broken.png")

import json
pair = {
    "pair": "bauman-1", "difficulty": "hard", "field_broken": "course",
    "correct": COURSE_OK, "broken": COURSE_BROKEN, "fio": FIO,
    "date": DATE, "number": NUMBER,
    "correct_png": "bauman-correct.png", "broken_png": "bauman-broken.png",
}
with open("bauman-pair.json", "w", encoding="utf-8") as f:
    json.dump(pair, f, ensure_ascii=False, indent=2)
print("готово: bauman-correct.png, bauman-broken.png, bauman-pair.json")
