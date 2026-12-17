# -*- coding: utf-8 -*-
"""Стадия A (venv ESpeech): для каждого из 44 битов -- клонируем
ОРИГИНАЛЬНЫЙ одобренный VoxCPM2-бит (голос+интонация совпадают с
финальным референсом) и генерируем ТЕКСТ С ВЕРНЫМИ УДАРЕНИЯМИ
(RUAccent). Результат -- "промпт"-файлы для стадии Б (VoxCPM2
combined ref+continuation)."""
import os
import soundfile as sf
import numpy as np
import torch
import torchaudio
from huggingface_hub import hf_hub_download


def _load_cherez_soundfile(path, *args, **kwargs):
    data, sr = sf.read(path, dtype="float32", always_2d=True)
    return torch.from_numpy(data.T), sr


torchaudio.load = _load_cherez_soundfile

from ruaccent import RUAccent  # noqa: E402
from f5_tts.model import DiT  # noqa: E402
from f5_tts.infer.utils_infer import (  # noqa: E402
    load_model, load_vocoder, preprocess_ref_audio_text, infer_process,
)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "perevozvuchka_hameleon_v3")
ORIG_BITY = "/tmp/claude-1000/-home-levko-AI-usage-lessons/ad973b70-039f-42a9-aa94-039686dc3464/scratchpad/zvuk/library/seminars/sem-14/stend/zamery-9/gpu-nabor/out/ozvuchka_hameleon"
os.makedirs(OUT, exist_ok=True)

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

print("=== ESpeech-TTS-1 + RUAccent ===")
ckpt = hf_hub_download("ESpeech/ESpeech-TTS-1_SFT-256K", "espeech_tts_256k.pt")
vocab = hf_hub_download("ESpeech/ESpeech-TTS-1_SFT-256K", "vocab.txt")
CFG = dict(dim=1024, depth=22, heads=16, ff_mult=2, text_dim=512, conv_layers=4)
model = load_model(DiT, CFG, ckpt, vocab_file=vocab)
vocoder = load_vocoder()

accentizer = RUAccent()
accentizer.load(omograph_model_size="turbo3.1", use_dictionary=True)

print()
print("=== клонируем каждый оригинальный бит с RUAccent-текстом ===")
bit_n = 0
for rol, tekst, pauza in SCENA:
    bit_n += 1
    if rol == "khryukin_gasp":
        print(f"  бит {bit_n:3d} [khryukin_gasp] -- пропуск (не лексика)")
        continue
    orig_path = os.path.join(ORIG_BITY, f"bit_{bit_n:03d}_{rol}.wav")
    assert os.path.exists(orig_path), f"нет оригинала: {orig_path}"
    ref_audio, ref_text = preprocess_ref_audio_text(orig_path, tekst)
    tekst_razmechen = accentizer.process_all(tekst) + " "
    wav, sr, _ = infer_process(ref_audio, ref_text, tekst_razmechen, model, vocoder,
                                speed=1.0, nfe_step=32)
    out_path = os.path.join(OUT, f"promt_{bit_n:03d}_{rol}.wav")
    sf.write(out_path, np.asarray(wav), sr)
    print(f"  бит {bit_n:3d} [{rol:12s}] {tekst[:35]:35s} dur={len(wav)/sr:5.2f}s")

print(f"готово -> {OUT}")
