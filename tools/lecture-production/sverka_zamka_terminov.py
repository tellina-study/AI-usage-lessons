#!/usr/bin/env python3
r"""Сверка главы с замком терминов: находит запрещённые синонимы, не крича на канон.

Зачем программа, с замером. Замок терминов (`library/lectures/lec-NN/glossary.yaml`) держит
канон и при каждом каноне список запрещённых синонимов. Нарушение замка — не стилистика, а
ДРЕЙФ ПРЕДМЕТА: цена известна по прошлым кругам — правка по всей главе, деке, заметкам и
подписям внутри схем. Проверялся замок подстрочным поиском наскоро, и замер этого проекта
(2026-12-12, четыре части главы 14) показал, чего такая проверка стоит: 52 сырых попадания,
из них 45 ложных и 7 настоящих. Сторож с такой точностью бесполезен — настоящие семь в его
показаниях тонут, а человек перестаёт его читать.

ДВА МЕХАНИЗМА ЛОЖНОГО СРАБАТЫВАНИЯ, и программа закрывает их РАЗНО.

(1) Запрещённый синоним — ПОДСТРОКА своего же канона. Запрещены «Анализ», «верификация»,
«детекция сигнала»; их каноны — «Анализ данных», «Формальная верификация», «Анализ данных и
детекция сигнала». Текст пишет канон правильно, а подстрочный поиск видит внутри канона
запрещённое слово и кричит. Это дало 29 ложных из 45. Закрывается НАСОВСЕМ: прежде поиска
запрещённых из текста вырезаются (маскируются) все вхождения канонических форм — от самых
длинных к коротким. «Анализ данных и детекция сигнала» съедается целиком, одинокого «Анализ»
внутри него уже нет.

(2) Запрещённый синоним — ОБЫЧНОЕ СЛОВО ЯЗЫКА, стоящее по делу. «Синтез» запрещён как имя
раздела (канон «Сборка»), а текст про химию законно пишет «ручной синтез». «Выводы» запрещены
как имя раздела, а текст законно пишет «портит выводы всей работы». Так же «Обобщение»
(«неоправданное обобщение»), «Начало» («Начало главы — chapter.md»), «без проверки»
(«Раскрытие без проверки есть пустое соответствие правилу»). Отличить имя раздела от обычного
слова — это СМЫСЛ, не форма, и программа этого не может. Угадывать она не будет: угадывание
породит другой класс лжи, уже не отличимый снаружи от правды. Вместо угадывания такие
попадания идут в ОТДЕЛЬНЫЙ раздел «ТРЕБУЕТ ЧТЕНИЯ КОНТЕКСТА», нарушениями не считаются и на
код возврата не влияют — но их число печатается всегда, чтобы молчание не выглядело чистотой.

ЧТО СЧИТАЕТСЯ НАРУШЕНИЕМ (решается формой, не смыслом):
  - синоним многословный («издательский скрининг», «не проверена») — обычным словом языка быть
    не может, значит употреблён как термин;
  - синоним латиницей («authorship», «core facility») — не слово русской прозы;
  - синоним однословный, но стоящий В ЗАГОЛОВКЕ, В СТРОКЕ ОГЛАВЛЕНИЯ или В МАРКЕРЕ КАДРА: в
    этих позициях слово стоит ИМЕНЕМ, а не словом речи. Признак позиционный, не смысловой.
ВСЁ ОСТАЛЬНОЕ (однословный синоним в прозе) — «требует чтения контекста».

ГРАНИЦЫ СЛОВА — С ОБЕИХ СТОРОН, и `grep -P` здесь запрещён. Замерено в этом проекте дважды:
односторонний якорь `[Рр]ол[ьияею]\b` нашёл «роля» внутри «контроля» пять раз; а `grep -P` по
кириллице даёт НОЛЬ там, где совпадения есть (в PCRE `\b`/`\w` считаются по байтам), и этот
ложный ноль выглядит как подтверждение чистоты. Поэтому поиск здесь — Python `re` с явным
классом букв (латиница + кириллица + цифры + дефис внутри слова) и отрицательными просмотрами
назад и вперёд.

ЧЕГО ПРОГРАММА НЕ ЛОВИТ — список в конце её собственного вывода. Сторож, про который не
сказано, чего он не видит, опаснее отсутствия сторожа.

ЗАПУСК
    python3 tools/lecture-production/sverka_zamka_terminov.py --selftest
    python3 tools/lecture-production/sverka_zamka_terminov.py library/lectures/lec-15
    python3 tools/lecture-production/sverka_zamka_terminov.py library/lectures/lec-15/chapter-part4.md \
        --zamok library/lectures/lec-15/glossary.yaml

Самотест гоняется ПЕРЕД каждой сверкой и при провале программа ОТКАЗЫВАЕТСЯ выносить вердикт —
ровно так устроены оба соседних сторожа этого каталога (`schyot_strict_in.py`,
`sverka_chisla_v_istochnike.py`). Это не украшение: самопроверка второго из них поймала в нём
настоящий баг того же класса, который он ловит.

Коды возврата: 0 — нарушений нет; 1 — есть нарушения; 2 — сверка не состоялась (нет замока,
нет файлов, нет pyyaml); 3 — провалился самотест, вердикт не выносится.

Заведено по #382 (фаза 2, замок терминов главы 14).
"""
import argparse
import glob
import os
import re
import sys

# Класс «буква» для границ слова: латиница + вся кириллица + цифры + дефис внутри слова.
BUKVA = r'[A-Za-zЀ-ӿ0-9\-]'
ZAPOLNITEL = '\x00'          # чем маскируем: не буква, номера строк и смещения не едут
KONTEKST = 70                # ±символов вокруг попадания в отчёте

# Поля, из которых берутся КАНОНИЧЕСКИЕ формы (маскируются перед поиском).
POLYA_KANONA = ('kanon', 'korotkoe', 'polnoe')
# Поля с определением канона — по ним идёт проверка «замок противоречит сам себе».
POLYA_OPREDELENIYA = ('chto', 'poyasnenie')

# Хвосты, которыми автор замока записал УСЛОВИЕ, а не строку для поиска:
# «IDP без расшифровки» запрещает не строку «IDP без расшифровки», а IDP без пояснения.
# Такие записи программой не проверяются и печатаются отдельным списком, чтобы пробел был виден.
OPISATELNYE_KHVOSTY = ('без расшифровки', 'без перевода', 'как термин уровня', 'как термин')


def granitsy(s):
    """Шаблон поиска целого токена: граница ОБЯЗАТЕЛЬНА с двух сторон."""
    return re.compile(f'(?<!{BUKVA})' + re.escape(s) + f'(?!{BUKVA})', re.IGNORECASE)


# --- чтение замока ------------------------------------------------------------------------
def sobrat_zamok(data, put=()):
    """Рекурсивный сбор записей замока: любое отображение с ключом `zapreshcheno` — запись.

    Возвращает (zapisi, opisatelnye). Запись: {kanon, kanon_formy, zapreshcheno, opredelenie,
    gde}. Обход рекурсивный намеренно: так один и тот же код читает `urovni`,
    `razdely_vne_lestnitsy`, `os`, `terminy` и вложенный `liniya.sudby` — блок, добавленный
    в замок позже остальных и именно поэтому выпадающий из счётов, сделанных руками.
    """
    zapisi, opisatelnye = [], []
    if isinstance(data, dict):
        if 'zapreshcheno' in data:
            formy = [str(data[p]).strip() for p in POLYA_KANONA
                     if data.get(p) not in (None, '')]
            kanon = formy[0] if formy else '(без канона)'
            opred = ' '.join(str(data[p]) for p in POLYA_OPREDELENIYA if data.get(p))
            syrye = data.get('zapreshcheno') or []
            if isinstance(syrye, str):
                syrye = [syrye]
            spisok = []
            for s in syrye:
                s = str(s).strip()
                if not s:
                    continue
                if any(s.lower().endswith(h) for h in OPISATELNYE_KHVOSTY):
                    opisatelnye.append((kanon, s, '.'.join(put)))
                    continue
                spisok.append(s)
            zapisi.append({'kanon': kanon, 'kanon_formy': formy, 'zapreshcheno': spisok,
                           'vsego_v_zamke': len(syrye), 'opredelenie': opred,
                           'gde': '.'.join(put) or '(корень)'})
        for k, v in data.items():
            if k in ('zapreshcheno',) or not isinstance(v, (dict, list)):
                continue
            z, o = sobrat_zamok(v, put + (str(k),))
            zapisi += z
            opisatelnye += o
    elif isinstance(data, list):
        for v in data:
            z, o = sobrat_zamok(v, put)
            zapisi += z
            opisatelnye += o
    return zapisi, opisatelnye


def prochitat_zamok(put):
    try:
        import yaml
    except ImportError:
        raise SystemExit('нет pyyaml — замок не прочитан, сверка не состоялась.\n'
                         'Молчаливый «ноль нарушений» здесь был бы ложью: поставьте pyyaml.')
    with open(put, encoding='utf-8') as fh:
        return sobrat_zamok(yaml.safe_load(fh.read()))


# --- маскирование: что из проверки снимается ----------------------------------------------
def _zateret(text, nachalo, konets):
    """Затереть участок заполнителем, сохранив переводы строк (номера строк не едут)."""
    kusok = ''.join('\n' if ch == '\n' else ZAPOLNITEL for ch in text[nachalo:konets])
    return text[:nachalo] + kusok + text[konets:], konets - nachalo


ISKLYUCHENIYA = (
    # (имя для отчёта, шаблон, номер группы которую затираем — 0 значит всё совпадение)
    ('фронтматтер YAML', re.compile(r'\A---\n.*?\n---[ \t]*(?:\n|\Z)', re.S), 0),
    ('блоки кода', re.compile(r'^(?:```|~~~)[^\n]*\n.*?^(?:```|~~~)[^\n]*$', re.M | re.S), 0),
    ('код в строке', re.compile(r'`[^`\n]+`'), 0),
    ('пути и якоря ссылок', re.compile(r'\]\(([^)\n]*)\)'), 1),
    ('ссылки целиком', re.compile(r'<?https?://[^\s<>)]+>?'), 0),
)


def snyat_isklyuchyonnoe(text):
    """Снять с проверки фронтматтер, код, пути ссылок и URL. Возвращает (текст, {имя: символов}).

    Снимается именно СОДЕРЖИМОЕ ссылки, а текст ссылки остаётся под проверкой: строка
    оглавления `- [7.6 Издательский скрининг…](#76-издательский-скрининг…)` обязана давать ОДНО
    попадание (в тексте ссылки), а не два — иначе якорь удваивает счёт самим своим устройством.
    """
    schyot = {}
    for imya, shablon, gruppa in ISKLYUCHENIYA:
        # ОДИН проход finditer, замены справа налево. Повторный search по уже затёртому
        # тексту здесь зацикливается насмерть: `\]\(([^)\n]*)\)` снова совпадает со своим
        # же заполнителем. Поймано первым прогоном — цена «пока не найдётся» на маскировании.
        spany = []
        for m in shablon.finditer(text):
            a, b = m.span(gruppa)
            if a == b:
                a, b = m.span(0)
            spany.append((a, b))
        vsego = 0
        for a, b in sorted(spany, reverse=True):
            text, n = _zateret(text, a, b)
            vsego += n
        schyot[imya] = vsego
    return text, schyot


def zamaskirovat_kanon(text, zapisi):
    """Вырезать из текста все канонические формы — от длинных к коротким. Это механизм (1).

    Длинные вперёд обязательно: иначе короткое имя уровня («Анализ данных») съест часть полного
    («Анализ данных и детекция сигнала»), и запрещённая «детекция сигнала» останется торчать
    из правильно написанного канона.
    """
    formy = sorted({f for z in zapisi for f in z['kanon_formy'] if f},
                   key=lambda s: (-len(s), s))
    vsego = 0
    for f in formy:
        spany = [m.span() for m in granitsy(f).finditer(text)]
        for a, b in sorted(spany, reverse=True):
            text, _ = _zateret(text, a, b)
            vsego += 1
    return text, vsego


# --- разбор попадания ----------------------------------------------------------------------
RE_ZAGOLOVOK = re.compile(r'^\s{0,3}#{1,6}\s')
RE_OGLAVLENIE = re.compile(r'^\s*(?:[-*+]|\d+\.)\s*\[')
RE_MARKER_KADRA = re.compile(r'^\s*\[\s*кадр', re.IGNORECASE)


def pozitsiya(stroka):
    """Где стоит попадание. Признак позиционный: разбирается строка, не смысл."""
    if RE_ZAGOLOVOK.match(stroka):
        return 'заголовок'
    if RE_OGLAVLENIE.match(stroka):
        return 'оглавление'
    if RE_MARKER_KADRA.match(stroka):
        return 'маркер кадра'
    return 'проза'


def odnoslovnyy(syn):
    return not re.search(r'\s', syn.strip())


def latinskiy(syn):
    return bool(re.search(r'[A-Za-z]', syn)) and not re.search(r'[Ѐ-ӿ]', syn)


def eto_narushenie(syn, poz):
    """Форма решает, смысл — нет. См. блок «ЧТО СЧИТАЕТСЯ НАРУШЕНИЕМ» в начале файла."""
    if not odnoslovnyy(syn) or latinskiy(syn):
        return True
    return poz != 'проза'


def kontekst(text, a, b):
    levo = text[max(0, a - KONTEKST):a].replace('\n', ' ')
    pravo = text[b:b + KONTEKST].replace('\n', ' ')
    return re.sub(r'\s+', ' ', f'…{levo}[{text[a:b]}]{pravo}…')


# --- сверка --------------------------------------------------------------------------------
def sverit_fayl(imya, text, zapisi):
    """Попадания в одном файле. Порядок обязателен: сначала снять исключённое, потом
    замаскировать канон, и только потом искать запрещённое."""
    stroki = text.split('\n')
    chistyy, isklyucheno = snyat_isklyuchyonnoe(text)
    chistyy, kanonov = zamaskirovat_kanon(chistyy, zapisi)
    syrye = []
    for z in zapisi:
        for syn in z['zapreshcheno']:
            for m in granitsy(syn).finditer(chistyy):
                a, b = m.span()
                nomer = text.count('\n', 0, a)
                poz = pozitsiya(stroki[nomer] if nomer < len(stroki) else '')
                syrye.append({
                    'fayl': imya, 'stroka': nomer + 1, 'kak': text[a:b], 'sinonim': syn,
                    'kanon': z['kanon'], 'gde_v_zamke': z['gde'], 'pozitsiya': poz,
                    'kontekst': kontekst(text, a, b), 'a': a, 'b': b,
                    'narushenie': eto_narushenie(syn, poz),
                })

    # Вложенные попадания — ОДИН дефект, не два. Короткий запрещённый синоним часто лежит
    # внутри длинного запрещённого синонима того же канона: «Анализ» внутри «Анализ и
    # детекция». Без этого шага одно место текста идёт и в нарушения (по длинному), и в
    # контекст (по короткому) — и счёт перестаёт сходиться с числом мест, которые надо
    # править. Поймано самотестом, случай 2: ровно тот класс, который программа и ловит.
    popadaniya = []
    for p in sorted(syrye, key=lambda p: (p['a'] - p['b'], p['a'])):
        if any(q['a'] <= p['a'] and p['b'] <= q['b'] for q in popadaniya):
            continue
        popadaniya.append(p)
    popadaniya.sort(key=lambda p: (p['stroka'], p['a']))
    return popadaniya, isklyucheno, kanonov


def sverit(fayly, zapisi):
    """fayly — {имя: текст}. Отчёт словарём; печать отдельно, чтобы самотест сличал числа."""
    vse, isklyucheno, kanonov = [], {}, 0
    for imya, text in fayly.items():
        p, isk, k = sverit_fayl(imya, text, zapisi)
        vse += p
        for kl, v in isk.items():
            isklyucheno[kl] = isklyucheno.get(kl, 0) + v
        kanonov += k
    return {
        'narusheniya': [p for p in vse if p['narushenie']],
        'kontekst': [p for p in vse if not p['narushenie']],
        'isklyucheno': isklyucheno, 'zamaskirovano_kanonov': kanonov,
        'sinonimov': sum(len(z['zapreshcheno']) for z in zapisi),
        'sinonimov_v_zamke': sum(z['vsego_v_zamke'] for z in zapisi),
        'zapisey': len(zapisi),
    }


def protivorechiya_zamka(zapisi):
    """Синоним, стоящий в СОБСТВЕННОМ определении своего канона: замок противоречит сам себе.

    Проверка формальная, без догадок, и она объясняет целый класс попаданий: глава, добросовестно
    выдающая определение термина строкой при первом появлении, обязана произнести запрещённую
    формулировку, потому что она же стоит в определении. Это дефект ЗАМОКА, не главы.
    """
    out = []
    for z in zapisi:
        if not z['opredelenie']:
            continue
        for syn in z['zapreshcheno']:
            if granitsy(syn).search(z['opredelenie']):
                out.append((z['kanon'], syn))
    return out


# --- печать --------------------------------------------------------------------------------
def tablitsa(nazvanie, popadaniya, poyasnenie=''):
    print(f'{nazvanie} — {len(popadaniya)}')
    if poyasnenie:
        print(f'  {poyasnenie}')
    if not popadaniya:
        print('  ни одного')
        return
    for p in popadaniya:
        print(f'  {p["fayl"]}:{p["stroka"]}  «{p["kak"]}»  ({p["pozitsiya"]})'
              f'  канон: «{p["kanon"]}»  [{p["gde_v_zamke"]}]')
        print(f'      {p["kontekst"]}')


CHEGO_NE_LOVIT = [
    'СЛОВОФОРМЫ. Сличение дословное, морфологии нет: «не проверено», «устоял», '
    '«непроверенной» НЕ найдутся по записям «не проверена», «устояла», «непроверенная». '
    'Замок хранит одну форму — программа ищет её одну.',
    'СМЫСЛ ОДНОСЛОВНОГО СИНОНИМА. «Синтез» как имя раздела и «ручной синтез» как химию '
    'различить нельзя — это и есть раздел «требует чтения контекста». Его читает человек.',
    'ПЕРЕСКАЗ БЕЗ СЛОВА. Дрейф предмета своими словами («проверяющая сторона» вместо '
    '«верификатор») не ловится ничем, кроме чтения.',
    'СИНОНИМ, ПРИЖАТЫЙ К КАНОНУ. Маскирование канона съедает участок текста целиком: '
    'запрещённое слово, стоящее ВНУТРИ правильно написанной канонической формы, пропадёт '
    'вместе с ней. Цена механизма (1), заплаченная сознательно.',
    'ОПИСАТЕЛЬНЫЕ ЗАПИСИ ЗАМОКА («IDP без расшифровки») — условие, а не строка; '
    'печатаются списком, программой не проверяются.',
    'СТРОКА ОГЛАВЛЕНИЯ — ПРОИЗВОДНОЕ. Попадание в оглавлении повторяет заголовок: '
    'починка заголовка снимает оба, и считать их за два дефекта нельзя.',
    'ТОЛЬКО ГЛАВА. Дека, заметки и подписи внутри схем этой программой не проверяются, '
    'а дрейф предмета живёт и там (цена прошлых кругов — правка по всем артефактам).',
]


def napechatat(o, zapisi, opisatelnye):
    print(f'ЗАМОК: записей {o["zapisey"]}, запрещённых синонимов в файле {o["sinonimov_v_zamke"]},'
          f' проверяется дословно {o["sinonimov"]}'
          f' (описательных записей {o["sinonimov_v_zamke"] - o["sinonimov"]})')
    print(f'СНЯТО С ПРОВЕРКИ (символов): '
          + ', '.join(f'{k} {v}' for k, v in o['isklyucheno'].items()))
    print(f'ЗАМАСКИРОВАНО КАНОНИЧЕСКИХ ФОРМ: {o["zamaskirovano_kanonov"]} вхождений '
          f'— это и есть механизм (1), 29 из 45 ложных срабатываний замера\n')

    tablitsa('НАРУШЕНИЯ', o['narusheniya'],
             'многословный синоним, латиница, либо однословный в позиции имени '
             '(заголовок / оглавление / маркер кадра)')
    print()
    tablitsa('ТРЕБУЕТ ЧТЕНИЯ КОНТЕКСТА', o['kontekst'],
             'однословный синоним в прозе: имя раздела или обычное слово языка — '
             'различает только человек. НАРУШЕНИЯМИ НЕ СЧИТАЮТСЯ, на код возврата не влияют')
    print()

    if opisatelnye:
        print(f'ОПИСАТЕЛЬНЫЕ ЗАПИСИ ЗАМОКА, НЕ ПРОВЕРЯЮТСЯ ПРОГРАММОЙ — {len(opisatelnye)}')
        print('  запись задаёт УСЛОВИЕ, а не строку для поиска; проверяется чтением')
        for kanon, syn, gde in opisatelnye:
            print(f'  «{syn}»  (канон «{kanon}», {gde})')
        print()

    prot = protivorechiya_zamka(zapisi)
    if prot:
        print(f'ЗАМОК ПРОТИВОРЕЧИТ САМ СЕБЕ — {len(prot)}')
        print('  синоним запрещён и при этом стоит в определении своего же канона: глава, '
              'добросовестно\n  выдающая определение строкой, обязана его произнести. '
              'Правится ЗАМОК, не глава.')
        for kanon, syn in prot:
            print(f'  «{syn}» — в определении канона «{kanon}»')
        print()

    print('ЧЕГО ЭТА ПРОВЕРКА НЕ ЛОВИТ:')
    for s in CHEGO_NE_LOVIT:
        print(f'  - {s}')
    print()

    if o['narusheniya']:
        print(f'ВЕРДИКТ: нарушений {len(o["narusheniya"])}; '
              f'требует чтения контекста {len(o["kontekst"])}')
        return 1
    print(f'ВЕРДИКТ: нарушений нет; требует чтения контекста {len(o["kontekst"])} '
          f'— прочитать прежде, чем называть главу чистой')
    return 0


# --- самотест ------------------------------------------------------------------------------
# Случаи с заранее известным ответом. Каждый куплен настоящей ошибкой этого проекта.
def _sluchai():
    AND = {'korotkoe': 'Анализ данных', 'polnoe': 'Анализ данных и детекция сигнала',
           'zapreshcheno': ['Анализ и детекция', 'Анализ', 'детекция сигнала']}
    VERIF = {'kanon': 'верификатор',
             'zapreshcheno': ['проверяющий', 'роль', 'контролёр']}
    SKRIN = {'kanon': 'редакционный скрининг',
             'zapreshcheno': ['издательский скрининг', 'препроверка']}
    SBORKA = {'kanon': 'Сборка', 'zapreshcheno': ['Синтез', 'Выводы']}
    return [
        # 1. Механизм (1): синоним — подстрока своего канона, в тексте стоит ТОЛЬКО канон.
        ('канон написан правильно — синоним внутри него не нарушение',
         {'urovni': [AND]},
         'Раздел про Анализ данных и детекция сигнала идёт третьим.\n',
         {'n': 0, 'k': 0}),
        # 2. Тот же синоним сам по себе — настоящее нарушение (проверка умеет находить).
        ('тот же синоним самостоятельно — нарушение',
         {'urovni': [AND]},
         'Здесь работает Анализ и детекция как имя уровня.\n',
         {'n': 1, 'k': 0}),
        # 3. Односторонний якорь: «роль» внутри «контроля». Замерено пять ложных в этом проекте.
        ('границы с двух сторон: «роль» не находится в «контроля»',
         {'os': [VERIF]},
         'Вопрос контроля и самоконтроля решается до опыта.\n',
         {'n': 0, 'k': 0}),
        # 4. Защита от ложного нуля, которым страдал grep -P по кириллице.
        ('кириллица вообще находится — ненулевой счёт на настоящем нарушении',
         {'os': [VERIF]},
         'Этот проверяющий смотрит заявку после опыта.\n',
         {'n': 0, 'k': 1, 'vsego': 1}),
        # 5. Многословный синоним — нарушение даже в прозе.
        ('многословный синоним в прозе — нарушение',
         {'terminy': [SKRIN]},
         'Издательский скрининг просеивает рукописи до рецензирования.\n',
         {'n': 1, 'k': 0}),
        # 6. Механизм (2): однословный синоним в прозе — в контекст, НЕ в нарушения.
        ('однословный синоним в прозе — требует чтения контекста',
         {'razdely': [SBORKA]},
         'Ручной синтез занял у аспиранта четыре месяца.\n',
         {'n': 0, 'k': 1}),
        # 7. Фронтматтер с проверки снят.
        ('нарушение во фронтматтере не считается',
         {'terminy': [SKRIN]},
         '---\ntitle: "Издательский скрининг"\n---\n\nТекст без нарушений.\n',
         {'n': 0, 'k': 0}),
        # 8. Блок кода с проверки снят.
        ('нарушение в блоке кода не считается',
         {'terminy': [SKRIN]},
         'Текст.\n\n```yaml\nимя: Издательский скрининг\n```\n\nЕщё текст.\n',
         {'n': 0, 'k': 0}),
        # 9. Регистр не решает: заглавная и строчная находятся одинаково.
        ('регистр не влияет на находимость',
         {'terminy': [SKRIN]},
         'Издательский скрининг здесь, и издательский скрининг тоже здесь.\n',
         {'n': 2, 'k': 0}),
        # 10. Пустой замок — честное сообщение, а не тихий успех.
        ('пустой замок: ноль нарушений и ноль записей, честно',
         {},
         'Любой текст, Издательский скрининг и Синтез.\n',
         {'n': 0, 'k': 0, 'zapisey': 0}),
        # 11. Якорь ссылки с проверки снят, текст ссылки — нет: строка оглавления даёт ОДНО.
        ('строка оглавления даёт одно попадание, а не два',
         {'terminy': [SKRIN]},
         '- [7.6 Издательский скрининг и прочее](#76-издательский-скрининг-и-прочее)\n',
         {'n': 1, 'k': 0}),
        # 12. Однословный синоним В ЗАГОЛОВКЕ стоит именем — это нарушение по позиции.
        ('однословный синоним в заголовке — нарушение по позиции',
         {'razdely': [SBORKA]},
         '## Синтез\n\nтело раздела\n',
         {'n': 1, 'k': 0}),
        # 13. Вложенный блок замока (liniya.sudby) собирается тем же обходом — иначе он
        #     выпадает из счёта, как выпал из счёта «84 синонима» в брифе главы.
        ('вложенный блок замока собирается рекурсивно',
         {'liniya': {'sudby': [{'kanon': 'пережила',
                                'zapreshcheno': ['устояла', 'не подтвердилась']}]}},
         'Заявка не подтвердилась на независимой проверке.\n',
         {'n': 1, 'k': 0, 'zapisey': 1}),
        # 14. Описательная запись замока — не строка для поиска; в счёт дословных не идёт.
        ('описательная запись не проверяется дословно',
         {'terminy': [{'kanon': 'разупорядоченные белки',
                       'zapreshcheno': ['IDP без расшифровки', 'неупорядоченные белки']}]},
         'Здесь IDP без расшифровки и ничего больше.\n',
         {'n': 0, 'k': 0, 'doslovno': 1}),
    ]


def selftest():
    plokhikh, sluchai = 0, _sluchai()
    for imya, zamok, text, ozhid in sluchai:
        zapisi, _opis = sobrat_zamok(zamok)
        o = sverit({'proba.md': text}, zapisi)
        fakt = {'n': len(o['narusheniya']), 'k': len(o['kontekst'])}
        if 'vsego' in ozhid:
            fakt['vsego'] = fakt['n'] + fakt['k']
        if 'zapisey' in ozhid:
            fakt['zapisey'] = o['zapisey']
        if 'doslovno' in ozhid:
            fakt['doslovno'] = o['sinonimov']
        ok = all(fakt[k] == v for k, v in ozhid.items())
        plokhikh += 0 if ok else 1
        print(f'{"ок  " if ok else "СБОЙ"} {imya}: ожидалось {ozhid}, получено '
              f'{ {k: fakt[k] for k in ozhid} }')
    if plokhikh:
        print(f'\nсамотест НЕ пройден: {plokhikh} из {len(sluchai)}. '
              f'Вердикт этой программой не выносится, печатать его нельзя.')
        return 1
    print(f'\nсамотест пройден: {len(sluchai)} из {len(sluchai)} — проверка умеет находить '
          f'и умеет не кричать на канон.')
    return 0


# --- запуск --------------------------------------------------------------------------------
def chast(imya):
    """Номер части по имени файла: chapter.md → 1, chapter-part3.md → 3, иначе None."""
    if imya == 'chapter.md':
        return 1
    m = re.fullmatch(r'chapter-part(\d+)\.md', imya)
    return int(m.group(1)) if m else None


def sobrat_fayly(target):
    if os.path.isfile(target):
        with open(target, encoding='utf-8') as fh:
            return {os.path.basename(target): fh.read()}, []
    fayly, propushcheno = {}, []
    for p in sorted(glob.glob(os.path.join(target, 'chapter*.md'))):
        imya = os.path.basename(p)
        if chast(imya) is None:
            propushcheno.append(imya)
            continue
        with open(p, encoding='utf-8') as fh:
            fayly[imya] = fh.read()
    return {n: fayly[n] for n in sorted(fayly, key=lambda n: chast(n))}, propushcheno


def main():
    ap = argparse.ArgumentParser(
        description='Сверка главы лекции с замком терминов (glossary.yaml): запрещённые '
                    'синонимы без крика на правильно написанный канон.')
    ap.add_argument('target', nargs='?', help='каталог главы (chapter*.md в нём) либо файл')
    ap.add_argument('--zamok', help='путь к glossary.yaml; по умолчанию — рядом с целью')
    ap.add_argument('--selftest', action='store_true',
                    help='случаи с заранее известным ответом')
    a = ap.parse_args()

    if a.selftest:
        return selftest()
    if not a.target:
        ap.error('укажите каталог главы или файл (либо --selftest)')

    # Самотест ПЕРЕД сверкой: вердикт непроверенной проверки не значит ничего.
    if selftest() != 0:
        return 3
    print()

    kat = a.target if os.path.isdir(a.target) else os.path.dirname(os.path.abspath(a.target))
    zamok_put = a.zamok or os.path.join(kat, 'glossary.yaml')
    if not os.path.isfile(zamok_put):
        print(f'замок не найден: {zamok_put}\nСверять не с чем — «ноль нарушений» здесь был бы '
              f'ложью.', file=sys.stderr)
        return 2
    zapisi, opisatelnye = prochitat_zamok(zamok_put)

    fayly, propushcheno = sobrat_fayly(a.target)
    if not fayly:
        print(f'в {a.target} не найдено ни одного chapter*.md', file=sys.stderr)
        return 2

    print(f'глава: {a.target}  ({len(fayly)} файл(ов): {", ".join(fayly)})')
    print(f'замок: {zamok_put}')
    sys.stdout.flush()
    if propushcheno:
        print(f'ВНИМАНИЕ: имя не разобралось в номер части, файл НЕ проверен: '
              f'{", ".join(propushcheno)} — молча пропущенный файл выглядит как чистый.',
              file=sys.stderr)
    if not zapisi:
        print('ВНИМАНИЕ: замок пуст — ноль нарушений будет получен по построению, '
              'а не по чистоте главы.', file=sys.stderr)
    print()

    return napechatat(sverit(fayly, zapisi), zapisi, opisatelnye)


if __name__ == '__main__':
    sys.exit(main())
