#!/usr/bin/env python3
"""Прогон сторожей деки: код возврата читается БЕЗ КОНВЕЙЕРА, по объявленному списку.

ЗАЧЕМ ЭТО ОТДЕЛЬНЫМ МОДУЛЕМ, И ПОЧЕМУ НЕ ПАМЯТЬЮ ЗАПУСКАЮЩЕГО.

`python3 storozh.py | tail -6` печатает хвост отчёта и код `tail`, а не код
сторожа. Оболочка отдаёт в `$?` код ПОСЛЕДНЕГО звена конвейера, поэтому упавший
сторож читается как прошедший: вывод на экране тот же, число рядом — ноль.

Это случилось ТРИЖДЫ ЗА СУТКИ у трёх независимых сессий (диспетчер, сессия
главы, эта). Три попадания в одну сторону — не невнимательность троих, а
свойство оболочки, и значит лечится оно правилом ПРОГОНА, а не памятью того,
кто прогоняет. Правило и лежит здесь: `subprocess.run` без оболочки, код из
`.returncode`. Конвейера нет вовсе — нечему съедать код.

Замер, а не довод: проба `конвейер МАСКИРУЕТ код` ниже запускает один и тот же
сторож двумя способами и показывает, что прямой запуск даёт его настоящий код,
а `sh -c '... | tail -1'` даёт ноль. Если оболочка когда-нибудь перестанет так
делать, проба упадёт и этот модуль станет не нужен — он сам об этом скажет.

КОДЫ СТОРОЖЕЙ — НЕ ОБЩИЙ ЯЗЫК, И ЭТОТ МОДУЛЬ ЭТОГО НЕ ЧИНИТ.
Замерено на восьми сторожах: `1` значит «блокеры сработали, гейт закрыт» у
`pace14`, «есть на что взглянуть глазами» у `razmytye` и «сверено не всё» у
`sverka_podvalov`; неполноту охвата `razmytye` пишет кодом `3`, а
`sverka_podvalov` — кодом `1`. Сортировка сторожей по числу кода отранжировала
бы их неверно. Поэтому коды здесь не сравниваются между сторожами: у каждого
объявлен СВОЙ словарь, а код, которого в словаре нет, даёт ОТКАЗ — иначе новый
код молча напечатается числом и будет прочитан по аналогии с соседним.
Сведение кодов к одному языку — отдельная работа (пункт 1 очереди сторожей).

ЧЕГО ЭТОТ МОДУЛЬ НЕ ПРОВЕРЯЕТ:
  · ВЕРНОСТЬ вердикта сторожа — он передаёт его код и хвост вывода, не судит;
  · полноту СОБСТВЕННОГО списка: сторож, которого нет ни в списке, ни на диске,
    им не ищется. Пойман будет только лежащий рядом файл (см. ОТКАЗ ниже);
  · правильность объявленных словарей кодов — они выписаны чтением сторожей, и
    ошибка чтения тут даст ложное «код объявлен»;
  · одинаково ли коды значат у разных сторожей — см. абзац выше, не значат.
"""
import pathlib
import subprocess
import sys

import otchyot

KATALOG = pathlib.Path(__file__).resolve().parent

# Сторож: как запускать и ЧТО ЗНАЧИТ каждый его код. Словарь выписан чтением
# самих сторожей; код вне словаря — отказ, а не строка с числом.
STOROZHA = [
    ("pace14.py", [], {
        0: "блокеров нет",
        1: "БЛОКЕРЫ СРАБОТАЛИ — гейт закрыт",
        2: "ОТКАЗ: вердикт не печатается (нет кадров / упала проба)"}),
    ("bazy.py", [], {
        0: "у каждого числа признак базы рядом",
        2: "есть кадры без признака базы"}),
    ("bjudzhet_kadra.py", [], {
        0: "выбросов внутри формы нет",
        2: "есть выбросы / дубли проб"}),
    ("sverka_podvalov.py", [], {
        0: "расхождений нет и сверено всё",
        1: "расхождений нет, но сверено НЕ ВСЁ",
        2: "ОТКАЗ: сверять нечего"}),
    ("razmytye.py", [], {
        0: "размытых величин нет",
        1: "есть на что взглянуть глазами, находок нет",
        2: "НАХОДКИ на плашках",
        3: "ОХВАТ НЕПОЛОН — старше находок"}),
    ("propis.py", ["--samoproverka"], {
        0: "все пробы прошли",
        2: "упала проба / вызов без числа"}),
    ("otchyot.py", [], {
        0: "все пробы прошли",
        2: "упала проба"}),
]

# Не сторожа: сборка и раскладки. Перечислены ЯВНО, потому что молчаливое
# исключение по маске имени — тот же ложный ноль: файл уходит из охвата, и
# доля остаётся стопроцентной.
NE_STOROZHA = {
    "build_lec14.py": "сборщик деки, а не сторож",
    "build_lec14_obshchee.py": "общая часть сборщика",
    "build_lec14_raskladki.py": "раскладки сборщика",
    "otrisovka.py": "отрисовка: требует аргумент-файл, прогоняется отдельно",
    "progon.py": "этот модуль",
}


def odin(imya, argv):
    """Запускает одного сторожа БЕЗ ОБОЛОЧКИ и отдаёт настоящий код.

    `imya` — имя рядом с этим модулем либо абсолютный путь (им пользуется
    самопроверка: стенд ей нужен СВОЙ, а не сторож деки).
    """
    put = pathlib.Path(imya)
    put = put if put.is_absolute() else KATALOG / imya
    if not put.exists():
        # Иначе питон выйдет с кодом 2 «нет такого файла», и проба,
        # ожидающая 2, пройдёт при сломанном механизме — ровно тот
        # пустой признак, который этот модуль и ловит.
        raise FileNotFoundError(f"сторожа нет на диске: {put}")
    g = subprocess.run([sys.executable, str(put), *argv],
                       capture_output=True, text=True, cwd=KATALOG)
    return g.returncode, (g.stdout + g.stderr)


def nerazobrannye():
    """Файлы .py рядом, не названные ни сторожем, ни не-сторожем."""
    nazvany = {i for i, _, _ in STOROZHA} | set(NE_STOROZHA)
    return sorted(p.name for p in KATALOG.glob("*.py") if p.name not in nazvany)


def progon(potok=None):
    lishnie = nerazobrannye()
    telo, hudshie = [], []
    for imya, argv, slovar in STOROZHA:
        kod, vyvod = odin(imya, argv)
        znachenie = slovar.get(kod)
        if znachenie is None:
            znachenie = (f"ОТКАЗ: код {kod} у этого сторожа НЕ ОБЪЯВЛЕН — "
                         f"прочитать его по аналогии с соседним нельзя")
            hudshie.append(imya)
        elif kod != 0:
            hudshie.append(imya)
        zapusk = " ".join([imya, *argv])
        telo.append(f"  {zapusk:34s} код {kod} — {znachenie}")
        stroki = [s for s in vyvod.strip().splitlines() if s.strip()]
        if kod != 0 and stroki:
            # Печатаются ГОЛОВА и ХВОСТ вывода, и подписаны именно так. Назвать
            # любую из них «вердиктом» значило бы знать формат вердикта каждого
            # сторожа — а они разные: у `sverka_podvalov` вердикт последний, у
            # `razmytye` последним идёт блок границ. Угадывать здесь нельзя,
            # поэтому модуль не угадывает, а честно подписывает, что показал.
            for metka, stroka in (("голова вывода", stroki[0]),
                                  ("хвост вывода ", stroki[-1])):
                telo.append(f"       {metka}: {stroka[:110]}")

    if lishnie:
        telo.append("")
        telo.append("ОТКАЗ: рядом лежат файлы .py, не названные ни сторожем, ни "
                    "не-сторожем — охват ниже напечатанного:")
        for i in lishnie:
            telo.append(f"  · {i}")
    telo.append("")
    telo.append("Коды между сторожами НЕ СРАВНИВАЮТСЯ: у каждого свой словарь "
                "(у `pace14` 1 — закрытый гейт, у `razmytye` 1 — взгляд глазами).")

    otchyot.pechat(
        "ПРОГОН СТОРОЖЕЙ ДЕКИ — КОДЫ ЧИТАНЫ БЕЗ КОНВЕЙЕРА",
        telo,
        ["верность вердикта каждого сторожа — передаёт код и хвост, не судит",
         "полноту своего списка: сторож, которого нет ни в списке, ни на диске",
         "верность объявленных словарей кодов — выписаны чтением сторожей",
         "одинаково ли коды значат у разных сторожей — НЕ значат, см. заголовок"],
        ohvat=(len(STOROZHA), len(STOROZHA) + len(lishnie)),
        potok=potok)
    if lishnie:
        return 3          # неполнота охвата — свой код, старший находок
    return 2 if hudshie else 0


def samoproverka() -> int:
    import io
    import tempfile
    proby, upali = [], []

    def proba(imya, uslovie):
        proby.append(imya)
        if not uslovie:
            upali.append(imya)

    # Стенд: сторож, который печатает много и выходит с кодом 2.
    with tempfile.TemporaryDirectory() as d:
        shumnyy = pathlib.Path(d) / "shumnyy.py"
        shumnyy.write_text(
            "import sys\n"
            "for i in range(40): print('строка', i)\n"
            "sys.exit(2)\n", encoding="utf-8")
        pryamo = subprocess.run([sys.executable, str(shumnyy)],
                                capture_output=True, text=True)
        cherez_trubu = subprocess.run(
            f"{sys.executable} {shumnyy} | tail -1",
            shell=True, capture_output=True, text=True)
        proba("прямой запуск отдаёт НАСТОЯЩИЙ код 2", pryamo.returncode == 2)
        # Это и есть замер причины существования модуля, а не довод о ней.
        proba("конвейер МАСКИРУЕТ код: `| tail` отдаёт 0",
              cherez_trubu.returncode == 0)
        proba("вывод при этом одинаково непустой",
              bool(pryamo.stdout.strip()) and bool(cherez_trubu.stdout.strip()))
        # НЕСУЩАЯ ПРОБА: две выше мерят ОБОЛОЧКУ на своём стенде и о `odin`
        # не говорят ничего — переведи `odin` на конвейер, и обе останутся
        # зелёными (§2.3.51: прошедшая проба есть утверждение о признаке
        # только если она его касается). Эта касается: она запускает именно
        # `odin`, на том же шумном стенде, и требует НЕ НОЛЬ.
        kod_odin, vyvod_odin = odin(str(shumnyy), [])
        proba("ODIN не маскирует код: на шумном стенде отдаёт 2",
              kod_odin == 2)
        # Проба не должна проходить от «файла нет»: питон на это тоже даёт 2.
        net_faila = False
        try:
            odin(str(shumnyy.parent / "net-takogo.py"), [])
        except FileNotFoundError:
            net_faila = True
        proba("ODIN на отсутствующем файле ОТКАЗЫВАЕТ, а не отдаёт 2",
              net_faila)
        proba("ODIN отдаёт и вывод, а не только код",
              bool(vyvod_odin.strip()))

    # Словари кодов: объявленный код читается, неизвестный — отказ.
    _, _, sl = next(s for s in STOROZHA if s[0] == "razmytye.py")
    proba("неполнота охвата у razmytye объявлена кодом 3", sl.get(3) is not None)
    proba("разные значения кода 1 выписаны, а не унифицированы",
          dict((i, s) for i, _, s in STOROZHA)["pace14.py"].get(1)
          != dict((i, s) for i, _, s in STOROZHA)["razmytye.py"].get(1))
    proba("незаявленный код словарём не покрыт",
          dict((i, s) for i, _, s in STOROZHA)["bazy.py"].get(7) is None)

    # Каждый сторож назван ровно один раз, и списки не пересекаются.
    imena = [i for i, _, _ in STOROZHA]
    proba("сторожа не дублируются", len(set(imena)) == len(imena))
    proba("списки сторожей и не-сторожей не пересекаются",
          not (set(imena) & set(NE_STOROZHA)))
    proba("не-сторожа названы ПОИМЁННО с причиной",
          all(v.strip() for v in NE_STOROZHA.values()))

    # Разностная: нераспознанный файл рядом поднимает код до 3 и ПЕЧАТАЕТСЯ.
    nazvany = {i for i, _, _ in STOROZHA} | set(NE_STOROZHA)
    lezhit = sorted(p.name for p in KATALOG.glob("*.py") if p.name not in nazvany)
    proba("сейчас на диске нераспознанных файлов нет", not lezhit)
    podmena = NE_STOROZHA.pop("build_lec14.py", None)
    try:
        proba("изъятый из списка файл становится НЕРАСПОЗНАННЫМ",
              "build_lec14.py" in nerazobrannye())
    finally:
        if podmena is not None:
            NE_STOROZHA["build_lec14.py"] = podmena
    proba("после возврата список снова полон", not nerazobrannye())

    # Отчёт идёт через шаблон, значит доля охвата напечатана принудительно.
    buf = io.StringIO()
    progon(potok=buf)
    v = buf.getvalue()
    proba("доля охвата НАПЕЧАТАНА", "ОХВАТ (доля взятого от целого)" in v)
    proba("блок границ напечатан", "ЧЕГО ЭТА ПРОГРАММА НЕ ПРОВЕРЯЕТ" in v)
    proba("в отчёте все сторожа из списка",
          all(i in v for i, _, _ in STOROZHA))
    proba("сказано вслух, что коды не сравниваются",
          "НЕ СРАВНИВАЮТСЯ" in v)

    # Разностная на САМУ ДОЛЮ: её мало напечатать, она обязана ПАДАТЬ, когда
    # охват неполон. Иначе доля — украшение: печатается всегда и всегда 100%.
    podmena2 = NE_STOROZHA.pop("build_lec14_raskladki.py", None)
    try:
        buf2 = io.StringIO()
        kod2 = progon(potok=buf2)
        v2 = buf2.getvalue()
        proba("нераспознанный файл ОПУСКАЕТ долю ниже 100%",
              "100.0%" not in v2 and "ОХВАТ (доля взятого от целого)" in v2)
        proba("нераспознанный файл НАЗВАН в отчёте поимённо",
              "build_lec14_raskladki.py" in v2)
        proba("неполнота охвата даёт СВОЙ код 3, старший находок", kod2 == 3)
    finally:
        if podmena2 is not None:
            NE_STOROZHA["build_lec14_raskladki.py"] = podmena2
    proba("при полном списке доля ровно 100%", "100.0%" in (v or ""))

    imena_prob = sorted(proby)
    if len(set(imena_prob)) != len(imena_prob):
        print("ОТКАЗ: одноимённые пробы — счёт проб врёт.", file=sys.stderr)
        return 2
    print(f"проб: {len(proby)} — имена, а не только счёт:")
    for i in imena_prob:
        print(f"  {'УПАЛА  ' if i in upali else 'прошла '} {i}")
    if upali:
        print(f"\nОТКАЗ: упало {len(upali)}", file=sys.stderr)
        return 2
    print("\nвсе пробы прошли. Проба «конвейер МАСКИРУЕТ код» — замер причины,")
    print("а не довод о ней: упадёт она — модуль станет не нужен и скажет это сам.")
    return 0


if __name__ == "__main__":
    if "--samoproverka" in sys.argv:
        sys.exit(samoproverka())
    sys.exit(progon())
