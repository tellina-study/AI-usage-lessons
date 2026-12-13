#!/usr/bin/env python3
"""Читатель графы «несущая» в замке чисел — и сверка её с выделением `key` на кадрах.

ЗАЧЕМ. Диспетчер предложил завести в замке поле `ne_glavnoe`. ПОЛЕ УЖЕ ЕСТЬ —
графа «несущая», и значит пробел был не в поле, а в ЧИТАТЕЛЕ: её никто не
читал программой. Замок говорит про каждое число, ломает ли его сдвиг вывод
раздела; кадр говорит то же самое выделением `key`. Два утверждения об одном,
и до этой программы они не сверялись ни разу.

ГРАФА СТОИТ В РАЗНЫХ ТАБЛИЦАХ НА РАЗНЫХ МЕСТАХ, И ЭТО ЗАМЕРЕНО:
в четырёх таблицах записей (`| утверждение | значение | где | несущая |
почему |`) она третья, а в таблице маркеров (`| маркер | что в нём подвижно |
несущая | почему |`) — ВТОРАЯ. Читатель с постоянным номером колонки брал бы
у всей таблицы маркеров клетку «почему» вместо «несущая» — 14 строк, а не 4,
как я оценил сначала. Поэтому колонка ищется ПО ШАПКЕ, и таблица без неё
называется вслух, а не пропускается.

ТРИ ЗНАЧЕНИЯ И НИ ОДНОГО ЧЕТВЁРТОГО: `да`, `нет`, `не определено`. Любое
другое — ОТКАЗ с адресом и дословной клеткой. Молча прочитать незнакомое
значение как «нет» значит производить ложный ноль: «не определено» и «нет»
требуют разных действий, и слить их — потерять ровно те записи, которые
кто-то не смог решить.

ЧЕГО ЭТА ПРОГРАММА НЕ ПРОВЕРЯЕТ:
  · ВЕРНОСТЬ пометки «несущая» — ломает ли сдвиг значения вывод раздела,
    решает чтение раздела, а не эта программа;
  · принадлежность записи замка кадру: в графе «где» стоят ссылки вида
    «A + Р-19/1» и «указание диспетчера», опознавателя кадра там нет вовсе.
    Поэтому сверка с кадрами идёт ПО ЗНАЧЕНИЮ ЧИСЛА, и это слабый ключ:
    одно и то же число может стоять на двух кадрах про разное, а записанное
    прописью не найдётся вовсе. Несовпадение здесь — повод посмотреть, НЕ
    вердикт, и печатается оно именно так;
  · сами кадры без записи в замке — это работа `sverka_podvalov.py`.
"""
import pathlib
import re
import sys

import otchyot

HERE = pathlib.Path(__file__).resolve().parent
ZAMOK = HERE.parent / "rework" / "numbers-lock"
SLAJDY = HERE.parent / "slides"

SHAPKA = "несущая"
ZNACHENIYA = ("да", "нет", "не определено")


def chisto(kletka: str) -> str:
    """Клетка без разметки: звёздочки, обратные кавычки, края."""
    return re.sub(r"[*`]", "", kletka).strip().lower()


def kletki(stroka: str):
    return [c.strip() for c in stroka.strip().strip("|").split("|")]


def shapka_li(stroka: str) -> bool:
    """Шапка — строка, где клетка РАВНА «несущая», а не содержит её в прозе.

    Строка 160 замка несёт слово «несущая» внутри клетки «почему» («две из
    трёх ненесущие… третья несущая»), и мой первый проход принял её за шапку
    и упал. Равенство клетки, а не вхождение в строку.
    """
    return any(chisto(k) == SHAPKA for k in kletki(stroka))


def tablicy(tekst: str):
    """(номер строки шапки, место графы, строки данных) по каждой таблице."""
    out, stroki = [], tekst.splitlines()
    i = 0
    while i < len(stroki):
        s = stroki[i]
        if s.strip().startswith("|") and shapka_li(s):
            mesto = next(n for n, k in enumerate(kletki(s)) if chisto(k) == SHAPKA)
            dannye, j = [], i + 1
            while j < len(stroki) and stroki[j].strip().startswith("|"):
                if not re.fullmatch(r"[\s|:-]+", stroki[j]):
                    dannye.append((j + 1, stroki[j]))
                j += 1
            out.append((i + 1, mesto, dannye))
            i = j
        else:
            i += 1
    return out


def bez_grafy(tekst: str):
    """Таблицы, похожие на записи замка, но графы «несущая» не имеющие."""
    net, stroki = [], tekst.splitlines()
    for n, s in enumerate(stroki, 1):
        if not s.strip().startswith("|") or shapka_li(s):
            continue
        k = [chisto(c) for c in kletki(s)]
        if "утверждение" in k or "маркер" in k:
            net.append((n, k))
    return net


def chitat(katalog=None):
    """(записи, отказы, таблицы без графы) по всему замку.

    `katalog` — для самопроверки: НАСТОЯЩИЙ замок сейчас не имеет ни одной
    нечитаемой строки, значит ветка отказа на нём не исполняется вовсе, и
    проба по нему был бы утверждением о признаке, которого она не касается.
    """
    zapisi, otkazy, bez = [], [], []
    for f in sorted((katalog or ZAMOK).glob("*.md")):
        tekst = f.read_text(encoding="utf-8")
        for _, mesto, dannye in tablicy(tekst):
            for nomer, stroka in dannye:
                k = kletki(stroka)
                if mesto >= len(k):
                    otkazy.append((f.name, nomer, "строка короче шапки — "
                                   f"клеток {len(k)}, графа на месте {mesto}"))
                    continue
                syro = k[mesto]
                v = chisto(syro)
                if v not in ZNACHENIYA:
                    otkazy.append((f.name, nomer,
                                   f"значение графы не одно из трёх: {syro!r}"))
                    continue
                zapisi.append((f.name, nomer, v, k[0], k[1] if len(k) > 1 else ""))
        for nomer, k in bez_grafy(tekst):
            bez.append((f.name, nomer, k[0][:40]))
    return zapisi, otkazy, bez


def chisla_kadrov():
    """Числа кадров, помеченных `key: true`, — по значению, не по адресу."""
    kluchevye = {}
    for f in sorted(SLAJDY.glob("s*.md")):
        tekst = f.read_text(encoding="utf-8")
        blok = []
        for s in tekst.splitlines():
            if re.match(r"\s*-\s+label:", s):
                blok = [s]
            elif blok and re.match(r"\s+(value|note|key):", s):
                blok.append(s)
                if "key:" in s and "true" in s:
                    for b in blok:
                        for m in re.finditer(r"[0-9][0-9  .,]*[0-9]|[0-9]", b):
                            kluchevye.setdefault(m.group().strip(), set()).add(f.name)
    return kluchevye


def projti(potok=None):
    zapisi, otkazy, bez = chitat()
    kluchevye = chisla_kadrov()
    telo = []
    schet = {z: 0 for z in ZNACHENIYA}
    for *_, v, _, _ in [(0, 0, z[2], z[3], z[4]) for z in zapisi]:
        schet[v] += 1
    telo.append("ГРАФА ПРОЧИТАНА ПО ШАПКЕ, НЕ ПО НОМЕРУ КОЛОНКИ:")
    telo.append(f"  записей: {len(zapisi)} — "
                + " · ".join(f"{z}: {schet[z]}" for z in ZNACHENIYA))
    if otkazy:
        telo.append("")
        telo.append(f"ОТКАЗ — записей с нечитаемой графой: {len(otkazy)}. "
                    "Молча прочитать их как «нет» значит производить ложный ноль:")
        for fn, nomer, pr in otkazy:
            telo.append(f"  · {fn}:{nomer} — {pr}")
    if bez:
        telo.append("")
        telo.append(f"ТАБЛИЦЫ ЗАПИСЕЙ БЕЗ ГРАФЫ «несущая»: {len(bez)} — "
                    "названы, а не пропущены:")
        for fn, nomer, pervaya in bez:
            telo.append(f"  · {fn}:{nomer} (первая клетка: {pervaya})")

    # Сверка с кадрами ПО ЗНАЧЕНИЮ — слабый ключ, и печатается как повод,
    # а не как вердикт.
    stolknoveniya, podavleno = [], []
    for fn, nomer, v, utv, znach in zapisi:
        if v != "нет":
            continue
        for m in re.finditer(r"[0-9][0-9  .,]*[0-9]|[0-9]", znach):
            ch = m.group().strip()
            if len(ch) < 2 or ch not in kluchevye:
                continue
            # ГОД ИЗМЕРИМЫМ УТВЕРЖДЕНИЕМ НЕ ЯВЛЯЕТСЯ — решение не новое, оно
            # уже стоит правилом в `bazy.py` (таблица NE_CHISLO), и здесь
            # применяется то же, а не заводится второе. Подавление ПЕЧАТАЕТСЯ:
            # молчаливое подавление само производит ложный ноль (урок propis).
            if re.fullmatch(r"(19|20)[0-9]{2}", ch):
                podavleno.append((fn, nomer, ch, "год, а не измеримая величина"))
                continue
            stolknoveniya.append((fn, nomer, ch, sorted(kluchevye[ch]), utv[:50]))
            break
    telo.append("")
    if stolknoveniya:
        telo.append(f"ПОВОД ПОСМОТРЕТЬ ГЛАЗАМИ — {len(stolknoveniya)}: замок пишет "
                    "«несущая: нет», а на кадре это число несёт выделение `key`.")
        telo.append("  Выделение обещает несущесть, которую замок отрицает. "
                    "Ключ слабый (совпадение значения), поэтому это НЕ вердикт:")
        for fn, nomer, ch, gde, utv in stolknoveniya:
            telo.append(f"  · {ch} — {fn}:{nomer} «{utv}» ↔ {', '.join(gde)}")
    else:
        telo.append("Столкновений «несущая: нет» с выделением `key` не найдено. "
                    "Ключ слабый, поэтому это НЕ доказательство их отсутствия.")
    if podavleno:
        telo.append("")
        telo.append(f"ПОДАВЛЕНО СОВПАДЕНИЙ: {len(podavleno)} — печатаются, а не "
                    "выбрасываются молча (молчаливое подавление само производит "
                    "ложный ноль):")
        for fn, nomer, ch, pr in podavleno:
            telo.append(f"  · {ch} — {fn}:{nomer} — {pr}")

    otchyot.pechat(
        "ГРАФА «НЕСУЩАЯ»: ЧТЕНИЕ ЗАМКА И СВЕРКА С ВЫДЕЛЕНИЕМ НА КАДРАХ",
        telo,
        ["верность самой пометки — ломает ли сдвиг вывод раздела, решает чтение",
         "принадлежность записи кадру: в графе «где» опознавателя кадра нет, "
         "сверка идёт по значению числа и это СЛАБЫЙ ключ",
         "числа, записанные прописью: по значению они не находятся вовсе",
         "кадры без записи в замке — это работа sverka_podvalov.py"],
        ohvat=(len(zapisi), len(zapisi) + len(otkazy)),
        potok=potok)
    if otkazy:
        return 3        # нечитаемая графа — старше находок
    return 2 if stolknoveniya else 0


def samoproverka() -> int:
    proby, upali = [], []

    def proba(imya, uslovie):
        proby.append(imya)
        if not uslovie:
            upali.append(imya)

    proba("шапка опознаётся РАВЕНСТВОМ клетки",
          shapka_li("| утверждение | значение | где | несущая | почему |"))
    # Разностная, куплена падением моего же первого прохода на строке 160.
    proba("слово «несущая» В ПРОЗЕ клетки шапкой НЕ делает",
          not shapka_li("| маркер | что подвижно | **да** | третья несущая: вывод |"))
    proba("разделитель строкой данных не считается",
          not tablicy("| а | несущая |\n|---|---|\n")[0][2])
    # Место графы читается у КАЖДОЙ таблицы своё.
    t5 = tablicy("| утверждение | значение | где | несущая | почему |\n"
                 "|---|---|---|---|---|\n| у | з | г | **нет** | п |\n")
    t4 = tablicy("| маркер | что подвижно | несущая | почему |\n"
                 "|---|---|---|---|\n| м | ч | **да** | п |\n")
    proba("в таблице из 5 колонок графа третья", t5[0][1] == 3)
    proba("в таблице из 4 колонок графа ВТОРАЯ", t4[0][1] == 2)
    proba("постоянный номер колонки дал бы разное", t5[0][1] != t4[0][1])
    # Значения: три и ни одного четвёртого.
    proba("разметка снимается", chisto("**не определено**") == "не определено")
    proba("«не определено» принимается", chisto("не определено") in ZNACHENIYA)
    proba("«нет данных» НЕ принимается", chisto("нет данных") not in ZNACHENIYA)
    proba("пустая клетка НЕ принимается", chisto("") not in ZNACHENIYA)
    # Настоящий замок читается, и читается не вхолостую.
    zapisi, otkazy, bez = chitat()
    proba("записи настоящего замка прочитаны", len(zapisi) > 10)
    proba("значения всех прочитанных записей — из трёх",
          all(v in ZNACHENIYA for *_, v, _, _ in
              [(0, 0, z[2], z[3], z[4]) for z in zapisi]))
    proba("отказы, если есть, несут адрес",
          all(isinstance(n, int) for _, n, _ in otkazy))
    # Кадры: ключевые числа находятся, иначе сверка пуста и это надо знать.
    proba("ключевые числа кадров извлечены", len(chisla_kadrov()) > 5)

    # НЕСУЩИЕ ПРОБЫ НА ВЕТКУ ОТКАЗА. Без них снятие проверки значений не
    # роняло НИ ОДНОЙ пробы из четырнадцати: три пробы выше мерят `chisto` и
    # кортеж значений и о ветке `chitat` не говорят ничего, а настоящий замок
    # нечитаемых строк не имеет, поэтому ветка на нём не исполняется.
    # Измерено ломкой, а не замечено при чтении (§2.3.51).
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        st = pathlib.Path(d)
        (st / "stend.md").write_text(
            "| утверждение | значение | где | несущая | почему |\n"
            "|---|---|---|---|---|\n"
            "| хорошая | 5 шт | A | **нет** | п |\n"
            "| ПЛОХАЯ | 7 шт | A | **нет данных** | п |\n"
            "| КОРОТКАЯ | 9 шт |\n", encoding="utf-8")
        z, o, _ = chitat(st)
        proba("незнакомое значение графы — ОТКАЗ, а не чтение как «нет»",
              any("не одно из трёх" in pr for _, _, pr in o))
        proba("ОТКАЗ несёт дословную клетку",
              any("нет данных" in pr for _, _, pr in o))
        proba("строка короче шапки — ОТКАЗ со своей причиной",
              any("короче шапки" in pr for _, _, pr in o))
        proba("годная строка стенда прочитана при двух отказах рядом",
              len(z) == 1 and z[0][2] == "нет")
        proba("отказ НЕ попадает в записи", len(z) + len(o) == 3)

    imena = sorted(proby)
    if len(set(imena)) != len(imena):
        print("ОТКАЗ: одноимённые пробы — счёт проб врёт.", file=sys.stderr)
        return 2
    print(f"проб: {len(proby)} — имена, а не только счёт:")
    for i in imena:
        print(f"  {'УПАЛА  ' if i in upali else 'прошла '} {i}")
    if upali:
        print(f"\nОТКАЗ: упало {len(upali)}", file=sys.stderr)
        return 2
    print(f"\nвсе пробы прошли. Записей в замке сейчас: {len(zapisi)}, "
          f"нечитаемых: {len(otkazy)}, таблиц без графы: {len(bez)}.")
    return 0


if __name__ == "__main__":
    if {"--samoproverka", "--selftest"} & set(sys.argv):
        sys.exit(samoproverka())
    sys.exit(projti())
