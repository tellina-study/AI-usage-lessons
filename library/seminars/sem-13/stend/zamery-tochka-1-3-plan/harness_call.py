"""Собственная копия низкоуровневого вызова шлюза n8n (не импорт из `zamery-tochka-1-3/` и
не из `zamery-tochka-2-1/` — правило §8.9 канона семинаров: новый стенд не подмешивает свои
сырые вызовы в чужую историю). Механика — байт-в-байт та же, что
`zamery-tochka-1-3/harness_call.py`: form-webhook `s10-raw-openrouter` + поллинг исполнения
через n8n API (`GET /executions/{id}?includeData=true`, заголовок `X-N8N-API-KEY`).

Границу доступов см. `notes/mcp-limitations.md` [#351-5]: ОТПРАВИТЬ задание в вебхук можно
без авторизации, ЗАБРАТЬ результат — только с ключом управляющего API. Имя файла доступов в
этой сессии — `/home/harness/.n8n-lab-credentials` (второе известное имя `~/.n8n-lab.env` в
этом HOME отсутствует; проверены оба, как требует та же запись).
"""
import json, os, time, urllib.parse, urllib.request

API = os.environ.get("N8N_API_URL", "")
KEY = os.environ.get("N8N_API_KEY", "")
HOST = "https://n8n.lessons.tellian.io"


def _trebovat_dostupy():
    """Куплено пробным вызовом этого замера (2026-12-10). Файл доступов
    `/home/harness/.n8n-lab-credentials` задаёт переменные БЕЗ `export`, поэтому
    `source ... && python3 ...` оставляет их переменными ОБОЛОЧКИ, и `os.environ` их не
    видит: `curl "$N8N_API_URL/..."` в той же строке работает (подстановка оболочки), а
    питон получает пустую строку. Дальше `urllib` падает на `unknown url type:
    '/executions/...'`, прежний поллинг глотал это исключение в `except Exception:
    continue` и крутился до таймаута — вызов к модели при этом УЖЕ ПРОШЁЛ и УЖЕ стоил
    денег, а стенд считал его неудавшимся. Запускать так:
        set -a; source /home/harness/.n8n-lab-credentials; set +a; python3 run_zamer.py ...
    """
    if not API or not KEY:
        raise RuntimeError(
            "N8N_API_URL/N8N_API_KEY не видны питону. Файл доступов без `export` — "
            "запускать `set -a; source /home/harness/.n8n-lab-credentials; set +a`, "
            "иначе вызов к модели пройдёт и будет оплачен, а результат забрать не выйдет "
            "(notes/mcp-limitations.md [#351-5]: отправка без доступов проходит, забор — нет)."
        )


def post_form(webhook, fields):
    boundary = "----s10boundary"
    parts = []
    for i, val in enumerate(fields):
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="field-{i}"\r\n\r\n{val}\r\n')
    parts.append(f'--{boundary}--\r\n')
    body = "".join(parts).encode("utf-8")
    req = urllib.request.Request(f"{HOST}/form/{webhook}", data=body, method="POST")
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_execution(exec_id):
    req = urllib.request.Request(f"{API}/executions/{exec_id}?includeData=true",
                                  headers={"X-N8N-API-KEY": KEY})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def call_raw(url, body_dict, node_name="OpenRouter raw", timeout=150, sleep=1.0):
    _trebovat_dostupy()
    t0 = time.time()
    resp = post_form("s10-raw-openrouter", [url, json.dumps(body_dict, ensure_ascii=False)])
    waiting = resp.get("formWaitingUrl", "")
    exec_id = urllib.parse.urlparse(waiting).path.rstrip("/").split("/")[-1]
    deadline = time.time() + timeout
    out, node_ms, status = None, None, None
    last_err, n_err = None, 0
    while time.time() < deadline:
        time.sleep(sleep)
        try:
            ex = get_execution(exec_id)
        except Exception as exc:
            # НЕ молча: копим последнюю ошибку и отдаём её наверх вместе с результатом,
            # иначе «поллинг не нашёл узел» неотличим от «забор результата сломан».
            last_err, n_err = f"{type(exc).__name__}: {exc}", n_err + 1
            continue
        run = ex.get("data", {}).get("resultData", {}).get("runData", {})
        if node_name in run:
            entry = run[node_name][0]
            node_ms = entry.get("executionTime")
            try:
                out = entry["data"]["main"][0][0]["json"]
            except Exception:
                out = {"_no_json": True, "_entry_error": entry.get("error")}
            status = "done"
            break
    return {"exec_id": exec_id, "node_ms": node_ms,
            "wall_s": round(time.time() - t0, 2), "response": out, "status": status,
            "poll_errors": n_err, "poll_last_error": last_err}
