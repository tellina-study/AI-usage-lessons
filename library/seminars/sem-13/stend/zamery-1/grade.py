"""Грейдер побуквенного совпадения — Семинар 13, Кейс 1, замер §1.2 плана.

Правило §8.12 (канон замера): читать отказы грейдера глазами. Правило §1.2 плана: грейдер —
ТЫ САМ глазами с переписыванием расходящихся строк; модель-судья как единственный грейдер
ЗАПРЕЩЕНА (это сюжет Кейса 4). Поэтому транскрипция строк (`transcriptions.json`) написана
РУКАМИ — сессия лично открыла каждый PNG способа A (Read-инструмент, зрение) и переписала,
что на нём ФАКТИЧЕСКИ изображено для строки ФИО (главная ось) и, где легко читается, для
остальных трёх строк. Этот скрипт только считает метрики по уже переписанному тексту — он
не смотрит в картинки сам и не заменяет собой человеческое чтение.
"""
import json


def char_accuracy(expected, actual):
    """1 - normalized Levenshtein distance. Та же мера для всех сравнений (С6)."""
    if actual is None:
        return 0.0
    if expected == actual:
        return 1.0
    la, lb = len(expected), len(actual)
    if la == 0 or lb == 0:
        return 0.0
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        cur = [i] + [0] * lb
        for j in range(1, lb + 1):
            cost = 0 if expected[i - 1] == actual[j - 1] else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
        prev = cur
    dist = prev[lb]
    return 1 - dist / max(la, lb)


def grade_transcriptions(path="transcriptions.json"):
    with open(path, encoding="utf-8") as f:
        items = json.load(f)
    rows = []
    for it in items:
        expected = it["fio"]
        actual = it.get("fio_transcribed")
        exact = (actual == expected)
        acc = char_accuracy(expected, actual)
        rows.append({**it, "fio_exact_match": exact, "fio_char_accuracy": round(acc, 4)})
    return rows


def summarize(rows, group_keys=("model", "bucket")):
    from collections import defaultdict
    agg = defaultdict(lambda: {"n": 0, "exact": 0, "char_acc_sum": 0.0})
    for r in rows:
        key = tuple(r[k] for k in group_keys)
        a = agg[key]
        a["n"] += 1
        a["exact"] += int(r["fio_exact_match"])
        a["char_acc_sum"] += r["fio_char_accuracy"]
    out = {}
    for key, a in agg.items():
        out[key] = {
            "n": a["n"],
            "exact_match_rate": round(a["exact"] / a["n"], 4) if a["n"] else None,
            "mean_char_accuracy": round(a["char_acc_sum"] / a["n"], 4) if a["n"] else None,
        }
    return out


if __name__ == "__main__":
    rows = grade_transcriptions()
    with open("graded.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    summary = summarize(rows)
    print(json.dumps({"|".join(k): v for k, v in summary.items()}, ensure_ascii=False, indent=2))
