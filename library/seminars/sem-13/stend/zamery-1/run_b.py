"""Способ B — вёрстка без модели, по всем 20 фамилиям. Детерминировано, 0 вызовов модели,
0 рублей. Семинар 13, Кейс 1, замер §1.2 плана."""
import json
import time

from cert_template import build_b
from names import ALL_NAMES, COURSE_NAME, DATE, doc_number

log = []
for idx, bucket, fio in ALL_NAMES:
    t0 = time.time()
    number = doc_number(idx)
    im = build_b(COURSE_NAME, fio, DATE, number)
    path = f"raw/b-{idx:02d}.png"
    im.save(path)
    log.append({
        "idx": idx, "bucket": bucket, "fio": fio, "number": number,
        "path": path, "wall_s": round(time.time() - t0, 4), "cost": 0.0,
    })

with open("b-log.json", "w", encoding="utf-8") as f:
    json.dump(log, f, ensure_ascii=False, indent=2)

print(f"готово: {len(log)} изображений способа B")
