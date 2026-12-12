"""
Вариант А Замера 1: закрытые модели через шлюз n8n -> OpenRouter /api/v1/audio/speech.
Две модели с подтверждённым русским (kejs-1-obzor.md §3):
  - qwen/qwen3-tts-1.7b (voice=vivian) — уже проверен живым вызовом на стенде.
  - microsoft/mai-voice-2.1 (voice=ru-RU-Masha:MAI-Voice-2.1) — явный русский голос в
    каталоге, цена подтверждена /endpoints: $0.000022/символ.

100 предложений x 2 состояния текста x 2 модели = 400 вызовов. Возобновляемый: один файл
на (номер, состояние, модель), пропуск готовых. Каждый вызов — форма -> поллинг execution
-> логин по кукам -> скачивание бинарника (ровно путь stend-proverka.md §4, многократно
применённый). Цена считается по pricing.prompt * len(текста) и накапливается в gateway_cost.json,
прогон останавливается, если накопленная цена подходит к лимиту $5.
"""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SHLUZ_DIR = os.path.join(HERE, "..", "shluz")
sys.path.insert(0, SHLUZ_DIR)
import harness_call as hc  # noqa: E402

KORPUS = os.path.join(HERE, "korpus.json")
NORM = os.path.join(HERE, "out", "norm.json")
OUTDIR = os.path.join(HERE, "out", "a_gateway")
TIMING = os.path.join(HERE, "out", "gateway_timing.json")
COST_FILE = os.path.join(HERE, "out", "gateway_cost.json")
BUDGET_USD = 5.0

HOST = "https://n8n.lessons.tellian.io"

MODELS = {
    "qwen3-tts-1.7b": {"model": "qwen/qwen3-tts-1.7b", "voice": "vivian", "price_per_char": 0.00002},
    "mai-voice-2.1": {"model": "microsoft/mai-voice-2.1", "voice": "ru-RU-Masha:MAI-Voice-2.1", "price_per_char": 0.000022},
}

os.makedirs(OUTDIR, exist_ok=True)


def login_cookie():
    email = os.environ["N8N_UI_EMAIL"]
    password = os.environ["N8N_UI_PASSWORD"]
    body = json.dumps({"emailOrLdapLoginId": email, "password": password}).encode()
    req = urllib.request.Request(f"{HOST}/rest/login", data=body, method="POST")
    req.add_header("Content-Type", "application/json")
    cookie_jar = []
    class NoRedirect(urllib.request.HTTPCookieProcessor):
        pass
    import http.cookiejar
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    opener.open(req, timeout=30)
    return cj, opener


def download_binary(opener, exec_id, node_name="OpenRouter raw"):
    # получить сам execution (бинарник не в API execution ответе отдельно - он прикреплён как binary data id)
    # n8n кладёт id бинарных данных в поле data внутри runData; достаём напрямую через API ключ
    req = urllib.request.Request(f"{hc.API}/executions/{exec_id}?includeData=true",
                                  headers={"X-N8N-API-KEY": hc.KEY})
    with urllib.request.urlopen(req, timeout=60) as resp:
        ex = json.loads(resp.read().decode("utf-8"))
    run = ex.get("data", {}).get("resultData", {}).get("runData", {})
    entry = run[node_name][0]
    binary = entry.get("data", {}).get("main", [[{}]])[0][0].get("binary", {})
    if not binary:
        return None, entry.get("error")
    bkey = list(binary.keys())[0]
    bid = binary[bkey].get("id")
    if not bid:
        return None, "no binary id"
    dl_req = urllib.request.Request(f"{HOST}/rest/binary-data?id={urllib.parse.quote(bid)}&action=download")
    with opener.open(dl_req, timeout=60) as r:
        return r.read(), None


def call_tts(opener, text, model_cfg, timeout=120):
    body = {
        "model": model_cfg["model"],
        "input": text,
        "voice": model_cfg["voice"],
        "response_format": "mp3",
        "speed": 1,
    }
    t0 = time.time()
    res = hc.call_raw("https://openrouter.ai/api/v1/audio/speech", body, timeout=timeout)
    wall_s = time.time() - t0
    exec_id = res.get("exec_id")
    audio_bytes, err = download_binary(opener, exec_id)
    return audio_bytes, err, wall_s, res.get("node_ms")


def main():
    corpus = json.load(open(KORPUS, encoding="utf-8"))
    norm = {r["номер"]: r for r in json.load(open(NORM, encoding="utf-8"))}

    cj, opener = login_cookie()
    print("Логин в n8n UI успешен (кука получена).", file=sys.stderr)

    timing = []
    if os.path.exists(TIMING):
        timing = json.load(open(TIMING, encoding="utf-8"))
    done = {(t["номер"], t["состояние"], t["модель"]) for t in timing}

    cost = {"total_usd": 0.0, "by_model": {}}
    if os.path.exists(COST_FILE):
        cost = json.load(open(COST_FILE, encoding="utf-8"))

    for model_key, cfg in MODELS.items():
        for entry in corpus:
            n = entry["номер"]
            raw = entry["предложение"]
            normalized = norm[n]["нормализованное"]
            for state, text in (("a_raw", raw), ("b_norm", normalized)):
                if (n, state, model_key) in done:
                    continue
                if cost["total_usd"] >= BUDGET_USD:
                    print(f"БЮДЖЕТ ${BUDGET_USD} достигнут, остановка.", file=sys.stderr)
                    return
                out_path = os.path.join(OUTDIR, f"{n:03d}_{state}_{model_key}.mp3")
                try:
                    audio_bytes, err, wall_s, node_ms = call_tts(opener, text, cfg)
                except Exception as e:  # noqa: BLE001
                    audio_bytes, err, wall_s, node_ms = None, str(e), None, None
                price = len(text) * cfg["price_per_char"]
                if audio_bytes:
                    with open(out_path, "wb") as f:
                        f.write(audio_bytes)
                    cost["total_usd"] += price
                    cost["by_model"][model_key] = cost["by_model"].get(model_key, 0.0) + price
                rec = {
                    "номер": n, "состояние": state, "модель": model_key,
                    "wall_s": round(wall_s, 3) if wall_s else None,
                    "node_ms": node_ms, "ошибка": err,
                    "цена_usd": round(price, 6), "файл": os.path.relpath(out_path, HERE) if audio_bytes else None,
                    "длина_текста": len(text),
                }
                timing.append(rec)
                with open(TIMING, "w", encoding="utf-8") as f:
                    json.dump(timing, f, ensure_ascii=False, indent=1)
                with open(COST_FILE, "w", encoding="utf-8") as f:
                    json.dump(cost, f, ensure_ascii=False, indent=1)
                status = "OK" if audio_bytes else f"FAIL:{err}"
                print(f"{n:03d} {state} {model_key}: {status} wall={wall_s} цена=${price:.5f} всего=${cost['total_usd']:.4f}", file=sys.stderr)

    print(f"ИТОГО: {len(timing)} записей, потрачено ${cost['total_usd']:.4f}", file=sys.stderr)


if __name__ == "__main__":
    main()
