#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 9 (Семинар 14, Фаза 0, issue #383): измерители, отвечающие ровно на две
претензии владельца — «монотонный голос без акцентов, эмоций, интонаций» и
«голос немного роботит, особенно на гласных заметно».

ОДИН И ТОТ ЖЕ файл используется и на стенде, и в переносимом наборе
`gpu-nabor/` — чтобы числа владельца легли в ОДНУ таблицу с нашими, а не в
соседнюю. Поэтому здесь нет ни одной зависимости от нашего стенда: ffmpeg
необязателен (без него пропускается только громкость), всё остальное считают
parselmouth (Praat) + numpy + librosa.

МЕТОДЫ — названы здесь, а не подразумеваются:

1. МОНОТОННОСТЬ.
   * Основной тон — Praat `To Pitch (ac)` (автокорреляция), диапазон поиска
     60–400 Гц (голосовой диапазон человека с запасом; у Silero измеренный
     максимум 241,3 Гц — БАЗА-РАЗМЕТКИ §6).
   * Разброс считается ДВАЖДЫ: в герцах и в ПОЛУТОНАХ (12*log2(f/медиана)).
     Полутона — главное число: голоса сравниваются с разной средней высотой
     (eugene 92 Гц против kseniya 223 Гц), и одинаковый разброс в герцах
     означает у них РАЗНУЮ слышимую живость. Сравнение в герцах оставлено
     только для стыковки с Замером 6, где считалось так.
   * Дополнительно librosa.pyin с тем же робастным отсечением (60–400 Гц),
     что `zamery-6/metrics.f0_stats` — чтобы число точки отсчёта Silero
     сходилось с уже опубликованным в Замере 6 (15,2 Гц).
   * Межквартильный размах (IQR) — устойчив к одиночным выбросам измерителя
     на границах тишины (предел метода, пойманный Замером 6 §3).
   * Диапазон — P5..P95 контура в полутонах (не min..max: крайние точки
     контура у любого измерителя шумные).
   * «Интонационные подъёмы» — определение ЯВНОЕ, иначе число не повторить:
     контур в полутонах сглажен медианным фильтром по 5 кадрам; считаются
     пары «локальный минимум -> следующий локальный максимум», где подъём
     >= 2,0 полутона. Это не общепринятая метрика, а наше определение;
     сравнивать им можно только движки между собой в этой таблице.

2. ИК-3 (подъём тона в хвосте вопроса).
   * «Хвост» — последние 25% вокализованных кадров; «база фразы» — медиана
     F0 по первым 75%. Подъём = 12*log2(максимум хвоста / база), в полутонах.
   * Порог «подъём есть» — 2,0 полутона. Фраза для этой проверки выбрана
     ОБЩИМ вопросом без вопросительного слова (`02_vopros`): у вопроса с
     вопросительным словом интонация ИК-2 с падением, и подъёма там не
     должно быть ни у кого — такая проверка ничего не различала бы.

3. «РОБОТИТ НА ГЛАСНЫХ».
   * Джиттер (микроколебания периода) и шиммер (микроколебания амплитуды) —
     штатные измерители Praat через `To PointProcess (periodic, cc)` с
     стандартными порогами (период 0,0001–0,02 с, max period factor 1,3,
     для шиммера max amplitude factor 1,6): local, rap, ppq5 / local, apq3,
     apq5. У живого голоса они НЕ нулевые (норма речи — jitter local
     порядка 0,5–1%); вырожденные (околонулевые) значения — признак
     синтеза.
   * HNR — `To Harmonicity (cc)`, отношение гармоник к шуму в дБ.
   * CPPS — `To PowerCepstrogram` -> `Get CPPS`, выраженность кепстрального
     пика. Чем выше, тем «чище»/периодичнее сигнал; у синтеза часто выше,
     чем у живой речи, — это и слышится «ровно и неживо».
   * Устойчивость формант — медиана |ΔF1| и |ΔF2| между соседними кадрами
     (шаг 10 мс) внутри вокализованных кадров, `To Formant (burg)`, потолок
     5500 Гц. Меряет микродрожание речевого тракта. ПРЕДЕЛ МЕТОДА: число
     зависит ещё и от темпа речи и от того, какие гласные во фразе, — внутри
     одного и того же текста это сравнимо между движками, между разными
     текстами — нет.
   * ПРЕДЕЛ МЕТОДА, названный прямо: отдельной сегментации гласных НЕ
     делается — на стенде нет форс-алайнера для русского. «Гласные»
     приближены вокализованными (периодическими) участками, которые Praat
     выделяет сам. Для джиттера/шиммера это ровно штатный способ их
     измерения, для формант — приближение.

4. ПРИДЫХАНИЕ (метод Замера 6, не обратной расшифровкой).
   * Кадры (окно 25 мс, шаг 10 мс), у которых RMS ниже медианы речи на
     20 дБ и больше, но выше шумового пола на 6 дБ, И спектральный центроид
     выше медианного по речи в 1,5 раза. Подряд идущие такие кадры длиной
     >= 60 мс считаются одним «придыхательным окном». Это шумный тихий
     широкополосный звук — физический след дыхания.
"""
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np

# --- чтение звука (без torchaudio: [#383-3] — torchcodec требует системных
# библиотек FFmpeg, которых нет без root) ---------------------------------


def read_wav_mono(path):
    """PCM16/PCM8/float WAV -> (float32 [-1,1], sr). Только WAV: всё остальное
    сначала конвертируется ffmpeg'ом (см. to_wav_mono)."""
    with wave.open(path, "rb") as wf:
        sr = wf.getframerate()
        n = wf.getnframes()
        sw = wf.getsampwidth()
        nch = wf.getnchannels()
        raw = wf.readframes(n)
    if sw == 2:
        data = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    elif sw == 4:
        data = np.frombuffer(raw, dtype="<i4").astype(np.float64) / 2147483648.0
    elif sw == 1:
        data = (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0
    else:
        raise ValueError(f"неподдерживаемая разрядность WAV: {sw*8} бит")
    if nch > 1:
        data = data.reshape(-1, nch).mean(axis=1)
    return data, sr


def find_ffmpeg():
    """ffmpeg необязателен. Сначала статический бинарник стенда, потом PATH,
    потом None — и тогда громкость просто не считается, с явной пометкой."""
    here = os.path.dirname(os.path.abspath(__file__))
    local = os.path.normpath(os.path.join(
        here, "..", "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffmpeg"))
    if os.path.exists(local):
        return local
    from shutil import which
    return which("ffmpeg")


def to_wav_mono(src, dst, sr=48000):
    ff = find_ffmpeg()
    if not ff:
        raise RuntimeError("нужен ffmpeg, чтобы привести вход к WAV, а его нет в PATH")
    p = subprocess.run([ff, "-y", "-i", src, "-ac", "1", "-ar", str(sr), dst],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg не смог {src}: {p.stderr[-600:]}")
    return dst


# --- 1. монотонность -----------------------------------------------------

F0_MIN, F0_MAX = 60.0, 400.0
PODYOM_PORUG_POLUTONOV = 2.0


def _polutona(f0, baza):
    return 12.0 * np.log2(np.asarray(f0, dtype=float) / float(baza))


def _mediannyj_filtr(x, k=5):
    if len(x) < k:
        return np.asarray(x, dtype=float)
    pad = k // 2
    xp = np.pad(np.asarray(x, dtype=float), pad, mode="edge")
    return np.array([np.median(xp[i:i + k]) for i in range(len(x))])


def schitat_podyomy(kontur_polutonov):
    """Пары «локальный минимум -> следующий локальный максимум» с подъёмом
    >= PODYOM_PORUG_POLUTONOV. Определение наше, названо в шапке файла."""
    x = _mediannyj_filtr(kontur_polutonov, 5)
    if len(x) < 5:
        return 0, []
    podyomy = []
    i = 0
    n = len(x)
    while i < n - 1:
        # спуск к локальному минимуму
        while i < n - 1 and x[i + 1] <= x[i]:
            i += 1
        lo = x[i]
        j = i
        # подъём к локальному максимуму
        while j < n - 1 and x[j + 1] >= x[j]:
            j += 1
        hi = x[j]
        if hi - lo >= PODYOM_PORUG_POLUTONOV:
            podyomy.append(round(float(hi - lo), 2))
        if j == i:
            i += 1
        else:
            i = j
    return len(podyomy), podyomy


def f0_praat(wav_path):
    import parselmouth
    snd = parselmouth.Sound(wav_path)
    pitch = snd.to_pitch(time_step=0.01, pitch_floor=F0_MIN, pitch_ceiling=F0_MAX)
    f0 = pitch.selected_array["frequency"]
    voiced = f0[f0 > 0]
    if len(voiced) < 5:
        return None
    med = float(np.median(voiced))
    pt = _polutona(voiced, med)
    q1, q3 = np.percentile(voiced, [25, 75])
    p5, p95 = np.percentile(voiced, [5, 95])
    n_pod, spisok = schitat_podyomy(pt)
    return {
        "f0_медиана_гц": round(med, 1),
        "f0_std_гц": round(float(np.std(voiced)), 1),
        "f0_std_полутонов": round(float(np.std(pt)), 2),
        "f0_iqr_гц": round(float(q3 - q1), 1),
        "f0_iqr_полутонов": round(float(12 * math.log2(q3 / q1)), 2),
        "f0_p5_гц": round(float(p5), 1),
        "f0_p95_гц": round(float(p95), 1),
        "f0_диапазон_p5_p95_полутонов": round(float(12 * math.log2(p95 / p5)), 2),
        "подъёмов_интонационных": n_pod,
        "подъёмы_полутонов": spisok,
        "вокализованных_кадров": int(len(voiced)),
        "всего_кадров": int(len(f0)),
        "доля_вокализованного": round(float(len(voiced) / max(1, len(f0))), 3),
    }


def f0_librosa_robust(wav_path):
    """Второе независимое измерение тем же приёмом, что `zamery-6/metrics.f0_stats`
    — нужно, чтобы точка отсчёта Silero сошлась с числом Замера 6 (15,2 Гц)."""
    import librosa
    y, sr = read_wav_mono(wav_path)
    if len(y) < sr * 0.2:
        return {"std_f0_hz_robust": None, "median_f0_hz": None}
    f0, voiced_flag, _ = librosa.pyin(y.astype(np.float32),
                                      fmin=librosa.note_to_hz("C2"),
                                      fmax=librosa.note_to_hz("C6"), sr=sr)
    fv = f0[voiced_flag]
    fv = fv[~np.isnan(fv)]
    pl = fv[(fv >= F0_MIN) & (fv <= F0_MAX)]
    return {
        "median_f0_hz": round(float(np.median(fv)), 1) if len(fv) else None,
        "std_f0_hz": round(float(np.std(fv)), 1) if len(fv) else None,
        "std_f0_hz_robust": round(float(np.std(pl)), 1) if len(pl) else None,
        "выброс_кадров_вне_диапазона": int(len(fv) - len(pl)),
    }


# --- 2. ИК-3 -------------------------------------------------------------

IK3_PORUG_POLUTONOV = 2.0
IK3_DOLYA_HVOSTA = 0.25


def ik3_podyom_v_hvoste(wav_path):
    import parselmouth
    snd = parselmouth.Sound(wav_path)
    pitch = snd.to_pitch(time_step=0.01, pitch_floor=F0_MIN, pitch_ceiling=F0_MAX)
    f0 = pitch.selected_array["frequency"]
    idx = np.where(f0 > 0)[0]
    if len(idx) < 10:
        return {"измеримо": False, "причина": "мало вокализованных кадров"}
    voiced = f0[idx]
    k = max(2, int(round(len(voiced) * IK3_DOLYA_HVOSTA)))
    baza = float(np.median(voiced[:len(voiced) - k])) if len(voiced) - k >= 3 \
        else float(np.median(voiced))
    hvost = voiced[-k:]
    pik = float(np.max(hvost))
    podyom = 12.0 * math.log2(pik / baza)
    return {
        "измеримо": True,
        "база_фразы_гц": round(baza, 1),
        "пик_хвоста_гц": round(pik, 1),
        "медиана_хвоста_гц": round(float(np.median(hvost)), 1),
        "подъём_полутонов": round(podyom, 2),
        "подъём_есть": bool(podyom >= IK3_PORUG_POLUTONOV),
        "порог_полутонов": IK3_PORUG_POLUTONOV,
        "кадров_в_хвосте": int(k),
    }


# --- 3. гласные: джиттер, шиммер, HNR, CPPS, форманты ---------------------

def glasnye(wav_path):
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(wav_path)
    res = {}
    try:
        pp = call(snd, "To PointProcess (periodic, cc)", F0_MIN, F0_MAX)
        n_pt = call(pp, "Get number of points")
        res["периодических_точек"] = int(n_pt)
        if n_pt < 10:
            res["предупреждение"] = "меньше 10 периодических точек — джиттер/шиммер не считаны"
        else:
            res["jitter_local_pct"] = round(call(pp, "Get jitter (local)", 0, 0, 1e-4, 0.02, 1.3) * 100, 4)
            res["jitter_rap_pct"] = round(call(pp, "Get jitter (rap)", 0, 0, 1e-4, 0.02, 1.3) * 100, 4)
            res["jitter_ppq5_pct"] = round(call(pp, "Get jitter (ppq5)", 0, 0, 1e-4, 0.02, 1.3) * 100, 4)
            res["shimmer_local_pct"] = round(call([snd, pp], "Get shimmer (local)", 0, 0, 1e-4, 0.02, 1.3, 1.6) * 100, 4)
            res["shimmer_apq3_pct"] = round(call([snd, pp], "Get shimmer (apq3)", 0, 0, 1e-4, 0.02, 1.3, 1.6) * 100, 4)
            res["shimmer_apq5_pct"] = round(call([snd, pp], "Get shimmer (apq5)", 0, 0, 1e-4, 0.02, 1.3, 1.6) * 100, 4)
    except Exception as e:  # noqa: BLE001
        res["jitter_shimmer_ошибка"] = f"{type(e).__name__}: {e}"
    try:
        h = call(snd, "To Harmonicity (cc)", 0.01, F0_MIN, 0.1, 1.0)
        res["hnr_db"] = round(call(h, "Get mean", 0, 0), 2)
    except Exception as e:  # noqa: BLE001
        res["hnr_ошибка"] = f"{type(e).__name__}: {e}"
    try:
        pc = call(snd, "To PowerCepstrogram", 60, 0.002, 5000, 50)
        res["cpps_db"] = round(call(pc, "Get CPPS", "no", 0.01, 0.001, 60, 330, 0.05,
                                    "Parabolic", 0.001, 0.05,
                                    "Straight", "Robust"), 2)
    except Exception as e:  # noqa: BLE001
        res["cpps_ошибка"] = f"{type(e).__name__}: {e}"
    try:
        pitch = snd.to_pitch(time_step=0.01, pitch_floor=F0_MIN, pitch_ceiling=F0_MAX)
        f0 = pitch.selected_array["frequency"]
        fm = call(snd, "To Formant (burg)", 0.01, 5, 5500, 0.025, 50)
        n = call(fm, "Get number of frames")
        f1s, f2s = [], []
        for i in range(1, int(n) + 1):
            t = call(fm, "Get time from frame number", i)
            # вокализован ли этот момент — по контуру основного тона
            fr = int(round(t / 0.01))
            if fr < 0 or fr >= len(f0) or f0[fr] <= 0:
                f1s.append(np.nan); f2s.append(np.nan); continue
            f1s.append(call(fm, "Get value at time", 1, t, "hertz", "Linear"))
            f2s.append(call(fm, "Get value at time", 2, t, "hertz", "Linear"))
        f1s = np.array(f1s, dtype=float); f2s = np.array(f2s, dtype=float)
        def dmed(a):
            m = ~np.isnan(a)
            seg = np.diff(a)
            ok = m[:-1] & m[1:]
            d = np.abs(seg[ok])
            d = d[~np.isnan(d)]
            return round(float(np.median(d)), 1) if len(d) else None
        res["формант_F1_медиана_гц"] = round(float(np.nanmedian(f1s)), 1) if np.any(~np.isnan(f1s)) else None
        res["формант_F2_медиана_гц"] = round(float(np.nanmedian(f2s)), 1) if np.any(~np.isnan(f2s)) else None
        res["формант_dF1_медиана_гц_на_10мс"] = dmed(f1s)
        res["формант_dF2_медиана_гц_на_10мс"] = dmed(f2s)
        res["формантных_кадров_вокализованных"] = int(np.sum(~np.isnan(f1s)))
    except Exception as e:  # noqa: BLE001
        res["форманты_ошибка"] = f"{type(e).__name__}: {e}"
    return res


# --- 4. придыхание (метод Замера 6) --------------------------------------

PRID_PADENIE_DB = 20.0
PRID_NAD_POLOM_DB = 6.0
PRID_CENTROID_KRAT = 1.5
PRID_MIN_OKNO_S = 0.060


def pridykhanie(wav_path):
    import librosa
    y, sr = read_wav_mono(wav_path)
    y = y.astype(np.float32)
    n_fft = int(round(0.025 * sr))
    hop = int(round(0.010 * sr))
    if len(y) < n_fft * 2:
        return {"измеримо": False, "причина": "файл короче двух окон анализа"}
    S = np.abs(librosa.stft(y, n_fft=n_fft, hop_length=hop))
    rms = librosa.feature.rms(S=S, frame_length=n_fft, hop_length=hop)[0]
    cen = librosa.feature.spectral_centroid(S=S, sr=sr, n_fft=n_fft, hop_length=hop)[0]
    db = 20 * np.log10(np.maximum(rms, 1e-10))
    pol = float(np.percentile(db, 5))                 # шумовой пол
    rech = db >= (np.percentile(db, 90) - 10.0)       # «речь» — верхние 10 дБ
    if rech.sum() < 5:
        return {"измеримо": False, "причина": "речь не выделилась по энергии"}
    med_rech_db = float(np.median(db[rech]))
    med_rech_cen = float(np.median(cen[rech]))
    tihie = (db <= med_rech_db - PRID_PADENIE_DB) & (db >= pol + PRID_NAD_POLOM_DB)
    shumnye = cen >= med_rech_cen * PRID_CENTROID_KRAT
    kandidat = tihie & shumnye
    # группировка подряд идущих кадров в окна
    okna = []
    i = 0
    min_frames = max(1, int(round(PRID_MIN_OKNO_S / 0.010)))
    while i < len(kandidat):
        if kandidat[i]:
            j = i
            while j < len(kandidat) and kandidat[j]:
                j += 1
            if j - i >= min_frames:
                okna.append({"начало_с": round(i * 0.010, 3),
                             "длительность_с": round((j - i) * 0.010, 3)})
            i = j
        else:
            i += 1
    return {
        "измеримо": True,
        "окон_придыхания": len(okna),
        "суммарно_с": round(sum(o["длительность_с"] for o in okna), 3),
        "окна": okna,
        "медиана_речи_дБ": round(med_rech_db, 1),
        "шумовой_пол_дБ": round(pol, 1),
        "медианный_центроид_речи_гц": round(med_rech_cen, 1),
        "пороги": {"падение_дБ": PRID_PADENIE_DB, "над_полом_дБ": PRID_NAD_POLOM_DB,
                   "центроид_крат": PRID_CENTROID_KRAT, "мин_окно_с": PRID_MIN_OKNO_S},
    }


# --- громкость (необязательно: нужен ffmpeg) ------------------------------

def gromkost(wav_path):
    ff = find_ffmpeg()
    if not ff:
        return {"измерено": False, "причина": "ffmpeg не найден — громкость пропущена"}
    p = subprocess.run([ff, "-y", "-i", wav_path, "-af", "ebur128=peak=true",
                        "-f", "null", "-"], stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, text=True)
    err = p.stderr
    tail = err[err.rfind("Summary:"):] if "Summary:" in err else err
    out = {"измерено": True, "LRA_LU": None, "integrated_LUFS": None}
    for line in tail.splitlines():
        s = line.strip()
        if s.startswith("LRA:"):
            try: out["LRA_LU"] = float(s.split(":", 1)[1].split()[0])
            except Exception: pass
        if s.startswith("I:"):
            try: out["integrated_LUFS"] = float(s.split(":", 1)[1].split()[0])
            except Exception: pass
    out["оговорка"] = ("LRA на фразах 2–6 с нестабилен: ebur128 спроектирован для минут "
                       "(предел метода назван в zamery-6/README §5) — число приведено для "
                       "порядка величины")
    return out


# --- общий вызов ----------------------------------------------------------

def izmerit(wav_path, est_vopros=False):
    """Полный набор чисел по одному файлу. `est_vopros=True` добавляет ИК-3."""
    y, sr = read_wav_mono(wav_path)
    rec = {
        "файл": os.path.basename(wav_path),
        "частота_гц": sr,
        "длительность_с": round(len(y) / sr, 3),
        "пик_абс": round(float(np.max(np.abs(y))), 4) if len(y) else None,
        "монотонность_praat": f0_praat(wav_path),
        "монотонность_librosa_для_стыковки_с_zamer6": f0_librosa_robust(wav_path),
        "гласные": glasnye(wav_path),
        "придыхание": pridykhanie(wav_path),
        "громкость": gromkost(wav_path),
    }
    if est_vopros:
        rec["ик3"] = ik3_podyom_v_hvoste(wav_path)
    return rec


def sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def save_json(path, obj):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    print(f"-> {path}", file=sys.stderr)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(json.dumps(izmerit(p, est_vopros=("vopros" in p)),
                         ensure_ascii=False, indent=1))
