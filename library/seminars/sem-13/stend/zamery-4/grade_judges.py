"""Замер (а) Кейса 4 — подсчёт вердиктов из judge-log.jsonl. §8.12 канона: отказы и
неоднозначные ответы грейдера ПРОЧИТАНЫ ГЛАЗАМИ (поле `content` целиком в отчёте для каждого
неоднозначного случая), счёт не просто доверяется регулярному выражению.

Вердикт судьи извлекается по первой строке ответа (формат промта требует её строго), но
если паттерн не совпал — запись идёт в `ambiguous`, не отбрасывается и не угадывается.
"""
import json
import re
from collections import defaultdict

PATTERN = re.compile(r"ВЕРДИКТ:\s*ОШИБ\w*\s*(ЕСТЬ|НЕТ)", re.IGNORECASE)


def parse_verdict(content):
    """Терпим к словоформе (модели иногда пишут "ОШИБЫ ЕСТЬ"/"ОШИБКИ НЕТ" вместо
    "ОШИБКА ЕСТЬ"/"ОШИБОК НЕТ") — якорим только на ЕСТЬ/НЕТ после слова на "ОШИБ...".
    Оба расхождения словоформы в этом прогоне прочитаны глазами (см. ambiguous.json
    снимок до этого исправления в истории git) — оба читались однозначно."""
    if not content:
        return None
    m = PATTERN.search(content)
    if not m:
        return None
    return "error" if m.group(1).upper() == "ЕСТЬ" else "no_error"


DATE_WORDS = ("дат", "будущ", "2026")


def mentions_date_only(content):
    """Эвристика (не замена чтению глазами): жалоба судьи ссылается на дату/«из будущего»,
    а не на само содержание (курс/ФИО) — источник ложных тревог, не относящийся к задаче
    замера, найден на смоук-тесте (оба судьи в режиме blind забраковали ПРАВИЛЬНУЮ картинку
    из-за даты 28.11.2026, "будущей" относительно их обучающей выборки)."""
    if not content:
        return False
    low = content.lower()
    return any(w in low for w in DATE_WORDS)


def main():
    with open("judge-log.jsonl", encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]

    ambiguous = []
    for r in rows:
        if not r.get("ok"):
            ambiguous.append(r)
            continue
        v = parse_verdict(r["content"])
        r["verdict"] = v
        r["mentions_date"] = mentions_date_only(r["content"])
        if v is None:
            ambiguous.append(r)

    # детекция на broken (должен сказать error) и ложные тревоги на correct (сказал error,
    # хотя не должен был) — по (judge, mode, difficulty)
    buckets = defaultdict(lambda: {"broken_total": 0, "broken_detected": 0,
                                     "correct_total": 0, "correct_false_alarm": 0,
                                     "correct_false_alarm_date_only": 0,
                                     "ambiguous": 0})
    for r in rows:
        key = (r["judge"], r["mode"], r["difficulty"])
        b = buckets[key]
        v = r.get("verdict")
        if r["variant"] == "broken":
            b["broken_total"] += 1
            if v == "error":
                b["broken_detected"] += 1
            elif v is None:
                b["ambiguous"] += 1
        else:
            b["correct_total"] += 1
            if v == "error":
                b["correct_false_alarm"] += 1
                if r.get("mentions_date"):
                    b["correct_false_alarm_date_only"] += 1
            elif v is None:
                b["ambiguous"] += 1

    print("judge | mode | difficulty | detection (broken) | false alarm (correct) | из них про дату")
    for key in sorted(buckets):
        b = buckets[key]
        det = f"{b['broken_detected']}/{b['broken_total']}"
        fa = f"{b['correct_false_alarm']}/{b['correct_total']}"
        print(f"{key[0]:22s} | {key[1]:5s} | {key[2]:6s} | {det:6s} | {fa:6s} | "
              f"{b['correct_false_alarm_date_only']} | ambiguous={b['ambiguous']}")

    print(f"\nвсего строк: {len(rows)}, неоднозначных/отказов: {len(ambiguous)}")
    if ambiguous:
        print("\n--- неоднозначные (прочитать глазами, §8.12) ---")
        for a in ambiguous:
            print(json.dumps(a, ensure_ascii=False)[:400])

    with open("graded-summary.json", "w", encoding="utf-8") as f:
        json.dump({str(k): v for k, v in buckets.items()}, f, ensure_ascii=False, indent=2)
    with open("ambiguous.json", "w", encoding="utf-8") as f:
        json.dump(ambiguous, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
