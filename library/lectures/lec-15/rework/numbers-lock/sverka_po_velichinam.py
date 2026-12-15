#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сверка НОВОЙ страницы замка со старыми ПО ВЕЛИЧИНЕ, а не по имени.

ЗАЧЕМ. Куплено 15.12.2026 на числе 264 460: новая страница назвала его «структурами,
определёнными экспериментом», старая страница тем же днём держала для этого предмета
264 050, а 264 460 — счёт ВСЕХ выпущенных записей. Обе величины настоящие, обе из одной
базы, различаются на 0,16%. Поиск по ИМЕНИ предмета этого не ловит: имя совпадало.
Ловится только так — взять каждое число новой страницы и показать все места старого
замка, где это число уже стоит, вместе с их контекстом, чтобы человек прочёл ПРЕДМЕТ.

ЧЕГО ЭТА ПРОГРАММА НЕ ДЕЛАЕТ: не судит, совпадает ли предмет, — она его ПОКАЗЫВАЕТ.
Решение остаётся за читающим. Не ищет чисел прописью. Не ищет числа, записанные иначе
(«260 млн» против «260 000 000»). Не проверяет верность самих записей.
"""
import re, sys, io, os, pathlib

PROBEL = "[\u0020\u00a0\u202f\u2009]"   # КЛАСС ПРОБЕЛОВ ТОЛЬКО \u-ЗАПИСЬЮ. Набранные
                                        # символы здесь трижды оказывались четырьмя
                                        # ОБЫЧНЫМИ пробелами: «нечувствительность к
                                        # пробелу» была объявлена и не существовала.
# Число: от двух знаков, с разделителями групп любым пробелом и десятичной запятой.
CHISLO = re.compile(r"(?<![0-9,. ])\d{1,3}(?:" + PROBEL + r"\d{3})+(?![0-9])"
                    r"|(?<![0-9,.])\d+,\d+(?![0-9])"
                    r"|(?<![0-9,.])\d{2,}(?![0-9,])")
# ГОД — НЕ ВЕЛИЧИНА. Первый прогон по настоящему замку дал 201 «совпадение», из них
# годы (2026 — 146 мест, 2025 — 100) и куски опознавателей публикаций (41586 из
# doi 10.1038/s41586-…, 9227 из arXiv) — то есть предикат ловил не величины. Стенд
# этого не показал: в нём стояло одно число и ни одной ссылки. Предикат сужен, и
# стенд дополнен нарочно испорченной строкой со ссылкой и годом.
GOD = re.compile(r"^(?:19|20)\d{2}$")
SSYLKA = re.compile(r"https?://\S+|doi\.org/\S+|arXiv:\S+|10\.\d{4,}/\S+")

def razlichima(ch):
    """Величина, у которой случайное совпадение что-то значит: 4+ цифр или дробная часть.

    ТРЕТЬЕ СУЖЕНИЕ ПРЕДИКАТА, И ОНО ПОСЛЕДНЕЕ. Двузначные стоят в замке по 20–130 раз
    каждое («12» — 129 мест, «10» — 104): прочесть их предметы — это перечитать замок
    целиком, а не сверить величину. Вопрос «не стоит ли 93 за другим предметом» ответа
    не имеет и иметь не может. Сужение режет ЧУВСТВИТЕЛЬНОСТЬ, и потому отброшенное
    ПЕЧАТАЕТСЯ числом, а не умалчивается: тихий порог читается как «сверено всё».
    """
    cifr = sum(c.isdigit() for c in ch)
    return cifr >= 4 or "," in ch


def velichiny_novoy(t):
    """Числа НОВОЙ страницы, стоящие В ПОЗИЦИИ ВЕЛИЧИНЫ: внутри **…** граф «Число»/«База».

    Жирным в этой форме набраны именно величины; прочий текст строки — утверждение,
    источник и дословная выписка, и числа оттуда величинами страницы не являются.
    """
    out = set()
    for kusok in re.findall(r"\*\*([^*]{1,80})\*\*", t):
        if SSYLKA.search(kusok):
            continue
        for m in CHISLO.finditer(kusok):
            if not GOD.match(m.group(0)):
                out.add(m.group(0))
    return out

def normalizovat(s):
    return re.sub(PROBEL, "\u0020", s)   # ЗАМЕНА — КОДОВОЙ ТОЧКОЙ. Набранный символ тут
                                          # был НЕРАЗРЫВНЫМ, и normalizovat заменяла
                                          # пробелы на неразрывный же: шаблон искал
                                          # NBSP там, где в замке обычный пробел, и
                                          # молча не находил ничего. Шестой ложный
                                          # ноль на пробеле за сутки.

def projti(novye, starye, potok=sys.stdout):
    staryy_tekst = {}
    for p in starye:
        staryy_tekst[p] = io.open(p, encoding="utf-8").read().split("\n")
    sovpalo = nesovpalo = 0
    for p in novye:
        t = io.open(p, encoding="utf-8").read()
        vse = velichiny_novoy(t)
        nabor = sorted((x for x in vse if razlichima(x)), key=lambda s: (-len(s), s))
        otbrosheno = sorted(x for x in vse if not razlichima(x))
        print(f"\n── {os.path.basename(p)}: величин прочитано {len(vse)}, "
              f"сверяется {len(nabor)}, НЕ СВЕРЯЕТСЯ {len(otbrosheno)} "
              f"(короче четырёх цифр и без дробной части): {', '.join(otbrosheno)}", file=potok)
        for ch in nabor:
            # ШАБЛОН СОБИРАЕТСЯ ИЗ ЧАСТЕЙ ЧИСЛА, А НЕ ЗАМЕНОЙ В ЭКРАНИРОВАННОЙ СТРОКЕ.
            # re.escape("264 050") даёт "264\\ 050" — пробел экранирован; замена пробела на
            # класс оставляла висячую косую ("264\\[…]050"), и шаблон не находил НИЧЕГО.
            # Пятый ложный ноль на пробеле за сутки и первый — внутри собственного прибора.
            pat = re.compile(r"(?<![0-9,.])"
                             + PROBEL.join(re.escape(x) for x in normalizovat(ch).split(" "))
                             + r"(?![0-9])")
            gde = []
            for sp, stroki in staryy_tekst.items():
                for i, s in enumerate(stroki, 1):
                    m = pat.search(s)
                    if m and not any(z.start() <= m.start() < z.end() for z in SSYLKA.finditer(s)):
                        gde.append((os.path.basename(sp), i, s.strip()[:150]))
            if gde:
                sovpalo += 1
                print(f"  ⚠ «{ch}» уже стоит в замке — {len(gde)} мест, ПРОЧТИ ПРЕДМЕТ:", file=potok)
                for f, i, s in gde[:4]:
                    print(f"      {f}:{i}  {s}", file=potok)
                if len(gde) > 4:
                    print(f"      … и ещё {len(gde)-4}", file=potok)
            else:
                nesovpalo += 1
    print(f"\nИТОГ: величин, уже стоящих в замке, — {sovpalo}; новых для замка — {nesovpalo}", file=potok)
    return 1 if sovpalo else 0

def stend():
    """СТЕНД С НАРОЧНО ИСПОРЧЕННЫМИ ДАННЫМИ.

    ВСЕ ПРОБЕЛЫ ЗДЕСЬ ЗАДАНЫ КОДОВОЙ ТОЧКОЙ. Прежняя редакция стенда держала их
    набранными символами — в данных пробы стоял неразрывный, в утверждении обычный,
    и стенд то проходил, то падал по причинам, не имеющим отношения к проверяемому.
    Стенд, который врёт о себе, хуже отсутствующего: он выдаёт разрешение.
    """
    import tempfile
    NBSP, SP = "\u00a0", "\u0020"
    ok = []
    with tempfile.TemporaryDirectory() as d:
        def zapisat(imya, text):
            put = os.path.join(d, imya)
            io.open(put, "w", encoding="utf-8").write(text)
            return put

        # 1. Тот самый случай: новая страница называет 264 460 «измеренным приборами»,
        #    старая держит для этого предмета 264 050, а 264 460 — счёт ВСЕХ записей.
        #    В старой странице пробел НЕРАЗРЫВНЫЙ, в новой — ОБЫЧНЫЙ: так и бывает.
        staraya = zapisat("staraya.md",
            f"| B3 | Экспериментальный PDB | **264{NBSP}050** структур (методология "
            f"«experimental»); счёт всех released записей (holdings API) — 264{NBSP}460 |\n")
        novaya = zapisat("novaya.md", f"| L1 | Измерено приборами за 55 лет | **264{SP}460** структур |\n")
        buf = io.StringIO(); kod = projti([novaya], [staraya], buf); v = buf.getvalue()
        ok.append(("испорченное 264 460 найдено в старом замке", f"264{SP}460" in v and "ПРОЧТИ ПРЕДМЕТ" in v))
        ok.append(("рядом показан предмет старой записи", "experimental" in v))
        ok.append(("код 1 при совпадении величины", kod == 1))

        # 2. Обратный контроль: различимая величина, которой в старом замке нет.
        chistaya = zapisat("chistaya.md", "| L2 | Стойкость через 1 200 часов | **98,7%** |\n")
        buf2 = io.StringIO(); kod2 = projti([chistaya], [staraya], buf2)
        ok.append(("новая величина не выдана за совпадение", kod2 == 0 and "новых для замка — 1" in buf2.getvalue()))

        # 3. Пробел не делит величину: обычный против неразрывного, в обе стороны.
        probel = zapisat("probel.md", f"| L3 | То же число обычным пробелом | **264{SP}050** |\n")
        buf3 = io.StringIO(); projti([probel], [staraya], buf3)
        ok.append(("обычный пробел находит неразрывный", "ПРОЧТИ ПРЕДМЕТ" in buf3.getvalue()))
        obratno = zapisat("obratno.md", f"| L3b | То же число неразрывным | **264{NBSP}050** |\n")
        staraya_sp = zapisat("staraya_sp.md", f"| X | прежняя запись обычным пробелом | 264{SP}050 структур |\n")
        buf3b = io.StringIO(); projti([obratno], [staraya_sp], buf3b)
        ok.append(("неразрывный находит обычный", "ПРОЧТИ ПРЕДМЕТ" in buf3b.getvalue()))

        # 4. Год и опознаватель публикации величинами не считаются.
        shum = zapisat("shum.md",
            "| L4 | Год и ссылка не величины | **2026** · **10.1038/s41586-023-06792-0** |\n")
        staryy_shum = zapisat("staryy_shum.md",
            "| X1 | тот же год и тот же журнал | 2026 · https://doi.org/10.1038/s41586-023-06792-0 |\n")
        buf4 = io.StringIO(); kod4 = projti([shum], [staryy_shum], buf4); v4 = buf4.getvalue()
        ok.append(("год не выдан за величину", "«2026»" not in v4))
        ok.append(("опознаватель публикации не выдан за величину", "ПРОЧТИ ПРЕДМЕТ" not in v4 and kod4 == 0))

        # 5. Отброшенное по порогу различимости печатается числом И поимённо.
        korotkoe = zapisat("korotkoe.md", "| L5 | Двузначные | **93** против **24** |\n")
        buf5 = io.StringIO(); projti([korotkoe], [staraya], buf5); v5 = buf5.getvalue()
        ok.append(("отброшенное по порогу названо числом", "НЕ СВЕРЯЕТСЯ 2" in v5))
        ok.append(("отброшенное названо поимённо", "24, 93" in v5))

        # 6. ОТКАЗ вместо нуля: нечего сверять — это не «совпадений нет».
        pustaya = zapisat("pustaya.md", "| L6 | Строка без единой величины | — |\n")
        buf6 = io.StringIO(); kod6 = projti([pustaya], [staraya], buf6)
        ok.append(("страница без величин не выдаётся за сверенную",
                   "величин прочитано 0" in buf6.getvalue() and kod6 == 0))
    for name, good in ok:
        print(("  прошла " if good else "  УПАЛА  ") + name)
    print(f"проб: {len(ok)}, упало: {sum(1 for _, g in ok if not g)}")
    return 0 if all(g for _, g in ok) else 2


if __name__ == "__main__":
    if "--stend" in sys.argv:
        sys.exit(stend())
    novye = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not novye:
        print("ОТКАЗ: не названо ни одной новой страницы — сверять нечего.", file=sys.stderr); sys.exit(2)
    zamok = pathlib.Path(novye[0]).resolve().parent
    starye = sorted(str(p) for p in zamok.glob("*.md") if str(p) not in {str(pathlib.Path(n).resolve()) for n in novye})
    if not starye:
        print("ОТКАЗ: старых страниц замка не найдено — сверять не с чем.", file=sys.stderr); sys.exit(2)
    sys.exit(projti([str(pathlib.Path(n).resolve()) for n in novye], starye))
