#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 9: считает метрики по всем отрендеренным файлам `out/wav/*.wav` и
сводит их в `out/izmereniya.json` + `out/svodka.json`.

Имя файла — это и есть ключ записи: `<движок>__<фраза>__p<прогон>.wav`.
Разбирается именем, а не отдельным реестром, чтобы набор на видеокарте
владельца мог писать в тот же каталог теми же именами и попадать в ту же
таблицу без всякой договорённости сверх имени файла.
"""
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import metriki  # noqa: E402

WAVDIR = os.path.join(HERE, "out", "wav")
OUT = os.path.join(HERE, "out", "izmereniya.json")
SVOD = os.path.join(HERE, "out", "svodka.json")
IMYA = re.compile(r"^(?P<dvizhok>.+?)__(?P<fraza>\d\d_[a-z]+)__p(?P<progon>\d+)\.wav$")


def razobrat(name):
    m = IMYA.match(name)
    if not m:
        return None
    return m.group("dvizhok"), m.group("fraza"), int(m.group("progon"))


def main():
    gotovo = {}
    if os.path.exists(OUT):
        for r in json.load(open(OUT, encoding="utf-8")):
            gotovo[r["файл"]] = r
    zapisi = []
    files = sorted(f for f in os.listdir(WAVDIR) if f.endswith(".wav"))
    for i, f in enumerate(files, 1):
        k = razobrat(f)
        if not k:
            print(f"пропуск (имя не разобрано): {f}", file=sys.stderr)
            continue
        dvizhok, fraza, progon = k
        if f in gotovo:
            zapisi.append(gotovo[f])
            continue
        path = os.path.join(WAVDIR, f)
        try:
            rec = metriki.izmerit(path, est_vopros=(fraza == "02_vopros"))
        except Exception as e:  # noqa: BLE001
            rec = {"файл": f, "ошибка_измерения": f"{type(e).__name__}: {e}"}
        rec["движок"] = dvizhok
        rec["фраза"] = fraza
        rec["прогон"] = progon
        rec["sha256"] = metriki.sha256(path)
        zapisi.append(rec)
        print(f"[{i}/{len(files)}] {f}", file=sys.stderr)
        metriki.save_json(OUT, zapisi)
    metriki.save_json(OUT, zapisi)
    svesti(zapisi)


def svesti(zapisi):
    """Свод по движку: медиана по фразам + СОБСТВЕННЫЙ ШУМ движка (разброс
    одной и той же фразы между прогонами). Без собственного шума разница
    между движками неотличима от разброса одного из них — прямое следствие
    Замера 6 §1."""
    po_dvizhku = {}
    for r in zapisi:
        if "монотонность_praat" not in r or not r.get("монотонность_praat"):
            continue
        po_dvizhku.setdefault(r["движок"], []).append(r)

    svod = {}
    for dv, rs in sorted(po_dvizhku.items()):
        def vals(path):
            out = []
            for r in rs:
                cur = r
                for k in path:
                    cur = (cur or {}).get(k) if isinstance(cur, dict) else None
                if isinstance(cur, (int, float)):
                    out.append(float(cur))
            return out

        def med(path):
            v = vals(path)
            return round(statistics.median(v), 3) if v else None

        # собственный шум: по каждой фразе — размах значения между прогонами
        shum = {}
        for metrika, path in (("f0_std_полутонов", ("монотонность_praat", "f0_std_полутонов")),
                              ("jitter_local_pct", ("гласные", "jitter_local_pct")),
                              ("shimmer_local_pct", ("гласные", "shimmer_local_pct")),
                              ("hnr_db", ("гласные", "hnr_db")),
                              ("длительность_с", ("длительность_с",))):
            razmahi = []
            po_fraze = {}
            for r in rs:
                cur = r
                for k in path:
                    cur = (cur or {}).get(k) if isinstance(cur, dict) else None
                if isinstance(cur, (int, float)):
                    po_fraze.setdefault(r["фраза"], []).append(float(cur))
            for fr, v in po_fraze.items():
                if len(v) >= 2:
                    razmahi.append(max(v) - min(v))
            shum[metrika] = {
                "макс_размах_между_прогонами": round(max(razmahi), 4) if razmahi else None,
                "медианный_размах": round(statistics.median(razmahi), 4) if razmahi else None,
                "фраз_с_повтором": len(razmahi),
            }

        # побитовая воспроизводимость
        sha_po_fraze = {}
        for r in rs:
            sha_po_fraze.setdefault(r["фраза"], set()).add(r.get("sha256"))
        pobitovo = all(len(s) == 1 for s in sha_po_fraze.values() if len(s) >= 1) and \
            all(len([x for x in rs if x["фраза"] == fr]) >= 2 for fr in sha_po_fraze)

        ik3 = [r["ик3"] for r in rs if r.get("ик3", {}).get("измеримо")]
        svod[dv] = {
            "файлов": len(rs),
            "монотонность": {
                "f0_медиана_гц": med(("монотонность_praat", "f0_медиана_гц")),
                "f0_std_полутонов_медиана_по_фразам": med(("монотонность_praat", "f0_std_полутонов")),
                "f0_std_гц_медиана": med(("монотонность_praat", "f0_std_гц")),
                "f0_iqr_полутонов_медиана": med(("монотонность_praat", "f0_iqr_полутонов")),
                "f0_диапазон_p5_p95_полутонов_медиана": med(("монотонность_praat", "f0_диапазон_p5_p95_полутонов")),
                "подъёмов_медиана": med(("монотонность_praat", "подъёмов_интонационных")),
                "librosa_std_f0_hz_robust_медиана": med(("монотонность_librosa_для_стыковки_с_zamer6", "std_f0_hz_robust")),
            },
            "гласные": {
                "jitter_local_pct_медиана": med(("гласные", "jitter_local_pct")),
                "jitter_rap_pct_медиана": med(("гласные", "jitter_rap_pct")),
                "shimmer_local_pct_медиана": med(("гласные", "shimmer_local_pct")),
                "shimmer_apq3_pct_медиана": med(("гласные", "shimmer_apq3_pct")),
                "hnr_db_медиана": med(("гласные", "hnr_db")),
                "cpps_db_медиана": med(("гласные", "cpps_db")),
                "формант_dF1_медиана": med(("гласные", "формант_dF1_медиана_гц_на_10мс")),
                "формант_dF2_медиана": med(("гласные", "формант_dF2_медиана_гц_на_10мс")),
            },
            "придыхание": {
                "окон_всего_по_всем_фразам": sum(
                    (r.get("придыхание") or {}).get("окон_придыхания", 0) or 0 for r in rs),
                "суммарно_с": round(sum(
                    (r.get("придыхание") or {}).get("суммарно_с", 0) or 0 for r in rs), 3),
            },
            "ик3_вопрос": {
                "подъём_полутонов_медиана": round(statistics.median(
                    [x["подъём_полутонов"] for x in ik3]), 2) if ik3 else None,
                "подъём_есть_у_скольких_прогонов": sum(1 for x in ik3 if x["подъём_есть"]),
                "прогонов_вопроса": len(ik3),
            },
            "собственный_шум_движка": shum,
            "побитово_воспроизводим": pobitovo,
        }
    metriki.save_json(SVOD, svod)


if __name__ == "__main__":
    main()
