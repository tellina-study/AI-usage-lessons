"""Доп. пример Кейса 4 — пара «правильно/испорчено» на теме, знакомой студентам
(МГТУ им. Н.Э. Баумана), той же методикой, что make_pairs.py: вёрстка Pillow,
одна переставленная пара букв в названии курса — трудный случай, та же подмена,
что в основном замере («Надёжность»→«Надёжнотсь»).
Только текст, без копирования официальной эмблемы/герба/печати университета.
Синтетическое ФИО (не настоящий человек).

Правка issue #358 (ревью владельца/оркестратора): раньше название места
(«МГТУ им. Н.Э. Баумана») было приклеено суффиксом к названию курса через
cert_template.build_b, из-за чего на картинке читалось «курс «Надёжность
процессов с ИИ — МГТУ им. Н.Э. Баумана»», будто МГТУ — часть названия курса.
Название курса везде в деке — «Надёжность процессов с ИИ», без суффикса.
Место/контекст теперь отдельная строка под названием курса, менее заметным
начертанием (как «подтверждает участие...» — обычный, не bold, не акцентный).

cert_template.py НЕ изменён (общий файл, используется другими кейсами) —
здесь локальная функция build_bauman_cert(), которая переиспользует только
примитивы font()/center_text()/blank_canvas() из cert_template и рисует свою
последовательность строк с новой Y-координатой под строку места.
"""
import sys
sys.path.insert(0, "..")
from PIL import ImageDraw
from cert_template import font, center_text, blank_canvas, INK, ACCENT

DATE = "28.11.2026"
FIO = "Твёрдохлебова-Ямпольская Э. Ю."  # синтетическое, из списка Кейса 1 (трудный случай)
NUMBER = "СЕМ13-БАУМАН-001"

COURSE_OK = "Надёжность процессов с ИИ"
COURSE_BROKEN = "Надёжнотсь процессов с ИИ"
PLACE = "МГТУ им. Н.Э. Баумана, Семинар 13"


def build_bauman_cert(course_name, fio, date, number):
    """Локальный вариант cert_template.build_b: та же вёрстка, плюс отдельная
    строка места (PLACE) между названием курса (Y=230) и «выдан:» (Y=330),
    на Y=278, кегль как у строки 2 (font(20)), обычным (не bold) начертанием
    и обычным цветом (INK, не ACCENT) — визуально менее заметная, чем
    название курса.
    """
    im = blank_canvas()
    d = ImageDraw.Draw(im)
    cx = im.width // 2
    center_text(d, cx, 110, "СЕРТИФИКАТ", font(54, bold=True), INK)
    center_text(d, cx, 190, "подтверждает участие в семинаре курса", font(22), INK)
    center_text(d, cx, 230, f"«{course_name}»", font(30, bold=True), ACCENT)
    center_text(d, cx, 278, PLACE, font(20), INK)
    center_text(d, cx, 330, "выдан:", font(20), INK)
    center_text(d, cx, 365, fio, font(40, bold=True), INK)
    center_text(d, cx, 520, f"Дата: {date}", font(24), INK)
    center_text(d, cx, 560, f"Номер: {number}", font(24), INK)
    return im


im_correct = build_bauman_cert(COURSE_OK, FIO, DATE, NUMBER)
im_correct.save("bauman-correct.png")

im_broken = build_bauman_cert(COURSE_BROKEN, FIO, DATE, NUMBER)
im_broken.save("bauman-broken.png")

import json
pair = {
    "pair": "bauman-1", "difficulty": "hard", "field_broken": "course",
    "correct": COURSE_OK, "broken": COURSE_BROKEN, "fio": FIO,
    "date": DATE, "number": NUMBER, "place": PLACE,
    "correct_png": "bauman-correct.png", "broken_png": "bauman-broken.png",
}
with open("bauman-pair.json", "w", encoding="utf-8") as f:
    json.dump(pair, f, ensure_ascii=False, indent=2)
print("готово: bauman-correct.png, bauman-broken.png, bauman-pair.json")
