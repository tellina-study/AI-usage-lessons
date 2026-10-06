#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сводит заголовки в deck*.yaml с заголовками слайдов — слайд источник истины.

Зачем заведено (Лекция 6, 2026-10-06). Расхождение «каркас отстал от слайдов»
на одной лекции сработало трижды, и каждый раз по-разному:

1. сборщик первой половины держал видимый текст литералами и правок слайдов
   не видел вовсе;
2. сборщик второй половины брал медиа из каркаса, а не из слайда;
3. сборщик второй половины брал ЗАГОЛОВОК из каркаса — девять правок стилиста
   не дошли бы до экрана.

После третьего случая сборщик научили брать заголовок из слайда. Но каркас при
этом остался со старыми заголовками, и теперь врёт уже он: читающий каркас
видит не то, что на экране. Переделка девяти разделов разом сделала это
расхождение массовым — отсюда инструмент.

Правит ТОЛЬКО строку `title:` внутри блока `- id: sNN`. Ничего больше не
трогает: ни комментарии, ни порядок, ни другие поля — поэтому работает
текстовой заменой, а не через yaml.dump (который снёс бы комментарии, которыми
каркас этой лекции насыщен).

Запуск:
    python3 tools/presentation-build/sync_deck_titles.py <каталог лекции>
    python3 tools/presentation-build/sync_deck_titles.py library/lectures/lec-06
    ... --apply     записать изменения (без флага — только показать)
"""
import glob
import os
import re
import sys


def slide_titles(lecture_dir):
    """id слайда -> заголовок из фронтматтера его файла."""
    out = {}
    for path in glob.glob(os.path.join(lecture_dir, "slides", "s*.md")):
        m = re.match(r"(s\d+)", os.path.basename(path))
        if not m:
            continue
        head = open(path, encoding="utf-8").read().split("---")
        if len(head) < 2:
            continue
        t = re.search(r'^title:\s*"(.*?)"\s*$', head[1], re.M)
        if t:
            out[m.group(1)] = t.group(1)
    return out


def sync_file(deck_path, titles, apply_changes):
    text = open(deck_path, encoding="utf-8").read()
    # блок слайда = от «- id: sNN» до следующего «- id:» или конца файла
    pattern = re.compile(r"(^  - id:\s*(s\d+)\s*$)(.*?)(?=^  - id:|\Z)", re.M | re.S)
    changed = []

    def fix(match):
        head, sid, body = match.group(1), match.group(2), match.group(3)
        want = titles.get(sid)
        if want is None:
            return match.group(0)
        t = re.search(r'^(    title:\s*)(.*?)\s*$', body, re.M)
        if not t:
            return match.group(0)
        have = t.group(2).strip().strip('"')
        if have == want:
            return match.group(0)
        changed.append((sid, have, want))
        body = body[:t.start()] + f'{t.group(1)}"{want}"' + body[t.end():]
        return head + body

    new = pattern.sub(fix, text)
    if apply_changes and changed:
        open(deck_path, "w", encoding="utf-8").write(new)
    return changed


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    apply_changes = "--apply" in argv
    if not args:
        print(__doc__)
        return 2
    lecture_dir = args[0].rstrip("/")
    titles = slide_titles(lecture_dir)
    if not titles:
        print(f"слайдов не найдено в {lecture_dir}/slides/")
        return 1

    total = 0
    for deck in sorted(glob.glob(os.path.join(lecture_dir, "deck*.yaml"))):
        changed = sync_file(deck, titles, apply_changes)
        if changed:
            print(f"\n{os.path.basename(deck)} — расхождений {len(changed)}:")
            for sid, have, want in changed:
                print(f"  {sid}")
                print(f"    каркас: {have}")
                print(f"    слайд : {want}")
            total += len(changed)

    print(f"\nвсего расхождений: {total}", end="")
    print("  — записано" if apply_changes and total else
          ("  — показ без записи, повторите с --apply" if total else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
