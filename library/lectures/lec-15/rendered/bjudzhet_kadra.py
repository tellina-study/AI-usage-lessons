#!/usr/bin/env python3
"""Бюджет видимых слов НА КАДР — чтобы перебор ловился на втором кадре, а не на восьмом.

ЗАЧЕМ ОТДЕЛЬНОЙ ПРОГРАММОЙ. Механизм «назвал цель разделу — проверил после раздела»
проверен дважды и дважды дал одно: «Генерация гипотез» — велено 30,8, вышло 35,4 (×1,15);
«Публикационный конвейер» — велено 30–32, вышло 38,0 (×1,23). Два попадания подряд мимо
цели на 15–23% — это не недисциплинированность исполнителя, это негодный механизм:
цифра, проверяемая после раздела, узнаётся слишком поздно, чтобы на неё реагировать.
К моменту замера раздел написан, и остаётся резать написанное.

Здесь бюджет назначается КАДРУ: метка кадра × норма. После каждого кадра видно, сколько
он стоил и сколько осталось разделу. Перебор на втором кадре стоит двадцать слов, на
восьмом — сто двадцать.

Нормы берутся из pace14.py — единственного места, где они определены, чтобы два сторожа
не разошлись в норме и не начали работать друг против друга.

  python3 bjudzhet_kadra.py                 — вся дека по разделам
  python3 bjudzhet_kadra.py "Сборка"        — один раздел
  python3 bjudzhet_kadra.py --samoproverka
"""
import pathlib
import sys

import otchyot as shablon

ZDES = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ZDES))
import pace14  # нормы и разбор кадров — оттуда, своей копии здесь нет намеренно

NORMA = pace14.NORM  # НЕ своя копия: норма определена в pace14.py и берётся оттуда,
# иначе два сторожа разойдутся в норме и начнут работать друг против друга.


def sobrat(koren=None):
    koren = pathlib.Path(koren) if koren else ZDES.parent
    return pace14.read_deka(koren / "slides")


def cena_form(slides):
    """Замеренная цена каждой формы ПО ЭТОЙ ЖЕ ДЕКЕ: слов на минуту метки.

    Не норма и не цель — описание. Сравнение кадра с плоской нормой для дивайдера
    структурно недостижимо (в знаменателе 0,5 минуты, а назвать раздел надо целиком),
    и читатель, видя только плоский бюджет, начнёт экономить там, где экономия минут
    не даёт. Сравнение со СВОЕЙ формой этого не делает: оно говорит «тяжёл для
    дивайдера», а не «тяжёл вообще».
    """
    f = {}
    for sl in slides:
        a = f.setdefault(sl.get("type") or "без типа", [0.0, 0])
        a[0] += sl["timing"]; a[1] += sl["visible"]
    return {k: (v[1] / v[0] if v[0] else 0.0) for k, v in f.items()}


def otchyot(slides, skipped, total, tolko=None):
    L = [f"разобрано {len(slides)} кадров из {total}, пропущено {len(skipped)}"]
    if skipped:
        L += ["ПРОПУЩЕННЫЕ — их вес не учтён, и это не ноль, а неизвестность:"]
        L += ["  · " + s for s in skipped]
    L += ["", f"НОРМА: {NORMA} видимых слов на минуту метки. Бюджет кадра = метка × норма.", ""]
    ceny = cena_form(slides)
    razdely = {}
    for sl in slides:
        razdely.setdefault(sl.get("razdel") or "(без раздела)", []).append(sl)
    for imya, kadry in razdely.items():
        if tolko and tolko.lower() not in imya.lower():
            continue
        minut = sum(k["timing"] for k in kadry)
        slov = sum(k["visible"] for k in kadry)
        bjudzhet = minut * NORMA
        L += [f"── {imya}: {len(kadry)} кадров · {minut:.1f} мин · бюджет {bjudzhet:.0f} слов"]
        nakop = 0.0
        for k in sorted(kadry, key=lambda x: x["id"]):
            b = k["timing"] * NORMA
            d = k["visible"] - b
            nakop += d
            znak = "+" if d >= 0 else "−"
            cf = ceny.get(k.get("type") or "без типа", 0.0)
            svoya = k["timing"] * cf
            otn = f"{k['visible'] / svoya:.2f}" if svoya else "—"
            L += [f"   {k['id']:<5} метка {k['timing']:>4.1f} · видимых {k['visible']:>3}"
                  f" · бюджет {b:>5.1f} · {znak}{abs(d):>5.1f} · нарастающим {nakop:+.0f}"
                  f" · ×{otn} к своей форме ({k.get('type') or 'без типа'})"]
        itog = slov - bjudzhet
        sostoyanie = "в бюджете" if itog <= 0 else f"ПЕРЕБОР {itog:.0f} слов"
        L += [f"   итого: {slov} слов против {bjudzhet:.0f} — {sostoyanie}", ""]
    L += ["ДВЕ МЕРЫ РЯДОМ, И ОНИ РАЗНЫЕ:",
          "  · «бюджет» — плоский, метка × норма: что дека может себе позволить. Для формы",
          "    с короткой меткой (дивайдер, обложка) он структурно недостижим — назвать",
          "    раздел надо целиком, а в знаменателе полминуты. Экономить там бессмысленно:",
          "    рычаг у такого кадра — МЕТКА, а не слова.",
          "  · «× к своей форме» — замер по этой же деке: тяжёл ли кадр ДЛЯ СВОЕЙ формы.",
          "    Вот это и есть сигнал к правке; плоский бюджет для коротких форм — нет.",
          "",
          ]
    # Блок границ ушёл отсюда в ОБЩИЙ ПЕЧАТНИК (см. GRANICY ниже и вызов в
    # `__main__`). Заголовок у него был пятым написанием — «НЕ ДЕЛАЕТ» вместо
    # «НЕ ПРОВЕРЯЕТ», — и ровно на нём врал извлекатель, которым мерили
    # готовность сторожей (§2.3.58): он нашёл здесь 0 строк, хотя блок есть.
    return L


GRANICY = [
    "не выносит вердикта по деке — это pace14.py, и норма у них одна",
    "не знает, ЧТО резать: вес кадра не говорит, какая его строка лишняя",
    "не считает заметки — они нагрузки чтения не несут вовсе",
    "пропущенный кадр не считает нулём: он назван выше и не учтён нигде",
    "«× к своей форме» не нормативно: если ВСЯ форма собрана тяжело, отношение "
    "у каждого кадра будет около единицы, и перебор не покажется — это замер по "
    "себе же, он ловит выбросы внутри формы, а не вес формы целиком",
]


PROBY = [
    ("бюджет кадра = метка × норма", [{"id": "s01", "timing": 2.0, "visible": 62,
                                       "razdel": "A"}], 0),
    ("перебор на одном кадре назван", [{"id": "s01", "timing": 1.0, "visible": 50,
                                        "razdel": "A"}], 19),
    ("недобор не прячется", [{"id": "s01", "timing": 2.0, "visible": 20,
                              "razdel": "A"}], -42),
    ("два кадра складываются нарастающим",
     [{"id": "s01", "timing": 1.0, "visible": 41},
      {"id": "s02", "timing": 1.0, "visible": 41}], 20),
]


def proba_otchyota(kadry, skipped, zhdem_v_vyvode):
    """Прогоняет сам otchyot, а не арифметику рядом с ним: ломка в теле обязана ронять пробу."""
    L = "\n".join(otchyot(kadry, skipped, len(kadry) + len(skipped)))
    return all(x in L for x in zhdem_v_vyvode), L


def samoproverka() -> int:
    plohih = 0
    imena = [p[0] for p in PROBY]
    if len(imena) != len(set(imena)):
        print("ОТКАЗ: дубли в списке проб"); return 2
    for imya, kadry, zhdem in PROBY:
        for k in kadry:
            k.setdefault("razdel", "A")
        slov = sum(k["visible"] for k in kadry)
        bjudzhet = sum(k["timing"] for k in kadry) * NORMA
        vyshlo = round(slov - bjudzhet)
        if vyshlo != zhdem:
            plohih += 1
            print(f"ПРОБА УПАЛА: {imya} — ждали {zhdem}, вышло {vyshlo}")
    # проба на связь с pace14: норма обязана быть той же
    if NORMA is not pace14.NORM:
        plohih += 1
        print("ПРОБА УПАЛА: норма здесь не ТА ЖЕ, что в pace14 — заведена своя копия")
    # ПРОБЫ НА ТЕЛО ОТЧЁТА. Заведены после того, как две ломки из трёх не уронили ничего:
    # пробы считали арифметику по фикстурам, а не прогоняли отчёт, и бюджет кадра можно было
    # сломать, не задев ни одной (§2.3.28 — ломка, которая не ломает).
    telo = [
        ("бюджет кадра считается по МЕТКЕ, а не поштучно",
         [{"id": "s01", "timing": 2.0, "visible": 10, "razdel": "A"}], [], ["бюджет  61.6"]),
        ("пропущенный кадр НАЗВАН и объявлен неизвестностью",
         [{"id": "s01", "timing": 1.0, "visible": 10, "razdel": "A"}], ["s99: нет поля id"],
         ["ПРОПУЩЕННЫЕ", "s99: нет поля id", "не ноль, а неизвестность"]),
        ("кадр сравнивается СО СВОЕЙ ФОРМОЙ, а не только с плоским бюджетом",
         [{"id": "s01", "timing": 0.5, "visible": 40, "razdel": "A", "type": "section_divider"},
          {"id": "s02", "timing": 0.5, "visible": 20, "razdel": "A", "type": "section_divider"}],
         [], ["к своей форме (section_divider)", "×1.33", "×0.67"]),
        ("рычаг короткой формы назван МЕТКОЙ, а не словами",
         [{"id": "s01", "timing": 0.5, "visible": 40, "razdel": "A", "type": "section_divider"}],
         [], ["рычаг у такого кадра — МЕТКА, а не слова"]),
        ("перебор раздела назван словом ПЕРЕБОР",
         [{"id": "s01", "timing": 1.0, "visible": 90, "razdel": "A"}], [], ["ПЕРЕБОР"]),
    ]
    for imya, kadry, skipped, zhdem in telo:
        ok, L = proba_otchyota(kadry, skipped, zhdem)
        if not ok:
            plohih += 1
            print(f"ПРОБА УПАЛА: {imya} — в отчёте нет {zhdem}")
    print(f"проб: {len(PROBY) + 1 + len(telo)}, упало: {plohih}")
    return 2 if plohih else 0


if __name__ == "__main__":
    if {"--samoproverka", "--selftest"} & set(sys.argv):
        sys.exit(samoproverka())
    tolko = next((a for a in sys.argv[1:] if not a.startswith("--")), None)
    slides, skipped, total = sobrat()
    shablon.pechat("", otchyot(slides, skipped, total, tolko), GRANICY,
                   ohvat=(len(slides), total))
    sys.exit(1 if skipped else 0)
