#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Семинар 14, Фаза 0, Замер 7 (issue #383).
Собирает три партитуры формата v2 (FORMAT-PARTITURY-v2.md) из текстов teksty/*.md.

Зачем генератор, а не ручной JSON: текст речи в партитуре обязан совпадать с текстом,
который человек читает в teksty/*.md, слово в слово. Генератор берёт текст ИЗ файла
(а для аудиокниги — из дословного фрагмента источника), поэтому расхождение между
сценарием и партитурой физически невозможно, а не «проверено глазами».

Запуск:  python3 sobrat_partitury.py
Выход:   partitury/lektsiya.json, partitury/podkast.json, partitury/audiokniga.json
"""
import json, re, os, sys, hashlib

BASE = os.path.dirname(os.path.abspath(__file__))
TEKSTY = os.path.join(BASE, 'teksty')
OUT = os.path.join(BASE, 'partitury')
STEND = os.path.abspath(os.path.join(BASE, '..'))

SILERO_VOICES = {'aidar', 'baya', 'kseniya', 'xenia', 'eugene'}
# закрытый список ключей оформления — FORMAT-PARTITURY-v2.md, «Ключи oformlenie»
OFORMLENIE_KEYS = {'zastavka', 'podvodka', 'podlozhka', 'otbivka', 'znak_glavy', 'kontsovka'}
PREDEL_OVERLAP_S = 0.6

def ws(s):
    return re.sub(r'\s+', ' ', s).strip()

def bez_plusa(s):
    return s.replace('+', '')

PAUSE_RE = re.compile(r'\[пауза\s+([0-9]+),([0-9]+)\s*с\]')
PEREB_RE = re.compile(r'^\s*\[перебивание\s+([0-9]+),([0-9]+)\s*с\]\s*')


def snyat_perebivanie(text):
    """Снимает маркер [перебивание N,NN с] с начала реплики.
    Возвращает (текст без маркера, overlap_prev_sec или 0.0)."""
    m = PEREB_RE.match(text)
    if not m:
        return text, 0.0
    return text[m.end():], float(m.group(1) + '.' + m.group(2))

def split_pauses(text, default_pause):
    """Режет блок по маркерам [пауза N,N с]; значение маркера становится pause_after
    предыдущего куска. Последний кусок без маркера получает default_pause."""
    parts, pauses, last = [], [], 0
    for m in PAUSE_RE.finditer(text):
        seg = ws(text[last:m.start()])
        if seg:
            parts.append(seg)
            pauses.append(float(m.group(1) + '.' + m.group(2)))
        last = m.end()
    tail = ws(text[last:])
    if tail:
        parts.append(tail)
        pauses.append(default_pause)
    return list(zip(parts, pauses))

# ---------------------------------------------------------------- A. ЛЕКЦИЯ

LEK_SCENES = [
    ('scene_00_vstuplenie',      ['lek-01', 'lek-02']),
    ('scene_01_zachem_znak',     ['lek-03', 'lek-04', 'lek-05', 'lek-06']),
    ('scene_02_drugie_dvizhki',  ['lek-07', 'lek-08', 'lek-09', 'lek-10']),
    ('scene_03_vyvod',           ['lek-11', 'lek-12']),
]

# ключ — "<блок>#<номер куска от 1>"; задаёт только то, что отличается от умолчания
LEK_META = {
    'lek-01#1': {'breath_before': 'auto', 'speed': 0.98,
                 'emotion': 'ровно, без нажима — вводная фраза'},
    'lek-02#1': {'breath_before': 'auto', 'speed': 0.96,
                 'emotion': 'ключевое утверждение выпуска — медленнее остального'},
    'lek-03#1': {'breath_before': 'auto'},
    'lek-05#2': {'emotion': 'тише по смыслу; громкостью не подменять (БАЗА §5, §13.2)'},
    'lek-06#1': {'breath_before': 'auto',
                 'emotion': 'неприятная находка — сказать прямо, без нажима'},
    'lek-07#2': {'speed': 0.94,
                 'emotion': 'сухая констатация; иронию несёт сам факт, не голос'},
    'lek-08#1': {'breath_before': 'auto', 'speed': 0.96,
                 'emotion': 'числа — медленнее остального текста'},
    'lek-08#2': {'speed': 0.96},
    'lek-09#2': {'breath_before': 'auto'},
    'lek-10#1': {'breath_before': 'auto', 'speed': 0.96},
    'lek-11#1': {'breath_before': 'auto', 'speed': 0.96,
                 'emotion': 'вывод — опорная фраза занятия'},
    'lek-12#2': {'speed': 0.94, 'pause_after': 1.5,
                 'emotion': 'закрывающая фраза: договорить и не торопиться в концовку'},
}

def parse_lektsiya():
    src = open(os.path.join(TEKSTY, 'lektsiya.md'), encoding='utf-8').read()
    blocks = {}
    cur = None
    buf = []
    for line in src.split('\n'):
        st = line.strip()
        m = re.match(r'^\*\*\[(lek-\d+)\]\*\*$', st)
        if m:
            if cur:
                blocks[cur] = ' '.join(buf)
            cur, buf = m.group(1), []
            continue
        if st.startswith('##') or st.startswith('---') or st.startswith('#'):
            if cur:
                blocks[cur] = ' '.join(buf)
                cur, buf = None, []
            continue
        if st.startswith('>') or not st:
            continue
        if cur:
            buf.append(st)
    if cur:
        blocks[cur] = ' '.join(buf)
    return blocks

def build_lektsiya():
    blocks = parse_lektsiya()
    scenes = []
    for scene_id, ids in LEK_SCENES:
        timeline = []
        for bid in ids:
            if bid not in blocks:
                sys.exit('нет блока %s в teksty/lektsiya.md' % bid)
            for i, (seg, pause) in enumerate(split_pauses(blocks[bid], 0.5), start=1):
                meta = LEK_META.get('%s#%d' % (bid, i), {})
                timeline.append({
                    'type': 'speech',
                    'character': 'lecturer',
                    'voice_engine': 'silero',
                    'voice_preset': 'aidar',
                    'emotion': meta.get('emotion', 'ровная лекторская подача'),
                    'speed': meta.get('speed', 1.0),
                    'pitch_semitones': 0.0,
                    'text': bez_plusa(seg),
                    'phonetic_text': seg,
                    'gain_db': 0.0,
                    'pan': 0.0,
                    'reverb_send': 0.08,
                    'breath_before': meta.get('breath_before', None),
                    'pause_after': meta.get('pause_after', pause),
                })
        scenes.append({'scene_id': scene_id, 'timeline': timeline})
    return {
        'release_id': 'lektsiya_01',
        'genre': 'lecture',
        'oformlenie': {
            'zastavka':  'oformlenie/prepared/lek-zastavka.opus',
            'podlozhka': 'oformlenie/prepared/lek-podlozhka.opus',
            'otbivka':   'oformlenie/prepared/lek-otboy.opus',
            'kontsovka': 'oformlenie/prepared/lek-kontsovka.opus',
        },
        'mix': {'target_lufs': -16.0, 'bg_below_speech_db': 20.0, 'duck_db': 8.0,
                'duck_attack_ms': 20, 'duck_release_ms': 300, 'crossfade_sec': 3.0},
        'scenes': scenes,
    }

# --------------------------------------------------------------- B. ПОДКАСТ

PODKAST_GOLOSA = {
    'boris': {'voice_preset': 'aidar', 'pan': -0.15, 'f0': 127.8},
    'lena':  {'voice_preset': 'baya',  'pan':  0.15, 'f0': 241.3},
}
PODKAST_ROLI = {'Б': 'boris', 'Л': 'lena'}

# номер реплики (сквозной, от 1) -> отличия от умолчания
POD_META = {
    1:  {'breath_before': 'auto', 'emotion': 'приветствие, бодро, но без крика'},
    2:  {'emotion': 'главный тезис выпуска — сказать прямо'},
    3:  {'speed': 1.08, 'emotion': 'перебивание на полуслове'},
    4:  {'speed': 1.02, 'emotion': 'подхват: уточняет, не спорит'},
    5:  {'breath_before': 'auto', 'speed': 0.98},
    6:  {'speed': 1.05, 'emotion': 'подхват — договаривает за собеседника'},
    8:  {'speed': 1.06, 'emotion': 'короткая реплика поперёк — сбить ритм перечисления'},
    9:  {'emotion': 'уступка: согласился и тут же возражает'},
    10: {'breath_before': 'auto', 'speed': 0.96, 'emotion': 'ключевое число выпуска'},
    13: {'emotion': 'вывод сцены — сказать как итог, не как жалобу'},
    14: {'speed': 1.08, 'emotion': 'короткий вопрос, почти перебивание'},
    15: {'breath_before': 'auto'},
    16: {'speed': 1.08, 'emotion': 'короткий вопрос'},
    17: {'speed': 0.96, 'emotion': 'числа — медленнее остального текста'},
    18: {'breath_before': 'auto'},
    19: {'speed': 1.08, 'emotion': 'короткий вопрос'},
    22: {'emotion': 'формулирует вывод за собеседника'},
    24: {'speed': 1.08, 'emotion': 'короткий вопрос'},
    26: {'breath_before': 'auto'},
    28: {'breath_before': 'auto', 'emotion': 'заход на последнюю находку выпуска'},
    29: {'speed': 1.04, 'emotion': 'недоверие — это не громче, это быстрее и короче'},
    30: {'breath_before': 'auto', 'speed': 0.96,
         'emotion': 'повтор чужой фразы как согласие, не как эхо'},
    33: {'speed': 0.94, 'pause_after': 1.5,
         'emotion': 'правило на вынос — закрывающая фраза выпуска'},
}

POD_SCENES = ['scene_00_predstavlenie', 'scene_01_dva_vyzova',
              'scene_02_u_kogo_tak_zhe', 'scene_03_predel_metoda']

def build_podkast():
    src = open(os.path.join(TEKSTY, 'podkast.md'), encoding='utf-8').read()
    # отрезаем шапку «Как читать этот файл» — реплики начинаются с первого «## Сцена»
    src = src[src.index('## Сцена'):]
    scenes, cur, n = [], None, 0
    for chunk in src.split('\n\n'):
        st = ws(chunk)
        if st.startswith('## Сцена'):
            cur = {'scene_id': POD_SCENES[len(scenes)], 'timeline': []}
            scenes.append(cur)
            continue
        m = re.match(r'^\*\*\[([БЛ])\]\*\*\s+(.*)$', st, re.S)
        if not m or cur is None:
            continue
        who = PODKAST_ROLI[m.group(1)]
        g = PODKAST_GOLOSA[who]
        telo, overlap = snyat_perebivanie(m.group(2))
        if overlap and not cur['timeline']:
            sys.exit('перебивание на ПЕРВОЙ реплике сцены %s: накладывать не на что, '
                     'между сценами стоит отбивка' % cur['scene_id'])
        if overlap > 0.6:
            sys.exit('перебивание %.2f с больше предела 0,6 с — речь станет кашей' % overlap)
        for i, (seg, pause) in enumerate(split_pauses(telo, 0.35), start=1):
            n += 1
            meta = POD_META.get(n, {})
            cur['timeline'].append({
                'type': 'speech',
                'character': who,
                'voice_engine': 'silero',
                'voice_preset': g['voice_preset'],
                'emotion': meta.get('emotion', 'разговорно, как в живом разборе'),
                'speed': meta.get('speed', 1.0),
                'pitch_semitones': 0.0,
                'text': bez_plusa(seg),
                'phonetic_text': seg,
                'gain_db': 0.0,
                'pan': g['pan'],
                'reverb_send': 0.04,
                'breath_before': meta.get('breath_before', None),
                'pause_after': meta.get('pause_after', pause),
            })
            if i == 1 and overlap:
                # Формат v2: overlap_prev_sec взаимоисключим с pause_after предыдущей
                # реплики. Гасим её паузу ЯВНО, чтобы выбор делала партитура, а не
                # рендерер по правилу разрешения конфликта.
                cur['timeline'][-1]['overlap_prev_sec'] = overlap
                cur['timeline'][-2]['pause_after'] = 0.0
    return {
        'release_id': 'podkast_01',
        'genre': 'podcast',
        'oformlenie': {
            'zastavka':  'oformlenie/prepared/podkast-zastavka.opus',
            'podvodka':  'oformlenie/prepared/podkast-podvodka.opus',
            'podlozhka': 'oformlenie/prepared/podkast-podlozhka.opus',
            'otbivka':   'oformlenie/prepared/podkast-otbivka.opus',
            'kontsovka': 'oformlenie/prepared/podkast-kontsovka.opus',
        },
        'mix': {'target_lufs': -16.0, 'bg_below_speech_db': 20.0, 'duck_db': 8.0,
                'duck_attack_ms': 20, 'duck_release_ms': 300, 'crossfade_sec': 3.0},
        'scenes': scenes,
    }

# ------------------------------------------------------------- C. АУДИОКНИГА

AK_GOLOSA = {
    'narrator':  {'voice_preset': 'kseniya', 'pan':  0.0,  'reverb_send': 0.10, 'f0': 223.2},
    'ochumelov': {'voice_preset': 'eugene',  'pan': -0.10, 'reverb_send': 0.22, 'f0': 92.0},
    'hryukin':   {'voice_preset': 'aidar',   'pan':  0.12, 'reverb_send': 0.22, 'f0': 127.8},
    'eldyrin':   {'voice_preset': 'xenia',   'pan': -0.22, 'reverb_send': 0.22, 'f0': 193.7},
    'tolpa':     {'voice_preset': 'baya',    'pan':  0.45, 'reverb_send': 0.30, 'f0': 241.3},
}

# Ударения для Silero. Только имена собственные и слова, где у движка есть реальный выбор.
# Проверить машиной нельзя (БАЗА-РАЗМЕТКИ-part2 §11) — это предложение на слуховую проверку.
AK_UDARENIYA = [
    ('Очумелов', 'Очум+елов'), ('Хрюкин', 'Хр+юкин'), ('Елдырин', 'Елд+ырин'),
    ('Жигалов', 'Жиг+алов'), ('Пичугин', 'Пич+угин'), ('крыжовник', 'крыж+овник'),
    ('решетом', 'решет+ом'), ('вышеписанный', 'вышеп+исанный'), ('борзой', 'борз+ой'),
    ('здоровила', 'здоров+ила'), ('Нешто', 'Н+ешто'), ('Митричем', 'М+итричем'),
    ('окаянная', 'ока+янная'), ('Пущай', 'Пущ+ай'), ('пущай', 'пущ+ай'),
    ('Ужо', 'Уж+о'), ('шельма', 'ш+ельма'), ('Кузькину', 'К+узькину'),
    ('выросши', 'в+ыросши'),
]

def udarit(s):
    for a, b in AK_UDARENIYA:
        s = s.replace(a, b)
    return s

# Раскладка фрагмента по голосам. Каждый элемент — (роль, дословный кусок абзаца).
# Проверка внизу доказывает, что склейка кусков побуквенно равна абзацу источника.
AK_RAZBIVKA = [
 # (номер абзаца источника, сцена, [(роль, кусок, pause_after, emotion, breath)])
 (0, 'scene_01_bazarnaya_ploshchad', [
   ('narrator', 'Через базарную площадь идёт полицейский надзиратель Очумелов в новой шинели и с узелком в руке. За ним шагает рыжий городовой с решетом, доверху наполненным конфискованным крыжовником.', 0.7, 'спокойная экспозиция', 'auto'),
   ('narrator', 'Кругом тишина… На площади ни души…', 0.9, 'пустая площадь — не торопиться', None),
   ('narrator', 'Открытые двери лавок и кабаков глядят на свет божий уныло, как голодные пасти; около них нет даже нищих.', 1.1, 'спокойная экспозиция', None),
 ]),
 (1, 'scene_01_bazarnaya_ploshchad', [
   ('hryukin', 'Так ты кусаться, окаянная?', 0.35, 'крик за кадром, издалека', None),
   ('narrator', 'слышит вдруг Очумелов.', 0.35, 'ремарка — ровно, ниже по громкости не делать', None),
   ('hryukin', 'Ребята, не пущай её! Нынче не велено кусаться! Держи! А… а!', 0.9, 'крик, рваный ритм', None),
 ]),
 (2, 'scene_01_bazarnaya_ploshchad', [
   ('narrator', 'Слышен собачий визг. Очумелов глядит в сторону и видит: из дровяного склада купца Пичугина, прыгая на трёх ногах и оглядываясь, бежит собака.', 0.5, 'движение сцены — чуть быстрее экспозиции', 'auto'),
   ('narrator', 'За ней гонится человек в ситцевой крахмальной рубахе и расстёгнутой жилетке. Он бежит за ней и, подавшись туловищем вперёд, падает на землю и хватает собаку за задние лапы.', 0.5, 'движение сцены', None),
   ('narrator', 'Слышен вторично собачий визг и крик: «Не пущай!» Из лавок высовываются сонные физиономии, и скоро около дровяного склада, словно из земли выросши, собирается толпа.', 1.3, 'сцена собралась — конец первой сцены', None),
 ]),
 (3, 'scene_02_tolpa', [
   ('eldyrin', 'Никак беспорядок, ваше благородие!..', 0.35, 'служебная интонация', 'auto'),
   ('narrator', 'говорит городовой.', 0.7, 'ремарка', None),
 ]),
 (4, 'scene_02_tolpa', [
   ('narrator', 'Очумелов делает полуоборот налево и шагает к сборищу. Около самых ворот склада, видит он, стоит вышеписанный человек в расстёгнутой жилетке и, подняв вверх правую руку, показывает толпе окровавленный палец.', 0.5, 'описание', 'auto'),
   ('narrator', 'На полупьяном лице его как бы написано: «Ужо я сорву с тебя, шельма!» да и самый палец имеет вид знамения победы. В этом человеке Очумелов узнаёт золотых дел мастера Хрюкина.', 0.7, 'описание', None),
   ('narrator', 'В центре толпы, растопырив передние ноги и дрожа всем телом, сидит на земле сам виновник скандала — белый борзой щенок с острой мордой и жёлтым пятном на спине. В слезящихся глазах его выражение тоски и ужаса.', 1.3, 'щенок — замедлить, конец второй сцены', None),
 ]),
 (5, 'scene_03_dopros', [
   ('ochumelov', 'По какому это случаю тут?', 0.35, 'начальственный вопрос', 'auto'),
   ('narrator', 'спрашивает Очумелов, врезываясь в толпу.', 0.35, 'ремарка', None),
   ('ochumelov', 'Почему тут? Это ты зачем палец?.. Кто кричал?', 0.7, 'очередь коротких вопросов', None),
 ]),
 (6, 'scene_03_dopros', [
   ('hryukin', 'Иду я, ваше благородие, никого не трогаю…', 0.35, 'оправдание, сбивчиво', 'auto'),
   ('narrator', 'начинает Хрюкин, кашляя в кулак.', 0.35, 'ремарка', None),
   ('hryukin', 'Насчёт дров с Митрий Митричем, — и вдруг эта подлая ни с того, ни с сего за палец… Вы меня извините, я человек, который работающий… Работа у меня мелкая.', 0.5, 'сбивчиво, с запинками', None),
   ('hryukin', 'Пущай мне заплатят, потому — я этим пальцем, может, неделю не пошевельну… Этого, ваше благородие, и в законе нет, чтоб от твари терпеть… Ежели каждый будет кусаться, то лучше и не жить на свете…', 0.9, 'переходит в жалобу', None),
 ]),
 (7, 'scene_03_dopros', [
   ('ochumelov', 'Гм!.. Хорошо…', 0.35, 'тянет время', 'auto'),
   ('narrator', 'говорит Очумелов строго, кашляя и шевеля бровями.', 0.35, 'ремарка', None),
   ('ochumelov', 'Хорошо… Чья собака? Я этого так не оставлю. Я покажу вам, как собак распускать!', 0.35, 'набирает начальственный тон', None),
   ('ochumelov', 'Пора обратить внимание на подобных господ, не желающих подчиняться постановлениям! Как оштрафуют его, мерзавца, так он узнает у меня, что значит собака и прочий бродячий скот! Я ему покажу Кузькину мать!.. Елдырин,', 0.35, 'высшая точка строгости', None),
   ('narrator', 'обращается надзиратель к городовому,', 0.35, 'ремарка внутри реплики', None),
   ('ochumelov', 'узнай, чья это собака, и составляй протокол! А собаку истребить надо. Немедля! Она наверное бешеная… Чья это собака, спрашиваю?', 0.9, 'приказ — рубленые фразы', None),
 ]),
 (8, 'scene_03_dopros', [
   ('tolpa', 'Это, кажись, генерала Жигалова!', 0.35, 'выкрик из толпы, справа', None),
   ('narrator', 'кричит кто-то из толпы.', 1.1, 'ремарка; длинная пауза — здесь сцена переламывается', None),
 ]),
 (9, 'scene_03_dopros', [
   ('ochumelov', 'Генерала Жигалова? Гм!.. Сними-ка, Елдырин, с меня пальто… Ужас как жарко! Должно полагать, перед дождём…', 0.5, 'переворот — тон падает прямо внутри реплики', 'auto'),
   ('ochumelov', 'Одного только я не понимаю: как она могла тебя укусить?', 0.35, 'уже заискивает', None),
   ('narrator', 'обращается Очумелов к Хрюкину.', 0.35, 'ремарка', None),
   ('ochumelov', 'Нешто она достанет до пальца? Она маленькая, а ты ведь вон какой здоровила!', 0.5, 'теперь виноват Хрюкин', None),
   ('ochumelov', 'Ты, должно быть, расковырял палец гвоздиком, а потом и пришла в твою голову идея, чтоб сорвать. Ты ведь… известный народ! Знаю вас, чертей!', 2.0, 'закрывающая фраза фрагмента', None),
 ]),
]

def build_audiokniga():
    frag = json.load(open(os.path.join(BASE, 'frag_istochnik.json'), encoding='utf-8'))
    scenes, order = {}, []
    for pnum, scene_id, parts in AK_RAZBIVKA:
        # доказательство дословности: склейка кусков == абзац источника, если
        # снять тире прямой речи и привести пробелы
        skleika = ' '.join(p[1] for p in parts)
        norm = lambda s: ws(s.replace('—', ' ')).replace(' ', '')
        if norm(skleika) != norm(frag[pnum]):
            sys.exit('РАСХОЖДЕНИЕ С ИСТОЧНИКОМ в абзаце %d' % pnum)
        if scene_id not in scenes:
            scenes[scene_id] = {'scene_id': scene_id, 'timeline': []}
            order.append(scene_id)
        for role, txt, pause, emo, breath in parts:
            g = AK_GOLOSA[role]
            scenes[scene_id]['timeline'].append({
                'type': 'speech',
                'character': role,
                'voice_engine': 'silero',
                'voice_preset': g['voice_preset'],
                'emotion': emo,
                'speed': 0.97 if role == 'narrator' else 1.0,
                'pitch_semitones': 0.0,
                'text': txt,
                'phonetic_text': udarit(txt),
                'gain_db': 0.0,
                'pan': g['pan'],
                'reverb_send': g['reverb_send'],
                'breath_before': breath,
                'pause_after': pause,
            })
    return {
        'release_id': 'audiokniga_01',
        'genre': 'audiobook',
        'oformlenie': {
            'znak_glavy': 'oformlenie/prepared/audiokniga-znak-glavy.opus',
            'podlozhka':  'oformlenie/prepared/atmosfera-ulitsa.opus',
            'kontsovka':  'oformlenie/prepared/audiokniga-kontsovka.opus',
        },
        'mix': {'target_lufs': -18.0, 'bg_below_speech_db': 20.0, 'duck_db': 6.0,
                'duck_attack_ms': 20, 'duck_release_ms': 400, 'crossfade_sec': 3.0},
        'scenes': [scenes[s] for s in order],
    }

# ------------------------------------------------------------------ проверки

def proverit(p, imya):
    errors = []
    for k in ('release_id', 'genre', 'oformlenie', 'mix', 'scenes'):
        if k not in p:
            errors.append('%s: нет ключа %s' % (imya, k))
    for key, path in p['oformlenie'].items():
        if key not in OFORMLENIE_KEYS:
            errors.append('%s: ключа оформления «%s» в формате v2 нет' % (imya, key))
        if path is None:
            continue
        full = os.path.join(STEND, path)
        if not os.path.isfile(full):
            errors.append('%s: нет файла оформления %s' % (imya, full))
    n = 0
    for sc in p['scenes']:
        for el in sc['timeline']:
            n += 1
            if el['voice_preset'] not in SILERO_VOICES:
                errors.append('%s: чужой голос %s' % (imya, el['voice_preset']))
            if abs(el['pitch_semitones']) > 2:
                errors.append('%s: pitch_semitones вне ±2' % imya)
            if el['phonetic_text'].replace('+', '') != el['text']:
                errors.append('%s: text != phonetic_text без плюсов: %r' % (imya, el['text'][:40]))
            ov = el.get('overlap_prev_sec', 0.0)
            if ov > PREDEL_OVERLAP_S:
                errors.append('%s: overlap_prev_sec %.2f > предела %.2f' % (imya, ov, PREDEL_OVERLAP_S))
        for j, el in enumerate(sc['timeline']):
            if el.get('overlap_prev_sec'):
                if j == 0:
                    errors.append('%s: наложение на первой реплике сцены %s' % (imya, sc['scene_id']))
                elif sc['timeline'][j - 1]['pause_after'] != 0.0:
                    errors.append('%s: наложение при незанулённой pause_after предыдущей' % imya)
    return errors, n

def slogi(p):
    s = 0
    for sc in p['scenes']:
        for el in sc['timeline']:
            s += len(re.findall(r'[аеёиоуыэюяАЕЁИОУЫЭЮЯ]', el['text']))
    return s

def pauzy(p):
    return sum(el['pause_after'] for sc in p['scenes'] for el in sc['timeline'])

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    vse = [('lektsiya', build_lektsiya()), ('podkast', build_podkast()),
           ('audiokniga', build_audiokniga())]
    bad = []
    for imya, p in vse:
        errs, n = proverit(p, imya)
        bad += errs
        with open(os.path.join(OUT, imya + '.json'), 'w', encoding='utf-8') as f:
            json.dump(p, f, ensure_ascii=False, indent=1)
            f.write('\n')
        sl = slogi(p)
        ov = [el.get('overlap_prev_sec', 0.0) for sc in p['scenes'] for el in sc['timeline']]
        print('%-11s элементов %3d · слогов %4d · речь ~%3d с при 4,5 слог/с · пауз %5.1f с'
              ' · наложений %d на %.2f с'
              % (imya, n, sl, round(sl / 4.5), pauzy(p), len([x for x in ov if x]), sum(ov)))
    if bad:
        print('\nОШИБКИ:')
        for b in bad:
            print(' -', b)
        sys.exit(1)
    print('\nпроверки пройдены: голоса из списка Silero, |pitch_semitones| <= 2,'
          ' text == phonetic_text без «+», все пути оформления существуют на диске')
