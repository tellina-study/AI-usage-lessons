#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 8 (issue #383): ПЛЫВЁТ ЛИ ГОЛОС У ПЕРСОНАЖА — числом, а не на слух.

Претензия владельца: «голос у одного персонажа меняется». В партитуре смены нет
(у каждого персонажа ровно один `voice_preset` — проверено), значит возможны два
объяснения, и они различаются измерением:
  (а) тембр плывёт у самого движка между репликами — тогда разброс ВНУТРИ персонажа
      сопоставим с разбросом МЕЖДУ персонажами, и это настоящий дефект движка;
  (б) разброс внутри персонажа мал на фоне межперсонажного — тогда дрейфа нет, и
      причина в другом (например, в женском голосе городового).

Что меряется на каждой реплике (из файлов этапа 1, то есть ровно то, что ушло в
выпуск — после speed/pitch/gain/pan):
  * медианная основная частота F0 (librosa.pyin, как в zamery-5/measure_f0.py);
  * спектральный центроид (яркость тембра);
  * среднеквадратичный уровень (чтобы видеть, не громкостью ли объясняется разница).

Запуск:  python3 zamer_golosov.py out/audiokniga/01_rech.json
"""
import json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
Z1 = os.path.normpath(os.path.join(HERE, "..", "..", "zamery-1"))
os.environ.setdefault("TORCH_HOME", os.path.join(Z1, "cache", "torch"))
os.environ.setdefault("HF_HOME", os.path.join(Z1, "cache", "hf"))
os.environ.setdefault("XDG_CACHE_HOME", os.path.join(Z1, "cache", "xdg"))

SR_AN = 16000   # анализ ведём на 16 кГц: pyin на 48 кГц втрое дороже без выигрыша по F0


def mery(path):
    import librosa
    y, sr = librosa.load(path, sr=SR_AN, mono=True)
    f0, voiced, _ = librosa.pyin(y, fmin=65.0, fmax=1047.0, sr=sr)
    fv = f0[voiced] if voiced is not None else np.array([])
    fv = fv[~np.isnan(fv)] if len(fv) else fv
    cent = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
    # центроид считаем только по вокализованным кадрам, иначе тишина и шум тянут его вниз
    n = min(len(cent), len(voiced) if voiced is not None else 0)
    cent_v = cent[:n][voiced[:n]] if n else cent
    cent_v = cent_v[cent_v > 0] if len(cent_v) else cent
    return {
        "медианная_F0_Гц": round(float(np.median(fv)), 1) if len(fv) else None,
        "F0_межквартильный_размах_Гц": round(float(np.percentile(fv, 75) - np.percentile(fv, 25)), 1)
                                        if len(fv) else None,
        "вокализованных_кадров": int(voiced.sum()) if voiced is not None else 0,
        "спектральный_центроид_Гц": round(float(np.median(cent_v)), 1) if len(cent_v) else None,
        "скз_уровень_дБ": round(float(20 * np.log10(max(1e-9, np.sqrt(np.mean(y ** 2))))), 2),
        "длительность_с": round(len(y) / sr, 3),
    }


def svodka(znach):
    z = [x for x in znach if x is not None]
    if not z:
        return None
    return {"n": len(z), "медиана": round(float(np.median(z)), 1),
            "мин": round(float(np.min(z)), 1), "макс": round(float(np.max(z)), 1),
            "размах": round(float(np.max(z) - np.min(z)), 1),
            "ско": round(float(np.std(z)), 1)}


def main():
    rech_path = sys.argv[1]
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
        os.path.dirname(os.path.abspath(rech_path)), "zamer_golosov.json")
    rech = json.load(open(rech_path, encoding="utf-8"))
    gotovo = json.load(open(out_path, encoding="utf-8")) if os.path.exists(out_path) else {"реплики": {}}
    repliki = gotovo.get("реплики", {})
    for eid, v in rech["элементы"].items():
        if eid in repliki and repliki[eid].get("sha256") == v.get("sha256"):
            continue
        p = os.path.join(HERE, v["файл"])
        t0 = time.time()
        m = mery(p)
        m.update({"персонаж": v.get("персонаж"), "движок": v.get("движок"), "голос": v.get("голос"),
                  "текст": (v.get("текст") or "")[:70], "sha256": v.get("sha256"),
                  "замер_с": round(time.time() - t0, 1)})
        repliki[eid] = m
        gotovo["реплики"] = repliki
        json.dump(gotovo, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{eid}: F0={m['медианная_F0_Гц']} Гц, центроид={m['спектральный_центроид_Гц']} Гц "
              f"[{m['замер_с']} с]", file=sys.stderr)

    # --- свод: разброс ВНУТРИ персонажа против разброса МЕЖДУ персонажами
    po_personazham = {}
    for eid, m in repliki.items():
        po_personazham.setdefault(m["персонаж"], []).append(m)
    vnutri = {}
    for ch, ms in po_personazham.items():
        vnutri[ch] = {
            "реплик": len(ms), "движок": ms[0]["движок"], "голос": ms[0]["голос"],
            "F0": svodka([m["медианная_F0_Гц"] for m in ms]),
            "центроид": svodka([m["спектральный_центроид_Гц"] for m in ms]),
            "уровень_дБ": svodka([m["скз_уровень_дБ"] for m in ms]),
        }
    mezhdu_f0 = svodka([v["F0"]["медиана"] for v in vnutri.values() if v["F0"]])
    mezhdu_cent = svodka([v["центроид"]["медиана"] for v in vnutri.values() if v["центроид"]])
    hudshiy_f0 = max((v for v in vnutri.values() if v["F0"] and v["реплик"] > 1),
                     key=lambda v: v["F0"]["размах"], default=None)
    gotovo["свод"] = {
        "внутри_персонажа": vnutri,
        "между_персонажами": {"F0_медиан_персонажей": mezhdu_f0, "центроид_медиан_персонажей": mezhdu_cent},
        "наибольший_разброс_F0_внутри_персонажа": hudshiy_f0,
        "отношение_внутри_к_между_F0": (
            round(hudshiy_f0["F0"]["размах"] / mezhdu_f0["размах"], 3)
            if hudshiy_f0 and mezhdu_f0 and mezhdu_f0["размах"] else None),
        "_как_читать": ("отношение близко к 1 или выше — разброс внутри персонажа сопоставим с "
                        "разбросом между персонажами, то есть голос действительно плывёт. "
                        "Заметно меньше 1 — внутри персонажа голос держится, и «смена голоса» "
                        "на слух объясняется чем-то другим (например, тем, что у персонажа "
                        "голос противоположного пола)."),
    }
    # --- смешение движков в одном выпуске: слышен ли скачок на стыке Silero/Piper
    po_dvizhkam = {}
    for m in repliki.values():
        po_dvizhkam.setdefault(m["движок"] or "?", []).append(m)
    dv = {}
    for d, ms in po_dvizhkam.items():
        dv[d] = {"реплик": len(ms), "голоса": sorted({m["голос"] for m in ms}),
                 "уровень_дБ": svodka([m["скз_уровень_дБ"] for m in ms]),
                 "центроид": svodka([m["спектральный_центроид_Гц"] for m in ms]),
                 "F0": svodka([m["медианная_F0_Гц"] for m in ms])}
    if len(dv) > 1:
        imena = sorted(dv)
        a, b = dv[imena[0]], dv[imena[1]]
        gotovo["свод"]["смешение_движков"] = {
            "по_движкам": dv,
            "расхождение_уровня_дБ": round(a["уровень_дБ"]["медиана"] - b["уровень_дБ"]["медиана"], 2),
            "расхождение_центроида_Гц": round(a["центроид"]["медиана"] - b["центроид"]["медиана"], 1),
            "расхождение_F0_Гц": round(a["F0"]["медиана"] - b["F0"]["медиана"], 1),
            "_как_читать": ("расхождение уровня ВЫРАВНИВАЕТСЯ полем gain_db партитуры и обязано "
                            "быть выровнено. Расхождение центроида и F0 НЕ выравнивается: это "
                            "тембр и высота разных голосов разных движков, их и должно быть "
                            "слышно по-разному — на то они и разные персонажи. Сравнивать "
                            "медианы групп честно только по уровню; центроид группы Silero — "
                            "это смесь пяти её голосов."),
        }
    else:
        gotovo["свод"]["смешение_движков"] = {"по_движкам": dv,
                                              "_замечание": "в выпуске один движок — сравнивать нечего"}
    json.dump(gotovo, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(gotovo["свод"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
