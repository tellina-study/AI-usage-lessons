# -*- coding: utf-8 -*-
"""Второй проход: пишем ИНСТРУКЦИЮ по лучшим практикам (найденным в вебе),
не меняя официальные dvizhki/*.py.

VoxCPM2 (voxcpm.readthedocs.io/cookbook, voicecreator.pro):
  - слой базовый+текстурный+vivid вместо плоского "живо, с выражением"
  - эмоция должна быть СИЛЬНОЙ и конкретной, не общей
  - текст УЖЕ угроза -> сильный дескриптор должен сработать (не mismatch)

Chatterbox (freakyjolly.com guide):
  - рост exaggeration разгоняет речь -> компенсировать ниже cfg_weight
  - "драматическая" связка: exaggeration 0.7-0.8 + cfg_weight ~0.3
"""
import os
import sys
import numpy as np

HERE = "/tmp/claude-1000/-home-levko-AI-usage-lessons/ad973b70-039f-42a9-aa94-039686dc3464/scratchpad/zvuk/library/seminars/sem-14/stend/zamery-9/gpu-nabor"
sys.path.insert(0, HERE)
os.chdir(HERE)

import obshchee  # noqa: E402

TEKST = "Я покажу вам, как собак распускать!"
OUT = "/tmp/claude-1000/-home-levko-AI-usage-lessons/ad973b70-039f-42a9-aa94-039686dc3464/scratchpad/instrukciya2"
os.makedirs(OUT, exist_ok=True)


def izmerit(path):
    import wave
    w = wave.open(path, "rb")
    sr = w.getframerate()
    n = w.getnframes()
    raw = w.readframes(n)
    a = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    rms = np.sqrt(np.mean(a ** 2)) if a.size else 0.0
    dur = n / sr if sr else 0.0
    print(f"  {os.path.basename(path):60s} dur={dur:5.2f}s rms_dbfs={20*np.log10(rms+1e-9):6.1f}dB")


print("=== chatterbox-v3: драматическая связка exaggeration+cfg_weight ===")
from chatterbox.mtl_tts import ChatterboxMultilingualTTS  # noqa: E402
m = ChatterboxMultilingualTTS.from_pretrained(device="cuda", t3_model="v3")
kombinacii = [
    ("baseline_gromko", 0.9, 0.5),
    ("dramaticheski_07_03", 0.7, 0.3),
    ("dramaticheski_08_03", 0.8, 0.3),
]
for imya, exaggeration, cfg_weight in kombinacii:
    wav = m.generate(TEKST, language_id="ru", exaggeration=exaggeration,
                      cfg_weight=cfg_weight, temperature=0.8)
    try:
        a = wav.squeeze().detach().cpu().numpy()
    except AttributeError:
        a = wav
    path = os.path.join(OUT, f"chatterbox-v3_{imya}_exag{exaggeration}_cfg{cfg_weight}.wav")
    obshchee.zapisat_wav(path, a, int(m.sr))
    izmerit(path)
del m
import torch  # noqa: E402
torch.cuda.empty_cache()

print()
print("=== voxcpm2: инструкция по лучшим практикам (basic+textured+vivid) ===")
from voxcpm import VoxCPM  # noqa: E402
m2 = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
sr2 = int(m2.tts_model.sample_rate)

varianty = {
    # старая версия для контраста
    "staraya_ru": "(живо, с выражением, меняя интонацию)",
    # новая: basic (мужчина средних лет) + textured (хриплый властный) +
    # vivid (злится, угрожает, повышает голос к концу) — RU
    "novaya_sloy_ru": ("(мужчина средних лет, хриплый властный голос; "
                        "зло, с угрозой, повышает голос к концу фразы, "
                        "почти кричит)"),
    # та же структура на EN (cookbook-примеры в основном на EN)
    "novaya_sloy_en": ("(middle-aged man, hoarse commanding voice; "
                        "furious, menacing, raising his voice toward the "
                        "end of the phrase, almost shouting)"),
}
for imya, prefiks in varianty.items():
    for cfg_value in (2.0, 3.0):
        wav = m2.generate(text=prefiks + TEKST, cfg_value=cfg_value,
                           inference_timesteps=10, normalize=True)
        path = os.path.join(OUT, f"voxcpm2_{imya}_cfg{cfg_value}.wav")
        obshchee.zapisat_wav(path, wav, sr2)
        izmerit(path)

print()
print(f"готово -> {OUT}")
