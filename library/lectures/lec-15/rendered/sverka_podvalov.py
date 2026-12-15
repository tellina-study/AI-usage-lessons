#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сверка подвалов кадров Лекции 14 с замком чисел: выходные данные источника, деталь за деталью.

ЗАЧЕМ ЭТОТ ФАЙЛ — ПОИМЁННЫЙ СЛУЧАЙ, А НЕ ОБЩАЯ ПОЛЬЗА. На кадре s25 стоял подвал
«Nature 651:607–613 (2026)», а в замке у того же источника год 2025. Расхождение нашлось
случайным взглядом. Класс ошибки назван так: ПРОВЕРКА ИСТОЧНИКОВ УБЕЖДАЕТСЯ, ЧТО ССЫЛКА
РЕЗОЛВИТСЯ, А НЕ В ТОМ, ЧТО НАПИСАНО РЯДОМ С НЕЙ. Год, том, страницы и первый автор в подвале
кадра не сверялись ни с чем, а глазами по 56 кадрам они не сверяются вовсе. Эта программа
сверяет каждую часть подвала с записью того же источника в `rework/numbers-lock/`.

ЧТО СВЕРЯЕТСЯ (части подвала, каждая отдельной графой отчёта):
  адрес       DOI или ссылка — есть ли вообще запись об этом источнике в замке;
  журнал      по первому слову названия («npj Clim Atmos Sci» против «npj Climate and
              Atmospheric Science» — сокращения в подвалах курса не совпадают с замком
              дословно, поэтому проверка СЛАБАЯ и названа слабой);
  том         число тома;
  страницы    диапазон, номер статьи или `e`-номер (тире любого вида равны между собой);
  год         год выпуска;
  автор       фамилия первого автора.

КАК СВЕРЯЕТСЯ ГОД — ДВА КАНАЛА, И ПЕРВЫЙ СИЛЬНЕЕ ВТОРОГО. Замерено на этом замке: вольный
поиск четырёхзначных чисел в записи даёт мусор (у записи Smart Leginon в ту же запись попал
2026 год из соседней строки о другом). Поэтому:
  канал 1 (несущий)  год в скобках, стоящий ПРИ ТОМ И СТРАНИЦАХ самого кадра: «Nature
                     651:607–613 (2025)». Сверяется с ним;
  канал 2 (слабый)   если канала 1 в замке нет — даты публикации (ДД.ММ.ГГГГ, ГГГГ-ММ-ДД)
                     ИЗ ТЕХ ЖЕ записей, где стоит том и страницы кадра. Отчёт говорит, что
                     сверка прошла слабым каналом.
Ни один канал не молчит в пользу «сошлось»: нет ни того, ни другого — часть идёт в графу
«не закреплено в замке», а не в «сверено».

ЗАМОК, РАСХОДЯЩИЙСЯ САМ С СОБОЙ, — ОТДЕЛЬНЫЙ ГРОМКИЙ ВЕРДИКТ. Если по одной части замок
держит два разных значения, сверять с ним нечего: сверка «сошлось» в такой точке означала бы
только то, что копия совпала с одной из копий. Это измеренный класс этого же круга (правка
И-3: индекс разошёлся с файлом, который сам же цитирует, а приёмка сверила главу с индексом и
записала «сошёлся»). Такие точки печатаются своим списком и дают код 2.

ОТКАЗ ГРОМКИЙ. Расхождение, противоречие в замке или неразобранный подвал — код 2 и названная
строка: какой кадр, какая часть, что на кадре, что в замке, в каком файле замка и на какой
строке. Несверенное без расхождений (нет записи в замке, часть в замке не закреплена) — код 1.
КОД 0 ОЗНАЧАЕТ «СВЕРЕНО И СОШЛОСЬ ВСЁ», и ничего другого.

НЕПОНЯТОЕ НАЗВАНО, А НЕ ПРОПУЩЕНО. Подвал, который не разобрался, идёт в список «не разобрано»
с причиной. Источник, которому не нашлось записи, — в список «записи нет». Оба списка
печатаются ВСЕГДА, даже пустые, и оба считаются результатом: сторож, молча пропускающий
непонятое, врёт опаснее падающего.

ЗАКОННОЕ «—» НЕ ОШИБКА. У дивайдеров, обложек и учебных конструкций `source: "—"`. Это не
расхождение и не «не разобрано»: у них своя графа и свой счёт.

САМОПРОВЕРКА РАЗНОСТНАЯ. Каждая проба сначала доказывает, что на правильном входе сторож
МОЛЧИТ, и только потом — что на испорченном ПАДАЕТ. Проба, не падающая ни на чём, не проба.
Падение любой пробы блокирует печать отчёта (код 2): сломанный сторож обязан выглядеть
сломанным, а не чистым. Образец устройства — `pace14.py` этого же каталога.

ВЫПУСК ПРОТИВ ОНЛАЙНА — ПРАВКА ПО РАЗБОРУ ДИСПЕТЧЕРА 12.12.2026, И ЭТО БЫЛА ДЫРА, А НЕ
ПРИДИРКА. Первая редакция читала ЛЮБОЙ год при томе и страницах как кандидата на одно и то же
место и на s25 объявила «замок расходится сам с собой»: `svezhest-C.md:271` называет
«Nature 651:607–613 (2025), 12.11.2025» (онлайн), а `svezhest-A.md:24/191` — «печатный
выпуск Nature 651, 607–613 (2026), онлайн 12.11.2025». Обе записи ВЕРНЫ и говорят о разных
величинах: статья вышла онлайн в 2025 и в печатном выпуске в 2026. Вердикт отправлял чинить
ЗАМОК, тогда как чинить надо было КАДР, — а по такому вердикту кто-нибудь сведёт две верные
записи в одну неверную. Ложное обвинение источнику опаснее пропуска. Теперь год выпуска и
дата онлайна/препринта — две разные величины (см. `svesti_god`), сверяется год выпуска, а
«две даты» — отдельная графа отчёта и СВЕРКА, не отказ. Настоящая ошибка кадра при этом
называется точнее: «на кадре смешаны две даты» — номера печатного выпуска при годе онлайна.

МУТАЦИОННЫЙ ПРОГОН, 12.12.2026: каждая проверка тела ломалась по очереди — 29 мутаций
(сравнение года/тома/страниц/автора/журнала заменено на «всегда сошлось»; снят вердикт о
двоящемся замке; код 2 заменён нулём; снят отказ на пустом входе и пустом замке; «не
разобрано», «записи нет», законный прочерк, поиск записи по цитате и слабый канал года
обезврежены по одному; снята нормализация тире; запись замка расширена на весь файл).
(после правки «выпуск против онлайна» добавились мутации на пометку «печатный выпуск», на
снятие кандидата по онлайн-дате, на графу «две даты» и на диагноз смеси дат).
Самопроверка упала на всех 29. ДВЕ ДЫРЫ НАЙДЕНЫ ЭТИМ ПРОГОНОМ И ЗАКРЫТЫ — обе были в пробах,
не в теле: (1) проба про площадку не имела разностной половины по ДАТЕ и молчала, когда
сверка даты заменялась на «всегда сошлось» (половина добавлена, `_p18`); (2) ни одна проба не
делала пометку «печатный выпуск» НЕСУЩЕЙ — маркер можно было выключить целиком, и ничего не
падало, потому что единственная проба о нём подавала флаг готовым, минуя разбор текста
(`_p27` заведена ровно на это: замок, где только пометка и решает, какой из двух годов
выпускной).

ЧЕГО ЭТА ПРОГРАММА НЕ ПРОВЕРЯЕТ — печатается в самом отчёте, каждый раз, без ключа отключения
(список `SLEPOTA` ниже). Коротко: она сверяет подвал кадра с замком и ничего не говорит о том,
правдив ли сам замок.
"""
import argparse, glob, os, re, sys, tempfile

import otchyot as shablon

ZAMOK_DIR = os.path.join("rework", "numbers-lock")
SLIDES_DIR = "slides"

SLEPOTA = [
    "правдивость самого замка: первоисточник не читается, API не опрашивается — сверяется "
    "копия с копией, и если замок неверен, сверка этого не покажет",
    "согласие двух кадров между собой, когда каждый прав по замку (например, один источник "
    "назван в двух подвалах по-разному, и оба написания в замке есть)",
    "утверждения кадра: числа в плашках, выводы, подписи — только выходные данные подвала",
    "заголовок работы и список авторов целиком: сверяется фамилия ПЕРВОГО автора, и слайд, "
    "поставивший первым второго автора, пройдёт, если фамилия в записи замка упомянута",
    "журнал сверяется по ПЕРВОМУ СЛОВУ названия: «Nature Chemistry» на месте «Nature» молчит",
    "резолвится ли ссылка: сеть не трогается вовсе (это работа фактчека, и она отдельная)",
    "запись замка берётся абзацем/строкой таблицы, поэтому в неё может попасть цитата СОСЕДА "
    "по абзацу — том и страницы чужой работы в той же записи пройдут за свои",
    "ЧЬЯ ДАТА — различается только по словам замка: год при томе и страницах читается как "
    "год печатного выпуска, «печатный выпуск» усиливает его, ДД.ММ.ГГГГ и ГГГГ-ММ-ДД "
    "читаются как онлайн/препринт. Запись, которая не называет, чья у неё дата, будет "
    "прочтена как год выпуска — и если замок имел в виду онлайн, кадр сверится не с тем "
    "числом",
    "подвалы глав, речи и deck.yaml: читаются только файлы slides/s*.md",
]

# ------------------------------------------------------------------ разбор подвала кадра
# Подпись ссылки публикации: «Фамилия И. и др., Журнал ТОМ:СТРАНИЦЫ (ГОД)» либо
# «Фамилия И., Фамилия И., arXiv НОМЕР (ГОД)». Форма взята с собранных кадров s01–s27,
# не придумана: других форм подписи публикации в деке нет.
PUB = re.compile(r'^(?P<avtory>.+?),\s*'
                 r'(?:arXiv\s+(?P<arxiv>\d{4}\.\d{4,5})'
                 r'|(?P<zhurnal>[^,]*?[^\s,])\s+(?P<tom>\d+)'
                 r'(?::(?P<stranitsy>[0-9A-Za-z][^\s,()]*))?)'
                 r'\s*\((?P<god>\d{4})\)$')
LINK = re.compile(r'^\[(?P<podpis>[^\]]*)\]\((?P<adres>[^)\s]+)\)$')
DOI_URL = re.compile(r'(?:dx\.)?doi\.org/(?P<doi>10\.\S+)$', re.I)
ARXIV_URL = re.compile(r'arxiv\.org/(?:abs|pdf)/(?P<id>\d{4}\.\d{4,5})', re.I)
ARXIV_TXT = re.compile(r'arxiv[:\s]+(\d{4}\.\d{4,5})', re.I)
SOURCE_FIELD = re.compile(r'^source:\s*(?:"(?P<q>.*)"|(?P<b>\S.*?))\s*$', re.M)
PROCHERK = {"—", "-", "–"}
INICIAL = re.compile(r'^[A-ZА-Я]\.?$')

def tire(s):
    """Все тире к одному виду: 607–613 и 607-613 — одно и то же."""
    return re.sub(r'[‐-―−]', '-', s or '')

def norm(s):
    """Нормализация для сравнения: регистр, тире, разметка, пробелы."""
    s = tire(s or '').lower().replace('*', '').replace('`', '')
    return re.sub(r'\s+', ' ', s).strip()

def norm_str(s):
    """Нормализация страниц: пробелы внутри диапазона не значат ничего."""
    return re.sub(r'\s*-\s*', '-', norm(s))

def familiya(avtory):
    """Фамилия первого автора из подписи: «Szymanski N. J. и др.» → «Szymanski».

    Коллективный автор без инициалов («MICrONS Consortium») возвращается целиком.
    """
    pervy = re.split(r',|\s+и\s+др\.?|\s+с\s+соавт', avtory)[0].strip()
    toks = [t for t in pervy.split() if not INICIAL.match(t)]
    return ' '.join(toks) if toks else pervy

def razobrat_podval(src):
    """Подвал кадра → список записей. Каждая запись несёт свой вид и разобранные части.

    Виды: `прочерк` (законное «—»), `публикация`, `площадка`, `не разобрано` (с причиной).
    """
    out = []
    if src is None:
        return [{"vid": "не разобрано", "prichina": "поля source в заголовочном блоке нет",
                 "tekst": ""}]
    if src.strip() == "":
        return [{"vid": "не разобрано", "prichina": "поле source пустое", "tekst": ""}]
    if src.strip() in PROCHERK:
        return [{"vid": "прочерк", "tekst": src.strip()}]
    for chunk in re.split(r'\s+·\s+', src.strip()):
        ent = chunk.strip()
        if ent in PROCHERK:
            out.append({"vid": "прочерк", "tekst": ent}); continue
        m = LINK.match(ent)
        if not m:
            out.append({"vid": "не разобрано", "tekst": ent,
                        "prichina": "не ссылка вида [подпись](адрес) и не прочерк"})
            continue
        podpis, adres = m.group('podpis').strip(), m.group('adres').strip()
        doi = DOI_URL.search(adres)
        ax_url = ARXIV_URL.search(adres)
        pm = PUB.match(podpis)
        if (doi or ax_url) and not pm:
            out.append({"vid": "не разобрано", "tekst": ent, "adres": adres,
                        "prichina": "ссылка на публикацию (DOI/arXiv), а подпись не разбирается "
                                    "как «Автор, Журнал том:страницы (год)»"})
            continue
        if not pm:
            out.append({"vid": "площадка", "tekst": ent, "podpis": podpis, "adres": adres,
                        "klyuch": klyuch_adresa(adres),
                        "data": (re.search(r'\b\d{2}\.\d{2}\.\d{4}\b', podpis) or [None])[0]
                                if re.search(r'\b\d{2}\.\d{2}\.\d{4}\b', podpis) else None})
            continue
        ax_txt = ARXIV_TXT.search(podpis)
        zap = {"vid": "публикация", "tekst": ent, "adres": adres,
               "avtor": familiya(pm.group('avtory')),
               "zhurnal": pm.group('zhurnal') or ("arXiv" if pm.group('arxiv') else None),
               "tom": pm.group('tom'), "stranitsy": pm.group('stranitsy'),
               "god": pm.group('god'),
               "arxiv_podpis": pm.group('arxiv') or (ax_txt.group(1) if ax_txt else None),
               "arxiv_adres": ax_url.group('id') if ax_url else None,
               "doi": doi.group('doi') if doi else None}
        zap["klyuch"] = (zap["doi"] or zap["arxiv_adres"] or zap["arxiv_podpis"]
                         or klyuch_adresa(adres))
        out.append(zap)
    return out

def klyuch_adresa(adres):
    """Ссылка → ключ поиска по замку: без схемы, без www, без хвостовой косой."""
    return re.sub(r'^https?://(?:www\.)?', '', adres.strip()).rstrip('/')

def chitat_kadry(slides_dir):
    """Кадры по порядку: (имя кадра, путь, значение source или None)."""
    kadry = []
    for p in sorted(glob.glob(os.path.join(slides_dir, "s*.md"))):
        text = open(p, encoding='utf-8').read()
        m = SOURCE_FIELD.search(text.split('\n---', 1)[0] if text.startswith('---') else text)
        src = None if m is None else (m.group('q') if m.group('q') is not None else m.group('b'))
        kadry.append((os.path.basename(p).split('-')[0], p, src))
    return kadry

# ------------------------------------------------------------------ чтение замка
def zapisi_zamka(path):
    """Файл замка → записи. Строка таблицы — своя запись; абзац и пункт списка — своя.

    Запись не может быть шире абзаца намеренно: таблица целиком свалила бы в одну запись
    выходные данные десятка разных работ, и тогда том чужой статьи прошёл бы за свой.
    """
    out, buf, start = [], [], 0
    for i, ln in enumerate(open(path, encoding='utf-8').read().split('\n'), 1):
        s = ln.strip()
        if not s or s.startswith('#') or s.startswith('>'):
            if buf: out.append((start, ' '.join(buf))); buf = []
            continue
        if s.startswith('|'):
            if buf: out.append((start, ' '.join(buf))); buf = []
            out.append((i, s)); continue
        if re.match(r'^\s*(?:[-*]\s|\d+\.\s)', ln):
            if buf: out.append((start, ' '.join(buf))); buf = []
            start, buf = i, [s]; continue
        if not buf: start = i
        buf.append(s)
    if buf: out.append((start, ' '.join(buf)))
    return out

def chitat_zamok(zamok_dir):
    """Все файлы замка → список записей (файл, строка, текст)."""
    zam = []
    for f in sorted(glob.glob(os.path.join(zamok_dir, "*.md"))):
        for ln, t in zapisi_zamka(f):
            zam.append((os.path.basename(f), ln, t))
    return zam

def po_klyuchu(zamok, klyuch):
    """Записи замка, где стоит этот ключ (DOI/arXiv/адрес). Регистр DOI не значим."""
    k = klyuch.lower()
    return [z for z in zamok if k in z[2].lower()]

def tupl_zamka(zapisi, zhurnal_tok):
    """Из записей замка — тройки (том, страницы, год) при названном журнале.

    Привязка к первому слову журнала кадра — чтобы не хватать посторонние числа записи.
    Формы, встреченные в замке: «Nature 651:607–613 (2025)» · «Nature 651, 607-613» ·
    «Nature 624(7990):86–91» · «npj Climate and Atmospheric Science 7, article-number 93» ·
    «том 7, статья 93» · «IUCrJ 13 (2026)».
    """
    pat = re.compile(re.escape(zhurnal_tok) + r'[^0-9]{0,42}?(\d{1,4})(?:\(\d+\))?'
                     r'(?:\s*[:,]\s*(?:статья|статье|article(?:-number)?|art\.?|№)?\s*'
                     r'([Ee]?\d[\dA-Za-z]*(?:\s*-\s*\d+)?))?'
                     r'(?:\s*\((\d{4})\))?', re.I)
    out = []
    for f, ln, t in zapisi:
        for m in pat.finditer(tire(t).replace('*', '')):
            out.append({"tom": m.group(1), "stranitsy": m.group(2), "god": m.group(3),
                         "pechat": bool(PECHAT.search(t)), "fayl": f, "stroka": ln})
    return out

# Маркер ПЕЧАТНОГО ВЫПУСКА: слово, которым замок сам называет, что год — выпускной.
# Заведено 12.12.2026 по разбору диспетчера: без него запись «печатный выпуск — Nature 651,
# 607–613 (2026), онлайн 12.11.2025» и запись «Nature 651:607–613 (2025), 12.11.2025»
# читались как ДВА кандидата на один и тот же год, и сторож объявлял «замок расходится сам
# с собой» там, где замок называет ДВЕ РАЗНЫЕ ВЕЛИЧИНЫ и обе верны.
PECHAT = re.compile(r'печатн\w*\s+выпуск\w*|в\s+печатном\s+выпуске|печатная\s+верси\w*', re.I)
DATA = re.compile(r'\b\d{2}\.\d{2}\.(\d{4})\b|\b(\d{4})-\d{2}-\d{2}\b')

def daty_zamka(zapisi):
    """Годы из дат публикации (ДД.ММ.ГГГГ / ГГГГ-ММ-ДД) в названных записях."""
    out = {}
    for f, ln, t in zapisi:
        for m in DATA.finditer(t):
            out.setdefault(m.group(1) or m.group(2), []).append(f"{f}:{ln}")
    return out

AVT_ZAMKA = re.compile(r'\b([A-Z][a-zA-Z\'\-]{2,})'
                       r'(?:,?\s+(?:et al\.|с соавт|и др)|,\s*(?:[A-Z]\.|[A-Z][a-z]+)'
                       r'|\s+[A-Z]\.)')

def avtory_zamka(zapisi):
    """Фамилии в авторской форме: «Cheng A.» · «Hubert, Thomas» · «Leeman et al.»

    Форма обязательна: без неё в набор попадали бы любые латинские слова записи
    («Author Correction» прошло бы за фамилию Author), и тогда сторож объявлял бы
    расхождение автора там, где замок автора просто не называет.
    """
    out = {}
    for f, ln, t in zapisi:
        for m in AVT_ZAMKA.finditer(t.replace('*', '')):
            out.setdefault(m.group(1), []).append(f"{f}:{ln}")
    return out

# ------------------------------------------------------------------ сверка
def mesta(spisok, n=3):
    """«файл:строка» первых мест, где это в замке стоит."""
    uniq = sorted(set(spisok))
    hvost = f" (+{len(uniq) - n})" if len(uniq) > n else ""
    return ', '.join(uniq[:n]) + hvost

def svesti_god(zapisi, tupy):
    """Год выпуска против даты онлайна/препринта. Возвращает (выпуск, канал, онлайн, снято).

    ДВЕ РАЗНЫЕ ВЕЛИЧИНЫ, А НЕ ДВА МНЕНИЯ ОБ ОДНОЙ (разбор диспетчера 12.12.2026). Год,
    стоящий ПРИ ТОМЕ И СТРАНИЦАХ, — год печатного ВЫПУСКА. Дата ДД.ММ.ГГГГ / ГГГГ-ММ-ДД —
    это дата ОНЛАЙНА или препринта, и она НЕ кандидат на то же место. Статья выходит онлайн
    в одном году и в печатном выпуске в другом — у Nature это рядовое дело, и замок, назвав
    оба числа, прав дважды, а не противоречив.

    Порядок разрешения:
      1) есть кандидат, помеченный самим замком словом «печатный выпуск» — он и есть год
         выпуска (два РАЗНЫХ помеченных — настоящее двоение замка);
      2) иначе кандидаты при томе и страницах; если их больше одного и часть совпадает с
         годом онлайн-даты — такие снимаются как объяснённые онлайном (но не до пустоты:
         единственный кандидат остаётся даже совпав с датой — обычный случай, когда выпуск
         и онлайн в одном году);
      3) кандидатов нет вовсе — слабый канал: даты тех же записей, и это названо слабым.
    """
    vyp_pom, vyp_vse = {}, {}
    for t in tupy:
        if not t["god"]:
            continue
        mesto = f'{t["fayl"]}:{t["stroka"]}'
        vyp_vse.setdefault(t["god"], []).append(mesto)
        if t["pechat"]:
            vyp_pom.setdefault(t["god"], []).append(mesto)
    onl = daty_zamka(zapisi)
    if vyp_pom:
        snyato = {g: p for g, p in vyp_vse.items() if g not in vyp_pom}
        return vyp_pom, "год печатного выпуска (так помечен в замке)", onl, snyato
    if vyp_vse:
        chistye = {g: p for g, p in vyp_vse.items() if g not in onl}
        if len(vyp_vse) > 1 and chistye:
            snyato = {g: p for g, p in vyp_vse.items() if g in onl}
            return chistye, "год выпуска при томе и страницах", onl, snyato
        return vyp_vse, "год выпуска при томе и страницах", onl, {}
    if onl:
        return {}, "дата публикации в тех же записях замка (слабый канал)", onl, {}
    return {}, "в замке не закреплён", {}, {}

def sverit_publikatsiyu(zap, zamok):
    """Одна запись-публикация против замка. Возвращает графы находок."""
    r = {"sverilos": [], "rashozhdeniya": [], "nezakrepleno": [], "dvoitsya": [],
         "dve_daty": [], "zapisi_net": None}
    # адрес: ищем по DOI/arXiv; если не нашли — по самой цитате (журнал+том+страницы)
    zapisi = po_klyuchu(zamok, zap["klyuch"])
    po_tsitate = False
    zhur_tok = (zap["zhurnal"] or "").split()[0].strip('.,') if zap["zhurnal"] else ""
    if not zapisi and zhur_tok and zap["tom"] and zap["stranitsy"]:
        kand = [z for z in zamok
                if any(t["tom"] == zap["tom"]
                       and norm_str(t["stranitsy"]) == norm_str(zap["stranitsy"])
                       for t in tupl_zamka([z], zhur_tok))]
        if kand:
            zapisi, po_tsitate = kand, True
    if not zapisi:
        r["zapisi_net"] = (f'адрес {zap["klyuch"]} не стоит ни в одной записи замка, '
                           f'и по цитате «{zap["zhurnal"]} {zap["tom"]}:{zap["stranitsy"]}» '
                           f'запись тоже не нашлась')
        return r
    if po_tsitate:
        r["nezakrepleno"].append(f'адрес: DOI/ссылка {zap["klyuch"]} в замке не назван — '
                                 f'запись найдена по цитате ({mesta([f"{f}:{l}" for f, l, _ in zapisi])})')
    else:
        r["sverilos"].append(f'адрес ({mesta([f"{f}:{l}" for f, l, _ in zapisi])})')
    tekst = ' '.join(norm(z[2]) for z in zapisi)
    # идентификатор в подписи против идентификатора в ссылке
    if zap["arxiv_podpis"] and zap["arxiv_adres"] and zap["arxiv_podpis"] != zap["arxiv_adres"]:
        r["rashozhdeniya"].append(f'адрес: в подписи arXiv {zap["arxiv_podpis"]}, '
                                  f'в ссылке arXiv {zap["arxiv_adres"]}')
    # журнал — по первому слову, проверка слабая и названа слабой
    if zhur_tok:
        if norm(zhur_tok) in tekst:
            r["sverilos"].append(f"журнал (по первому слову «{zhur_tok}»)")
        else:
            r["rashozhdeniya"].append(f'журнал: на кадре «{zap["zhurnal"]}», слова «{zhur_tok}» '
                                      f'нет ни в одной записи замка об этом источнике')
    else:
        r["nezakrepleno"].append("журнал: в подписи кадра не назван")
    tupy = tupl_zamka(zapisi, zhur_tok) if zhur_tok else []
    tupy_moi = [t for t in tupy if t["tom"] == zap["tom"]
                and (zap["stranitsy"] is None or t["stranitsy"] is None
                     or norm_str(t["stranitsy"]) == norm_str(zap["stranitsy"]))]
    # том
    if zap["tom"]:
        toma = {t["tom"]: [] for t in tupy}
        for t in tupy: toma[t["tom"]].append(f'{t["fayl"]}:{t["stroka"]}')
        if not toma:
            r["nezakrepleno"].append(f'том {zap["tom"]}: в замке том при этом журнале не назван')
        elif zap["tom"] in toma:
            r["sverilos"].append(f'том {zap["tom"]} ({mesta(toma[zap["tom"]])})')
        else:
            r["rashozhdeniya"].append(f'том: на кадре {zap["tom"]}, в замке '
                                      + '; '.join(f'{k} ({mesta(v)})' for k, v in sorted(toma.items())))
    # страницы
    if zap["stranitsy"]:
        stran = {}
        for t in tupy:
            if t["tom"] == zap["tom"] and t["stranitsy"]:
                stran.setdefault(norm_str(t["stranitsy"]), []).append(f'{t["fayl"]}:{t["stroka"]}')
        if not stran:
            r["nezakrepleno"].append(f'страницы {zap["stranitsy"]}: в замке при томе '
                                     f'{zap["tom"]} не названы')
        elif norm_str(zap["stranitsy"]) in stran:
            r["sverilos"].append(f'страницы {zap["stranitsy"]} '
                                f'({mesta(stran[norm_str(zap["stranitsy"])])})')
        else:
            r["rashozhdeniya"].append(f'страницы: на кадре {zap["stranitsy"]}, в замке '
                                      + '; '.join(f'{k} ({mesta(v)})' for k, v in sorted(stran.items())))
    elif zap["zhurnal"] and zap["zhurnal"].lower() != "arxiv":
        r["nezakrepleno"].append("страницы: в подписи кадра не названы")
    # год: сверяется с годом ВЫПУСКА; дата онлайна/препринта — другая величина
    vyp, kanal, onl, snyato = svesti_god(zapisi, tupy_moi or tupy)
    drugie = sorted(set(onl) - set(vyp))
    if vyp and drugie:
        r["dve_daty"].append('замок называет две разные даты: выпуск '
                             + '; '.join(f'{k} ({mesta(v)})' for k, v in sorted(vyp.items()))
                             + ' · онлайн/препринт '
                             + '; '.join(f'{k} ({mesta(onl[k])})' for k in drugie)
                             + ' — сверяется год выпуска'
                             + (f'; как онлайн снят кандидат '
                                + '; '.join(f'{k} ({mesta(v)})' for k, v in sorted(snyato.items()))
                                if snyato else ''))
    if not vyp and kanal.startswith("дата публикации"):
        if zap["god"] in onl:
            r["sverilos"].append(f'год {zap["god"]} ({mesta(onl[zap["god"]])}; {kanal})')
        else:
            r["rashozhdeniya"].append(f'год: на кадре {zap["god"]}, в замке '
                                      + '; '.join(f'{k} ({mesta(v)})' for k, v in sorted(onl.items()))
                                      + f' — {kanal}')
    elif not vyp:
        r["nezakrepleno"].append(f'год {zap["god"]}: {kanal}')
    elif len(vyp) > 1:
        r["dvoitsya"].append(f'год выпуска: замок держит сразу '
                             + '; '.join(f'{k} ({mesta(v)})' for k, v in sorted(vyp.items()))
                             + f' — и ни одно из чисел не объясняется онлайн-датой, так что '
                               f'сверять нечем, пока замок не сведён (на кадре {zap["god"]})')
    elif zap["god"] in vyp:
        r["sverilos"].append(f'год {zap["god"]} ({mesta(vyp[zap["god"]])}; {kanal})')
    else:
        smes = (f' — НА КАДРЕ СМЕШАНЫ ДВЕ ДАТЫ: {zap["god"]} — это год онлайна/препринта '
                f'({mesta(onl[zap["god"]])}), а при томе и страницах стоит год выпуска'
                if zap["god"] in onl else '')
        r["rashozhdeniya"].append(f'год: на кадре {zap["god"]}, год выпуска в замке '
                                  + '; '.join(f'{k} ({mesta(v)})' for k, v in sorted(vyp.items()))
                                  + f' ({kanal}){smes}')
    # первый автор
    if zap["avtor"]:
        if norm(zap["avtor"]) in tekst:
            r["sverilos"].append(f'первый автор {zap["avtor"]}')
        else:
            avt = avtory_zamka(zapisi)
            if avt:
                r["rashozhdeniya"].append(f'первый автор: на кадре {zap["avtor"]}, в замке '
                                          + '; '.join(f'{k} ({mesta(v)})' for k, v in sorted(avt.items())))
            else:
                r["nezakrepleno"].append(f'первый автор {zap["avtor"]}: в записях замка '
                                         f'фамилия в авторской форме не названа')
    return r

def sverit_ploshchadku(zap, zamok):
    """Площадка (не публикация): сверяется адрес и явная дата ДД.ММ.ГГГГ, если названа."""
    r = {"sverilos": [], "rashozhdeniya": [], "nezakrepleno": [], "dvoitsya": [],
         "dve_daty": [], "zapisi_net": None}
    zapisi = po_klyuchu(zamok, zap["klyuch"])
    if not zapisi:
        host = zap["klyuch"].split('/')[0]
        est_host = po_klyuchu(zamok, host)
        hvost = (f'; домен {host} в замке есть ({mesta([f"{f}:{l}" for f, l, _ in est_host])}), '
                 f'а эта страница — нет' if est_host else '')
        r["zapisi_net"] = f'адрес {zap["klyuch"]} не стоит ни в одной записи замка{hvost}'
        return r
    r["sverilos"].append(f'адрес ({mesta([f"{f}:{l}" for f, l, _ in zapisi])})')
    if zap.get("data"):
        tekst = ' '.join(z[2] for z in zapisi)
        if zap["data"] in tekst:
            r["sverilos"].append(f'дата {zap["data"]}')
        else:
            gody = daty_zamka(zapisi)
            if gody:
                r["rashozhdeniya"].append(f'дата: на кадре {zap["data"]}, в замке даты этих же '
                                          f'записей — ' + '; '.join(sorted(gody)))
            else:
                r["nezakrepleno"].append(f'дата {zap["data"]}: в записях замка дат нет')
    else:
        r["nezakrepleno"].append("дата: на кадре явной даты ДД.ММ.ГГГГ нет — сверен только адрес")
    r["nezakrepleno"].append("площадка: том, страницы, год и автор у такой ссылки "
                             "отсутствуют по природе — сверять нечего")
    return r

# ------------------------------------------------------------------ отчёт
def otchyot(slides_dir, zamok_dir):
    """Полный отчёт. Возвращает (код возврата, строки)."""
    L = []
    if not os.path.isdir(slides_dir):
        return 2, [f"ОТКАЗ: каталога кадров нет: {slides_dir}", "Сверять нечего. Вердикта нет."], (0, 0)   # сверять нечего: целое ноль, а не 100%
    if not os.path.isdir(zamok_dir):
        return 2, [f"ОТКАЗ: каталога замка нет: {zamok_dir}", "Сверять нечего. Вердикта нет."], (0, 0)   # сверять нечего: целое ноль, а не 100%
    kadry = chitat_kadry(slides_dir)
    zamok = chitat_zamok(zamok_dir)
    if not kadry:
        return 2, [f"ОТКАЗ: в {slides_dir} нет ни одного файла s*.md",
                   "Сверять нечего. Вердикта нет: графы и вердикт не печатаются."], (0, 0)
    if not zamok:
        return 2, [f"ОТКАЗ: в {zamok_dir} нет ни одной записи",
                   "Сверять нечего. Вердикта нет: графы и вердикт не печатаются."], (0, 0)
    L.append(f"кадров прочитано: {len(kadry)} · записей замка: {len(zamok)} "
             f"(файлов: {len(set(z[0] for z in zamok))})")
    rash, dvoit, nerazobr, netzap, nezakr, procherk, sverilos, dvedaty = \
        [], [], [], [], [], [], [], []
    for kadr, path, src in kadry:
        for i, zap in enumerate(razobrat_podval(src), start=1):
            metka = f"{kadr}" + (f"[{i}]" if i > 1 or len(razobrat_podval(src)) > 1 else "")
            if zap["vid"] == "прочерк":
                procherk.append(f'{metka}: source: "{zap["tekst"]}"'); continue
            if zap["vid"] == "не разобрано":
                nerazobr.append(f'{metka}: {zap["prichina"]} — {zap["tekst"][:120]!r}'); continue
            r = (sverit_publikatsiyu if zap["vid"] == "публикация" else sverit_ploshchadku)(zap, zamok)
            vid = "публикация" if zap["vid"] == "публикация" else "площадка"
            if r["zapisi_net"]:
                netzap.append(f'{metka} ({vid}): {r["zapisi_net"]}'); continue
            for x in r["rashozhdeniya"]: rash.append(f'{metka}: {x}')
            for x in r["dvoitsya"]: dvoit.append(f'{metka}: {x}')
            for x in r["dve_daty"]: dvedaty.append(f'{metka}: {x}')
            for x in r["nezakrepleno"]: nezakr.append(f'{metka}: {x}')
            if r["sverilos"]:
                sverilos.append(f'{metka} ({vid}): сошлось — ' + '; '.join(r["sverilos"]))
    def blok(zagolovok, strings, pusto):
        L.append(""); L.append(f"── {zagolovok} — {len(strings)}")
        L.extend("   " + s for s in strings) if strings else L.append(f"   {pusto}")
    blok("РАСХОЖДЕНИЯ (кадр против замка)", rash, "ни одного")
    blok("ЗАМОК РАСХОДИТСЯ САМ С СОБОЙ (сверять нечем)", dvoit, "ни одного")
    blok("ДВЕ ДАТЫ В ЗАМКЕ (выпуск и онлайн) — сверяется год выпуска, это сверка, а не отказ",
         dvedaty, "ни одной")
    blok("НЕ РАЗОБРАНО (подвал не понят — с причиной)", nerazobr, "ни одного")
    blok("ЗАПИСИ НЕТ (источник кадра в замке не найден)", netzap, "ни одного")
    blok("НЕ ЗАКРЕПЛЕНО В ЗАМКЕ (часть сверить нечем)", nezakr, "ни одной")
    blok("ЗАКОННЫЙ ПРОЧЕРК (дивайдеры, обложки, учебные конструкции)", procherk, "ни одного")
    blok("СВЕРЕНО И СОШЛОСЬ", sverilos, "ни одной записи")
    # Блок границ печатает ОБЩИЙ ПЕЧАТНИК (вызов в `__main__`), и здесь его
    # больше нет: свой заголовок был написан с рамкой и без двоеточия —
    # четвёртое написание одного и того же (§2.3.58).
    kod = 2 if (rash or dvoit or nerazobr) else (1 if (netzap or nezakr) else 0)
    L.append("")
    L.append({0: "ВЕРДИКТ: сверено и сошлось всё. Код 0.",
              1: "ВЕРДИКТ: расхождений нет, но сверено НЕ ВСЁ (см. «записи нет» и "
                 "«не закреплено»). Код 1.",
              2: "ВЕРДИКТ: есть расхождение, противоречие в замке или неразобранный подвал. "
                 "Код 2."}[kod])
    ohvat = (len(sverilos),
             len(sverilos) + len(netzap) + len(nezakr) + len(rash) + len(nerazobr))
    return kod, L, ohvat

# ------------------------------------------------------------------ самопроверка
# Каждая проба РАЗНОСТНАЯ: сначала правильный вход, на котором сторож обязан МОЛЧАТЬ, потом
# испорченный, на котором он обязан ПАДАТЬ. Доказанный на одной половине — не сторож.
# Входы искусственные, в tempfile; ни один файл лекции не читается и не правится.
PROBES = []

def probe(name, raznostnaya=True):
    def deco(fn):
        PROBES.append((name, fn, raznostnaya)); return fn
    return deco

ZAMOK_OBRAZETS = """# Образец замка (искусственный)

| ключ | автор | год | том и страницы |
|---|---|---|---|
| 10.1000/alpha-1 | Jumper J. с соавт. | 2021-07-15 | Nature 596:583–589 (2021) |
| arXiv 2501.00001 | Gopalan S. с соавт. | 08.10.2025 | препринт, журнала нет |
| площадка | — | 11.05.2026 | primer.example/stranica |
"""

def _sreda(zamok_text=ZAMOK_OBRAZETS, kadry=()):
    """Искусственная среда: каталог кадров и каталог замка. Возвращает (slides, zamok)."""
    d = tempfile.mkdtemp()
    sl, zm = os.path.join(d, "slides"), os.path.join(d, "zamok")
    os.makedirs(sl); os.makedirs(zm)
    with open(os.path.join(zm, "ZAMOK.md"), 'w', encoding='utf-8') as fh:
        fh.write(zamok_text)
    for name, src in kadry:
        with open(os.path.join(sl, name), 'w', encoding='utf-8') as fh:
            fh.write(f'---\nid: {name[:3]}\ntype: case_study\ntitle: "Кадр"\n'
                     f'{src}\nstatus: draft\n---\n\n## Видимый текст слайда\n\nтело\n')
    return sl, zm

ALPHA = ('source: "[Jumper J. и др., Nature 596:583–589 (2021)]'
         '(https://doi.org/10.1000/alpha-1)"')

def _pusk(kadry, zamok_text=ZAMOK_OBRAZETS):
    """Отдаёт (код, строки) — охват отбрасывается ЗДЕСЬ, а не у каждой пробы.

    `otchyot` стал возвращать третьим значением охват; пять проб распаковывали
    два. Разворачивать их по одной значило бы разнести одну правку по пяти
    местам и дать пятый шанс разойтись.
    """
    sl, zm = _sreda(zamok_text, kadry)
    kod, L, _ohvat = otchyot(sl, zm)
    return kod, L

def _est(lines, igla):
    return any(igla in s for s in lines)

@probe("год на кадре отличается от замка на единицу (настоящая пойманная ошибка s25)")
def _p1():
    kod, L = _pusk([("s01-a.md", ALPHA)])
    assert kod == 0, f"правильный год дал код {kod}: {L}"
    assert not _est(L, "год: на кадре"), f"правильный год назван расхождением: {L}"
    bad = ALPHA.replace("(2021)]", "(2022)]")
    kod2, L2 = _pusk([("s01-a.md", bad)])
    assert kod2 == 2, f"год 2022 против замка 2021 дал код {kod2}: {L2}"
    assert _est(L2, "год: на кадре 2022, год выпуска в замке 2021"), f"год не назван: {L2}"

@probe("том отличается — падает; совпадает — молчит")
def _p2():
    kod, L = _pusk([("s01-a.md", ALPHA)])
    assert kod == 0 and not _est(L, "том: на кадре"), f"правильный том назван: {L}"
    kod2, L2 = _pusk([("s01-a.md", ALPHA.replace("596:", "597:"))])
    assert kod2 == 2, f"том 597 против 596 дал код {kod2}"
    assert _est(L2, "том: на кадре 597, в замке 596"), f"том не назван: {L2}"

@probe("страницы отличаются — падает; разное тире в тех же страницах — молчит")
def _p3():
    kod, L = _pusk([("s01-a.md", ALPHA.replace("583–589", "583-589"))])
    assert kod == 0, f"дефис вместо тире дал код {kod}: {L}"
    assert not _est(L, "страницы: на кадре"), f"тире названо расхождением: {L}"
    kod2, L2 = _pusk([("s01-a.md", ALPHA.replace("583–589", "583–590"))])
    assert kod2 == 2, f"страницы 583–590 против 583–589 дали код {kod2}"
    assert _est(L2, "страницы: на кадре 583–590, в замке 583-589"), f"страницы не названы: {L2}"

@probe("первый автор другой — падает; тот же — молчит")
def _p4():
    kod, L = _pusk([("s01-a.md", ALPHA)])
    assert kod == 0 and _est(L, "первый автор Jumper"), f"автор не сверен: {L}"
    kod2, L2 = _pusk([("s01-a.md", ALPHA.replace("Jumper J.", "Smith A."))])
    assert kod2 == 2, f"чужой автор дал код {kod2}"
    assert _est(L2, "первый автор: на кадре Smith, в замке Jumper"), f"автор не назван: {L2}"

@probe("source: «—» — своя графа, не расхождение и не «не разобрано»")
def _p5():
    kod, L = _pusk([("s01-d.md", 'source: "—"')])
    assert kod == 0, f'прочерк дал код {kod}: {L}'
    assert _est(L, 'ЗАКОННЫЙ ПРОЧЕРК (дивайдеры, обложки, учебные конструкции) — 1'), \
        f"прочерк не попал в свою графу: {L}"
    assert _est(L, "РАСХОЖДЕНИЯ (кадр против замка) — 0"), f"прочерк дал расхождение: {L}"
    assert _est(L, "НЕ РАЗОБРАНО (подвал не понят — с причиной) — 0"), f"прочерк в неразобранных: {L}"
    kod2, L2 = _pusk([("s01-a.md", ALPHA)])
    assert _est(L2, "ЗАКОННЫЙ ПРОЧЕРК (дивайдеры, обложки, учебные конструкции) — 0"), \
        f"публикация попала в прочерки: {L2}"

@probe("подвал неразбираемой формы — в «не разобрано» с причиной, и код НЕ нулевой")
def _p6():
    kod, L = _pusk([("s01-a.md", ALPHA)])
    assert kod == 0 and _est(L, "НЕ РАЗОБРАНО (подвал не понят — с причиной) — 0"), \
        f"разбираемый подвал попал в неразобранные: {L}"
    for src, igla in [('source: "Nature, где-то в 2021"', "не ссылка вида"),
                      ('source: "[какая-то статья](https://doi.org/10.1000/alpha-1)"',
                       "подпись не разбирается"),
                      ('source: ""', "поле source пустое")]:
        kod2, L2 = _pusk([("s01-a.md", src)])
        assert kod2 == 2, f"{src}: код {kod2}, ожидался 2"
        assert _est(L2, igla), f"{src}: причина не названа: {L2}"

@probe("поля source нет вовсе — «не разобрано» с причиной; есть — нет")
def _p7():
    sl, zm = _sreda(kadry=[("s02-a.md", ALPHA)])
    with open(os.path.join(sl, "s01-b.md"), 'w', encoding='utf-8') as fh:
        fh.write('---\nid: s01\ntitle: "Кадр без подвала"\n---\n\nтело\n')
    kod, L, _ = otchyot(sl, zm)
    assert kod == 2 and _est(L, "поля source в заголовочном блоке нет"), f"не названо: {L}"
    sl2, zm2 = _sreda(kadry=[("s02-a.md", ALPHA)])
    kod2, L2, _ = otchyot(sl2, zm2)
    assert kod2 == 0, f"парный правильный вход дал код {kod2}: {L2}"

@probe("источник без записи в замке — в «записи нет», код НЕ нулевой")
def _p8():
    kod, L = _pusk([("s01-a.md", ALPHA)])
    assert kod == 0 and _est(L, "ЗАПИСИ НЕТ (источник кадра в замке не найден) — 0"), \
        f"запись есть, а сторож её не нашёл: {L}"
    # испорчен И адрес, И цитата: иначе запись честно находится по цитате (см. пробу про цитату)
    bad = ALPHA.replace("10.1000/alpha-1", "10.1000/omega-9").replace("596:583–589", "999:1–2")
    kod2, L2 = _pusk([("s01-a.md", bad)])
    assert kod2 != 0, f"источник без записи дал код 0: {L2}"
    assert _est(L2, "ЗАПИСИ НЕТ (источник кадра в замке не найден) — 1"), f"не в графе: {L2}"
    assert _est(L2, "10.1000/omega-9 не стоит ни в одной записи замка"), f"не названо: {L2}"

@probe("расхождение ⇒ код 2, а не 0 и не 1")
def _p9():
    kod, L = _pusk([("s01-a.md", ALPHA)])
    assert kod == 0, f"чистый вход дал код {kod}: {L}"
    kod2, _ = _pusk([("s01-a.md", ALPHA.replace("(2021)]", "(2019)]"))])
    assert kod2 == 2, f"расхождение дало код {kod2}, ожидался 2"
    # несверенное без расхождений — код 1, и это не 0 и не 2
    kod3, L3 = _pusk([("s01-a.md", ALPHA.replace("10.1000/alpha-1", "10.1000/omega-9"))])
    assert kod3 == 1, f"«записи нет» без расхождений дало код {kod3}, ожидался 1: {L3}"

@probe("замок двоится по году ВЫПУСКА (два «печатных выпуска») — вердикт и код 2; один — молчит")
def _p10():
    kod, L = _pusk([("s01-a.md", ALPHA)])
    assert kod == 0 and _est(L, "ЗАМОК РАСХОДИТСЯ САМ С СОБОЙ (сверять нечем) — 0"), \
        f"несдвоенный замок объявлен двоящимся: {L}"
    dvoy = ZAMOK_OBRAZETS + ("\n- печатный выпуск — 10.1000/alpha-1, Nature 596, 583–589 (2026)\n"
                             "\n- печатный выпуск — 10.1000/alpha-1, Nature 596, 583–589 (2027)\n")
    kod2, L2 = _pusk([("s01-a.md", ALPHA)], dvoy)
    assert kod2 == 2, f"двоящийся замок дал код {kod2}: {L2}"
    assert _est(L2, "год выпуска: замок держит сразу"), f"двоение не названо: {L2}"
    assert not _est(L2, "год: на кадре 2021, год выпуска в замке"), \
        f"двоение выдано за расхождение кадра: {L2}"

@probe("журнал: чужое название — расхождение; сокращение из первого слова — молчит")
def _p11():
    kod, L = _pusk([("s01-a.md", ALPHA.replace("Nature 596", "Nature Chemistry 596"))])
    assert kod == 0, f"сокращение по первому слову дало код {kod}: {L}"
    kod2, L2 = _pusk([("s01-a.md", ALPHA.replace("Nature 596", "Science 596"))])
    assert kod2 == 2, f"чужой журнал дал код {kod2}"
    assert _est(L2, "журнал: на кадре «Science»"), f"журнал не назван: {L2}"

@probe("адрес: номер arXiv в подписи ≠ номер в ссылке — расхождение; равные — молчат")
def _p12():
    ok = ('source: "[Gopalan S., Narayanan S., arXiv 2501.00001 (2025)]'
          '(https://arxiv.org/abs/2501.00001)"')
    kod, L = _pusk([("s01-a.md", ok)])
    assert kod in (0, 1), f"совпадающие номера дали код {kod}: {L}"
    assert not _est(L, "в подписи arXiv"), f"совпадение названо расхождением: {L}"
    kod2, L2 = _pusk([("s01-a.md", ok.replace("arXiv 2501.00001 (", "arXiv 2501.00002 ("))])
    assert kod2 == 2, f"разные номера дали код {kod2}: {L2}"
    assert _est(L2, "в подписи arXiv 2501.00002, в ссылке arXiv 2501.00001"), f"не названо: {L2}"

@probe("запись найдена по цитате, когда DOI в замке не назван — не расхождение, но и не «сверено»")
def _p13():
    bez_doi = """# Замок без адреса
- «Moving beyond MARCO» — Rosa N. с соавт., PLOS ONE 18:e0283124 (2023), PMCID PMC10038243.
"""
    src = ('source: "[Rosa N. и др., PLOS ONE 18:e0283124 (2023)]'
           '(https://doi.org/10.1371/journal.pone.0283124)"')
    kod, L = _pusk([("s01-a.md", src)], bez_doi)
    assert kod == 1, f"находка по цитате дала код {kod}: {L}"
    assert _est(L, "в замке не назван — запись найдена по цитате"), f"не названо: {L}"
    assert _est(L, "РАСХОЖДЕНИЯ (кадр против замка) — 0"), f"выдано за расхождение: {L}"
    s_doi = bez_doi.replace("PMCID", "DOI 10.1371/journal.pone.0283124, PMCID")
    kod2, L2 = _pusk([("s01-a.md", src)], s_doi)
    assert kod2 == 0, f"с DOI в замке код {kod2}: {L2}"
    assert not _est(L2, "запись найдена по цитате"), f"адрес в замке есть, а сказано обратное: {L2}"

@probe("два источника в одном подвале: сверяются оба, порча второго ловится")
def _p14():
    dva = ('source: "[Jumper J. и др., Nature 596:583–589 (2021)]'
           '(https://doi.org/10.1000/alpha-1) · '
           '[Gopalan S., Narayanan S., arXiv 2501.00001 (2025)]'
           '(https://arxiv.org/abs/2501.00001)"')
    kod, L = _pusk([("s01-a.md", dva)])
    assert _est(L, "s01[1]") and _est(L, "s01[2]"), f"не обе записи разобраны: {L}"
    assert not _est(L, "год: на кадре"), f"чистый вход дал расхождение года: {L}"
    kod2, L2 = _pusk([("s01-a.md", dva.replace("arXiv 2501.00001 (2025)",
                                               "arXiv 2501.00001 (2024)"))])
    assert kod2 == 2 and _est(L2, "s01[2]: год: на кадре 2024"), f"порча второй не поймана: {L2}"

@probe("регистр DOI не значим; различие в символе — значимо")
def _p15():
    src = ('source: "[Personnaz A. и др., IUCrJ 13 (2026)]'
           '(https://doi.org/10.1107/S2052252526001399)"')
    zam = """# Замок
- AXIS — Personnaz A. с соавт., IUCrJ 13 (2026), DOI 10.1107/s2052252526001399.
"""
    kod, L = _pusk([("s01-a.md", src)], zam)
    assert kod != 2, f"тот же DOI в другом регистре дал код {kod}: {L}"
    assert _est(L, "ЗАПИСИ НЕТ (источник кадра в замке не найден) — 0"), f"регистр DOI помешал: {L}"
    kod2, L2 = _pusk([("s01-a.md", src.replace("2526001399", "2526001398"))], zam)
    assert _est(L2, "ЗАПИСИ НЕТ (источник кадра в замке не найден) — 1"), \
        f"чужой DOI нашёлся в замке: {L2}"

@probe("пустой вход — ОТКАЗ с кодом 2, а не «сверено и сошлось»")
def _p16():
    sl, zm = _sreda(kadry=[])
    kod, L, _ = otchyot(sl, zm)
    assert kod == 2 and _est(L, "ОТКАЗ"), f"пустой каталог кадров дал код {kod}: {L}"
    assert _est(L, "Вердикта нет"), f"отказ не назван отказом: {L}"
    assert not _est(L, "ВЕРДИКТ: сверено и сошлось"), f"отказ выдан за чистый прогон: {L}"
    kod2, L2, _ = otchyot(os.path.join(sl, "нет-такого"), zm)
    assert kod2 == 2 and _est(L2, "каталога кадров нет"), f"нет каталога, а код {kod2}: {L2}"
    sl3, zm3 = _sreda(kadry=[("s01-a.md", ALPHA)])
    kod3, _, _ = otchyot(sl3, zm3)
    assert kod3 == 0, f"парный непустой вход дал код {kod3}"

@probe("пустой замок — ОТКАЗ, а не «записи нет» на каждый кадр")
def _p17():
    sl, zm = _sreda(zamok_text="", kadry=[("s01-a.md", ALPHA)])
    kod, L, _ = otchyot(sl, zm)
    assert kod == 2 and _est(L, "ОТКАЗ"), f"пустой замок дал код {kod}: {L}"
    assert not _est(L, "ЗАПИСИ НЕТ"), f"пустой замок выдан за «записи нет»: {L}"
    sl2, zm2 = _sreda(kadry=[("s01-a.md", ALPHA)])
    kod2, _, _ = otchyot(sl2, zm2)
    assert kod2 == 0, "парный вход с замком дал отказ"

@probe("площадка (не публикация): адрес сверяется, остальное названо несверяемым")
def _p18():
    src = 'source: "[Прощание с моделями, ECMWF, 11.05.2026](https://primer.example/stranica)"'
    kod, L = _pusk([("s01-a.md", src)])
    assert kod == 1, f"площадка дала код {kod}: {L}"
    assert _est(L, "дата 11.05.2026"), f"дата площадки не сверена: {L}"
    assert _est(L, "сверять нечего"), f"несверяемые части площадки не названы: {L}"
    kod2, L2 = _pusk([("s01-a.md", src.replace("primer.example/stranica", "chuzhoy.example/net"))])
    assert kod2 != 0 and _est(L2, "ЗАПИСИ НЕТ (источник кадра в замке не найден) — 1"), \
        f"чужой адрес площадки нашёлся: {L2}"
    # вторая разностная половина: дата площадки, которой в записи замка нет, — расхождение.
    # Без неё проба молчала бы, даже если сверка даты заменена на «всегда сошлось»
    # (поймано мутационным прогоном 12.12.2026: 17 мутаций из 18 падали, эта — нет).
    kod3, L3 = _pusk([("s01-a.md", src.replace("11.05.2026", "12.05.2026"))])
    assert kod3 == 2, f"чужая дата площадки дала код {kod3}: {L3}"
    assert _est(L3, "дата: на кадре 12.05.2026, в замке даты этих же записей — 2026"), \
        f"чужая дата площадки не названа: {L3}"

@probe("фамилия первого автора вычленяется из подписи любой формы")
def _p19():
    assert familiya("Szymanski N. J. и др.") == "Szymanski"
    assert familiya("Charlton-Perez A. и др.") == "Charlton-Perez"
    assert familiya("Gopalan S., Narayanan S.") == "Gopalan"
    assert familiya("MICrONS Consortium") == "MICrONS Consortium"
    assert familiya("Cheng A. с соавт.") == "Cheng"
    # разностная половина: испорченное вычленение обязано дать другой ответ
    assert familiya("Smith A. и др.") != "Szymanski"
    assert familiya("Narayanan S., Gopalan S.") == "Narayanan", "порядок авторов не учтён"

@probe("запись замка не шире абзаца: том соседней работы не идёт за свой")
def _p20():
    zam = """# Замок
| 10.1000/alpha-1 | Jumper J. с соавт. | Nature 596:583–589 (2021) |
| 10.1000/beta-2 | Smith A. с соавт. | Nature 777:1–9 (2021) |
"""
    kod, L = _pusk([("s01-a.md", ALPHA)], zam)
    assert kod == 0, f"две строки таблицы дали код {kod}: {L}"
    chuzhoy = ALPHA.replace("596:583–589", "777:1–9")
    kod2, L2 = _pusk([("s01-a.md", chuzhoy)], zam)
    assert kod2 == 2, f"том чужой строки прошёл за свой: {L2}"
    assert _est(L2, "том: на кадре 777, в замке 596"), f"чужой том не назван: {L2}"

@probe("год сверяется слабым каналом (датой), когда выпускного года в замке нет — и это сказано")
def _p21():
    zam = """# Замок
| arXiv 2501.00001 | Gopalan S. с соавт. | 08.10.2025 | препринт |
"""
    ok = ('source: "[Gopalan S., Narayanan S., arXiv 2501.00001 (2025)]'
          '(https://arxiv.org/abs/2501.00001)"')
    kod, L = _pusk([("s01-a.md", ok)], zam)
    assert _est(L, "слабый канал"), f"слабость канала не названа: {L}"
    assert not _est(L, "год: на кадре 2025, в замке"), f"правильный год назван расхождением: {L}"
    kod2, L2 = _pusk([("s01-a.md", ok.replace("(2025)", "(2023)"))], zam)
    assert kod2 == 2 and _est(L2, "год: на кадре 2023, в замке 2025"), \
        f"слабый канал не поймал чужой год: {L2}"

@probe("год, которого в замке нет вовсе, — «не закреплено», а не «сошлось»")
def _p22():
    zam = "# Замок\n| 10.1000/alpha-1 | Jumper J. с соавт. | Nature 596:583–589 | без даты |\n"
    kod, L = _pusk([("s01-a.md", ALPHA)], zam)
    assert kod == 1, f"год без закрепления дал код {kod}: {L}"
    assert _est(L, "год 2021: в замке не закреплён"), f"не названо незакреплённым: {L}"
    assert not _est(L, "год 2021 ("), f"незакреплённый год выдан за сверенный: {L}"
    zam2 = zam.replace("583–589 |", "583–589 (2021) |")
    kod2, L2 = _pusk([("s01-a.md", ALPHA)], zam2)
    assert kod2 == 0 and _est(L2, "год 2021 ("), f"закреплённый год не сверен: {L2}"

# Фикстура по разбору диспетчера 12.12.2026 (поимённо — случай s25): одна работа, две
# РАЗНЫЕ даты, обе верные. Онлайн 12.11.2025, печатный выпуск 2026; третья строка замка
# повторяет онлайновый год в позиции локатора — именно на ней сторож прежде объявлял
# «замок расходится сам с собой» и отправлял чинить замок вместо кадра.
ZAMOK_DVE_DATY = """# Замок: выпуск и онлайн — две величины

| 10.1000/beta-2 | Hubert T. с соавт. | Nature 651:607–613, 12.11.2025 | онлайн |
| «Nature 2025» у этой работы | печатный выпуск — Nature 651, 607–613 (2026), 10.1000/beta-2 |
| та же работа другой строкой | Nature 651:607–613 (2025), DOI 10.1000/beta-2 |
"""
PODVAL_VYPUSK = ('source: "[Hubert T. и др., Nature 651:607–613 (2026)]'
                 '(https://doi.org/10.1000/beta-2)"')
PODVAL_ONLAYN = PODVAL_VYPUSK.replace("(2026)", "(2025)")

@probe("в подвале номера печатного выпуска, а год — онлайновый: расхождение КАДРА, не замка")
def _p23():
    # правильная половина: при тех же номерах стоит год выпуска — сторож молчит
    kod, L = _pusk([("s01-a.md", PODVAL_VYPUSK)], ZAMOK_DVE_DATY)
    assert kod == 0, f"год выпуска дал код {kod}: {L}"
    assert _est(L, "год 2026 ("), f"год выпуска не сверен: {L}"
    assert not _est(L, "СМЕШАНЫ ДВЕ ДАТЫ"), f"верный подвал обвинён в смеси дат: {L}"
    # испорченная половина: онлайновый год при номерах печатного выпуска
    kod2, L2 = _pusk([("s01-a.md", PODVAL_ONLAYN)], ZAMOK_DVE_DATY)
    assert kod2 == 2, f"смесь дат в подвале дала код {kod2}: {L2}"
    assert _est(L2, "РАСХОЖДЕНИЯ (кадр против замка) — 1"), f"не расхождение кадра: {L2}"
    assert _est(L2, "год: на кадре 2025, год выпуска в замке 2026"), f"год не назван: {L2}"
    assert _est(L2, "СМЕШАНЫ ДВЕ ДАТЫ"), f"диагноз «смешаны две даты» не поставлен: {L2}"
    assert _est(L2, "ЗАМОК РАСХОДИТСЯ САМ С СОБОЙ (сверять нечем) — 0"), \
        f"ошибка кадра выдана за противоречие в замке: {L2}"

@probe("выпуск и онлайн в замке — НЕ «замок расходится», а своя графа; настоящее двоение — да")
def _p24():
    kod, L = _pusk([("s01-a.md", PODVAL_VYPUSK)], ZAMOK_DVE_DATY)
    assert _est(L, "ЗАМОК РАСХОДИТСЯ САМ С СОБОЙ (сверять нечем) — 0"), \
        f"ложный вердикт о замке вернулся: {L}"
    assert _est(L, "ДВЕ ДАТЫ В ЗАМКЕ (выпуск и онлайн) — сверяется год выпуска, "
                   "это сверка, а не отказ — 1"), f"две даты не названы своей графой: {L}"
    assert _est(L, "онлайн/препринт 2025"), f"онлайновая дата не названа: {L}"
    assert kod == 0, f"две даты в замке дали код {kod} вместо 0: {L}"
    # разностная половина: уберём и пометку «печатный выпуск», и онлайн-дату — тогда два
    # голых года при одних номерах не объясняются ничем, и это настоящее двоение замка
    bez = ZAMOK_DVE_DATY.replace("печатный выпуск — ", "").replace(", 12.11.2025", "")
    kod2, L2 = _pusk([("s01-a.md", PODVAL_VYPUSK)], bez)
    assert kod2 == 2 and _est(L2, "год выпуска: замок держит сразу"), \
        f"настоящее двоение больше не ловится: {L2}"

@probe("дата ДД.ММ.ГГГГ не кандидат на год выпуска: онлайн не вытесняет выпуск и наоборот")
def _p25():
    vyp, kanal, onl, snyato = svesti_god(
        [("Z.md", 1, "печатный выпуск — Nature 651, 607–613 (2026), онлайн 12.11.2025")],
        [{"tom": "651", "stranitsy": "607-613", "god": "2026", "pechat": True,
          "fayl": "Z.md", "stroka": 1}])
    assert list(vyp) == ["2026"], f"год выпуска прочитан как {vyp}"
    assert list(onl) == ["2025"], f"онлайн прочитан как {onl}"
    assert "печатного выпуска" in kanal, f"канал назван как {kanal!r}"
    # разностная половина: та же запись без пометки и без второго года — канал слабеет,
    # а год берётся из даты, и это названо слабым
    vyp2, kanal2, onl2, _ = svesti_god([("Z.md", 1, "Nature 651, 607–613, онлайн 12.11.2025")],
                                       [{"tom": "651", "stranitsy": "607-613", "god": None,
                                         "pechat": False, "fayl": "Z.md", "stroka": 1}])
    assert not vyp2 and "слабый канал" in kanal2, f"слабый канал не назван: {kanal2!r}"
    assert list(onl2) == ["2025"], f"дата не прочитана: {onl2}"

# Настоящий путь разрешения по s25: пометки «печатный выпуск» в записях с ЭТИМ DOI нет
# (она стоит в `svezhest-A.md:191`, где DOI не назван), поэтому год выпуска отбирается тем,
# что второй кандидат совпал с онлайн-датой. Эта фикстура держит именно этот путь.
ZAMOK_BEZ_POMETKI = """# Замок без слова «печатный выпуск»

| 10.1000/beta-2 | Hubert T. с соавт. | Nature 651, 607–613 (2026), онлайн 12.11.2025 |
| та же работа другой строкой | Nature 651:607–613 (2025), DOI 10.1000/beta-2 |
"""

@probe("кандидат, совпавший с онлайн-датой, снимается — а не объявляется двоением замка")
def _p26():
    kod, L = _pusk([("s01-a.md", PODVAL_VYPUSK)], ZAMOK_BEZ_POMETKI)
    assert kod == 0, f"год выпуска без пометки дал код {kod}: {L}"
    assert _est(L, "ЗАМОК РАСХОДИТСЯ САМ С СОБОЙ (сверять нечем) — 0"), \
        f"два кандидата объявлены двоением: {L}"
    assert _est(L, "как онлайн снят кандидат 2025"), f"снятый кандидат не назван: {L}"
    assert _est(L, "год 2026 ("), f"год выпуска не сверен: {L}"
    kod2, L2 = _pusk([("s01-a.md", PODVAL_ONLAYN)], ZAMOK_BEZ_POMETKI)
    assert kod2 == 2 and _est(L2, "год: на кадре 2025, год выпуска в замке 2026"), \
        f"онлайновый год при номерах выпуска не поймано: {L2}"
    assert _est(L2, "СМЕШАНЫ ДВЕ ДАТЫ"), f"диагноз не поставлен: {L2}"

@probe("пометка «печатный выпуск» несущая: с ней и без неё год выпуска РАЗНЫЙ")
def _p27():
    # Замок, где помеченный год совпал с онлайн-датой, а второй кандидат — нет. Только
    # пометка и решает, какой из двух годов выпускной. Фикстура заведена мутационным
    # прогоном 12.12.2026: он показал, что без неё маркер можно выключить целиком, и
    # самопроверка этого НЕ замечала (вторая найденная дыра, см. шапку файла).
    zam = """# Замок: пометка решает

| 10.1000/gamma-3 | Hubert T. с соавт. | печатный выпуск — Nature 651, 607–613 (2025), онлайн 12.11.2025 |
| та же работа другой строкой | Nature 651:607–613 (2026), DOI 10.1000/gamma-3 |
"""
    podval = ('source: "[Hubert T. и др., Nature 651:607–613 (2025)]'
              '(https://doi.org/10.1000/gamma-3)"')
    kod, L = _pusk([("s01-a.md", podval)], zam)
    assert kod == 0, f"помеченный год выпуска дал код {kod}: {L}"
    assert _est(L, "год печатного выпуска (так помечен в замке)"), f"канал не назван: {L}"
    # разностная половина: пометку снять — и тот же подвал обязан стать расхождением,
    # потому что год выпуска теперь отбирается другим правилом и равен 2026
    kod2, L2 = _pusk([("s01-a.md", podval)], zam.replace("печатный выпуск — ", ""))
    assert kod2 == 2 and _est(L2, "год: на кадре 2025, год выпуска в замке 2026"), \
        f"пометка не несущая — выключи её, и ничего не изменится: {L2}"
    # и сам флаг снимается с текста записи, а не приходит откуда-то ещё
    t_pom = tupl_zamka([("Z.md", 1, "печатный выпуск — Nature 651, 607–613 (2026)")], "Nature")
    t_bez = tupl_zamka([("Z.md", 1, "Nature 651, 607–613 (2026), онлайн 12.11.2025")], "Nature")
    assert t_pom and all(x["pechat"] for x in t_pom), f"пометка не прочитана: {t_pom}"
    assert t_bez and not any(x["pechat"] for x in t_bez), f"пометка выдумана: {t_bez}"

def selftest(verbose=False):
    """Все пробы. Падение любой блокирует печать отчёта."""
    for name, fn, r in PROBES:
        try:
            fn()
        except AssertionError as exc:
            raise AssertionError(f"[{name}] {exc}")
        except Exception as exc:                       # noqa: BLE001 — см. ниже
            # Авария внутри пробы — тоже НЕ ПРОШЛА, а не «проба не высказалась»: сторож,
            # упавший с трассировкой и кодом 1, выглядит иначе, чем сторож с вердиктом,
            # и обязан выглядеть сломанным (мутация «поля source больше не «не разобрано»»
            # роняла именно так).
            raise AssertionError(f"[{name}] аварийный останов {type(exc).__name__}: {exc}")
        if verbose:
            print(f"  ок {'разностная' if r else 'фикстурная'}: {name}")
    return len(PROBES), sum(1 for _, _, r in PROBES if r)

def build_parser():
    ap = argparse.ArgumentParser(
        description="Сверка подвалов кадров Лекции 14 с замком чисел: журнал, том, страницы, "
                    "год, адрес и первый автор — каждая часть отдельно.",
        epilog="Позиционных аргументов нет: лишний аргумент валит вызов. Сторож, уверенно "
               "отвечающий на мусор, однажды ответит «сошлось».")
    ap.add_argument('--koren', default=None,
                    help='каталог лекции (по умолчанию — родитель этого файла)')
    ap.add_argument('--kadry', default=None, help=f'каталог кадров (по умолчанию {SLIDES_DIR})')
    ap.add_argument('--zamok', default=None, help=f'каталог замка (по умолчанию {ZAMOK_DIR})')
    ap.add_argument('--selftest', '--samoproverka', action='store_true', help='только самопроверка, пробы по именам')
    return ap

def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        total, diff = selftest(verbose=args.selftest)
    except Exception as exc:
        print(f"САМОПРОВЕРКА НЕ ПРОШЛА: {exc}", file=sys.stderr)
        print("Отчёт не печатается — сверка или разбор подвала сломан.", file=sys.stderr)
        return 2
    if args.selftest:
        print(f"самопроверка пройдена: проб {total}, из них разностных {diff}")
        return 0
    root = args.koren or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    slides = args.kadry or os.path.join(root, SLIDES_DIR)
    zamok = args.zamok or os.path.join(root, ZAMOK_DIR)
    print(f"самопроверка: проб {total}, из них разностных {diff} — пройдена")
    print(f"кадры: {slides}\nзамок: {zamok}\n", flush=True)
    kod, lines, ohvat = otchyot(slides, zamok)
    # ОТКАЗЫ по-прежнему уходят в поток ошибок — это различение старше
    # общего печатника и им не отменяется; печатник берёт на себя блок
    # границ и обязательную долю охвата, а не маршрутизацию строк.
    for line in lines:
        print(line, file=(sys.stderr if kod == 2 and line.startswith("ОТКАЗ") else sys.stdout))
    shablon.pechat("", [], SLEPOTA, ohvat=ohvat)
    return kod

if __name__ == '__main__':
    sys.exit(main())
