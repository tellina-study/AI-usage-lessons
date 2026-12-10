"""Свод рычага: ruler.py (линейка) + identity_sm.py (кто есть кто) + gabarity.yaml (истина).

Та же метрика, те же три пары, тот же допуск, что в базе (`../zamery-tochka-1-2/analyze.py`).
Отличие одно и оно названо: кадр, на котором автосегментатор дал не 4 сегмента (модель
дорисовала подписи размеров), меряется ЗАПАСНЫМ путём по x-границам, снятым глазами
(`ruchnoy_zamer.py` — тот же HSV-критерий и та же функция высоты).

Производное — руками не правится, пересобирается.
"""
import json
import statistics as st

import yaml

from ruler import measure
from ruchnoy_zamer import zamer_po_granitsam
from identity_sm import (HARD_SM, POZA_RUCHKI, PODPISI_RAZMEROV, RUCHNYE_GRANITSY,
                         PREDMETOV_GLAZAMI)

with open("gabarity.yaml", encoding="utf-8") as f:
    GAB = yaml.safe_load(f)

TRUE_RATIOS = {k: v["истинное"] for k, v in GAB["отношения"].items()}
TOL = GAB["допуск"]["коэффициент"]

PAIRS = [("рюкзак", "кружка", "рюкзак_к_кружке"),
         ("блокнот_а5", "кружка", "блокнот_к_кружке"),
         ("ручка", "кружка", "ручка_к_кружке")]

# База, трудный случай, n=9 (../zamery-tochka-1-2/results.json)
BAZA_PASS = {"рюкзак_к_кружке": 0, "блокнот_к_кружке": 8, "ручка_к_кружке": 9}
BAZA_MED = {"рюкзак_к_кружке": 2.553, "блокнот_к_кружке": 1.761, "ручка_к_кружке": 1.464}
PORYADOK = ["кружка", "ручка", "блокнот_а5", "рюкзак"]


def passes(measured, true_val, tol=TOL):
    return (true_val / tol) <= measured <= (true_val * tol)


def analyze_file(fname, identity):
    segs = measure(f"raw/{fname}")
    row = {"file": fname, "segments_found": len(segs),
           "predmetov_glazami": PREDMETOV_GLAZAMI[fname],
           "poza_ruchki": POZA_RUCHKI[fname],
           "podpisi_razmerov": PODPISI_RAZMEROV[fname],
           "order_ok": identity == PORYADOK, "ratios": {}}

    if len(segs) == 4 and len(identity) == 4:
        row["put"] = "автоматика"
        heights = dict(zip(identity, [s["height_px"] for s in segs]))
    elif fname in RUCHNYE_GRANITSY:
        row["put"] = "запасной (границы глазами)"
        row["pochemu_zapasnoy"] = f"сегментатор дал {len(segs)} сегментов вместо 4"
        m = zamer_po_granitsam(f"raw/{fname}", RUCHNYE_GRANITSY[fname])
        heights = {k: v["height_px"] for k, v in m.items()}
    else:
        row["put"] = "НЕ ИЗМЕРЕН"
        row["segments_mismatch"] = True
        return row

    row["heights_px"] = heights
    for obj_a, obj_b, key in PAIRS:
        measured = heights[obj_a] / heights[obj_b]
        r = {"measured": round(measured, 3), "true": TRUE_RATIOS[key],
             "pass": passes(measured, TRUE_RATIOS[key])}
        # Честная пометка: на кадре с лежащей ручкой высота силуэта — толщина, не длина,
        # поэтому отношение высот ручка/кружка меряет не то же, что в базе.
        if key == "ручка_к_кружке" and row["poza_ruchki"] == "плашмя":
            r["sopostavimo_s_bazoy"] = False
            r["ogovorka"] = "ручка лежит плашмя — высота силуэта = толщина"
        row["ratios"][key] = r
    return row


def main():
    rows = [analyze_file(f, ident) for f, ident in HARD_SM.items()]
    with open("results.json", "w", encoding="utf-8") as f:
        json.dump({"hard_sm": rows}, f, ensure_ascii=False, indent=2)

    print("=== по кадрам ===")
    for row in rows:
        flags = []
        if row["podpisi_razmerov"]:
            flags.append("⚠подписи размеров")
        if row["poza_ruchki"] == "плашмя":
            flags.append("⚠ручка плашмя")
        print(f"{row['file']}  [{row['put']}] {' '.join(flags)}")
        print(f"  предметов глазами: {row['predmetov_glazami']}/4 | сегментов: "
              f"{row['segments_found']} | порядок_ok={row['order_ok']}")
        for key, r in row.get("ratios", {}).items():
            mark = "PASS" if r["pass"] else "FAIL"
            og = "  ⚠" + r["ogovorka"] if r.get("ogovorka") else ""
            print(f"  {key}: {r['measured']} (истинное {r['true']}) -> {mark}{og}")

    print("\n=== свод по отношениям: РЫЧАГ против БАЗЫ ===")
    print(f"{'отношение':20s} {'рычаг':>12s} {'база':>8s} {'медиана':>9s} {'(база)':>8s}  разброс")
    for _, _, key in PAIRS:
        res = [r["ratios"][key] for r in rows if key in r.get("ratios", {})]
        k = sum(1 for x in res if x["pass"])
        vals = sorted(x["measured"] for x in res)
        print(f"{key:20s} {str(k)+'/'+str(len(res)):>12s} {str(BAZA_PASS[key])+'/9':>8s} "
              f"{st.median(vals):>9.3f} {BAZA_MED[key]:>8.3f}  {vals[0]}–{vals[-1]}")

    print("\n  то же, но только по кадрам, сопоставимым с базой (ручка стоит вертикально):")
    res = [r["ratios"]["ручка_к_кружке"] for r in rows
           if r.get("ratios", {}).get("ручка_к_кружке", {}).get("sopostavimo_s_bazoy") is not False
           and "ручка_к_кружке" in r.get("ratios", {})]
    k = sum(1 for x in res if x["pass"])
    print(f"  ручка_к_кружке: {k}/{len(res)} (база 9/9)")

    print("\n=== главное условие порога: рюкзак/кружка по моделям ===")
    for tag in ("gemini-3-pro-image", "gemini-3.1-flash-image", "gpt-5.4-image-2"):
        res = [r for r in rows if tag in r["file"] and "рюкзак_к_кружке" in r.get("ratios", {})]
        k = sum(1 for r in res if r["ratios"]["рюкзак_к_кружке"]["pass"])
        vals = [r["ratios"]["рюкзак_к_кружке"]["measured"] for r in res]
        print(f"  {tag:26s} PASS {k}/{len(res)} (база 0/3) | значения {vals}")

    print("\n=== контроль (в порог не входит) ===")
    print(f"  предметов ровно 4 (глазами): {sum(1 for r in rows if r['predmetov_glazami']==4)}/{len(rows)} (база 9/9)")
    print(f"  порядок слева направо:       {sum(1 for r in rows if r['order_ok'])}/{len(rows)} (база 9/9)")
    print(f"  ⚠ дорисованы подписи размеров: {sum(1 for r in rows if r['podpisi_razmerov'])}/{len(rows)} (база 0/9)")
    print(f"  ⚠ ручка положена плашмя:       {sum(1 for r in rows if r['poza_ruchki']=='плашмя')}/{len(rows)} (база 0/9)")


if __name__ == "__main__":
    main()
