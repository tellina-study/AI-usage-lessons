#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 8 (Семинар 14, Фаза 0, issue #383), задача 1: СПЛОШНОЙ проход по ударениям.

Разбор владельца: «есть проблемы с ударениями — тиши'на вместо Тишина', не ду'ши вместо
не души'». Оба слова стоят в тексте Чехова БЕЗ знака — движок ставил ударение сам.

Что делает этот скрипт. Для каждого слова-кандидата берёт ДОСЛОВНОЕ предложение из
текущей партитуры (не придуманный контекст — акцентуатор зависит от контекста), синтезирует
два варианта — со знаком и без — одним и тем же Silero v3_1_ru тем же SSML-приёмом, что и
рендерер выпуска, и сравнивает sha256.

Зачем именно sha256 первым шагом: в прошлом круге из 13 наших знаков 9 давали ПОБАЙТОВО тот
же файл (README §8.3) — такой знак не делает ничего и в сценарии учит неверному. Расшифровка
снимается только там, где файлы РАЗНЫЕ (знак что-то изменил) плюс на двух словах владельца
безусловно: на омографе расшифровка виновника не различает (BAZA-RAZMETKI-part2 §11), но
показывает, какое слово распознаватель вообще услышал.

Запуск ИЗ каталога stend:
  TORCH_HOME=$PWD/zamery-1/cache/torch HF_HOME=$PWD/whisper/cache HF_HUB_OFFLINE=1 \
    python3 zamery-7/proba_udareniya_2.py
"""
import difflib, hashlib, json, os, re, sys, time, wave
import numpy as np

SR = 48000
# пути — от собственного каталога скрипта, чтобы прогон не зависел от CWD
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, 'out', 'udareniya_sploshnoy_prohod')
PART = os.path.join(BASE, 'partitury')
os.makedirs(OUT, exist_ok=True)

# (слово как в тексте, слово со знаком, выпуск, пояснение что проверяем)
KANDIDATY = [
 # --- два слова из разбора владельца, аудиокнига, текст Чехова -------------------
 ('тишина',      'тишин+а',      'audiokniga', 'омограф по месту ударения; владелец услышал «тиши́на»'),
 ('души',        'душ+и',        'audiokniga', 'омограф ду́ши/души́; владелец услышал «ду́ши»'),
 # --- прочие омографы произносимого текста, найденные сплошным проходом ----------
 ('пасти',       'п+асти',       'audiokniga', 'омограф па́сти (пасть)/пасти́ (пасти скот)'),
 ('сторону',     'ст+орону',     'audiokniga', 'сто́рону — безударный вариант маловероятен, но проверяем'),
 ('стоит',       'сто+ит',       'audiokniga', 'омограф сто́ит (цена)/стои́т (находится) — здесь «находится»'),
 ('мелкая',      'м+елкая',      'audiokniga', 'ме́лкая/мелка́я — у движка есть выбор'),
 ('потом',       'пот+ом',       'audiokniga', 'омограф по́том (пот)/пото́м (затем) — здесь «затем»'),
 ('чертей',      'черт+ей',      'audiokniga', 'че́ртей/черте́й'),
 ('знамения',    'знам+ения',    'audiokniga', 'зна́мения/знаме́ния'),
 ('стоит',       'ст+оит',       'lektsiya',   'омограф — здесь «сто́ит» (цена)'),
 ('слова',       'сл+ова',       'lektsiya',   'омограф сло́ва (род. ед.)/слова́ (им. мн.) — здесь род. ед.'),
 ('сорок',       'с+орок',       'lektsiya',   'омограф со́рок (40)/соро́к (птицы)'),
 ('уже',         'уж+е',         'podkast',    'омограф у́же (тесней)/уже́ (к этому времени)'),
 ('стоит',       'сто+ит',       'podkast',    'омограф — здесь «стои́т» (задано в конфиге)'),
 ('сорок',       'с+орок',       'podkast',    'омограф со́рок (40)/соро́к (птицы)'),
 ('Потом',       'Пот+ом',       'podkast',    'тот же омограф с прописной — проверяем отдельно'),
 ('Доля',        'Д+оля',        'lektsiya',   'до́ля/доля́ — у движка формально есть выбор'),
 ('потом',       'пот+ом',       'podkast',    'омограф — здесь «затем»'),
 # --- редкие, устаревшие и длинные слова Чехова БЕЗ знака в нашей разметке -------
 ('врезываясь',  'вр+езываясь',  'audiokniga', 'устаревшая форма, редкая'),
 ('кажись',      'каж+ись',      'audiokniga', 'просторечие'),
 ('Немедля',     'Нем+едля',     'audiokniga', 'устаревшее наречие'),
 ('благородие',  'благор+одие',  'audiokniga', 'устаревшее обращение, 5 слогов'),
 ('физиономии',  'физион+омии',  'audiokniga', '5 слогов, заимствование'),
 ('полуоборот',  'полуобор+от',  'audiokniga', '5 слогов, составное'),
 ('пошевельну',  'пошевельн+у',  'audiokniga', 'редкая форма'),
 ('оштрафуют',   'оштраф+уют',   'audiokniga', '4 слога'),
 ('растопырив',  'растоп+ырив',  'audiokniga', 'деепричастие, редкое'),
 ('слезящихся',  'слез+ящихся',  'audiokniga', 'причастие, редкое'),
 ('подавшись',   'под+авшись',   'audiokniga', 'деепричастие'),
 ('ситцевой',    'с+итцевой',    'audiokniga', 'устаревшая ткань'),
 ('крахмальной', 'крахм+альной', 'audiokniga', 'устаревшее'),
 ('мерзавца',    'мерз+авца',    'audiokniga', 'устаревшая брань'),
 ('гвоздиком',   'гвозд+иком',   'audiokniga', 'гво́здиком/гвозди́ком — есть выбор'),
 ('расковырял',  'расковыр+ял',  'audiokniga', 'просторечие, 4 слога'),
 ('дровяного',   'дровян+ого',   'audiokniga', 'устаревшее, 4 слога'),
 ('нищих',       'н+ищих',       'audiokniga', 'ни́щих/нищи́х'),
 ('уныло',       'ун+ыло',       'audiokniga', 'уны́ло/у́ныло'),
 ('божий',       'б+ожий',       'audiokniga', 'устаревший оборот «свет божий»'),
 ('скандала',    'сканд+ала',    'audiokniga', '3 слога, заимствование'),
 ('знамения',    'знам+ения',    'audiokniga', 'повтор ради пары с «вид знамения»'),
 # --- 19 знаков, которые УЖЕ стоят в нашей разметке: делают ли они что-нибудь ----
 ('Очумелов',    'Очум+елов',    'audiokniga', 'наш знак — проверяем, меняет ли синтез'),
 ('Хрюкин',      'Хр+юкин',      'audiokniga', 'наш знак'),
 ('Елдырин',     'Елд+ырин',     'audiokniga', 'наш знак'),
 ('Жигалова',    'Жиг+алова',    'audiokniga', 'наш знак'),
 ('Пичугина',    'Пич+угина',    'audiokniga', 'наш знак'),
 ('крыжовником', 'крыж+овником', 'audiokniga', 'наш знак'),
 ('решетом',     'решет+ом',     'audiokniga', 'наш знак'),
 ('вышеписанный','вышеп+исанный','audiokniga', 'наш знак'),
 ('борзой',      'борз+ой',      'audiokniga', 'наш знак'),
 ('здоровила',   'здоров+ила',   'audiokniga', 'наш знак'),
 ('Нешто',       'Н+ешто',       'audiokniga', 'наш знак'),
 ('Митричем',    'М+итричем',    'audiokniga', 'наш знак'),
 ('окаянная',    'ока+янная',    'audiokniga', 'наш знак'),
 ('Пущай',       'Пущ+ай',       'audiokniga', 'наш знак'),
 ('Ужо',         'Уж+о',         'audiokniga', 'наш знак'),
 ('шельма',      'ш+ельма',      'audiokniga', 'наш знак'),
 ('Кузькину',    'К+узькину',    'audiokniga', 'наш знак'),
 ('выросши',     'в+ыросши',     'audiokniga', 'наш знак'),
]

def ws(s):
    return re.sub(r'\s+', ' ', s).strip()

def predlozheniya(vypusk):
    """Все предложения произносимого текста выпуска, дословно из партитуры."""
    p = json.load(open(os.path.join(PART, vypusk + '.json'), encoding='utf-8'))
    out = []
    for sc in p['scenes']:
        for el in sc['timeline']:
            # режем по концу предложения, многоточие НЕ считаем концом (у Чехова оно внутри)
            for s in re.split(r'(?<=[.!?])\s+(?=[А-ЯЁ«])', el['text']):
                s = ws(s)
                if s:
                    out.append(s)
    return out

def nayti_kontekst(slovo, vypusk, kesh={}):
    """Дословное предложение выпуска, содержащее это слово как целое слово."""
    if vypusk not in kesh:
        kesh[vypusk] = predlozheniya(vypusk)
    rx = re.compile(r'(?<![А-Яа-яЁё])' + re.escape(slovo) + r'(?![А-Яа-яЁё])')
    naydeno = [s for s in kesh[vypusk] if rx.search(s)]
    if not naydeno:
        return None
    # самое короткое — меньше лишнего звука на один и тот же вопрос
    return sorted(naydeno, key=len)[0]

def ssml_plosko(text):
    """дословно приём рендерера release_render.py::_build_ssml для НЕ-вопроса"""
    return '<speak><prosody rate="medium" pitch="medium">%s</prosody></speak>' % text

def main():
    import torch
    zadachi = []
    propuski = []
    seen = set()
    for slovo, so_znakom, vypusk, pochemu in KANDIDATY:
        kont = nayti_kontekst(slovo, vypusk, )
        if kont is None:
            propuski.append({'слово': slovo, 'выпуск': vypusk,
                             'причина': 'слова нет в произносимом тексте этого выпуска'})
            continue
        rx = re.compile(r'(?<![А-Яа-яЁё])' + re.escape(slovo) + r'(?![А-Яа-яЁё])')
        kont_znak = rx.sub(so_znakom, kont, count=1)
        if kont_znak == kont:
            propuski.append({'слово': slovo, 'выпуск': vypusk, 'причина': 'подстановка знака не сработала'})
            continue
        klyuch = '%s__%s' % (vypusk, so_znakom.replace('+', '_'))
        if klyuch in seen:
            continue
        seen.add(klyuch)
        zadachi.append({'ключ': klyuch, 'слово': slovo, 'со_знаком': so_znakom,
                        'выпуск': vypusk, 'почему': pochemu,
                        'контекст_без_знака': kont, 'контекст_со_знаком': kont_znak})
    print('кандидатов к синтезу: %d, пропущено: %d' % (len(zadachi), len(propuski)), file=sys.stderr)

    t0 = time.time()
    model, _ = torch.hub.load(repo_or_dir='snakers4/silero-models', model='silero_tts',
                              language='ru', speaker='v3_1_ru', trust_repo=True)
    print('модель загружена за %.2f с' % (time.time() - t0), file=sys.stderr)

    GOLOS = {'audiokniga': 'kseniya', 'lektsiya': 'aidar', 'podkast': 'aidar'}

    def synth(ssml, voice, dst):
        audio = model.apply_tts(ssml_text=ssml, speaker=voice, sample_rate=SR)
        pcm = (audio.numpy() * 32767).astype(np.int16)
        with wave.open(dst, 'wb') as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())
        return round(len(audio) / SR, 4), hashlib.sha256(open(dst, 'rb').read()).hexdigest()

    for z in zadachi:
        golos = GOLOS[z['выпуск']]
        z['голос'] = golos
        for suff, pole in (('_so_znakom', 'контекст_со_знаком'), ('_bez_znaka', 'контекст_без_знака')):
            dst = os.path.join(OUT, z['ключ'] + suff + '.wav')
            dl, sh = synth(ssml_plosko(z[pole]), golos, dst)
            z['файл' + suff] = dst
            z['длительность' + suff] = dl
            z['sha256' + suff] = sh
        z['хеши_совпали'] = z['sha256_so_znakom'] == z['sha256_bez_znaka']
        z['вывод_синтеза'] = ('знак НИЧЕГО не изменил — побайтово тот же файл'
                              if z['хеши_совпали'] else 'знак учтён движком — файлы разные')
        print('  %-46s %s' % (z['ключ'], 'ОДИН И ТОТ ЖЕ' if z['хеши_совпали'] else 'РАЗНЫЕ'),
              file=sys.stderr)

    json.dump({'_метод': 'Silero v3_1_ru, SSML как у рендерера выпуска (rate=medium pitch=medium), '
                         'контекст — дословное предложение из текущей партитуры',
               '_пропущено': propuski, 'таблица': zadachi},
              open(os.path.join(OUT, 'sintez.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('\nсинтез готов: %d пар' % len(zadachi), file=sys.stderr)

if __name__ == '__main__':
    main()
