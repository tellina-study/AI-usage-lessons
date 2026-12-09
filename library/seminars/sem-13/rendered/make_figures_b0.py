#!/usr/bin/env python3
"""Программные схемы открытия/закрытия Семинара 13 после переделки на три
блока (issue #361, Фаза 4 — слайды n01-n09/n94-n98).

Тулкит — общий `tools/seminar-build/fig_toolkit.py` (канон `tools/seminar-
production/README.md` §7), по образцу прежней `make_figures_intro.py`
(четырёхкейсовая версия, issue #358 — оставлена в репозитории нетронутой
как история производства, canon §8.4, и больше не читается сборщиком этого
занятия для n04/n98, см. фронтматтер соответствующих слайдов).

Префикс файлов — `b0-`, не `n04-`/`n98-`: правка CLAUDE.md/брифа Блока 0
просила новые схемы именовать по смыслу, а не по номеру слайда, который
при параллельной работе трёх других сессий блоков может ещё сдвинуться
буквенным хвостом (канон `tools/seminar-production/README.md` §1).

Две фигуры:

    b0-karta-zanyatiya.png     n04 — карта занятия: три стадии одного цикла
                               картинки у процесса (рождение кадра → кадр в
                               серии → готовый кадр), под каждой — блок,
                               который её разбирает. БЕЗ минут (правило
                               CLAUDE.md «No Timing / No Methodology in
                               Slides»).
    b0-tsikl-provereno.png    n98 — тот же цикл закрытия: три стадии, но
                               общий вывод занятия — отдельной золотой
                               плашкой под схемой, а не новым узлом.

Заголовок слайду в обоих случаях даёт `# ...` markdown-файла — фигура не
рисует собственный `head()` поверх него (правило, записанное уже в прежней
`make_figures_intro.py`: второй заголовок внутри фигуры — дублирование).

Запуск (из своей папки):

    cd library/seminars/sem-13/rendered
    python3 make_figures_b0.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "seminar-build"))
from fig_toolkit import *  # noqa: F401,F403

W_PX = 1700

STAGES = [
    ("Рождение кадра", "Блок 1 — кадр по перечню требований"),
    ("Кадр в серии", "Блок 2 — узнаваемость линейки материалов"),
    ("Готовый кадр", "Блок 3 — очистка и редактирование изображений"),
]


def _stage_row(d, y1, h1, fill_last, sz=19):
    n = len(STAGES)
    gap = 56
    node_w = (W_PX - 80 - gap * (n - 1)) // n
    xs = [40 + i * (node_w + gap) for i in range(n)]
    cy1 = y1 + h1 / 2
    fo = f(sz, True)
    pad = 18
    for i, (stage, block) in enumerate(STAGES):
        fc = GOLD if (fill_last and i == n - 1) else SURF
        lines = [stage] + wrap(d, block, fo, node_w - 2 * pad)
        box(d, xs[i], y1, node_w, h1, lines, fc, tc=DEEP, sz=sz,
            outline=LIGHT, where=f"карта-узел {i + 1}")
        if i:
            arrow(d, xs[i - 1] + node_w, cy1, xs[i], cy1, col=LIGHT, wd=5)
    return xs, node_w


def b0_karta_zanyatiya():
    # Высота холста поднята с прежних 440 до 760 — слайд n04 не несёт
    # конкурирующих текстовых блоков (`## Visual` пуст), и `g_content`
    # отводит фигуре там ПОЛНУЮ оставшуюся высоту слайда (не 4.3″-потолок
    # обычного содержательного слайда), а прежний холст 1700×440 (пропорция
    # 3,86:1) при ширине во весь слайд давал высоту заметно ниже отведённой —
    # нижняя половина слайда оставалась пустой (visual sweep, issue #361,
    # правка владельца «иллюстрации мелкие»). 760 даёт пропорцию ≈2,24:1,
    # близкую к отведённому месту, и крупнее остаётся шрифт внутри узлов.
    H = 760
    im = Image.new("RGB", (W_PX, H), W)
    d = ImageDraw.Draw(im)
    intro_fo = f(21)
    intro = wrap(d, "три момента, в которых решение процесса можно проверить, "
                    "прежде чем кадр уйдёт наружу — сегодняшнее занятие "
                    "разбирает каждый отдельным блоком", intro_fo, W_PX - 80)
    lines_at(d, 40, 30, intro, intro_fo, LIGHT, 30)
    y1 = 30 + len(intro) * 30 + 34
    h1 = 420
    _stage_row(d, y1, h1, fill_last=False, sz=24)
    y2 = y1 + h1 + 40
    fo2 = f(22, True)
    concl = wrap(d, "Один и тот же вопрос на каждой стадии: чем процесс "
                    "ручается за то, что получившийся кадр — то, что "
                    "требовалось", fo2, W_PX - 80 - 36)
    box(d, 40, y2, W_PX - 80, H - y2 - 30, concl, PALE, tc=DEEP, sz=22,
        outline=LIGHT, where="карта-итог")
    save(im, "b0-karta-zanyatiya.png")


def b0_tsikl_provereno():
    im = Image.new("RGB", (W_PX, 460), W)
    d = ImageDraw.Draw(im)
    d.text((40, 22),
           "тот же цикл, что открывал занятие — девять тактов на трёх "
           "стадиях измерили, чем каждая держится, а чем нет",
           font=f(18), fill=LIGHT)
    _stage_row(d, 120, 170, fill_last=True)
    y2 = 340
    box(d, 40, y2, W_PX - 80, 90,
        ["Внешняя убедительность кадра ничего не доказывает — ручаться "
         "можно ровно в той мере, в какой кадр проверен числом"],
        GOLD, tc=DEEP, sz=19, outline=None, where="цикл-вывод")
    save(im, "b0-tsikl-provereno.png")


if __name__ == "__main__":
    b0_karta_zanyatiya()
    b0_tsikl_provereno()
    report()
