#!/usr/bin/env python3
"""Перечисление измеримых чисел на кадрах и того, что стоит рядом базой.

ЗАЧЕМ ИМЕННО ПЕРЕЧИСЛЕНИЕ, А НЕ ДОЛЯ. Диспетчер трижды мерил долю чисел без базы по
главе и трижды отозвал результат: 51%, потом 68%, оба — мусор. Диагноз он поставил
инструменту, а не тексту: распознаватель ловил ЧИСЛА, а не утверждения об эффекте, и в
выдаче сидели даты, номера версий, перечни, сами себе база, и предложения, которые
ЯВЛЯЮТСЯ базой соседнего числа.

Поэтому эта программа **не печатает доли вовсе**. Она печатает поимённый список: кадр →
число → что стоит рядом похожим на базу, дословно. Решает человек. Доля, посчитанная
распознавателем, который ошибается в обе стороны, — это не замер, а оценка собственной
аккуратности распознавателя, выданная за свойство материала.

ОБЕ СТОРОНЫ ПРОМАХА. Сессия главы замерила обратный знак того же класса: её признак «пара»
НЕ УВИДЕЛ пару в «2,2 миллиона предсказаний — 736 дошли» (пара выражена ТИРЕ, не словом
«из») и в «сто цитат в пятидесяти трёх статьях» (пара ПРОПИСЬЮ). Три из девяти «потерь
базы» оказались промахами шаблона. Значит узкий шаблон не только скрывает дефект — он с
равной лёгкостью его выдумывает, и ложный ноль с ложным P0 растут из одного корня.
Отсюда четыре способа выражения пары ниже, и отсюда правило чтения выдачи: прежде чем
править кадр по строке «базы рядом не видно», проверь тире и пропись своими глазами.

  python3 bazy.py              — все кадры
  python3 bazy.py s15 s17      — выборочно
  python3 bazy.py --samoproverka
"""
import pathlib
import re
import sys

ZDES = pathlib.Path(__file__).resolve().parent
SLAJDY = ZDES.parent / "slides"

# Поля заголовка, видимые студенту. `source` исключён намеренно: подвал несёт год, том и
# страницы — это не измеримые утверждения, и ловить их значит повторить ошибку с датами.
VIDIMYE_POLYA = ("title", "label", "value", "note", "text", "steps", "columns",
                 "caption", "media_caption", "yarlyk", "itog")

EDINICY = (r"%|процент\w*|раз\b|разa|балл\w*|мин\w*|час\w*|сут\w*|дн\w*|недел\w*|месяц\w*|"
           r"год\w*|лет\b|млн|млрд|тысяч\w*|тыс\.|долл\w*|рубл\w*|\$|€|кг|г\b|т\b|км|м\b|"
           r"ссылк\w*|статей|стать\w*|работ\w*|заявк\w*|случа\w*|структур\w*|образц\w*|"
           r"сетк\w*|кандидат\w*|планет\w*|задач\w*|человек\w*|операто\w*|групп\w*|"
           r"попыт\w*|прогон\w*|пункт\w*|остатк\w*|соединен\w*|цитат\w*")

# Четыре способа выразить пару. Третий и четвёртый добавлены по замеру главы.
PRIZNAKI_BAZY = (
    (r"\bиз\s+[0-9 \s]*[0-9]|\bиз\s+(?:одн|дв|тр|четыр|пят|шест|сем|вос|девят|десят|"
     r"двадцат|тридцат|сорок|пятьдесят|сто|сот|тысяч)\w*", "пара словом «из»"),
    (r"против\b|\bvs\b|было\b|стало\b|до\s+(?:неё|него|модели|этого)|прежн\w+|"
     r"классик\w*|классическ\w+|без\s+модели|без\s+(?:оператора|ИИ)|норм\w+|эталон\w*",
     "названный классический режим или «было»"),
    (r"[0-9][^—–\-]{0,40}[—–]\s*[0-9]|[0-9][^—–\-]{0,40}[—–][^0-9]{0,20}[0-9]",
     "пара через тире"),
    (r"(?:одн|дв|тр|четыр|пят|шест|сем|вос|девят|десят|одиннадцат|двенадцат|тринадцат|"
     r"четырнадцат|пятнадцат|шестнадцат|семнадцат|восемнадцат|девятнадцат|двадцат|тридцат|"
     r"сорок|пятьдесят|шестьдесят|семьдесят|восемьдесят|девяност|сто|двест|трист|четырест|"
     r"пятьсот|шестьсот|семьсот|восемьсот|девятьсот|тысяч)\w*", "число прописью рядом"),
    (r"от\s+[0-9].{0,12}до\s+[0-9]|[0-9]\s*[–—-]\s*[0-9]\s*%", "вилка «от … до»"),
    (r"протеом\w*|генóм\w*|геном\w*|всего\b|итого\b|совокупн\w*|суммарн\w*|доля\b|"
     r"знаменател\w*|базе\b|базы\b", "названная совокупность"),
)

# Что числом-утверждением НЕ является. Каждая строка куплена ошибкой замера диспетчера.
NE_CHISLO = (
    (r"^(19|20)[0-9]{2}$", "год"),
    (r"^[0-9]+\.[0-9]+", "номер версии или раздела"),
    (r"^s[0-9]+$", "опознаватель кадра"),
)


def razobrat_kadr(tekst: str):
    """Видимый слой: поля заголовка из белого списка + тело до «Заметки лектора»."""
    stroki = []
    chasti = tekst.split("---")
    golova = chasti[1] if len(chasti) > 2 else ""
    for n, s in enumerate(golova.split("\n"), 2):
        klyuch = re.match(r"\s*-?\s*([a-z_]+):", s)
        if klyuch and klyuch.group(1) in VIDIMYE_POLYA:
            stroki.append((n, s.strip(), "заголовок"))
    telo = tekst.split("## Видимый текст слайда")
    if len(telo) > 1:
        vidimoe = telo[1].split("## Заметки лектора")[0]
        smeschenie = tekst[:tekst.index("## Видимый текст слайда")].count("\n") + 1
        for n, s in enumerate(vidimoe.split("\n"), smeschenie + 1):
            if s.strip() and not s.strip().startswith("#"):
                stroki.append((n, s.strip(), "тело"))
    return stroki


def izmerimye(stroka: str):
    """Числа с единицей рядом — и ОТДЕЛЬНО пропущенные, каждое с причиной.

    Пропускать молча нельзя: список единиц заведомо неполон, и «46 РЦ» или «было 80,
    стало 91» в него не попадают. Молчаливый пропуск — тот же производитель ложного
    ноля, что молчаливое подавление (propis.py), поэтому пропущенное печатается.
    """
    out, propuscheno = [], []
    for m in re.finditer(r"[0-9][0-9 \s.,]*[0-9]|[0-9]", stroka):
        chislo = m.group().strip()
        hvost = stroka[m.end():m.end() + 24]
        golova = stroka[max(0, m.start() - 16):m.start()]
        prichina = next((pr for sh, pr in NE_CHISLO if re.match(sh, chislo)), None)
        if prichina:
            propuscheno.append((chislo, prichina))
            continue
        if re.search(r"^\s*(?:%|" + EDINICY + ")", hvost) or re.search(
                r"(?:" + EDINICY + r")\s*$", golova):
            out.append((chislo, m.start()))
        else:
            propuscheno.append((chislo, "единицы рядом не видно — единица может быть "
                                        "вне списка, проверить глазами"))
    return out, propuscheno


def bazy_ryadom(stroki):
    """Признаки базы ищем по ВСЕМУ кадру: база часто стоит в соседней плашке."""
    nashli = []
    ves = " • ".join(s for _, s, _ in stroki)
    for sh, imya in PRIZNAKI_BAZY:
        m = re.search(sh, ves, re.I)
        if m:
            nachalo = max(0, m.start() - 30)
            nashli.append((imya, ves[nachalo:m.end() + 30].strip()))
    return nashli


def projti(fajly, podrobno=True):
    nuzhen_glaz = []
    for f in fajly:
        stroki = razobrat_kadr(f.read_text())
        chisla = [(n, s, ch) for n, s, _ in stroki for ch, _ in izmerimye(s)[0]]
        propusk = [(n, ch, pr) for n, s, _ in stroki for ch, pr in izmerimye(s)[1]]
        if not chisla:
            continue
        bazy = bazy_ryadom(stroki)
        print(f"── {f.name}")
        vidennye = []
        for n, s, ch in chisla:
            if ch in vidennye:
                continue
            vidennye.append(ch)
            print(f"   число {ch:>12}  ·  {f.name}:{n}")
        for n, ch, pr in propusk:
            print(f"   пропущено {ch:>8}  ·  {f.name}:{n}  —  {pr}")
        if bazy:
            for imya, kusok in bazy:
                print(f"   база? [{imya}] … {kusok[:120]}")
        else:
            print("   БАЗЫ РЯДОМ НЕ ВИДНО — проверить глазами: не выражена ли она "
                  "тире или прописью (три из девяти таких «потерь» были промахом шаблона)")
            nuzhen_glaz.append(f.name)
        print()
    print("КАДРОВ, ГДЕ ПРИЗНАК БАЗЫ НЕ СРАБОТАЛ: " + (", ".join(nuzhen_glaz) or "нет"))
    print()
    print("ДОЛИ ЭТА ПРОГРАММА НЕ ПЕЧАТАЕТ. Доля, посчитанная распознавателем, который")
    print("ошибается в обе стороны, мерит аккуратность распознавателя, а не материал:")
    print("тот же замер по главе дал 51%, потом 68%, и оба числа отозваны записавшим.")
    print()
    print("ЧЕГО ЭТА ПРОГРАММА НЕ ПРОВЕРЯЕТ:")
    print("  · ПРИНАДЛЕЖНОСТЬ базы числу — «рядом» и «про это же» решает чтение (§2.3.27);")
    print("  · ту же ли единицу несёт база, что число (§5.19) — единицы она не сравнивает;")
    print("  · верность числа и верность базы — только присутствие;")
    print("  · число, выраженное только прописью без цифры, как измеримое утверждение.")
    return nuzhen_glaz


PROBY = [
    # (имя, строки кадра, ждём чисел, ждём ли сработавший признак базы)
    ("пара словом «из»", ['value: "358 из 418 планет"'], 1, True),
    ("ПАРА ЧЕРЕЗ ТИРЕ — промах главы", ['value: "2,2 млн предсказаний — 736 дошли"'], 1, True),
    ("ПАРА ПРОПИСЬЮ — промах главы", ['note: "сто цитат в пятидесяти трёх статьях"'], 0, True),
    ("классический режим назван", ['value: "91%"', 'note: "классика — 80%"'], 2, True),
    ("вилка «от … до» — два числа, и так честнее", ['note: "несут 30–40% протеома"'], 2, True),
    ("одинокий процент без базы", ['value: "22%"'], 1, False),
    ("год базой не считается", ['title: "Случай 2023"'], 0, False),
    ("ГОД С ЕДИНИЦЕЙ «год» рядом — всё равно не измеримое утверждение",
     ['note: "2023 год"'], 0, False, 1),
    ("номер раздела не число", ['text: "правило 5.13"'], 0, False),
    ("опознаватель кадра не число", ['label: "s15"'], 0, False),
    ("единица слева от числа", ['note: "решено задач 11"'], 1, False),
    ("ЕДИНИЦА ВНЕ СПИСКА — пропуск назван, не молчит", ['value: "46 РЦ"', 'note: "всего 52"'], 0, True, 2),
    ("«было · стало» без единицы — пропуск назван", ['value: "было 80, стало 91"'], 0, True, 2),
]


def samoproverka() -> int:
    plohih = 0
    # Дубль в списке проб раздувает счёт, не добавляя проверки: «проб 14» при тринадцати
    # различающих — то же ложное подтверждение, что «все пробы прошли после ломки».
    # Найден ровно так: диспетчер потребовал печатать ИМЕНА упавших проб вместо счёта,
    # и одно имя напечаталось дважды.
    imena = [pr[0] for pr in PROBY]
    if len(imena) != len(set(imena)):
        dubli = sorted({i for i in imena if imena.count(i) > 1})
        print("ОТКАЗ: в списке проб дубли — " + " · ".join(dubli))
        return 2
    for proba in PROBY:
        imya, stroki_syrye, zhdem_chisel, zhdem_bazu = proba[:4]
        zhdem_propuskov = proba[4] if len(proba) > 4 else None
        stroki = [(1, s, "заголовок") for s in stroki_syrye]
        chisel = len({ch for _, s, _ in stroki for ch, _ in izmerimye(s)[0]})
        propusk = [(ch, pr) for _, s, _ in stroki for ch, pr in izmerimye(s)[1]]
        baza = bool(bazy_ryadom(stroki))
        ploho = chisel != zhdem_chisel or baza != zhdem_bazu
        if zhdem_propuskov is not None and len(propusk) != zhdem_propuskov:
            ploho = True
        if ploho:
            plohih += 1
            print(f"ПРОБА УПАЛА: {imya}")
            print(f"  строки: {stroki_syrye}")
            print(f"  чисел: ждали {zhdem_chisel}, вышло {chisel}; "
                  f"признак базы: ждали {zhdem_bazu}, вышло {baza}; "
                  f"пропусков: ждали {zhdem_propuskov}, вышло {len(propusk)}")
    print(f"проб: {len(PROBY)}, упало: {plohih}")
    return 2 if plohih else 0


if __name__ == "__main__":
    if "--samoproverka" in sys.argv:
        sys.exit(samoproverka())
    imena = [a for a in sys.argv[1:] if not a.startswith("--")]
    fajly = sorted(SLAJDY.glob("*.md"))
    if imena:
        fajly = [f for f in fajly if any(f.name.startswith(i) for i in imena)]
    if not fajly:
        print("ОТКАЗ: кадров не нашлось", file=sys.stderr)
        sys.exit(2)
    sys.exit(0 if not projti(fajly) else 1)
