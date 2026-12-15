#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 8 (Семинар 14, Фаза 0, issue #383), задача 4: «а-а-а было просто прочитано».

Крик Хрюкина у Чехова записан как «Держи! А… а!». Сейчас он стоит ХВОСТОМ длинной реплики
и получает ту же скорость, что вся реплика, — владелец услышал его как прочитанный текст.

Что здесь проверяется ПРОГОНОМ, а не рассуждением:
  1. Произносит ли Silero этот хвост вообще — и какой длины получается гласный.
  2. Делает ли что-нибудь разметка растянутого гласного (это ПРОБА ЗНАНИЯ о движке:
     сам текст Чехова менять нельзя ни в одном знаке, варианты 20-* синтезируются только
     чтобы узнать, работает ли приём на этом движке в принципе).
  3. Делает ли что-нибудь SSML `rate` на отдельном куске.
  4. Что даёт разрешённый путь: вынести крик отдельным элементом и замедлить его полем
     `speed` (исполняется фильтром `atempo` ПОСЛЕ синтеза — BAZA-RAZMETKI §4, Дефект 4).

Мера — не «на слух», а: полная длительность, длительность последнего непрерывного
звучащего отрезка (порог −40 dBFS по кадрам 20 мс) и обратная расшифровка.

Запуск ИЗ каталога stend:
  TORCH_HOME=$PWD/zamery-1/cache/torch HF_HOME=$PWD/whisper/cache HF_HUB_OFFLINE=1 \
    python3 zamery-7/proba_krika.py
"""
import hashlib, json, os, subprocess, sys, time, wave
import numpy as np

SR = 48000
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, 'out', 'proba_krika')
# ffmpeg в PATH стенда нет — берём ту же статическую сборку, что и рендерер
FFMPEG = os.path.join(BASE, '..', 'ffmpeg', 'ffmpeg-7.0.2-amd64-static', 'ffmpeg')
os.makedirs(OUT, exist_ok=True)

POLNAYA = 'Ребята, не пущай её! Нынче не велено кусаться! Держи! А… а!'

def ssml(text, rate='medium'):
    return '<speak><prosody rate="%s" pitch="medium">%s</prosody></speak>' % (rate, text)

# (ключ, текст, rate, atempo или None, можно ли применить к тексту Чехова, зачем)
VARIANTY = [
 ('01_kak_seichas',      POLNAYA,            'medium', None, True,
  'как в текущей партитуре: крик хвостом длинной реплики'),
 ('02_derzhi_i_krik',    'Держи! А… а!',     'medium', None, True,
  'крик отдельным элементом вместе с «Держи!» — раскладка, текст не тронут'),
 ('03_tolko_krik',       'А… а!',            'medium', None, True,
  'только крик отдельным элементом — произносит ли движок его вообще'),
 ('04_krik_slow',        'А… а!',            'slow',   None, True,
  'SSML rate=slow на отдельном крике'),
 ('05_krik_x_slow',      'А… а!',            'x-slow', None, True,
  'SSML rate=x-slow на отдельном крике'),
 ('06_krik_atempo_070',  'А… а!',            'medium', 0.70, True,
  'разрешённый путь: speed 0.70 через atempo ПОСЛЕ синтеза'),
 ('07_krik_atempo_050',  'А… а!',            'medium', 0.50, True,
  'speed 0.50 через atempo'),
 ('08_derzhi_atempo_070','Держи! А… а!',     'medium', 0.70, True,
  '«Держи! А… а!» отдельным элементом на speed 0.70'),
 # варианты с ИЗМЕНЁННЫМ текстом — только проба знания о движке, в выпуск не идут
 ('20_defis',            'Держи! А-а-а!',    'medium', None, False,
  'ПРОБА ЗНАНИЯ: растянутый гласный через дефисы (текст Чехова так менять нельзя)'),
 ('21_sliphno',          'Держи! Аaa!'.replace('a','а'), 'medium', None, False,
  'ПРОБА ЗНАНИЯ: растянутый гласный слитно'),
 ('22_dlinnee',          'Держи! А-а-а-а-а!','medium', None, False,
  'ПРОБА ЗНАНИЯ: пять слогов гласного'),
 ('23_mnogotochiya',     'Держи! А… а… а!',  'medium', None, False,
  'ПРОБА ЗНАНИЯ: третий «а» через многоточие'),
 ('24_znak_udareniya',   'Держи! +А… +а!',   'medium', None, False,
  'ПРОБА ЗНАНИЯ: знак ударения на обоих «а»'),
]

def dlitelnost_hvosta(path, porog_db=-40.0, kadr_s=0.02):
    """Длина последнего непрерывного звучащего отрезка — то есть самого гласного."""
    with wave.open(path, 'rb') as wf:
        n = wf.getnframes()
        sr = wf.getframerate()
        x = np.frombuffer(wf.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    k = int(sr * kadr_s)
    if k == 0 or len(x) < k:
        return 0.0, 0.0
    m = len(x) // k
    rms = np.sqrt((x[:m * k].reshape(m, k) ** 2).mean(axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    zvuk = db > porog_db
    if not zvuk.any():
        return 0.0, len(x) / sr
    # последний непрерывный отрезок True
    i = len(zvuk) - 1
    while i >= 0 and not zvuk[i]:
        i -= 1
    j = i
    while j >= 0 and zvuk[j]:
        j -= 1
    return round((i - j) * kadr_s, 4), round(len(x) / sr, 4)

def main():
    import torch
    t0 = time.time()
    model, _ = torch.hub.load(repo_or_dir='snakers4/silero-models', model='silero_tts',
                              language='ru', speaker='v3_1_ru', trust_repo=True)
    print('модель загружена за %.2f с' % (time.time() - t0), file=sys.stderr)
    res = []
    for key, text, rate, atempo, mozhno, zachem in VARIANTY:
        syr = os.path.join(OUT, key + '_syroy.wav')
        audio = model.apply_tts(ssml_text=ssml(text, rate), speaker='aidar', sample_rate=SR)
        pcm = (audio.numpy() * 32767).astype(np.int16)
        with wave.open(syr, 'wb') as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())
        dst = syr
        if atempo:
            dst = os.path.join(OUT, key + '.wav')
            r = subprocess.run([FFMPEG, '-y', '-loglevel', 'error', '-i', syr,
                                '-filter:a', 'atempo=%.4f' % atempo, dst], capture_output=True)
            if r.returncode != 0:
                print('ffmpeg отказал: %s' % r.stderr.decode()[:200], file=sys.stderr)
                dst = syr
        hvost, polnaya = dlitelnost_hvosta(dst)
        res.append({'ключ': key, 'текст': text, 'ssml_rate': rate, 'atempo': atempo,
                    'применимо_к_тексту_Чехова': mozhno, 'зачем': zachem, 'файл': dst,
                    'длительность_с': polnaya, 'хвостовой_гласный_с': hvost,
                    'sha256': hashlib.sha256(open(dst, 'rb').read()).hexdigest()})
        print('  %-22s полная %6.3f с · хвост %5.3f с' % (key, polnaya, hvost), file=sys.stderr)
    json.dump({'_метод': 'Silero v3_1_ru, голос aidar (Хрюкин), SSML как у рендерера. '
                         '«хвостовой_гласный_с» — длина последнего непрерывного отрезка '
                         'громче −40 dBFS по кадрам 20 мс, то есть самого звука «а».',
               '_оговорка': 'метод меряет ДЛИНУ звука, а не «похоже ли это на крик». '
                            'Второе измерению здесь не поддаётся и честно не измерено.',
               'таблица': res},
              open(os.path.join(OUT, 'sintez.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
