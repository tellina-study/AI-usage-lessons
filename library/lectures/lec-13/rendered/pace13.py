#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Замер темпа речи Лекции 13 — один счёт произносимых слов на все артефакты.

Зачем отдельный файл. Темп считался в этом производстве четыре раза и четыре
раза давал разные числа: менялось не содержание речи, а определение слова —
попадали ли в счёт ремарки в квадратных скобках, знаки выделения, дефисы.
Сравнивать такие числа между собой нельзя, а именно это и делалось. Здесь
определение закреплено один раз, и `selftest()` его держит: падает тест —
отчёт не печатается.

Что считается произносимым. Тело раздела речи (`## sNN — … · N мин`) без:
  * ремарок и переходов в квадратных скобках — `[пауза 3 секунды]`,
    `[Переход на s02]`, `[указываю на левую панель]`: это не произносится;
  * знаков разметки `* _ ` # > |` — выделение не слово;
  * горизонтальных линеек `---` и строк заголовков.
Слово — пробельный токен, в котором есть буква или цифра. Дефис внутри слова
слово не делит: «Dallas-Houston» это один токен, как и прозвучит.

Единица меток. Шаг 0.1 минуты, вверх. Это не косметика: при шаге 0.5 сумма
по 52 разделам набирает лишних шесть минут одним округлением.

Предел темпа. 95 слов/мин — жёсткий потолок на фрагмент из
`.claude/agents/speech-writer.md`; целевая вилка курса там же 60–80, в
`tools/lecture-production/README.md` — 70–80. Потолок и цель это разные
числа, и ключ `--wpm` существует ровно поэтому: цифра в отчёте всегда
названа вместе с тем, от какого норматива она посчитана.

Метка не укорачивается ниже той, что уже стоит: раздел, которому речь
отводит две минуты при объёме на одну, тратит их на паузы и вопросы зала.
"""
import argparse
import math
import os
import re
import sys

HDR = re.compile(r'^##\s+(s\d+[a-z]?)\s+—\s+(.*?)·\s*([\d.]+)\s*(?:мин|min)\s*$')
RU_PARTS = ["speech.md", "speech-part2.md", "speech-part3.md"]
EN_PARTS = ["speech.en.md", "speech-part2.en.md", "speech-part3.en.md"]


def spoken_words(body):
    """Число произносимых слов в теле раздела."""
    text = '\n'.join(body)
    text = re.sub(r'\[[^\]]*\]', ' ', text)
    text = re.sub(r'[*_`#>|]', ' ', text)
    text = text.replace('---', ' ')
    return len([w for w in text.split() if re.search(r'[0-9A-Za-zА-Яа-яЁё]', w)])


def parse(paths):
    """[(ключ, метка, слов)] по файлам речи, в порядке следования."""
    out, cur = [], None
    for path in paths:
        with open(path, encoding='utf-8') as fh:
            for line in fh:
                m = HDR.match(line.rstrip())
                if m:
                    cur = {'key': m.group(1), 'label': float(m.group(3)),
                           'file': os.path.basename(path), 'body': []}
                    out.append(cur)
                    continue
                if cur is None:
                    continue
                if line.startswith('## '):
                    cur = None
                    continue
                cur['body'].append(line.rstrip('\n'))
    for s in out:
        s['words'] = spoken_words(s.pop('body'))
    return out


def proposal(sections, cap, step=0.1):
    for s in sections:
        need = math.ceil(s['words'] / cap / step) * step
        s['new'] = round(max(need, s['label']), 1)
    return sections


def selftest():
    body = [
        "Здравствуйте. Прежде чем мы скажем первое слово — посмотрите сюда.",
        "",
        "[пауза 3 секунды]",
        "",
        "**Декабрь 2024.** Трасса Dallas-Houston.",
        "---",
        "[Переход на s02]",
    ]
    # Девять слов первой строки (тире — не слово) и четыре второй: ремарки,
    # линейка и переход в счёт не идут.
    got = spoken_words(body)
    assert got == 13, f"счёт произносимых слов: ожидалось 13, получено {got}"
    assert spoken_words(["[Переход на s02]"]) == 0, "ремарка попала в счёт"
    assert spoken_words(["Dallas-Houston"]) == 1, "дефис разделил слово"
    assert spoken_words(["**жирный**"]) == 1, "знаки выделения попали в счёт"
    assert HDR.match("## s12a — Карьер: вывоз вскрыши · 2.5 мин"), "заголовок RU"
    assert HDR.match("## s12a — Open pit: overburden · 2.5 min"), "заголовок EN"
    assert not HDR.match("## Части речи"), "служебный заголовок принят за раздел"
    one = proposal([{'key': 's', 'label': 1.0, 'words': 200}], 95.0)[0]
    assert one['new'] == 2.2, f"предложение метки: ожидалось 2.2, получено {one['new']}"
    two = proposal([{'key': 's', 'label': 3.0, 'words': 100}], 95.0)[0]
    assert two['new'] == 3.0, "метка укорочена ниже уже стоящей"
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--wpm', type=float, default=95.0,
                    help='норматив темпа, слов/мин (95 — жёсткий потолок на фрагмент)')
    ap.add_argument('--lang', choices=('ru', 'en'), default='ru')
    ap.add_argument('--quiet', action='store_true', help='только итоги')
    args = ap.parse_args()

    try:
        selftest()
    except AssertionError as exc:
        print(f"САМОПРОВЕРКА НЕ ПРОШЛА: {exc}", file=sys.stderr)
        print("Отчёт не печатается — определение слова сломано.", file=sys.stderr)
        return 2

    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    paths = [os.path.join(root, f) for f in (RU_PARTS if args.lang == 'ru' else EN_PARTS)]
    missing = [p for p in paths if not os.path.exists(p)]
    if missing:
        print("нет файлов речи: " + ", ".join(os.path.basename(p) for p in missing),
              file=sys.stderr)
        return 2

    secs = proposal(parse(paths), args.wpm)
    if not args.quiet:
        print(f"{'кадр':6} {'слов':>6} {'метка':>6} {'темп':>7} {'надо':>6} {'темп':>7}")
        for s in secs:
            print(f"{s['key']:6} {s['words']:6} {s['label']:6} "
                  f"{s['words']/s['label']:7.1f} {s['new']:6} {s['words']/s['new']:7.1f}")
        print()
    total_w = sum(s['words'] for s in secs)
    old = sum(s['label'] for s in secs)
    new = sum(s['new'] for s in secs)
    over_old = [s['key'] for s in secs if s['words'] / s['label'] > args.wpm + 1e-6]
    over_new = [s['key'] for s in secs if s['words'] / s['new'] > args.wpm + 1e-6]
    print(f"разделов: {len(secs)}   произносимых слов: {total_w}")
    print(f"норматив темпа для счёта: {args.wpm:g} слов/мин")
    print(f"метки сейчас: {old:.1f} мин -> {total_w/old:.1f} слов/мин, "
          f"выше норматива разделов: {len(over_old)}")
    print(f"метки по объёму: {new:.1f} мин -> {total_w/new:.1f} слов/мин, "
          f"выше норматива разделов: {len(over_new)}")
    if over_new:
        print("  не уложились: " + ", ".join(over_new))
    return 0


if __name__ == '__main__':
    sys.exit(main())
