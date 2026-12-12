#!/usr/bin/env python3
"""Счёт доли strict-in: провалы, границы и альтернативы в главе (CLAUDE.md § AI-Failure & Judgment Content Rule).

Зачем отдельный инструмент. Правило курса требует ≥30% содержания про документированные
провалы с выученным уроком, фундаментальные границы, критерии «здесь ИИ не нужен» и сравнение
с более правильной альтернативой — и это же правило прямо запрещает принимать самоотчёт
producer-агента за вердикт. До этого файла инструмента не было: доля объявлялась числом во
фронтматтере, и проверить его было нечем. Майская проба показала цену: ТРИ разных метода счёта
на ОДНОМ тексте дали 32% / 81% / 40% (library/lectures/lec-15/rework/povestvovanie-plan.md §5).
Это тот же класс дефекта, который уже стоил проекту отдельного решения в count_chapter_words.py:
**словами метод счёта не задаётся**, два читателя одного описания расходятся на целую норму.

Поэтому метод здесь — код, и доля ссылается на путь к нему, а не на абзац.

Счёт слов НЕ переписан заново: он импортируется из count_chapter_words.py и совпадает с
курсовой нормой 30 000 слов до единицы. Две реализации одного счёта разойдутся — в этом
проекте это уже происходило.

КАК СЧИТАЕТСЯ

Доля считается по ПОЛНЫМ БЛОКАМ, названным автором явно, а не угадыванием по словам-маркерам.
Угадывание здесь не работает в принципе: «ИИ иногда ошибается» мимоходом в долю НЕ входит, а
целый разбор провала входит — отличить может только разметка автора. Задача инструмента —
проверять эту разметку, а не изобретать её.

Блок = строка заголовка плюс всё тело до следующего заголовка ТОГО ЖЕ ИЛИ БОЛЕЕ ВЫСОКОГО
уровня. Вложенные подзаголовки входят в блок — это и есть «полный блок».

ЧТО НЕ ЗАСЧИТЫВАЕТСЯ:
  - блок, помеченный в манифесте `smeshannyy: true` — смешанный блок идёт как out (решение #78:
    порог именно strict-in, не weighted). Такой блок печатается отдельной строкой, чтобы было
    видно: автор его видел и честно не взял;
  - общие дисклеймеры, однострочные оговорки, «риск мимоходом» — они не образуют блока и
    попасть в манифест не могут по построению;
  - снимаемые разделы («Источники», «Оглавление», «Changelog», «Глоссарий») — как и в
    count_chapter_words.py, они не содержание ни в числителе, ни в знаменателе.

ЗАПАС ПО КАЖДОЙ ЧАСТИ — В СЛОВАХ, не только процентом: процент заставляет считать, слова
говорят сразу. В строке части стоят два числа, и они разные. «запас N» — сколько слов
strict-in часть может ПОТЕРЯТЬ, переразметив их в out, и ещё остаться на пороге (объём части
при этом не меняется). «дописать N» — сколько слов НЕ-strict-in прозы можно ДОБАВИТЬ при том
же strict-in. Край берётся тем же сравнением, которым печатается процент, а не округлением:
округление на 0,2 слова печатает запас, при котором часть порога уже не держит. Запас меньше
`ZAPAS_UZKO` (150 слов) помечен словом УЗКО; часть НИЖЕ порога вместо запаса получает недобор
(сколько слов надо переразметить, чтобы порог взять).

ЧЕГО ЗАПАС НЕ ЛОВИТ: он посчитан по ТЕКУЩЕЙ разметке манифеста и о её правде не говорит
ничего — переклассификация одного блока меняет запас мгновенно и на сотни слов. И «потерять»
здесь значит именно переразметить: ВЫРЕЗАННЫЙ текст уносит с собой и знаменатель, край там
дальше, и это число здесь не считается.

МАНИФЕСТ — `strict-in-manifest.yaml` рядом с главой (или путь ключом `--manifest`):

    porog_pct: 30            # необязательно, по умолчанию 30
    bloki:
      - zagolovok: "### §2.5 Палгрейв-Шуп критика A-Lab: 35 из 36 проб с ошибками"
        prichina: "разбор провала с выученным уроком"
      - zagolovok: "§5.1"            # хватает стабильного якоря — начала заголовка
        prichina: "критерии «ИИ не нужен»"
      - zagolovok: "### §4.1 NotebookLM как расширение и его границы"
        smeshannyy: true
        prichina: "половина блока — польза инструмента; в долю не берём"

Строку заголовка в YAML ОБЯЗАТЕЛЬНО брать в кавычки: markdown-заголовок начинается с `#`, а в
YAML `#` открывает комментарий, и незакавыченный заголовок молча станет пустой строкой.

Якорь должен попадать РОВНО в один заголовок главы. Не найден ни один или найдено несколько —
блок НЕ засчитывается и печатается предупреждением: опечатка в заголовке иначе молча занижает
долю, а это тот же класс дефекта, что молча пропущенный файл в счётчике слов.

ЗАПУСК

    python3 tools/lecture-production/schyot_strict_in.py --selftest
    python3 tools/lecture-production/schyot_strict_in.py library/lectures/lec-15 \
        --manifest library/lectures/lec-15/strict-in-manifest-mayskaya-proba.yaml
    python3 tools/lecture-production/schyot_strict_in.py library/lectures/lec-14   # манифест рядом

Правило формы, унаследованное от scan_visible_layer.py: проверка, показавшая ноль (или зелёное
число), не значит ничего, пока не доказано, что она умеет находить. Поэтому `--selftest`
прогоняет случаи с заранее известным ответом и при любом расхождении ОТКАЗЫВАЕТСЯ печатать
долю и возвращает ненулевой код. Запускать самотест перед тем, как верить проценту.

КОДЫ ВОЗВРАТА: 0 — порог взят; 1 — порог НЕ взят либо манифест не сошёлся с главой;
2 — ОТКАЗ (на входе нет ни одной части главы, или нет манифеста): вердикт о доле не
выносится и не печатается вовсе; 3 — самотест не прошёл.

ОТКАЗ НА НЕВЕРНЫЙ ВХОД КУПЛЕН ЗАМЕРОМ (2026-12-12, круг #382). Манифест передали
ПОЗИЦИОННЫМ аргументом вместо ключа `--manifest`. Программа не отказалась: прочитала сам
манифест как «главу», не нашла в нём ни одного заголовка и напечатала уверенное
«ПОРОГ 30%: НЕ взят (0,0%)» плюс 38 строк «НЕ НАЙДЕН в главе» на заголовки, стоящие в главе
дословно. Чужой структурный дефект почти ушёл владельцу вместо своей ошибки вызова — поймали
только грепом по «разъехавшимся» заголовкам, которые оказались на месте. Срабатывание было
ложно-отрицательным и ГРОМКИМ; та же форма однажды даст ложно-положительное и ТИХОЕ, и его
проверять грепом никто не пойдёт. Поэтому входу, в котором нет ни одного `chapter*.md`,
программа отказывает — и отказ отличается от нулевой доли с одного взгляда: при отказе
строки «ПОРОГ …%» нет вовсе.

Записано по #382 (деливерабл: инструмент счёта доли strict-in).
"""
import argparse, glob, importlib.util, os, re, sys

# --- счёт слов берём из курсового счётчика, а не пишем второй раз -------------------------
_HERE = os.path.dirname(os.path.abspath(__file__))


def _zagruzit_schyotchik():
    """Импорт count_chapter_words.py как модуля: метод счёта слов должен быть ОДИН."""
    put = os.path.join(_HERE, 'count_chapter_words.py')
    spec = importlib.util.spec_from_file_location('count_chapter_words', put)
    if spec is None or spec.loader is None:
        raise SystemExit(f'не найден счётчик слов: {put} — доля без него не считается')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CW = _zagruzit_schyotchik()
count_text = CW.count_text          # метод счёта слов — один на оба инструмента
part_of = CW.part_of
HEADING = CW.HEADING
FRONTMATTER = CW.FRONTMATTER

POROG_PCT_DEFAULT = 30.0
ZAPAS_UZKO = 150        # запас меньше этого печатается с пометкой УЗКО: там доля держится на волоске


# --- манифест -----------------------------------------------------------------------------
def _snyat_kavychki(s):
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in '"\'':
        return s[1:-1]
    return s


def _snyat_kommentariy(s):
    """Снять YAML-комментарий, не тронув `#` внутри кавычек."""
    out, q = [], None
    for ch in s:
        if q:
            out.append(ch)
            if ch == q:
                q = None
            continue
        if ch in '"\'':
            q = ch
            out.append(ch)
            continue
        if ch == '#':
            break
        out.append(ch)
    return ''.join(out)


def _bool(v):
    return _snyat_kavychki(str(v)).strip().lower() in ('true', 'yes', 'да', '1', 'on')


def razobrat_manifest_text(text):
    """Разбор манифеста без pyyaml: верхние ключи + список `bloki`.

    Понимает два вида элемента списка: строку (`- "### §3.5 ..."`) и отображение
    (`- zagolovok: ...` плюс вложенные `prichina` / `smeshannyy`). Нужен затем, чтобы
    инструмент работал там, где pyyaml не установлен: внешних зависимостей у курса нет.
    """
    meta, bloki, v_spiske, tek = {}, [], False, None
    for raw in text.split('\n'):
        line = _snyat_kommentariy(raw.rstrip())
        if not line.strip():
            continue
        otstup = len(line) - len(line.lstrip())
        telo = line.strip()
        if telo.startswith('- '):
            v_spiske = True
            elem = telo[2:].strip()
            if ':' in elem and not elem.startswith(('"', "'")):
                k, _, v = elem.partition(':')
                tek = {k.strip(): _snyat_kavychki(v)}
            else:
                tek = {'zagolovok': _snyat_kavychki(elem)}
            bloki.append(tek)
            continue
        if ':' in telo:
            k, _, v = telo.partition(':')
            k, v = k.strip(), v.strip()
            if v == '':
                v_spiske = (k == 'bloki')
                tek = None
                continue
            if v_spiske and tek is not None and otstup > 0:
                tek[k] = _snyat_kavychki(v)
            else:
                meta[k] = _snyat_kavychki(v)
                v_spiske = False
    return meta, bloki


def razobrat_manifest(path):
    """(meta, bloki). Через pyyaml, если он есть; иначе своим разбором."""
    with open(path, encoding='utf-8') as fh:
        text = fh.read()
    try:
        import yaml
    except ImportError:
        return razobrat_manifest_text(text)
    data = yaml.safe_load(text)
    if data is None:
        return {}, []
    if isinstance(data, list):
        syrye, meta = data, {}
    elif isinstance(data, dict):
        meta = {k: v for k, v in data.items() if k != 'bloki'}
        syrye = data.get('bloki') or []
    else:
        raise SystemExit(f'{path}: манифест не список и не отображение')
    bloki = []
    for e in syrye:
        bloki.append({'zagolovok': str(e)} if not isinstance(e, dict) else dict(e))
    return meta, bloki


def normalizovat_bloki(bloki):
    """Привести элементы манифеста к виду {zagolovok, prichina, smeshannyy}."""
    out = []
    for b in bloki:
        z = str(b.get('zagolovok') or b.get('yakor') or '').strip()
        out.append({'zagolovok': z,
                    'prichina': str(b.get('prichina') or '').strip(),
                    'smeshannyy': _bool(b.get('smeshannyy', False))})
    return out


# --- разметка главы -----------------------------------------------------------------------
def normalizovat(s):
    """Стабильный вид заголовка для сличения: без решёток, регистра, ё и лишних пробелов."""
    s = re.sub(r'^\s*#{1,6}\s*', '', s.strip())
    s = s.strip().strip('*').strip('`').strip()
    s = re.sub(r'\s+', ' ', s)
    return s.lower().replace('ё', 'е')


def zagolovki(text):
    """[(nomer_stroki, uroven, zagolovok)] — заголовки вне фронтматтера."""
    m = FRONTMATTER.match(text)
    fm_lines = text[:m.end()].count('\n') if m else 0
    out = []
    for i, line in enumerate(text.split('\n')):
        if i < fm_lines:
            continue
        h = HEADING.match(line)
        if h:
            out.append((i, len(h.group(1)), h.group(2)))
    return out


def granitsy_bloka(text, idx):
    """(nachalo, konec) по строкам: заголовок + тело до заголовка того же или выше уровня."""
    stroki = text.split('\n')
    zag = zagolovki(text)
    poz = {i: (lvl) for i, lvl, _ in zag}
    uroven = poz[idx]
    konec = len(stroki)
    for i, lvl, _ in zag:
        if i > idx and lvl <= uroven:
            konec = i
            break
    return idx, konec


def slov_v_bloke(text, idx):
    """(slov, nachalo, konec) — вес блока как ВКЛАД в счёт всего файла.

    Вес считается разностью: весь файл минус тот же файл с погашенным телом блока (строка
    заголовка оставлена, чтобы структура заголовков не поехала). Так получается ровно то
    число, на которое блок увеличивает счёт главы, и сумма весов по построению не может
    превысить объём главы.

    Почему не проще — не счётом блока в отрыве от файла. Блок, лежащий ВНУТРИ снимаемого
    раздела («### Институциональные документы» внутри «## Источники»), в отрыве весит
    сотню слов, а в знаменатель главы не входит вовсе: назвав его в манифесте, автор поднял
    бы долю словами, которых в объёме главы нет. Разность даёт ему честный ноль.
    """
    nachalo, konec = granitsy_bloka(text, idx)
    stroki = text.split('\n')
    bez = list(stroki)
    for i in range(nachalo + 1, konec):
        bez[i] = ''
    return count_text(text) - count_text('\n'.join(bez)), nachalo, konec


# --- сличение манифеста с главой ----------------------------------------------------------
def nayti(zag_po_faylam, yakor):
    """[(fayl, nomer_stroki, zagolovok)] — заголовки, в которые попал якорь манифеста.

    Сначала точное совпадение нормализованной строки; если его нет — совпадение по началу
    заголовка (это и есть «стабильный якорь» вида `§3.5`). Граница обязательна, чтобы `§3.1`
    не попал в `§3.10`.
    """
    n = normalizovat(yakor)
    if not n:
        return []
    tochno, po_nachalu = [], []
    for fayl, zag in zag_po_faylam.items():
        for i, _lvl, t in zag:
            nt = normalizovat(t)
            if nt == n:
                tochno.append((fayl, i, t))
            elif nt.startswith(n) and re.match(r'[^0-9a-zа-я]', nt[len(n):]):
                po_nachalu.append((fayl, i, t))
    return tochno or po_nachalu


def schyot(fayly, bloki, porog_pct=POROG_PCT_DEFAULT):
    """Главный счёт. `fayly` — {имя: текст} в порядке частей, `bloki` — нормализованный манифест.

    Возвращает отчёт словарём; печать отдельно, чтобы самотест сличал числа, а не строки.
    """
    zag_po_faylam = {f: zagolovki(t) for f, t in fayly.items()}
    vsego_po_faylam = {f: count_text(t) for f, t in fayly.items()}
    vzyato, smeshannye, ne_naydeno, neodnoznachnye = [], [], [], []

    for b in bloki:
        popadaniya = nayti(zag_po_faylam, b['zagolovok'])
        if not popadaniya:
            ne_naydeno.append(b)
            continue
        if len(popadaniya) > 1:
            neodnoznachnye.append((b, popadaniya))
            continue
        fayl, idx, zag = popadaniya[0]
        slov, nachalo, konec = slov_v_bloke(fayly[fayl], idx)
        zapis = {'fayl': fayl, 'zagolovok': zag, 'slov': slov,
                 'nachalo': nachalo, 'konec': konec, 'prichina': b['prichina']}
        (smeshannye if b['smeshannyy'] else vzyato).append(zapis)

    # Вложенный блок считается один раз: иначе доля растёт от того, что автор назвал и раздел,
    # и его подраздел — тот же молчаливый перекос, что двойной счёт файла.
    vlozhennye = []
    vzyato.sort(key=lambda z: (z['fayl'], z['nachalo']))
    chistye = []
    for z in vzyato:
        vnutri = next((o for o in chistye if o['fayl'] == z['fayl']
                       and o['nachalo'] <= z['nachalo'] and z['konec'] <= o['konec']), None)
        if vnutri:
            vlozhennye.append((z, vnutri))
        else:
            chistye.append(z)

    strict_po_faylam = {f: 0 for f in fayly}
    for z in chistye:
        strict_po_faylam[z['fayl']] += z['slov']

    vsego = sum(vsego_po_faylam.values())
    strict = sum(strict_po_faylam.values())
    return {'vsego': vsego, 'strict': strict,
            'pct': (100.0 * strict / vsego) if vsego else 0.0,
            'porog_pct': porog_pct,
            'vsego_po_faylam': vsego_po_faylam, 'strict_po_faylam': strict_po_faylam,
            'vzyato': chistye, 'smeshannye': smeshannye, 'ne_naydeno': ne_naydeno,
            'neodnoznachnye': neodnoznachnye, 'vlozhennye': vlozhennye}


def nedostayet(otchyot):
    """(slov_vnutri_obyoma, slov_novogo_razbora) до порога. Пусто, если порог взят."""
    T, S, p = otchyot['vsego'], otchyot['strict'], otchyot['porog_pct'] / 100.0
    if T and S / T >= p:
        return None
    vnutri = p * T - S                       # переразметить имеющийся текст, объём не растёт
    novogo = (p * T - S) / (1 - p)           # дописать новый разбор: растёт и числитель, и знаменатель
    return int(round(vnutri)), int(round(novogo))


def derzhit(s, w, porog_pct):
    """Держит ли часть порог. ЕДИНСТВЕННОЕ сравнение, которым решаются и метка, и запас.

    Печать процента и счёт запаса обязаны расходиться ровно никогда, а расходятся они
    именно на границе — там, где запас и читают. Поэтому сравнение здесь одно, и печать
    метки «ниже порога» тоже идёт через него, а не через свою копию выражения.
    """
    return bool(w) and 100.0 * s / w >= porog_pct


def zapas_chasti(s, w, porog_pct):
    """(poteri, dopisat) — запас части В СЛОВАХ. None, если часть пуста или уже ниже порога.

    `poteri` — сколько слов strict-in часть может ПОТЕРЯТЬ и ещё остаться на пороге:
    наибольшее целое z, при котором `derzhit(s - z, w)`. Потеря считается ПЕРЕРАЗМЕТКОЙ:
    объём части не меняется, блок уходит из числителя, оставаясь в знаменателе. Вырезанный
    текст уносит и знаменатель — там край дальше, и это ДРУГОЕ число, здесь не считаемое.
    `dopisat` — сколько слов НЕ-strict-in прозы можно ДОПИСАТЬ при том же strict-in:
    наибольшее целое d, при котором `derzhit(s, w + d)`. `None` при пороге ≤0 (предела нет).

    Формулы `z = s − p·w` и `d = s/p − w` дают дробное число, а решение принимает то же
    сравнение, которым напечатан процент. Поэтому край доводится сравнением, а не
    округлением: округление на 0,2 слова в любую сторону печатает запас, при котором часть
    уже не держит порог, — а это ровно та тихая неправда, ради которой затевался инструмент.
    """
    if not derzhit(s, w, porog_pct):
        return None
    p = porog_pct / 100.0
    z = max(0, int(s - p * w))
    while z > 0 and not derzhit(s - z, w, porog_pct):
        z -= 1
    while z < s and derzhit(s - z - 1, w, porog_pct):
        z += 1
    if porog_pct <= 0:
        return z, None                       # знаменатель можно растить без предела
    d = max(0, int(s / p - w))
    while d > 0 and not derzhit(s, w + d, porog_pct):
        d -= 1
    for _ in range(4):                       # край отстоит от int() не больше чем на слово
        if not derzhit(s, w + d + 1, porog_pct):
            break
        d += 1
    return z, d


def nedobor_chasti(s, w, porog_pct):
    """Сколько слов части надо ПЕРЕРАЗМЕТИТЬ в strict-in, чтобы взять порог.

    Наименьшее целое n, при котором `derzhit(s + n, w)`; `None`, если порог уже взят или
    часть пуста. Объём не меняется — это переразметка имеющегося текста, а не дописывание
    нового разбора (дописывание растит и знаменатель, и число там больше: см. `nedostayet`).
    """
    if not w or derzhit(s, w, porog_pct):
        return None
    n = max(0, int(porog_pct / 100.0 * w - s))
    while n < w - s and not derzhit(s + n, w, porog_pct):
        n += 1
    while n > 0 and derzhit(s + n - 1, w, porog_pct):
        n -= 1
    return n


# --- печать -------------------------------------------------------------------------------
def napechatat(otchyot, porog_pct):
    o = otchyot
    print(f'ВСЕГО СЛОВ: {o["vsego"]}   STRICT-IN: {o["strict"]}   ДОЛЯ: {o["pct"]:.1f}%\n')

    print('ПО ЧАСТЯМ (правило курса запрещает концентрацию доли в одном месте):')
    print('  ЗАПАС — сколько слов strict-in часть может ПОТЕРЯТЬ (переразметив в out, объём тот же)')
    print('  и ещё остаться на пороге. «дописать N» — сколько слов НЕ-strict-in прозы можно')
    print(f'  добавить при том же strict-in. «УЗКО» — запас по потере меньше {ZAPAS_UZKO} слов.')
    for f in o['vsego_po_faylam']:
        v, s = o['vsego_po_faylam'][f], o['strict_po_faylam'][f]
        pct = 100.0 * s / v if v else 0.0
        metka = '' if derzhit(s, v, porog_pct) else '   <-- ниже порога'
        z = zapas_chasti(s, v, porog_pct)
        if z is None:
            nd = nedobor_chasti(s, v, porog_pct)
            pro_zapas = 'запаса нет' if nd is None else f'запаса нет, недостаёт {nd}'
        else:
            poteri, dopisat = z
            pro_zapas = f'запас {poteri}' + (f', дописать {dopisat}' if dopisat is not None
                                             else ', дописать без предела')
            if poteri < ZAPAS_UZKO:
                pro_zapas += '   УЗКО'
        print(f'  {f:<24} всего {v:>6}   strict-in {s:>6}   {pct:>5.1f}%   '
              f'{pro_zapas}{metka}')
    nizhe = [f for f in o['vsego_po_faylam']
             if o['vsego_po_faylam'][f] and
             not derzhit(o['strict_po_faylam'][f], o['vsego_po_faylam'][f], porog_pct)]
    if nizhe:
        print(f'  РАСПРЕДЕЛЕНИЕ: частей ниже порога {len(nizhe)} из {len(o["vsego_po_faylam"])}'
              f' ({", ".join(nizhe)}) — долю надо разнести, а не держать в одном месте.')
    print()

    print('БЛОКИ, ВЗЯТЫЕ В ДОЛЮ:')
    if not o['vzyato']:
        print('  ни одного')
    for z in o['vzyato']:
        dolya = 100.0 * z['slov'] / o['vsego'] if o['vsego'] else 0.0
        print(f'  {z["slov"]:>6}  {dolya:>5.1f}%  {z["fayl"]}  {z["zagolovok"][:78]}')
        if z['prichina']:
            print(f'                      причина: {z["prichina"]}')
    print()

    if o['smeshannye']:
        print('ОБЪЯВЛЕНЫ СМЕШАННЫМИ, В ДОЛЮ НЕ ВЗЯТЫ:')
        for z in o['smeshannye']:
            print(f'  {z["slov"]:>6}         {z["fayl"]}  {z["zagolovok"][:78]}')
            if z['prichina']:
                print(f'                      причина: {z["prichina"]}')
        print()

    if o['vlozhennye']:
        print('ВЛОЖЕННЫЕ БЛОКИ (посчитаны один раз, внутри объемлющего):')
        for z, vn in o['vlozhennye']:
            print(f'  {z["zagolovok"][:60]}  <- внутри  {vn["zagolovok"][:50]}')
        print()

    if o['ne_naydeno'] or o['neodnoznachnye']:
        sys.stdout.flush()
        print('ВНИМАНИЕ: манифест не сошёлся с главой — доля ЗАНИЖЕНА на эти блоки:', file=sys.stderr)
        for b in o['ne_naydeno']:
            print(f'  НЕ НАЙДЕН в главе: {b["zagolovok"][:90]}', file=sys.stderr)
        for b, pop in o['neodnoznachnye']:
            print(f'  НЕОДНОЗНАЧНЫЙ якорь ({len(pop)} попаданий), блок не взят: '
                  f'{b["zagolovok"][:70]}', file=sys.stderr)
            for f, _i, t in pop[:4]:
                print(f'      {f}: {t[:70]}', file=sys.stderr)
        print('  Поправьте заголовок в манифесте — опечатка молча занижает долю.', file=sys.stderr)
        print()

    nd = nedostayet(o)
    if nd is None:
        print(f'ПОРОГ {porog_pct:g}%: взят ({o["pct"]:.1f}%)')
        return 0
    vnutri, novogo = nd
    print(f'ПОРОГ {porog_pct:g}%: НЕ взят ({o["pct"]:.1f}%). Недостаёт {vnutri} слов, '
          f'если переразметить имеющийся объём, или {novogo} слов нового разбора.')
    return 1


# --- самотест -----------------------------------------------------------------------------
# Случаи с заранее известным ответом. Каждый проверяет одно решение метода, про которое проза
# молчит, — именно на таких местах расходились прежние счёты одного текста.
def _sluchai():
    return [
        # 1. Полный блок: вложенные подзаголовки входят целиком.
        ('блок с вложенными подзаголовками берётся целиком',
         '## Тело\nодно\n\n### §1 Разбор провала\nдва три\n\n#### Внутри разбора\nчетыре пять\n',
         [{'zagolovok': '### §1 Разбор провала'}],
         {'strict': 4, 'vsego': 5, 'nf': 0}),
        # 2. Блок кончается на заголовке того же уровня и чужого тела не захватывает.
        ('блок упирается в заголовок того же уровня',
         '### §1 Разбор провала\nодно два\n\n### §2 Другое\nтри четыре пять\n',
         [{'zagolovok': '### §1 Разбор провала'}],
         {'strict': 2, 'vsego': 5, 'nf': 0}),
        # 3. Смешанный блок — как out (решение #78), но виден отдельной строкой.
        ('смешанный блок в долю не взят, но показан',
         '### §1 Границы и польза\nодно два три\n\n### §2 Прочее\nчетыре\n',
         [{'zagolovok': '### §1 Границы и польза', 'smeshannyy': True}],
         {'strict': 0, 'vsego': 4, 'nf': 0, 'sm': 1}),
        # 4. Опечатка в заголовке обязана быть громкой, а не молча занижать долю.
        ('заголовок манифеста, которого нет в главе',
         '### §1 Разбор провала\nодно два\n',
         [{'zagolovok': '### §9 Которого нет'}],
         {'strict': 0, 'vsego': 2, 'nf': 1}),
        # 5. Снимаемый раздел ВНЕ манифеста: не содержание ни в числителе, ни в знаменателе.
        ('снимаемый раздел вне манифеста не попадает в знаменатель',
         '### §1 Разбор провала\nодно два\n\n## Источники\n1. Автор, журнал, 2024\n',
         [{'zagolovok': '### §1 Разбор провала'}],
         {'strict': 2, 'vsego': 2, 'nf': 0}),
        # 6. Снимаемый раздел ВНУТРИ манифеста: найден, но весит ноль — не надувает долю.
        ('снимаемый раздел внутри манифеста весит ноль',
         '### §1 Разбор провала\nодно два\n\n## Оглавление\n- пункт один\n- пункт два\n',
         [{'zagolovok': '## Оглавление'}, {'zagolovok': '### §1 Разбор провала'}],
         {'strict': 2, 'vsego': 2, 'nf': 0}),
        # 7. Таблица внутри блока — текст, который читатель читает (как в count_chapter_words).
        ('таблица внутри блока считается',
         '### §1 Разбор провала\n| кто | сколько |\n|---|---|\n| проб | тридцать шесть |\n',
         [{'zagolovok': '### §1 Разбор провала'}],
         {'strict': 5, 'vsego': 5, 'nf': 0}),
        # 8. Пометка проверки — долг, а не содержание; внутри блока снимается так же.
        ('пометка [VFY-day-of] внутри блока снимается',
         '### §1 Разбор провала\nодно два `[VFY-day-of: сверить число]` три\n',
         [{'zagolovok': '### §1 Разбор провала'}],
         {'strict': 3, 'vsego': 3, 'nf': 0}),
        # 9. Пустой манифест — честный ноль и НЕ взятый порог, а не отсутствие вердикта.
        ('пустой манифест даёт ноль и НЕ взятый порог',
         '### §1 Разбор провала\nодно два три четыре пять шесть семь восемь девять десять\n',
         [],
         {'strict': 0, 'vsego': 10, 'nf': 0, 'porog': False}),
        # 10. Якорь без решёток попадает в заголовок по началу, но не перескакивает на соседний.
        ('стабильный якорь §3.1 не попадает в §3.10',
         '### §3.1 Первый\nодно два\n\n### §3.10 Десятый\nтри четыре пять\n',
         [{'zagolovok': '§3.1'}],
         {'strict': 2, 'vsego': 5, 'nf': 0}),
        # 11. Неоднозначный якорь не берётся молча — иначе доля зависит от порядка файлов.
        ('неоднозначный якорь не засчитывается',
         '### §4 Разбор\nодно два\n\n### §4 Разбор\nтри четыре\n',
         [{'zagolovok': '§4 Разбор'}],
         {'strict': 0, 'vsego': 4, 'nf': 0, 'neodn': 1}),
        # 12. Назвал и раздел, и его подраздел — доля не удваивается.
        ('вложенный блок манифеста посчитан один раз',
         '## §5 Границы\nодно два\n\n### §5.1 Критерии\nтри четыре\n',
         [{'zagolovok': '## §5 Границы'}, {'zagolovok': '### §5.1 Критерии'}],
         {'strict': 4, 'vsego': 4, 'nf': 0, 'vl': 1}),
        # 13. Блок ВНУТРИ снимаемого раздела не поднимает долю словами, которых нет в объёме.
        ('подзаголовок внутри «Источников» весит ноль',
         '### §1 Разбор провала\nодно два\n\n## Источники\n### Институциональные документы\n1. ICMJE, политика, 2023\n',
         [{'zagolovok': '### §1 Разбор провала'}, {'zagolovok': '### Институциональные документы'}],
         {'strict': 2, 'vsego': 2, 'nf': 0}),
        # 14. Порог берётся ровно на 30% — граница включающая.
        ('порог 30% на ровной границе взят',
         '### §1 Разбор провала\n' + 'слово ' * 3 + '\n\n### §2 Прочее\n' + 'слово ' * 7 + '\n',
         [{'zagolovok': '### §1 Разбор провала'}],
         {'strict': 3, 'vsego': 10, 'nf': 0, 'porog': True}),
    ]


def _sluchai_vkhoda():
    """Случаи про ВХОД, а не про счёт: что программа обязана принять и чему отказать.

    Заведены замером круга #382 (докстринг модуля): манифест, переданный позиционным
    аргументом, был прочитан как глава и дал уверенный ноль. Поэтому первый случай —
    ровно он.
    """
    return [
        ('манифест подан позиционным аргументом — отказ и подсказка про --manifest',
         'library/lectures/lec-15/strict-in-manifest.yaml', 'fayl', [],
         {'ishod': 'otkaz', 'podskazka': True}),
        ('файл не часть главы (speech.md) — отказ без подсказки про манифест',
         'library/lectures/lec-15/_arhiv-mayskaya-v2.4/speech.md', 'fayl', [],
         {'ishod': 'otkaz', 'podskazka': False}),
        ('каталог без частей главы — отказ',
         'library/lectures/lec-15/_arhiv-mayskaya-v2.4/slides', 'katalog', [],
         {'ishod': 'otkaz', 'podskazka': False}),
        ('пути нет вовсе — отказ, а не ноль',
         'library/lectures/lec-99', 'net', [],
         {'ishod': 'otkaz', 'podskazka': False}),
        ('каталог главы — принят',
         'library/lectures/lec-15', 'katalog', ['chapter.md', 'chapter-part2.md'],
         {'ishod': 'ok'}),
        ('одна часть главы файлом — принята',
         'library/lectures/lec-15/chapter-part2.md', 'fayl', ['chapter-part2.md'],
         {'ishod': 'ok'}),
    ]


def _sluchai_zapasa():
    """(имя, strict, всего, порог, ожидаемый_запас, ожидаемый_недобор) — запас части в словах.

    Заведено указанием владельца процесса: «процент заставляет считать, слова говорят сразу».
    Числа трёх случаев взяты из живой главы lec-15, чтобы случай был сличим с прогоном, а не
    только сам с собой. Проверяется не только число: на КАЖДОМ случае самотест отдельно
    сличает запас с тем же сравнением, которым печатается процент (отними запас — порог ещё
    держится, отними на слово больше — падает). Сломай формулу — красным станет эта проверка,
    даже если ожидаемое число подогнать.
    """
    return [
        ('ровно на пороге: терять и дописывать нечего', 3, 10, 30.0, (0, 0), None),
        ('порог 50%, ровно половина: запас 0', 5, 10, 50.0, (0, 0), None),
        ('узкий запас: часть 2 живой главы, 31,0%', 2138, 6894, 30.0, (69, 232), None),
        ('узкий запас: часть 5 живой главы, 31,3%', 2078, 6649, 30.0, (83, 277), None),
        ('большой запас: часть 4 живой главы, 51,4%', 3934, 7647, 30.0, (1639, 5466), None),
        ('ниже порога: запаса нет, назван недобор', 100, 1000, 30.0, None, 200),
        ('пустая часть: ни запаса, ни недобора', 0, 0, 30.0, None, None),
    ]


def _zapas_pechataetsya():
    """Запас доходит до СТРОКИ ЧАСТИ, и узкий помечен словом, а не только числом.

    Без этого случая `zapas_chasti` могла бы считать верно и не печататься вовсе — тот же
    класс, что `_verdikt_pechataetsya` ловит для вердикта. Берутся две части: одна с узким
    запасом, одна с большим; обе ОБЯЗАНЫ показать запас, пометку носит только первая.
    """
    import contextlib, io as _io
    uzkaya = ('### §1 Разбор провала\n' + 'слово ' * 31 + '\n\n'
              '### §2 Прочее\n' + 'слово ' * 69 + '\n')          # 31 из 100 = 31%, запас 1
    shirokaya = ('### §3 Разбор провала\n' + 'слово ' * 900 + '\n\n'
                 '### §4 Прочее\n' + 'слово ' * 100 + '\n')      # 900 из 1000 = 90%, запас 600
    o = schyot({'chapter.md': uzkaya, 'chapter-part2.md': shirokaya},
               normalizovat_bloki([{'zagolovok': '### §1 Разбор провала'},
                                   {'zagolovok': '### §3 Разбор провала'}]))
    buf = _io.StringIO()
    with contextlib.redirect_stdout(buf):
        napechatat(o, POROG_PCT_DEFAULT)
    stroki = [st for st in buf.getvalue().split('\n') if 'всего' in st and 'strict-in' in st]
    return (len(stroki) == 2
            and all('запас' in st for st in stroki)          # запас назван у КАЖДОЙ части
            and 'УЗКО' in stroki[0] and 'УЗКО' not in stroki[1])


def _verdikt_pechataetsya():
    """Правильный вход доходит до строки вердикта.

    Без этого случая предыдущие доказывали бы только слепоту: программа, отказывающая
    всему, тоже «различает отказ и ноль».
    """
    import contextlib, io as _io
    text = ('### §1 Разбор провала\n' + 'слово ' * 4 + '\n\n'
            '### §2 Прочее\n' + 'слово ' * 6 + '\n')
    o = schyot({'chapter.md': text},
               normalizovat_bloki([{'zagolovok': '### §1 Разбор провала'}]))
    buf = _io.StringIO()
    with contextlib.redirect_stdout(buf):
        napechatat(o, POROG_PCT_DEFAULT)
    return 'ПОРОГ' in buf.getvalue()


def selftest():
    plohikh = 0
    sluchai = _sluchai()
    for name, text, manifest, ozhid in sluchai:
        o = schyot({'proba.md': text}, normalizovat_bloki(manifest))
        fakt = {'strict': o['strict'], 'vsego': o['vsego'], 'nf': len(o['ne_naydeno'])}
        if 'sm' in ozhid:
            fakt['sm'] = len(o['smeshannye'])
        if 'neodn' in ozhid:
            fakt['neodn'] = len(o['neodnoznachnye'])
        if 'vl' in ozhid:
            fakt['vl'] = len(o['vlozhennye'])
        if 'porog' in ozhid:
            fakt['porog'] = nedostayet(o) is None
        ok = all(fakt[k] == v for k, v in ozhid.items())
        if not ok:
            plohikh += 1
        print(f'{"ок  " if ok else "СБОЙ"} {name}: ожидалось {ozhid}, получено '
              f'{ {k: fakt[k] for k in ozhid} }')

    sluchai_zapasa = _sluchai_zapasa()
    for name, s, w, porog, ozh_z, ozh_n in sluchai_zapasa:
        z = zapas_chasti(s, w, porog)
        n = nedobor_chasti(s, w, porog)
        fakt = {'zapas': z, 'nedobor': n}
        ozhid = {'zapas': ozh_z, 'nedobor': ozh_n}
        # Арифметика запаса сличается с ТЕМ ЖЕ сравнением, которым печатается процент:
        # отними запас — порог ещё держится, отними на слово больше — падает. Это и есть
        # проверка на слом формулы: подогнать можно число, но не обе границы сразу.
        if z is not None:
            poteri, dopisat = z
            fakt['kray_poteri'] = (derzhit(s - poteri, w, porog),
                                   derzhit(s - poteri - 1, w, porog))
            ozhid['kray_poteri'] = (True, False)
            if dopisat is not None:
                fakt['kray_dopisat'] = (derzhit(s, w + dopisat, porog),
                                        derzhit(s, w + dopisat + 1, porog))
                ozhid['kray_dopisat'] = (True, False)
        if n is not None:
            fakt['kray_nedobora'] = (derzhit(s + n, w, porog),
                                     derzhit(s + n - 1, w, porog))
            ozhid['kray_nedobora'] = (True, False)
        ok = all(fakt[k] == v for k, v in ozhid.items())
        plohikh += 0 if ok else 1
        print(f'{"ок  " if ok else "СБОЙ"} запас: {name}: ожидалось {ozhid}, получено '
              f'{ {k: fakt[k] for k in ozhid} }')

    ok = _zapas_pechataetsya()
    plohikh += 0 if ok else 1
    print(f'{"ок  " if ok else "СБОЙ"} запас: запас напечатан у каждой части, узкий помечен: '
          f"ожидалось {{'v_stroke_chasti': True}}, получено {{'v_stroke_chasti': {ok}}}")

    sluchai_vkhoda = _sluchai_vkhoda()
    for name, target, vid, imena, ozhid in sluchai_vkhoda:
        ishod, stroki = razobrat_vkhod(target, vid, imena)
        fakt = {'ishod': ishod}
        if 'podskazka' in ozhid:
            # Именно диагностика ТОЙ ошибки, а не общая строка «как звать правильно»
            # (в ней ключ --manifest тоже упомянут — на этом самотест уже ловил себя).
            fakt['podskazka'] = any('ПОХОЖЕ, МАНИФЕСТ ПЕРЕДАН' in st for st in stroki)
        if ishod == 'otkaz':
            # Отказ не имеет права выглядеть как ноль: ни «ПОРОГ», ни процента, ни запаса.
            fakt['bez_verdikta'] = not any('ПОРОГ' in st or '%' in st or 'запас' in st.lower()
                                           for st in stroki)
            ozhid = dict(ozhid, bez_verdikta=True)
        ok = all(fakt[k] == v for k, v in ozhid.items())
        plohikh += 0 if ok else 1
        print(f'{"ок  " if ok else "СБОЙ"} вход: {name}: ожидалось {ozhid}, получено '
              f'{ {k: fakt[k] for k in ozhid} }')

    ok = _verdikt_pechataetsya()
    plohikh += 0 if ok else 1
    print(f'{"ок  " if ok else "СБОЙ"} вход: правильный вход — вердикт печатается: '
          f"ожидалось {{'stroka_POROG': True}}, получено {{'stroka_POROG': {ok}}}")

    vsego = len(sluchai) + len(sluchai_zapasa) + len(sluchai_vkhoda) + 2
    if plohikh:
        print(f'\nсамотест НЕ пройден: {plohikh} из {vsego}. '
              f'Доля этим инструментом не считается, печатать её нельзя.')
        return 1
    print(f'\nсамотест пройден: {vsego} из {vsego} — проверка умеет находить, '
          f'и неверному входу отказывает вместо нуля.')
    return 0


# --- проверка входа ---------------------------------------------------------------------
def imena_glavy_na_puti(target):
    """(vid, имена_частей, пропущенные) — чем оказался путь и что на нём видно.

    Единственное место, где программа трогает диск ради решения о входе; само решение
    принимает `razobrat_vkhod`, которому факты передаются аргументами, — поэтому отказ
    проверяется самотестом без диска.
    """
    if os.path.isfile(target):
        imya = os.path.basename(target)
        # Для ОДНОГО файла пропущенных не бывает: не часть главы — это сказано отказом,
        # а строка «похож на главу, имя не разобралось» относится только к каталогу.
        return 'fayl', ([imya] if part_of(imya) is not None else []), []
    if not os.path.isdir(target):
        return 'net', [], []
    imena, propushcheno = [], []
    for put in sorted(glob.glob(os.path.join(target, 'chapter*.md'))):
        imya = os.path.basename(put)
        (imena if part_of(imya) is not None else propushcheno).append(imya)
    return 'katalog', imena, propushcheno


def razobrat_vkhod(target, vid, imena):
    """('ok', []) либо ('otkaz', строки_объяснения). Чистая функция.

    `vid` — чем оказался путь ('fayl' / 'katalog' / 'net'), `imena` — части главы, которые
    на нём нашлись. Нет ни одной — вердикт о доле НЕ выносится: см. замер в докстринге
    модуля. Строки отказа намеренно не содержат ни слова «ПОРОГ», ни процента — отказ и
    честный ноль должны различаться с одного взгляда.
    """
    if imena:
        return 'ok', []
    stroki = [f'НА ВХОДЕ: {target}']
    if vid == 'net':
        stroki.append('ЧЕГО НЕ НАШЛОСЬ: такого пути нет — ни файла, ни каталога.')
    elif vid == 'fayl':
        stroki.append('ЧЕГО НЕ НАШЛОСЬ: это один файл, и он не часть главы — '
                      'имя не разбирается как chapter*.md.')
    else:
        stroki.append('ЧЕГО НЕ НАШЛОСЬ: это каталог, но в нём нет ни одной части главы '
                      '(chapter*.md).')
    imya_programmy = os.path.basename(__file__)
    if re.search(r'\.ya?ml$', target, re.I):
        stroki += ['',
                   'ПОХОЖЕ, МАНИФЕСТ ПЕРЕДАН ПОЗИЦИОННЫМ АРГУМЕНТОМ; он передаётся ключом '
                   '--manifest.',
                   'Позиционный аргумент — это каталог главы либо один её файл:',
                   f'  python3 tools/lecture-production/{imya_programmy} '
                   f'library/lectures/lec-NN --manifest {target}']
    else:
        stroki += ['', 'КАК ЗВАТЬ ПРАВИЛЬНО:',
                   f'  python3 tools/lecture-production/{imya_programmy} '
                   f'<каталог главы или её файл> [--manifest путь]',
                   f'  python3 tools/lecture-production/{imya_programmy} --selftest']
    stroki += ['',
               'ОТКАЗ: доля не считается и не печатается. Отказ — это НЕ нулевая доля: '
               'вердикта о доле здесь нет вовсе.']
    return 'otkaz', stroki


# --- запуск -------------------------------------------------------------------------------
def sobrat_fayly(target):
    """({имя: текст} по частям, пропущенные_имена). Каталог главы либо отдельный файл.

    Файл, чьё имя не разбирается в номер части, как глава НЕ читается: именно так манифест,
    переданный позиционным аргументом, становился «главой без заголовков» (замер в
    докстринге модуля).
    """
    if os.path.isfile(target):
        imya = os.path.basename(target)
        if part_of(imya) is None:
            return {}, [imya]
        with open(target, encoding='utf-8') as fh:
            return {imya: fh.read()}, []
    puti = sorted(glob.glob(os.path.join(target, 'chapter*.md')))
    fayly, propushcheno = {}, []
    for p in puti:
        imya = os.path.basename(p)
        if part_of(imya) is None:
            propushcheno.append(imya)
            continue
        with open(p, encoding='utf-8') as fh:
            fayly[imya] = fh.read()
    poryadok = sorted(fayly, key=lambda n: (part_of(n), n))
    return {n: fayly[n] for n in poryadok}, propushcheno


def nayti_manifest(target):
    kat = target if os.path.isdir(target) else os.path.dirname(os.path.abspath(target))
    put = os.path.join(kat, 'strict-in-manifest.yaml')
    return put if os.path.isfile(put) else None


def main():
    ap = argparse.ArgumentParser(
        description='Доля strict-in (провалы, границы, альтернативы) в главе лекции. '
                    'Порог курса ≥30%% — CLAUDE.md § AI-Failure & Judgment Content Rule.')
    ap.add_argument('target', nargs='?', help='каталог главы (где лежат chapter*.md) либо файл')
    ap.add_argument('--manifest', help='манифест блоков; по умолчанию strict-in-manifest.yaml рядом')
    ap.add_argument('--porog', type=float, default=None, help='порог в процентах (по умолчанию 30)')
    ap.add_argument('--selftest', action='store_true', help='случаи с заранее известным ответом')
    a = ap.parse_args()

    if a.selftest:
        return selftest()
    if not a.target:
        ap.error('укажите каталог главы или файл (либо --selftest)')

    # Самотест прогоняется ПЕРЕД каждым счётом: число, напечатанное непроверенной проверкой,
    # ничего не значит. Падение самотеста блокирует отчёт.
    if selftest() != 0:
        return 3
    print()

    # Вход проверяется ПЕРВЫМ — раньше манифеста и раньше любого счёта. Иначе путь,
    # который главой не является (переданный позиционно манифест), доезжает до печати
    # вердикта и даёт уверенный ноль: ровно замер круга #382.
    vid, imena_chastey, propushcheno_pri_razbore = imena_glavy_na_puti(a.target)
    ishod, stroki_otkaza = razobrat_vkhod(a.target, vid, imena_chastey)
    if ishod == 'otkaz':
        for st in stroki_otkaza:
            print(st, file=sys.stderr)
        if propushcheno_pri_razbore:
            print(f'(файлы, похожие на главу, но с неразобранным именем: '
                  f'{", ".join(propushcheno_pri_razbore)})', file=sys.stderr)
        return 2

    manifest_put = a.manifest or nayti_manifest(a.target)
    if not manifest_put:
        print('не задан манифест и рядом с главой нет strict-in-manifest.yaml.\n'
              'Доля считается по НАЗВАННЫМ блокам: угадывать по словам-маркерам инструмент '
              'не умеет и не должен.', file=sys.stderr)
        return 2
    meta, syrye = razobrat_manifest(manifest_put)
    bloki = normalizovat_bloki(syrye)
    porog = a.porog if a.porog is not None else float(meta.get('porog_pct', POROG_PCT_DEFAULT))

    fayly, propushcheno = sobrat_fayly(a.target)
    if not fayly:
        print(f'в {a.target} не найдено ни одного chapter*.md', file=sys.stderr)
        return 2

    print(f'глава:    {a.target}  ({len(fayly)} файл(ов): {", ".join(fayly)})')
    print(f'манифест: {manifest_put}  (блоков: {len(bloki)})')
    sys.stdout.flush()
    if propushcheno:
        print(f'ВНИМАНИЕ: имя не разобралось в номер части, файл НЕ посчитан: '
              f'{", ".join(propushcheno)} — молча пропущенный файл искажает и долю, и объём.',
              file=sys.stderr)
    if not bloki:
        sys.stdout.flush()
        print('ВНИМАНИЕ: манифест пуст — доля будет нулевой по построению.', file=sys.stderr)
    print()

    o = schyot(fayly, bloki, porog)
    kod = napechatat(o, porog)
    if o['ne_naydeno'] or o['neodnoznachnye']:
        return max(kod, 1)
    return kod


if __name__ == '__main__':
    sys.exit(main())
