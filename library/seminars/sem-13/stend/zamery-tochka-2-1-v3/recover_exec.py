"""Спасение уже ОПЛАЧЕННОГО вызова из записи выполнения n8n.

Зачем: первый вызов версии 3 (`gemini3pro-python`, exec 14016) прошёл на шлюзе успешно и
стоил $0,14039, но `run_v3.py` записал его как ошибку — переменные окружения стенда не были
экспортированы в дочерний процесс, `harness_call.get_execution` падал внутри опросного цикла
(`except Exception: continue`, молча), и опрос 150 с не увидел узел. Картинка при этом лежала
в записи выполнения.

Этот скрипт достаёт её оттуда, а не перевызывает модель: платить второй раз за уже оплаченное
не нужно, а подставлять заглушку нельзя (no-mock-fallbacks). Картинка настоящая, из того же
вызова, с тем же промтом; `recovered_from_exec` в логе помечает это явно.
"""
import json
import base64
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import harness_call as hc  # noqa: E402
import scenes_v3 as s3  # noqa: E402

exec_id, model_short, sujet_id = sys.argv[1], sys.argv[2], sys.argv[3]
tag = f"{model_short}-{sujet_id}"
LOG_PATH = HERE / "v3-log.json"
results = json.load(open(LOG_PATH)) if LOG_PATH.exists() else {}

ex = hc.get_execution(exec_id)
run = ex["data"]["resultData"]["runData"]
entry = run["OpenRouter raw"][0]
resp = entry["data"]["main"][0][0]["json"]

# Сырой отклик — на диск целиком, как для обычного вызова (b64 вырезан: 1,6 МБ в JSON).
raw = {"exec_id": exec_id, "node_ms": entry.get("executionTime"), "wall_s": None,
       "status": "recovered", "response": {k: v for k, v in resp.items() if k != "data"},
       "_recovered": True,
       "_data_meta": [{"media_type": d.get("media_type"), "b64_len": len(d.get("b64_json") or "")}
                      for d in resp["data"]]}
with open(HERE / "raw" / "json" / f"v3-{tag}.json", "w", encoding="utf-8") as f:
    json.dump(raw, f, ensure_ascii=False, indent=2)

png = base64.b64decode(resp["data"][0]["b64_json"])
out_path = HERE / "final" / f"v3-{model_short}-{sujet_id}.png"
out_path.write_bytes(png)

sujet_name = s3.SUJETS[sujet_id]
results[tag] = {
    "kind": "v3", "sujet_id": sujet_id, "sujet_name": sujet_name,
    "model": s3.MODELS[model_short], "model_short": model_short,
    "cost": resp["usage"]["cost"], "wall_s": round(entry.get("executionTime", 0) / 1000, 2),
    "prompt": s3.build_v3_prompt(sujet_name),
    "output_file": str(out_path.relative_to(HERE)),
    "recovered_from_exec": exec_id,
    "recovery_note": "вызов прошёл и был оплачён; run_v3.py записал ошибку из-за "
                     "неэкспортированных переменных окружения стенда — картинка взята из "
                     "записи выполнения, модель не перевызывалась",
}
with open(LOG_PATH, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print(f"спасено: {out_path.name} ({len(png)} байт), cost=${resp['usage']['cost']}")
