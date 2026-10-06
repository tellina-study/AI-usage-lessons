#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Плотность видимого текста слайда — в СТРОКАХ НА ЭКРАНЕ, не в абзацах.

Зачем заведено (Лекция 6, 2026-10-06). Три слайда закрытия были приняты по
отчёту «4 / 5 / 4 строки» и по моей собственной проверке, которая считала
абзацы разметки. На экране вышло 14 / 14 / 13 строк — втрое выше правила
курса (3–5 строк). Абзац в колонке 5–6 дюймов разворачивается в 3–7 строк,
и ни отчёт субагента, ни подсчёт абзацев этого не видят.

Оценка строк: знаки блока делятся на вместимость строки. Вместимость взята
из замера рендера Лекции 6 при 110 точках на дюйм: в текстовой колонке доли
0,54–0,62 помещается около 78 знаков. Полужирный и курсив на ширину влияют
слабо и не учитываются — погрешность оценки около одной строки, чего для
порога 3–5 достаточно.

Из подсчёта исключены: фронтматтер, заметки лектора, подпись под кадром
(строка курсивом) и золотая врезка — у врезки свой бюджет, она короткая по
построению.

Запуск:
    python3 tools/presentation-build/check_slide_density.py <файлы слайдов>
    python3 tools/presentation-build/check_slide_density.py library/lectures/lec-06/slides/*.md
"""
import re
import sys

CHARS_PER_LINE = 78   # замер по рендеру Лекции 6, 110 точек на дюйм
MAX_LINES = 5         # ОРИЕНТИР, не порог: жёсткий предел снят решением
                      # владельца 2026-10-06 («могут быть тяжёлые слайды»).
                      # Инструмент остаётся замером — показывает, где слайд
                      # тяжелеет. Настоящий предел физический: текст не должен
                      # наезжать сам на себя, это ловят предупреждения сборки.
MAX_LINES_PER_BLOCK = 2


def visible_blocks(text: str) -> list[str]:
    if "## Видимый текст слайда" not in text:
        return []
    vis = text.split("## Видимый текст слайда", 1)[1].split("## Заметки лектора")[0]
    out = []
    for raw in vis.split("\n\n"):
        b = raw.strip()
        if not b:
            continue
        if b.startswith("*") and b.endswith("*") and not b.startswith("**"):
            continue          # подпись под кадром
        out.append(b)
    return out


def est_lines(block: str) -> int:
    plain = re.sub(r"[*_`#]", "", block)
    return max(1, -(-len(plain) // CHARS_PER_LINE))   # деление с округлением вверх


def main(paths: list[str]) -> int:
    bad = 0
    for path in paths:
        try:
            blocks = visible_blocks(open(path, encoding="utf-8").read())
        except OSError as exc:
            print(f"{path}: не прочитан ({exc})")
            bad += 1
            continue
        if not blocks:
            continue
        per = [est_lines(b) for b in blocks]
        total = sum(per)
        flag = "" if total <= MAX_LINES else f"  ← тяжёлый ({total} строк)"
        print(f"{path.split('/')[-1]:<52} блоков {len(blocks)}  строк ~{total}{flag}")
        if total > MAX_LINES:
            bad += 1
        for b, n in zip(blocks, per):
            if n > MAX_LINES_PER_BLOCK:
                print(f"      блок ~{n} строк ({len(b)} знаков): {b[:70]}…")
    print(f"\nтяжёлых слайдов: {bad} из {len(paths)} — это замер, не дефект")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
