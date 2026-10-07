#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Холостой прогон раскладок: ловит разрыв договора между слайдом и кодом.

Зачем заведено (Лекция 6, 2026-10-06). Раскладки деки предъявляют тексту
договор, который нигде не записан: сколько блоков видимого текста слайд обязан
иметь и какой формы каждый. Переделка лекции под новую ось сократила текст — и
договор порвался в трёх разных местах, каждое со своим почерком:

1. **блоков меньше, чем нужно** — сборка падает с IndexError (7 слайдов);
2. **блоков больше, чем читает раскладка** — лишний блок молча не рисуется,
   ошибки нет вовсе, текст просто исчезает с экрана (найдено на s26 и s03);
3. **блок не той формы** — раскладка ждёт «Лид: пункт · пункт · пункт», а
   получает фразу без двоеточия, и падает уже в другом месте (s29).

Вычитать этот договор регулярными выражениями по коду не выходит: часть
раскладок раскладывает блоки по локальным переменным, и обращения `md.lines[N]`
в них не видно. Поэтому инструмент не разбирает код, а **выполняет** каждую
раскладку в отдельности на пустой презентации и смотрит, что произойдёт.

Прогон одной раскладки дешевле полной сборки в десятки раз, и главное —
сообщает обо ВСЕХ сломанных слайдах сразу, а не об одном первом, как сборка.

Что сообщается:
  ПАДАЕТ   — раскладка выбросила исключение, сборка на этом слайде встанет;
  ТЕРЯЕТ   — слайд содержит блоки, до которых раскладка не дотянулась.

Проверка «теряет» приблизительная: она сверяет число блоков слайда с числом
блоков, которых коснулась раскладка, и для слайдов с таблицей считает таблицу
отдельно. Ложное срабатывание возможно; молчание — нет.

Запуск:
    python3 tools/presentation-build/dry_run_layouts.py <каталог лекции>
    python3 tools/presentation-build/dry_run_layouts.py library/lectures/lec-06
"""
import importlib.util
import inspect
import os
import re
import sys
import traceback


def load_builder(path):
    name = os.path.splitext(os.path.basename(path))[0]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def visible_block_count(md):
    """Сколько блоков видимого текста у слайда по мнению самого загрузчика."""
    n = len(getattr(md, "lines", []) or [])
    if getattr(md, "table", None):
        n += 1
    return n


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    lecture = argv[0].rstrip("/")
    rendered = os.path.join(lecture, "rendered")
    if not os.path.isdir(rendered):
        print(f"нет каталога {rendered}")
        return 1

    # сборщики запускаются из своего каталога: они ищут слайды по путям от него
    cwd = os.getcwd()
    os.chdir(rendered)
    sys.path.insert(0, ".")

    broken, lossy, unchecked, ok = [], [], [], 0
    try:
        from pptx import Presentation
        from pptx.util import Inches
        for builder_file in sorted(f for f in os.listdir(".")
                                   if re.fullmatch(r"build_.*_p\d\.py", f)):
            mod = load_builder(builder_file)
            for fname in sorted(dir(mod)):
                # Слайды с буквенным хвостом (`s09a`, `s13a`) — вставки
                # внутрь уже пронумерованного ряда: номера соседей
                # завязаны на маркеры главы и ключи каркаса, поэтому
                # вставка получает букву. Без хвоста в шаблоне их
                # раскладки молча не прогонялись бы вовсе.
                m = re.fullmatch(r"build_(s\d+[a-z]?)", fname)
                if not m:
                    continue
                sid = m.group(1)
                fn = getattr(mod, fname)
                try:
                    md = mod.load_slide_md(sid)
                except Exception as exc:
                    broken.append((sid, builder_file, f"слайд не прочитан: {exc}"))
                    continue
                touched = set()
                lines = getattr(md, "lines", []) or []

                class Watched(list):
                    def __getitem__(self, i):
                        if isinstance(i, int):
                            touched.add(i if i >= 0 else len(self) + i)
                        else:
                            touched.update(range(*i.indices(len(self))))
                        return list.__getitem__(self, i)

                    def __iter__(self):
                        # Дивайдеры читают блоки ПЕРЕБОРОМ, а не по номеру:
                        # `next(l for l in md.lines if ...)`. Без этого все
                        # четыре дивайдера лекции показывались как теряющие
                        # весь текст — ложная тревога, которая обесценивает
                        # инструмент быстрее, чем пропущенная ошибка.
                        touched.update(range(len(self)))
                        return list.__iter__(self)

                # Часть сборщиков отдаёт неизменяемую запись (namedtuple):
                # слежение за блоками туда не вписать. Падения ловятся всё
                # равно, потери в таких слайдах просто не проверяются —
                # сказано в отчёте отдельной строкой, а не замолчано.
                watched = True
                try:
                    md.lines = Watched(lines)
                except (AttributeError, TypeError):
                    watched = False
                p = Presentation()
                # SLIDE_W/H у сборщиков — в дюймах, а pptx ждёт целые EMU
                p.slide_width = Inches(mod.SLIDE_W)
                p.slide_height = Inches(mod.SLIDE_H)
                try:
                    # Половины деки зовут раскладки по-разному: первая
                    # fn(p), вторая fn(p, sp, md) — спецификация слайда из
                    # каркаса плюс сам слайд. Берём по числу аргументов.
                    nargs = len(inspect.signature(fn).parameters)
                    if nargs >= 3:
                        spec = mod.load_deck().get(sid, {}) if hasattr(mod, "load_deck") else {}
                        fn(p, spec, md)
                    else:
                        fn(p)
                    ok += 1
                except Exception:
                    tb = traceback.format_exc().strip().split("\n")[-1]
                    broken.append((sid, builder_file, tb))
                    continue
                if not watched:
                    unchecked.append(sid)
                    continue
                total = visible_block_count(md)
                reached = len(touched) + (1 if getattr(md, "table", None) else 0)
                if total > reached:
                    lossy.append((sid, builder_file, total, reached))

    finally:
        os.chdir(cwd)

    if broken:
        print("ПАДАЕТ — сборка на этих слайдах встанет:\n")
        for sid, f, why in broken:
            print(f"  {sid:<6} [{f}]  {why}")
        print()
    if lossy:
        print("ТЕРЯЕТ — блоки, до которых раскладка не дотянулась "
              "(молча, без ошибки):\n")
        for sid, f, total, reached in lossy:
            print(f"  {sid:<6} [{f}]  блоков {total}, "
                  f"раскладка читает {reached}, теряется {total - reached}")
        print()
    if unchecked:
        print(f"на потерю текста НЕ проверены (неизменяемая запись у загрузчика): "
              f"{len(unchecked)} — {', '.join(unchecked)}\n")
    print(f"раскладок прогнано успешно: {ok} · падает: {len(broken)} · "
          f"теряет текст: {len(lossy)}")
    return 1 if (broken or lossy) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
