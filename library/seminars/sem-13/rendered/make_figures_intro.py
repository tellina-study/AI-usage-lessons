#!/usr/bin/env python3
"""Программная схема Блока 0 Семинара 13 («картинка на выходе»), слайд n04.

Тулкит — общий `tools/seminar-build/fig_toolkit.py` (канон `tools/seminar-
production/README.md` §7), по образцу `make_figures_a.py::a_shema_postanovka`
(sem-12, тот же приём «линия узлов + стрелки»).

Одна фигура:

    n04-karta-zanyatiya.png   n04 — карта занятия: четыре шага жизни картинки
                              в процессе (произвели → изменили → вычистили
                              чувствительное → выпустили наружу), под каждым —
                              имя кейса, который его разбирает. БЕЗ минут
                              (правило CLAUDE.md «No Timing / No Methodology
                              in Slides») — только порядок шагов и кейсы.

Заголовок слайду даёт `# Жизнь картинки в процессе` markdown-файла — фигура
не рисует собственный `head()` поверх него (правило, записанное в
`make_figures_a.py`: `head()` внутри фигуры поверх заголовка слайда —
дублирование, не второй уровень иерархии).

Запуск (из своей папки):

    cd library/seminars/sem-13/rendered
    python3 make_figures_intro.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "seminar-build"))
from fig_toolkit import *  # noqa: F401,F403

W_PX = 1700


def n04_karta_zanyatiya():
    im = Image.new("RGB", (W_PX, 440), W)
    d = ImageDraw.Draw(im)
    d.text((40, 22),
            "четыре шага, которые проходит картинка в процессе учебного центра — "
            "сегодняшнее занятие разбирает каждый отдельным кейсом",
            font=f(18), fill=LIGHT)

    nodes = [
        ("Произвели", "Кейс 1", "сертификаты"),
        ("Изменили", "Кейс 2", "правка фотографии"),
        ("Вычистили чувствительное", "Кейс 3", "затирание данных"),
        ("Выпустили наружу", "Кейс 4", "проверка выпуска"),
    ]
    y1, h1 = 130, 170
    gap = 42
    n = len(nodes)
    node_w = (W_PX - 80 - gap * (n - 1)) // n
    xs = [40 + i * (node_w + gap) for i in range(n)]
    cy1 = y1 + h1 / 2
    for i, (title, case_no, case_name) in enumerate(nodes):
        fc = GOLD if i == n - 1 else SURF
        tc = DEEP
        box(d, xs[i], y1, node_w, h1, [title, f"{case_no} — {case_name}"], fc,
            tc=tc, sz=18, outline=LIGHT, where=f"карта-узел {i + 1}")
        if i:
            arrow(d, xs[i - 1] + node_w, cy1, xs[i], cy1, col=LIGHT, wd=5)

    y2 = 340
    box(d, 40, y2, W_PX - 80, 70,
        ["Один и тот же вопрос на каждом шаге: чем ручаемся за то, что получилось"],
        PALE, tc=DEEP, sz=19, outline=LIGHT, where="карта-итог")

    save(im, "n04-karta-zanyatiya.png")


if __name__ == "__main__":
    n04_karta_zanyatiya()
    report()
