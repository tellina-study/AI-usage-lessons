# -*- coding: utf-8 -*-
"""Переозвучка «Хамелеона» через ESpeech-TTS-1 + RUAccent, вместо
VoxCPM2. Та же методика ролей/текста, что в ozvuchit_hameleon.py, но:
  - референсы голосов по-прежнему генерирует VoxCPM2 (bracket-инструкции
    там реально работают) -- двухшаговка, которую мы проверили.
  - сам текст идёт через RUAccent (авторазметка ударений) и ESpeech
    (correct ударения, voice cloning с референса).
  - VoxCPM2-специфичная разметка ([stress], {HH M}, [angry] и т.п.)
    для ESpeech не задокументирована -- снята из текста.
  - некогда-лексический крик боли собаки ("[gasp] [Surprise-ah]")
    всё равно генерируется VoxCPM2 напрямую и вклеивается как есть --
    это не русская фонетика, ESpeech тут не при чём.
  - у Очумелова ДВА референса: спокойный (почти все биты) и
    отдельный "вспышка" для "Кузькину мать" -- сохраняем главный урок
    прошлой итерации (речь vs крик), раз сам ESpeech не имеет
    bracket-инструкций тона.
"""
import os
import sys
import tempfile
import numpy as np
import librosa
import soundfile as sf
import torch
import torchaudio
from huggingface_hub import hf_hub_download

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "perevozvuchka_hameleon")
os.makedirs(OUT, exist_ok=True)


def _load_cherez_soundfile(path, *args, **kwargs):
    data, sr = sf.read(path, dtype="float32", always_2d=True)
    return torch.from_numpy(data.T), sr


torchaudio.load = _load_cherez_soundfile

from ruaccent import RUAccent  # noqa: E402
from f5_tts.model import DiT  # noqa: E402
from f5_tts.infer.utils_infer import (  # noqa: E402
    load_model, load_vocoder, preprocess_ref_audio_text, infer_process,
)

AKUSTIKA = "close-miked, clear studio sound, no reverb"
GOLOS = {
    "rasskazchik": f"an engaged, lively middle-aged man, {AKUSTIKA}",
    "khryukin": f"a stout tradesman, solid resonant voice, slightly tipsy, {AKUSTIKA}",
    "ochumelov": f"a middle-aged man, deep powerful authoritative voice, speaking in a controlled measured way, not shouting, {AKUSTIKA}",
    "gorodovoy": f"a man, squeaky obsequious tone, {AKUSTIKA}",
    "tolpa": f"a man from the crowd, ordinary plain voice, {AKUSTIKA}",
}
OCHUMELOV_VSPYSHKA_TON = ("strict, loud, forceful SPEECH -- not a scream "
                           "or yell, still clearly talking")
NEYTRALNAYA = "Это просто пример голоса для настройки."
TARGET_DB = {"rasskazchik": -16.0, "khryukin": -13.0, "ochumelov": -14.0,
             "gorodovoy": -18.0, "tolpa": -14.0}

# (роль, текст, пауза_после_с); спец-маркеры: role="ochumelov_vspyshka"
# для бита-вспышки, role="khryukin_gasp" для некогда-лексического крика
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
    ("ochumelov_vspyshka", "Я ему покажу Кузькину мать!..", 0.30),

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


print("=== шаг 1 (уже сделан в venv VoxCPM2): загрузка референсов с диска ===")
REF_WAV = {}
for rol in GOLOS:
    REF_WAV[rol] = os.path.join(OUT, f"referens_{rol}.wav")
REF_WAV["ochumelov_vspyshka"] = os.path.join(OUT, "referens_ochumelov_vspyshka.wav")
for rol, p in REF_WAV.items():
    assert os.path.exists(p), f"нет референса: {p}"
print(f"  {len(REF_WAV)} референсов найдено")

gasp_wav, sr2 = sf.read(os.path.join(OUT, "gasp_khryukin.wav"))
print(f"  gasp: {len(gasp_wav)/sr2:.2f}с (sr={sr2})")

print()
print("=== шаг 3: ESpeech-TTS-1 + RUAccent ===")
ckpt = hf_hub_download("ESpeech/ESpeech-TTS-1_SFT-256K", "espeech_tts_256k.pt")
vocab = hf_hub_download("ESpeech/ESpeech-TTS-1_SFT-256K", "vocab.txt")
CFG = dict(dim=1024, depth=22, heads=16, ff_mult=2, text_dim=512, conv_layers=4)
model = load_model(DiT, CFG, ckpt, vocab_file=vocab)
vocoder = load_vocoder()
sr_e = 24000

accentizer = RUAccent()
accentizer.load(omograph_model_size="turbo3.1", use_dictionary=True)

ref_processed = {}
for rol in list(GOLOS) + ["ochumelov_vspyshka"]:
    ref_processed[rol] = preprocess_ref_audio_text(REF_WAV[rol], NEYTRALNAYA)

print()
print("=== шаг 4: 44 бита ===")
syrye = []
bit_n = 0
for rol, tekst, pauza in SCENA:
    bit_n += 1
    if rol == "khryukin_gasp":
        syrye.append(("khryukin", gasp_wav, sr2, pauza))
        print(f"  бит {bit_n:3d} [khryukin_gasp ] (вклеен напрямую)            dur={len(gasp_wav)/sr2:5.2f}s")
        continue
    tekst_razmechen = accentizer.process_all(tekst) + " "
    ref_audio, ref_text = ref_processed[rol]
    wav, sr_out, _ = infer_process(ref_audio, ref_text, tekst_razmechen, model, vocoder,
                                    speed=1.0, nfe_step=32)
    wav = np.asarray(wav)
    rol_agc = "ochumelov" if rol == "ochumelov_vspyshka" else rol
    syrye.append((rol_agc, wav, sr_out, pauza))
    print(f"  бит {bit_n:3d} [{rol:18s}] {tekst[:35]:35s} dur={len(wav)/sr_out:5.2f}s")

print()
print("--- AGC-выравнивание + склейка (ресэмплинг к 24000) ---")
sklejka = []
for rol, wav, sr_in, pauza in syrye:
    if sr_in != sr_e:
        wav = librosa.resample(wav.astype(np.float64), orig_sr=sr_in, target_sr=sr_e)
    wav_vyr = avtomaticheskoe_vyravnivanie(wav, sr_e, TARGET_DB[rol])
    sklejka.append(wav_vyr)
    if pauza > 0:
        sklejka.append(np.zeros(int(pauza * sr_e)))

final = np.concatenate(sklejka)
path_final = os.path.join(OUT, "hameleon-espeech.wav")
sf.write(path_final, final, sr_e)
print(f"\nИТОГО: dur={len(final)/sr_e:.2f}s")
print(f"готово -> {path_final}")
