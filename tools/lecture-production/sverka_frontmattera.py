#!/usr/bin/env python3
"""Сверка фронтматтера главы с фактическим состоянием её файлов.

ЗАЧЕМ, С ЗАМЕРОМ (2026-12-12, круг #382). Фронтматтер `chapter.md` в поле
`strict_in_bloki_chasti_1` называл блок «1.4 Что показала независимая перепроверка MARCO».
Заголовка с таким именем в главе НЕ БЫЛО: там стоял сращённый «1.4 MARCO: 74% против 90% — и
что показала независимая перепроверка». Этого не поймал НИКТО: ни три критика, ни два
независимых прогона счётчика доли, ни оркестратор. Причина проста — сверки фронтматтера с
заголовками не существовало вовсе: `schyot_strict_in.py` сверяет с главой МАНИФЕСТ, а
фронтматтер не сверял ничто.

И эта несверенная строка оказалась ЕДИНСТВЕННОЙ уликой того, что расщепление блока когда-то
было сделано и было отменено, — а отменено оно оказалось ровно там, где сращённый блок целиком
попадал в долю strict-in и завышал её вдвое (21,5% доложены как 31,7%). Сегодня строка была
уликой отменённого расщепления; в следующий раз она будет уликой чего-нибудь дороже.

ЧТО ПРОВЕРЯЕТСЯ

  - ПОЛЯ-СПИСКИ ЗАГОЛОВКОВ (`strict_in_bloki_chasti_1` и любые другие, см. ниже про признак):
    каждый названный заголовок обязан найтись в главе. Четыре исхода, и три из них —
    расхождения:
      · дословно — нормализованная строка совпала с заголовком главы (или совпала без номера,
        если поле номер не пишет: так писать разрешено);
      · НОМЕР ТОТ ЖЕ, ТЕКСТ РАЗОШЁЛСЯ — самый громкий исход, ровно замер выше: раздел с таким
        номером есть, но называется иначе. Так выглядит отменённое (или наоборот не доведённое)
        расщепление блока;
      · ТЕКСТ ТОТ ЖЕ, НОМЕР РАЗОШЁЛСЯ — раздел переномеровали, поле осталось прежним;
      · НЕ НАЙДЕН ВОВСЕ — ни по номеру, ни по тексту.
  - `parts` и `parts_files` — против файлов, которые лежат на диске (в обе стороны: назван
    отсутствующий файл · на диске есть неназванный).
  - `length_words` — числа выдёргиваются из текста поля и сверяются с `count_chapter_words.py`
    (итог и, если в поле есть раскладка через дробь, по частям). Не разобралось — так и
    печатается, «не разобралось», а не молчание.
  - поле с замером доли (`strict_in_self_estimate`) — ИМЕНОВАННЫЕ проценты («глава — 40,5%»,
    «часть 2 31,1%») сверяются с прогоном `schyot_strict_in.py` по манифесту рядом с главой.
    Прочие проценты в поле (порог, оговорки) не сверяются — и это сказано в выводе.
  - ОЖИДАЕМЫЙ СОСТАВ ПОЛЕЙ, НУМЕРОВАННЫХ ПО ЧАСТЯМ (добавлено 2026-12-12, замер ниже): из
    `parts: N` следует, что у каждого такого семейства должны стоять ВСЕ N номеров. Поля
    `strict_in_bloki_chasti_1`…`_N` при `parts: 5` — это пять полей, а не «сколько написали».
    Отсутствующее печатается строкой С ИМЕНЕМ и с указанием, из чего ожидание выведено.
    Номер больше `parts` — расхождение в другую сторону (поле части, которой нет). Самого
    `parts` нет, а поля семейства есть — тоже расхождение: ожидание невыводимо, и сказать это
    строкой обязательно, иначе отсутствующее поле неотличимо от правильно отсутствующего.

ЗАМЕР, КОТОРЫМ КУПЛЕНА ПРОВЕРКА ОЖИДАЕМОГО СОСТАВА (2026-12-12, тот же круг #382). Сторож
честно печатал «ПОЛЕЙ 25 · ПРОВЕРЕНО 5 · НЕ ПРОВЕРЕНО 20» и давал код 0 «расхождений нет» —
при том что во фронтматтере главы 14 стоит `parts: 5` и ровно ОДНО поле семейства,
`strict_in_bloki_chasti_1`. Полей частей 2–5 не существовало вовсе, у части 5 при этом шесть
заявленных в долю блоков. Сторож молчал по той же причине, по какой молчит всякий сторож,
отвечающий про прочтённое подмножество: нет поля — нечего сверять. Отсутствующее поле в список
«не проверено» не попадало тоже — туда попадают имена, которые во фронтматтере ЕСТЬ.

ПРИЗНАК «ЭТО СПИСОК ЗАГОЛОВКОВ» — ДВА ЯВНЫХ, НЕ НА ГЛАЗ: имя поля содержит `bloki`/`zagolovk`,
ЛИБО каждый элемент списка начинается с номера раздела. Не подошло ни одно — поле идёт в «не
проверено», а не считается чистым.

ПРИЗНАК «ЭТО ПОЛЕ СЕМЕЙСТВА, НУМЕРОВАННОГО ПО ЧАСТЯМ» — тоже явный: в имени стоит
`chast…`/`part…` и сразу за ним число (`strict_in_bloki_chasti_1`,
`terminy_chasti_1_vne_zamka`). Шаблон семейства — имя с номером, заменённым на `{N}`. Число в
имени — единственный признак; `parts`, `parts_files`, `length_words` семействами не считаются.

ЧЕГО ЭТА ПРОВЕРКА НЕ ЛОВИТ: сторож видит отсутствие поля из ОЖИДАЕМОГО состава, но НЕ видит
отсутствия поля, которого никто не объявил ожидаемым. Состав выводится только из `parts`, и
только для семейств, привязанных номером к части: семейство, у которого во фронтматтере нет ни
одного поля, в ожидание не попадает вовсе (ожидать нечего — шаблон неизвестен), и поле, не
нумерованное по части (`glossary_zamok`, `slide_map`, любое будущее), отсутствуя, не заметно
ничем. Ожидаемый состав по номерам частей — не весь ожидаемый состав фронтматтера.

НЕСУЩЕЕ ТРЕБОВАНИЕ: ПОЛЕ, КОТОРОЕ ПРОГРАММА НЕ УМЕЕТ ПРОВЕРИТЬ, ПЕЧАТАЕТСЯ ОТДЕЛЬНЫМ СПИСКОМ
«НЕ ПРОВЕРЕНО» — числом и поимённо. Молчание про непроверенное поле есть ровно тот дефект,
который программа заводится ловить: «расхождений нет» по трём полям из двадцати четырёх и
«расхождений нет» по главе — разные утверждения, и снаружи они обязаны отличаться.

ЗАПУСК

    python3 tools/lecture-production/sverka_frontmattera.py --selftest
    python3 tools/lecture-production/sverka_frontmattera.py library/lectures/lec-15
    python3 tools/lecture-production/sverka_frontmattera.py library/lectures/lec-15/chapter.md

КОДЫ ВОЗВРАТА: 0 — расхождений нет; 1 — расхождения есть; 2 — ОТКАЗ (нет фронтматтера либо на
входе нет ни одной части главы); 3 — самотест не прошёл.

Самотест гоняется ПЕРЕД каждой сверкой и при провале отказывается выносить вердикт — правило
формы, унаследованное от `scan_visible_layer.py` и соседних сторожей: проверка, показавшая
ноль, не значит ничего, пока не доказано, что она умеет находить.

Записано по #382.
"""
import argparse, glob, importlib.util, os, re, sys

_HERE = os.path.dirname(os.path.abspath(__file__))


def _zagruzit(imya_fayla, imya_modulya):
    """Импорт соседнего инструмента как модуля: разбор заголовков, счёт слов и счёт доли
    здесь НЕ переписываются. Две реализации одного счёта в этом проекте уже расходились."""
    put = os.path.join(_HERE, imya_fayla)
    spec = importlib.util.spec_from_file_location(imya_modulya, put)
    if spec is None or spec.loader is None:
        raise SystemExit(f'не найден сосед: {put} — сверка без него не делается')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SI = _zagruzit('schyot_strict_in.py', 'schyot_strict_in')
CW = SI.CW
normalizovat = SI.normalizovat          # стабильный вид заголовка — один на оба сторожа
zagolovki = SI.zagolovki                # разбор заголовков — тот же, что у счёта доли
part_of = SI.part_of                    # номер части по имени файла — из счётчика слов
count_text = CW.count_text

FM = re.compile(r'\A---\n(.*?)\n---\n', re.S)
NOMER = re.compile(r'^\s*§?\s*(\d+(?:\.\d+)*)[.)]?\s+')
IMYA_ZAGOLOVKOV = re.compile(r'bloki|zagolovk', re.I)
CHISLO = re.compile(r'\d[\d   ]*\d|\d')
DROB = re.compile(r'\d[\d   ]*\d(?:\s*/\s*\d[\d   ]*\d)+')
PCT_CHAST = re.compile(r'част[ьи]\s*(\d+)\s*[—–-]?\s*(\d+[.,]\d+)\s*%')
PCT_GLAVA = re.compile(r'глав[аы]\s*[—–-]?\s*(\d+[.,]\d+)\s*%')

PROVERYAEMYE = ('parts', 'parts_files', 'length_words', 'strict_in_self_estimate')

# Семейство полей, нумерованных по частям: `chast…`/`part…` и сразу за ним число.
SEM_CHAST = re.compile(r'(?:chast|part)[a-z]*[_-]?(\d+)', re.I)

ROD_NET_POLYA = 'ПОЛЯ ИЗ ОЖИДАЕМОГО СОСТАВА НЕТ ВОВСЕ'
ROD_LISHNEE = 'ПОЛЕ НАЗВАНО ДЛЯ ЧАСТИ, КОТОРОЙ НЕТ'
ROD_NEVYVODIM = 'ОЖИДАЕМЫЙ СОСТАВ НЕВЫВОДИМ (НЕТ `parts`)'


# --- изъятия из ожидания по частям ---------------------------------------------------------
# Семейство, у которого ЖИВОЙ источник лежит не в паспорте. Механическое ожидание «частей N,
# значит и полей N» для такого семейства требует ЗАВЕСТИ КОПИЮ живого источника в паспорт — то
# есть установить ровно ту неисправность, которую этот сторож и ловит: копия числа устаревает,
# а паспорт продолжает её утверждать (замерено 13.12.2026: `length_words` отставал на 2 042
# слова два круга правок). Поэтому ожидание снимается, и снимается ПОИМЁННО, с причиной.
#
# ИЗЪЯТИЕ ПЕЧАТАЕТСЯ В ВЫВОДЕ, а не только живёт здесь. Изъятие, видимое лишь в исходнике
# сторожа, — зеркало дефекта, который стоил этому кругу 16 ложных попаданий: объявление,
# сделанное в паспорте и невидимое сторожу, объявлением не является. Обратное верно так же.
IZYATIYA_IZ_OZHIDANIYA = {
    'strict_in_bloki_chasti_{N}': (
        'живой поимённый список взятых блоков по ВСЕМ частям лежит в strict-in-manifest.yaml, '
        'который читает программа счёта доли; копия его в паспорте задрейфовала бы так же, как '
        'дрейфовал length_words. Поле части 1 оставлено записью СОБЫТИЯ (расщепление §1.4), '
        'а не образцом для остальных'),
}


# --- фронтматтер --------------------------------------------------------------------------
def razobrat_frontmatter(text):
    """Поля фронтматтера в порядке объявления, либо None, если фронтматтера нет.

    None — это ОТКАЗ, а не «чисто»: сверять нечего, и сказать «расхождений нет» здесь было бы
    ложью того же рода, что ноль непроверенной проверки.
    """
    m = FM.match(text)
    if not m:
        return None
    try:
        import yaml
    except ImportError:
        return _razobrat_prosto(m.group(1))
    try:
        d = yaml.safe_load(m.group(1))
    except Exception:
        return _razobrat_prosto(m.group(1))
    return d if isinstance(d, dict) and d else None


def _razobrat_prosto(text):
    """Разбор без pyyaml: `ключ: значение`, поток `[a, b]`, список строками `- элемент`.
    Внешних зависимостей у курса нет, и сторож не имеет права молчать из-за их отсутствия."""
    polya, kluch = {}, None
    for raw in text.split('\n'):
        if not raw.strip() or raw.lstrip().startswith('#'):
            continue
        if raw.lstrip().startswith('- ') and kluch is not None:
            polya.setdefault(kluch, [])
            if isinstance(polya[kluch], list):
                polya[kluch].append(_snyat(raw.lstrip()[2:]))
            continue
        if ':' not in raw:
            continue
        k, _, v = raw.partition(':')
        k, v = k.strip(), v.strip()
        kluch = k
        if v == '':
            polya[k] = []
        elif v.startswith('[') and v.endswith(']'):
            polya[k] = [_snyat(x) for x in v[1:-1].split(',') if x.strip()]
        else:
            polya[k] = _snyat(v)
    return polya or None


def _snyat(s):
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in '"\'':
        return s[1:-1]
    return s


def semeystvo_po_chasti(imya):
    """('шаблон с {N}', номер части) — если имя поля нумеровано по части; иначе None.

    `strict_in_bloki_chasti_1` → ('strict_in_bloki_chasti_{N}', 1)
    `terminy_chasti_1_vne_zamka` → ('terminy_chasti_{N}_vne_zamka', 1)
    `parts` / `parts_files` / `length_words` → None (числа в имени нет).

    Номер читается ИЗ ИМЕНИ, а не задан константой: про «5» программа ничего не знает, пять
    берётся из `parts` того же фронтматтера.
    """
    m = SEM_CHAST.search(str(imya))
    if not m:
        return None
    a, b = m.span(1)
    return f'{imya[:a]}{{N}}{imya[b:]}', int(m.group(1))


def sverit_sostav(polya):
    """(описание состава, расхождения) — ожидаемый состав полей по частям против фактического.

    Ожидание выводится ИЗ САМОГО фронтматтера: `parts: N` означает, что у каждого семейства,
    нумерованного по частям, должны стоять все N номеров. Отсутствующее поле — расхождение, а
    не «не проверено»: в «не проверено» попадают имена, которые во фронтматтере ЕСТЬ, и
    отсутствующее не попало бы ни в один список вовсе (ровно замер в докстринге модуля).
    """
    semeystva = {}
    for imya in polya:
        r = semeystvo_po_chasti(imya)
        if not r:
            continue
        shablon, nmr = r
        semeystva.setdefault(shablon, {})[nmr] = imya
    sostav = {'semeystva': {k: dict(sorted(v.items())) for k, v in sorted(semeystva.items())},
              'parts': None, 'ozhidalos': 0, 'nashlos': 0, 'prichina': None,
              'izyatye': {}}
    rash = []

    if not semeystva:
        sostav['prichina'] = ('семейств полей, нумерованных по частям, во фронтматтере нет — '
                              'ожидать нечего, состав не выводился')
        return sostav, rash

    nd = chisla(polya['parts']) if 'parts' in polya else []
    if not nd:
        imena = sorted(i for v in semeystva.values() for i in v.values())
        sostav['nashlos'] = len(imena)
        sostav['prichina'] = ('поля `parts` нет (или число из него не разобралось) — из чего '
                              'выводить ожидаемый состав, неизвестно')
        rash.append({'rod': ROD_NEVYVODIM, 'pole': 'parts', 'stroki': [
            f'поля семейства во фронтматтере есть: {", ".join(imena)}',
            'а поля `parts` нет (или число из него не разобралось): сколько номеров ожидать — '
            'вывести не из чего',
            'это расхождение, а не «не проверено»: без `parts` отсутствующее поле части '
            'неотличимо от правильно отсутствующего',
        ]})
        return sostav, rash

    n = nd[0]
    sostav['parts'] = n
    # Изъятые семейства в ожидание НЕ входят — ни числом, ни перечнем имён. Считать их в
    # «ожидалось» и тут же не требовать значило бы печатать недостачу, которой нет.
    izyatye = {sh: IZYATIYA_IZ_OZHIDANIYA[sh] for sh in sostav['semeystva']
               if sh in IZYATIYA_IZ_OZHIDANIYA}
    sostav['izyatye'] = izyatye
    sostav['ozhidalos'] = n * (len(semeystva) - len(izyatye))
    for shablon, nayden in sostav['semeystva'].items():
        # Изъятие снимает ТОЛЬКО ожидание «частей N — значит и полей N». Проверка «поле
        # названо для части, которой нет» остаётся: объявить `…chasti_9` при пяти частях
        # неверно независимо от того, откуда берётся живой список. Поймано собственным
        # самотестом этого сторожа — первая правка изымала и её тоже.
        # Изъятое семейство не идёт НИ в «ожидалось», НИ в «нашлось»: иначе второе число
        # надувается тем, чего никто не требовал. Оно печатается отдельной строкой с причиной.
        for i in ([] if shablon in izyatye else range(1, n + 1)):
            if i in nayden:
                sostav['nashlos'] += 1
                continue
            imya = shablon.replace('{N}', str(i))
            rash.append({'rod': ROD_NET_POLYA, 'pole': imya, 'stroki': [
                f'ожидалось поле: {imya}',
                f'ожидание выведено из `parts: {n}` — частей {n}, значит и полей {shablon} '
                f'должно быть {n}; есть номера: '
                f'{", ".join(str(k) for k in sorted(nayden)) or "ни одного"}',
                'во фронтматтере этого поля нет вовсе — сверять нечего, и молчание про него '
                'чистотой не является',
            ]})
        for i, imya in nayden.items():
            if i < 1 or i > n:
                rash.append({'rod': ROD_LISHNEE, 'pole': imya, 'stroki': [
                    f'во фронтматтере: {imya} — поле части {i}',
                    f'а частей по `parts`: {n} — поле названо для части, которой нет',
                ]})
    return sostav, rash


def eto_spisok_zagolovkov(imya, znachenie):
    """Поле — список заголовков главы? Два явных признака, см. докстринг модуля."""
    if not isinstance(znachenie, list) or not znachenie:
        return False
    if not all(isinstance(x, str) and x.strip() for x in znachenie):
        return False
    if IMYA_ZAGOLOVKOV.search(imya):
        return True
    return all(NOMER.match(x) for x in znachenie)


# --- сличение заголовков ------------------------------------------------------------------
def _nomer(s):
    m = NOMER.match(s)
    return m.group(1) if m else None


def _bez_nomera(s):
    return NOMER.sub('', s, count=1).strip()


def sverit_zagolovok(stroka, zag_po_faylam):
    """(исход, попадания) для одной строки поля.

    исход: 'doslovno' · 'nomer' (номер тот же, текст разошёлся) · 'tekst' (текст тот же,
    номер разошёлся) · 'net'. Попадания — [(файл, заголовок)], чтобы человек видел, с чем
    именно сличали, а не только вердикт.
    """
    n = normalizovat(stroka)
    nomer, bez = _nomer(n), _bez_nomera(n)
    tochno, po_tekstu, po_nomeru = [], [], []
    for fayl, zag in zag_po_faylam.items():
        for _i, _lvl, t in zag:
            nt = normalizovat(t)
            if nt == n:
                tochno.append((fayl, t))
            elif _bez_nomera(nt) == bez:
                po_tekstu.append((fayl, t))
            elif nomer and _nomer(nt) == nomer:
                po_nomeru.append((fayl, t))
    if tochno:
        return 'doslovno', tochno
    if po_tekstu and nomer is None:
        # Поле пишет заголовок без номера — так писать разрешено, расхождения тут нет.
        return 'doslovno', po_tekstu
    if po_nomeru:
        return 'nomer', po_nomeru + po_tekstu
    if po_tekstu:
        return 'tekst', po_tekstu
    return 'net', []


# --- числа из поля ------------------------------------------------------------------------
def _int(s):
    return int(re.sub(r'[\s  ]', '', s))


def chisla(s):
    return [_int(m.group(0)) for m in CHISLO.finditer(str(s))]


def _pct(s):
    return float(str(s).replace(',', '.'))


# --- сверка -------------------------------------------------------------------------------
def sverit(polya, zag_po_faylam, imena_na_diske,
           slov_vsego=None, slov_po_faylam=None, dolya=None):
    """Отчёт сверки. Чистая функция: все факты о диске и прогонах — аргументами.

    `dolya` — отчёт `schyot_strict_in.schyot` либо None, если прогнать его не удалось
    (нет манифеста): тогда поле замера доли уходит в «не проверено», а не в «чисто».
    `imena_na_diske`/`slov_vsego`/`slov_po_faylam` равны None, когда на входе ОДНА часть
    главы: поля про всю главу тогда тоже уходят в «не проверено».
    """
    rash, isxody, proverennye, ne_proverennye = [], [], [], []

    def ne_proveryaem(imya, prichina):
        ne_proverennye.append((imya, prichina))

    for imya, znach in polya.items():
        if eto_spisok_zagolovkov(imya, znach):
            proverennye.append(imya)
            for stroka in znach:
                ishod, pop = sverit_zagolovok(stroka, zag_po_faylam)
                isxody.append((imya, stroka, ishod, pop))
                if ishod == 'nomer':
                    rash.append({
                        'rod': 'НОМЕР ТОТ ЖЕ, ТЕКСТ ЗАГОЛОВКА РАЗОШЁЛСЯ',
                        'pole': imya,
                        'stroki': [f'во фронтматтере: {stroka}'] +
                                  [f'в главе ({f}): {t}' for f, t in pop[:3]] +
                                  ['раздел с этим номером есть, но называется иначе — так '
                                   'выглядит отменённое или недоведённое расщепление блока'],
                    })
                elif ishod == 'tekst':
                    rash.append({
                        'rod': 'ТЕКСТ ТОТ ЖЕ, НОМЕР РАЗОШЁЛСЯ',
                        'pole': imya,
                        'stroki': [f'во фронтматтере: {stroka}'] +
                                  [f'в главе ({f}): {t}' for f, t in pop[:3]] +
                                  ['раздел переномерован, поле осталось прежним'],
                    })
                elif ishod == 'net':
                    rash.append({
                        'rod': 'ЗАГОЛОВКА НЕТ В ГЛАВЕ ВОВСЕ',
                        'pole': imya,
                        'stroki': [f'во фронтматтере: {stroka}',
                                   'ни по номеру, ни по тексту в главе не нашлось'],
                    })
            continue

        if imya in ('parts', 'parts_files') and imena_na_diske is None:
            # На входе один файл: поле говорит про ВСЮ главу, сверять его не с чем.
            # Ложное расхождение здесь было бы хуже молчания — поле идёт в «не проверено».
            ne_proveryaem(imya, 'на входе одна часть, а поле — про всю главу: не сверено')
            continue

        if imya == 'parts':
            nd = chisla(znach)
            if not nd:
                ne_proveryaem(imya, 'число частей из поля НЕ РАЗОБРАЛОСЬ')
                continue
            proverennye.append(imya)
            if nd[0] != len(imena_na_diske):
                rash.append({'rod': 'ЧИСЛО ЧАСТЕЙ', 'pole': imya,
                             'stroki': [f'во фронтматтере: {nd[0]}',
                                        f'на диске: {len(imena_na_diske)} '
                                        f'({", ".join(imena_na_diske) or "ни одного"})']})
            continue

        if imya == 'parts_files':
            proverennye.append(imya)
            nazvany = [str(x) for x in znach] if isinstance(znach, list) else [str(znach)]
            for f in nazvany:
                if f not in imena_na_diske:
                    rash.append({'rod': 'НАЗВАН ФАЙЛ, КОТОРОГО НЕТ', 'pole': imya,
                                 'stroki': [f'во фронтматтере: {f}',
                                            f'на диске: {", ".join(imena_na_diske) or "ни одного"}']})
            for f in imena_na_diske:
                if f not in nazvany:
                    rash.append({'rod': 'ФАЙЛ НА ДИСКЕ НЕ НАЗВАН В ПОЛЕ', 'pole': imya,
                                 'stroki': [f'на диске: {f}',
                                            f'во фронтматтере: {", ".join(nazvany)}']})
            continue

        if imya == 'length_words':
            if slov_vsego is None:
                ne_proveryaem(imya, 'счёт слов не прогонялся')
                continue
            nd = [n for n in chisla(znach) if n >= 1000]
            if not nd:
                ne_proveryaem(imya, 'число слов из поля НЕ РАЗОБРАЛОСЬ — сверить не с чем')
                continue
            proverennye.append(imya)
            if nd[0] != slov_vsego:
                rash.append({'rod': 'ОБЪЁМ ГЛАВЫ', 'pole': imya,
                             'stroki': [f'во фронтматтере: {nd[0]}',
                                        f'счёт count_chapter_words.py: {slov_vsego}',
                                        f'расхождение: {abs(nd[0] - slov_vsego)} слов']})
            if slov_po_faylam:
                m = DROB.search(str(znach))
                po_polyu = [_int(x) for x in re.split(r'\s*/\s*', m.group(0))] if m else []
                fakt = list(slov_po_faylam.values())
                if po_polyu and len(po_polyu) == len(fakt) and po_polyu != fakt:
                    rash.append({'rod': 'ОБЪЁМ ПО ЧАСТЯМ', 'pole': imya,
                                 'stroki': [f'во фронтматтере: {" / ".join(map(str, po_polyu))}',
                                            f'счёт:            {" / ".join(map(str, fakt))}']})
            continue

        if imya == 'strict_in_self_estimate':
            if dolya is None:
                ne_proveryaem(imya, 'прогон schyot_strict_in.py не удался (нет манифеста?) — '
                                    'доля не сверена')
                continue
            proverennye.append(imya)
            mg = PCT_GLAVA.search(str(znach))
            if mg and abs(_pct(mg.group(1)) - dolya['pct']) > 0.05:
                rash.append({'rod': 'ДОЛЯ STRICT-IN ПО ГЛАВЕ', 'pole': imya,
                             'stroki': [f'во фронтматтере: {_pct(mg.group(1)):.1f}%',
                                        f'прогон schyot_strict_in.py: {dolya["pct"]:.1f}%']})
            fakt_pct = []
            for f, v in dolya['vsego_po_faylam'].items():
                s = dolya['strict_po_faylam'][f]
                fakt_pct.append((f, 100.0 * s / v if v else 0.0))
            for m in PCT_CHAST.finditer(str(znach)):
                nmr, zayav = int(m.group(1)), _pct(m.group(2))
                if nmr < 1 or nmr > len(fakt_pct):
                    rash.append({'rod': 'ДОЛЯ: НАЗВАНА ЧАСТЬ, КОТОРОЙ НЕТ', 'pole': imya,
                                 'stroki': [f'во фронтматтере: часть {nmr}',
                                            f'частей на диске: {len(fakt_pct)}']})
                    continue
                f, p = fakt_pct[nmr - 1]
                if abs(zayav - p) > 0.05:
                    rash.append({'rod': 'ДОЛЯ STRICT-IN ПО ЧАСТИ', 'pole': imya,
                                 'stroki': [f'во фронтматтере: часть {nmr} — {zayav:.1f}%',
                                            f'прогон ({f}): {p:.1f}%']})
            continue

        ne_proveryaem(imya, 'программа не умеет проверять это поле')

    # Состав — про ОТСУТСТВУЮЩИЕ поля, поэтому он считается не в цикле по полям: цикл ходит
    # только по тем именам, которые во фронтматтере есть, и отсутствующего не видит в принципе.
    sostav, rash_sostav = sverit_sostav(polya)
    rash.extend(rash_sostav)

    return {'raskhozhdeniya': rash, 'isxody': isxody,
            'proverennye': proverennye, 'ne_proverennye': ne_proverennye,
            'sostav': sostav, 'polya_vsego': len(polya)}


# --- печать -------------------------------------------------------------------------------
def napechatat(o):
    print(f'ПОЛЕЙ ВО ФРОНТМАТТЕРЕ: {o["polya_vsego"]}   ПРОВЕРЕНО: {len(o["proverennye"])}   '
          f'НЕ ПРОВЕРЕНО: {len(o["ne_proverennye"])}')
    print(f'  проверено: {", ".join(o["proverennye"]) or "ни одного"}')
    print('  НЕ ПРОВЕРЕНО (молчание про эти поля чистотой не является):')
    if not o['ne_proverennye']:
        print('    ни одного')
    for imya, prichina in o['ne_proverennye']:
        print(f'    {imya:<28} {prichina}')
    print()

    # Про ожидаемый состав печатается ВСЕГДА — в том числе когда его не выводили. Иначе
    # молчание этой проверки читается как «состав сошёлся», а это разные утверждения.
    s = o['sostav']
    if s['prichina']:
        print(f'ОЖИДАЕМЫЙ СОСТАВ ПОЛЕЙ ПО ЧАСТЯМ: НЕ ВЫВЕДЕН — {s["prichina"]}')
    else:
        print(f'ОЖИДАЕМЫЙ СОСТАВ ПОЛЕЙ ПО ЧАСТЯМ (выведен из `parts: {s["parts"]}`):   '
              f'ОЖИДАЛОСЬ: {s["ozhidalos"]}   НАШЛОСЬ: {s["nashlos"]}   '
              f'НЕ ХВАТАЕТ: {s["ozhidalos"] - s["nashlos"]}')
    for shablon, prichina in s.get('izyatye', {}).items():
        print(f'  ИЗЪЯТО ИЗ ОЖИДАНИЯ: {shablon}')
        print(f'      почему: {prichina}')
        print('      это НЕ пробел и НЕ чистота: ожидание снято поимённо, живой источник '
              'назван выше')
    for shablon, nayden in s['semeystva'].items():
        est = ', '.join(str(i) for i in sorted(nayden)) or 'ни одной'
        net = ''
        if shablon in s.get('izyatye', {}):
            # У изъятого семейства «НЕТ частей: 2, 3, 4, 5» читалось бы пробелом — строкой
            # ниже того места, где сказано, что это не пробел. Вывод, противоречащий сам
            # себе, хуже краткого: читатель верит той половине, которая пугает.
            net = '   остальные части НЕ ожидаются (см. изъятие выше)'
        elif s['parts']:
            propushcheno = [str(i) for i in range(1, s['parts'] + 1) if i not in nayden]
            net = (f'   НЕТ частей: {", ".join(propushcheno)}' if propushcheno
                   else '   пропусков нет')
        print(f'    {shablon:<32} есть части: {est}{net}')
    print()

    if o['isxody']:
        schyot_ishodov = {}
        for _p, _s, ishod, _pop in o['isxody']:
            schyot_ishodov[ishod] = schyot_ishodov.get(ishod, 0) + 1
        imena_ishodov = {'doslovno': 'дословно', 'nomer': 'номер тот же, текст разошёлся',
                         'tekst': 'текст тот же, номер разошёлся', 'net': 'не найден вовсе'}
        print(f'ЗАГОЛОВКИ ИЗ ПОЛЕЙ-СПИСКОВ: {len(o["isxody"])}')
        for k in ('doslovno', 'nomer', 'tekst', 'net'):
            if k in schyot_ishodov:
                print(f'  {imena_ishodov[k]:<34} {schyot_ishodov[k]}')
        print()

    if o['raskhozhdeniya']:
        sys.stdout.flush()
        print(f'РАСХОЖДЕНИЯ ({len(o["raskhozhdeniya"])}):', file=sys.stderr)
        for r in o['raskhozhdeniya']:
            print(f'  {r["rod"]} — поле {r["pole"]}:', file=sys.stderr)
            for st in r['stroki']:
                print(f'      {st}', file=sys.stderr)
        print('  Фронтматтер и глава обязаны говорить одно и то же: несверенная строка во '
              'фронтматтере\n  бывает единственной уликой отменённой правки (замер в '
              'докстринге программы).', file=sys.stderr)
        sys.stderr.flush()
        print()
        print(f'ВЕРДИКТ: расхождений {len(o["raskhozhdeniya"])}')
        return 1
    print('ВЕРДИКТ: расхождений нет — по проверенным полям фронтматтер сошёлся с главой.')
    return 0


# --- самотест -----------------------------------------------------------------------------
# Случаи с заранее известным ответом. Второй случай — дословно замер, которым программа
# куплена: во фронтматтере «1.4 Что показала независимая перепроверка MARCO», в главе
# «1.4 MARCO: 74% против 90% — и что показала независимая перепроверка».
def _zag(*stroki):
    """Заголовки «главы» в том виде, в каком их отдаёт разбор: (строка, уровень, текст)."""
    return {'chapter.md': [(i * 5, 3, t) for i, t in enumerate(stroki)]}


ZAG_MARCO = _zag('1.4 MARCO: 74% против 90% — и что показала независимая перепроверка',
                 '1.5 Контроль качества снимков мозга в большом биобанке')

DOSL = '1.4 MARCO: 74% против 90% — и что показала независимая перепроверка'
PYAT_FAYLOV = ['chapter.md', 'chapter-part2.md', 'chapter-part3.md',
               'chapter-part4.md', 'chapter-part5.md']
TRI_FAYLA = ['chapter.md', 'chapter-part2.md', 'chapter-part3.md']

# Живой случай главы 14 (папка lec-15) как он есть на 2026-12-12: parts 5, а полей семейства
# по частям — два, и оба про часть 1. Заголовки взяты из того же фронтматтера дословно, чтобы
# случай мерил СОСТАВ, а не сличение заголовков.
BLOKI_LEC15_CHAST_1 = [
    '1.3 Разрыв: «модель измерена» ещё не значит «эффект измерен»',
    '1.6 Что показала независимая перепроверка MARCO',
    '1.8 Облачная лаборатория: заявки об обученной модели здесь нет',
    '1.9 Заявки поставщиков без измеренного внедрения',
    '1.10 Пустота, названная числом',
    '1.11 Узость находок и предсказание, которое не сбылось',
]
ZAG_LEC15 = _zag(*BLOKI_LEC15_CHAST_1)


def _sluchai():
    return [
        ('заголовок из поля стоит в главе дословно',
         {'parts': 1, 'strict_in_bloki_chasti_1':
          ['1.4 MARCO: 74% против 90% — и что показала независимая перепроверка']},
         ZAG_MARCO, ['chapter.md'], None, None, None,
         {'r': 0, 'ishod': 'doslovno'}),

        ('НАШ СЛУЧАЙ: номер тот же, текст заголовка разошёлся',
         {'parts': 1,
          'strict_in_bloki_chasti_1': ['1.4 Что показала независимая перепроверка MARCO']},
         ZAG_MARCO, ['chapter.md'], None, None, None,
         {'r': 1, 'ishod': 'nomer', 'rod': 'НОМЕР ТОТ ЖЕ, ТЕКСТ ЗАГОЛОВКА РАЗОШЁЛСЯ'}),

        ('заголовка нет вовсе — исход другого рода',
         {'parts': 1, 'strict_in_bloki_chasti_1': ['9.9 Раздела с таким именем в главе нет']},
         ZAG_MARCO, ['chapter.md'], None, None, None,
         {'r': 1, 'ishod': 'net', 'rod': 'ЗАГОЛОВКА НЕТ В ГЛАВЕ ВОВСЕ'}),

        ('текст тот же, номер разошёлся (раздел переномеровали)',
         {'parts': 1, 'strict_in_bloki_chasti_1':
          ['1.6 MARCO: 74% против 90% — и что показала независимая перепроверка']},
         ZAG_MARCO, ['chapter.md'], None, None, None,
         {'r': 1, 'ishod': 'tekst', 'rod': 'ТЕКСТ ТОТ ЖЕ, НОМЕР РАЗОШЁЛСЯ'}),

        ('поле пишет заголовок без номера — так писать разрешено, расхождения нет',
         {'parts': 1,
          'strict_in_bloki_chasti_1': ['Контроль качества снимков мозга в большом биобанке']},
         ZAG_MARCO, ['chapter.md'], None, None, None,
         {'r': 0, 'ishod': 'doslovno'}),

        ('parts не совпадает с числом файлов на диске',
         {'parts': 3}, ZAG_MARCO, ['chapter.md', 'chapter-part2.md'], None, None, None,
         {'r': 1, 'rod': 'ЧИСЛО ЧАСТЕЙ'}),

        ('parts_files называет файл, которого нет',
         {'parts_files': ['chapter.md', 'chapter-part7.md']}, ZAG_MARCO,
         ['chapter.md'], None, None, None,
         {'r': 1, 'rod': 'НАЗВАН ФАЙЛ, КОТОРОГО НЕТ'}),

        ('файл на диске не назван в parts_files',
         {'parts_files': ['chapter.md']}, ZAG_MARCO,
         ['chapter.md', 'chapter-part2.md'], None, None, None,
         {'r': 1, 'rod': 'ФАЙЛ НА ДИСКЕ НЕ НАЗВАН В ПОЛЕ'}),

        ('length_words расходится со счётчиком — печатаются ОБА числа',
         {'length_words': '31 876 слов по главе — счёт сделан count_chapter_words.py'},
         ZAG_MARCO, ['chapter.md'], 32213, None, None,
         {'r': 1, 'rod': 'ОБЪЁМ ГЛАВЫ', 'oba_chisla': True}),

        ('length_words сходится — расхождения нет',
         {'length_words': '32 213 слов по главе'}, ZAG_MARCO, ['chapter.md'],
         32213, None, None, {'r': 0}),

        ('раскладка по частям в length_words расходится',
         {'length_words': '10 000 слов (6 482 / 3 518 по частям)'}, ZAG_MARCO,
         ['chapter.md', 'chapter-part2.md'], 10000,
         {'chapter.md': 6482, 'chapter-part2.md': 3000}, None,
         {'r': 1, 'rod': 'ОБЪЁМ ПО ЧАСТЯМ'}),

        ('length_words без числа — «не разобралось», поле НЕ объявлено чистым',
         {'length_words': 'около тридцати тысяч слов'}, ZAG_MARCO, ['chapter.md'],
         32213, None, None, {'r': 0, 'ne_proverено': 'length_words'}),

        ('доля в поле расходится с прогоном счётчика',
         {'strict_in_self_estimate': 'глава — 31,7%; по частям — часть 1 31,7%'},
         ZAG_MARCO, ['chapter.md'], None, None,
         {'pct': 21.5, 'vsego_po_faylam': {'chapter.md': 1000},
          'strict_po_faylam': {'chapter.md': 215}},
         {'r': 2, 'rod': 'ДОЛЯ STRICT-IN ПО ГЛАВЕ'}),

        ('доля в поле сходится с прогоном',
         {'strict_in_self_estimate': 'глава — 21,5%; по частям — часть 1 21,5%'},
         ZAG_MARCO, ['chapter.md'], None, None,
         {'pct': 21.5, 'vsego_po_faylam': {'chapter.md': 1000},
          'strict_po_faylam': {'chapter.md': 215}},
         {'r': 0}),

        ('доля не прогонялась (нет манифеста) — поле в «не проверено», а не в «чисто»',
         {'strict_in_self_estimate': 'глава — 40,5%'}, ZAG_MARCO, ['chapter.md'],
         None, None, None, {'r': 0, 'ne_proverено': 'strict_in_self_estimate'}),

        ('поле, которое программа не умеет проверять, попадает в «не проверено»',
         {'slide_map': 'деки ещё нет', 'lo': ['LO4', 'LO5']}, ZAG_MARCO, ['chapter.md'],
         None, None, None, {'r': 0, 'ne_proverено': 'slide_map', 'ne_prov_vsego': 2}),

        ('на входе одна часть — parts в «не проверено», а не ложное расхождение',
         {'parts': 5, 'parts_files': ['chapter.md', 'chapter-part2.md']}, ZAG_MARCO,
         None, None, None, None,
         {'r': 0, 'ne_proverено': 'parts', 'ne_prov_vsego': 2}),

        ('глава без расхождений — чисто и по заголовкам, и по файлам',
         {'parts': 1, 'parts_files': ['chapter.md'],
          'strict_in_bloki_chasti_1':
          ['1.4 MARCO: 74% против 90% — и что показала независимая перепроверка']},
         ZAG_MARCO, ['chapter.md'], None, None, None,
         {'r': 0, 'ishod': 'doslovno', 'chisto': True}),

        # --- ожидаемый состав полей по частям (замер 2026-12-12: сторож молчал про то,
        # чего во фронтматтере НЕТ) ---------------------------------------------------------
        # Механизм ожидания проверяется НЕ изъятым семейством: иначе изъятие
        # strict_in_bloki_* унесло бы покрытие самого механизма вместе с собой.
        ('СОСТАВ: parts 5, а полей семейства 4 — недостающее названо ПО ИМЕНИ',
         {'parts': 5,
          'terminy_chasti_1_vne_zamka': [DOSL], 'terminy_chasti_2_vne_zamka': [DOSL],
          'terminy_chasti_3_vne_zamka': [DOSL], 'terminy_chasti_4_vne_zamka': [DOSL]},
         ZAG_MARCO, PYAT_FAYLOV, None, None, None,
         {'r': 1, 'rod': ROD_NET_POLYA, 'netu': ['terminy_chasti_5_vne_zamka'],
          'sostav': (5, 4)}),

        ('СОСТАВ: parts 5 и полей семейства 5 — по этой проверке чисто',
         {'parts': 5,
          'terminy_chasti_1_vne_zamka': [DOSL], 'terminy_chasti_2_vne_zamka': [DOSL],
          'terminy_chasti_3_vne_zamka': [DOSL], 'terminy_chasti_4_vne_zamka': [DOSL],
          'terminy_chasti_5_vne_zamka': [DOSL]},
         ZAG_MARCO, PYAT_FAYLOV, None, None, None,
         {'r': 0, 'netu': [], 'sostav': (5, 5)}),

        ('СОСТАВ: parts нет вовсе — расхождение с названной причиной, а не тишина',
         {'strict_in_bloki_chasti_1': [DOSL], 'strict_in_bloki_chasti_2': [DOSL]},
         ZAG_MARCO, PYAT_FAYLOV, None, None, None,
         {'r': 1, 'rod': ROD_NEVYVODIM, 'netu': [], 'prichina_nazvana': True}),

        ('СОСТАВ: parts 3, а полей семейства 5 — поля частей, которых нет',
         {'parts': 3,
          'terminy_chasti_1_vne_zamka': [DOSL], 'terminy_chasti_2_vne_zamka': [DOSL],
          'terminy_chasti_3_vne_zamka': [DOSL], 'terminy_chasti_4_vne_zamka': [DOSL],
          'terminy_chasti_5_vne_zamka': [DOSL]},
         ZAG_MARCO, TRI_FAYLA, None, None, None,
         {'r': 2, 'rod': ROD_LISHNEE, 'netu': [], 'sostav': (3, 3)}),

        ('ЖИВОЙ СЛУЧАЙ главы 14 как он есть: parts 5, два семейства, и оба только про часть 1',
         {'parts': 5, 'parts_files': PYAT_FAYLOV,
          'strict_in_bloki_chasti_1': BLOKI_LEC15_CHAST_1,
          'terminy_chasti_1_vne_zamka': ['скрининг — отбор годного материала до дорогой съёмки',
                                         'сетка · кассета (крио-электронная микроскопия)']},
         ZAG_LEC15, PYAT_FAYLOV, None, None, None,
         {'r': 4, 'sostav': (5, 1),
          'netu': ['terminy_chasti_2_vne_zamka', 'terminy_chasti_3_vne_zamka',
                   'terminy_chasti_4_vne_zamka', 'terminy_chasti_5_vne_zamka']}),

        # ИЗЪЯТИЕ, проверяемое прямо. Семейство с живым источником вне паспорта стоит
        # только про часть 1 — и расхождением это НЕ является: ожидание снято поимённо.
        ('ИЗЪЯТИЕ: strict_in_bloki_* только про часть 1 при parts 5 — не пробел',
         {'parts': 5, 'strict_in_bloki_chasti_1': [DOSL]},
         ZAG_MARCO, PYAT_FAYLOV, None, None, None,
         {'r': 0, 'netu': [], 'sostav': (0, 0)}),

        # ГРАНИЦА ИЗЪЯТИЯ: от проверки «поле названо для части, которой нет» оно НЕ изымает.
        # Объявить часть 9 при пяти частях неверно независимо от того, где живой источник.
        ('ГРАНИЦА ИЗЪЯТИЯ: strict_in_bloki_chasti_9 при parts 5 — всё равно лишнее',
         {'parts': 5, 'strict_in_bloki_chasti_1': [DOSL], 'strict_in_bloki_chasti_9': [DOSL]},
         ZAG_MARCO, PYAT_FAYLOV, None, None, None,
         {'r': 1, 'rod': ROD_LISHNEE, 'netu': [], 'sostav': (0, 0)}),
    ]


def _bez_frontmattera():
    """Фронтматтера нет — ОТКАЗ, а не «чисто»."""
    return (razobrat_frontmatter('# Глава без фронтматтера\n\nтекст\n') is None
            and razobrat_frontmatter('---\nparts: 2\n---\n\n# Глава\n') is not None)


def selftest():
    plokhikh, sluchai = 0, _sluchai()
    for (imya, polya, zag, imena, slov, po_chastyam, dolya, ozhid) in sluchai:
        o = sverit(polya, zag, imena, slov, po_chastyam, dolya)
        fakt = {'r': len(o['raskhozhdeniya'])}
        if 'ishod' in ozhid:
            fakt['ishod'] = o['isxody'][0][2] if o['isxody'] else 'нет исходов'
        if 'rod' in ozhid:
            fakt['rod'] = o['raskhozhdeniya'][0]['rod'] if o['raskhozhdeniya'] else 'нет'
        if 'oba_chisla' in ozhid:
            tekst = ' '.join(st for r in o['raskhozhdeniya'] for st in r['stroki'])
            fakt['oba_chisla'] = '31876' in tekst and '32213' in tekst
        if 'ne_proverено' in ozhid:
            fakt['ne_proverено'] = (ozhid['ne_proverено']
                                    if any(n == ozhid['ne_proverено']
                                           for n, _p in o['ne_proverennye'])
                                    else f'НЕ попало: {[n for n, _ in o["ne_proverennye"]]}')
        if 'ne_prov_vsego' in ozhid:
            fakt['ne_prov_vsego'] = len(o['ne_proverennye'])
        if 'chisto' in ozhid:
            fakt['chisto'] = not o['raskhozhdeniya'] and bool(o['proverennye'])
        if 'netu' in ozhid:
            # ИМЕНА недостающих полей, а не их число: «ожидалось 5, нашлось 4» не говорит,
            # какого поля нет, — именно это и было дырой, которую случаи закрывают.
            fakt['netu'] = sorted(r['pole'] for r in o['raskhozhdeniya']
                                  if r['rod'] == ROD_NET_POLYA)
        if 'sostav' in ozhid:
            fakt['sostav'] = (o['sostav']['ozhidalos'], o['sostav']['nashlos'])
        if 'prichina_nazvana' in ozhid:
            fakt['prichina_nazvana'] = 'parts' in (o['sostav']['prichina'] or '')
        ok = all(fakt[k] == v for k, v in ozhid.items())
        plokhikh += 0 if ok else 1
        print(f'{"ок  " if ok else "СБОЙ"} {imya}: ожидалось {ozhid}, получено '
              f'{ {k: fakt[k] for k in ozhid} }', file=sys.stderr)

    ok = _bez_frontmattera()
    plokhikh += 0 if ok else 1
    print(f'{"ок  " if ok else "СБОЙ"} фронтматтера нет — отказ, а не «чисто»: '
          f"ожидалось {{'otkaz': True}}, получено {{'otkaz': {ok}}}", file=sys.stderr)

    vsego = len(sluchai) + 1
    if plokhikh:
        print(f'\nсамотест НЕ пройден: {plokhikh} из {vsego}. Вердикт этой программой не '
              f'выносится, печатать его нельзя.', file=sys.stderr)
        return 1
    print(f'\nсамотест пройден: {vsego} из {vsego} — проверка умеет находить расхождение '
          f'и умеет не кричать на сошедшийся фронтматтер.', file=sys.stderr)
    return 0


# --- запуск -------------------------------------------------------------------------------
def sobrat_glavu(target):
    """({имя: текст} по частям, пропущенные). Каталог главы либо один её файл."""
    if os.path.isfile(target):
        imya = os.path.basename(target)
        if part_of(imya) is None:
            # Для ОДНОГО файла пропущенных не бывает: «это не часть главы» говорит отказ,
            # а строка «похож на главу, имя не разобралось» относится только к каталогу.
            return {}, []
        with open(target, encoding='utf-8') as fh:
            return {imya: fh.read()}, []
    fayly, propushcheno = {}, []
    for put in sorted(glob.glob(os.path.join(target, 'chapter*.md'))):
        imya = os.path.basename(put)
        if part_of(imya) is None:
            propushcheno.append(imya)
            continue
        with open(put, encoding='utf-8') as fh:
            fayly[imya] = fh.read()
    return {n: fayly[n] for n in sorted(fayly, key=lambda n: (part_of(n), n))}, propushcheno


def prognat_dolyu(target, fayly):
    """Отчёт `schyot_strict_in.schyot` по манифесту рядом с главой, либо None.

    None — честное «не сверено»: поле замера доли уйдёт в «не проверено». Молча считать
    долю сошедшейся, не прогнав счёт, нельзя — именно так завышенная вдвое доля прожила
    весь круг.
    """
    put = SI.nayti_manifest(target)
    if not put:
        return None
    try:
        meta, syrye = SI.razobrat_manifest(put)
        bloki = SI.normalizovat_bloki(syrye)
        porog = float(meta.get('porog_pct', SI.POROG_PCT_DEFAULT))
        return SI.schyot(fayly, bloki, porog)
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(
        description='Сверка фронтматтера главы с фактическим состоянием её файлов: '
                    'заголовки блоков, число частей, объём, замер доли strict-in.')
    ap.add_argument('target', nargs='?', help='каталог главы (chapter*.md в нём) либо файл')
    ap.add_argument('--selftest', action='store_true',
                    help='случаи с заранее известным ответом')
    a = ap.parse_args()

    if a.selftest:
        # Подробности самопроверки идут в stderr, а не в stdout, НАМЕРЕННО: за одни сутки трижды
        # шаблон, искавший предмет в выводе, поймал строку САМОПРОВЕРКИ и напечатал её как ответ
        # по предмету (однажды — пять бодрых нулей, которые были текстом теста). Самопроверка и
        # прогон по предмету печатали одним языком в один поток; метка строкой тут не помогает,
        # помогает ДРУГОЙ ПОТОК — его шаблон по stdout поймать не может. В stdout остаётся одна
        # строка без словаря предмета.
        kod = selftest()
        print(f'[самотест сторожа паспорта] {"пройден" if kod == 0 else "НЕ ПРОЙДЕН"} — '
              f'подробности в stderr')
        return kod
    if not a.target:
        ap.error('укажите каталог главы или файл (либо --selftest)')

    # Самотест ПЕРЕД сверкой: вердикт непроверенной проверки не значит ничего.
    if selftest() != 0:
        return 3
    print()

    fayly, propushcheno = sobrat_glavu(a.target)
    if not fayly:
        print(f'НА ВХОДЕ: {a.target}', file=sys.stderr)
        print('ЧЕГО НЕ НАШЛОСЬ: ни одной части главы (chapter*.md).', file=sys.stderr)
        print('КАК ЗВАТЬ ПРАВИЛЬНО:', file=sys.stderr)
        print(f'  python3 tools/lecture-production/{os.path.basename(__file__)} '
              f'<каталог главы или её файл>', file=sys.stderr)
        if propushcheno:
            print(f'(похожи на главу, но имя не разобралось: {", ".join(propushcheno)})',
                  file=sys.stderr)
        print('ОТКАЗ: сверка не делается, вердикта о расхождениях нет вовсе.', file=sys.stderr)
        return 2

    pervaya = next(iter(fayly))
    polya = razobrat_frontmatter(fayly[pervaya])
    print(f'глава:        {a.target}  ({len(fayly)} файл(ов): {", ".join(fayly)})')
    print(f'фронтматтер:  {pervaya}')
    sys.stdout.flush()
    if propushcheno:
        print(f'ВНИМАНИЕ: имя не разобралось в номер части, файл НЕ учтён: '
              f'{", ".join(propushcheno)} — молча пропущенный файл искажает сверку parts.',
              file=sys.stderr)
    if polya is None:
        print(f'в {pervaya} нет фронтматтера (или он пуст) — сверять нечего.', file=sys.stderr)
        print('ОТКАЗ: «расхождений нет» здесь было бы ложью. Вердикта нет вовсе.',
              file=sys.stderr)
        return 2

    zag_po_faylam = {f: zagolovki(t) for f, t in fayly.items()}
    vsya_glava = os.path.isdir(a.target)
    if vsya_glava:
        slov_po_faylam = {f: count_text(t) for f, t in fayly.items()}
        slov_vsego = sum(slov_po_faylam.values())
        dolya = prognat_dolyu(a.target, fayly)
        imena = list(fayly)
    else:
        # Один файл на входе: заголовки сличаются ТОЛЬКО с ним, а поля про всю главу
        # (parts / parts_files / length_words / доля) не сверяются вовсе. Сказано вслух,
        # потому что иначе частичная сверка выглядит как полная.
        slov_po_faylam, slov_vsego, dolya, imena = None, None, None, None
        print('ВНИМАНИЕ: на входе ОДИН файл. Заголовки сличаются только с ним, поля про всю '
              'главу\n          не сверяются. Полная сверка — по каталогу главы. Ожидаемый '
              'состав полей по частям\n          проверяется и здесь: он выводится из самого '
              'фронтматтера (`parts`), а не с диска.')
    print(f'счёт слов:    ' + (f'{slov_vsego} (count_chapter_words.py)' if vsya_glava
                               else 'не считался (на входе один файл)'))
    print(f'доля:         ' + ('прогнана (schyot_strict_in.py)' if dolya else
                               ('НЕ прогнана — манифеста рядом нет' if vsya_glava
                                else 'НЕ прогнана — на входе один файл')))
    print()

    o = sverit(polya, zag_po_faylam, imena, slov_vsego, slov_po_faylam, dolya)
    return napechatat(o)


if __name__ == '__main__':
    sys.exit(main())
