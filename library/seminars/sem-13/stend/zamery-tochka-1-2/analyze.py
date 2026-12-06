"""Сводит ruler.py (пиксельная линейка) + identity.py (кто есть кто) + gabarity.yaml
(истинные см) в итоговую таблицу: отношения, допуск, счёт предметов. Детерминированно,
без модели-судьи. Семинар 13, такт 1.2, issue #361.
"""
import glob
import json

import yaml

from ruler import measure
from identity import LIGHT, HARD

with open("gabarity.yaml", encoding="utf-8") as f:
    GAB = yaml.safe_load(f)

TRUE_RATIOS = {k: v["истинное"] for k, v in GAB["отношения"].items()}
TOL = GAB["допуск"]["коэффициент"]

PAIRS_HARD = [("рюкзак", "кружка", "рюкзак_к_кружке"),
              ("блокнот_а5", "кружка", "блокнот_к_кружке"),
              ("ручка", "кружка", "ручка_к_кружке")]
PAIRS_LIGHT = [("рюкзак", "кружка", "рюкзак_к_кружке")]


def passes(measured, true_val, tol=TOL):
    return (true_val / tol) <= measured <= (true_val * tol)


def analyze_file(fname, identity, pairs, expected_count):
    segs = measure(f"raw/{fname}")
    count_ok = len(segs) == expected_count
    row = {
        "file": fname, "segments_found": len(segs), "expected_count": expected_count,
        "count_ok": count_ok, "ratios": {},
    }
    if not count_ok or len(identity) != len(segs):
        row["segments_mismatch"] = True
        return row
    heights = dict(zip(identity, [s["height_px"] for s in segs]))
    row["heights_px"] = heights
    for obj_a, obj_b, key in pairs:
        if obj_a not in heights or obj_b not in heights:
            continue
        m = heights[obj_a] / heights[obj_b]
        true_val = TRUE_RATIOS[key]
        row["ratios"][key] = {
            "measured": round(m, 3), "true": true_val,
            "pass": passes(m, true_val),
        }
    return row


def main():
    results = {"light": [], "hard": []}
    for fname, ident in LIGHT.items():
        results["light"].append(analyze_file(fname, ident, PAIRS_LIGHT, 2))
    for fname, ident in HARD.items():
        results["hard"].append(analyze_file(fname, ident, PAIRS_HARD, 4))

    with open("results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    for brief in ("light", "hard"):
        print(f"\n=== {brief} ===")
        for row in results[brief]:
            print(row["file"])
            print(f"  count: {row['segments_found']}/{row['expected_count']} ok={row['count_ok']}")
            for key, r in row.get("ratios", {}).items():
                verdict = "PASS" if r["pass"] else "FAIL"
                print(f"  {key}: measured={r['measured']} true={r['true']} -> {verdict}")

    # сводка по классу "пропорция" — доля PASS по каждому отношению и по брифу в целом
    for brief in ("light", "hard"):
        all_ratio_results = []
        for row in results[brief]:
            for r in row.get("ratios", {}).values():
                all_ratio_results.append(r["pass"])
        n = len(all_ratio_results)
        k = sum(all_ratio_results)
        print(f"\n{brief}: пропорция PASS {k}/{n}" if n else f"\n{brief}: нет измеренных отношений")

        counts_ok = sum(1 for row in results[brief] if row["count_ok"])
        print(f"{brief}: счёт PASS {counts_ok}/{len(results[brief])}")


if __name__ == "__main__":
    main()
