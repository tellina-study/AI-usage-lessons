"""Замер такта 1.2 — предметный кадр мерч-набора. Семинар 13, issue #361.

Настоящие вызовы вебхука s10-raw-openrouter — никаких заглушек (no-mock-fallbacks).
3 модели x 3 повтора x 2 брифа = 18 вызовов.
"""
import base64
import json
import sys
import time

from harness_call import call_raw
from briefs import MODELS, BRIEFS, REPEATS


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
        "exec_id": r["exec_id"], "wall_s": r["wall_s"], "node_ms": r["node_ms"],
        "data_url": data_url, "cost": usage.get("cost"),
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
        "raw_error": resp.get("error"),
        "finish_reason": (resp.get("choices") or [{}])[0].get("finish_reason") if resp.get("choices") else None,
    }


def save_data_url(data_url, path):
    header, b64 = data_url.split(",", 1)
    with open(path, "wb") as f:
        f.write(base64.b64decode(b64))


def main():
    only_model = sys.argv[1] if len(sys.argv) > 1 else None
    only_brief = sys.argv[2] if len(sys.argv) > 2 else None
    log_path = "run-log.jsonl"
    models = [only_model] if only_model else MODELS
    briefs = {only_brief: BRIEFS[only_brief]} if only_brief else BRIEFS
    log = []
    for brief_name, prompt in briefs.items():
        for model in models:
            mshort = safe_model_name(model)
            for rep in range(1, REPEATS + 1):
                fname = f"{brief_name}_{mshort}_rep{rep}.png"
                path = f"raw/{fname}"
                print(f"=== {brief_name} / {model} / rep {rep} -> {fname}", flush=True)
                t0 = time.time()
                try:
                    out = call_once(model, prompt)
                except Exception as e:
                    out = {"raw_error": str(e), "data_url": None}
                entry = {
                    "brief": brief_name, "model": model, "rep": rep, "file": fname,
                    "wall_s": out.get("wall_s"), "node_ms": out.get("node_ms"),
                    "cost": out.get("cost"), "prompt_tokens": out.get("prompt_tokens"),
                    "completion_tokens": out.get("completion_tokens"),
                    "raw_error": out.get("raw_error"), "finish_reason": out.get("finish_reason"),
                    "has_image": bool(out.get("data_url")),
                }
                if out.get("data_url"):
                    save_data_url(out["data_url"], path)
                else:
                    print(f"    NO IMAGE: {out.get('raw_error')}", flush=True)
                log.append(entry)
                with open(log_path, "a") as f:
                    f.write(json.dumps(entry, ensure_ascii=False) + "\n")
                print(f"    done in {time.time()-t0:.1f}s, cost={out.get('cost')}", flush=True)
    print(f"\nTotal calls: {len(log)}, images saved: {sum(1 for e in log if e['has_image'])}")


if __name__ == "__main__":
    main()
