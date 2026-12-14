#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 8 (issue #383): проверка, что эффект ЛЁГ на тот уровень, который был задан.

Приёмка рендерера считает эффекты штуками («запрошено 11 / положено 11») и не
меряет, насколько каждый из них тише речи. Правило уровней при этом объявлено в
партитуре числом (событие — на 6 дБ ниже речи, деталь — 15, подкладка — 20), а
объявленное правило, которое никто не померил, — это заявление.

Что меряется: среднеквадратичный уровень шины ЭФФЕКТОВ сцены в окне каждого
эффекта против среднего уровня шины РЕЧИ в окнах реплик той же сцены.

Запуск:  python3 zamer_effektov.py out/audiokniga_s_effektami
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import release_render as rr  # noqa: E402

KLASSY = {"событие": 6.0, "деталь": 15.0, "подкладка": 20.0}


def main():
    out = sys.argv[1]
    tl = json.load(open(os.path.join(out, "02_timeline.json"), encoding="utf-8"))
    sc = json.load(open(os.path.join(out, "03_sceny.json"), encoding="utf-8"))
    part = json.load(open(os.path.join(out, "00_proverka.json"), encoding="utf-8"))
    p = json.load(open(part["_партитура_путь"], encoding="utf-8"))
    klass_po_eid = {}
    for scene in p["scenes"]:
        for i, e in enumerate(scene["timeline"]):
            if e.get("type") in ("sfx", "sfx_overlay"):
                suf = "sfx" if e["type"] == "sfx" else "sfx_overlay"
                klass_po_eid[f"{scene['scene_id']}__{i:02d}_{suf}"] = (
                    e.get("_класс_уровня"), e.get("gain_db"), e.get("_роль"))
    rows = []
    for sid, t in tl["сцены"].items():
        eff = [x for x in t["эффекты"] if x.get("исполнен")]
        if not eff:
            continue
        sx = os.path.join(HERE, sc["сцены"][sid]["эффекты"]["шина"])
        sp = os.path.join(HERE, sc["сцены"][sid]["файл_речи"])
        ys, _ = rr.read_wav_mono(sx)
        yr, _ = rr.read_wav_mono(sp)
        rech = float(np.mean([d for d in (rr.rms_db(yr, rr.SR, r["начало_с"] + 0.15, r["конец_с"] - 0.05)
                                          for r in t["реплики"]) if d]))
        for x in eff:
            lvl = rr.rms_db(ys, rr.SR, x["начало_с"], x["конец_с"])
            klass, gain, rol = klass_po_eid.get(x["eid"], (None, None, None))
            cel = KLASSY.get(klass)
            fakt = (rech - lvl) if lvl is not None else None
            rows.append({
                "сцена": sid, "eid": x["eid"], "роль": rol, "тип": x["тип"],
                "класс_уровня": klass, "gain_db_партитуры": gain,
                "речь_сцены_дБ_скз": round(rech, 2),
                "эффект_в_окне_дБ_скз": round(lvl, 2) if lvl is not None else None,
                "ниже_речи_факт_дБ": round(fakt, 2) if fakt is not None else None,
                "ниже_речи_по_правилу_дБ": cel,
                "расхождение_дБ": round(fakt - cel, 2) if (fakt is not None and cel) else None,
            })
    svod = {
        "_зачем": ("правило уровней эффектов объявлено числом в партитуре; здесь оно ПРОВЕРЕНО "
                   "измерением в собранной сцене. Расхождение ожидаемо ненулевое: правило "
                   "считается по интегральной громкости файла целиком, а проверяется "
                   "среднеквадратичным уровнем в окне — это разные меры (та же разница, что у "
                   "подложки, см. §4.10 README). Здесь важен порядок величины, а не ноль."),
        "эффектов": len(rows),
        "по_эффектам": rows,
        "худшее_расхождение_дБ": max((abs(r["расхождение_дБ"]) for r in rows
                                      if r["расхождение_дБ"] is not None), default=None),
    }
    json.dump(svod, open(os.path.join(out, "zamer_effektov.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    for r in rows:
        print(f"{r['роль']:12} {r['тип']:12} {r['класс_уровня']:10} "
              f"ниже речи факт {r['ниже_речи_факт_дБ']:7} против правила {r['ниже_речи_по_правилу_дБ']:5} "
              f"(расхождение {r['расхождение_дБ']})")
    print("худшее расхождение, дБ:", svod["худшее_расхождение_дБ"])


if __name__ == "__main__":
    main()
