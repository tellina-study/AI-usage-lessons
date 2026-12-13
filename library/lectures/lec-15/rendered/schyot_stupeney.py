#!/usr/bin/env python3
"""СЧЁТ СТУПЕНЕЙ: сходится ли сумма счётчиков на кадрах с объявленным закрытием.

ЗАЧЕМ. Счёт сквозной линии живёт на кадрах в семи местах и объявляется в
закрытии восьмым — и НИ ОДНО из них не пересобирается генератором. Правило курса
прямо называет цену: структурный разрез без сплошного прохода по счётчикам
оставил в прошлом производстве 15 расхождений в 11 слайдах, не найденных ни
критикой, ни проведением, ни просмотром глазами. Переделка оси добавляет две
заявки — то есть ровно такой разрез и предстоит.

Сторож заведён ДО прохода нарочно: сторож, написанный после правки, проверяет
память правившего, а не правку.

ПОЧЕМУ ИСКАТЬ НАДО ПРЕДМЕТ, А НЕ НАПИСАНИЕ — куплено этим же часом. Моя
собственная опись искала строку «заявки ступени» и нашла шесть счётчиков из
семи: на `s46` стоит «заявк**а** ступени», единственное число по согласованию с
единицей. Сумма вышла 21 вместо 22, и это выглядело дефектом ДЕКИ. Дефект был в
приборе. Это §2.3.58 дословно, совершённый через час после того, как я его
записал, — поэтому здесь шаблон согласование терпит, а проба на единственное
число стоит первой.

ЧЕГО ЭТОТ СТОРОЖ НЕ ПРОВЕРЯЕТ:
  · ВЕРНОСТЬ исходов. Он складывает то, что написано, и молчит о том, та ли
    судьба у заявки: «пережила» вместо «не проверял никто» сумму не двигает,
    если переставлены обе клетки;
  · полноту списка заявок: заявка, не попавшая НИ НА ОДИН кадр, здесь невидима —
    это работа реестра, а не сторожа;
  · совпадение с реестром: читает кадры, не `REESTR-RAZBOROV.md`. Сверку кадров
    с реестром не делает никто, и это названный пробел, а не умолчание;
  · раскладку по разделам: ступень без кадра вывода счётчика не имеет и в сумму
    не входит — сторож скажет только, что сумма не сошлась, но не почему.
"""
import pathlib
import re
import sys

import otchyot as shablon
import propis

ZDES = pathlib.Path(__file__).resolve().parent
SLAJDY = ZDES.parent / "slides"

# ПРЕДМЕТ, А НЕ НАПИСАНИЕ: согласование по числу терпится у всех четырёх слов.
STUPEN = re.compile(
    r"заявк\w+\s+ступени:\s*(\d+)\s+пережил\w+\s*·\s*(\d+)\s+усохл\w+\s*·\s*"
    r"(\d+)\s+не\s+проверял")
ITOG_RASKLADKA = re.compile(
    r"(\d+)\s+пережил\w+\s*·\s*(\d+)\s+усохл\w+\s*·\s*(\d+)\s+не\s+проверял")
# «N из M» БЕЗ требования слова «заявок» между ними: на `s55` значение плашки
# это голое «6 из 22», а предмет стоит на ПОДПИСИ. Прежний шаблон требовал
# «N заявок из M» и кадр не видел вовсе — репетиция неполного прохода показала
# это кодом 0 при незатронутом `s55`. §2.3.58 в третий раз за сутки.
IZ_CELOGO = re.compile(
    r"(?<![0-9])(\d{1,3})\s+(?:заяв\w+\s+)?из\s+(\d{1,3})(?![0-9])(?:\s+заяв\w+)?")

# РОЛЬ ЧИСЛА БЕРЁТСЯ С ПОДПИСИ, А НЕ УГАДЫВАЕТСЯ. `s55` значит «заявок без
# всякой проверки» — это графа «не проверял», а сторож сверял его с
# ПЕРЕЖИВШИМИ. Сегодня обе величины равны шести, и ошибка невидима; при
# раскладке вида 7/11/6 он соврал бы на верном кадре.
ROLI = (
    (re.compile(r"без\s+всякой\s+проверки|не\s+проверял|никто\s+не\s+проверя", re.I), 2),
    (re.compile(r"усох", re.I), 1),
    (re.compile(r"пережи", re.I), 0),
)
IMENA_ROLEJ = ("пережили", "усохли", "не проверял")
# Сужение по ПРЕДМЕТУ: форма числа без разговора о счёте — совпадение, а не
# касание. Замер до сужения: 24 про счёт против 56 посторонних.
PRO_SCHYOT = re.compile(r"заяв|пережи|усох|не проверял|ступен", re.I)
ZNACHENIE = re.compile(r'^\s*value:\s*"(\d+)"\s*$\n\s*base:\s*"заявк', re.M)


def vidimoe(tekst: str) -> str:
    """Видимое тело: всё, кроме заметок. Комментарии фронтматтера исключены —
    они единственное, что здесь не отрисовывается."""
    telo = tekst.split("## Заметки лектора")[0]
    return "\n".join(s for s in telo.split("\n") if not s.lstrip().startswith("#"))


def zametki(tekst: str) -> str:
    chasti = tekst.split("## Заметки лектора")
    return chasti[1] if len(chasti) > 1 else ""


def predlozhenie(tekst: str, m) -> str:
    """Окно вокруг совпадения, обрезанное по границе предложения.

    Тот же приём, что в `tajming.py`, и та же причина: без обрезки предмет
    наследуется у соседней фразы, и сужение начинает врать в другую сторону.
    """
    a, b = max(0, m.start() - 160), m.end() + 160
    okno = tekst[a:b]
    levo, pravo = okno[:m.start() - a], okno[m.end() - a:]
    for granica in ".!?":
        if granica in levo:
            levo = levo[levo.rindex(granica) + 1:]
        if granica in pravo:
            pravo = pravo[:pravo.index(granica)]
    return levo + m.group() + pravo


def podpis_svoya(tekst: str, m) -> str:
    """ТОЛЬКО своя подпись плашки — одна строка `- label:`, не окрестность.

    Окрестность не годится: на `s30` слово «заявок» стоит в соседней плашке, и
    по окрестности «36 из 57 целей» засчитывалось счётом линии.
    """
    nachalo = tekst.rfind("- label:", 0, m.start())
    if nachalo == -1:
        return ""
    konec = tekst.find("\n", nachalo)
    return tekst[nachalo:konec if konec != -1 else m.start()]


def podpis_ryadom(tekst: str, m) -> str:
    """Подпись плашки своего значения плюс фраза вокруг.

    Предмет числа на кадре живёт НЕ в самом значении: у плашки он на `label`,
    у строки тела — в самой фразе. Берётся и то и другое; без подписи число
    остаётся числом кадра, а не счётом линии.
    """
    nachalo = tekst.rfind("- label:", 0, m.start())
    podpis = tekst[nachalo:m.start()] if nachalo != -1 else ""
    return podpis + predlozhenie(tekst, m)


def sobrat(kadry):
    schyotchiki, obyavleniya, iz_celogo = [], [], []
    for f in kadry:
        t = f.read_text(encoding="utf-8")
        vid = vidimoe(t)
        m = STUPEN.search(t)
        if m:
            a, b, c = (int(x) for x in m.groups())
            zn = ZNACHENIE.search(t)
            schyotchiki.append((f.name, a, b, c, int(zn.group(1)) if zn else None))
        for mm in ITOG_RASKLADKA.finditer(vid):
            if not STUPEN.search(mm.string[max(0, mm.start() - 40):mm.end()]):
                obyavleniya.append((f.name, *(int(x) for x in mm.groups())))
        for mm in IZ_CELOGO.finditer(vid):
            svoya = podpis_svoya(vid, mm)
            edinica_ryadom = ("заяв" in mm.group().lower()
                              or re.search(r"заяв", svoya, re.I))
            if not edinica_ryadom:
                # «36 из 57 целей» — число кадра, а не счёт линии. Единица
                # обязана стоять ВПЛОТНУЮ к числу либо на СВОЕЙ подписи
                # плашки; «заяв» где-то поблизости не годится — замер дал
                # на этом четыре ложные находки (s03, s30), а сторож с
                # постоянными ложными находками перестают читать.
                continue
            rol = next((r for shabl, r in ROLI
                        if shabl.search(svoya + predlozhenie(vid, mm))), None)
            iz_celogo.append((f.name, int(mm.group(1)), int(mm.group(2)), rol))
    return schyotchiki, obyavleniya, iz_celogo


def projti(potok=None, kadry=None):
    kadry = kadry if kadry is not None else sorted(SLAJDY.glob("s*.md"))
    schyotchiki, obyavleniya, iz_celogo = sobrat(kadry)
    glaz, telo = [], []

    s = [sum(x[i] for x in schyotchiki) for i in (1, 2, 3)]
    telo.append(f"счётчиков ступеней найдено: {len(schyotchiki)}")
    for imya, a, b, c, zn in schyotchiki:
        pometa = ""
        if zn is not None and zn != a + b + c:
            pometa = f"  ← value «{zn}» не равен {a}+{b}+{c}={a + b + c}"
            glaz.append(f"{imya}: value {zn} против суммы {a + b + c}")
        telo.append(f"  · {imya}: {a}/{b}/{c} = {a + b + c}{pometa}")
    telo.append(f"СУММА ПО КАДРАМ: {s[0]} пережили · {s[1]} усохли · {s[2]} "
                f"не проверял = {sum(s)}")

    telo.append("")
    telo.append(f"объявлений раскладки вне счётчиков: {len(obyavleniya)}")
    for imya, a, b, c in obyavleniya:
        shodno = [a, b, c] == s
        telo.append(f"  · {imya}: {a}/{b}/{c}" + ("" if shodno else "  ← НЕ СХОДИТСЯ с суммой"))
        if not shodno:
            glaz.append(f"{imya}: объявлено {a}/{b}/{c}, сумма по кадрам {s[0]}/{s[1]}/{s[2]}")

    telo.append("")
    telo.append(f"мест с «N из M» про счёт линии: {len(iz_celogo)}")
    for imya, n, m, rol in iz_celogo:
        bedy = []
        if m != sum(s):
            bedy.append(f"знаменатель {m} против суммы {sum(s)}")
        if rol is None:
            bedy.append("РОЛЬ ЧИСЛА НЕ ОПРЕДЕЛЕНА по подписи — сверено только "
                        "целое; числитель не с чем сравнить, и это сказано, а "
                        "не молча пропущено")
        elif n != s[rol]:
            bedy.append(f"числитель {n} против «{IMENA_ROLEJ[rol]}» = {s[rol]}")
        podpisano = IMENA_ROLEJ[rol] if rol is not None else "роль неясна"
        telo.append(f"  · {imya}: {n} из {m} ({podpisano})"
                    + ("  ← " + "; ".join(bedy) if bedy else ""))
        glaz.extend(f"{imya}: {b}" for b in bedy)

    # ПРОПИСЬЮ В ЗАМЕТКАХ: число, написанное словом, не пересобирает никто и
    # не находит ни один греп по цифрам. Берём формы у propis, не свои.
    telo.append("")
    propisyu, podavleno = [], 0
    for f in kadry:
        z = zametki(f.read_text(encoding="utf-8"))
        if not z:
            continue
        for n, rol in ((sum(s), "целое"), (s[0], "пережили"), (s[1], "усохли"),
                       (s[2], "не проверял")):
            for forma in propis.formy_propisyu(n):
                shabl = (r"(?<![А-Яа-яЁё])" + forma.replace(" ", r"\s+") +
                         r"(?![А-Яа-яЁё])")
                for m in re.finditer(shabl, z, re.I):
                    if PRO_SCHYOT.search(predlozhenie(z, m)):
                        propisyu.append((f.name, rol, n, forma, m.start()))
                    else:
                        podavleno += 1
    # РАЗЛИЧНОЕ МЕСТО = (файл, ПОЗИЦИЯ в файле). Не (файл, роль, форма):
    # при равных ролях одна позиция попадает в набор дважды, и счёт
    # завышается ровно тем же способом, против которого заведён.
    mesta = sorted({(i, poz, f_) for i, _, _, f_, poz in propisyu})
    # ДВА ЧИСЛА, И ПУТАТЬ ИХ НЕЛЬЗЯ. Прежняя редакция печатала только
    # вхождения и объясняла их строкой «опись занижала вдвое». Строка была
    # ЛОЖНОЙ: когда «пережили» и «не проверял» равны (6 и 6, потом 7 и 7),
    # цикл по ролям засчитывает одну и ту же позицию файла дважды — опись не
    # занижает, а ЗАВЫШАЕТ. Нашёл это исполнитель прохода, сверив таблицу с
    # файлами: «s54: шесть ×4 и шести ×2» называло шесть слов там, где в файле
    # три. Прибор, печатающий ложное объяснение, хуже молчащего.
    telo.append(f"числа счёта ПРОПИСЬЮ в заметках: "
                f"{len(propisyu)} попаданий ролей в {len({i for i, *_ in propisyu})} кадрах")
    telo.append(f"  РАЗЛИЧНЫХ МЕСТ ПРАВКИ — {len(mesta)}: именно столько слов "
                f"переписывается руками. Разница с попаданиями возникает, когда "
                f"две роли несут одно значение: тогда одна позиция файла "
                f"засчитывается дважды, и опись ЗАВЫШАЕТ, а не занижает.")
    for imya, _poz, forma in mesta:
        skolko = 1
        telo.append(f"  · {imya}: «{forma}»")
    telo.append(f"подавлено как НЕ ПРО СЧЁТ: {podavleno} — «шесть стадий», "
                f"«тридцать шесть из пятидесяти семи» и прочее совпадение формы. "
                f"Подавленное названо числом, а не выброшено молча: на этой деке "
                f"сигнал к шуму 39 к 90, то есть без сужения опись правок была бы "
                f"втрое длиннее нужного.")

    if glaz:
        telo.append("")
        telo.append(f"РАСХОЖДЕНИЙ: {len(glaz)}")
        for g in glaz:
            telo.append(f"  · {g}")

    shablon.pechat(
        "СЧЁТ СТУПЕНЕЙ: СУММА ПО КАДРАМ ПРОТИВ ОБЪЯВЛЕННОГО ЗАКРЫТИЯ",
        telo,
        ["ВЕРНОСТЬ ИСХОДОВ: складывает написанное; переставленные местами "
         "«пережила» и «не проверял никто» сумму не двигают",
         "полноту списка заявок: заявка, не попавшая ни на один кадр, невидима",
         "совпадение с `REESTR-RAZBOROV.md`: читает кадры, не реестр — "
         "эту сверку не делает НИКТО, и это названный пробел",
         "раскладку по разделам: ступень без кадра вывода в сумму не входит",
         "числа прописью ВНЕ заметок и в иных формах, чем даёт propis"],
        ohvat=(len(schyotchiki) + len(obyavleniya) + len(iz_celogo), len(kadry)),
        potok=potok)
    return 1 if glaz else 0


def samoproverka() -> int:
    import io
    import tempfile
    proby, upali = [], []

    def proba(imya, uslovie):
        proby.append(imya)
        if not uslovie:
            upali.append(imya)

    # ПЕРВОЙ СТОИТ ПРОБА НА СОГЛАСОВАНИЕ — ошибка, купившая этот сторож.
    proba("единственное число «заявка ступени» НАХОДИТСЯ",
          STUPEN.search("base: \"заявка ступени: 0 пережили · 0 усохли · 1 не проверял никто\""))
    proba("множественное «заявки ступени» находится тоже",
          STUPEN.search("заявки ступени: 3 пережили · 3 усохли · 0 не проверял никто"))
    proba("«усохла» в единственном числе находится",
          STUPEN.search("заявки ступени: 1 пережила · 1 усохла · 0 не проверял никто"))

    def stend(kadry):
        d = pathlib.Path(tempfile.mkdtemp())
        puti = []
        for i, (vid, zam) in enumerate(kadry, 1):
            p = d / f"s{i:02d}-stend.md"
            p.write_text(f"---\nid: s{i:02d}\n---\n\n## Видимый текст слайда\n\n{vid}\n"
                         f"\n## Заметки лектора\n\n{zam}\n", encoding="utf-8")
            puti.append(p)
        return puti

    schyot = 'figure:\n  value: "3"\n  base: "заявки ступени: 1 пережила · 1 усохла · 1 не проверял никто"'
    # СТЕНД СОШЁДШИЙСЯ
    buf = io.StringIO()
    kod = projti(potok=buf, kadry=stend([(schyot, ""), ("1 пережила · 1 усохла · 1 не проверял никто\n\n1 заявка из 3", "")]))
    proba("сошедшийся стенд даёт код 0", kod == 0)
    proba("сумма стенда напечатана", "= 3" in buf.getvalue())

    # СТЕНД С ПОРЧЕЙ: объявление не сходится с суммой
    buf = io.StringIO()
    kod = projti(potok=buf, kadry=stend([(schyot, ""), ("2 пережили · 1 усохла · 1 не проверял никто", "")]))
    proba("порча объявления ловится кодом 1", kod == 1)
    proba("порча названа поимённо", "НЕ СХОДИТСЯ с суммой" in buf.getvalue())

    # СТЕНД С ПОРЧЕЙ: знаменатель «N из M»
    buf = io.StringIO()
    kod = projti(potok=buf, kadry=stend([(schyot, ""), ("1 заявка из 22", "")]))
    proba("чужой знаменатель ловится", kod == 1 and "знаменатель 22" in buf.getvalue())

    # СТЕНД С ПОРЧЕЙ: value не равен своей же сумме
    buf = io.StringIO()
    kod = projti(potok=buf, kadry=stend([
        ('figure:\n  value: "9"\n  base: "заявки ступени: 1 пережила · 1 усохла · 1 не проверял никто"', "")]))
    proba("value против своей суммы ловится", kod == 1 and "не равен 1+1+1" in buf.getvalue())

    # ПРОПИСЬЮ: число словом в заметках называется
    buf = io.StringIO()
    projti(potok=buf, kadry=stend([(schyot, "разобрали три заявки за вечер")]))
    proba("число прописью в заметках найдено", "«три»" in buf.getvalue())

    # РАЗНОСТНЫЕ ПРОБЫ СУЖЕНИЯ: без них обрезка неотличима от поломки.
    buf = io.StringIO()
    projti(potok=buf, kadry=stend([(schyot, "в деке три раздела и три дивайдера")]))
    proba("шум подавлен: «три раздела» не выдаётся за касание счёта",
          "«три»" not in buf.getvalue())
    # Счёт ИМЕННО ДВА: в стенде «три раздела и три дивайдера» два вхождения, и
    # проба знает это число. Прежде она требовала единицу — и упала, когда счёт
    # перевели с «кадр+роль» на вхождения. Падение верное: опись занижала вдвое.
    proba("подавленное НАЗВАНО числом, а не выброшено молча",
          "подавлено как НЕ ПРО СЧЁТ: 2" in buf.getvalue())
    buf = io.StringIO()
    projti(potok=buf, kadry=stend([(schyot, "три заявки пережили. А разделов тоже три.")]))
    proba("сигнал оставлен, когда предмет назван в ТОМ ЖЕ предложении",
          "«три»" in buf.getvalue())
    buf = io.StringIO()
    projti(potok=buf, kadry=stend([(schyot, "три заявки пережили. Ещё три заявки усохли.")]))
    # Проба знает ЧИСЛО: два разных места правки в одном кадре. Прежде она
    # требовала метку «×2» в выводе; метка снята вместе со счётом по форме и
    # роли, который завышал. Падение было верным — требование устарело вместе
    # с тем, что оно проверяло.
    proba("ДВА разных места в одном кадре считаются двумя, а не одним",
          "РАЗЛИЧНЫХ МЕСТ ПРАВКИ — 2" in buf.getvalue())

    # «N ИЗ M»: ЕДИНИЦА РЯДОМ, РОЛЬ СО СВОЕЙ ПОДПИСИ. Всё куплено репетицией
    # неполного прохода — она нашла дыру в стороже ДО прохода, а не после.
    plashka = ('figure:\n  value: "3"\n  base: "заявки ступени: 1 пережила · '
               '1 усохла · 1 не проверял никто"')
    buf = io.StringIO()
    projti(potok=buf, kadry=stend([(plashka, ""),
        ('blocks:\n  - label: "Заявок без всякой проверки"\n    value: "1 из 3"', "")]))
    v = buf.getvalue()
    proba("голое «N из M» берётся, когда единица на СВОЕЙ подписи",
          "1 из 3 (не проверял)" in v)
    buf = io.StringIO()
    projti(potok=buf, kadry=stend([(plashka, ""), ("пережила 1 заявка из 3", "")]))
    proba("единица МЕЖДУ числом и «из» берётся тоже",
          "1 из 3 (пережили)" in buf.getvalue())
    buf = io.StringIO()
    projti(potok=buf, kadry=stend([(plashka, ""),
        ('blocks:\n  - label: "Заявок пережило"\n    value: "1 из 3"\n'
         '  - label: "В абстракте"\n    value: "36 из 57 целей"', "")]))
    v = buf.getvalue()
    proba("«36 из 57 целей» НЕ берётся: единица чужая", "36 из 57" not in v)
    proba("роль читается со СВОЕЙ подписи, а не с соседней",
          "1 из 3 (пережили)" in v)
    buf = io.StringIO()
    projti(potok=buf, kadry=stend([(plashka, ""),
        ('blocks:\n  - label: "Заявок всего"\n    value: "1 из 3"', "")]))
    proba("неясная роль НАЗЫВАЕТСЯ, а не пропускается молча",
          "РОЛЬ ЧИСЛА НЕ ОПРЕДЕЛЕНА" in buf.getvalue())

    # РЕПЕТИЦИЯ ЗАБЫТОГО КАДРА: ступени поправлены, плашка осталась старой.
    buf = io.StringIO()
    kod_r = projti(potok=buf, kadry=stend([
        ('figure:\n  value: "4"\n  base: "заявки ступени: 2 пережили · '
         '1 усохла · 1 не проверял никто"', ""),
        ('blocks:\n  - label: "Заявок пережило"\n    value: "1 из 3"', "")]))
    proba("ЗАБЫТЫЙ кадр при поправленных ступенях ловится",
          kod_r == 1 and "числитель 1 против «пережили» = 2" in buf.getvalue())

    # ПОЛОЖИТЕЛЬНЫЙ КОНТРОЛЬ НА НАСТОЯЩЕЙ ДЕКЕ.
    buf = io.StringIO()
    kod = projti(potok=buf)
    v = buf.getvalue()
    proba("на настоящей деке счётчиков СЕМЬ, не шесть",
          "счётчиков ступеней найдено: 7" in v)
    proba("s46 с единственным числом в списке есть", "s46" in v)
    proba("настоящая дека сходится: код 0", kod == 0)
    proba("доля охвата напечатана", "ОХВАТ (доля взятого от целого)" in v)
    proba("блок границ от общего шаблона", shablon.ZAGOLOVOK_GRANIC in v)
    proba("пробел сверки с реестром назван границей", "эту сверку не делает НИКТО" in v)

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
    print("\nвсе пробы прошли. Первая проба — про согласование по числу: именно")
    print("на нём соврала моя собственная опись, дав «21 из 22» как дефект деки.")
    return 0


if __name__ == "__main__":
    if {"--samoproverka", "--selftest"} & set(sys.argv):
        sys.exit(samoproverka())
    sys.exit(projti())
