# -*- coding: utf-8 -*-
"""Озвучка фрагмента "Хамелеона" (10 абзацев Чехова, источник —
zamery-7/teksty/audiokniga.md) движком openbmb/VoxCPM2, по методике из
RAZMETKA-VOXCPM2.md. Самодостаточный скрипт: сам генерирует главный
референс-голос для каждой роли холодным стартом (не зависит от файлов
прошлых прогонов), затем — 44 эмоциональных бита, AGC-выравнивание,
склейка. Запуск: `. .venv/bin/activate && python3 ozvuchit_hameleon.py`
(после `./ustanovit.sh`).

Методика (см. RAZMETKA-VOXCPM2.md за разбором находок):
  - один бит = один эмоциональный момент, ~5±2с, не целый абзац разом
  - голос (кто) отдельно от тона (что чувствует сейчас) в каждой скобке
  - один и тот же акустический дескриптор на все роли сцены
  - [stress] перед словом — логическое ударение (по правилам Запорожца)
  - референс роли = склейка [главный + предыдущий бит той же роли] —
    компромисс между дрейфом чистого чейнинга и потерей непрерывности
    при использовании только главного
  - крик без слов — голые теги ("[gasp] [Surprise-ah]"), с ретраем при
    аномальной длительности (риск голого тега без текста вокруг)
"""
import os
import sys
import tempfile
import numpy as np
import librosa
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
import obshchee  # noqa: E402

OUT = os.path.join(HERE, "out", "ozvuchka_hameleon")
os.makedirs(OUT, exist_ok=True)

AKUSTIKA = "close-miked, clear studio sound, no reverb"
GOLOS = {
    "rasskazchik": f"an engaged, lively middle-aged man, {AKUSTIKA}",
    "khryukin": f"a stout tradesman, solid resonant voice, slightly tipsy, {AKUSTIKA}",
    "ochumelov": f"a middle-aged man, deep powerful authoritative voice, speaking in a controlled measured way, not shouting, {AKUSTIKA}",
    "gorodovoy": f"a man, squeaky obsequious tone, {AKUSTIKA}",
    "tolpa": f"a man from the crowd, ordinary plain voice, {AKUSTIKA}",
}
# нейтральная фраза для холодного старта голоса каждой роли — не часть
# текста Чехова, просто чтобы извлечь тембр для reference_wav_path
NEYTRALNAYA_FRAZA = "Это просто пример голоса для настройки."
TARGET_DB = {"rasskazchik": -16.0, "khryukin": -13.0, "ochumelov": -14.0,
             "gorodovoy": -18.0, "tolpa": -14.0}
S = "[stress] "

SCENA = [
    ("rasskazchik", [
        ("amused, a little mocking of his vanity, vivid",
         f"Через базарную площадь идёт полицейский надзиратель {S}Очумелов "
         "в новой шинели и с узелком в руке.", 0.35),
        ("wry, comic, vivid",
         "За ним шагает рыжий городовой с решетом, доверху наполненным "
         "конфискованным крыжовником.", 0.60),
        ("hushed, eerie, quietly unsettling",
         "Кругом тишина… На площади ни души…", 0.60),
        ("dark, vivid, a little ominous",
         "Открытые двери лавок и кабаков глядят на свет божий уныло, как "
         "голодные пасти; около них нет даже нищих.", 0.70),
    ]),
    ("khryukin", [
        ("startled and furious mid-struggle, raw, not whiny",
         f"Так ты {S}кусаться, окаянная? Ребята, не {S}пущай её! {S}Нынче "
         "не велено кусаться!", 0.20),
        ("a sharp command through gritted teeth, last burst of strength",
         "Держи!", 0.30),
        ("a real gasp and cry of pain, raw, involuntary",
         "[gasp] [Surprise-ah]", 0.80),
    ]),

    ("rasskazchik", [
        ("startled, alert", "Слышен собачий [stress] визг.", 0.25),
        ("curious, a little comic",
         "Очумелов глядит в сторону и видит: из дровяного склада купца "
         f"Пичугина, прыгая на трёх ногах и оглядываясь, бежит {S}собака.", 0.40),
        ("breathless",
         f"За ней гонится {S}человек в ситцевой крахмальной рубахе и "
         "расстёгнутой жилетке.", 0.15),
        ("comic chaos, a pratfall",
         "Он бежит за ней и, подавшись туловищем вперёд, падает на землю "
         "и хватает собаку за задние лапы.", 0.40),
        ("sharp, alarmed echo",
         f"Слышен {S}вторично собачий визг и крик: «Не пущай!»", 0.35),
        ("amused, growing crowd curiosity",
         "Из лавок высовываются сонные физиономии, и скоро около "
         f"дровяного склада, словно из земли выросши, собирается {S}толпа.", 0.70),
    ]),

    ("gorodovoy", [("dutiful, a little nervous", f"Никак {S}беспорядок, ваше благородие!..", 0.60)]),

    ("rasskazchik", [
        ("brisk, purposeful",
         f"Очумелов делает полуоборот налево и шагает к {S}сборищу.", 0.35),
        ("vivid, watchful",
         "Около самых ворот склада, видит он, стоит вышеписанный человек "
         "в расстёгнутой жилетке", 0.15),
        ("a little theatrical",
         f"и, подняв вверх правую руку, показывает толпе окровавленный "
         f"{S}палец.", 0.40),
        ("wry, mocking",
         "На полупьяном лице его как бы написано: «Ужо я сорву с тебя, "
         f"шельма!» да и самый палец имеет вид знамения {S}победы.", 0.40),
        ("matter-of-fact recognition",
         f"В этом человеке Очумелов узнаёт золотых дел мастера {S}Хрюкина.", 0.40),
        ("vivid",
         "В центре толпы, растопырив передние ноги и дрожа всем телом, "
         "сидит на земле сам виновник скандала", 0.15),
        ("descriptive, a touch of sympathy",
         f"— белый борзой {S}щенок с острой мордой и жёлтым пятном на "
         "спине.", 0.35),
        ("tender, sad",
         f"В слезящихся глазах его выражение тоски и {S}ужаса.", 0.70),
    ]),

    ("ochumelov", [
        ("brisk official authority, speaking firmly, not shouting",
         f"По какому это {S}случаю тут? Почему тут?", 0.25),
        ("accusing, direct, controlled voice",
         f"Это ты {S}зачем палец?.. Кто {S}кричал?", 0.50),
    ]),

    ("khryukin", [
        ("wheedling, pleading innocence",
         f"Иду я, ваше благородие, {S}никого не трогаю…", 0.35),
        ("indignant, aggrieved",
         f"Насчёт дров с Митрий Митричем, — и вдруг эта {S}подлая ни с "
         "того, ни с сего за палец…", 0.40),
        ("wounded pride",
         f"Вы меня извините, я человек, который {S}работающий… Работа у "
         "меня мелкая.", 0.35),
        ("calculating, self-pitying",
         f"Пущай мне {S}заплатят, потому — я этим пальцем, может, "
         f"{S}неделю не пошевельну…", 0.40),
        ("righteous indignation",
         f"Этого, ваше благородие, и в {S}законе нет, чтоб от твари "
         "терпеть…", 0.40),
        ("mock-philosophical despair, a bit drunk and maudlin",
         f"Ежели каждый будет кусаться, то лучше и не жить на {S}свете…", 0.70),
    ]),

    ("ochumelov", [
        ("gruff, irritated, muttering low, not shouting",
         f"{{HH M}}!.. Хорошо… Хорошо… {S}Чья собака?", 0.35),
        ("cold controlled menace, speaking evenly, not yelling",
         f"Я этого так не {S}оставлю. Я {S}покажу вам, как собак "
         "распускать!", 0.35),
        ("pompous, lecturing tone, speaking, not shouting",
         f"Пора обратить внимание на подобных {S}господ, не желающих "
         "подчиняться постановлениям!", 0.35),
        ("quiet smug satisfaction, speaking, not shouting",
         f"Как {S}оштрафуют его, мерзавца, так он узнает у меня, что "
         "значит собака и прочий бродячий скот!", 0.40),
        ("strict, loud, forceful SPEECH — not a scream or yell, still clearly talking",
         "Я ему покажу [angry] Кузькину мать!..", 0.30),
    ]),

    ("ochumelov", [
        ("commanding, brisk, speaking firmly, not shouting",
         f"Елдырин, узнай, чья это собака, и составляй {S}протокол!", 0.35),
        ("harsh, clipped commands, controlled voice, not shouting",
         f"А собаку {S}истребить надо. Немедля! Она наверное {S}бешеная… "
         "Чья это собака, спрашиваю?", 0.70),
    ]),

    ("tolpa", [("matter-of-fact, a little smug", f"Это, кажись, генерала {S}Жигалова!", 0.60)]),

    ("ochumelov", [
        ("shocked, alarmed, voice drops quieter",
         f"Генерала {S}Жигалова? {{HH M}}!..", 0.30),
        ("flustered, deflecting, talking quickly, not shouting",
         f"Сними-ка, Елдырин, с меня {S}пальто… Ужас как {S}жарко! "
         "Должно полагать, перед дождём…", 0.40),
    ]),

    ("ochumelov", [
        ("mock-puzzled, doubting, speaking, not shouting",
         f"Одного только я не понимаю: как она могла тебя {S}укусить? "
         "Нешто она достанет до пальца?", 0.40),
        ("mocking, scornful, speaking, not shouting",
         f"Она маленькая, а ты ведь вон какой {S}здоровила!", 0.35),
        ("accusing, sly, speaking, not shouting",
         f"Ты, должно быть, расковырял палец {S}гвоздиком, а потом и "
         "пришла в твою голову идея, чтоб сорвать.", 0.40),
        ("contemptuous, speaking, not shouting",
         "Ты ведь… известный народ! [sarcastic] Знаю вас, [angry] "
         "чертей!", 0.0),
    ]),
]


def postroit_referens(glavnyy_path, predydushiy_wav, sr, tmp_dir):
    """Склейка главного референса + предыдущего бита той же роли — не
    чистый чейнинг (копит дрейф), не только главный (теряет локальную
    непрерывность)."""
    glav, sr_g = sf.read(glavnyy_path)
    glav = np.asarray(glav, dtype=np.float64)
    if sr_g != sr:
        glav = librosa.resample(glav, orig_sr=sr_g, target_sr=sr)
    combo = np.concatenate([glav[:int(sr * 12)], predydushiy_wav[:int(sr * 8)]])
    path = os.path.join(tmp_dir, "combo_ref.wav")
    sf.write(path, combo, sr)
    return path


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
    """RMS-таргетинг (крупное окно, сглаженный) ограничен поэлементным
    минимумом с ОТДЕЛЬНОЙ пик-лимитирующей кривой на мелком окне БЕЗ
    сглаживания — сглаженный пик-лимит пропускает транзиенты в клиппинг
    (так и было в первой версии этого лимитера)."""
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


print("=== озвучка «Хамелеона»: главные референсы холодным стартом ===")
from voxcpm import VoxCPM  # noqa: E402
m2 = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)
sr2 = int(m2.tts_model.sample_rate)
tmp_dir = tempfile.mkdtemp()

GLAVNYY_REF = {}
for rol in GOLOS:
    wav = m2.generate(text=f"({GOLOS[rol]})" + NEYTRALNAYA_FRAZA, cfg_value=2.0,
                       inference_timesteps=10, normalize=True)
    wav = np.asarray(wav, dtype=np.float64).reshape(-1)
    path = os.path.join(OUT, f"referens_{rol}.wav")
    obshchee.zapisat_wav(path, wav, sr2)
    GLAVNYY_REF[rol] = path
    print(f"  референс {rol}: {len(wav)/sr2:.2f}с")

print()
print("=== 44 эмоциональных бита ===")
syrye = []
bit_n = 0
poslednyaya_rol = None
poslednyaya_wav = {}
for rol, bity in SCENA:
    for tembr, tekst, pauza in bity:
        bit_n += 1
        prefiks = f"({GOLOS[rol]}; {tembr})"
        if rol == poslednyaya_rol and rol in poslednyaya_wav:
            ref = postroit_referens(GLAVNYY_REF[rol], poslednyaya_wav[rol], sr2, tmp_dir)
        else:
            ref = GLAVNYY_REF[rol]

        golaya_tegi = tekst.strip() in ("[gasp] [Surprise-ah]",)
        popytki = 5 if golaya_tegi else 1
        # {}-фонетика ("Гм!.." -> "{HH M}!..") требует normalize=False —
        # иначе нормализатор текста может испортить фигурные скобки
        normalize = "{" not in tekst
        wav = None
        for p in range(popytki):
            w = m2.generate(text=prefiks + tekst, cfg_value=2.0, inference_timesteps=10,
                             normalize=normalize, reference_wav_path=ref)
            w = np.asarray(w, dtype=np.float64).reshape(-1)
            if not golaya_tegi or len(w) / sr2 < 3.0:
                wav = w
                break
            wav = w
        if golaya_tegi:
            wav = librosa.effects.time_stretch(wav.astype(np.float32), rate=0.7).astype(np.float64)

        path = os.path.join(OUT, f"bit_{bit_n:03d}_{rol}.wav")
        obshchee.zapisat_wav(path, wav, sr2)
        eff = effektivnaya_gromkost_db(wav, sr2)
        print(f"  бит {bit_n:3d} [{rol:12s}] {tekst[:35]:35s} dur={len(wav)/sr2:5.2f}s eff={eff:6.1f}dB")

        poslednyaya_rol = rol
        poslednyaya_wav[rol] = wav
        syrye.append((rol, wav, pauza))

print()
print("--- AGC-выравнивание + склейка ---")
sklejka = []
for rol, wav, pauza in syrye:
    wav_vyr = avtomaticheskoe_vyravnivanie(wav, sr2, TARGET_DB[rol])
    sklejka.append(wav_vyr)
    if pauza > 0:
        sklejka.append(np.zeros(int(pauza * sr2)))

final = np.concatenate(sklejka)
path_final = os.path.join(OUT, "hameleon-fragment.wav")
obshchee.zapisat_wav(path_final, final, sr2)
print(f"\nИТОГО: dur={len(final)/sr2:.2f}s")
print(f"готово -> {path_final}")
print("Скопируйте в out/poslushat_vladelcu/, если результат устраивает "
      "(см. opis.json рядом).")
