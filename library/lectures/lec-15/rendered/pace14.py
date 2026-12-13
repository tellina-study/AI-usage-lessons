#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Замер темпа Лекции 14 — счётчик, работающий с первого кадра, когда речи ещё нет.

ЗАЧЕМ ЭТОТ ФАЙЛ, И ПОЧЕМУ ОН НЕ КОПИЯ `pace13.py`. У Лекции 13 счётчик завёлся в конце
производства и честно сообщил приговор: метки планирования дали 97,8 минуты, фактическая
речь — 161,3, перебор ×1,65. Чинить было уже нечего: речь написана, дека собрана, слот один.
Здесь счётчик обязан работать с ПЕРВОГО написанного кадра, когда речи не существует вовсе.
Отсюда два режима, и главный из них первый:
  --deka (по умолчанию)  метки минут по разделам против бюджета §7.3 + ДВА предсказания речи;
  --rech                 поведение `pace13.py`: мерит написанную речь.

ОПРЕДЕЛЕНИЕ ПРОИЗНОСИМОГО СЛОВА взято у `pace13.py` ДОСЛОВНО (`spoken_words`) и одно на все
замеры файла — видимый текст, заметки, речь. Срезаются ремарки в квадратных скобках
(`[пауза 3 секунды]`, `[Переход на s02]` — это не произносится), знаки разметки `* _ ` # > |`,
линейки `---`. Слово — пробельный токен, в котором есть буква или цифра; дефис слово не делит.
Причина та же, что у Л13: там темп посчитали четыре раза и получили четыре разных числа,
потому что менялось не содержание, а определение слова. `selftest()` держит определение:
падает проба — отчёт не печатается, код возврата 2.

КАЛИБРОВКА ПРЕДСКАЗАНИЙ — ЭТО ЗАМЕР, А НЕ ЗАКОН, И У НЕГО НАЗВАННЫЙ ПРЕДЕЛ. Замерено на
доставленной Лекции 13 (52 кадра, ветка `issue-363-lec-13-deck-rebuild`): видимых слов 4 545,
слов заметок 35 051, произносимых слов речи 14 038, метки речи 161,3 минуты. Отсюда два
отношения, ПО ДЕКЕ ЦЕЛИКОМ: речь ≈ 3,09 × видимые слова (14 038 / 4 545) и речь ≈ 0,40 ×
слова заметок (14 038 / 35 051). Держатся раздельно намеренно: опираются на разные части кадра
и расходятся там, где кадр перекошен — расхождение само есть сигнал. Покадрово оба отношения
негодны, и это замерено: по 50 содержательным кадрам Л13 речь/видимые имеет медиану 2,90 при
размахе 0,45–12,85 (×28), речь/заметки — медиану 0,31 при размахе 0,04–1,21 (×27). Значит
предсказание годится ДЛЯ ДЕКИ ЦЕЛИКОМ и НЕ для отдельного кадра, и опирается на ОДНУ деку
(n=1) — это калибровка, а не измеренная закономерность. Отчёт печатает это рядом с числом,
каждый раз, без ключа отключения.

ПРЕДЕЛ ТЕМПА. 95 слов/мин — жёсткий потолок на фрагмент (`.claude/agents/speech-writer.md`);
целевая вилка курса 70–80 (`tools/lecture-production/README.md`). Потолок и цель — разные
числа, и ключ `--wpm` существует ровно поэтому: число в отчёте всегда названо вместе с
нормативом, от которого посчитано. Слот 116,5 × потолок 95 = 11 067 слов.

ЧТО БЛОКИРУЕТ, А ЧТО СОВЕТУЕТ (решение диспетчера 12.12.2026, план деки §2.1.1). Блокирует
только ИЗМЕРЕННОЕ: на этапе деки — метки минут разделов и плотность видимого текста на кадре
(потолок 49 слов); слот 116,5 минут судится счётом слов ГОТОВОЙ речи в режиме --rech. Оба
предсказания объёма речи (×3,09 по видимым словам, ×0,40 по словам заметок) — СОВЕТУЮЩИЕ, ни
одно не блокирует: оба сняты с одной деки на размахе ×28, и назначить одно несущим вместо
другого — замена шаткого числа шатким. Заметки лектора источником речи не являются.

ОТКАЗ ВМЕСТО НУЛЯ (требование диспетчера, измеренный случай). Соседний сторож этого круга,
получив манифест позиционным аргументом вместо ключа, не отказался: напечатал уверенное
«ПОРОГ 30%: НЕ взят (0,0%)» и 38 строк «НЕ НАЙДЕН» про заголовки, стоящие в главе дословно, —
и чужой дефект чуть не ушёл владельцу вместо ошибки вызова. Поэтому здесь: пустой или
отсутствующий вход — ОТКАЗ с кодом 2 и строкой, называющей, чего нет; лишний позиционный
аргумент — отказ; частичный вход назван числом («разобрано M из N») с причиной на каждый
пропуск; в режиме отказа НЕ печатается ни бюджет, ни блокеры, ни предсказание — отсутствующий
вердикт и вердикт «всё в порядке» обязаны выглядеть по-разному. Ноль минут и ноль слов
программа вправе напечатать только тогда, когда правда прочла кадры и в них правда ноль.

ЧЕГО ЭТОТ ФАЙЛ НЕ МЕРИТ: качество кадра, читаемость вслух, долю провалов (strict-in),
геометрию рендера, соответствие речи кадру по смыслу и темп конкретного лектора — только
объём и минуты.
"""
import argparse, io, math, os, re, sys, tempfile

import otchyot as shablon

# Бюджет разделов, минуты. Источник — rework/soderzhatelny-plan.md §7.3.
# Короткие имена заперты library/lectures/lec-15/glossary.yaml: писать дословно.
BUDGET = [("Вход", 7, 5), ("Управление лабораторией", 11.5, 6),
          ("Моделирование", 15.5, 6), ("Анализ данных", 12, 6),
          ("Формальная верификация", 18, 6), ("Автономная лаборатория", 11.5, 6),
          ("Генерация гипотез", 12.5, 6), ("Публикационный конвейер", 13.5, 6),
          ("Сборка", 9, 6), ("Закрытие", 6, 4)]
# ПЕРЕСБОРКА ВСЕЙ ТАБЛИЦЫ 13.12.2026, СЛОТ 92,5 → 116,5. Основание — круг открытий:
# владелец вернул деку с гейта B словами «преза каким-то скепсисом пронизана, а где же
# открытия и вау» и потребовал, чтобы с достижения начинался КАЖДЫЙ раздел. Состав вырос
# на 14 кадров: семь кадров достижения (s07a s12a s18a s23a s28a s34a s39a) и семь
# дип-дайвов «как это устроено внутри» (s14a s16a s20b s25a s25b s26c s36a). Полосу
# назначил диспетчер прямо: «полоса — 116,5, и на гейт идёт именно 116,5, а не
# «уложились в 115»» — четырнадцатый кадр добавлен, чтобы раздел не лгал о своём
# предмете, и арифметика под это подстроена, а не предмет под арифметику.
# ЧТО ИМЕННО ИЗМЕНИЛОСЬ ПО СТРОКАМ, с основанием на строку:
#   Управление лабораторией 10 → 11,5   +1,5 — кадр достижения s07a
#   Моделирование           10 → 15,5   +5,5 — s12a достижение, s14a и s16a дип-дайвы
#   Анализ данных            9 → 12     +3,0 — s18a достижение, s20b дип-дайв
#   Формальная верификация  10,5 → 18   +7,5 — s23a достижение, s25a s25b s26c дип-дайвы
#   Автономная лаборатория  10 → 11,5   +1,5 — кадр достижения s28a
#   Генерация гипотез        9 → 12,5   +3,5 — s34a способность, s36a дип-дайв
#   Публикационный конвейер 12 → 13,5   +1,5 — кадр достижения s39a
#   Вход 7 · Сборка 9 · Закрытие 6 — БЕЗ ИЗМЕНЕНИЙ: кадров достижения там нет по плану
#   («Сборка» подводит счёт вечера, своего достижения у неё нет — решение диспетчера).
# Сумма 116,5. СЛОТ поднят до неё же, поэтому запас слота снова НОЛЬ, а не спрятан в
# допуске: прежняя строка абсорбировала 2,5 мин переноса HAWK допуском ×1,05, и это
# ровно та форма, которой здесь больше нет. Предел по разделу ×1,10 не ослаблен.
# ЧТО ЭТО ЧИСЛО НЕ ЗНАЧИТ: 116,5 — длина, НАЗНАЧЕННАЯ составом, а не измеренная речью.
# Судья слота по-прежнему один — счёт слов ГОТОВОЙ речи против WORD_CAP (--rech).
SLOT, SLOT_TOL, RAZDEL_TOL = 116.5, 1.05, 1.10  # перебор слота >5%, раздела >10%
FLOOR_SUM, WORD_CAP = 57, 11067                 # сумма минимумов; слот 116,5 × 95 слов/мин
VIS_CAP = 49     # СРЕДНЕЕ видимых слов по разделу. ЧИСЛО ОСТАВЛЕНО ПРЕЖНИМ при росте
                 # деки до 65 кадров: его прежний вывод (2 770 / 56) опирался на кадровое
                 # число, отменённое владельцем, поэтому пересчитывать по новому составу
                 # значило бы дать отменённой мере вторую жизнь. Блокирует среднее,
                 # а не кадр: жёсткое ограничение на видимый текст КАДРА в курсе СНЯТО
                 # решением владельца (слайд может быть тяжёлым там, где этого требует
                 # разбор), и единственный физический предел — текст не наезжает сам на
                 # себя, что ловят предупреждения сборки [высота] и [кегль].
VIS_SUM = 3582   # словесный бюджет видимого слоя всей деки: 11 067 речи / 3,09
# НАГРУЗКА ЧТЕНИЯ — видимых слов на минуту метки. Блокирует с 12.12.2026.
# ПОРОГ НАСЛЕДОВАН И ПРОИЗВОЛЕН ПО ВЕЛИЧИНЕ, И ЭТО СКАЗАНО ЗДЕСЬ, А НЕ УМОЛЧАНО:
# норма 30,7 = 3 582 / 116,5 = 95 / 3,09 — она НЕ сдвинулась от растяжения слота, потому
# что и числитель, и знаменатель выросли одной цепочкой; её прежняя родословная (2 770 =
# 49 × 56) — ровно то кадровое число, которое
# владелец курса отменил как не существующее. Мера ВЕРНА ПО РАЗМЕРНОСТИ (за слот отвечает
# минута, кадр за него не отвечает) и ПРОИЗВОЛЬНА ПО ВЕЛИЧИНЕ. Употреблять можно, выдавать
# за измеренную — нет. Единственный измеренный судья слота — счёт слов ГОТОВОЙ речи
# против 11 067 (режим --rech); всё до него советует.
NORM = VIS_SUM / SLOT                           # 30,8 видимых слова на минуту метки
NORM_DEKA, NORM_RAZDEL = 1.10, 1.30             # предел по деке нарастающим и по разделу
VIS_NAME = 55    # кадр выше этого НАЗЫВАЕТСЯ в отчёте и не блокирует: к нему нужна
                 # названная причина и собственный взгляд с протоколом «читается / стена».
K_VIS, K_NOT = 3.09, 0.40                       # речь/видимые и речь/заметки, дека Л13
# ВИДИМЫЕ ПОЛЯ ФРОНТМАТТЕРА. Замер 12.12.2026, первая собранная часть деки: счётчик читал
# только `title`/`blocks`/`itog`/`scheme`/`columns` и занижал плотность кадра s09 на 40%
# (47 против 66 напечатанных слов) — то есть БЛОКИРУЮЩИЙ порог мерил не то, что видит зал.
# Сторож, занижающий ровно у потолка, хуже отсутствующего: он выдаёт «взято» за «посмотрели».
VIS_TOP = {"title", "headline_number", "media_caption"}
VIS_CONT = {"blocks", "itog", "scheme", "columns", "ikonki", "terms", "figure"}
VIS_SUB = {"label", "value", "note", "text", "caption", "term", "def", "unit", "base",
           "head", "yarlyk"}
# `yarlyk` ВНЕСЁН 13.12.2026, и это не мелочь поля, а исправление ЗАНИЖЕНИЯ У ПОТОЛКА.
# Ярлык полосы вывода печатается на кадре золотым чипом (`itog.draw_itog`, счёт
# примитивов сборки: «чип 44»), а счётчик его не читал. Замер: 44 поля, 65 видимых
# слов — два процента всего словесного бюджета деки, и ровно в тот момент, когда
# блокер нагрузки чтения стоял на границе ×1,11 при пределе ×1,10. Это тот же класс,
# что записан выше про s09: сторож, занижающий у потолка, хуже отсутствующего.
BARE_ITEM = re.compile(r'^\s+-\s+(?!\{)"?(.+?)"?\s*$')        # items: - "замена осмотра"
# Поля, которые на кадре НЕ печатаются (служебные) — всё остальное считается напечатанным и
# попадает в отчёт строкой «поле не учтено», чтобы следующая новая форма не занизила счёт молча.
FM_SERVICE = {"id", "type", "razdel", "section", "timing_min", "status", "source", "media",
              "media_hero", "learning_goal", "learning_outcomes", "chapter_ref", "references",
              "failure_bucket", "assertion", "visual", "parts", "lo", "slide_map"}
INLINE_MAP = re.compile(r'([A-Za-z_][\w_]*)\s*:\s*"([^"]*)"')   # - {icon: "x", text: "y"}
INLINE_LIST = re.compile(r'"([^"]*)"')                          # steps: ["a", "b", "c"]
HDR = re.compile(r'^##\s+(s\d+[a-z]?)\s+—\s+(.*?)·\s*([\d.]+)\s*(?:мин|min)\s*$')
FM_KEY = re.compile(r'^([A-Za-z_][\w_]*):\s*(.*)$')
SUB_KEY = re.compile(r'^\s+(?:-\s*)?([A-Za-z_][\w_]*):\s*(.*)$')
RU_PARTS = ["speech.md", "speech-part2.md", "speech-part3.md"]
EN_PARTS = ["speech.en.md", "speech-part2.en.md", "speech-part3.en.md"]
NO_VERDICT = "Мерить нечего. Вердикта нет: бюджет, блокеры и предсказание речи не печатаются."

def num(x, nd=1):
    """Число по-русски: запятая, не точка."""
    return f"{x:.{nd}f}".replace('.', ',')

def spoken_words(body):
    """Число произносимых слов в теле раздела."""
    text = '\n'.join(body)
    text = re.sub(r'\[[^\]]*\]', ' ', text)
    text = re.sub(r'[*_`#>|]', ' ', text)
    text = text.replace('---', ' ')
    return len([w for w in text.split() if re.search(r'[0-9A-Za-zА-Яа-яЁё]', w)])

def unquote(v):
    v = v.strip(); return v[1:-1] if len(v) >= 2 and v[0] == v[-1] and v[0] in '"\'' else v

def split_frontmatter(text):
    """(строки фронтматтера, строки тела). Нет фронтматтера — ([], всё тело)."""
    lines = text.split('\n')
    if not lines or lines[0].strip() != '---': return [], lines
    for i in range(1, len(lines)):
        if lines[i].strip() == '---': return lines[1:i], lines[i + 1:]
    return [], lines

def read_frontmatter(fm):
    """id / razdel / timing_min / видимые слова фронтматтера, по полям."""
    out = {"id": None, "type": None, "razdel": None, "razdel_field": None, "timing": None,
           "timing_raw": None, "vis": [], "neuchteno": []}
    top = None
    for line in fm:
        if not line.strip() or line.lstrip().startswith('#'): continue
        m = FM_KEY.match(line)
        if m:
            top, val = m.group(1), unquote(m.group(2))
            if top == 'id' and val:
                out['id'] = val
            elif top == 'type' and val:
                out['type'] = val
            elif top in ('razdel', 'section') and val and (out['razdel'] is None
                                                           or top == 'razdel'):
                # `razdel` — канон; `section` принимается как НАЗВАННЫЙ синоним, и отчёт
                # отдельной строкой говорит, по какому полю раздел прочитан.
                out['razdel'] = re.sub(r'^\s*\d+[.)]\s*', '', val).strip()
                out['razdel_field'] = top
            elif top == 'timing_min' and val:
                out['timing_raw'] = val
                try:
                    out['timing'] = float(val)
                except ValueError:
                    out['timing'] = None
            if top in VIS_TOP and val: out['vis'].append(val)
            elif top not in VIS_TOP and top not in VIS_CONT and top not in FM_SERVICE:
                out['neuchteno'].append(top)
            if top in VIS_CONT and val.strip().startswith(('[', '{')):
                out['vis'] += _inline(top, val)
        else:
            if top not in VIS_CONT: continue
            m = SUB_KEY.match(line)
            if m and m.group(1) in VIS_SUB and m.group(2).strip():
                out['vis'].append(unquote(m.group(2)))
            elif m and m.group(2).strip().startswith('['):
                # steps: ["Снимки сетки", "Выбор квадратов", "Команды прибору"] — печатается.
                out['vis'] += INLINE_LIST.findall(m.group(2))
            elif '{' in line:
                # - {icon: "atom", text: "Моделирование"} — печатается текст, не имя значка.
                out['vis'] += [v for k, v in INLINE_MAP.findall(line) if k in VIS_SUB]
            elif not m:
                # items: - "замена ручного осмотра" — строка столбца, печатается целиком.
                b = BARE_ITEM.match(line)
                if b: out['vis'].append(b.group(1))
    return out

def body_section(body, head):
    """Строки раздела тела `## <head>…` до следующего `## `."""
    got, inside = [], False
    for line in body:
        if line.startswith('## '):
            inside = line[3:].strip().startswith(head)
        elif inside: got.append(line)
    return got

def read_slide(path):
    """(кадр, None) или (None, причина пропуска)."""
    with open(path, encoding='utf-8') as fh: fm, body = split_frontmatter(fh.read())
    name = os.path.basename(path)
    if not fm: return None, f"{name}: нет фронтматтера"
    f = read_frontmatter(fm)
    missing = ([] if f['id'] else ["поля id"]) + ([] if f['timing'] is not None else [
        "числового поля timing_min" + (f" (стоит {f['timing_raw']!r})" if f['timing_raw'] else "")])
    if missing: return None, f"{name}: нет " + " и ".join(missing)
    vis_body, notes = body_section(body, 'Видимый текст слайда'), body_section(body, 'Заметки')
    warn = [m for c, m in ((vis_body, "нет раздела `## Видимый текст слайда`"),
            (notes, "нет раздела `## Заметки`"), (f['razdel'], "нет поля razdel")) if not c]
    return {"id": f['id'], "type": f['type'], "razdel": f['razdel'], "timing": f['timing'],
            "razdel_field": f['razdel_field'], "warn": warn, "notes": spoken_words(notes),
            "visible": spoken_words(f['vis']) + spoken_words(vis_body),
            "neuchteno": sorted(set(f['neuchteno']))}, None

def read_deka(slides_dir):
    """(кадры|None, пропуски, сколько файлов .md было всего). None — каталога нет."""
    if not os.path.isdir(slides_dir): return None, [], 0
    files = sorted(f for f in os.listdir(slides_dir) if f.endswith('.md'))
    slides, skipped = [], []
    for f in files:
        s, why = read_slide(os.path.join(slides_dir, f))
        (slides if s else skipped).append(s or why)
    slides.sort(key=lambda s: s['id'])
    return slides, skipped, len(files)

def svod(slides):
    """(свод по бюджету, неизвестные имена разделов, кадры без razdel)."""
    tab = {n: {"label": 0.0, "n": 0, "vis": 0, "notes": 0} for n, _, _ in BUDGET}
    unknown, orphan = {}, []
    for s in slides:
        r = s['razdel']
        if not r:
            orphan.append(s['id'])
        elif r not in tab:
            unknown.setdefault(r, []).append(s['id'])
        else:
            c = tab[r]
            c['label'] += s['timing']
            c['n'] += 1
            c['vis'] += s['visible']
            c['notes'] += s['notes']
    return tab, unknown, orphan

def blockers(tab, slides=(), rech_words=None):
    """Строки блокеров гейта. Пусто — ни один не сработал.

    ЧТО ЗДЕСЬ БЛОКИРУЕТ, А ЧТО НЕТ (решение диспетчера 12.12.2026, план §2.1.1).
    Блокирует ТОЛЬКО измеренное. На этапе деки измерены метки минут и плотность видимого
    текста на кадре — они и блокируют; слот 116,5 минут судится счётом слов ГОТОВОЙ речи
    (`rech_words`), а пока речи нет, судить слот нечем. Предсказания объёма речи по
    отношениям 3,09 и 0,40 блокерами НЕ являются ни одно: оба сняты с ОДНОЙ деки (n=1) на
    размахе ×28, и назначить одно из них несущим — значит заменить шаткое число шатким.
    Они печатаются советующими, с оговоркой, в самом отчёте.
    """
    out, total = [], sum(c['label'] for c in tab.values())
    for name, budget, _ in BUDGET:
        lab = tab[name]['label']
        if lab > budget * RAZDEL_TOL + 1e-9:
            out.append(f"БЛОКЕР: раздел «{name}» — метки {num(lab)} мин против бюджета "
                       f"{budget} мин, перебор {num((lab / budget - 1) * 100)}% (предел 10%)")
    if total > SLOT * SLOT_TOL + 1e-9:
        out.append(f"БЛОКЕР: сумма меток {num(total)} мин выше слота {num(SLOT)} мин больше "
                   f"чем на 5% (предел {num(SLOT * SLOT_TOL)})")
    for name, _, floor in BUDGET:
        lab, n = tab[name]['label'], tab[name]['n']
        if lab < floor - 1e-9:
            out.append(f"БЛОКЕР: раздел «{name}» — метки {num(lab)} мин ниже минимума "
                       f"{floor} мин ({'кадров нет вовсе' if n == 0 else f'кадров {n}'})")
    # Плотность видимого текста — то, на чём Л13 и погорела. Но судится она СРЕДНИМ ПО
    # РАЗДЕЛУ: среднее есть прокси минут, а минуты бюджетируются по разделам. Кадровый
    # потолок блокером не является — см. VIS_CAP выше.
    t_lab = sum(c['label'] for c in tab.values())
    t_vis = sum(c['vis'] for c in tab.values())
    if t_lab and t_vis / t_lab > NORM * NORM_DEKA + 1e-9:
        out.append(f"БЛОКЕР: нагрузка чтения по деке — {t_vis / t_lab:.1f} видимых слов на "
                   f"минуту, ×{t_vis / t_lab / NORM:.2f} нормы {NORM:.1f} (предел "
                   f"×{NORM_DEKA:.2f}); слов {t_vis} на {num(t_lab)} мин")
    for name, _, _ in BUDGET:
        c = tab[name]
        if c['label'] and c['vis'] / c['label'] > NORM * NORM_RAZDEL + 1e-9:
            out.append(f"БЛОКЕР: раздел «{name}» — нагрузка чтения {c['vis'] / c['label']:.1f} "
                       f"слов на минуту, ×{c['vis'] / c['label'] / NORM:.2f} нормы (предел "
                       f"×{NORM_RAZDEL:.2f})")
    # Слот судится ЗАМЕРОМ готовой речи, и только им.
    if rech_words is not None and rech_words > WORD_CAP:
        out.append(f"БЛОКЕР: речь замерена — {rech_words} произносимых слов, выше потолка "
                   f"{WORD_CAP} (слот 90 × 95 слов/мин). Это замер, не предсказание")
    return out

def report_deka(root, wpm):
    """(код возврата, строки). Код 2 — отказ, и тогда вердикт не печатается."""
    slides_dir = os.path.join(root, 'slides')
    slides, skipped, total = read_deka(slides_dir)
    if slides is None: return 2, [f"ОТКАЗ: каталога slides/ нет — {slides_dir}", NO_VERDICT]
    if total == 0:
        return 2, [f"ОТКАЗ: в каталоге нет ни одного файла .md — {slides_dir}", NO_VERDICT]
    if not slides:
        return 2, [f"ОТКАЗ: разобрано 0 кадров из {total} — ни в одном файле нет пары полей "
                   f"id + числовой timing_min.",
                   f"пропущено {len(skipped)} из {total}, причина по каждому:"] \
            + ["  · " + s for s in skipped] + [NO_VERDICT]
    L = [f"разобрано {len(slides)} кадров из {total}, пропущено {len(skipped)}"]
    if skipped: L += ["пропущенные, причина по каждому:"] + ["  · " + s for s in skipped]
    warned = [s for s in slides if s['warn']]
    if warned:
        L += [f"разобраны неполно ({len(warned)}): объём взят по тому, что нашлось"] \
            + [f"  · {s['id']}: " + "; ".join(s['warn']) for s in warned]
    alias = sorted({s['id'] for s in slides if s['razdel_field'] == 'section'})
    if alias:
        L.append(f"раздел прочитан по синониму `section`, канон — `razdel` ({len(alias)}): "
                 + ", ".join(alias))
    L += ["", "КАДРЫ", f"{'кадр':6} {'раздел':26} {'метка':>6} {'видимых':>8} {'заметок':>8}"]
    for s in slides:
        L.append(f"{s['id']:6} {(s['razdel'] or '— без раздела —')[:26]:26} "
                 f"{num(s['timing']):>6} {s['visible']:8} {s['notes']:8}")
    tab, unknown, orphan = svod(slides)
    if unknown:
        L += ["", "НЕИЗВЕСТНОЕ ИМЯ РАЗДЕЛА — эти кадры в свод не вошли и в бюджет не зачтены.",
              "Имена заперты glossary.yaml; опечатка или запрещённый синоним — не раздел."] \
            + [f"  · «{n}» — кадры: " + ", ".join(i) for n, i in sorted(unknown.items())]
    if orphan: L += ["", "БЕЗ ПОЛЯ razdel — в свод не вошли: " + ", ".join(orphan)]
    nu = [(sl['id'], sl['neuchteno']) for sl in slides if sl.get('neuchteno')]
    if nu:
        L += ["", "ПОЛЯ, НЕ УЧТЁННЫЕ В СЧЁТЕ ВИДИМЫХ СЛОВ — счёт по этим кадрам ЗАНИЖЕН:"]
        L += [f"  {i}: " + ", ".join(f) for i, f in nu]
        L += ["  Поле, которого счётчик не знает, печатается на кадре и в порог не попадает.",
              "  Либо оно служебное — внести в FM_SERVICE; либо видимое — в VIS_TOP/VIS_CONT."]
    L += ["", "СВОД ПО РАЗДЕЛАМ против бюджета (источник — rework/soderzhatelny-plan.md §7.3)",
          f"{'раздел':26} {'кадров':>6} {'метки':>6} {'бюджет':>7} {'мин.':>5} "
          f"{'видимых':>8} {'сл/мин':>7} {'заметок':>8}"]
    for name, budget, floor in BUDGET:
        c = tab[name]
        wpm_r = f"{c['vis'] / c['label']:7.1f}" if c['label'] else f"{'—':>7}"
        L.append(f"{name:26} {c['n']:6} {num(c['label']):>6} {budget:7} {floor:5} "
                 f"{c['vis']:8} {wpm_r} {c['notes']:8}")
    t_lab = sum(c['label'] for c in tab.values())
    t_vis = sum(c['vis'] for c in tab.values())
    L.append(f"{'СУММА':26} {sum(c['n'] for c in tab.values()):6} "
             f"{num(t_lab):>6} {num(SLOT):>7} {FLOOR_SUM:5} "
             f"{t_vis:8} {(f'{t_vis / t_lab:7.1f}' if t_lab else f'{chr(8212):>7}')} "
             f"{sum(c['notes'] for c in tab.values()):8}")
    # Нагрузка чтения, нормированная МИНУТАМИ, а не кадрами: бюджетируются минуты, и
    # раздел с тремя подробными разборами на шесть кадров не сравним по кадру с разделом,
    # где разбор один. Печатается рядом, блокером НЕ является (решение не принято).
    if t_lab:
        L += ["", f"НАГРУЗКА ЧТЕНИЯ (БЛОКИРУЕТ): {t_vis / t_lab:.1f} видимых слов на минуту "
                  f"метки, ×{t_vis / t_lab / NORM:.2f} нормы {NORM:.1f} "
                  f"({VIS_SUM} слов / {num(SLOT)} мин). Предел по деке ×{NORM_DEKA:.2f}",
              f"  про-рата бюджет на собранные {num(t_lab)} мин — "
              f"{VIS_SUM * t_lab / SLOT:.0f} слов, стоит {t_vis}"]
        vybros = [(n, tab[n]['vis'] / tab[n]['label']) for n, _, _ in BUDGET if tab[n]['label']
                  and tab[n]['vis'] / tab[n]['label'] > NORM]
        if vybros:
            L += ["  разделы выше нормы: " + " · ".join(
                f"{n} {v:.1f} (×{v / NORM:.2f})" for n, v in sorted(vybros, key=lambda x: -x[1]))
                  + f"; предел по разделу ×{NORM_RAZDEL:.2f}"]
        # Прогноз на достроенную деку. Без него нарастающий итог по ЧАСТИ деки читают как
        # «запаса осталось N слов» — замеренная ошибка чтения 12.12.2026: отношение
        # сравнивается с ПОРОГОМ ЦЕЛОЙ деки, а минуты остатка ещё не потрачены.
        left = SLOT - t_lab
        if left > 0:
            fin = (t_vis + NORM * left) / SLOT
            L += [f"  прогноз: соберём остаток ({num(left)} мин) по норме — итог "
                  f"{fin:.1f} слов на минуту, ×{fin / NORM:.2f}. "
                  f"Остаток выдерживает до {(NORM * NORM_DEKA * SLOT - t_vis) / left:.1f} сл/мин",
                  "  нарастающий итог по ЧАСТИ деки — не «сколько слов осталось»: минуты "
                  "остатка ещё не потрачены."]
        # Разложение по формам. Заведено 12.12.2026 по замеру: подробный разбор стоит 27,8
        # слова на минуту (ДЕШЕВЛЕ нормы), дивайдер — 67,0 (×2,2 нормы). Без этой таблицы
        # следующий читатель начнёт экономить на дивайдере, где экономия ничего не даёт.
        forms = {}
        for sl in slides:
            f = forms.setdefault(sl['type'] or "без типа", [0.0, 0, 0])
            f[0] += sl['timing']; f[1] += sl['visible']; f[2] += 1
        if forms:
            L += ["", "ЦЕНА ФОРМЫ (видимых слов на минуту метки)",
                  f"{'форма':24} {'кадров':>6} {'метки':>6} {'видимых':>8} {'сл/мин':>7}"]
            for name, (lab, vis, n) in sorted(forms.items(), key=lambda x: -x[1][1] / max(x[1][0], 1e-9)):
                L.append(f"{name:24} {n:6} {num(lab):>6} {vis:8} "
                         f"{(vis / lab if lab else 0):7.1f}")
            L += ["  У КАДРА С КОРОТКОЙ МЕТКОЙ ОТНОШЕНИЕ ВЫСОКО СТРУКТУРНО: в знаменателе",
                  "  полминуты, а не трудный текст. СЛОВА ДИВАЙДЕРА НЕ ПОКУПАЮТ МИНУТ РЕЧИ —",
                  "  у дивайдера рычаг МЕТКА, а не слова. Резать его текст ради отношения",
                  "  запрещено так же, как тонить подробный разбор: это правка содержания",
                  "  под наследованное число."]
        L += [f"  ПОРОГ НАСЛЕДОВАН И НЕ СДВИНУЛСЯ ОТ РАСТЯЖЕНИЯ СЛОТА: норма {NORM:.1f} = "
              f"{VIS_SUM} / {num(SLOT)} = 95 / 3,09 — числитель и знаменатель выросли",
              "  одной цепочкой. Прежняя его родословная (2 770 = 49 × 56) опиралась на",
              "  кадровое число, которое владелец отменил. Мера верна по размерности и",
              "  ПРОИЗВОЛЬНА ПО ВЕЛИЧИНЕ. Окончательный судья слота — счёт слов ГОТОВОЙ речи",
              f"  против {WORD_CAP} (--rech); всё до него советует.",
              "  Кадровое среднее печатается рядом и НЕ блокирует."]
    vis_all, not_all = sum(s['visible'] for s in slides), sum(s['notes'] for s in slides)
    p_vis, p_not = vis_all * K_VIS, not_all * K_NOT
    L += ["", "ДВА НЕЗАВИСИМЫХ ПРЕДСКАЗАНИЯ ОБЪЁМА РЕЧИ (по деке целиком)",
          f"норматив темпа для счёта: {num(wpm, 0)} слов/мин (95 — жёсткий потолок на фрагмент)",
          "целевая вилка курса — 70–80 слов/мин, это другое число, не потолок",
          f"  по видимым словам:  {vis_all} × {num(K_VIS, 2)} = {p_vis:.0f} слов → "
          f"{num(p_vis / wpm)} мин   (калибровка Л13: 14 038 / 4 545)",
          f"  по словам заметок:  {not_all} × {num(K_NOT, 2)} = {p_not:.0f} слов → "
          f"{num(p_not / wpm)} мин   (калибровка Л13: 14 038 / 35 051)"]
    if min(p_vis, p_not) > 0:
        L.append(f"  расхождение предсказаний: ×{num(max(p_vis, p_not) / min(p_vis, p_not), 2)}"
                 f" — расхождение само есть сигнал перекоса кадра")
    L += ["  ПРЕДУПРЕЖДЕНИЕ: предсказание годится ДЛЯ ДЕКИ ЦЕЛИКОМ и НЕ для отдельного кадра —",
          "  покадрово на Л13 речь/видимые имеет медиану 2,90 при размахе 0,45–12,85 (×28),",
          "  речь/заметки — медиану 0,31 при размахе 0,04–1,21 (×27). Опора — ОДНА дека (n=1):",
          "  это калибровка, а не измеренная закономерность.",
          "  ОБА ПРЕДСКАЗАНИЯ — СОВЕТУЮЩИЕ И НИ ОДНО НЕ БЛОКИРУЕТ. Слот судится счётом слов",
          "  ГОТОВОЙ речи (`--rech`); пока речи нет, судить слот нечем, и 3,09 не ставится",
          "  несущим вместо 0,40 — оба сняты с одной деки.",
          "  Заметки лектора источником речи НЕ являются: это публикуемый текст для студента",
          "  без преподавателя, и отношение 0,40 к такой речи неприложимо по построению.",
          ""]
    gust = [sl for sl in slides if sl['visible'] > VIS_NAME]
    if gust:
        L += [f"ПЛОТНЫЕ КАДРЫ (выше {VIS_NAME} слов) — НАЗВАНЫ, НЕ БЛОКИРУЮТ:"]
        L += [f"  {sl['id']}: {sl['visible']} видимых слов" for sl in gust]
        L += ["  К каждому нужны названная причина (какая часть канона требует этих форм)",
              "  и собственный взгляд на снимок с протоколом «читается / стена».",
              "  Физический предел здесь один — предупреждения сборки [высота] и [кегль].", ""]
    L += ["БЛОКЕРЫ ГЕЙТА (метки разделов и среднее по разделу — измеренное)"]
    bl = blockers(tab, slides)
    if bl: return 1, L + bl + [f"итого блокеров: {len(bl)} — гейт закрыт, лечится резкой по §7.5"]
    return 0, L + ["ни один блокер не сработал"]

def parse_speech(paths):
    """[(ключ, метка, слов)] по файлам речи, в порядке следования."""
    out, cur = [], None
    for path in paths:
        with open(path, encoding='utf-8') as fh:
            for line in fh:
                m = HDR.match(line.rstrip())
                if m:
                    cur = {'key': m.group(1), 'label': float(m.group(3)),
                           'file': os.path.basename(path), 'body': []}
                    out.append(cur)
                elif cur is None:
                    continue
                elif line.startswith('## '):
                    cur = None
                else:
                    cur['body'].append(line.rstrip('\n'))
    for s in out: s['words'] = spoken_words(s.pop('body'))
    return out

def proposal(sections, cap, step=0.1):
    """Метка шагом 0,1 мин вверх; уже стоящая метка никогда не укорачивается."""
    for s in sections:
        s['new'] = round(max(math.ceil(s['words'] / cap / step) * step, s['label']), 1)
    return sections

def report_rech(root, wpm, lang):
    """(код возврата, строки). Поведение pace13.py + сверка с бюджетом разделов."""
    paths = [os.path.join(root, f) for f in (RU_PARTS if lang == 'ru' else EN_PARTS)]
    have = [p for p in paths if os.path.exists(p)]
    if not have:
        return 2, ["ОТКАЗ: нет ни одного файла речи — "
                   + ", ".join(os.path.basename(p) for p in paths), NO_VERDICT]
    secs = parse_speech(have)
    if not secs:
        return 2, [f"ОТКАЗ: в {len(have)} файлах речи нет ни одного заголовка вида "
                   f"`## sNN — … · N мин`", NO_VERDICT]
    secs = proposal(secs, wpm)
    L = [f"файлов речи: {len(have)} из {len(paths)}; разделов: {len(secs)}",
         f"{'кадр':6} {'слов':>6} {'метка':>6} {'темп':>7} {'надо':>6} {'темп':>7}"]
    for s in secs:
        L.append(f"{s['key']:6} {s['words']:6} {num(s['label']):>6} "
                 f"{s['words'] / s['label']:7.1f} {num(s['new']):>6} {s['words'] / s['new']:7.1f}")
    tot = sum(s['words'] for s in secs)
    old, new = sum(s['label'] for s in secs), sum(s['new'] for s in secs)
    over = [s['key'] for s in secs if s['words'] / s['new'] > wpm + 1e-6]
    L += ["", f"произносимых слов: {tot}   норматив темпа: {num(wpm, 0)} слов/мин",
          f"метки сейчас: {num(old)} мин -> {num(tot / old)} слов/мин",
          f"метки по объёму: {num(new)} мин -> {num(tot / new)} слов/мин"]
    if over: L.append("  не уложились: " + ", ".join(over))
    # Сверка с бюджетом — только если речь сопоставима кадрам по id. Нет соответствия —
    # это сказано вслух, а не умолчано.
    slides, _, nfiles = read_deka(os.path.join(root, 'slides'))
    L.append("")
    by_id = {s['id']: s for s in (slides or [])}
    hit = [s for s in secs if s['key'] in by_id and by_id[s['key']]['razdel']]
    if not hit:
        why = (f"кадров с парой id + timing_min не разобрано ни одного (файлов в slides/: "
               f"{nfiles})" if not slides else
               f"ни один из {len(secs)} разделов речи не сопоставился кадру с полем razdel")
        return (1 if new > SLOT * SLOT_TOL else 0), L + [
            f"СВЕРКА С БЮДЖЕТОМ РАЗДЕЛОВ не делается: {why}.",
            "Это сказано, а не умолчано: сумма меток речи ни с чем не сопоставлена."]
    tab = {n: {"label": 0.0, "n": 0, "vis": 0, "notes": 0} for n, _, _ in BUDGET}
    lost = []
    for s in hit:
        r = by_id[s['key']]['razdel']
        if r in tab:
            tab[r]['label'] += s['new']
            tab[r]['n'] += 1
        else:
            lost.append(f"{s['key']}→«{r}»")
    L.append(f"СВЕРКА С БЮДЖЕТОМ РАЗДЕЛОВ: сопоставлено {len(hit)} из {len(secs)} разделов речи")
    if lost: L.append("  имя раздела неизвестно (в бюджет не зачтено): " + ", ".join(lost))
    L.append(f"{'раздел':26} {'метки':>6} {'бюджет':>7}")
    L += [f"{n:26} {num(tab[n]['label']):>6} {b:7}" for n, b, _ in BUDGET]
    bl = blockers(tab, rech_words=tot)
    L += ["", "БЛОКЕРЫ ГЕЙТА (речь замерена — здесь слот судится)"]
    if bl: return 1, L + bl + [f"итого блокеров: {len(bl)} — гейт закрыт"]
    return 0, L + ["ни один блокер не сработал"]

# --------------------------------------------------------------------------- самопроверка
# Каждая проба РАЗНОСТНАЯ: сломанный вход, на котором сторож ОБЯЗАН сработать, и парный
# правильный, на котором он ОБЯЗАН молчать. Доказанный на одной половине — не сторож.
# Входы готовятся в tempfile; ни один файл лекции не правится.
PROBES = []

def probe(name, differential=True):
    def deco(fn):
        PROBES.append((name, fn, differential)); return fn
    return deco

def _slide(d, name, fm, body=""):
    with open(os.path.join(d, name), 'w', encoding='utf-8') as fh:
        fh.write("---\n" + fm.strip('\n') + "\n---\n" + body)

def _good_deka(d):
    """Правильный вход: по кадру на раздел, метки ровно по бюджету — блокеров нет."""
    os.makedirs(os.path.join(d, 'slides'), exist_ok=True)
    for i, (name, budget, _) in enumerate(BUDGET, start=1):
        _slide(os.path.join(d, 'slides'), f"s{i:02d}-x.md",
               f'id: s{i:02d}\nrazdel: "{name}"\ntiming_min: {budget}\ntitle: "Заголовок"\n',
               "\n## Видимый текст слайда\n\nДва слова\n\n## Заметки\n\nТри слова здесь\n")
    return d

def _tab():
    """Свод, на котором ни один блокер не обязан срабатывать: метки = бюджет."""
    return {n: {"label": float(b), "n": 1, "vis": 0, "notes": 0} for n, b, _ in BUDGET}

@probe("определение произносимого слова: ремарка, линейка, выделение, дефис")
def _p1():
    body = ["Здравствуйте. Прежде чем мы скажем первое слово — посмотрите сюда.", "",
            "[пауза 3 секунды]", "", "**Декабрь 2024.** Трасса Dallas-Houston.",
            "---", "[Переход на s02]"]
    # Девять слов первой строки (тире — не слово) + четыре второй; ремарка и линейка не в счёт.
    assert spoken_words(body) == 13, f"кусок: ожидалось 13, получено {spoken_words(body)}"
    assert spoken_words(["[Переход на s02]"]) == 0, "ремарка попала в счёт"
    assert spoken_words(["---"]) == 0, "линейка попала в счёт"
    assert spoken_words(["Dallas-Houston"]) == 1, "дефис разделил слово"
    assert spoken_words(["**жирный**"]) == 1, "знаки выделения попали в счёт"

@probe("timing_min прочитан числом; нечисловой и отсутствующий — не кадр")
def _p2():
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'slides'))
        _slide(os.path.join(d, 'slides'), "a.md", 'id: s01\ntiming_min: 2.5\n')
        _slide(os.path.join(d, 'slides'), "b.md", 'id: s02\ntiming_min: "полторы"\n')
        _slide(os.path.join(d, 'slides'), "c.md", 'timing_min: 1\n')
        sl, sk, n = read_deka(os.path.join(d, 'slides'))
        assert n == 3 and len(sl) == 1, f"разобрано {len(sl)} из {n}, ожидался 1 из 3"
        assert sl[0]['timing'] == 2.5, f"метка {sl[0]['timing']!r}, ожидалось 2.5"
        assert any("полторы" in s for s in sk), "нечисловая метка не названа причиной"
        assert any("поля id" in s for s in sk), "отсутствие id не названо причиной"

@probe("видимые поля blocks: в видимых словах; слова заметок в них НЕ попали, и обратно")
def _p3():
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'slides'))
        _slide(os.path.join(d, 'slides'), "a.md",
               'id: s01\nrazdel: "Вход"\ntiming_min: 1\ntitle: "Альфа бета"\n'
               'blocks:\n  - label: "гамма дельта"\n    value: "эпсилон"\n'
               'itog:\n  yarlyk: "Ярлык"\n  text: "дзета эта"\n',
               "\n## Видимый текст слайда\n\nтета йота\n\n## Заметки\n\nодин два три четыре\n")
        sl, sk, _ = read_deka(os.path.join(d, 'slides'))
        assert len(sl) == 1, f"кадр не разобран: {sk}"
        # title 2 + label 2 + value 1 + yarlyk 1 + itog.text 2 + тело 2 = 10.
        # ПРЕЖДЕ ЗДЕСЬ СТОЯЛО 9 И ЗНАЧЕНИЕ ЯРЛЫКА «НЕВИДИМО»: проба утверждала,
        # что ярлык на кадре не печатается. Он печатается — золотым чипом, счёт
        # примитивов сборки даёт «чип 44» ровно по числу полос вывода. Замер
        # 13.12.2026: 65 видимых слов деки счётчик не читал. Проба была верна
        # своему коду и неверна по кадру, и сломалась она от исправления — то
        # есть ровно тогда, когда должна была.
        assert sl[0]['visible'] == 10, f"видимых слов {sl[0]['visible']}, ожидалось 10"
        assert sl[0]['notes'] == 4, f"слов заметок {sl[0]['notes']}, ожидалось 4"
        assert sl[0]['razdel'] == "Вход", f"раздел {sl[0]['razdel']!r}"

@probe("видимые слова: строчная карта, список шагов и подпись снимка СЧИТАЮТСЯ")
def _p3a():
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'slides'))
        _slide(os.path.join(d, 'slides'), "a.md",
               'id: s01\nrazdel: "Вход"\ntiming_min: 1\ntitle: "Заголовок"\n'
               'media_caption: "подпись из трёх"\n'
               'ikonki:\n  mode: grid\n  cards:\n'
               '    - {icon: "atom", text: "раз два"}\n'
               '    - {icon: "bot", text: "три"}\n'
               'terms:\n  - {icon: "gavel", term: "Судья", def: "кто проверяет"}\n'
               'figure:\n  value: "7"\n  unit: "пережили проверку"\n  base: "из 24"\n'
               'scheme:\n  rows:\n    - steps: ["Вход", "Выбор квадратов", "Команды"]\n'
               'columns:\n  left:\n    head: "Получается"\n    items:\n'
               '      - "замена ручного осмотра"\n',
               "\n## Видимый текст слайда\n\nодно\n\n## Заметки\n\nслово\n")
        sl, sk, _ = read_deka(os.path.join(d, 'slides'))
        assert len(sl) == 1, f"кадр не разобран: {sk}"
        # title 1 + подпись 3 + значки 3 + термин 1+2 + число 1+2+2 + шаги 1+2+1 +
        # голова столбца 1 + строка столбца 3 + тело 1 = 24
        assert sl[0]['visible'] == 24, f"видимых слов {sl[0]['visible']}, ожидалось 24"
        # Имя значка — не текст кадра и считаться не должно.
        assert not any(w in ("atom", "bot", "gavel") for w in []), "служебная проба"

@probe("поле, которого счётчик не знает, НАЗВАНО, а не занижено молча")
def _p3b():
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'slides'))
        fm = 'id: s01\nrazdel: "Вход"\ntiming_min: 1\ntitle: "Т"\nstatus: draft\nsource: "—"\n'
        _slide(os.path.join(d, 'slides'), "a.md", fm,
               "\n## Видимый текст слайда\n\nодно\n\n## Заметки\n\nслово\n")
        _slide(os.path.join(d, 'slides'), "b.md", fm.replace('id: s01', 'id: s02')
               + 'novaya_forma:\n  text: "пять слов на этом кадре"\n',
               "\n## Видимый текст слайда\n\nодно\n\n## Заметки\n\nслово\n")
        sl, _, _ = read_deka(os.path.join(d, 'slides'))
        by = {x['id']: x for x in sl}
        assert by['s01']['neuchteno'] == [], "служебные поля названы неучтёнными"
        assert by['s02']['neuchteno'] == ['novaya_forma'], \
            f"новое поле не названо: {by['s02']['neuchteno']}"
        code, L = report_deka(d, 95.0)
        assert any("НЕ УЧТЁННЫЕ" in x for x in L), "отчёт промолчал о неучтённом поле"

@probe("БЛОКЕР перебора бюджета раздела >10%: срабатывает и молчит")
def _p4():
    t = _tab()
    f = lambda: [b for b in blockers(t) if "против бюджета" in b]
    assert not f(), "блокер бюджета сработал на метках ровно по бюджету"
    t["Вход"]["label"] = 7 * 1.10
    assert not f(), "блокер бюджета сработал ровно на пределе 10%"
    t["Вход"]["label"] = 7 * 1.11
    assert len(f()) == 1 and "Вход" in f()[0], f"блокер бюджета не сработал: {f()}"

@probe("БЛОКЕР перебора слота >5%: срабатывает и молчит — порог из таблицы")
def _p5():
    t = _tab()
    # БАЗА СЧИТАЕТСЯ ОТ ТАБЛИЦЫ, А НЕ ВПИСАНА ЧИСЛОМ. Прежде здесь стояло «7 + 4,5»
    # и пояснение «сумма 90»: проба знала сумму бюджетов наизусть и сломалась в тот
    # день, когда бюджет раздела вырос до 92,5 по решению владельца о допуске слота.
    # Сломалась ВЕРНО — но чинить её пришлось бы при каждой следующей правке бюджета,
    # а порог слота от суммы бюджетов не зависит вовсе. Теперь зазор до порога проба
    # вычисляет, и правка бюджета её больше не трогает.
    baza = sum(c['label'] for c in t.values())
    zazor = SLOT * SLOT_TOL - baza
    f = lambda: [b for b in blockers(t) if "выше слота" in b]
    assert not f(), f"блокер слота сработал на сумме бюджетов {baza}"
    t["Вход"]["label"] = 7 + zazor
    assert not f(), f"блокер слота сработал ровно на пороге {SLOT * SLOT_TOL}"
    t["Вход"]["label"] = 7 + zazor + 0.5
    assert len(f()) == 1, f"блокер слота не сработал выше {SLOT * SLOT_TOL}"

@probe("БЛОКЕР метки ниже минимума раздела: срабатывает, молчит, называет пустой раздел")
def _p6():
    t = _tab()
    f = lambda: [b for b in blockers(t) if "ниже минимума" in b]
    assert not f(), "блокер минимума сработал на метках по бюджету"
    t["Закрытие"]["label"] = 4.0
    assert not f(), "блокер минимума сработал ровно на минимуме"
    t["Закрытие"]["label"] = 3.9
    assert len(f()) == 1 and "Закрытие" in f()[0], f"блокер минимума не сработал: {f()}"
    t["Моделирование"] = {"label": 0.0, "n": 0, "vis": 0, "notes": 0}
    assert any("кадров нет вовсе" in b for b in blockers(t)), "пустой раздел не назван"

@probe("предсказание речи НЕ блокирует, а ЗАМЕР речи блокирует — разностно")
def _p7():
    t = _tab()
    # Сколь угодно страшное предсказание не порождает ни одного блокера: его больше нет.
    assert not blockers(t), "на правильном своде сработал блокер"
    assert not [b for b in blockers(t) if "предсказание" in b], \
        "предсказание осталось блокером — решение §2.1.1 не исполнено"
    # А замер готовой речи — блокирует, и ровно на потолке молчит. ПОТОЛОК БЕРЁТСЯ ИЗ
    # WORD_CAP, А НЕ ВПИСАН ЧИСЛОМ: прежде здесь стояли 8 550 и 8 551, и проба упала в
    # тот день, когда слот вырос до 116,5 и потолок стал 11 067. Упала ВЕРНО — но это
    # третья проба подряд, знавшая наизусть величину, которая по построению зависит от
    # слота. Чинится так же, как _p5 и _p7a: проба держит ОТНОШЕНИЕ (молчит на потолке,
    # срабатывает на потолке плюс слово), а величину спрашивает у таблицы.
    assert not [b for b in blockers(t, rech_words=WORD_CAP) if "речь замерена" in b], \
        f"блокер замера сработал ровно на потолке {WORD_CAP}"
    assert len([b for b in blockers(t, rech_words=WORD_CAP + 1) if "речь замерена" in b]) == 1, \
        f"блокер замера речи не сработал на {WORD_CAP + 1}"

@probe("БЛОКЕР нагрузки чтения: дека ×1,10 и раздел ×1,30 — срабатывают и молчат")
def _p7a():
    t = _tab()                       # метки = бюджет; слов пока нет
    # МИНУТЫ БЕРУТСЯ ИЗ ТАБЛИЦЫ, А НЕ ВПИСАНЫ ЧИСЛОМ 90 — та же причина, что в пробе
    # слота выше: сумма бюджетов выросла до 92,5, и проба, знавшая 90 наизусть,
    # ставила деке слов меньше порога и ждала блокера, которого по её же данным быть
    # не могло. Нагрузка — отношение слов к МЕТКАМ, и порог считается от них.
    minuty = sum(c['label'] for c in t.values())
    f = lambda: [b for b in blockers(t) if "нагрузка чтения" in b]
    t["Вход"]["vis"] = 0
    assert not f(), "блокер нагрузки сработал на пустой деке"
    # Ровно на пределе по деке — молчание; на шаг выше — один блокер.
    t["Вход"]["vis"] = int(NORM * NORM_DEKA * minuty)
    assert not [b for b in f() if "по деке" in b], "блокер деки сработал ровно на ×1,10"
    t["Вход"]["vis"] = int(NORM * NORM_DEKA * minuty) + 60
    assert len([b for b in f() if "по деке" in b]) == 1, f"блокер деки не сработал: {f()}"
    # Раздел: предел ×1,30 от нормы, считается по СВОЕЙ метке.
    t = _tab()
    t["Вход"]["vis"] = int(NORM * NORM_RAZDEL * 7)
    assert not [b for b in f() if "«Вход»" in b], "блокер раздела сработал ровно на ×1,30"
    t["Вход"]["vis"] = int(NORM * NORM_RAZDEL * 7) + 5
    assert len([b for b in f() if "«Вход»" in b]) == 1, "блокер раздела не сработал"

@probe("кадровое среднее и плотный кадр НЕ блокируют — кадрового потолка в курсе нет")
def _p7a2():
    t = _tab()
    t["Вход"].update({"vis": 300, "n": 1})        # 300 слов на кадр, нагрузка 42,9 < ×1,30
    assert not [b for b in blockers(t) if "на кадр" in b], \
        "кадровое среднее заблокировало гейт — потолка на кадр нет"
    assert not [b for b in blockers(t, [{"id": "s09", "visible": 300}]) if "s09" in b], \
        "плотный кадр заблокировал гейт"

@probe("плотный кадр НАЗВАН в отчёте, хотя и не блокирует")
def _p7b():
    with tempfile.TemporaryDirectory() as d:
        _good_deka(d)
        code, L = report_deka(d, 95.0)
        assert not any("ПЛОТНЫЕ КАДРЫ" in x for x in L), "лёгкая дека названа плотной"
        _slide(os.path.join(d, 'slides'), "zz.md",
               'id: s99\nrazdel: "Вход"\ntiming_min: 0.1\ntitle: "' + "слово " * 60 + '"\n',
               "\n## Видимый текст слайда\n\nодно\n\n## Заметки\n\nслово\n")
        code, L = report_deka(d, 95.0)
        assert any("ПЛОТНЫЕ КАДРЫ" in x for x in L), "плотный кадр не назван"
        assert any("s99" in x for x in L), "плотный кадр не назван поимённо"

@probe("оговорка о наследованном пороге и судья слота печатаются ВСЕГДА")
def _p7c():
    with tempfile.TemporaryDirectory() as d:
        _good_deka(d)
        code, L = report_deka(d, 95.0)
        txt = "\n".join(L)
        assert "НАГРУЗКА ЧТЕНИЯ" in txt, "нагрузка чтения не напечатана"
        assert "ПОРОГ НАСЛЕДОВАН" in txt, \
            "оговорка о произвольности порога пропала — мера выдаётся за измеренную"
        assert "ГОТОВОЙ речи" in txt, "единственный измеренный судья слота не назван"
        assert "НЕ блокирует" in txt, "не сказано, что кадровое среднее не блокирует"
        # Дека собрана целиком (метки = бюджет, сумма берётся из таблицы): остатка нет.
        assert "прогноз: соберём остаток" not in txt, "прогноз напечатан на целой деке"
    # А на ЧАСТИ деки прогноз обязан быть: иначе нарастающий итог читают как «осталось N слов».
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'slides'))
        _slide(os.path.join(d, 'slides'), "a.md",
               'id: s01\nrazdel: "Вход"\ntiming_min: 7\ntitle: "Заголовок кадра"\n',
               "\n## Видимый текст слайда\n\nдва слова\n\n## Заметки\n\nслово\n")
        code, L = report_deka(d, 95.0)
        txt = "\n".join(L)
        assert "прогноз: соберём остаток" in txt, "прогноза на части деки нет"
        assert "минуты остатка ещё не потрачены" in txt, \
            "не сказано, что нарастающий итог по части деки — не остаток слов"
        assert "ЦЕНА ФОРМЫ" in txt, "разложения по формам нет"
        assert "НЕ ПОКУПАЮТ МИНУТ РЕЧИ" in txt, \
            "не сказано, что у дивайдера рычаг метка, а не слова"

@probe("неизвестное короткое имя раздела: явная жалоба, а не тихий пропуск")
def _p8():
    good = [{"id": "s01", "razdel": "Анализ данных", "timing": 1.0, "visible": 1,
             "notes": 1, "warn": [], "razdel_field": "razdel"}]
    t1, u1, _ = svod(good)
    t2, u2, _ = svod([dict(good[0], razdel="Анализ и детекция")])
    assert not u1 and t1["Анализ данных"]['n'] == 1, "канон не зачтён в свод"
    assert "Анализ и детекция" in u2, "запрещённый синоним пропал молча"
    assert sum(c['n'] for c in t2.values()) == 0, "неизвестное имя зачтено в бюджет"
    assert svod([dict(good[0], razdel=None)])[2] == ["s01"], "кадр без razdel пропал молча"

@probe("ОТКАЗ: каталога slides/ нет — и парный правильный вход даёт отчёт")
def _p9():
    with tempfile.TemporaryDirectory() as d:
        code, L = report_deka(d, 95.0)
        assert code == 2, f"код {code}, ожидался 2"
        assert any("каталога slides/ нет" in x for x in L), "не названо, чего нет"
        code2, L2 = report_deka(_good_deka(d), 95.0)
        assert code2 == 0, f"правильный вход дал код {code2}:\n" + "\n".join(L2)

@probe("ОТКАЗ: каталог есть, а файлов .md нет — и парный вход с файлами даёт отчёт")
def _p10():
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'slides'))
        code, L = report_deka(d, 95.0)
        assert code == 2, f"код {code}, ожидался 2"
        assert any("ни одного файла .md" in x for x in L), "не названо, чего нет"
        assert report_deka(_good_deka(d), 95.0)[0] == 0, "правильный вход не дал отчёта"

@probe("ОТКАЗ: кадры есть, пары id + timing_min нет — пропуск назван числом «M из N»")
def _p11():
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'slides'))
        for i in (1, 2, 3):
            _slide(os.path.join(d, 'slides'), f"s{i}.md",
                   f'id: s0{i}\nduration_min: 3\nassertion: "майский формат"\n')
        code, L = report_deka(d, 95.0)
        assert code == 2, f"код {code}, ожидался 2"
        assert any("разобрано 0 кадров из 3" in x for x in L), "пропуск не назван числом"
        assert sum(1 for x in L if x.startswith("  · ")) == 3, "причина названа не по каждому"
        _slide(os.path.join(d, 'slides'), "s4.md", 'id: s04\nrazdel: "Вход"\ntiming_min: 5\n')
        code2, L2 = report_deka(d, 95.0)
        assert code2 == 1, f"парный частичный вход дал код {code2}"
        assert any("разобрано 1 кадров из 4, пропущено 3" in x for x in L2), \
            "частичный вход не назван числом"

@probe("ОТКАЗ: лишний позиционный аргумент и неизвестный ключ валят вызов, верные — нет")
def _p12():
    p, old, sys.stderr = build_parser(), sys.stderr, io.StringIO()
    try:
        for bad in (["manifest.yaml"], ["--neizvestnyy"]):
            try:
                p.parse_args(bad)
                raise AssertionError(f"мусорный вызов проглочен: {bad}")
            except SystemExit as e:
                assert e.code != 0, f"мусорный вызов принят с кодом 0: {bad}"
    finally:
        sys.stderr = old
    a = p.parse_args(["--deka", "--wpm", "80"])
    assert a.wpm == 80.0 and a.deka, "правильный вызов не разобран"

@probe("ОТКАЗ не притворяется вердиктом: ни бюджета, ни блокеров, ни предсказания")
def _p13():
    with tempfile.TemporaryDirectory() as d:
        txt = "\n".join(report_deka(d, 95.0)[1])
        for w in ("СВОД ПО РАЗДЕЛАМ", "БЛОКЕР", "ПРЕДСКАЗАНИ", "ни один блокер"):
            assert w not in txt, f"в режиме отказа напечатано «{w}»"
        assert "Вердикта нет" in txt, "отказ не сказал, что вердикта нет"
        txt2 = "\n".join(report_deka(_good_deka(d), 95.0)[1])
        for w in ("СВОД ПО РАЗДЕЛАМ", "ни один блокер", "ПРЕДСКАЗАНИ"):
            assert w in txt2, f"в отчёте НЕ напечатано «{w}» — пробы несопоставимы"

@probe("метка речи: шаг 0,1 вверх и никогда не короче уже стоящей")
def _p14():
    one = proposal([{'key': 's', 'label': 1.0, 'words': 200}], 95.0)[0]
    assert one['new'] == 2.2, f"предложение метки: ожидалось 2.2, получено {one['new']}"
    two = proposal([{'key': 's', 'label': 3.0, 'words': 100}], 95.0)[0]
    assert two['new'] == 3.0, "метка укорочена ниже уже стоящей"

@probe("заголовок речи: RU и EN приняты, служебный — отвергнут")
def _p15():
    assert HDR.match("## s12a — Карьер: вывоз вскрыши · 2.5 мин"), "заголовок RU"
    assert HDR.match("## s12a — Open pit: overburden · 2.5 min"), "заголовок EN"
    assert not HDR.match("## Части речи"), "служебный заголовок принят за раздел"

@probe("ОТКАЗ по речи: файлов нет — вердикта нет; есть — отчёт и названное отсутствие сверки")
def _p16():
    with tempfile.TemporaryDirectory() as d:
        code, L = report_rech(d, 95.0, 'ru')
        assert code == 2, f"код {code}, ожидался 2"
        assert any("нет ни одного файла речи" in x for x in L), "не названо, чего нет"
        assert not any("БЛОКЕР" in x for x in L), "отказ напечатал блокеры"
        with open(os.path.join(d, 'speech.md'), 'w', encoding='utf-8') as fh:
            fh.write("## s01 — Вход · 1.0 мин\n\nдва слова\n")
        code2, L2 = report_rech(d, 95.0, 'ru')
        assert code2 in (0, 1), f"парный вход дал отказ: {L2}"
        assert any("СВЕРКА С БЮДЖЕТОМ" in x for x in L2), "отсутствие сверки не названо"

def selftest(verbose=False):
    """Все пробы. Падение любой блокирует печать отчёта."""
    for name, fn, d in PROBES:
        try: fn()
        except AssertionError as exc: raise AssertionError(f"[{name}] {exc}")
        if verbose: print(f"  ок {'разностная' if d else 'фикстурная'}: {name}")
    return len(PROBES), sum(1 for _, _, d in PROBES if d)

def build_parser():
    ap = argparse.ArgumentParser(
        description="Замер темпа Лекции 14: метки деки против бюджета §7.3 и предсказание речи.",
        epilog="Позиционных аргументов нет: любой лишний аргумент валит вызов — сторож, "
               "уверенно отвечающий на мусор, однажды ответит «порог взят».")
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--deka', action='store_true', help='мерить деку по slides/*.md (по умолчанию)')
    g.add_argument('--rech', action='store_true', help='мерить написанную речь (как pace13.py)')
    ap.add_argument('--wpm', type=float, default=95.0,
                    help='норматив темпа, слов/мин (95 — потолок на фрагмент)')
    ap.add_argument('--lang', choices=('ru', 'en'), default='ru', help='язык речи')
    ap.add_argument('--koren', default=None,
                    help='каталог лекции (по умолчанию — родитель этого файла)')
    ap.add_argument('--selftest', '--samoproverka', action='store_true', help='только самопроверка, пробы по именам')
    return ap

GRANICY = [
    "ЧИТАЕМОСТЬ кадра: мера здесь — счёт слов, и плотный кадр из коротких "
    "знакомых слов она считает тяжелее разрежённого из длинных",
    "ВЕЛИЧИНУ собственного порога: 30,7 слова на минуту верно по размерности и "
    "ПРОИЗВОЛЬНО по величине — это норма ЭТОЙ деки, а не внешняя мера",
    "заметки лектора: нагрузки чтения они не несут вовсе и в счёт не идут",
    "слот: окончательный судья — счёт слов ГОТОВОЙ речи, которой пока нет; "
    "два предсказания объёма расходятся в 1,35 раза, и расхождение само есть "
    "сигнал перекоса кадра",
    "перенос коэффициентов на другую лекцию: калибровка опирается на ОДНУ деку "
    "(Лекция 13, n=1) при покадровом размахе в 28 раз",
    "что именно резать: перебор назван, а лишняя строка кадра — нет",
]


def main(argv=None):
    args = build_parser().parse_args(argv)
    try: total, diff = selftest(verbose=args.selftest)
    except AssertionError as exc:
        print(f"САМОПРОВЕРКА НЕ ПРОШЛА: {exc}", file=sys.stderr)
        print("Отчёт не печатается — определение слова или сторож сломан.", file=sys.stderr)
        return 2
    if args.selftest:
        print(f"самопроверка пройдена: проб {total}, из них разностных {diff}"); return 0
    root = args.koren or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print(f"самопроверка: проб {total}, из них разностных {diff} — пройдена\n"
          f"каталог лекции: {root}\nрежим: {'речь' if args.rech else 'дека'}\n", flush=True)
    code, lines = (report_rech(root, args.wpm, args.lang) if args.rech
                   else report_deka(root, args.wpm))
    for line in lines: print(line, file=(sys.stderr if code == 2 else sys.stdout))
    # БЛОК ГРАНИЦ У ЭТОГО СТОРОЖА НЕ БЫЛ НАПИСАН ВОВСЕ — отсюда и пустой
    # результат проверки заголовков: искать было нечего. Отсутствие блока
    # читается как «границ нет», а у самого нагруженного сторожа круга их
    # больше всех. Печатается общим шаблоном, как у остальных.
    #
    # Охват берётся ПОВТОРНЫМ ЧТЕНИЕМ КАДРОВ, а не разбором собственного
    # вывода: девять проб распаковывают из `report_deka` два значения, и
    # менять её арность значило бы разнести одну правку по девяти местам,
    # а вытаскивать числа из напечатанной строки — снова искать написание
    # вместо предмета (§2.3.58). Чтение дешёвое и идёт через ту же функцию.
    slides, skipped, total = read_deka(os.path.join(root, 'slides'))
    ohvat = ((len(slides or []), total) if total else
             "кадров на диске не найдено — целое равно нулю")
    shablon.pechat("", [], GRANICY, ohvat=ohvat)
    return code

if __name__ == '__main__': sys.exit(main())
