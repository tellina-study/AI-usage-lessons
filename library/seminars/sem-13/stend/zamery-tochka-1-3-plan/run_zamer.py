"""Семинар 13, Блок 1, Такт 1.3 — НОВЫЙ замер «помогает ли передать план КАРТИНКОЙ, кроме
промта» (issue #361, вопрос владельца курса дословно).

База, с которой сравниваем (НЕ перепрогоняется здесь): `../zamery-tochka-1-3/` — трудное ТЗ
текстом, без картинки, `POST /api/v1/chat/completions`, 8 рендеров, 0 из 8 точно по счёту и
структуре.

Рычаг этого замера ровно один: тот же трудный ТЗ ПЛЮС план помещения картинкой на входе.
Два варианта референса на одном промте и одном эндпоинте:
  - `podpisi` — `../zamery-tochka-1-3/blueprint.png` как есть (план С подписями, заголовком,
    номерами 1–12 и легендой — честный «что у Ольги под рукой»);
  - `chistyy` — `blueprint-chistyy.png` (та же геометрия, ноль слов и цифр, см.
    `make_blueprint_clean.py`).

КОНФАУНД ЭНДПОИНТА — почему здесь есть режим `--proba`. База шла через
`/api/v1/chat/completions`; `input_references` задокументирован на `/api/v1/images`
(`../zamery-tochka-2-1/images_api.py`). Сравнивать прогон на одном эндпоинте с базой на
другом нельзя: разница может быть от эндпоинта, а не от плана. Поэтому сначала ОДИН пробный
вызов выясняет, принимает ли chat/completions картинку частью `content` и отдаёт ли
изображение на выходе:
  - принимает  -> весь замер идёт на chat/completions, он напрямую сопоставим с базой,
                  отдельный контроль не нужен;
  - не принимает -> замер идёт на `/api/v1/images` с `input_references`, И на том же
                  эндпоинте обязательно прогоняется контроль «текст без картинки»
                  (иначе сравнение с базой не читается).
Какой путь выбран и почему — первый раздел README, с сырым откликом пробного вызова.

Запуск:
    source /home/harness/.n8n-lab-credentials
    python3 run_zamer.py --proba          # 1 вызов, решает эндпоинт
    python3 run_zamer.py --run chat       # замер на chat/completions (18 вызовов)
    python3 run_zamer.py --run images     # замер на /api/v1/images (+ контроль, 27 вызовов)

Идемпотентен: `raw/log.json`, выполненные теги пропускаются при повторном запуске.
Бюджетный потолок $3.00 на ВЕСЬ замер (включая пробный вызов) проверяется ПЕРЕД каждым
вызовом — при достижении скрипт останавливается ДО вызова и печатает, что не состоялось.
"""
import base64
import json
import sys
import time
from pathlib import Path

from harness_call import call_raw

HERE = Path(__file__).parent
RAW_JSON_DIR = HERE / "raw" / "json"
RAW_RENDERS_DIR = HERE / "raw" / "renders"
RAW_JSON_DIR.mkdir(parents=True, exist_ok=True)
RAW_RENDERS_DIR.mkdir(parents=True, exist_ok=True)
LOG_PATH = HERE / "raw" / "log.json"

BUDGET_CEILING = 3.00  # на весь замер, включая пробный вызов (задание такта)

CHAT_URL = "https://openrouter.ai/api/v1/chat/completions"
IMAGES_URL = "https://openrouter.ai/api/v1/images"

MODELS = [
    "google/gemini-3-pro-image",
    "google/gemini-3.1-flash-image",
    "openai/gpt-5.4-image-2",
]

REFERENCES = {
    "podpisi": HERE.parent / "zamery-tochka-1-3" / "blueprint.png",
    "chistyy": HERE / "blueprint-chistyy.png",
}

# --- ТЗ и промты: PROMPT_HARD дословно скопирован из ../zamery-tochka-1-3/gen_images.py ---
TZ_HARD = (
    "Четыре ряда по три стола (12 столов), экран на левой стене, два окна справа, "
    "проектор под потолком, проход посередине."
)
PROMPT_HARD = (
    "Нарисуй реалистичную фотографию интерьера учебной аудитории по этому техническому "
    f"заданию (ТЗ): {TZ_HARD} Строго соблюди все перечисленные количества и расположения "
    "предметов — это ТЗ на закупку и переоборудование, по которому согласуют мебель. "
    "Общий стиль — современная университетская аудитория, дневной свет, нейтральные тона, "
    "вид от входа. Выведи только изображение."
)

# Единственная добавленная строка — «помогающая формулировка», которую зал унесёт с занятия.
# Дословно одна и та же во всех вызовах обоих вариантов референса, не меняется между ними.
STROKA_PRO_PLAN = (
    "К заданию приложен план помещения — вид сверху, нарисованный схемой: столы "
    "прямоугольниками, экран и окна у стен. Это раскладка, которой нужно следовать "
    "буквально: столько же столов, той же структурой рядов, экран и окна на тех же стенах. "
    "План не перерисовывай и не показывай на кадре — нарисуй фотографию помещения, "
    "собранного по этому плану."
)

PROMPT_PLAN = PROMPT_HARD + " " + STROKA_PRO_PLAN


def safe_model_name(model):
    return model.replace("/", "_").replace(".", "")


def data_url(path):
    return "data:image/png;base64," + base64.b64encode(Path(path).read_bytes()).decode()


# --------------------------------------------------------------------------- вызовы

def body_chat(model, prompt, image_path=None):
    if image_path is None:
        content = prompt
    else:
        content = [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": data_url(image_path)}},
        ]
    return {"model": model, "messages": [{"role": "user", "content": content}],
            "usage": {"include": True}}


def body_images(model, prompt, image_path=None):
    body = {"model": model, "prompt": prompt, "response_format": "b64_json"}
    if image_path is not None:
        body["input_references"] = [
            {"type": "image_url", "image_url": {"url": data_url(image_path)}}
        ]
    return body


def extract_png(resp, endpoint):
    """Возвращает (png_bytes | None, причина_если_None). Форму ответа не угадываем:
    chat/completions кладёт картинку в choices[0].message.images[0].image_url.url,
    /api/v1/images — в data[0].b64_json (обе формы установлены прямым чтением ответа)."""
    if not isinstance(resp, dict):
        return None, {"нет_json": str(resp)[:500]}
    if endpoint == "chat":
        try:
            url = resp["choices"][0]["message"]["images"][0]["image_url"]["url"]
            return base64.b64decode(url.split(",", 1)[1]), None
        except Exception:
            try:
                txt = resp["choices"][0]["message"].get("content")
            except Exception:
                txt = None
            return None, {"error": resp.get("error"), "text_instead_of_image": str(txt)[:800]}
    try:
        return base64.b64decode(resp["data"][0]["b64_json"]), None
    except Exception:
        return None, {"error": resp.get("error"), "shape": json.dumps(resp, ensure_ascii=False)[:800]}


# --------------------------------------------------------------------------- лог/бюджет

def load_log():
    return json.load(open(LOG_PATH, encoding="utf-8")) if LOG_PATH.exists() else {}


def save_log(log):
    json.dump(log, open(LOG_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def current_total(log):
    return sum(v.get("cost") or 0 for v in log.values())


def run_tag(tag, model, prompt, image_path, endpoint, log, meta):
    if tag in log and log[tag].get("ok"):
        print(f"=== {tag} === (уже есть, cost={log[tag].get('cost')}, пропуск)")
        return log, True
    total = current_total(log)
    if total >= BUDGET_CEILING:
        print(f"СТОП: потрачено ${total:.4f} >= потолка ${BUDGET_CEILING:.2f} — "
              f"НЕ начинаю {tag}")
        return log, False
    url = CHAT_URL if endpoint == "chat" else IMAGES_URL
    body = (body_chat if endpoint == "chat" else body_images)(model, prompt, image_path)
    print(f"=== {tag} === (модель={model}, эндпоинт={endpoint}, "
          f"референс={Path(image_path).name if image_path else 'НЕТ'}; "
          f"потрачено ${total:.4f})", flush=True)
    t0 = time.time()
    try:
        r = call_raw(url, body, timeout=180)
    except Exception as exc:
        print(f"  ОШИБКА вызова: {exc}")
        log[tag] = dict(meta, model=model, endpoint=endpoint, error=str(exc), ok=False)
        save_log(log)
        return log, True
    resp = r["response"] or {}
    with open(RAW_JSON_DIR / f"{tag}.json", "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    cost = (resp.get("usage") or {}).get("cost")
    entry = dict(meta, model=model, endpoint=endpoint, cost=cost,
                 wall_s=round(time.time() - t0, 2), exec_id=r.get("exec_id"))
    png, why = extract_png(resp, endpoint)
    if png:
        out = RAW_RENDERS_DIR / f"{tag}.png"
        out.write_bytes(png)
        entry.update(ok=True, path=str(out.relative_to(HERE)), n_bytes=len(png))
        print(f"  OK -> {out.name} ({len(png)} байт), cost={cost}")
    else:
        entry.update(ok=False, refusal_or_error=why)
        print(f"  БЕЗ КАРТИНКИ (отказ/ошибка/не тот формат): {str(why)[:400]}")
    log[tag] = entry
    save_log(log)
    time.sleep(1.0)
    return log, True


# --------------------------------------------------------------------------- режимы

def podobrat(tag, exec_id):
    """Подобрать результат вызова, который УЖЕ ПРОШЁЛ и УЖЕ оплачен, но чей результат
    поллинг не забрал (см. `harness_call._trebovat_dostupy` — доступы не доехали до питона).
    Читает исполнение n8n по его id и достаёт ровно тот же ответ, что забрал бы поллинг.
    Это НЕ подделка картинки: изображение берётся из записи реального вызова на стенде,
    никакой локальной дорисовки нет, и в логе клетка помечена `podobrano_po_exec`."""
    import harness_call as hc
    log = load_log()
    ex = hc.get_execution(exec_id)
    rd = ex.get("data", {}).get("resultData", {}).get("runData", {})
    entry = rd["OpenRouter raw"][0]
    resp = entry["data"]["main"][0][0]["json"]
    r = {"exec_id": exec_id, "node_ms": entry.get("executionTime"), "wall_s": None,
         "response": resp, "status": ex.get("status"), "podobrano_po_exec": True}
    with open(RAW_JSON_DIR / f"{tag}.json", "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=2)
    cost = (resp.get("usage") or {}).get("cost")
    png, why = extract_png(resp, "chat")
    meta = log.get(tag, {})
    meta.update({"cost": cost, "exec_id": exec_id, "node_ms": entry.get("executionTime"),
                 "podobrano_po_exec": True,
                 "primechanie": "вызов прошёл и оплачен; поллинг не забрал результат "
                                "(доступы не доехали до питона), результат подобран из "
                                "записи исполнения n8n"})
    if png:
        out = RAW_RENDERS_DIR / f"{tag}.png"
        out.write_bytes(png)
        meta.update(ok=True, path=str(out.relative_to(HERE)), n_bytes=len(png))
        meta.pop("refusal_or_error", None)
        print(f"подобрано {tag}: {out.name} ({len(png)} байт), cost={cost}")
    else:
        meta.update(ok=False, refusal_or_error=why)
        print(f"подобрано {tag}: картинки в ответе нет — {str(why)[:300]}")
    log[tag] = meta
    save_log(log)


def proba():
    """Один вызов: принимает ли chat/completions картинку частью content и отдаёт ли
    изображение. Модель — самая дешёвая из тройки ($0.067/вызов по базовому замеру)."""
    log = load_log()
    run_tag("proba-chat-s-kartinkoy", "google/gemini-3.1-flash-image", PROMPT_PLAN,
            REFERENCES["podpisi"], "chat", log,
            {"arm": "proba", "variant": "podpisi", "rep": 0})
    print("\nСырой отклик целиком: raw/json/proba-chat-s-kartinkoy.json")


def zamer(endpoint):
    log = load_log()
    arms = ["podpisi", "chistyy"] + (["control"] if endpoint == "images" else [])
    skipped = []
    for rep in (1, 2, 3):
        for arm in arms:
            for model in MODELS:
                tag = f"{arm}-{safe_model_name(model)}-run{rep}"
                prompt = PROMPT_HARD if arm == "control" else PROMPT_PLAN
                ref = None if arm == "control" else REFERENCES[arm]
                log, went_on = run_tag(tag, model, prompt, ref, endpoint, log,
                                       {"arm": arm, "variant": arm, "rep": rep})
                if not went_on:
                    skipped.append(tag)
    if skipped:
        print(f"\nНЕ СОСТОЯЛОСЬ (бюджетный потолок), {len(skipped)} вызовов:")
        for t in skipped:
            print("  -", t)
    print(f"\nИтого потрачено: ${current_total(load_log()):.4f} из потолка "
          f"${BUDGET_CEILING:.2f}")


if __name__ == "__main__":
    if "--podobrat" in sys.argv:
        i = sys.argv.index("--podobrat")
        podobrat(sys.argv[i + 1], int(sys.argv[i + 2]))
    elif "--proba" in sys.argv:
        proba()
    elif "--run" in sys.argv:
        ep = sys.argv[sys.argv.index("--run") + 1]
        assert ep in ("chat", "images"), "эндпоинт: chat | images"
        zamer(ep)
    else:
        print(__doc__)
