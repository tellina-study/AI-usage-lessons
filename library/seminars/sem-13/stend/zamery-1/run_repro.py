"""Воспроизводимость — §1.2 плана: 2 повторных прогона ОДИНАКОВОГО промта на 3 фамилиях
(1 лёгкая + 2 трудные) на одной модели (выбрана флагман google/gemini-3-pro-image — обзор
Кейса 1 цитирует её как «industry-leading text rendering»; если даже у неё буквы расходятся
между прогонами, это сильная находка). Run #1 для тех же (модель, фамилия) уже есть в
способе A (raw/a-google_gemini-3-pro-image-NN.png) — этот скрипт добавляет run #2 и #3 того
же промта, не трогая run #1."""
import base64
import json
import time

from harness_call import call_raw
from names import COURSE_NAME, DATE, doc_number
from run_a import build_prompt

MODEL = "google/gemini-3-pro-image"
# 1 лёгкая (idx 1) + 2 трудные (idx 11, 12) — те же фамилии, что уже прогнаны в способе A run #1
REPRO_IDX = [
    (1, "easy", "Ivanov A."),
    (11, "hard", "Королёва-Вишневецкая А. С."),
    (12, "hard", "Ёлкина-Прозоровская М. В."),
]


def call_once(model, prompt, timeout=150):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "usage": {"include": True}}
    r = call_raw("https://openrouter.ai/api/v1/chat/completions", body, timeout=timeout)
    resp = r["response"] or {}
    usage = resp.get("usage", {})
    try:
        data_url = resp["choices"][0]["message"]["images"][0]["image_url"]["url"]
    except Exception:
        data_url = None
    return {"wall_s": r["wall_s"], "data_url": data_url, "cost": usage.get("cost")}


def save_data_url(data_url, path):
    header, b64 = data_url.split(",", 1)
    with open(path, "wb") as f:
        f.write(base64.b64decode(b64))


def main():
    log = []
    for idx, bucket, fio in REPRO_IDX:
        number = doc_number(idx)
        prompt = build_prompt(COURSE_NAME, fio, DATE, number)
        for run_no in (2, 3):
            r = call_once(MODEL, prompt)
            entry = {"idx": idx, "bucket": bucket, "fio": fio, "run": run_no, "cost": r["cost"], "wall_s": r["wall_s"]}
            if r["data_url"]:
                path = f"raw/repro-{idx:02d}-run{run_no}.png"
                save_data_url(r["data_url"], path)
                entry["path"] = path
                entry["ok"] = True
            else:
                entry["ok"] = False
            log.append(entry)
            with open("repro-log.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            print(f"repro idx={idx} run={run_no} ok={entry['ok']} cost={r['cost']}")
            time.sleep(1)
    print(f"готово: {len(log)} повторных прогонов")


if __name__ == "__main__":
    main()
