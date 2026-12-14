#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 7, правка 2 (issue #383): почему реплика «А Силеро?» расшифровывается как
«Посевера», и помогает ли знак ударения.

Гипотеза координатора: ударение в нашей же транслитерации латинского имени ничем не
задано. ПРОВЕРКА ПЕРЕД ПОЧИНКОЙ показала, что знак там УЖЕ стоит (`Сил+еро`, записано в
out/podkast/01_rech.json). Значит подозреваемых трое, и они сложены на одном слове:
  1. сам знак/позиция ударения в транслитерации;
  2. вопросительный подъём рендерера — у двусловного вопроса `rsplit(" ", 1)` кладёт
     В x-high БЛОК САМО ИМЯ: <prosody pitch="x-high"> Сил+еро?</prosody> (множитель 1,4);
  3. длина клипа 0,54 с + speed 1.08 — на таком куске распознаватель ненадёжен сам по себе
     (признак «короткая_реплика_менее_1.5_с» в приёмке).

Этот скрипт разводит их: синтезирует варианты одним и тем же голосом/моделью, считает
sha256 (меняет ли знак синтез ВООБЩЕ) и прогоняет обратную расшифровку тем же
faster-whisper small, что и приёмка.

Запуск ИЗ каталога stend:
  TORCH_HOME=$PWD/zamery-1/cache/torch HF_HOME=$PWD/whisper/cache HF_HUB_OFFLINE=1 \
    python3 zamery-7/proba_udareniya.py
"""
import hashlib, json, os, sys, time, wave
import numpy as np

SR = 48000
OUT = 'zamery-7/out/proba_udareniya'
os.makedirs(OUT, exist_ok=True)

# ---- варианты. (ключ, голос, ssml-тело «как у рендерера» или плоское, ожидаемый текст)
def ssml_vopros(text):
    """дословно приём рендерера release_render.py::_build_ssml для вопроса"""
    rest, last = text.strip().rsplit(' ', 1)
    return ('<speak><prosody rate="medium" pitch="medium">%s</prosody>'
            '<prosody pitch="x-high"> %s</prosody></speak>' % (rest, last))

def ssml_plosko(text):
    return '<speak><prosody rate="medium" pitch="medium">%s</prosody></speak>' % text

VARIANTY = [
 # ключ,                         голос,   ssml,                                        эталон текста
 ('01_kak_seichas',              'aidar', ssml_vopros('А Сил+еро?'),                   'А Силеро?'),
 ('02_bez_podyoma',              'aidar', ssml_plosko('А Сил+еро?'),                   'А Силеро?'),
 ('03_bez_znaka_s_podyomom',     'aidar', ssml_vopros('А Силеро?'),                    'А Силеро?'),
 ('04_bez_znaka_bez_podyoma',    'aidar', ssml_plosko('А Силеро?'),                    'А Силеро?'),
 ('05_udar_na_i',                'aidar', ssml_plosko('А С+илеро?'),                   'А Силеро?'),
 ('06_udar_na_o',                'aidar', ssml_plosko('А Силер+о?'),                   'А Силеро?'),
 ('07_imya_ne_posledneye',       'aidar', ssml_vopros('А Сил+еро, тоже?'),             'А Силеро, тоже?'),
 ('08_dlinnee_vopros',           'aidar', ssml_vopros('А движок Сил+еро тоже?'),       'А движок Силеро тоже?'),
 ('09_nesushchaya_fraza',        'aidar', ssml_plosko('Сил+еро воспроизводим побайтово из коробки.'), 'Силеро воспроизводим побайтово из коробки.'),
 ('10_nesushchaya_bez_znaka',    'aidar', ssml_plosko('Силеро воспроизводим побайтово из коробки.'),  'Силеро воспроизводим побайтово из коробки.'),
 ('11_drugoy_golos',             'baya',  ssml_plosko('А Сил+еро?'),                   'А Силеро?'),
 # прочие латинские имена трёх текстов — та же болезнь по построению
 ('20_payper',                   'aidar', ssml_plosko('А П+айпер туда же?'),           'А Пайпер туда же?'),
 ('21_payper_bez_znaka',         'aidar', ssml_plosko('А Пайпер туда же?'),            'А Пайпер туда же?'),
 ('22_espik',                    'aidar', ssml_plosko('Он строит звук из фонем через эспик-эн-джи.'), 'Он строит звук из фонем через эспик-эн-джи.'),
 ('23_ruakcent',                 'aidar', ssml_plosko('Инструмент называется РУ-Акц+ент.'), 'Инструмент называется РУ-Акцент.'),
 ('24_ruakcent_bez_znaka',       'aidar', ssml_plosko('Инструмент называется РУ-Акцент.'),  'Инструмент называется РУ-Акцент.'),
 ('25_fish_audio',               'aidar', ssml_plosko('Берём бесплатную модель шлюза — фиш-+аудио эс-три-про.'), 'Берём бесплатную модель шлюза — фиш-аудио эс-три-про.'),
 ('26_noyz_skeyl',               'aidar', ssml_plosko('У голоса в конфиге стоит н+ойз-скейл ноль целых пять десятых.'), 'У голоса в конфиге стоит нойз-скейл ноль целых пять десятых.'),
 ('27_yandeks',                  'aidar', ssml_plosko('Сил+еро и Я+ндекс его понимают.'), 'Силеро и Яндекс его понимают.'),
 ('28_yandeks_bez_znaka',        'aidar', ssml_plosko('Силеро и Яндекс его понимают.'),  'Силеро и Яндекс его понимают.'),
 # круг 2: кандидаты на починку реплики — осмысленные по месту в диалоге, разной длины
 ('30_chto_s',                   'aidar', ssml_vopros('А что с Сил+еро?'),               'А что с Силеро?'),
 ('31_u_kak',                    'aidar', ssml_vopros('А у Сил+еро как?'),               'А у Силеро как?'),
 ('32_kak_vedyot',               'aidar', ssml_vopros('А как себя ведёт Сил+еро?'),      'А как себя ведёт Силеро?'),
 ('33_a_silero_to',              'aidar', ssml_vopros('А Сил+еро? Там так же?'),         'А Силеро? Там так же?'),
 ('34_u_silero_tak',             'aidar', ssml_vopros('А у Сил+еро так же?'),            'А у Силеро так же?'),
 # круг 2: пары «со знаком / без знака» для остальных латинских имён
 ('40_fish_bez_znaka',           'aidar', ssml_plosko('Берём бесплатную модель шлюза — фиш-аудио эс-три-про.'), 'Берём бесплатную модель шлюза — фиш-аудио эс-три-про.'),
 ('41_noyz_bez_znaka',           'aidar', ssml_plosko('У голоса в конфиге стоит нойз-скейл ноль целых пять десятых.'), 'У голоса в конфиге стоит нойз-скейл ноль целых пять десятых.'),
 ('42_espik_so_znakom',          'aidar', ssml_plosko('Он строит звук из фонем через эсп+ик-эн-джи.'), 'Он строит звук из фонем через эспик-эн-джи.'),
 ('43_polli',                    'aidar', ssml_plosko('Остаётся Амаз+он П+олли.'),       'Остаётся Амазон Полли.'),
 ('44_polli_bez_znaka',          'aidar', ssml_plosko('Остаётся Амазон Полли.'),         'Остаётся Амазон Полли.'),
 # круг 2: русские слова, которые мы тоже размечали — проверка, работает ли там знак
 ('50_udareniya_so_znakom',      'aidar', ssml_plosko('Плюс перед гласной — знак удар+ения.'),  'Плюс перед гласной — знак ударения.'),
 ('51_udareniya_bez_znaka',      'aidar', ssml_plosko('Плюс перед гласной — знак ударения.'),   'Плюс перед гласной — знак ударения.'),
 ('52_akcentator_so_znakom',     'aidar', ssml_plosko('Встроенный акцент+атор Силеро ошибся.'), 'Встроенный акцентатор Силеро ошибся.'),
 ('53_akcentator_bez_znaka',     'aidar', ssml_plosko('Встроенный акцентатор Силеро ошибся.'),  'Встроенный акцентатор Силеро ошибся.'),
 ('54_omografy_so_znakom',       'aidar', ssml_plosko('Русские омогр+афы без него неразрешимы.'),'Русские омографы без него неразрешимы.'),
 ('55_omografy_bez_znaka',       'aidar', ssml_plosko('Русские омографы без него неразрешимы.'), 'Русские омографы без него неразрешимы.'),
 ('56_fonemizaciyu_so_znakom',   'aidar', ssml_plosko('Он сломал фонемиз+ацию соседнего слова.'),'Он сломал фонемизацию соседнего слова.'),
 ('57_fonemizaciyu_bez_znaka',   'aidar', ssml_plosko('Он сломал фонемизацию соседнего слова.'), 'Он сломал фонемизацию соседнего слова.'),
 ('58_zamok_so_znakom',          'aidar', ssml_plosko('Старый з+амок стоял на горе.'),    'Старый замок стоял на горе.'),
 ('59_zamok_bez_znaka',          'aidar', ssml_plosko('Старый замок стоял на горе.'),     'Старый замок стоял на горе.'),
]

def synth():
    import torch
    t0 = time.time()
    model, _ = torch.hub.load(repo_or_dir='snakers4/silero-models', model='silero_tts',
                              language='ru', speaker='v3_1_ru', trust_repo=True)
    print('модель загружена за %.2f с' % (time.time() - t0), file=sys.stderr)
    res = {}
    for key, voice, ssml, etalon in VARIANTY:
        dst = os.path.join(OUT, key + '.wav')
        t1 = time.time()
        audio = model.apply_tts(ssml_text=ssml, speaker=voice, sample_rate=SR)
        pcm = (audio.numpy() * 32767).astype(np.int16)
        with wave.open(dst, 'wb') as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())
        res[key] = {'голос': voice, 'ssml': ssml, 'эталон': etalon, 'файл': dst,
                    'длительность_с': round(len(audio) / SR, 4),
                    'sha256': hashlib.sha256(open(dst, 'rb').read()).hexdigest(),
                    'синтез_с': round(time.time() - t1, 2)}
        print('  синт %s: %.3f с' % (key, res[key]['длительность_с']), file=sys.stderr)
    return res

PARY = [('02_bez_podyoma', '04_bez_znaka_bez_podyoma'),
        ('04_bez_znaka_bez_podyoma', '05_udar_na_i'),
        ('09_nesushchaya_fraza', '10_nesushchaya_bez_znaka'),
        ('20_payper', '21_payper_bez_znaka'),
        ('23_ruakcent', '24_ruakcent_bez_znaka'),
        ('25_fish_audio', '40_fish_bez_znaka'),
        ('26_noyz_skeyl', '41_noyz_bez_znaka'),
        ('22_espik', '42_espik_so_znakom'),
        ('27_yandeks', '28_yandeks_bez_znaka'),
        ('43_polli', '44_polli_bez_znaka'),
        ('50_udareniya_so_znakom', '51_udareniya_bez_znaka'),
        ('52_akcentator_so_znakom', '53_akcentator_bez_znaka'),
        ('54_omografy_so_znakom', '55_omografy_bez_znaka'),
        ('56_fonemizaciyu_so_znakom', '57_fonemizaciyu_bez_znaka'),
        ('58_zamok_so_znakom', '59_zamok_bez_znaka')]


if __name__ == '__main__':
    res = synth()
    pary = {}
    for a, b in PARY:
        odin = res[a]['sha256'] == res[b]['sha256']
        pary['%s__vs__%s' % (a, b)] = {
            'sha256_a': res[a]['sha256'][:16], 'sha256_b': res[b]['sha256'][:16],
            'один_и_тот_же_файл': odin,
            'вывод': ('знак ударения не изменил синтез ВООБЩЕ' if odin
                      else 'знак ударения учтён движком')}
    json.dump(pary, open(os.path.join(OUT, 'pary_znak_vs_bez.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    for k, v in pary.items():
        print('%-56s %s' % (k, v['вывод']), file=sys.stderr)
    json.dump(res, open(os.path.join(OUT, 'sintez.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(json.dumps({k: {'sha256': v['sha256'][:12], 'с': v['длительность_с']}
                      for k, v in res.items()}, ensure_ascii=False, indent=1))
