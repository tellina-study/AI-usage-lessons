#!/usr/bin/env python3
"""Одна работа — все её числа: группировка чисел главы по (источник, величина).

ЗАЧЕМ ЗАВЕДЕНО (issue #382, 2026-12-12). За один день в главе Лекции 14 нашли ЧЕТЫРЕ ошибки
одного класса, и каждую — случайно, по одной:

  1. одна работа, два разных числа ОДНОЙ величины: главе приписано «Шеллу и Вандербург дали
     0,89», а рядом та же работа названа верно — 98,8%;
  2. одно число в ДВУХ разных величинах: 0,839 в таблице 4 стоит и как precision, и как
     accuracy, русское «точность» покрывает оба, и ошибка не случилась ПО СОВПАДЕНИЮ;
  3. число без источника: «AUC 0,78» у Ковача и др. (2002) — ноль вхождений в источнике;
  4. число, достроенное обращением округления: авторские «86% (358/418)» превратились в
     «361 из 418 = 86,4%».

Почему всё это прошло четырёх критиков. Сверка «глава ↔ слайды ↔ речь» ищет расхождения МЕЖДУ
артефактами и не смотрит внутрь одного. Числовой проход ищет ОДНО число во многих местах, а не
ДВА РАЗНЫХ числа об одном предмете. Между этими двумя проверками дыра ровно в форме этих
находок, и эта программа стоит в ней.

ГЛАВНЫЙ ЗАКОН КЛАССА (`notes/mcp-limitations.md` [#382-9]), под который программа обязана не
попасть сама: **шаблон сужает предмет поиска по какому-то одному признаку и слепнет по этому же
признаку; ищется не «число», а «число, записанное так, как я его себе представил.»**

Три следствия в устройстве программы:
  - число берётся и цифрой, и ПРОПИСЬЮ (лекцию произносят вслух, счёт звучит словами);
  - словарь величин и список имён систем СОБИРАЮТСЯ ИЗ ФАЙЛОВ, а не пишутся из головы;
  - слово рядом с числом, которого в собранном словаре нет, печатается как
    `величина: НЕ ОПОЗНАНА (рядом «…»)` и НЕ ВЫБРАСЫВАЕТСЯ. Выброшенное незнакомое — это и
    есть слепота по собственному сужению.

РАЗДЕЛЕНИЕ ТРУДА ЖЁСТКОЕ: **программа ГРУППИРУЕТ, человек СУДИТ.** Здесь нет ни одного
вердикта «верно/неверно». Программа предъявляет обе записи с адресами и называет, чего не
хватает, чтобы решить. Классификация «какое из двух чисел правильное» требует чтения источника
и в код не вынесена намеренно.

ПЕЧАТАЮТСЯ ВСЕ ГРУППЫ, а не только нарушения: отчёт, показывающий лишь то, что ожидал увидеть,
сам становится тем шаблоном, против которого заведён.

ВЫХОД — пять разделов находок:
  Р1  группа (источник, величина) с >1 РАЗЛИЧНЫМ значением — класс «одна работа, два числа»;
  Р2  одно значение под >1 РАЗЛИЧНОЙ величиной у одного источника — зеркало Р1, по значению
      он невидим;
  Р3  значение главы, которого нет в замке/свежести, или найденное ТОЛЬКО в снимающей записи
      («СНЯТО», зачёркнуто, «числа нет») — класс «число без источника»;
  Р4  источники, у которых в главе есть числа, а в замке нет ни одного упоминания;
  Р5  числа, не привязанные ни к одному источнику (их много, это нормально; список обязателен);
  Р6  РАЗРЯДЫ, НЕ ЯВЛЯЮЩИЕСЯ ЧИСЛОМ: класс модели · имя метода/системы · год · авторы —
      расхождение по каждому печатается ровно так же, как расхождение значений;
  Р7  каждое употребление двусмысленного «точность» (и «правильность», «доля верных»,
      `precision`, `accuracy`) с адресом и с выводимой из контекста величиной.

ВТОРАЯ ОСЬ СУЖЕНИЯ — РАЗРЯД ПРОВЕРЯЕМОГО (расширение 12.12.2026, владелец работы). Первая
версия этой программы проверяла ЧИСЛА и по построению пропускала вот это: реестр называл
заявку #6 «**TESS CNN**», а глава говорит «лучший результат там дал **случайный лес** на
одиннадцати табличных признаках, **а не свёрточная сеть**», и таблица 4 самой работы это
подтверждает. Глава была права, реестр противоречил ей **ИМЕНЕМ, а не числом** — числовой
проход такого не ловит никогда. Тот же закон [#382-9], только сужение не по форме записи
числа, а по разряду проверяемого: ищется не «утверждение о работе», а «число о работе».
Поэтому Р6 группирует по источнику ещё четыре разряда и печатает их теми же правилами:
все группы, а не только нарушения.

ИСПОЛЬЗОВАНИЕ
  python3 sverka_odna_rabota_vse_chisla.py --selftest
  python3 sverka_odna_rabota_vse_chisla.py                       # пути по умолчанию, lec-15
  python3 sverka_odna_rabota_vse_chisla.py --glava A.md B.md --zamok L.md [--kratko]

КОДЫ ВОЗВРАТА: 0 — прогон состоялся (находки могут быть, вердикт не выносится);
2 — САМОТЕСТ НЕ ПРОЙДЕН, программа отказывается судить; 5 — ошибка аргументов/чтения.

САМОТЕСТ ОБЯЗАТЕЛЕН: без пройденного самотеста вердикт не выдаётся никогда (`--bez-selftest`
нет и не будет).
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict

# ---------------------------------------------------------------- настройки

# Стем попадает в словарь величин, если стоял рядом с измерением не просто N раз, а в N
# РАЗНЫХ единицах текста. Порог по общей частоте не работает: одна дословная англоязычная
# выписка из статьи, лежащая в одной клетке таблицы, даёт десяток своих слов «рядом с числом»
# и заводит их в величины («dropping», «labeled»). Замерено на первом прогоне: порог-по-частоте
# 2 дал 3 210 «величин» и 1 334 ложных расхождения. Настоящая величина повторяется по корпусу,
# слово из одной цитаты — нет.
MIN_EDINITS_VELICHINA = 3
MIN_FREQ_SISTEMA = 2     # латинский токен, встреченный ≥2 раза, попадает в имена систем
MIN_LEN_SISTEMA = 4
WINDOW_WORDS = 3         # сколько слов вокруг числа смотрим на величину (±3, не ±6:
                         # на ±6 величина соседнего числа перетягивает чужое)
OKRUGLENIE_OTN = 0.01    # относительная близость, при которой пара помечается «похоже на округление»

# Мой список, НЕ собранный из файлов, — и поэтому печатается отдельно и назван моим.
# Это служебные слова языка и слова разметки, а не предметные величины.
SLUZHEBNYE = set("""
и а но или же бы ли не ни да то та те тот этот эта это эти тут там здесь где когда как что чем
чём чего чему который которая которое которые при про для над под перед после до из изо от ото
по за на во в с со к ку у о об обо без через между вокруг около почти лишь уже ещё если чтобы
хотя потому поэтому значит стоит быть был была было были есть нет сам сама само сами свой своя
своё свои его её их наш наша наше наши мой моя моё мои весь вся всё все один одна одно одни
раз два три много мало более менее самый также тоже вот итак т.е тыс др стр рис табл см гг
the of and in on at to for with from is are was were this that these those not no it its as by
or an be been has have had which where when than then also both each only same such very
раздел разделе разделу разделы часть части часть глава главе главы главу кадр кадре кадра
вопрос вопроса вопросе строка строке строки строк уровень уровня уровне лекция лекции лекцию
пункт пункте таблица таблице слайд слайде абзац абзаце карточка карточке страница странице
год года году годы годов января февраля марта апреля мая июня июля августа сентября октября
ноября декабря месяц месяца месяцев день дня дней
""".split())

MESYATSY = {"январ", "феврал", "март", "апрел", "ма", "июн", "июл", "август", "сентябр",
            "октябр", "ноябр", "декабр"}

# Стемы служебных и глагольных форм, попадавшие в величины на прогонах. Список МОЙ, не
# собранный: «дал», «ест», «против», «одн», «показ» стоят рядом с числом так же часто, как
# настоящая величина, и частотой от неё не отличаются.
SLUZH_DOP = set("""
дал дав дав дас дан показ сообщ назв став стал сдел получ сост входит вход говор пиш чита
счита брал бер имеет име остал оказ прошл прежн нов перв втор трет посл сам друг кажд
против около почти свыше более менее всего итого примерн порядк одн друг тот сам такж
той тот том тем тех та те этой этом эту эти этих своей своём своих обеих обоих
нём них нем ней него неё тому той-же шум
""".split())

# Латинские величины — ОБЪЯВЛЕННЫЙ список. Причина: русская глава свои величины называет
# по-русски, а латинское слово рядом с числом почти всегда стоит внутри ДОСЛОВНОЙ выписки
# из англоязычной статьи — там метка не наша и оценке не подлежит. На прогоне без этого
# ограничения в величины вошли `contain`, `hallucination`, `semantic`, `level`, `problem`.
# Настоящие латинские метрики перечислены здесь и печатаются вместе со словарём.
LAT_VELICHINY = {"precision", "recall", "accuracy", "auc", "roc", "f1", "lddt", "rmsd",
                 "tm-score", "mae", "rmse", "map", "ndcg", "ppv", "npv", "iou", "dice",
                 "r2", "mcc", "auprc", "auroc", "bleu", "rouge", "perplexity", "elo",
                 "pass", "top", "mau", "flops", "tflops", "tpu", "gpu"}

# Структурные указатели: число СРАЗУ после такого слова — адрес, не измерение.
UKAZATELI = set("""
раздел раздела разделе разделы разделов часть части частей глава главе главы главу глав
кадр кадре кадра вопрос вопроса вопросе вопросов строка строке строки строк строку
уровень уровня уровне уровней лекция лекции лекцию лекций пункт пункта таблица таблице табл
слайд слайде слайда абзац абзаца карточка карточке карточка рисунок рис версия версии версию
том тома выпуск выпуска стр страница страницы issue приложение решение решением решения
""".split())

# Английские слова, которые заведомо не имена систем. Список мой, печатается отдельно.
LAT_SLUZHEBNYE = {
    "The", "This", "That", "These", "Those", "There", "Here", "What", "When", "Where", "Which",
    "With", "From", "Into", "Over", "Under", "About", "After", "Before", "Using", "Used",
    "Each", "Only", "Same", "Such", "Very", "Both", "More", "Most", "Less", "Than", "Then",
    "Also", "Level", "Levels", "System", "Systems", "Table", "Figure", "Page", "Pages",
    "Received", "Accepted", "Published", "Note", "Notes", "Data", "Deep", "Human", "Single",
    "Research", "Science", "Letters", "Review", "Reviews", "Journal", "Report", "Reports",
    "Automated", "Agentic", "Materials", "Energy", "Discovery", "Forecasting", "Integrity",
    "Neuroscience", "Behaviour", "Methods", "Biology", "Chemistry", "Physics", "Open", "Recipe",
    "Training", "Towards", "Robust", "Mathematical", "Reasoning", "Advanced", "Version",
    "Olympiad", "Accelerating", "Scientific", "Identifying", "Exoplanets", "Learning",
    "Machine", "Technology", "Precision", "Recall", "Accuracy", "Score", "Tier", "Tiers",
    "Private", "Public", "Full", "Base", "Problems", "Problem", "Gold", "Silver", "Bronze",
}

# СЛОВАРЬ КЛАССОВ МОДЕЛИ/МЕТОДА — ОБЪЯВЛЕН, не собран частотой, и печатается целиком.
# Собран ЧТЕНИЕМ входных файлов (все перечисленные формы в них встречаются), но объявлен
# явно, потому что синонимия класса («свёрточная сеть» = CNN) частотой не выводится, а
# случай 8 самотеста требует отличать объявленный синоним от неизвестного слова.
# Класс, которого здесь нет, печатается как «НЕ ОПОЗНАН» и идёт человеку на суждение —
# НЕ в нарушения: программа группирует, судит человек.
KLASSY_MODELEY = {
    "свёрточная сеть": [r"св[её]рточн\w*(?:\s+(?:нейронн\w*\s+)?сет\w*)?", r"\bCNN\b",
                        r"\bConvNet\b", r"\bAstroNet\b"],
    "случайный лес": [r"случайн\w*\s+лес\w*", r"\bRandom\s+Forest\b", r"\bRF\b"],
    "решающее дерево": [r"решающ\w*\s+дерев\w*", r"\bDecision\s+Tree\b"],
    "ближайшие соседи": [r"ближайш\w*\s+сосед\w*", r"ближайшее\s+соседнее", r"\bKNN\b",
                         r"\bk-NN\b"],
    "градиентный бустинг": [r"градиентн\w*\s+бустинг\w*", r"\bXGBoost\b", r"\bGBDT\b",
                            r"\bLightGBM\b", r"\bCatBoost\b"],
    "трансформер": [r"трансформер\w*", r"\bTransformer\b"],
    "гауссовский процесс": [r"гауссовск\w*\s+процесс\w*", r"гауссовским\s+процессом",
                            r"\bGaussian\s+Process\b", r"\bGP\b"],
    "байесовская оптимизация": [r"байесовск\w*\s+оптимизац\w*", r"\bBayesian\s+[Oo]ptimi[sz]ation\b",
                                r"\bBO\b"],
    "языковая модель": [r"языков\w*\s+модел\w*", r"больш\w*\s+языков\w*\s+модел\w*",
                        r"\bLLM\b", r"\bLLMs\b"],
    "линейная регрессия": [r"линейн\w*\s+регресси\w*", r"\bLinear\s+Regression\b"],
    "логистическая регрессия": [r"логистическ\w*\s+регресси\w*", r"\bLogistic\s+Regression\b"],
    "графовая сеть": [r"графов\w*\s+сет\w*", r"\bGNN\b", r"\bGraph\s+Neural\s+Network\b"],
    "диффузионная модель": [r"диффузионн\w*\s+модел\w*", r"\bDiffusion\s+[Mm]odel\b"],
    "многослойный перцептрон": [r"многослойн\w*\s+перцептрон\w*", r"\bMLP\b"],
    "согласованная фильтрация": [r"согласованн\w*\s+фильтрац\w*", r"\bmatched\s+filter\w*\b"],
    "пороговый алгоритм": [r"пороговы\w*\s+алгоритм\w*", r"\bBox\s+Least\s+Squares\b", r"\bBLS\b"],
    "нейросеть без названного класса": [r"нейросет\w*", r"нейронн\w*\s+сет\w*",
                                        r"нейросетев\w*"],
}
# Формы, похожие на класс модели, но в словаре не объявленные: печатаются «НЕ ОПОЗНАН».
RE_POKHOZH_NA_KLASS = re.compile(
    r"\b(?:[а-яё]+(?:н|ов|ев)\w*\s+(?:сет\w+|модел\w+|лес\w*|дерев\w*|процесс\w*|"
    r"регресси\w+|бустинг\w*|классификатор\w*|алгоритм\w*))", re.I)


# ---------------------------------------------------------------- нормализация

NBSPS = "    ⁠"


def nfkc(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    for ch in NBSPS:
        s = s.replace(ch, " ")
    return s


SUF_RU = ["ами", "ями", "ого", "его", "ому", "ему", "ыми", "ими", "ость", "есть",
          "ая", "яя", "ое", "ее", "ые", "ие", "ый", "ий", "ой", "ей", "ом", "ем",
          "ах", "ях", "ам", "ям", "ов", "ев", "ью", "ия", "ии",
          "и", "ы", "а", "я", "е", "у", "ю", "о", "ь"]


def stem(w: str) -> str:
    """Стем для склейки падежей. Минимальная длина остатка — 3: без этого «доля» и «доли»
    расходятся в разные величины, то есть программа слепнет по падежу."""
    w = w.lower().replace("ё", "е")
    if re.fullmatch(r"[a-z0-9]+", w):
        return w[:-1] if len(w) > 4 and w.endswith("s") else w
    for suf in SUF_RU:
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)]
    return w


SLUZH_STEM = {stem(w) for w in SLUZHEBNYE} | {stem(w) for w in SLUZH_DOP} | SLUZHEBNYE


def slova(text: str):
    """Слова с их границами. `re` по \\w с флагом UNICODE, НЕ `grep -P`: замерено в этом
    производстве ([#382-6]) — PCRE считает \\b/\\w по байтам и на кириллице даёт ложный ноль,
    который выглядит как подтверждение чистоты."""
    return [(m.group(0), m.start(), m.end()) for m in re.finditer(r"[^\W\d_]+", text, re.U)]


# ---------------------------------------------------------------- числа прописью

CIFRY = {
    "ноль": 0, "нуль": 0, "нол": 0,
    "один": 1, "одна": 1, "одно": 1, "одного": 1, "одной": 1, "одном": 1, "одним": 1, "одну": 1,
    "два": 2, "две": 2, "двух": 2, "двум": 2, "двумя": 2,
    "три": 3, "трех": 3, "трём": 3, "трем": 3, "тремя": 3, "трёх": 3,
    "четыре": 4, "четырех": 4, "четырёх": 4, "четырем": 4, "четырём": 4, "четырьмя": 4,
    "пять": 5, "пяти": 5, "пятью": 5,
    "шесть": 6, "шести": 6, "шестью": 6,
    "семь": 7, "семи": 7, "семью": 7,
    "восемь": 8, "восьми": 8, "восемью": 8, "восьмью": 8,
    "девять": 9, "девяти": 9, "девятью": 9,
    "десять": 10, "десяти": 10, "десятью": 10,
    "одиннадцать": 11, "одиннадцати": 11,
    "двенадцать": 12, "двенадцати": 12,
    "тринадцать": 13, "тринадцати": 13,
    "четырнадцать": 14, "четырнадцати": 14,
    "пятнадцать": 15, "пятнадцати": 15,
    "шестнадцать": 16, "шестнадцати": 16,
    "семнадцать": 17, "семнадцати": 17,
    "восемнадцать": 18, "восемнадцати": 18,
    "девятнадцать": 19, "девятнадцати": 19,
    "двадцать": 20, "двадцати": 20,
    "тридцать": 30, "тридцати": 30,
    "сорок": 40, "сорока": 40,
    "пятьдесят": 50, "пятидесяти": 50,
    "шестьдесят": 60, "шестидесяти": 60,
    "семьдесят": 70, "семидесяти": 70,
    "восемьдесят": 80, "восьмидесяти": 80,
    "девяносто": 90, "девяноста": 90,
    "сто": 100, "ста": 100,
    "двести": 200, "двухсот": 200, "двумястами": 200,
    "триста": 300, "трехсот": 300, "трёхсот": 300,
    "четыреста": 400, "четырехсот": 400, "четырёхсот": 400,
    "пятьсот": 500, "пятисот": 500,
    "шестьсот": 600, "шестисот": 600,
    "семьсот": 700, "семисот": 700,
    "восемьсот": 800, "восьмисот": 800,
    "девятьсот": 900, "девятисот": 900,
}
MNOZHITELI = {"тысяч": 1000, "тысяча": 1000, "тысячи": 1000, "тысяче": 1000, "тысячу": 1000,
              "тысячах": 1000, "тысячам": 1000, "тысячами": 1000, "тыс": 1000,
              "миллион": 10**6, "миллиона": 10**6, "миллионов": 10**6, "миллиону": 10**6,
              "миллионе": 10**6, "миллионах": 10**6, "миллионами": 10**6, "млн": 10**6,
              "миллиард": 10**9, "миллиарда": 10**9, "миллиардов": 10**9, "млрд": 10**9}
DOLI = {"десятых": 10, "сотых": 100, "тысячных": 1000}
POLU = {"полтора": 1.5, "полторы": 1.5, "полутора": 1.5, "полтораста": 150}


def chisla_propisyu(text: str):
    """Числа прописью. Возвращает [(знач, нач, кон, дословно)]. Пропись обязательна: это
    лекция, счёт произносят вслух, и «тридцать восемь тысяч» — то же число, что 38 000."""
    ws = slova(text)
    out, i = [], 0
    while i < len(ws):
        w0 = ws[i][0].lower().replace("ё", "е")
        if w0 in POLU:
            val, j = POLU[w0], i + 1
            if j < len(ws) and ws[j][0].lower() in MNOZHITELI:
                val *= MNOZHITELI[ws[j][0].lower()]
                j += 1
            out.append((val, ws[i][1], ws[j - 1][2], text[ws[i][1]:ws[j - 1][2]]))
            i = j
            continue
        if w0 not in CIFRY:
            i += 1
            continue
        acc, j = 0, i
        while j < len(ws) and ws[j][0].lower().replace("ё", "е") in CIFRY:
            acc += CIFRY[ws[j][0].lower().replace("ё", "е")]
            j += 1
        # «целых» + дробная часть: «ноль целых девять» → 0,9
        if j < len(ws) and ws[j][0].lower().startswith("цел"):
            k, frac = j + 1, 0
            while k < len(ws) and ws[k][0].lower().replace("ё", "е") in CIFRY:
                frac = frac * 10 + CIFRY[ws[k][0].lower().replace("ё", "е")] if frac else \
                    CIFRY[ws[k][0].lower().replace("ё", "е")]
                k += 1
            delitel = 10 ** max(1, len(str(int(frac))))
            if k < len(ws) and ws[k][0].lower() in DOLI:
                delitel = DOLI[ws[k][0].lower()]
                k += 1
            acc = acc + frac / delitel
            j = k
        elif j < len(ws) and ws[j][0].lower() in MNOZHITELI:
            acc *= MNOZHITELI[ws[j][0].lower()]
            j += 1
        out.append((float(acc), ws[i][1], ws[j - 1][2], text[ws[i][1]:ws[j - 1][2]]))
        i = j
    return out


# ---------------------------------------------------------------- признаки источника

RE_ARXIV = re.compile(r"(?:arXiv|arxiv|ar5iv)\s*:?\s*(\d{4}\.\d{4,5})|\b(\d{4}\.\d{4,5})\b")
RE_DOI = re.compile(r"\b10\.\d{4,9}/[^\s,;)»\"'\]`|]+")
RE_PMC = re.compile(r"\bPMC\d{5,9}\b|\bPMID[:\s]*\d{4,9}\b")
# «Ковач и др., 2002», «Шеллу и Вандербург, 2018», «Ковачем с соавторами в 2002 году»,
# «Норта 1943 года». Фамилия — кириллица с заглавной; год 1900-2035.
RE_RU_AUTH = re.compile(
    r"\b([А-ЯЁ][а-яё]{2,}(?:-[А-ЯЁ][а-яё]{2,})?)"
    r"(?:\s*(?:и|с)\s+(?:др\.|соавторами|соавтором|[А-ЯЁ][а-яё]{2,}(?:ом|а|ы)?))?"
    r"[,\s]+(?:в\s+)?(19\d\d|20[0-3]\d)\b")
RE_LAT_AUTH = re.compile(
    r"\b([A-Z][a-zÀ-ÿ]{2,})\s*(?:et\s+al\.?|&\s*[A-Z][a-z]+|and\s+[A-Z][a-z]+)"
    r"(?:,?\s*(19\d\d|20[0-3]\d))?")
RE_LAT_TOKEN = re.compile(r"\b([A-Z][A-Za-z0-9]*(?:[-–][A-Za-z0-9]+)*)\b")
RE_VENUE = re.compile(r"\b([A-Z][A-Za-z&.]{2,})\s+\d{1,4}\s*[:,(]\s*\d")
RE_INSTR_LINE = re.compile(r"^\s*(?:metod|method|метод)\s*:", re.I)


def harvest_sistemy(units):
    """Имена систем — ИЗ ФАЙЛОВ, не из головы. Кандидат — латинский токен с заглавной,
    встреченный ≥MIN_FREQ_SISTEMA раз. Из кандидатов структурно вычитаются три класса,
    и каждый выводится ИЗ ТЕКСТА, а не объявляется:
      - журнал/издание: токен, за которым стоит том и страница («Nature 624:86»);
      - фамилия: токен перед «et al.» / «& Фамилия» / «and Фамилия»;
      - инструмент проверки: токен из строки `metod:` во фронтматтере входных файлов.
    Все три списка печатаются — чтобы вычитание можно было проверить, а не принять на слово."""
    freq, venues, authors, instruments = Counter(), set(), set(), set()
    for u in units:
        t = u.text
        if RE_INSTR_LINE.match(t):
            instruments |= {m.group(1) for m in RE_LAT_TOKEN.finditer(t)}
        for m in RE_VENUE.finditer(t):
            venues.add(m.group(1))
        for m in RE_LAT_AUTH.finditer(t):
            authors.add(m.group(1))
        # токены внутри DOI/URL в счёт не идут
        masked = RE_DOI.sub(" ", t)
        masked = re.sub(r"https?://\S+", " ", masked)
        masked = re.sub(r"\b[\w./-]+\.md\b", " ", masked)
        for m in RE_LAT_TOKEN.finditer(masked):
            freq[m.group(1)] += 1
    # Служебные маркеры разметки ([VFY-day-of], LO3, s12) именами систем не являются:
    # они опознаны теми же шаблонами, которыми числа снимаются как «не измерение».
    markery = re.compile(r"^(?:VFY|VFY-day-of|FACT-CHECK|VERIFY-DAY-OF|LO\d|TODO|NOTE|"
                         r"P\d|SHA|URL|HTTP|HTTPS|REST|XML|JSON|CSV|PDF|PPTX|MD)$", re.I)
    sistemy = {w for w, n in freq.items()
               if n >= MIN_FREQ_SISTEMA and len(w) >= MIN_LEN_SISTEMA
               and w not in venues and w not in authors and w not in instruments
               and w not in LAT_SLUZHEBNYE and re.search(r"[A-Za-z]{3}", w)
               and not markery.match(w)}
    return sistemy, venues, authors, instruments


RE_RU_SOAVT = re.compile(
    r"\b([А-ЯЁ][а-яё]{2,}(?:-[А-ЯЁ][а-яё]{2,})?)\s+(?:и\s+др\.|с\s+соавторами|с\s+соавтором|"
    r"и\s+соавторы)")
RE_RU_BARE = re.compile(r"\b([А-ЯЁ][а-яё]{2,}(?:-[А-ЯЁ][а-яё]{2,})?)\b")


def ssylka_pravdopodobna(text: str, m):
    """Отличает ссылку «Ковач и др., 2002» от даты «Работа 2026 года». Один и тот же фильтр
    применяется И при сборе реестра фамилий, И при поиске источников: на прогоне он стоял
    только в сборе, и `ru:работ` всё равно попадал в источники через прямой шаблон — то есть
    отсев был, а слепота осталась. Два места, одно правило."""
    if re.match(r"\s*год", text[m.end():m.end() + 7]):
        return False
    return bool(re.search(r"др\.|соавтор|,\s*(?:в\s+)?\d{4}", text[m.start():m.end()]))


def harvest_familii(units):
    """Фамилии — ИЗ ФАЙЛОВ. Регистрируется та фамилия, что хотя бы раз названа в ссылочном
    контексте: «Фамилия, 2018», «Фамилия и др.», «Фамилия с соавторами». После этого ГОЛОЕ
    упоминание зарегистрированной фамилии («у Шеллу и Вандербурга…») привязывается к тому же
    источнику. Без этого программа слепла по падежу и по отсутствию года: второе упоминание
    той же работы без года не привязывалось вовсе, и класс «одна работа — два числа» мимо
    неё проходил. Поймано собственным самотестом, случай 1.

    ОТСЕВ ОБЫЧНЫХ СУЩЕСТВИТЕЛЬНЫХ — правилом из корпуса, не стоп-листом из головы.
    «Работа 2026 года», «Заявка 2018 года», «Число 1943» проходят шаблон ссылки и на первом
    прогоне дали источники `ru:работ`, `ru:заявк`, `ru:числ` — 10 ложных групп расхождения.
    Правило: кандидат отбрасывается, если то же слово встречается в корпусе СО СТРОЧНОЙ
    буквы («работы», «заявка», «числа» — встречаются; «Ковача», «Шеллу» — никогда).
    Второе правило: год, за которым стоит «года/году», — дата, а не ссылка.
    Оба отсева печатаются списком, чтобы их можно было проверить."""
    strochnye = set()
    for u in units:
        for w, a, b in slova(u.text):
            if w[0].islower() and re.fullmatch(r"[а-яё]+", w):
                strochnye.add(norm_familia(w))
    cand, otsev = {}, {}
    for u in units:
        for m in RE_RU_AUTH.finditer(u.text):
            if not ssylka_pravdopodobna(u.text, m):
                otsev.setdefault(m.group(1),
                                 "дата или «Слово ГОД» без запятой и без «и др.»")
                continue
            cand.setdefault(norm_familia(m.group(1)), m.group(1))
        for m in RE_RU_SOAVT.finditer(u.text):
            cand.setdefault(norm_familia(m.group(1)), m.group(1))
    reg = {}
    for k, v in cand.items():
        if k in strochnye:
            otsev.setdefault(v, "то же слово есть в корпусе со строчной буквы")
            continue
        reg[k] = v
    harvest_familii.otsev = otsev
    return reg


def norm_familia(s: str) -> str:
    s = s.lower().replace("ё", "е")
    for suf in ("ами", "ом", "ем", "ым", "им", "а", "я", "у", "ю", "е", "ой", "ей"):
        if s.endswith(suf) and len(s) - len(suf) >= 4:
            return s[: -len(suf)]
    return s


def find_sources(text: str, sistemy, familii=None):
    """[(вид, ключ, дословно, (нач, кон))]. Ключи НЕ сращиваются между видами: латинская и
    кириллическая запись одной фамилии остаются разными ключами — см. «чего не ловлю»."""
    out = []
    for m in RE_DOI.finditer(text):
        out.append(("doi", m.group(0).lower().rstrip(".,;"), m.group(0), m.span()))
    for m in RE_ARXIV.finditer(text):
        ident = m.group(1) or m.group(2)
        out.append(("arxiv", "arxiv:" + ident, m.group(0), m.span()))
    for m in RE_PMC.finditer(text):
        out.append(("pmc", m.group(0).upper().replace(" ", ""), m.group(0), m.span()))
    for m in RE_LAT_AUTH.finditer(text):
        out.append(("lat", "lat:" + m.group(1).lower(), m.group(0), m.span()))
    for m in RE_RU_AUTH.finditer(text):
        if not ssylka_pravdopodobna(text, m):
            continue
        k = norm_familia(m.group(1))
        if familii is not None and k not in familii:
            continue
        out.append(("ru", "ru:" + k, m.group(0), m.span()))
    for m in RE_LAT_TOKEN.finditer(text):
        if m.group(1) in sistemy:
            out.append(("sys", "sys:" + m.group(1).lower(), m.group(1), m.span()))
    if familii:
        vzyato = {sp for _, _, _, sp in out}
        for m in RE_RU_BARE.finditer(text):
            k = norm_familia(m.group(1))
            if k not in familii:
                continue
            if any(a <= m.start() and m.end() <= b for a, b in vzyato):
                continue
            out.append(("ru", "ru:" + k, m.group(1), m.span()))
    # один ключ в одной единице — один раз
    seen, uniq = set(), []
    for vid, key, surf, sp in out:
        if key in seen:
            continue
        seen.add(key)
        uniq.append((vid, key, surf, sp))
    return uniq


# ---------------------------------------------------------------- единицы текста

class Unit:
    """Единица текста. `row` — полная строка таблицы, если единица это КЛЕТКА.

    Почему клетка, а не строка. Строка таблицы в файлах свежести несёт до двух тысяч знаков,
    дословную англоязычную выписку, три-четыре источника и десяток чисел. Привязывая каждое
    число ко каждому источнику строки, программа печатала расхождение там, где его нет
    (замерено: 1 334 группы Р1 на первом прогоне, почти все ложные). Поэтому число и его
    величина живут в КЛЕТКЕ, а источник берётся сначала из той же клетки и только потом —
    из строки, и это второе печатается более слабой привязкой."""

    __slots__ = ("path", "line", "text", "head", "kind", "strike", "row")

    def __init__(self, path, line, text, head, kind, strike, row=None):
        self.path, self.line, self.text = path, line, text
        self.head, self.kind, self.strike = head, kind, strike
        self.row = row

    @property
    def addr(self):
        return f"{os.path.basename(self.path)}:{self.line}"


RE_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[«\"*\[(A-ZА-ЯЁ])")
ABBR_TAIL = re.compile(r"(?:\b(?:др|т|е|д|п|рис|табл|см|стр|гг|г|с|руб|млн|млрд|тыс|vs|al|Dr|Nat)\.|"
                       r"\d\.|§\d+(?:\.\d+)*\.)$")


def split_sentences(line: str):
    parts, buf = [], ""
    for piece in RE_SENT_SPLIT.split(line):
        cand = (buf + " " + piece).strip() if buf else piece
        if ABBR_TAIL.search(cand.rstrip()):
            buf = cand
            continue
        parts.append(cand)
        buf = ""
    if buf:
        parts.append(buf)
    return [p for p in parts if p.strip()]


def read_units(path):  # noqa: C901
    """Единица = строка таблицы целиком (величина и значение живут в разных клетках одной
    строки, рвать её нельзя) либо предложение абзаца/пункта списка. Заголовки не единицы,
    но держат контекст: признак в заголовке подраздела привязывает его предложения."""
    units, head = [], ""
    if not hasattr(read_units, "propushcheno"):
        read_units.propushcheno = 0
        read_units.fm_strok = 0
    fm, fm_konets = False, False
    with open(path, encoding="utf-8") as f:
        for i, raw in enumerate(f, 1):
            line = nfkc(raw.rstrip("\n"))
            # YAML-фронтматтер — метаданные оркестрации, а не утверждения о работах. Он
            # освобождён от проверки так же, как во всех остальных сторожах проекта; без
            # этого его собственные числа (счёт слов, доля strict-in) приезжали в отчёт
            # находками о чужих источниках.
            if line.strip() == "---" and not fm_konets:
                if not fm and not units:
                    fm = True
                    read_units.fm_strok += 1
                    continue
                if fm:
                    fm, fm_konets = False, True
                    read_units.fm_strok += 1
                    continue
            if fm:
                read_units.fm_strok += 1
                continue
            if not line.strip():
                continue
            m = re.match(r"^(#{1,6})\s+(.*)$", line)
            if m:
                head = m.group(2).strip()
                units.append(Unit(path, i, line, head, "heading", False))
                continue
            # Строка оглавления и маркер кадра — навигация, а не утверждение: они дословно
            # повторяют заголовок, и каждое число заголовка печаталось трижды.
            if re.match(r"^\s*[-*]\s*\[[^\]]*\]\(#", line) or re.match(r"^\s*\[кадр:", line):
                read_units.propushcheno += 1
                continue
            strike = "~~" in line
            if line.lstrip().startswith("|"):
                if re.fullmatch(r"[\s|:\-]+", line):
                    continue
                for cell in line.strip().strip("|").split("|"):
                    if cell.strip():
                        units.append(Unit(path, i, cell.strip(), head, "cell",
                                          strike or "~~" in cell, row=line))
                continue
            for s in split_sentences(line):
                units.append(Unit(path, i, s, head, "text", strike or "~~" in s))
    return units


# ---------------------------------------------------------------- числа цифрой

RE_DROB = re.compile(r"(\d[\d ]*(?:[.,]\d+)?)\s*(?:[а-яё]+\s+){0,2}из\s+(\d[\d ]*(?:[.,]\d+)?)")
RE_DIAP = re.compile(r"(\d+(?:[.,]\d+)?)\s*[–—]\s*(\d+(?:[.,]\d+)?)")
RE_CHISLO = re.compile(r"(\d{1,3}(?: \d{3})+|\d+)([.,]\d+)?\s*(%|×|-кратн\w*)?")

NM_MASKS = [
    ("адрес источника (DOI/arXiv/PMC/URL)",
     [RE_DOI, re.compile(r"(?:arXiv|arxiv|ar5iv)\s*:?\s*\d{4}\.\d{4,5}"), RE_PMC,
      re.compile(r"https?://\S+"), re.compile(r"\b\d{4}\.\d{4,5}\b")]),
    ("адрес файла/строки",
     [re.compile(r"\b[\w./-]+\.(?:md|py|yaml|json|pptx|pdf)(?::\d+)?\b"),
      re.compile(r"\b(?:part|chapter|lec|sem)-?\d+\b", re.I)]),
    ("дата",
     [re.compile(r"\b\d{1,2}\.\d{2}\.\d{4}\b"), re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),
      re.compile(r"\b\d{1,2}\s*[–-]\s*\d{1,2}\.\d{2}\.\d{4}\b")]),
    ("номер раздела/кадра/заявки",
     [re.compile(r"§\s*\d+(?:\.\d+)*"), re.compile(r"#\s*\d+"), re.compile(r"\bs\d{2}\b"),
      re.compile(r"\b[PРЛ][-–]?\d+(?:/\d+)?\b"), re.compile(r"\bLO\d+[a-z]?\b"),
      re.compile(r"\bТаблиц\w*\s+\d+(?:\.\d+)*"), re.compile(r"\bтабл\.\s*\d+"),
      re.compile(r"\bv\d+(?:\.\d+)*\b"), re.compile(r"\b\d+(?:\.\d+)+\s"),
      re.compile(r"\[VFY[^\]]*\]")]),
    ("том и страницы издания",
     [re.compile(r"\b[A-ZА-Я][A-Za-zА-Яа-я&.]{2,}(?:\s[A-ZА-Я][A-Za-zА-Яа-я&.]+)*"
                 r"[,:]?\s\d{1,4}\s*[:,(]\s*\d+(?:\s*[–—-]\s*\d+)?\)?"),
      re.compile(r"\b\d{1,4}\(\d+\)"),
      re.compile(r"\b\d{1,4}\s*[:,]\s*\d{2,6}(?:\s*[–—-]\s*\d{2,6})?\s*\(\d{4}\)")]),
]


def chisla_cifroy(text: str):
    """Числа цифрой: дроби «X из Y», диапазоны «25–26», одиночные числа с множителем словом
    («380 тысяч») и процентом. Порядок важен: дробь и диапазон забирают свои цифры раньше,
    иначе «358 из 418» рассыпается в два конфликтующих значения."""
    taken, out = [0] * (len(text) + 1), []

    def free(a, b):
        return not any(taken[a:b])

    def mark(a, b):
        for k in range(a, b):
            taken[k] = 1

    for m in RE_DROB.finditer(text):
        if free(*m.span()):
            a = float(m.group(1).replace(" ", "").replace(",", "."))
            b = float(m.group(2).replace(" ", "").replace(",", "."))
            out.append((f"{m.group(1).strip()} из {m.group(2).strip()}", (a, b), m.span(), "дробь"))
            mark(*m.span())
    for m in RE_DIAP.finditer(text):
        if free(*m.span()):
            a = float(m.group(1).replace(",", "."))
            b = float(m.group(2).replace(",", "."))
            out.append((m.group(0).strip(), (a, b), m.span(), "диапазон"))
            mark(*m.span())
    for m in RE_CHISLO.finditer(text):
        if not free(*m.span()):
            continue
        celoe = m.group(1).replace(" ", "")
        frac = (m.group(2) or "").replace(",", ".")
        val = float(celoe + frac)
        hvost, end = m.group(3) or "", m.end()
        # множитель словом сразу за числом
        tail = text[m.end():m.end() + 14]
        mm = re.match(r"\s*([А-Яа-яё]+|млн|млрд|тыс)\b", tail)
        if mm and mm.group(1).lower() in MNOZHITELI:
            val *= MNOZHITELI[mm.group(1).lower()]
            end = m.end() + mm.end()
        # Хвостовой пробел из `\s*` в шаблоне в границы числа НЕ входит: с ним span вылезал
        # за границу ссылки на источник, и маска «год внутри ссылки» не срабатывала —
        # год приезжал значением. Поймано самотестом, случаи 5 и 6.
        while end > m.start() and text[end - 1].isspace():
            end -= 1
        out.append((text[m.start():end].strip(), val, (m.start(), end),
                    "процент" if "%" in hvost else "число"))
        mark(m.start(), end)
    return out


def ne_izmerenie(text: str, span, src_spans=()):
    """Почему число — не измерение. Категория печатается, подавление не молчит.

    `src_spans` — места ссылок на источник в этой же единице. Год внутри ссылки («Ковач и
    др., 2002») измерением не является, и это ловится первым: без этой маски год приезжал
    в группу своей же работы отдельным значением и давал ложное расхождение по любой
    величине, стоявшей рядом. Поймано собственным самотестом, случаи 5 и 6."""
    for a, b in src_spans:
        if a <= span[0] and span[1] <= b:
            return "год или идентификатор внутри ссылки на источник"
    for name, pats in NM_MASKS:
        for p in pats:
            for m in p.finditer(text):
                if m.start() <= span[0] and span[1] <= m.end():
                    return name
    pre = text[max(0, span[0] - 28):span[0]]
    wpre = slova(pre)
    if wpre and wpre[-1][0].lower() in UKAZATELI and span[0] - wpre[-1][2] <= 2:
        return "номер раздела/кадра/заявки"
    post = text[span[1]:span[1] + 18]
    mp = re.match(r"\s*([А-Яа-яё]+)", post)
    if mp and (stem(mp.group(1)) in MESYATSY or mp.group(1).lower().startswith("год")):
        return "дата"
    return None


# ---------------------------------------------------------------- сборка записей

class Zapis:
    __slots__ = ("unit", "val_txt", "val_num", "kind", "vel", "vel_slovo", "src", "src_txt",
                 "privyazka", "span", "osnovnaya")

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)


def velichina_ryadom(unit: Unit, span, slovar):
    """Величина — слово РЯДОМ с числом, приведённое к стему. Берётся ближайшее слово, чей стем
    есть в собранном словаре. Нет такого — величина НЕ ОПОЗНАНА, и ближайшее знаменательное
    слово печатается рядом: незнакомое не выбрасывается."""
    ws = slova(unit.text)
    idx = None
    for n, (w, a, b) in enumerate(ws):
        if b <= span[0]:
            idx = n
    center = (idx + 1) if idx is not None else 0
    nayden, fallback = [], None
    for n, (w, a, b) in enumerate(ws):
        d = abs(n - center)
        if d > WINDOW_WORDS:
            continue
        st = stem(w)
        if st in slovar:
            nayden.append((d, n, st))
        if fallback is None and st not in SLUZH_STEM and len(st) >= 3 and st not in CIFRY:
            fallback = w
    # ВСЕ величины окна, а не только ближайшая. Причина — тот же закон сужения: «0,78 по
    # площади под кривой» имеет «шума» и «площади» на РАВНОМ расстоянии, и выбор ближайшей
    # отдавал число слову «шум», а настоящая величина исчезала. Поэтому число попадает в
    # группу КАЖДОЙ величины своего окна (не более трёх ближайших), и лишняя группа видна
    # человеку, а потерянная — нет.
    nayden.sort()
    if nayden:
        return [st for _, _, st in nayden[:3]], None
    return [], fallback


def privyazka_istochnikov(units, sistemy, familii=None):
    """Для каждой единицы — источники, к которым она привязана, и СПОСОБ привязки.
    Способ печатается рядом с каждым предложением: читатель должен видеть, насколько
    привязке верить."""
    res = {}
    cur_head_src, cur_head_key = [], None
    for u in units:
        own = find_sources(u.text, sistemy, familii)
        if u.kind == "heading":
            cur_head_src = [(k, t) for _, k, t, _ in own]
            cur_head_key = u.head
            res[id(u)] = [(k, t, "явный признак в заголовке", sp) for _, k, t, sp in own]
            continue
        got = [(k, t, "явный признак в " + ("клетке" if u.kind == "cell" else "предложении"), sp)
               for _, k, t, sp in own]
        if not got and u.row:
            got = [(k, t, "признак в той же строке таблицы", None)
                   for _, k, t, _ in find_sources(u.row, sistemy, familii)]
        if not got and cur_head_src and u.head == cur_head_key:
            got = [(k, t, "признак в заголовке подраздела", None) for k, t in cur_head_src]
        res[id(u)] = got
    return res


def sobrat(units, sistemy, familii=None):
    # пропуск 1 — числа, чтобы собрать словарь величин по их окрестностям
    nums = {}
    for u in units:
        src_spans = [sp for _, _, _, sp in find_sources(u.text, sistemy, familii)]
        found = []
        for vt, vn, sp, kind in chisla_cifroy(u.text):
            nm = ne_izmerenie(u.text, sp, src_spans)
            found.append((vt, vn, sp, kind, nm))
        for vn, a, b, vt in chisla_propisyu(u.text):
            if any(sp[0] <= a and b <= sp[1] for _, _, sp, _, _ in found):
                continue
            nm = ne_izmerenie(u.text, (a, b), src_spans)
            found.append((vt, vn, (a, b), "пропись", nm))
        nums[id(u)] = found

    # пропуск 2 — словарь величин ИЗ ТЕКСТА: стемы, стоявшие рядом с измерением
    freq, po_edinitsam = Counter(), defaultdict(set)
    for u in units:
        ws = slova(u.text)
        for vt, vn, sp, kind, nm in nums[id(u)]:
            if nm:
                continue
            idx = max([n for n, (w, a, b) in enumerate(ws) if b <= sp[0]] or [-1])
            for n, (w, a, b) in enumerate(ws):
                if abs(n - (idx + 1)) > WINDOW_WORDS:
                    continue
                st = stem(w)
                if st in SLUZH_STEM or st in CIFRY or st in MNOZHITELI or st in MESYATSY:
                    continue
                if len(st) < 3:
                    continue
                if re.fullmatch(r"[a-z0-9.-]+", st) and st not in LAT_VELICHINY:
                    continue
                freq[st] += 1
                po_edinitsam[st].add((u.path, u.line, u.text[:40]))
    slovar = {st for st, es in po_edinitsam.items() if len(es) >= MIN_EDINITS_VELICHINA}

    # пропуск 3 — привязка и сборка
    privyazki = privyazka_istochnikov(units, sistemy, familii)
    zapisi, snyato = [], Counter()
    for u in units:
        srcs = privyazki.get(id(u), [])
        for vt, vn, sp, kind, nm in nums[id(u)]:
            if nm:
                snyato[nm] += 1
                continue
            vely, slovo = velichina_ryadom(u, sp, slovar)
            for nn, vel in enumerate(vely or [None]):
                if not srcs:
                    zapisi.append(Zapis(unit=u, val_txt=vt, val_num=vn, kind=kind, vel=vel,
                                        vel_slovo=slovo, src=None, src_txt=None,
                                        privyazka="не привязано", span=sp, osnovnaya=nn == 0))
                    continue
                for key, surf, how, ssp in srcs:
                    zapisi.append(Zapis(unit=u, val_txt=vt, val_num=vn, kind=kind, vel=vel,
                                        vel_slovo=slovo, src=key, src_txt=surf,
                                        privyazka=how, span=sp, osnovnaya=nn == 0))
    return zapisi, slovar, freq, snyato, privyazki


# ---------------------------------------------------------------- анализ

SNIMAYUSHCHIE = re.compile(
    r"СНЯТО|снято|снимается|снять|~~|отменен|отменён|числа нет|нет ни в одной|не существует|"
    r"0 вхождений|ноль вхождений|не подтвержден|не подтверждён|неверн|ошибочн|прежн(?:яя|ее) запись",
    re.I)


def val_key(vn):
    if isinstance(vn, tuple):
        return f"{vn[0]:g}/{vn[1]:g}"
    return f"{vn:g}"


def blizko_okruglenie(a, b):
    if isinstance(a, tuple) or isinstance(b, tuple):
        return False
    lo, hi = sorted((abs(a), abs(b)))
    return hi > 0 and (hi - lo) / hi <= OKRUGLENIE_OTN and lo != hi


def raznye_shkaly(a, b):
    if isinstance(a, tuple) or isinstance(b, tuple):
        return False
    lo, hi = sorted((abs(a), abs(b)))
    return lo > 0 and abs(hi - lo * 100) / max(hi, 1e-9) <= 0.02


def analiz(zapisi_glava, zapisi_zamok):
    gruppy = defaultdict(list)
    for z in zapisi_glava + zapisi_zamok:
        if z.src is None:
            continue
        gruppy[(z.src, z.vel or "НЕ ОПОЗНАНА")].append(z)

    # Расхождение РАЗНЫХ МЕСТ и перечень ВНУТРИ ОДНОЙ СТРОКИ — разные вещи, и их нельзя
    # печатать одним списком. Класс, под который программа заведена, — «две записи в двух
    # местах». Пара «было → стало» («доля падает 61,3% → 11,6%»), диапазон и перечень трёх
    # метрик живут в одной строке и расхождением НЕ являются. Замерено: без этого деления
    # 905 групп Р1, из них настоящих единицы — отчёт становится нечитаемым, то есть сторож
    # глохнет не нулём, а шумом.
    r1, r1_odna, r1_neopozn = [], [], []
    for (src, vel), zs in sorted(gruppy.items()):
        vals = {val_key(z.val_num) for z in zs}
        if len(vals) <= 1:
            continue
        mest = {(z.unit.path, z.unit.line) for z in zs}
        silnye = {val_key(z.val_num) for z in zs if z.privyazka.startswith("явный признак")}
        if vel == "НЕ ОПОЗНАНА":
            r1_neopozn.append(((src, vel), zs, sorted(vals)))
        elif len(mest) > 1 and len(silnye) > 1:
            # Сильная привязка — признак источника стоит в САМОЙ клетке/предложении/заголовке.
            # Слабая («признак в той же строке таблицы») тянет в группу все числа строки
            # свежести, и расхождение печаталось там, где его нет. Поэтому расхождением
            # считается только то, у которого ДВА значения стоят на сильной привязке; группы
            # со слабой привязкой целиком видны в полной таблице всех групп ниже.
            r1.append(((src, vel), zs, sorted(vals)))
        else:
            r1_odna.append(((src, vel), zs, sorted(vals)))

    # Р2 строится ТОЛЬКО по основной (ближайшей) величине. Число, у которого в окне стояли
    # два словарных слова, получает обе группы ради Р1 — но вторая величина не «метка,
    # которую мы написали», а кандидат, и считать её вторым смыслом одного значения значит
    # печатать Р2 на каждом числе, стоящем между двумя словами. Поймано самотестом, случай 6.
    po_src_val = defaultdict(lambda: defaultdict(set))
    po_src_val_z = defaultdict(lambda: defaultdict(list))
    for z in zapisi_glava + zapisi_zamok:
        if z.src is None or not z.osnovnaya:
            continue
        po_src_val[z.src][val_key(z.val_num)].add(z.vel or "НЕ ОПОЗНАНА")
        po_src_val_z[z.src][val_key(z.val_num)].append(z)
    r2, r2_odna = [], []
    for src in sorted(po_src_val):
        for vk, vels in sorted(po_src_val[src].items()):
            real = {v for v in vels if v != "НЕ ОПОЗНАНА"}
            if len(real) <= 1:
                continue
            zs = po_src_val_z[src][vk]
            mest = {(z.unit.path, z.unit.line) for z in zs}
            silno = {z.vel for z in zs if z.privyazka.startswith("явный признак") and z.vel}
            (r2 if len(mest) > 1 and len(silno) > 1
             else r2_odna).append((src, vk, sorted(vels), zs))
    return gruppy, r1, r1_odna, r1_neopozn, r2, r2_odna


OKNO_SNYATIYA = 5  # строк в обе стороны


def sostoyanie_v_zamke(z, zamok_lines, snim_idx=frozenset()):
    """Есть ли значение главы в замке, и не только ли в снимающей записи. Три состояния,
    и ни одно из них не вердикт о правде числа."""
    # ТОЛЬКО точные формы записи. Округлённые («0,89» → «0,9») из набора УБРАНЫ: с ними
    # 0,89 находилось в замке в любой строке, где стояло «0,9», и печаталось
    # «подтверждено» — ложное подтверждение, то есть ровно та ошибка, против которой
    # программа заведена, совершённая самой программой. Замерено на прогоне: 0,89 и 0,78
    # оба читались как подтверждённые.
    formy = {z.val_txt.strip()}
    if not isinstance(z.val_num, tuple):
        v = z.val_num
        formy |= {f"{v:g}", f"{v:g}".replace(".", ",")}
        if v == int(v):
            n = int(v)
            formy |= {str(n), f"{n:,}".replace(",", " ")}
            if n % 1000 == 0 and n >= 1000:
                formy |= {f"{n // 1000} тысяч", f"{n // 1000} тыс"}
            if n % 10**6 == 0 and n >= 10**6:
                formy |= {f"{n // 10**6} млн", f"{n // 10**6} миллион"}
    else:
        formy |= {f"{z.val_num[0]:g}/{z.val_num[1]:g}",
                  f"{z.val_num[0]:g} из {z.val_num[1]:g}"}
    formy = {f for f in formy if len(f) >= 2}
    podtv, snim = [], []
    for path, ln, line in zamok_lines:
        hit = any(re.search(r"(?<![\d.,])" + re.escape(f) + r"(?![\d])", line) for f in formy)
        if not hit:
            continue
        # Снимающая запись занимает АБЗАЦ, а не строку. Замерено: «AUC 0,89 СНЯТО» стоит на
        # svezhest-B.md:253, а второе вхождение «0.89» — на 257, в объяснении того же снятия
        # («единственное вхождение — звёздный параметр, не показатель качества»), и строка 257
        # маркеров снятия не содержит. По строке программа печатала «подтверждено» — то есть
        # сама совершала ту ошибку, против которой заведена. Поэтому окно ±5 строк.
        # Ошибка окна консервативна: подтверждение рядом со снятием уедет на суждение
        # человека, а не наоборот.
        v_okne = any((path, ln + d) in snim_idx
                     for d in range(-OKNO_SNYATIYA, OKNO_SNYATIYA + 1))
        (snim if (SNIMAYUSHCHIE.search(line) or v_okne) else podtv).append((path, ln))
    if podtv:
        return "подтверждено", podtv, snim
    if snim:
        return "только в снимающей записи", podtv, snim
    return "нет в замке", podtv, snim


# ------------------------------------------- Р6: разряды, не являющиеся числом

FACETY = ("класс модели", "имя метода/системы", "год работы", "авторы")


def razryady_unit(u: Unit, sistemy, familii):
    """Разряды одной единицы текста: класс модели · имя · год · авторы. Каждое значение несёт
    КАНОН и ДОСЛОВНУЮ форму, как она названа в этом месте: расхождение «реестр говорит
    свёрточная сеть, глава говорит случайный лес» читается только по дословным формам."""
    text, out, covered = u.text, defaultdict(list), []
    for canon, pats in KLASSY_MODELEY.items():
        for pat in pats:
            for m in re.finditer(pat, text, re.I | re.U):
                out["класс модели"].append((canon, m.group(0).strip(), m.span()))
                covered.append(m.span())
    for m in RE_POKHOZH_NA_KLASS.finditer(text):
        if any(not (m.end() <= a or b <= m.start()) for a, b in covered):
            continue
        out["класс модели"].append(("НЕ ОПОЗНАН", m.group(0).strip(), m.span()))
    for m in RE_LAT_TOKEN.finditer(text):
        if m.group(1) in sistemy:
            out["имя метода/системы"].append((m.group(1), m.group(1), m.span()))
    for m in RE_RU_AUTH.finditer(text):
        out["год работы"].append((m.group(2), m.group(0), m.span()))
        out["авторы"].append((norm_familia(m.group(1)), m.group(1), m.span()))
    for m in RE_RU_SOAVT.finditer(text):
        out["авторы"].append((norm_familia(m.group(1)), m.group(1), m.span()))
    for m in RE_LAT_AUTH.finditer(text):
        if m.group(2):
            out["год работы"].append((m.group(2), m.group(0), m.span()))
        out["авторы"].append((m.group(1).lower(), m.group(1), m.span()))
    return out


def sobrat_razryady(units, privyazki, sistemy, familii):
    """(источник, разряд) → [(канон, дословно, единица, как привязано)]. Правила привязки те
    же, что у чисел, плюс одна графа: совпадает ли место разряда с местом ссылки на источник
    («на том же упоминании») или просто стоит рядом в той же единице. Вторая привязка слабее,
    и это печатается, а не скрывается: в единице с двумя ссылками год одной работы
    приписывается и второй."""
    gr = defaultdict(list)
    for u in units:
        srcs = privyazki.get(id(u), [])
        if not srcs:
            continue
        rz = razryady_unit(u, sistemy, familii)
        for key, surf, how, ssp in srcs:
            for facet, vals in rz.items():
                for canon, dosl, sp in vals:
                    tochno = bool(ssp and not (sp[1] <= ssp[0] or ssp[1] <= sp[0]))
                    gr[(key, facet)].append((canon, dosl, u,
                                             "на том же упоминании" if tochno
                                             else "в той же единице"))
    return gr


def analiz_razryadov(gr):
    """Деление то же, что у значений: расхождение РАЗНЫХ МЕСТ отдельно от двух форм внутри
    одной строки. «Случайный лес, а не свёрточная сеть» — одна фраза, и оба класса в ней
    названы законно; «реестр говорит CNN, глава говорит случайный лес» — два места."""
    naru, naru_odna, sud = [], [], []
    for (key, facet), vals in sorted(gr.items()):
        kanony = {c for c, _, _, _ in vals}
        realnye = {c for c in kanony if c != "НЕ ОПОЗНАН"}
        mest = {(u.path, u.line) for _, _, u, _ in vals}
        if len(realnye) > 1:
            (naru if len(mest) > 1 else naru_odna).append(((key, facet), vals, sorted(realnye)))
        elif len(kanony) > 1:
            sud.append(((key, facet), vals, sorted(kanony)))
    return naru, naru_odna, sud


# ------------------------------------------- Р7: двусмысленная «точность»

RE_TOCHNOST = re.compile(
    r"[Тт]очност[ьияею]|ТОЧНОСТ[ЬИ]|[Пп]равильност[ьияею]|[Дд]ол[яию]\s+верных|"
    r"\b[Pp]recision\b|\b[Aa]ccuracy\b|\bPPV\b", re.U)

PRAVILA_TOCHNOSTI = [
    ("сбалансированная точность",
     re.compile(r"сбалансированн\w*\s+точност|balanced\s+accuracy", re.I)),
    ("accuracy (общая доля верных)",
     re.compile(r"обща\w*\s+точност|общей\s+точност|дол\w*\s+верных|overall\s+accuracy|"
                r"\b[Aa]ccuracy\b", re.I)),
    ("precision (точность в паре с полнотой)",
     re.compile(r"\b[Pp]recision\b|\bPPV\b|положительн\w*\s+предсказательн", re.I)),
    ("precision (есть полнота/recall в той же единице — пара точность/полнота)",
     re.compile(r"полнот\w*|\b[Rr]ecall\b", re.I)),
]


def razbor_tochnosti(units):
    """Каждое употребление двусмысленного «точность» с адресом и выводимой величиной.
    Повод: в таблице 4 работы 2512.00967 значение 0.839 стоит ДВАЖДЫ — как Precision и как
    Accuracy. Русское «точность» покрывает оба, то есть метка двусмысленна, а значение
    оказалось верным В ЛЮБОМ ЧТЕНИИ — по совпадению, а не потому что кто-то проверил.
    Единственный способ, которым двусмысленность метки перестаёт быть невидимой, — выписать
    все её употребления подряд."""
    out, vid = [], set()
    for u in units:
        for m in RE_TOCHNOST.finditer(u.text):
            sig = (u.addr, u.text, m.span())
            if sig in vid:
                continue
            vid.add(sig)
            srabotali = [name for name, pat in PRAVILA_TOCHNOSTI if pat.search(u.text)]
            if not srabotali:
                vel = "величина не определима из контекста"
            elif len(srabotali) == 1:
                vel = srabotali[0]
            else:
                vel = ("величина не определима из контекста — правила расходятся: "
                       + " / ".join(srabotali))
            out.append((u, m.group(0), m.span(), vel, srabotali))
    return out


# ---------------------------------------------------------------- печать

NE_LOVLYU = """\
## Чего эта программа принципиально НЕ ловит

Честная строка «этого я не вижу» дороже уверенного нуля. Ни один пункт ниже не закрыт и не
обойдён — это список мест, где отсутствие находки НЕ является свидетельством отсутствия ошибки.

1. **Привязку по смыслу без явного признака.** «Предшествующие обученные конвейеры мерили себя
   в своих единицах: ранжирование с точностью 98,8% в одной из них» — работа названа только
   местоимением. Такое число уедет в раздел Р5 «не привязано», а не в группу своей работы.
2. **Величину, названную иначе, чем в её собранном словаре.** «Площадь под характеристической
   кривой», «по той же площади» и `AUC` — один предмет; программа сводит их только если
   совпал стем. Мостика «AUC = площадь под кривой» в этих файлах нет, и выдумывать его
   программа не стала: два имени одной величины дадут ДВЕ группы, и класс Р1 между ними не
   сработает. Читать Р2 и полную группу источника.
3. **Число внутри англоязычной цитаты, относящееся к другому предмету.** Дословная выписка из
   статьи попадает в ту же единицу текста, что и русская формулировка, и её числа привязываются
   к тому же источнику — хотя говорить могут о другом.
4. **Законное совпадение.** Одинаковое значение одной величины у одного источника — норма, а не
   находка; две разные работы с одинаковым числом — тоже. Программа такие пары не выводит
   вовсе, и это значит, что среди НЕ выведенного может лежать настоящая ошибка подмены работы.
5. **Сращивание ключей.** Латинская и кириллическая запись одной фамилии («Shallue» и «Шеллу»),
   фамилия и DOI той же работы, имя системы и её статья — РАЗНЫЕ ключи. Транслитерация не
   делается: она бы создала ложные склейки. Следствие: часть расхождений разъехалась по двум
   группам и классом Р1 не поймана.
6. **Правду числа.** Программа не читала ни одного источника. «Подтверждено» здесь значит
   «такая запись в замке есть», а не «число верно».
7. **Падежный стем вместо морфологии.** Склейка падежей сделана отрезанием окончаний. Она
   может слить две разные величины с общим началом и развести две формы одной.
8. **Величину, стоящую дальше шести слов от числа,** и величину, названную в соседнем
   предложении.
9. **Отрицание.** «Лучший результат дал случайный лес, **а не свёрточная сеть**» — программа
   видит в этой фразе ОБА класса и выведет их расхождением. Отрицание она не читает. Поэтому
   строка Р6 — не обвинение, а предъявление: судит человек.
10. **Слабую привязку разряда.** В единице, где названы две работы, год и авторы одной
    приписываются и второй. Графа «как привязано» это показывает («в той же единице» против
    «на том же упоминании»), но не исправляет.
11. **Класс модели, не объявленный в словаре классов.** Такой печатается «НЕ ОПОЗНАН» и идёт
    человеку на суждение. Синонимия класса частотой не выводится: объявлять её — моя работа,
    и необъявленный синоним выглядит как другой класс.
12. **Какую из двух величин носит слово «точность».** Правила Р7 выводят её из соседних
    слов. Там, где рядом нет ни `Precision`, ни `Accuracy`, ни полноты, программа печатает
    «не определима из контекста» — и это её окончательный ответ, а не приглашение угадать.
"""


def pechat(f, glava_units, zamok_units, zg, zz, gruppy, r1, r1o, r1n, r2, r2o, slovar, freq,
           snyato, sistemy, venues, authors, instruments, familii, zamok_lines,
           grazr, r6, r6o, r6s, toch, kratko):
    p = lambda s="": print(s, file=f)
    srcs_all = sorted({z.src for z in zg + zz if z.src})
    srcs_glava_num = sorted({z.src for z in zg if z.src})
    # Одно число — одна строка Р5, даже если в его окне стояло три словарных слова:
    # без этого «не привязано» показывало 3 163 вместо 1 506, то есть счёт врал вдвое.
    nepriv, vid5 = [], set()
    for z in zg:
        if z.src is not None:
            continue
        sig = (z.unit.addr, z.val_txt, z.span)
        if sig in vid5:
            continue
        vid5.add(sig)
        nepriv.append(z)

    # Р3/Р4
    snim_idx = {(path, ln) for path, ln, l in zamok_lines if SNIMAYUSHCHIE.search(l)}
    r3, r4, vid3 = [], [], set()
    for z in zg:
        if z.src is None:
            continue
        # Один и тот же адрес с одним значением печатается ОДИН раз: число привязано к
        # нескольким источникам и нескольким величинам, и без этого Р3 печатал одну строку
        # по семь раз — отчёт выглядел находками, которых нет.
        sig = (z.unit.addr, z.val_txt, z.span)
        if sig in vid3:
            continue
        vid3.add(sig)
        st, podtv, snim = sostoyanie_v_zamke(z, zamok_lines, snim_idx)
        if st != "подтверждено":
            r3.append((z, st, snim))
    zamok_keys = {z.src for z in zz if z.src}
    zamok_text = "\n".join(l for _, _, l in zamok_lines)
    for s in srcs_glava_num:
        if s in zamok_keys:
            continue
        bare = s.split(":", 1)[-1]
        if len(bare) >= 4 and bare.lower() in zamok_text.lower():
            continue
        r4.append(s)

    p("# Сверка «одна работа — все её числа»")
    p()
    p("> Программа ГРУППИРУЕТ, человек СУДИТ. Ниже нет ни одного вердикта о том, какое из двух")
    p("> чисел верно: предъявлены обе записи с адресами и названо, чего не хватает, чтобы решить.")
    p()
    p("## Счёт")
    p()
    p("| что | сколько |")
    p("|---|---|")
    p(f"| файлов главы прочитано | {len({u.path for u in glava_units})} |")
    p(f"| файлов замка и свежести прочитано | {len({u.path for u in zamok_units})} |")
    p(f"| источников опознано (всего, глава + замок) | {len(srcs_all)} |")
    p(f"| из них с числами в главе | {len(srcs_glava_num)} |")
    p(f"| групп (источник, величина) всего | {len(gruppy)} |")
    p(f"| **Р1: расхождений В РАЗНЫХ МЕСТАХ** (>1 значение одной величины) | **{len(r1)}** |")
    p(f"| Р1-одна-строка: несколько значений одной величины внутри одной строки | {len(r1o)} |")
    p(f"| Р1-доп: то же при НЕ ОПОЗНАННОЙ величине (решить нельзя) | {len(r1n)} |")
    p(f"| **Р2: значений под двумя величинами** одного источника, в разных местах | **{len(r2)}** |")
    p(f"| Р2-одна-строка: то же внутри одной строки | {len(r2o)} |")
    p(f"| **Р3: значений главы без подтверждающей записи в замке** | **{len(r3)}** |")
    p(f"| **Р4: источников главы, не упомянутых в замке вовсе** | **{len(r4)}** |")
    p(f"| Р5: чисел главы без привязки к источнику | {len(nepriv)} |")
    p(f"| групп по разрядам (имя · класс · год · авторы) всего | {len(grazr)} |")
    p(f"| **Р6: расхождений по разрядам в РАЗНЫХ МЕСТАХ** (имя/класс/год/авторы) | **{len(r6)}** |")
    p(f"| Р6-одна-строка: два канона в одной строке (часто отрицание) | {len(r6o)} |")
    p(f"| Р6-доп: разрядов, требующих суждения человека | {len(r6s)} |")
    p(f"| **Р7: употреблений «точности» всего** | **{len(toch)}** |")
    p(f"| **Р7: из них с неопределимой из контекста величиной** | **{len([x for x in toch if x[3].startswith('величина не определима')])}** |")
    p(f"| фамилий собрано из файлов | {len(familii)} |")
    p(f"| чисел снято как не измерение (по категориям ниже) | {sum(snyato.values())} |")
    p(f"| строк оглавления и маркеров кадра пропущено (навигация) "
      f"| {getattr(read_units, 'propushcheno', 0)} |")
    p(f"| строк YAML-фронтматтера пропущено (метаданные, не утверждения) "
      f"| {getattr(read_units, 'fm_strok', 0)} |")
    p(f"| величин в собранном словаре | {len(slovar)} |")
    p(f"| имён систем собрано из файлов | {len(sistemy)} |")
    p()
    p("Снято как не измерение — по категориям (подавление не молчит):")
    p()
    for k, v in snyato.most_common():
        p(f"- {k}: {v}")
    p()

    def cite(z, maxlen=320):
        t = z.unit.text.strip()
        if len(t) > maxlen:
            a = max(0, z.span[0] - maxlen // 2)
            t = ("…" if a else "") + t[a:a + maxlen] + "…"
        t = t.replace("|", "\\|")
        mark = " **[в зачёркнутом фрагменте]**" if z.unit.strike else ""
        return (f"  - `{z.unit.addr}` · значение **{z.val_txt}** · величина "
                f"{z.vel or 'НЕ ОПОЗНАНА (рядом «' + str(z.vel_slovo) + '»)'} · "
                f"привязка: {z.privyazka}{mark}\n    > {t}")

    p("## Р1. Одна работа — два разных числа ОДНОЙ величины, В РАЗНЫХ МЕСТАХ")
    p()
    p("Это тот класс, под который программа заведена. Перечень внутри одной строки (пара")
    p("«было → стало», диапазон, три метрики подряд) расхождением НЕ является и вынесен ниже")
    p("отдельным компактным списком: без этого деления отчёт давал 905 групп и глох шумом.")
    p()
    if not r1:
        p("Пусто. Это значит «такой формы я не нашла», а не «такого в главе нет»: читать")
        p("раздел «чего не ловлю», пункты 2 и 5 — они описывают, как расхождение этого класса")
        p("разъезжается по двум группам и мимо Р1.")
    # Свод одинаковых групп. Девять «источников» (Total, Partial, Attribute, Corruption,
    # Identifier, Hijacking, Placeholder, Semantic, Fabrication) — это ИМЕНА ТИПОВ ОТКАЗА
    # из одной строки таблицы, опознанные шаблоном имени системы. Они дают девять
    # ОДИНАКОВЫХ групп: те же значения, те же адреса. Печатать их девять раз — значит
    # топить отчёт в шуме; выбросить — значит соврать, что их нет. Поэтому один блок,
    # все источники перечислены в его заголовке.
    svod = {}
    for (src_, vel), zs, vals in r1:
        k = (tuple(vals), tuple(sorted({z.unit.addr for z in zs})))
        svod.setdefault(k, []).append(((src_, vel), zs, vals))
    p(f"Групп Р1: {len(r1)}; различных по составу значений и адресов: {len(svod)}.")
    p()
    for k, chleny in sorted(svod.items(), key=lambda kv: (len(kv[0][0]), kv[0])):
        (src_, vel), zs, vals = chleny[0]
        imena = ", ".join(f"`{s}` ({v})" for (s, v), _, _ in chleny)
        p(f"### значения: {', '.join(vals)}")
        p()
        p(f"**Источник · величина:** {imena}")
        if len(chleny) > 1:
            p()
            p(f"  (одна и та же группа у {len(chleny)} ключей — те же значения, те же адреса;")
            p("  ключи опознаны шаблоном имени и могут указывать на один предмет)")
        p()
        for z in sorted(zs, key=lambda z: (z.unit.path, z.unit.line)):
            p(cite(z))
        nums = sorted({z.val_num for z in zs if not isinstance(z.val_num, tuple)})
        notes = []
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if blizko_okruglenie(nums[i], nums[j]):
                    notes.append(f"{nums[i]:g} и {nums[j]:g} — похоже на одно число в округлённой "
                                 f"и точной записи")
                if raznye_shkaly(nums[i], nums[j]):
                    notes.append(f"{nums[i]:g} и {nums[j]:g} — похоже на одно значение в разных "
                                 f"шкалах (доля и процент)")
        for n in notes:
            p(f"  - заметка: {n}")
        p()
        p("  **Чего не хватает, чтобы решить:** прямого чтения источника на то, какая из записей")
        p("  принадлежит этой работе, и в какой величине; и разметки, одна ли это величина.")
        p()

    p("## Р1-одна-строка. Несколько значений одной величины ВНУТРИ одной строки")
    p()
    p("Не находка: так пишут пару «было → стало», диапазон и перечень метрик. Список нужен,")
    p("чтобы видно было, что программа их не спрятала, а опознала и отложила.")
    p()
    p("| источник | величина | значения | адрес |")
    p("|---|---|---|---|")
    for (src_, vel), zs, vals in (r1o if not kratko else r1o[:80]):
        adr = sorted({z.unit.addr for z in zs})
        p(f"| `{src_}` | {vel} | {', '.join(vals[:8])}{' …' if len(vals) > 8 else ''} "
          f"| {', '.join(adr[:3])} |")
    if kratko and len(r1o) > 80:
        p(f"| … | ещё {len(r1o) - 80} | | |")
    p()
    p("## Р1-доп. То же, но величина НЕ ОПОЗНАНА — решить по разметке нельзя")
    p()
    if not r1n:
        p("Пусто.")
    for (src, vel), zs, vals in (r1n if not kratko else r1n[:12]):
        p(f"### {src} · величина НЕ ОПОЗНАНА · значения: {', '.join(vals)}")
        p()
        for z in sorted(zs, key=lambda z: (z.unit.path, z.unit.line))[:8]:
            p(cite(z, 220))
        p()
    if kratko and len(r1n) > 12:
        p(f"… и ещё {len(r1n) - 12} групп — полный список в прогоне без `--kratko`.")
        p()

    p("## Р2. Одно значение под ДВУМЯ разными величинами у одного источника")
    p()
    p("Зеркало Р1: по значению этот класс невидим — число «есть в источнике», перепутана")
    p("величина. Готовое ложное утверждение, которое числовым проходом не ловится.")
    p()
    if not r2:
        p("Пусто.")
    for src, vk, vels, zs in r2:
        p(f"### {src} · значение `{vk}` · величины: {', '.join(vels)}")
        p()
        for z in sorted(zs, key=lambda z: (z.unit.path, z.unit.line)):
            p(cite(z))
        p()
        p("  **Чего не хватает, чтобы решить:** какая величина в источнике носит это значение;")
        p("  русское «точность» покрывает и precision, и accuracy — метку надо развести.")
        p()

    p("## Р2-одна-строка. Одно значение под двумя величинами ВНУТРИ одной строки")
    p()
    p("| источник | значение | величины | адрес |")
    p("|---|---|---|---|")
    for src_, vk, vels, zs in (r2o if not kratko else r2o[:60]):
        adr = sorted({z.unit.addr for z in zs})
        p(f"| `{src_}` | {vk} | {', '.join(vels)} | {', '.join(adr[:3])} |")
    if kratko and len(r2o) > 60:
        p(f"| … | ещё {len(r2o) - 60} | | |")
    p()
    p("## Р3. Значения главы без подтверждающей записи в замке и свежести")
    p()
    p("«Нет в замке» — не вердикт об отсутствии источника. Это значит: такой формы записи я в")
    p("замке не нашла. Ноль объяснению не достраивается.")
    p()
    tolko_snim = [x for x in r3 if x[1] == "только в снимающей записи"]
    net = [x for x in r3 if x[1] == "нет в замке"]
    p(f"**Найдено только в СНИМАЮЩЕЙ записи — {len(tolko_snim)}.** Самый дорогой подвид: число")
    p("стоит в главе, а в замке о нём написано «снято» / «числа нет» / зачёркнуто.")
    p()
    for z, st, snim in tolko_snim:
        p(cite(z))
        p(f"    снимающие записи: {', '.join(os.path.basename(p_) + ':' + str(l) for p_, l in snim[:6])}")
    p()
    p(f"**Нет в замке вовсе — {len(net)}.**")
    p()
    for z, st, snim in (net if not kratko else net[:40]):
        p(cite(z, 200))
    if kratko and len(net) > 40:
        p(f"… и ещё {len(net) - 40} — полный список в прогоне без `--kratko`.")
    p()

    p("## Р4. Источники главы, не упомянутые в замке вовсе")
    p()
    if not r4:
        p("Пусто.")
    for s in r4:
        addrs = sorted({z.unit.addr for z in zg if z.src == s})[:6]
        p(f"- `{s}` — в главе: {', '.join(addrs)}")
    p()

    # ---------------- Р6
    p("## Р6. Разряды, НЕ являющиеся числом: класс модели · имя · год · авторы")
    p()
    p("Ось сужения здесь другая — **разряд проверяемого**. Реестр называл заявку #6 «TESS CNN»,")
    p("глава говорит «случайный лес … а не свёрточная сеть», и таблица 4 работы подтверждает")
    p("главу: **реестр противоречил ей ИМЕНЕМ, а не числом.** Числовой проход такого не ловит")
    p("никогда. Правила группировки те же, что у значений; графа «как привязано» показывает,")
    p("стоял ли разряд на том же упоминании, что ссылка, или просто рядом в той же единице.")
    p()
    p(f"**Групп по разрядам всего: {len(grazr)}. Расхождений в разных местах: {len(r6)}. "
      f"Два канона внутри одной строки: {len(r6o)}. "
      f"Требуют суждения человека (класс НЕ ОПОЗНАН рядом с опознанным): {len(r6s)}.**")
    p()
    if not r6:
        p("Расхождений по разрядам не найдено. Это значит «такой формы я не нашла».")
        p()
    for (key, facet), vals, kanony in r6:
        p(f"### {key} · разряд `{facet}` · каноны: {', '.join(kanony)}")
        p()
        vidno = sorted(vals, key=lambda v: (v[3] != "на том же упоминании",
                                            v[2].path, v[2].line))
        pokaz = set()
        for canon, dosl, u, how in vidno:
            sig = (canon, dosl, u.addr)
            if sig in pokaz:
                continue
            pokaz.add(sig)
            t = u.text.strip()
            t = (t[:300] + "…") if len(t) > 300 else t
            mark = " **[в зачёркнутом фрагменте]**" if u.strike else ""
            p(f"  - `{u.addr}` · канон **{canon}** · дословно «{dosl}» · {how}{mark}")
            p(f"    > {t}")
        p()
        p("  **Чего не хватает, чтобы решить:** какое имя/класс носит эта работа в САМОМ")
        p("  источнике, и не стоит ли одна из форм под отрицанием («а не свёрточная сеть»).")
        p()
    p("### Р6-одна-строка. Два канона в ОДНОЙ строке — чаще всего отрицание")
    p()
    p("«Лучший результат дал случайный лес, **а не свёрточная сеть**» — одна фраза, оба класса")
    p("названы законно. Отрицание программа не читает (см. «чего не ловлю», п. 9).")
    p()
    p("| источник | разряд | каноны | адрес |")
    p("|---|---|---|---|")
    for (key, facet), vals, kanony in (r6o if not kratko else r6o[:60]):
        adr = sorted({u.addr for _, _, u, _ in vals})
        p(f"| `{key}` | {facet} | {', '.join(kanony[:5])} | {', '.join(adr[:3])} |")
    if kratko and len(r6o) > 60:
        p(f"| … | ещё {len(r6o) - 60} | | |")
    p()
    p("### Р6-доп. Требует суждения человека: класс НЕ ОПОЗНАН рядом с опознанным")
    p()
    if not r6s:
        p("Пусто.")
    for (key, facet), vals, kanony in (r6s if not kratko else r6s[:15]):
        formy = sorted({(c, d) for c, d, _, _ in vals})
        p(f"- `{key}` · `{facet}` · {', '.join(f'**{c}** «{d}»' for c, d in formy[:6])}"
          f"{' …' if len(formy) > 6 else ''} — адреса: "
          f"{', '.join(sorted({u.addr for _, _, u, _ in vals})[:4])}")
    if kratko and len(r6s) > 15:
        p(f"… и ещё {len(r6s) - 15}.")
    p()
    p("### Все группы по разрядам — полный список")
    p()
    p("| источник | разряд | каноны | дословные формы | адреса |")
    p("|---|---|---|---|---|")
    for (key, facet), vals in sorted(grazr.items()):
        kan = sorted({c for c, _, _, _ in vals})
        dsl = sorted({d for _, d, _, _ in vals})
        adr = sorted({u.addr for _, _, u, _ in vals})
        flag = " ⚠" if len({c for c in kan if c != "НЕ ОПОЗНАН"}) > 1 else ""
        p(f"| `{key}` | {facet}{flag} | {', '.join(kan[:5]).replace('|', '/')}"
          f"{' …' if len(kan) > 5 else ''} | {', '.join(dsl[:5]).replace('|', '/')}"
          f"{' …' if len(dsl) > 5 else ''} | {', '.join(adr[:4])}"
          f"{' …' if len(adr) > 4 else ''} |")
    p()

    # ---------------- Р7
    neopr = [x for x in toch if x[3].startswith("величина не определима")]
    p("## Р7. Каждое употребление двусмысленного «точность»")
    p()
    p("В таблице 4 работы `2512.00967` значение **0.839 стоит ДВАЖДЫ** — как `Precision` и как")
    p("`Accuracy`. Русское «точность» покрывает оба: метка главы двусмысленна, а значение")
    p("оказалось верным **в любом чтении — по совпадению, а не потому что кто-то проверил**.")
    p()
    p(f"**Употреблений всего: {len(toch)}. Из них с неопределимой из контекста величиной: "
      f"{len(neopr)}.**")
    p()
    p("Правила вывода величины (печатаются, чтобы их можно было оспорить, а не принять):")
    p()
    for name, _ in PRAVILA_TOCHNOSTI:
        p(f"- {name}")
    p("- сработало больше одного правила → «не определима, правила расходятся»")
    p("- не сработало ни одно → «не определима из контекста»")
    p()
    p("| адрес | дословно | выводимая величина |")
    p("|---|---|---|")
    lim7 = 70 if kratko else len(toch)
    for u, dosl, sp, vel, _ in toch[:lim7]:
        p(f"| `{u.addr}` | {dosl} | {vel.replace('|', '/')} |")
    if lim7 < len(toch):
        p(f"| … | ещё {len(toch) - lim7} | полный список в прогоне без `--kratko` |")
    p()

    p("## Все группы (источник, величина) — полный список")
    p()
    p("Печатаются ВСЕ, а не только нарушения: отчёт, показывающий лишь ожидаемое, сам")
    p("становится тем шаблоном, против которого программа заведена.")
    p()
    p("| источник | величина | значения | адреса |")
    p("|---|---|---|---|")
    for (src, vel), zs in sorted(gruppy.items()):
        vals = sorted({z.val_txt.strip() for z in zs})
        addrs = sorted({z.unit.addr for z in zs})
        flag = " ⚠" if len({val_key(z.val_num) for z in zs}) > 1 else ""
        p(f"| `{src}` | {vel}{flag} | {', '.join(vals[:8]).replace('|', '/')}"
          f"{' …' if len(vals) > 8 else ''} | {', '.join(addrs[:5])}"
          f"{' …' if len(addrs) > 5 else ''} |")
    p()

    p("## Р5. Числа главы, не привязанные ни к одному источнику")
    p()
    p(f"Всего {len(nepriv)}. Их много, и это нормально: счёт разделов, бюджеты, учебные")
    p("конструкции и числа внутри формулировок источника не имеют. Список обязателен — он")
    p("показывает, по какому полю программа НЕ ходила.")
    p()
    lim = 60 if kratko else len(nepriv)
    for z in nepriv[:lim]:
        p(f"- `{z.unit.addr}` **{z.val_txt}** · величина "
          f"{z.vel or 'НЕ ОПОЗНАНА (рядом «' + str(z.vel_slovo) + '»)'}")
    if lim < len(nepriv):
        p(f"… и ещё {len(nepriv) - lim}.")
    p()

    p("## Собранные словари — чтобы вычитание можно было проверить")
    p()
    p(f"**Величины ({len(slovar)}), собраны из окрестностей чисел; порог — стем стоял рядом с")
    p(f"измерением в ≥{MIN_EDINITS_VELICHINA} РАЗНЫХ единицах текста (не «N раз»):**")
    p()
    p(", ".join(f"`{s}`({freq[s]})" for s in sorted(slovar, key=lambda s: -freq[s])))
    p()
    p(f"**Имена систем ({len(sistemy)}), собраны из файлов, порог ≥{MIN_FREQ_SISTEMA}:**")
    p()
    p(", ".join(f"`{s}`" for s in sorted(sistemy)))
    p()
    p(f"**Фамилии ({len(familii)}), собраны из ссылочных контекстов входных файлов**")
    p("(«Фамилия, год», «Фамилия и др.», «Фамилия с соавторами»); после регистрации голое")
    p("упоминание такой фамилии тоже привязывается:")
    p()
    p(", ".join(f"`{v}`" for _, v in sorted(familii.items())) or "—")
    p()
    p(f"**Классы модели/метода ({len(KLASSY_MODELEY)}) — словарь ОБЪЯВЛЕН, не собран частотой.**")
    p("Собран чтением этих файлов, но объявлен явно: синонимия класса («свёрточная сеть» = CNN)")
    p("частотой не выводится. Класс, которого в словаре нет, печатается «НЕ ОПОЗНАН» и идёт")
    p("человеку на суждение, а не в нарушения.")
    p()
    for canon, pats in KLASSY_MODELEY.items():
        p(f"- **{canon}** ← {', '.join('`' + x + '`' for x in pats)}")
    p()
    p(f"**Вычтено как издание/журнал ({len(venues)})** — выведено из текста по тому и странице:")
    p()
    p(", ".join(f"`{s}`" for s in sorted(venues)) or "—")
    p()
    p(f"**Вычтено как фамилия ({len(authors)})** — выведено из «et al.» / «& Фамилия»:")
    p()
    p(", ".join(f"`{s}`" for s in sorted(authors)) or "—")
    p()
    p(f"**Вычтено как инструмент проверки ({len(instruments)})** — из строки `metod:` входных файлов:")
    p()
    p(", ".join(f"`{s}`" for s in sorted(instruments)) or "—")
    p()
    p("**Служебные слова — список МОЙ, не собранный из файлов** (служебная лексика языка и")
    p(f"слова разметки, {len(SLUZHEBNYE)} русских + {len(LAT_SLUZHEBNYE)} латинских). Он может")
    p("прятать настоящую величину, если она совпала со служебным словом.")
    p()
    p(NE_LOVLYU)


# ---------------------------------------------------------------- самотест


def _units_from_text(name, text):
    units, head = [], ""
    for i, raw in enumerate(text.strip("\n").split("\n"), 1):
        line = nfkc(raw.rstrip())
        if not line.strip():
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            head = m.group(2).strip()
            units.append(Unit(name, i, line, head, "heading", False))
            continue
        strike = "~~" in line
        if line.lstrip().startswith("|"):
            if re.fullmatch(r"[\s|:\-]+", line):
                continue
            for cell in line.strip().strip("|").split("|"):
                if cell.strip():
                    units.append(Unit(name, i, cell.strip(), head, "cell",
                                      strike or "~~" in cell, row=line))
            continue
        for s in split_sentences(line):
            units.append(Unit(name, i, s, head, "text", strike or "~~" in s))
    return units


# Синтетические строки самотеста. КАЖДАЯ величина названа в ≥3 разных единицах — иначе она
# не пройдёт собственный порог словаря, и самотест будет проверять не ту конфигурацию, в
# которой программа работает. Третье предложение в случаях 1-6 источника не имеет намеренно:
# оно набирает величине порог и попадает в Р5 «не привязано».
SLUCHAI = [
    ("1. два разных значения ОДНОЙ величины у одного источника", """
Шеллу и Вандербург, 2018 дали точность 0,89 на тестовой выборке.
У Шеллу и Вандербурга точность 0,988 на той же тестовой выборке.
Ручной просмотр даёт точность 0,70 на той же тестовой выборке.
""", "r1", "шелл"),
    ("2. ОДНО значение под двумя разными величинами одного источника", """
Акдель и др., 2022 дали точность 0,839 на тестовой выборке.
Акдель и др., 2022 дали полноту 0,839 на той же тестовой выборке.
Классический режим даёт точность 0,700 и полноту 0,650 на той же выборке.
Ручной просмотр даёт точность 0,600 и полноту 0,550 на той же выборке.
""", "r2", "акдел"),
    ("3. число ПРОПИСЬЮ", """
Ямада и др., 2025 дали точность ноль целых девять на тестовой выборке.
У Ямада точность 0,75 на той же тестовой выборке.
Ручной просмотр даёт точность 0,60 на той же тестовой выборке.
""", "propis", "ямад"),
    ("4. округлённая и точная форма одного числа — в ОДНУ группу", """
База MARCO выросла до 380 тысяч снимков за всё время.
В базе MARCO ровно 381 000 снимков на день чтения.
Прежняя база давала 50 000 снимков на тот же запрос.
""", "odna_gruppa", "marco"),
    ("5. ОТРИЦАТЕЛЬНЫЙ: две разные работы, одно значение одной величины", """
Ковач и др., 2002 дали точность 0,78 на тестовой выборке.
Норт и др., 1943 дали точность 0,78 на той же тестовой выборке.
Ручной просмотр даёт точность 0,60 на той же тестовой выборке.
""", "net", None),
    ("6. ОТРИЦАТЕЛЬНЫЙ: одно значение, одна величина, источник упомянут дважды", """
Ковач и др., 2002 дали полноту 0,78 на тестовой выборке.
У Ковача полнота 0,78 на той же тестовой выборке.
Ручной просмотр даёт полноту 0,60 на той же тестовой выборке.
""", "net", None),
    ("7. два разных КЛАССА МОДЕЛИ у одного источника", """
Работа Чжан и др., 2021 использовала свёрточную сеть на кривых блеска.
У Чжан лучший результат дал случайный лес на табличных признаках.
""", "r6", "ru:чжан"),
    ("8. ОТРИЦАТЕЛЬНЫЙ: один класс двумя ОБЪЯВЛЕННЫМИ синонимами; необъявленный — на суждение",
     """
Работа Иванов и др., 2020 использовала свёрточную сеть на кривых блеска.
У Иванова тот же результат дала CNN на тех же данных.
У Иванова рядом работала рекуррентная сеть на тех же данных.
""", "r6_sud", "ru:иванов"),
]


def selftest():
    ok = True
    print("САМОТЕСТ")
    for name, text, expect, key in SLUCHAI:
        units = _units_from_text("selftest.md", text)
        sistemy, _v, _a, _i = harvest_sistemy(units)
        familii = harvest_familii(units)
        zs, slovar, freq, snyato, pr = sobrat(units, sistemy, familii)
        gruppy, r1, r1o, r1n, r2, r2o = analiz(zs, [])
        grazr = sobrat_razryady(units, pr, sistemy, familii)
        r6, r6o, r6s = analiz_razryadov(grazr)
        verdict, detail = True, ""
        if expect == "r1":
            hits = [g for g in r1 if key in g[0][0]]
            verdict = bool(hits)
            detail = f"Р1={[ (g[0], g[2]) for g in r1 ]}"
        elif expect == "r2":
            hits = [x for x in r2 if key in x[0]]
            verdict = bool(hits)
            detail = f"Р2={[(x[0], x[1], x[2]) for x in r2]}"
        elif expect == "propis":
            vals = {val_key(z.val_num) for z in zs if z.src and key in z.src}
            verdict = "0.9" in vals and any(z.kind == "пропись" for z in zs)
            detail = f"значения у {key}: {sorted(vals)}"
        elif expect == "odna_gruppa":
            g = [v for (s, vel), v in gruppy.items() if key in s]
            vals = {val_key(z.val_num) for grp in g for z in grp}
            same = any(len({val_key(z.val_num) for z in grp}) == 2 for grp in g)
            verdict = {"380000", "381000"} <= vals and same
            detail = f"значения у {key}: {sorted(vals)}; одна группа держит оба: {same}"
        elif expect == "net":
            verdict = not r1 and not r2 and not r1o and not r2o
            detail = f"Р1={[g[0] for g in r1]} Р2={[(x[0], x[1]) for x in r2]}"
        elif expect == "r6":
            hits = [x for x in r6 if x[0][0] == key and x[0][1] == "класс модели"]
            verdict = bool(hits) and {"свёрточная сеть", "случайный лес"} <= set(hits[0][2])
            detail = f"Р6={[(x[0], x[2]) for x in r6]} Р6-одна-строка={[x[0] for x in r6o]}"
        elif expect == "r6_sud":
            v_naru = [x for x in (r6 + r6o) if x[0][0] == key and x[0][1] == "класс модели"]
            v_sud = [x for x in r6s if x[0][0] == key and x[0][1] == "класс модели"]
            # объявленные синонимы («свёрточная сеть» и CNN) нарушением НЕ считаются;
            # необъявленный класс («рекуррентная сеть») идёт на суждение человека
            verdict = not v_naru and bool(v_sud) and any(
                "НЕ ОПОЗНАН" in x[2] for x in v_sud)
            detail = (f"Р6-нарушения={[(x[0], x[2]) for x in r6]} ; "
                      f"Р6-суждение={[(x[0], x[2]) for x in r6s]}")
        print(f"  [{'ok' if verdict else 'ПРОВАЛ'}] {name}")
        if not verdict:
            print(f"        {detail}")
            print(f"        словарь величин: {sorted(slovar)}")
            print(f"        имена систем: {sorted(sistemy)}")
            ok = False
    print()
    if not ok:
        print("САМОТЕСТ НЕ ПРОЙДЕН — программа ОТКАЗЫВАЕТСЯ СУДИТЬ.")
        print("Вердикт на непройденном самотесте не выдаётся никогда: сторож, который сам не")
        print("проверен, печатает ноль с тем же лицом, с каким печатал бы находку.")
    else:
        print("Самотест пройден: восемь случаев, включая три отрицательных (5, 6, 8).")
    return ok


# ---------------------------------------------------------------- main

DEF_GLAVA = ["library/lectures/lec-15/chapter.md"] + \
            [f"library/lectures/lec-15/chapter-part{i}.md" for i in range(2, 6)]
DEF_ZAMOK = ["library/lectures/lec-15/rework/numbers-lock/NUMBERS-LOCK.md",
             "library/lectures/lec-15/rework/numbers-lock/svezhest-A.md",
             "library/lectures/lec-15/rework/numbers-lock/svezhest-B.md",
             "library/lectures/lec-15/rework/numbers-lock/svezhest-C.md",
             "library/lectures/lec-15/rework/numbers-lock/svezhest-C-part2.md"]


def main(argv=None):
    ap = argparse.ArgumentParser(add_help=True, description=__doc__.split("\n")[0])
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--glava", nargs="*", default=None)
    ap.add_argument("--zamok", nargs="*", default=None)
    ap.add_argument("--kratko", action="store_true", help="сжать длинные перечни")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)

    if a.selftest:
        return 0 if selftest() else 2

    # Самотест ОБЯЗАТЕЛЕН и прогоняется перед каждым вердиктом, не только по флагу.
    if not selftest():
        return 2
    print()

    glava = a.glava or DEF_GLAVA
    zamok = a.zamok or DEF_ZAMOK
    missing = [p for p in glava + zamok if not os.path.exists(p)]
    if missing:
        print("не найдены файлы: " + ", ".join(missing), file=sys.stderr)
        return 5

    gu, zu = [], []
    for p_ in glava:
        gu += read_units(p_)
    for p_ in zamok:
        zu += read_units(p_)
    sistemy, venues, authors, instruments = harvest_sistemy(gu + zu)
    familii = harvest_familii(gu + zu)
    zg, slovar, freq, snyato, pr_g = sobrat(gu, sistemy, familii)
    zz, slovar2, freq2, snyato2, pr_z = sobrat(zu, sistemy, familii)
    slovar |= slovar2
    freq.update(freq2)
    snyato.update(snyato2)
    gruppy, r1, r1o, r1n, r2, r2o = analiz(zg, zz)
    grazr = sobrat_razryady(gu, pr_g, sistemy, familii)
    for k, v in sobrat_razryady(zu, pr_z, sistemy, familii).items():
        grazr[k].extend(v)
    r6, r6o, r6s = analiz_razryadov(grazr)
    toch = razbor_tochnosti(gu + zu)
    zamok_lines = []
    for p_ in zamok:
        with open(p_, encoding="utf-8") as f:
            for i, l in enumerate(f, 1):
                zamok_lines.append((p_, i, nfkc(l.rstrip("\n"))))

    out = open(a.out, "w", encoding="utf-8") if a.out else sys.stdout
    try:
        pechat(out, gu, zu, zg, zz, gruppy, r1, r1o, r1n, r2, r2o, slovar, freq, snyato,
               sistemy, venues, authors, instruments, familii, zamok_lines,
               grazr, r6, r6o, r6s, toch, a.kratko)
    finally:
        if a.out:
            out.close()
            print(f"отчёт записан: {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
