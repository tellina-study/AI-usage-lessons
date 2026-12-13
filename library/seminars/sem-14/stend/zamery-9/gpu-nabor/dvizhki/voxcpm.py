# -*- coding: utf-8 -*-
"""VoxCPM2 (OpenBMB).

Единственный кандидат, у которого число видеопамяти названо САМИМИ АВТОРАМИ:
таблица «Model Details» README, строка `| VRAM | ~8 GB |` (прямая цитата,
out/kandidaty-gpu.md §1). У остальных — отчёты сообщества или ничего.

Эмоция: описание манеры в КРУГЛЫХ СКОБКАХ в начале текста, напр.
`(slightly faster, cheerful tone)Текст…`. Действует на ВСЮ ФРАЗУ — привязки к
слову нет.

Авторы сами предупреждают о невоспроизводимости: «Voice Design and Style
Control results may vary between runs; generating 1–3 times is recommended».
Поэтому повторные прогоны здесь не перестраховка, а требование самих авторов,
совпавшее с требованием Замера 6.

Скобка для русского написана ПО-РУССКИ намеренно: примеры README на
английском, и слушается ли русская скобка — ровно то, что замер выясняет, а
не предполагает.
"""
from obshchee import Dvizhok

VARIANTY = {
    "bez_ukazaniya": "",
    "s_emociey_ru": "(живо, с выражением, меняя интонацию)",
    "s_emociey_en": "(lively, expressive, with varied intonation)",
}


class VoxCPM2(Dvizhok):
    kluch = "voxcpm2"
    vram_gb = 8.0
    istochnik_vram = "прямая цитата таблицы README: `| VRAM | ~8 GB |` — число от авторов"
    nuzhen_obrazec = False
    licenziya_vesov = "Apache-2.0 (карточка HF)"
    licenziya_vyvoda = "Apache-2.0; README дословно: «free for commercial use»"
    emociya = "описание манеры в скобках в начале текста — ВСЯ ФРАЗА"
    kachaet_gb = 4.96

    def __init__(self):
        self.m = None
        self.sr = None

    def zagruzit(self):
        from voxcpm import VoxCPM
        self.m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
        self.sr = int(self.m.tts_model.sample_rate)
        return {"частота_гц": self.sr}

    def varianty(self):
        return list(VARIANTY.keys())

    def sintez(self, tekst, variant="bez_ukazaniya"):
        wav = self.m.generate(text=VARIANTY[variant] + tekst,
                              cfg_value=2.0, inference_timesteps=10)
        return wav, self.sr

    def osvobodit(self):
        self.m = None
