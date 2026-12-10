"""Восстановление ПЕРВОГО вызова этого замера из журнала n8n (issue #361).

Первый запуск `run_otkaz.py` ушёл с ПУСТЫМИ `N8N_API_URL`/`N8N_API_KEY`:
файл учётных данных задаёт переменные без `export`, поэтому дочерний python их
не получил. Вебхук при этом сработал (адрес шлюза в `harness_call.py` задан
константой, не из окружения) — вызов на OpenRouter РЕАЛЬНО состоялся и деньги
были потрачены, но ответ прочитать было нечем: опрос журнала бил в пустой URL.

Здесь вызов не повторяется, а ВЫНИМАЕТСЯ из журнала n8n (исполнение найдено
поиском по дословному тексту нашего промта с добавленной строкой) и
распаковывается ТЕМ ЖЕ кодом (`images_api._unpack`), что и обычный вызов —
чтобы запись ничем не отличалась по форме от остальных пяти.
"""
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import images_api as iapi  # noqa: E402

EXEC_ID = 14019
TAG = "otkaz-stage3-gemini3pro"
NODE = "OpenRouter raw"

API = os.environ["N8N_API_URL"]
KEY = os.environ["N8N_API_KEY"]

req = urllib.request.Request(f"{API}/executions/{EXEC_ID}?includeData=true",
                             headers={"X-N8N-API-KEY": KEY})
ex = json.load(urllib.request.urlopen(req, timeout=120))
run = ex.get("data", {}).get("resultData", {}).get("runData", {})
assert NODE in run, f"узла {NODE} нет в исполнении {EXEC_ID}: {list(run)}"
entry = run[NODE][0]
out = entry["data"]["main"][0][0]["json"]

res = {"exec_id": str(EXEC_ID), "node_ms": entry.get("executionTime"),
       "wall_s": None, "response": out, "status": "done",
       "_vosstanovleno_iz_zhurnala_n8n": True,
       "_startedAt": ex.get("startedAt"), "_stoppedAt": ex.get("stoppedAt")}
res["_wall_total_s"] = None

path = iapi._save_raw(TAG, res)
png, usage, meta = iapi._unpack(res, TAG, path)

RESULTS_DIR = HERE / "raw" / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
LOG_PATH = HERE / "raw" / "log.json"
log = json.load(open(LOG_PATH)) if LOG_PATH.exists() else {}

rec = {"stage": "stage3", "model": "google/gemini-3-pro-image",
       "cost": meta.get("cost"), "wall_s": None, "got_image": png is not None,
       "raw_json": str(path), "vosstanovlen_iz_zhurnala_n8n": EXEC_ID,
       "node_ms": entry.get("executionTime")}
if png is not None:
    p = RESULTS_DIR / f"{TAG}.png"
    p.write_bytes(png)
    rec["out_path"] = str(p.relative_to(HERE))
    print(f"картинка восстановлена: {len(png)} байт -> {p.name}")
else:
    rec["refusal_raw"] = meta.get("refusal_raw")
    print("КАРТИНКИ НЕТ. refusal_raw (обрезано):")
    print(str(meta.get("refusal_raw"))[:2000])
rec["_ves_otveta_est"] = isinstance(res.get("response"), dict)
log[TAG] = rec
json.dump(log, open(LOG_PATH, "w"), ensure_ascii=False, indent=2)
print("cost =", meta.get("cost"), "| node_ms =", entry.get("executionTime"))
