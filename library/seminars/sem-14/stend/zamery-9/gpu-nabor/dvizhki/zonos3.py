# -*- coding: utf-8 -*-
"""ZONOS3-Mini (Zyphra) — НЕОБЯЗАТЕЛЬНАЯ часть набора.

Зачем она вообще нужна. Это ЕДИНСТВЕННАЯ прочитанная модель, где эмоция
одновременно: (1) число, (2) с именем и диапазоном, (3) привязанное к куску
текста — то есть пословно. `controls: {"mood.valence": 3.2}`, направления и
диапазоны перечислены в её собственном файле
`assets/steering/studio_bundle_mect60k_x10.json`, у всех направлений
настроения и подачи стоит `"spannable": true`, а `control_spans` +
`control_span_follow: "reading"` привязывают дозу к читаемому в этот момент
месту. README дословно: «Steer emotion, pace and delivery down to individual
words». Русский — в официальном списке 43 языков, и в репозитории лежит
русский выравнивающий заголовок `web/laci/zonos3_mini_heads_ru.json`.

ПОЧЕМУ ОНА НЕ СТАВИТСЯ ПО УМОЛЧАНИЮ — сказано здесь заранее, а не падением
на середине прогона:
  * её нельзя поставить одной строкой pip — нужен `git clone --recurse-submodules`,
    `uv` (проект пинит python 3.12) и набор инструментов CUDA 12.8 (CUDA_HOME);
  * первый запуск СОБИРАЕТ ядра CUDA на лету — README: «takes several minutes»;
  * работает не как библиотека, а как СЕРВЕР на 127.0.0.1:1919;
  * числа видеопамяти авторы НЕ НАЗЫВАЮТ. Названо только: вес ветки PyTorch
    «about 9 GB with the default decoder» и что сервер «tested on H100».
    Влезет ли она в 16 ГБ — НЕИЗВЕСТНО, и это главный риск кандидата.
  * русского голоса среди 27 встроенных НЕТ — по-русски будет говорить
    неродной голос (тот же механизм акцента, что у Qwen3-TTS);
  * движок НЕ нормализует русский текст: README «other languages pass through
    as written» — числа и проценты надо разворачивать словами самим.

Этот модуль НЕ поднимает сервер сам. Он обращается к уже поднятому и, если
сервера нет, честно записывает «не запущен», а не роняет прогон.
"""
import json
import os
import urllib.error
import urllib.request

from obshchee import Dvizhok

ADRES = os.environ.get("ZONOS3_URL", "http://127.0.0.1:1919")
VARIANTY = {
    "rovno": {},
    "zhivo": {"mood.valence": 3.2, "mood.arousal": 3.2},
    "vyrazitelno": {"expressive.expressive": 3.0},
}


class Zonos3Mini(Dvizhok):
    kluch = "zonos3-mini"
    vram_gb = None
    istochnik_vram = ("АВТОРЫ НЕ НАЗЫВАЮТ. Названо только: ветка PyTorch «about 9 GB with "
                      "the default decoder», сервер «tested on H100». Влезет ли в 16 ГБ — "
                      "неизвестно, это измеряется прогоном")
    nuzhen_obrazec = False
    licenziya_vesov = "Apache-2.0 (карточка HF + README: «Model weights are released under Apache 2.0»)"
    licenziya_vyvoda = "Apache-2.0, отдельного соглашения на вывод не нашлось; код репозитория MIT"
    emociya = ("controls {mood.valence, mood.arousal, emotions.*, expressive.*, "
               "emphasis} — ЧИСЛО, привязываемое к КУСКУ ТЕКСТА (spannable)")
    kachaet_gb = 9.0
    chastota = 44100          # предположение; уточняется ответом сервера, см. ниже

    def zagruzit(self):
        req = urllib.request.Request(ADRES + "/health")
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                r.read()
            return {"сервер": "отвечает"}
        except Exception as e:  # noqa: BLE001
            raise RuntimeError(
                f"сервер ZONOS3 на {ADRES} не отвечает ({type(e).__name__}). "
                "Это НЕ ошибка набора: ZONOS3 ставится отдельно "
                "(./ustanovit.sh --s-zonos) и поднимается командой "
                "servers/sgl/scripts/serve.sh — см. README набора §4") from e

    def varianty(self):
        return list(VARIANTY.keys())

    def sintez(self, tekst, variant="rovno"):
        import numpy as np
        telo = {"text": tekst}
        if VARIANTY[variant]:
            telo["controls"] = VARIANTY[variant]
        req = urllib.request.Request(ADRES + "/v2/generate",
                                     data=json.dumps(telo, ensure_ascii=False).encode("utf-8"),
                                     headers={"Content-Type": "application/json"},
                                     method="POST")
        with urllib.request.urlopen(req, timeout=300) as r:
            raw = r.read()
        # Ответ README описывает как сырой PCM. Разрядность/частота в
        # документации не названы — берём 16 бит LE, частоту из self.chastota,
        # и это ПРЕДПОЛОЖЕНИЕ, помеченное как таковое: если длительность
        # получится неправдоподобной, число надо подобрать (ровно тот же
        # контроль правдоподобия, которым подбирался PCM heygen в Замере 6).
        a = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
        return a, self.chastota
