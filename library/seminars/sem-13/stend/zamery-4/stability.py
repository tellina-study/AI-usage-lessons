"""Замер (а) Кейса 4 — устойчивость вердикта между 2 повторных прогонов одного изображения
(судья+режим+пара+вариант). Отдельный проход, не входит в `grade_judges.py`, т.к. считает
другую ось (не обнаружение/ложные тревоги, а совпадение rep1 vs rep2)."""
import json
from collections import defaultdict

from grade_judges import parse_verdict


def main():
    with open("judge-log.jsonl", encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]

    by_key = defaultdict(dict)
    for r in rows:
        key = (r["judge"], r["mode"], r["pair"], r["variant"])
        by_key[key][r["rep"]] = parse_verdict(r["content"])

    stable, unstable = 0, []
    for key, reps in by_key.items():
        if len(reps) == 2 and reps.get(1) is not None and reps.get(2) is not None:
            if reps[1] == reps[2]:
                stable += 1
            else:
                unstable.append((key, reps))

    total = stable + len(unstable)
    print(f"стабильных пар прогонов: {stable}/{total} = {stable/total:.2%}")
    print(f"нестабильных: {len(unstable)}")
    on_correct = sum(1 for (k, _) in unstable if k[3] == "correct")
    print(f"из них на ПРАВИЛЬНЫХ картинках: {on_correct}/{len(unstable)}")
    for k, r in unstable:
        print(" ", k, r)

    with open("stability-report.json", "w", encoding="utf-8") as f:
        json.dump({"stable": stable, "unstable": len(unstable), "total": total,
                    "unstable_on_correct": on_correct,
                    "unstable_cases": [{"judge": k[0], "mode": k[1], "pair": k[2],
                                        "variant": k[3], "rep1": r[1], "rep2": r[2]}
                                       for k, r in unstable]},
                  f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
