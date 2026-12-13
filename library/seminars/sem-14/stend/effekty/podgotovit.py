"""
Замер 8 (issue #383): подготовка эффектов raw/ -> prepared/.

Обработка — тем же ffmpeg стенда и тем же порядком, что библиотека оформления
(oformlenie/README.md §6): обрезка нужного куска -> fade -> нормализация ->
48 кГц стерео -> Opus ~96 кбит/с. Отличия от оформления названы:
  * одноразовые эффекты (кашель, визг, лай, шаги, крик) нормализуются ПО ПИКУ
    к −3,0 dBTP — как одноразовые джинглы оформления; их рабочий уровень
    выставляется полем `gain_db` партитуры, а не здесь;
  * петли (гул толпы, базар) нормализуются по интегральной громкости к −23 LUFS —
    как подкладки оформления, и у них проверяется стык петли числом (та же мера:
    скачок на стыке против 99-го перцентиля типичного шага сигнала).

Окно обрезки для одноразовых выбрано НЕ на слух: берётся самое энергичное окно
нужной длины (скользящее окно по среднеквадратичному уровню, шаг 10 мс) с
отступом 0,05 с слева — число окна печатается в паспорт.
"""
import json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STEND = os.path.normpath(os.path.join(HERE, ".."))
FF = os.path.join(STEND, "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffmpeg")
FFPROBE = os.path.join(STEND, "ffmpeg", "ffmpeg-7.0.2-amd64-static", "ffprobe")
RAW, PREP = os.path.join(HERE, "raw"), os.path.join(HERE, "prepared")
OUT = os.path.join(HERE, "poisk", "podgotovka.json")
SR = 48000

# роль -> (исходник, тип, длина куска с, назначение)
PLAN = [
    ("vizg-sobaki",   "vizg-esperri-5",        "один", 2.4,  "собачий визг (щенок скулит/визжит)"),
    ("vizg-rezkiy",   "vizg-unfa-6",           "один", 2.5,  "резкий собачий визг (второй визг по тексту)"),
    ("lay-sobaki",    "lay-small-michorvath",  "один", 2.6,  "лай небольшой собаки"),
    ("kashel-1",      "kashel-fabrizio",       "один", 1.6,  "мужской кашель (Хрюкин, «кашляя в кулак»)"),
    ("kashel-2",      "kashel-ckvoice",        "один", 1.8,  "мужской кашель, другой тембр (Очумелов)"),
    ("kriki-tolpy",   "kriki-men-yell-riot",   "один", 3.5,  "крики людей (мужские голоса, сердитые)",
     3.0, "в исходнике 0,72–2,72 с — произнесённый по-английски номер дубля «54» "
          "(плёночная хлопушка). Найдено обратной расшифровкой С VAD уже НА ПОДГОТОВЛЕННОМ "
          "файле: первое окно (0,95–4,45 с) его содержало. Окно взято не раньше 3,0 с."),
    ("kriki-odin",    "kriki-man-shout-cattle","один", 2.0,  "одиночный мужской окрик"),
    ("shagi",         "shagi-boots-gritty",    "один", 4.0,  "шаги сапог по сыпучему грунту"),
    ("gul-tolpy",     "gul-murmur-accident",   "петля", 13.0, "гул собравшейся толпы (петля)"),
    ("gul-tolpy-2",   "gul-murmur-constant",   "петля", 15.0, "ровный гул толпы, запас (петля)"),
    ("bazar",         "bazar-animal-market",   "петля", 15.0, "базарный шум (петля)"),
]
PIK_ODIN_DBTP = -3.0
LUFS_PETLYA = -23.0


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd[:4])}…: {p.stderr[-800:]}")
    return p.stderr


def pcm(path, sr=SR, mono=True):
    p = subprocess.run([FF, "-v", "error", "-i", path, "-ac", "1" if mono else "2",
                        "-ar", str(sr), "-f", "s16le", "-"], capture_output=True)
    return np.frombuffer(p.stdout, dtype=np.int16).astype(np.float64) / 32768.0


def dur(path):
    p = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", path], capture_output=True, text=True)
    return float(p.stdout.strip())


def ebur(path):
    err = run([FF, "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"])
    import re
    blok = err[err.rfind("Integrated loudness"):]
    i = re.search(r"I:\s*(-?\d+\.\d+)\s*LUFS", blok)
    tp = re.findall(r"Peak:\s*(-?\d+\.\d+|-inf)\s*dBFS", blok)
    return (float(i.group(1)) if i else None,
            float(tp[-1]) if tp and tp[-1] != "-inf" else None)


def luchshee_okno(y, sr, dlina_s):
    """Самое энергичное окно длины dlina_s, шаг 10 мс. Возвращает (начало_с, уровень_дБ)."""
    w, step = int(dlina_s * sr), int(0.01 * sr)
    if len(y) <= w:
        return 0.0, 20 * np.log10(max(1e-9, np.sqrt(np.mean(y ** 2))))
    e = np.cumsum(np.concatenate([[0.0], y ** 2]))
    starts = np.arange(0, len(y) - w, step)
    en = (e[starts + w] - e[starts]) / w
    k = int(np.argmax(en))
    return starts[k] / sr, float(10 * np.log10(max(1e-12, en[k])))


def tishe_okno(y, sr, dlina_s):
    """Самое РОВНОЕ окно (минимальный разброс уровня) — для петель: кусок без
    отдельных выкриков звучит фоном, а не событием."""
    w, step = int(dlina_s * sr), int(0.25 * sr)
    if len(y) <= w:
        return 0.0, 0.0
    blok = int(0.1 * sr)
    n = len(y) // blok
    env = np.array([np.sqrt(np.mean(y[i * blok:(i + 1) * blok] ** 2)) + 1e-9 for i in range(n)])
    db = 20 * np.log10(env)
    bw = max(1, w // blok)
    luchshiy, lучший_раз = 0, 1e9
    for s in range(0, n - bw, max(1, step // blok)):
        raz = float(np.percentile(db[s:s + bw], 95) - np.percentile(db[s:s + bw], 5))
        if raz < lучший_раз:
            lучший_раз, luchshiy = raz, s
    return luchshiy * blok / sr, round(lучший_раз, 2)


def styk_petli(path):
    """Скачок на стыке петли против 99-го перцентиля типичного шага — мера из
    oformlenie/README.md §3 (не абсолютная величина, а отношение к шероховатости)."""
    y = pcm(path)
    if len(y) < 1000:
        return None
    skachok = abs(y[0] - y[-1])
    shag = np.percentile(np.abs(np.diff(y)), 99)
    return {"скачок_на_стыке_dBFS": round(float(20 * np.log10(max(1e-9, skachok))), 1),
            "типичный_шаг_99й_перцентиль_dBFS": round(float(20 * np.log10(max(1e-9, shag))), 1),
            "во_сколько_раз_от_типичного_шага": round(float(skachok / max(1e-12, shag)), 2),
            "вердикт": "чисто" if skachok / max(1e-12, shag) <= 3.0 else "слышимый щелчок"}



def _sklеit_petlyu(src_wav, dst_opus, ms):
    """Equal-power склейка собственного стыка петли: хвост длиной ms смешивается с
    началом той же длины, итог короче исходного ровно на ms. Длину файла это НЕ
    удваивает (в отличие от acrossfade двух копий — проверено прогоном)."""
    import wave as _w
    p = subprocess.run([FF, "-v", "error", "-i", src_wav, "-ac", "2", "-ar", str(SR),
                        "-f", "s16le", "-"], capture_output=True)
    y = np.frombuffer(p.stdout, dtype=np.int16).astype(np.float64).reshape(-1, 2) / 32768.0
    n = int(SR * ms / 1000.0)
    if len(y) <= 2 * n:
        shutil_copy = subprocess.run([FF, "-y", "-i", src_wav, "-c:a", "libopus", "-b:a", "96k",
                                      "-vbr", "on", "-application", "audio", "-ar", str(SR),
                                      "-ac", "2", dst_opus], capture_output=True)
        return
    t = np.linspace(0, np.pi / 2, n)[:, None]
    blend = y[-n:] * np.cos(t) + y[:n] * np.sin(t)
    out = np.concatenate([y[n:len(y) - n], blend], axis=0)
    pcm16 = np.clip(out * 32767, -32768, 32767).astype(np.int16)
    raw = os.path.join(PREP, "_sklejka.raw")
    pcm16.tofile(raw)
    run([FF, "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", raw,
         "-c:a", "libopus", "-b:a", "96k", "-vbr", "on", "-application", "audio",
         "-ar", str(SR), "-ac", "2", dst_opus])
    os.remove(raw)

def main():
    os.makedirs(PREP, exist_ok=True)
    res = {}
    for zapis in PLAN:
        rol, ist, tip, dlina, naznach = zapis[:5]
        ne_ranee = zapis[5] if len(zapis) > 5 else 0.0
        pochemu_ne_ranee = zapis[6] if len(zapis) > 6 else None
        src = None
        for ext in ("mp3", "wav", "flac", "aiff", "ogg"):
            c = os.path.join(RAW, f"{ist}.{ext}")
            if os.path.exists(c):
                src = c; break
        if not src:
            res[rol] = {"исход": f"исходника нет в raw/ ({ist})"}
            print(f"{rol}: исходника нет", file=sys.stderr); continue
        d0 = dur(src)
        y = pcm(src)
        dst = os.path.join(PREP, f"{rol}.opus")
        tmp = os.path.join(PREP, f"_{rol}.wav")
        tmp2 = os.path.join(PREP, f"_{rol}_2.wav")
        if tip == "один":
            smeshchenie = int(ne_ranee * SR)
            t0, lvl = luchshee_okno(y[smeshchenie:], SR, min(dlina, d0 - ne_ranee))
            t0 = max(0.0, t0 + ne_ranee - 0.05)
            dl = min(dlina, d0 - t0)
            run([FF, "-y", "-ss", f"{t0:.3f}", "-t", f"{dl:.3f}", "-i", src,
                 "-af", f"afade=t=in:st=0:d=0.02,afade=t=out:st={max(0.0, dl - 0.25):.3f}:d=0.25",
                 "-ar", str(SR), "-ac", "2", tmp])
            _, tp = ebur(tmp)
            gain = round(PIK_ODIN_DBTP - (tp if tp is not None else 0.0), 2)
            run([FF, "-y", "-i", tmp, "-af", f"volume={gain}dB", "-ar", str(SR), "-ac", "2",
                 tmp2])
            os.replace(tmp2, tmp)
            sposob = (f"обрезка {t0:.2f}–{t0 + dl:.2f} с (самое энергичное окно {dlina} с"
                      + (f", но НЕ РАНЬШЕ {ne_ranee} с" if ne_ranee else "")
                      + f", уровень окна {lvl:.1f} дБ, отступ 0,05 с слева); fade 0,02/0,25 с; "
                      f"пик-нормализация к {PIK_ODIN_DBTP} dBTP (усиление {gain:+.2f} дБ)")
        else:
            t0, rovn = tishe_okno(y, SR, min(dlina, d0))
            dl = min(dlina, d0 - t0)
            run([FF, "-y", "-ss", f"{t0:.3f}", "-t", f"{dl:.3f}", "-i", src,
                 "-ar", str(SR), "-ac", "2", tmp])
            izm = run([FF, "-i", tmp, "-af",
                       f"loudnorm=I={LUFS_PETLYA}:TP=-3:LRA=11:print_format=json", "-f", "null", "-"])
            import re
            m = re.search(r"\{[^{}]*\"input_i\"[\s\S]*?\}", izm)
            j = json.loads(m.group(0))
            need = round(LUFS_PETLYA - float(j["input_i"]), 2)
            run([FF, "-y", "-i", tmp, "-af", f"volume={need}dB", "-ar", str(SR), "-ac", "2", tmp2])
            os.replace(tmp2, tmp)
            sposob = (f"обрезка {t0:.2f}–{t0 + dl:.2f} с (самое РОВНОЕ окно {dlina} с: разброс "
                      f"уровня 95й−5й перцентиль = {rovn} дБ); нормализация постоянным гейном "
                      f"{need:+.2f} дБ к {LUFS_PETLYA} LUFS")
        run([FF, "-y", "-i", tmp, "-c:a", "libopus", "-b:a", "96k", "-vbr", "on",
             "-application", "audio", "-ar", str(SR), "-ac", "2", dst])
        # Петля со слышимым щелчком на стыке чинится коротким equal-power кроссфейдом,
        # длительность — ПЕРЕБОРОМ с замером (универсального значения нет: оформление
        # потребовало 8 мс на одном файле и 300 мс на другом, а 100 мс сделали хуже).
        krossfeid = None
        if tip == "петля":
            st = styk_petli(dst)
            if st and st["во_сколько_раз_от_типичного_шага"] > 3.0:
                # Equal-power склейка СОБСТВЕННОГО стыка (не склейка двух копий: та
                # удваивает длину — поймано прогоном, файл стал 29,96 с вместо 15).
                # Длительность подбирается перебором с замером: универсального значения
                # нет (оформлению потребовалось 8 мс на одном файле и 300 мс на другом).
                perebor = {"без кроссфейда": st["во_сколько_раз_от_типичного_шага"]}
                luchshiy = (None, st["во_сколько_раз_от_типичного_шага"])
                for ms in (8, 20, 50, 100, 300):
                    probn = os.path.join(PREP, f"_{rol}_cf{ms}.opus")
                    _sklеit_petlyu(tmp, probn, ms)
                    r = styk_petli(probn)["во_сколько_раз_от_типичного_шага"]
                    perebor[f"{ms} мс"] = r
                    if r < luchshiy[1]:
                        luchshiy = (ms, r)
                    os.remove(probn)
                if luchshiy[0]:
                    _sklеit_petlyu(tmp, dst, luchshiy[0])
                krossfeid = {"перебор_во_сколько_раз_от_шага": perebor,
                             "выбран_мс": luchshiy[0],
                             "исход": ("стык выправлен склейкой" if luchshiy[0] and luchshiy[1] <= 3.0
                                       else "склейка щелчок НЕ убрала — остаётся названным дефектом")}
        os.remove(tmp)
        I, TP = ebur(dst)
        import hashlib
        h = hashlib.sha256(open(dst, "rb").read()).hexdigest()
        res[rol] = {
            "исход": "готов", "назначение": naznach, "тип": tip,
            "исходник_raw": os.path.relpath(src, HERE),
            "длительность_исходника_с": round(d0, 3),
            "путь_в_prepared": os.path.relpath(dst, HERE),
            "длительность_в_prepared_с": round(dur(dst), 3),
            "способ_подготовки": sposob,
            "измерено_LUFS": I, "измерено_TruePeak_dBTP": TP,
            "размер_prepared_байт": os.path.getsize(dst), "sha256_prepared": h,
            "петля": tip == "петля",
            "окно_не_раньше_с": ne_ranee or None,
            "почему_окно_ограничено": pochemu_ne_ranee,
            "стык_петли": styk_petli(dst) if tip == "петля" else None,
            "кроссфейд_стыка": krossfeid,
        }
        print(f"{rol}: {res[rol]['длительность_в_prepared_с']} с, LUFS {I}, пик {TP}"
              + (f", стык {res[rol]['стык_петли']['во_сколько_раз_от_типичного_шага']}×"
                 if tip == "петля" else ""), file=sys.stderr)
        json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ИТОГО готово:", sum(1 for v in res.values() if v.get("исход") == "готов"), file=sys.stderr)


if __name__ == "__main__":
    main()
