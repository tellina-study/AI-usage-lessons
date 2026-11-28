"""Способ C — гибрид: фон генерируется моделью ОДИН РАЗ (без текста), текст накладывается
операцией (здесь — Pillow, см. README про риск §6 узла Edit Image). Семинар 13, Кейс 1,
замер §1.2 плана. Текст совпадает с исходником побуквенно по построению (как в B) — тот же
draw_fields, что использует cert_template.build_b."""
import base64
import json
import time

from cert_template import overlay_c
from harness_call import call_raw
from names import ALL_NAMES, COURSE_NAME, DATE, doc_number

MODELS = [
    "google/gemini-3-pro-image",
    "google/gemini-3.1-flash-image",
    "openai/gpt-5.4-image-2",
]

BG_PROMPT = (
    "Draw ONLY a landscape certificate background/border decoration, approx 1200x800 px, "
    "clean formal academic style (ornate border, laurel wreaths, seal emblem, cream paper "
    "texture). The background must be completely EMPTY in the center — no text, no letters, "
    "no numbers, no words anywhere in the image, not even placeholder text. Just decorative "
    "border and paper texture, ready for text to be added later by another process."
)


def safe_model_name(model):
    return model.replace("/", "_")


def call_once(model, prompt, timeout=150):
    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "usage": {"include": True},
    }
    r = call_raw("https://openrouter.ai/api/v1/chat/completions", body, timeout=timeout)
    resp = r["response"] or {}
    usage = resp.get("usage", {})
    try:
        images = resp["choices"][0]["message"]["images"]
        data_url = images[0]["image_url"]["url"]
    except Exception:
        data_url = None
    return {
        "wall_s": r["wall_s"], "data_url": data_url, "cost": usage.get("cost"),
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
    }


def save_data_url(data_url, path):
    header, b64 = data_url.split(",", 1)
    with open(path, "wb") as f:
        f.write(base64.b64decode(b64))


def main():
    log = []
    for model in MODELS:
        mshort = safe_model_name(model)
        bg_path = f"raw/c-bg-{mshort}.png"
        r = call_once(model, BG_PROMPT)
        bg_entry = {"model": model, "role": "background", "cost": r["cost"],
                    "wall_s": r["wall_s"], "prompt_tokens": r["prompt_tokens"],
                    "completion_tokens": r["completion_tokens"]}
        if r["data_url"]:
            save_data_url(r["data_url"], bg_path)
            bg_entry["path"] = bg_path
            bg_entry["ok"] = True
        else:
            bg_entry["ok"] = False
            print(f"FAIL background {model}: {r}")
        log.append(bg_entry)
        with open("c-log.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(bg_entry, ensure_ascii=False) + "\n")
        print(f"BG  {model} cost={r['cost']} wall={r['wall_s']}s ok={bg_entry['ok']}")

        if not bg_entry["ok"]:
            continue

        t0 = time.time()
        for idx, bucket, fio in ALL_NAMES:
            number = doc_number(idx)
            im = overlay_c(bg_path, COURSE_NAME, fio, DATE, number)
            out_path = f"raw/c-{mshort}-{idx:02d}.png"
            im.save(out_path)
            entry = {
                "model": model, "role": "overlay", "idx": idx, "bucket": bucket, "fio": fio,
                "number": number, "path": out_path, "cost": 0.0,
                "wall_s": round(time.time() - t0, 4), "ok": True,
            }
            log.append(entry)
            with open("c-log.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            t0 = time.time()
    ok_bg = sum(1 for e in log if e.get("role") == "background" and e.get("ok"))
    ok_overlay = sum(1 for e in log if e.get("role") == "overlay")
    print(f"готово: фонов успешно {ok_bg}/3, наложений {ok_overlay}")


if __name__ == "__main__":
    main()
