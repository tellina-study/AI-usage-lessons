# -*- coding: utf-8 -*-
"""Накладывает джингл/эффекты/фон на уже озвученный "Хамелеон"
(out/ozvuchka_hameleon/bit_*.wav от ozvuchit_hameleon.py), переиспользуя
библиотеку ../effekty/prepared/ и ../oformlenie/prepared/, собранную
параллельной сессией для ТОГО ЖЕ текста (Замер 8, issue #383) —
якоря/уровни/решения взяты из ../effekty/audiokniga_s_effektami.json и
../effekty/README.md §1/§5, адаптированы под речевую шину VoxCPM2 (другая
громкость, чем у их Piper/Silero-рендера).

Правила уровня (их же, см. README §5):
  событие переднего плана (визг/крик/кашель) — на 6 дБ тише речи сцены
  фоновая деталь (шаги)                      — на 15 дБ тише речи сцены
  подкладка (гул толпы)                      — на 20 дБ тише речи сцены

type sfx         — своим куском времени (двигает часы сцены)
type sfx_overlay — поверх существующей речи/паузы, часов не двигает
"""
import os
import sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
import obshchee  # noqa: E402

SRC = os.path.join(HERE, "out", "ozvuchka_hameleon")
EFFEKTY = os.path.join(HERE, "..", "..", "effekty", "prepared")
OFORMLENIE = os.path.join(HERE, "..", "..", "oformlenie", "prepared")
TARGET_DB = {"rasskazchik": -16.0, "khryukin": -13.0, "ochumelov": -14.0,
             "gorodovoy": -18.0, "tolpa": -14.0}
RECH_SCENY_DB = -15.0  # ориентир громкости речевой шины (среднее по ролям)

PORYADOK = [
    (1, "rasskazchik", 0.35), (2, "rasskazchik", 0.60), (3, "rasskazchik", 0.60),
    (4, "rasskazchik", 0.70), (5, "khryukin", 0.20), (6, "khryukin", 0.30),
    (7, "khryukin", 0.80), (8, "rasskazchik", 0.25), (9, "rasskazchik", 0.40),
    (10, "rasskazchik", 0.15), (11, "rasskazchik", 0.40), (12, "rasskazchik", 0.35),
    (13, "rasskazchik", 0.70), (14, "gorodovoy", 0.60), (15, "rasskazchik", 0.35),
    (16, "rasskazchik", 0.15), (17, "rasskazchik", 0.40), (18, "rasskazchik", 0.40),
    (19, "rasskazchik", 0.40), (20, "rasskazchik", 0.15), (21, "rasskazchik", 0.35),
    (22, "rasskazchik", 0.70), (23, "ochumelov", 0.25), (24, "ochumelov", 0.50),
    (25, "khryukin", 0.35), (26, "khryukin", 0.40), (27, "khryukin", 0.35),
    (28, "khryukin", 0.40), (29, "khryukin", 0.40), (30, "khryukin", 0.70),
    (31, "ochumelov", 0.35), (32, "ochumelov", 0.35), (33, "ochumelov", 0.35),
    (34, "ochumelov", 0.40), (35, "ochumelov", 0.30), (36, "ochumelov", 0.35),
    (37, "ochumelov", 0.70), (38, "tolpa", 0.60), (39, "ochumelov", 0.30),
    (40, "ochumelov", 0.40), (41, "ochumelov", 0.40), (42, "ochumelov", 0.35),
    (43, "ochumelov", 0.40), (44, "ochumelov", 0.0),
]
SR = 48000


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


def zagruzit_mono(path, sr=SR):
    data, file_sr = sf.read(path)
    if data.ndim > 1:
        data = data.mean(axis=1)
    data = data.astype(np.float64)
    if file_sr != sr:
        import librosa
        data = librosa.resample(data, orig_sr=file_sr, target_sr=sr)
    return data


def s_gainom(wav, target_db):
    rms = np.sqrt(np.mean(wav ** 2)) + 1e-12
    gain_db = target_db - 20 * np.log10(rms)
    return wav * (10 ** (gain_db / 20))


def s_fade(wav, fade_in_s=0.05, fade_out_s=0.05, sr=SR):
    wav = wav.copy()
    fi, fo = int(fade_in_s * sr), int(fade_out_s * sr)
    if fi > 0 and fi < len(wav):
        wav[:fi] *= np.linspace(0, 1, fi)
    if fo > 0 and fo < len(wav):
        wav[-fo:] *= np.linspace(1, 0, fo)
    return wav


def zaciklit_do(wav, dlina, sr=SR, fade_out_s=1.5):
    if len(wav) >= dlina:
        out = wav[:dlina].copy()
    else:
        n_povtorov = int(np.ceil(dlina / len(wav)))
        out = np.tile(wav, n_povtorov)[:dlina]
    return s_fade(out, fade_in_s=0.3, fade_out_s=fade_out_s, sr=sr)


def smikshirovat(buf, start, clip):
    end = start + len(clip)
    if end > len(buf):
        clip = clip[:len(buf) - start]
        end = len(buf)
    if start < 0:
        clip = clip[-start:]
        start = 0
        end = start + len(clip)
    buf[start:end] += clip
    return end - start  # сколько реально легло


print("=== читаю и выравниваю 44 бита речи ===")
bity = []
for num, rol, pauza in PORYADOK:
    wav, sr = sf.read(os.path.join(SRC, f"bit_{num:03d}_{rol}.wav"))
    wav = np.asarray(wav, dtype=np.float64)
    wav = avtomaticheskoe_vyravnivanie(wav, sr, TARGET_DB[rol])
    bity.append({"num": num, "rol": rol, "wav": wav, "pauza": pauza})

# --- куски речи с ДОПОЛНИТЕЛЬНЫМ временем под sfx (не overlay) —
# вставляем между нужными битами увеличенную паузу вместо обычной ---
VSTAVKI_SFX = {  # posle_bita_N -> [(file, celevoy_klass), ...] последовательно
    7: [("vizg-sobaki.opus", "sobytie")],
    # vizg-rezkiy звучал как скулёж, не визг (отзыв владельца) — заменён на
    # уже проверенный vizg-sobaki (повтор того же файла, что на 1-м визге)
    11: [("vizg-sobaki.opus", "sobytie"), ("kriki-tolpy.opus", "sobytie")],
}
OVERLAP_PREV = {25: ("kashel-1.opus", 0.25, "sobytie")}  # бит -> (файл, сек_нахлёста, класс)

OVERLAY_START = {  # posle_bita_N (т.е. перед N+1) -> (файл, до_bita_vklyuchitelno, класс)
    1: ("shagi.opus", 2, "detal"),       # шаги под 1-й фразой, затухают к биту 2
    13: ("gul-tolpy.opus", 14, "podkladka"),
    15: ("shagi.opus", 15, "detal"),
    16: ("gul-tolpy.opus", 22, "podkladka"),
    26: ("gul-tolpy.opus", 30, "podkladka"),
    37: ("gul-tolpy.opus", 44, "podkladka"),
}
KASHEL_V_BITE = {31: ("kashel-2.opus", 0.3)}  # бит -> (файл, смещение_от_начала_сек) — overlay

GAIN_TARGET = {
    "sobytie": RECH_SCENY_DB - 6.0,
    "detal": RECH_SCENY_DB - 22.0,  # было -15: шаги звучали слишком громко (отзыв владельца)
    "podkladka": RECH_SCENY_DB - 20.0,
}

print("=== строю таймлайн: речь + вставленные sfx-паузы ===")
timeline = []  # список (тип, данные, [bit_num если это речевой бит])
for i, b in enumerate(bity):
    num = b["num"]
    timeline.append(("rech", b["wav"], num))
    # обычная пауза, если не переопределена вставкой
    ostatok_pauzy = b["pauza"]
    if num in OVERLAP_PREV:
        fname, nahlyost, klass = OVERLAP_PREV[num]
        sfx = zagruzit_mono(os.path.join(EFFEKTY, fname))
        sfx = s_gainom(s_fade(sfx), GAIN_TARGET[klass])
        timeline.append(("nahlyost_na_hvost", sfx, nahlyost))
        timeline.append(("tishina", max(0.0, ostatok_pauzy)))
    elif num in VSTAVKI_SFX:
        timeline.append(("tishina", 0.05))
        for fname, klass in VSTAVKI_SFX[num]:
            sfx = zagruzit_mono(os.path.join(EFFEKTY, fname))
            sfx = s_gainom(s_fade(sfx), GAIN_TARGET[klass])
            timeline.append(("rech", sfx, None))
            timeline.append(("tishina", 0.15))
        timeline.append(("tishina", ostatok_pauzy))
    else:
        timeline.append(("tishina", ostatok_pauzy))

print("=== собираю финальный буфер (речь+вставные sfx) + границы битов ===")
segmenty = []
granicy_nachalo = {}  # bit_num -> позиция начала в итоговом буфере (сэмплы)
pos = 0
for item in timeline:
    if item[0] == "rech":
        wav, bit_num = item[1], item[2]
        if bit_num is not None:
            granicy_nachalo[bit_num] = pos
        segmenty.append(wav)
        pos += len(wav)
    elif item[0] == "tishina":
        n = int(item[1] * SR)
        segmenty.append(np.zeros(n))
        pos += n
    elif item[0] == "nahlyost_na_hvost":
        sfx, nahlyost = item[1], item[2]
        n_nahl = int(nahlyost * SR)
        if len(segmenty) and len(segmenty[-1]) >= n_nahl:
            segmenty[-1] = segmenty[-1].copy()
            segmenty[-1][-n_nahl:] += sfx[:n_nahl]
            ostatok = sfx[n_nahl:]
            if len(ostatok):
                segmenty.append(ostatok)
                pos += len(ostatok)
        else:
            segmenty.append(sfx)
            pos += len(sfx)

rech_i_sfx_vstavki = np.concatenate(segmenty)
dlina = len(rech_i_sfx_vstavki)
print(f"  длина после вставок: {dlina/SR:.2f}s")

print("=== накладываю фон/детали (sfx_overlay) ===")
fon = np.zeros(dlina)
for posle_bita, (fname, do_bita, klass) in OVERLAY_START.items():
    start = granicy_nachalo.get(posle_bita + 1 if posle_bita not in (1, 15) else posle_bita)
    if start is None:
        continue
    konec = granicy_nachalo.get(do_bita + 1, dlina)
    sfx_raw = zagruzit_mono(os.path.join(EFFEKTY, fname))
    sfx_gotovyy = s_gainom(zaciklit_do(sfx_raw, max(1, konec - start)), GAIN_TARGET[klass])
    smikshirovat(fon, start, sfx_gotovyy)
    print(f"  overlay {fname:16s} с бита {posle_bita:2d} по {do_bita:2d}  "
          f"({(konec-start)/SR:5.1f}s, класс={klass})")

for bit_num, (fname, smeshchenie) in KASHEL_V_BITE.items():
    start = granicy_nachalo.get(bit_num)
    if start is None:
        continue
    sfx = zagruzit_mono(os.path.join(EFFEKTY, fname))
    sfx = s_gainom(s_fade(sfx), GAIN_TARGET["sobytie"])
    smikshirovat(fon, start + int(smeshchenie * SR), sfx)
    print(f"  overlay {fname:16s} внутри бита {bit_num} (+{smeshchenie}s)")

# шаги под битом 1: особый случай, overlay от самого начала
shagi1 = zagruzit_mono(os.path.join(EFFEKTY, "shagi.opus"))
konec1 = granicy_nachalo.get(2, dlina)
shagi1 = s_gainom(zaciklit_do(shagi1, max(1, konec1)), GAIN_TARGET["detal"])
smikshirovat(fon, 0, shagi1)

smesь = rech_i_sfx_vstavki + fon
peak = np.max(np.abs(smesь)) + 1e-12
if peak > 10 ** (-1.0 / 20):
    smesь = smesь * (10 ** (-1.0 / 20) / peak)

print("=== добавляю джинглы ===")
znak = zagruzit_mono(os.path.join(OFORMLENIE, "audiokniga-znak-glavy.opus"))
kontsovka = zagruzit_mono(os.path.join(OFORMLENIE, "audiokniga-kontsovka.opus"))
pauza_posle_znaka = np.zeros(int(0.8 * SR))
pauza_pered_kontsovkoy = np.zeros(int(1.0 * SR))

final = np.concatenate([znak, pauza_posle_znaka, smesь, pauza_pered_kontsovkoy, kontsovka])
peak = np.max(np.abs(final)) + 1e-12
if peak > 10 ** (-1.0 / 20):
    final = final * (10 ** (-1.0 / 20) / peak)

OUT_PATH = os.path.join(HERE, "out", "ozvuchka_hameleon", "hameleon-so-zvukami.wav")
obshchee.zapisat_wav(OUT_PATH, final, SR)
print(f"\nИТОГО: dur={len(final)/SR:.2f}s")
print(f"готово -> {OUT_PATH}")
