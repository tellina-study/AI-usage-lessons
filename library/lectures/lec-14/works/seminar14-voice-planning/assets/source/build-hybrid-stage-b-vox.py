# -*- coding: utf-8 -*-
"""Стадия Б (venv VoxCPM2): combined ref+continuation на каждый бит --
reference_wav_path = оригинальный одобренный бит (тон/интонация),
prompt_wav_path+prompt_text = ESpeech-клон того же бита с верными
ударениями (стадия A). text = ПРОСТОЙ текст без скобочной инструкции
(инструкция в тексте при combined-режиме озвучивается буквально --
находка этой сессии). Крик собаки вклеивается как есть (не лексика).
AGC + склейка, как в оригинальном ozvuchit_hameleon.py."""
import os
import sys
import numpy as np
import librosa
import soundfile as sf

HERE = "/tmp/claude-1000/-home-levko-AI-usage-lessons/ad973b70-039f-42a9-aa94-039686dc3464/scratchpad/zvuk/library/seminars/sem-14/stend/zamery-9/gpu-nabor"
sys.path.insert(0, HERE)
os.chdir(HERE)

ORIG_BITY = os.path.join(HERE, "out", "ozvuchka_hameleon")
PROMT_BITY = "/tmp/claude-1000/-home-levko-AI-usage-lessons/ad973b70-039f-42a9-aa94-039686dc3464/scratchpad/espeech/out/perevozvuchka_hameleon_v3"
OUT = PROMT_BITY

TARGET_DB = {"rasskazchik": -16.0, "khryukin": -13.0, "ochumelov": -14.0,
             "gorodovoy": -18.0, "tolpa": -14.0}

SCENA = [
    ("rasskazchik", "Через базарную площадь идёт полицейский надзиратель Очумелов в новой шинели и с узелком в руке.", 0.35),
    ("rasskazchik", "За ним шагает рыжий городовой с решетом, доверху наполненным конфискованным крыжовником.", 0.60),
    ("rasskazchik", "Кругом тишина… На площади ни души…", 0.60),
    ("rasskazchik", "Открытые двери лавок и кабаков глядят на свет божий уныло, как голодные пасти; около них нет даже нищих.", 0.70),
    ("khryukin", "Так ты кусаться, окаянная? Ребята, не пущай её! Нынче не велено кусаться!", 0.20),
    ("khryukin", "Держи!", 0.30),
    ("khryukin_gasp", "[gasp] [Surprise-ah]", 0.80),
    ("rasskazchik", "Слышен собачий визг.", 0.25),
    ("rasskazchik", "Очумелов глядит в сторону и видит: из дровяного склада купца Пичугина, прыгая на трёх ногах и оглядываясь, бежит собака.", 0.40),
    ("rasskazchik", "За ней гонится человек в ситцевой крахмальной рубахе и расстёгнутой жилетке.", 0.15),
    ("rasskazchik", "Он бежит за ней и, подавшись туловищем вперёд, падает на землю и хватает собаку за задние лапы.", 0.40),
    ("rasskazchik", "Слышен вторично собачий визг и крик: «Не пущай!»", 0.35),
    ("rasskazchik", "Из лавок высовываются сонные физиономии, и скоро около дровяного склада, словно из земли выросши, собирается толпа.", 0.70),
    ("gorodovoy", "Никак беспорядок, ваше благородие!..", 0.60),
    ("rasskazchik", "Очумелов делает полуоборот налево и шагает к сборищу.", 0.35),
    ("rasskazchik", "Около самых ворот склада, видит он, стоит вышеписанный человек в расстёгнутой жилетке", 0.15),
    ("rasskazchik", "и, подняв вверх правую руку, показывает толпе окровавленный палец.", 0.40),
    ("rasskazchik", "На полупьяном лице его как бы написано: «Ужо я сорву с тебя, шельма!» да и самый палец имеет вид знамения победы.", 0.40),
    ("rasskazchik", "В этом человеке Очумелов узнаёт золотых дел мастера Хрюкина.", 0.40),
    ("rasskazchik", "В центре толпы, растопырив передние ноги и дрожа всем телом, сидит на земле сам виновник скандала", 0.15),
    ("rasskazchik", "— белый борзой щенок с острой мордой и жёлтым пятном на спине.", 0.35),
    ("rasskazchik", "В слезящихся глазах его выражение тоски и ужаса.", 0.70),
    ("ochumelov", "По какому это случаю тут? Почему тут?", 0.25),
    ("ochumelov", "Это ты зачем палец?.. Кто кричал?", 0.50),
    ("khryukin", "Иду я, ваше благородие, никого не трогаю…", 0.35),
    ("khryukin", "Насчёт дров с Митрий Митричем, — и вдруг эта подлая ни с того, ни с сего за палец…", 0.40),
    ("khryukin", "Вы меня извините, я человек, который работающий… Работа у меня мелкая.", 0.35),
    ("khryukin", "Пущай мне заплатят, потому — я этим пальцем, может, неделю не пошевельну…", 0.40),
    ("khryukin", "Этого, ваше благородие, и в законе нет, чтоб от твари терпеть…", 0.40),
    ("khryukin", "Ежели каждый будет кусаться, то лучше и не жить на свете…", 0.70),
    ("ochumelov", "Гм!.. Хорошо… Хорошо… Чья собака?", 0.35),
    ("ochumelov", "Я этого так не оставлю. Я покажу вам, как собак распускать!", 0.35),
    ("ochumelov", "Пора обратить внимание на подобных господ, не желающих подчиняться постановлениям!", 0.35),
    ("ochumelov", "Как оштрафуют его, мерзавца, так он узнает у меня, что значит собака и прочий бродячий скот!", 0.40),
    ("ochumelov", "Я ему покажу Кузькину мать!..", 0.30),
    ("ochumelov", "Елдырин, узнай, чья это собака, и составляй протокол!", 0.35),
    ("ochumelov", "А собаку истребить надо. Немедля! Она наверное бешеная… Чья это собака, спрашиваю?", 0.70),
    ("tolpa", "Это, кажись, генерала Жигалова!", 0.60),
    ("ochumelov", "Генерала Жигалова? Гм!..", 0.30),
    ("ochumelov", "Сними-ка, Елдырин, с меня пальто… Ужас как жарко! Должно полагать, перед дождём…", 0.40),
    ("ochumelov", "Одного только я не понимаю: как она могла тебя укусить? Нешто она достанет до пальца?", 0.40),
    ("ochumelov", "Она маленькая, а ты ведь вон какой здоровила!", 0.35),
    ("ochumelov", "Ты, должно быть, расковырял палец гвоздиком, а потом и пришла в твою голову идея, чтоб сорвать.", 0.40),
    ("ochumelov", "Ты ведь… известный народ! Знаю вас, чертей!", 0.0),
]


def effektivnaya_gromkost_db(wav, sr, window_ms=50, top_pct=0.2):
    win = max(1, int(sr * window_ms / 1000))
    n = len(wav) // win
    if n < 1:
        return 20 * np.log10(np.sqrt(np.mean(wav ** 2) + 1e-12) + 1e-9)
    frames = wav[:n * win].reshape(n, win)
    frame_rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12)
    k = max(1, int(n * top_pct))
    return 20 * np.log10(np.mean(np.sort(frame_rms)[-k:]) + 1e-9)


def avtomaticheskoe_vyravnivanie(wav, sr, target_db, window_ms=300, hop_ms=100,
                                  max_boost_db=18.0, max_cut_db=10.0, potolok_db=-1.0):
    n = len(wav)
    potolok_lin = 10 ** (potolok_db / 20)
    win = max(1, int(sr * window_ms / 1000))
    hop = max(1, int(sr * hop_ms / 1000))
    centers, gains = [], []
    i = 0
    while i < n:
        seg = wav[i:i + win]
        if seg.size == 0:
            break
        rms_db = 20 * np.log10(np.sqrt(np.mean(seg ** 2) + 1e-12) + 1e-9)
        gains.append(np.clip(target_db - rms_db, -max_cut_db, max_boost_db))
        centers.append(i + win / 2)
        i += hop
    centers, gains = np.array(centers), np.array(gains)
    if len(gains) > 5:
        gains = np.convolve(gains, np.ones(5) / 5, mode="same")
    rms_curve = np.interp(np.arange(n), centers, gains,
                           left=gains[0] if len(gains) else 0.0,
                           right=gains[-1] if len(gains) else 0.0)
    peak_win = max(1, int(sr * 0.005))
    n_peak = (n + peak_win - 1) // peak_win
    peak_curve = np.empty(n)
    for k in range(n_peak):
        a, b = k * peak_win, min((k + 1) * peak_win, n)
        peak = np.max(np.abs(wav[a:b])) + 1e-12
        peak_curve[a:b] = 20 * np.log10(potolok_lin / peak)
    final_curve = np.minimum(rms_curve, peak_curve)
    out = wav * (10 ** (final_curve / 20))
    peak_out = np.max(np.abs(out)) + 1e-12
    if peak_out > potolok_lin:
        out = out * (potolok_lin / peak_out)
    return out


print("=== VoxCPM2 combined ref+continuation, 44 бита ===")
from voxcpm import VoxCPM  # noqa: E402
m2 = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
sr2 = int(m2.tts_model.sample_rate)

gasp_wav, sr_gasp = sf.read(
    "/tmp/claude-1000/-home-levko-AI-usage-lessons/ad973b70-039f-42a9-aa94-039686dc3464/"
    "scratchpad/espeech/out/perevozvuchka_hameleon/gasp_khryukin.wav")

syrye = []
bit_n = 0
for rol, tekst, pauza in SCENA:
    bit_n += 1
    if rol == "khryukin_gasp":
        syrye.append(("khryukin", gasp_wav, sr_gasp, pauza))
        print(f"  бит {bit_n:3d} [khryukin_gasp] (вклеен напрямую)")
        continue
    orig_path = os.path.join(ORIG_BITY, f"bit_{bit_n:03d}_{rol}.wav")
    promt_path = os.path.join(PROMT_BITY, f"promt_{bit_n:03d}_{rol}.wav")
    assert os.path.exists(orig_path), orig_path
    assert os.path.exists(promt_path), promt_path
    wav = m2.generate(text=tekst, cfg_value=2.0, inference_timesteps=10, normalize=True,
                       reference_wav_path=orig_path,
                       prompt_wav_path=promt_path, prompt_text=tekst)
    wav = np.asarray(wav, dtype=np.float64).reshape(-1)
    syrye.append((rol, wav, sr2, pauza))
    print(f"  бит {bit_n:3d} [{rol:12s}] {tekst[:35]:35s} dur={len(wav)/sr2:5.2f}s")

print()
print("--- AGC-выравнивание + склейка ---")
sklejka = []
for rol, wav, sr_in, pauza in syrye:
    if sr_in != sr2:
        wav = librosa.resample(wav.astype(np.float64), orig_sr=sr_in, target_sr=sr2)
    wav_vyr = avtomaticheskoe_vyravnivanie(wav, sr2, TARGET_DB[rol])
    sklejka.append(wav_vyr)
    if pauza > 0:
        sklejka.append(np.zeros(int(pauza * sr2)))

final = np.concatenate(sklejka)
path_final = os.path.join(OUT, "hameleon-vox-v3-combined.wav")
sf.write(path_final, final, sr2)
print(f"\nИТОГО: dur={len(final)/sr2:.2f}s")
print(f"готово -> {path_final}")
