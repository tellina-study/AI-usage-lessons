# -*- coding: utf-8 -*-
"""Chatterbox Multilingual V3 (ResembleAI).

Русский подтверждён НЕ только карточкой, а исходным кодом модели:
`SUPPORTED_LANGUAGES` в `src/chatterbox/mtl_tts.py` содержит "ru": "Russian"
(прочитано прямым чтением, out/kandidaty-gpu.md §1).

Эмоция: `exaggeration` -> `emotion_adv = exaggeration * torch.ones(1,1,1)`
(строки 276, 306–311 того же файла). Это ОДИН СКАЛЯР НА ВСЮ ФРАЗУ — массива
по словам/фонемам нет. Проверяем тремя значениями: 0.2 / 0.5 (по умолчанию) /
0.9 — и отдельно собственный шум движка повторными вызовами при одних и тех
же параметрах, иначе разницу между значениями не отличить от разброса.

ВОДЯНОЙ ЗНАК: на каждый выход безусловно ставится `perth.PerthImplicitWatermarker`
(строки 7/175/354 mtl_tts.py), отключателя в коде нет. Для публикуемого
выпуска курса это отдельный вопрос, здесь просто названо.

УДАРЕНИЯ (issue #383, ручная проверка): `t3_model="v3"` работает ТОЛЬКО с
GitHub main (`git+https://github.com/resemble-ai/chatterbox.git`) — в
pip-пакете `chatterbox-tts==0.1.7` этого кейворда ещё нет, from_pretrained()
падает TypeError. Отдельно: tokenizer.py сам, без ошибки, тихо пропускает
русские ударения, если не поставлен необязательный пакет
`russian_text_stresser` (предупреждение в логе: "russian_text_stresser not
available - Russian stress labeling skipped") — без него звучит заметно
роботичнее именно на русском. Проверено прямым чтением PR resemble-ai/
chatterbox#295: `RussianTextStresser.stress_text()` (ударение — combining
acute U+0301 ПОСЛЕ гласной, не "+" ПЕРЕД) — ровно та же функция вшита в
tokenizer на этапе обучения, так что это не альтернатива, а то, что модель
реально видела. Установка обоих — в `ustanovit.sh`.
"""
import sys

from obshchee import Dvizhok

VARIANTY = {"tiho": 0.2, "obychno": 0.5, "gromko": 0.9}


class Chatterbox(Dvizhok):
    kluch = "chatterbox-v3"
    vram_gb = 7.0
    istochnik_vram = ("своего числа авторы не называют; 6–7 ГБ — отчёты сообщества "
                      "(issue #44 мейнтейнера). Фактический расход печатается ниже")
    nuzhen_obrazec = False
    licenziya_vesov = "MIT (карточка HF)"
    licenziya_vyvoda = "MIT, ограничений на вывод нет; но водяной знак perth ставится безусловно"
    emociya = "exaggeration (скаляр 0..1) — ВСЯ ФРАЗА"
    kachaet_gb = 3.21

    def __init__(self):
        self.m = None

    def zagruzit(self):
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        # t3_model="v3" обязателен: без него грузится V2, а не V3
        # (out/kandidaty-gpu.md §2.2 — прочитано в from_pretrained).
        self.m = ChatterboxMultilingualTTS.from_pretrained(device="cuda", t3_model="v3")
        return {"частота_гц": int(self.m.sr)}

    def varianty(self):
        return list(VARIANTY.keys())

    def sintez(self, tekst, variant="obychno"):
        wav = self.m.generate(tekst, language_id="ru",
                              exaggeration=VARIANTY[variant], cfg_weight=0.5)
        try:
            a = wav.squeeze().detach().cpu().numpy()
        except AttributeError:
            a = wav
        return a, int(self.m.sr)

    def osvobodit(self):
        self.m = None
