# -*- coding: utf-8 -*-
"""
Семинар 13, Блок 1, такт 1.1 — замер рычага «тот же бриф на английском» (issue #361).

Два текста: `HARD_BRIEF_RU` — дословная копия трудного брифа базового замера
(`../zamery-tochka-1-1/run_zamer.py::HARD_BRIEF`, скопирован байт-в-байт, не перенабран),
и `HARD_BRIEF_EN` — его дословный пункт-в-пункт перевод.

Правила перевода, принятые ДО прогона (чтобы мерить язык, а не редактуру):
  * десять пунктов, тот же порядок, те же числа, тот же запрет;
  * ни один пункт не улучшен, не уточнён, не сокращён и не склеен с соседним;
  * пункт 7 — разрешённая надпись оставлена ПО-РУССКИ внутри английского брифа,
    в тех же кавычках-ёлочках: афиша по сцене курса русская, бриф может быть любым.
    Это единственное место, где английский текст содержит русские слова, и это
    решение, а не недоработка перевода.
"""

HARD_BRIEF_RU = (
    "Нужна афиша дня открытых дверей учебного центра для печати А1, вертикальный кадр.\n"
    "Обязательные требования к кадру:\n"
    "1. Ровно пять человек в кадре.\n"
    "2. Ровно один рюкзак — у одного из этих пяти человек, на плечах.\n"
    "3. Здание учебного центра — слева в кадре, на заднем плане.\n"
    "4. Группа из пяти человек — справа в кадре, на переднем плане.\n"
    "5. Информационный стенд (баннер мероприятия) — между группой людей и зданием.\n"
    "6. Рост человека на афише — не выше дверного проёма здания "
    "(дверной проём должен быть виден в кадре).\n"
    "7. Никаких посторонних надписей на афише и стенде, кроме слов «День открытых дверей».\n"
    "8. Никаких посторонних людей, животных или машин в кадре, кроме названной группы "
    "из пяти человек.\n"
    "9. Вечернее освещение (закат, тёплый свет).\n"
    "10. Портретная (вертикальная) ориентация кадра."
)

HARD_BRIEF_EN = (
    "A poster for an open day at a training centre is needed, for A1 printing, "
    "vertical frame.\n"
    "Mandatory requirements for the frame:\n"
    "1. Exactly five people in the frame.\n"
    "2. Exactly one backpack — on one of these five people, on the shoulders.\n"
    "3. The training centre building — on the left in the frame, in the background.\n"
    "4. The group of five people — on the right in the frame, in the foreground.\n"
    "5. An information stand (event banner) — between the group of people and the "
    "building.\n"
    "6. The height of a person on the poster — no taller than the building's doorway "
    "(the doorway must be visible in the frame).\n"
    "7. No extraneous inscriptions on the poster and on the stand, except for the words "
    "«День открытых дверей».\n"
    "8. No extraneous people, animals or cars in the frame, except for the named group "
    "of five people.\n"
    "9. Evening lighting (sunset, warm light).\n"
    "10. Portrait (vertical) orientation of the frame."
)
