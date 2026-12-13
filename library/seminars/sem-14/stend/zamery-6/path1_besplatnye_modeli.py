#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 6, Путь 1 (issue #383): три бесплатные модели озвучки каталога шлюза
(`fish-audio/s3-pro:free`, `fish-audio/s2.1-pro-free:free`,
`heygen/heygen-voice-1-turbo:free`) на одном и том же русском тексте, с
разными вариантами разметки придыхания — проверяем, принимают ли они её вообще
и слышно ли какой-то вдох, и считаем числом, насколько речь живее ровной
Silero на том же тексте.

Доступ к шлюзу — тем же путём, что `zamery-1/out/besplatnye_shlyuz/probe.py`:
форма `s10-raw-openrouter` в n8n (ключ OpenRouter лежит в n8n, не у нас),
`harness_call.call_raw` + логин по кукам из `zamery-1/run_gateway.py`.
Credentials берутся из окружения (`set -a; . /home/harness/.n8n-lab-credentials;
set +a` перед запуском) — не печатаются.

Запуск: `python3 path1_besplatnye_modeli.py` из этого каталога (zamery-6).
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
STEND = os.path.normpath(os.path.join(HERE, ".."))
Z1 = os.path.join(STEND, "zamery-1")
SHLUZ = os.path.join(STEND, "shluz")
sys.path.insert(0, SHLUZ)
sys.path.insert(0, HERE)
import harness_call as hc  # noqa: E402
import metrics  # noqa: E402

OUTDIR = os.path.join(HERE, "out", "path1_besplatnye")
os.makedirs(OUTDIR, exist_ok=True)
OUT_JSON = os.path.join(HERE, "out", "path1_besplatnye_modeli.json")
URL = "https://openrouter.ai/api/v1/audio/speech"

MODELS = ["fish-audio/s3-pro:free", "fish-audio/s2.1-pro-free:free",
          "heygen/heygen-voice-1-turbo:free"]
# heygen отказал на response_format=mp3 ("Supported: pcm") — измерено прямым
# вызовом (ошибка 400, код приведён в README), отдельный формат для этой модели.
PCM_MODELS = {"heygen/heygen-voice-1-turbo:free"}
# heygen:free отказал на voice="alloy" ("Voice not found") — измерено прямым
# вызовом; supported_voices из каталога /api/v1/models для бесплатной модели
# ограничены 10 именами (не те же, что у платной версии), "nadine" среди них.
VOICE_BY_MODEL = {"heygen/heygen-voice-1-turbo:free": "nadine"}

# Один и тот же смысл фразы, пять состояний разметки придыхания —
# вставлена перед второй фразой, там, где по смыслу персонаж переводит дух.
VARIANTS = {
    "a_bez_razmetki": "Он остановился у двери и прислушался. Здесь кто-нибудь есть?",
    "b_skobki_ru": "Он остановился у двери и прислушался. [вздох] Здесь кто-нибудь есть?",
    "c_skobki_en": "Он остановился у двери и прислушался. [sighs] Здесь кто-нибудь есть?",
    "d_ugl_skobki": "Он остановился у двери и прислушался. <sigh> Здесь кто-нибудь есть?",
    "e_mnogotochie": "Он остановился у двери и прислушался... Здесь кто-нибудь есть?",
}


def login():
    src = open(os.path.join(Z1, "run_gateway.py")).read().split("def main()")[0]
    ns = {"__file__": os.path.join(Z1, "run_gateway.py"), "__name__": "path1"}
    exec(compile(src, "run_gateway_part", "exec"), ns)
    cj, opener = ns["login_cookie"]()
    return opener, ns["download_binary"]


def main():
    opener, download_binary = login()
    results = []
    if os.path.exists(OUT_JSON):
        results = json.load(open(OUT_JSON, encoding="utf-8"))
    done = {(r["модель"], r["вариант"]) for r in results if r.get("статус") == "ok"}

    for model in MODELS:
        for vkey, text in VARIANTS.items():
            if (model, vkey) in done:
                print(f"skip (готово): {model} / {vkey}", file=sys.stderr)
                continue
            name = model.replace("/", "_").replace(":", "_") + f"__{vkey}"
            fmt = "pcm" if model in PCM_MODELS else "mp3"
            raw_path = os.path.join(OUTDIR, name + ("." + fmt))
            t0 = time.time()
            voice = VOICE_BY_MODEL.get(model, "alloy")
            r = hc.call_raw(URL, {"model": model, "input": text, "voice": voice,
                                   "response_format": fmt}, timeout=150)
            b, err = download_binary(opener, r["exec_id"])
            wall = round(time.time() - t0, 2)
            rec = {"модель": model, "вариант": vkey, "текст": text, "wall_s": wall,
                   "node_ms": r.get("node_ms"), "response_format": fmt}
            if not b:
                rec["статус"] = "FAIL"
                rec["ошибка"] = str(err) if err else str(r.get("response"))
                print(f"FAIL {model}/{vkey}: {rec['ошибка']}", file=sys.stderr)
                results.append(rec)
                metrics.save_json(OUT_JSON, results)
                continue
            open(raw_path, "wb").write(b)
            wav_path = raw_path.rsplit(".", 1)[0] + ".wav"
            if fmt == "pcm":
                # OpenRouter не документирует параметры raw PCM по умолчанию —
                # измерено прямым подбором (см. README путь 1): 24000 Hz,
                # 16-бит signed little-endian, 1 канал — длительность получившегося
                # файла при этом допущении совпала по порядку с остальными моделями
                # на той же фразе (контроль правдоподобия, не доказательство).
                metrics.run([metrics.FF, "-y", "-f", "s16le", "-ar", "24000", "-ac", "1",
                             "-i", raw_path, wav_path], f"pcm_decode {name}")
            else:
                metrics.to_wav_mono(raw_path, wav_path)
            rec["статус"] = "ok"
            rec["файл_raw"] = os.path.relpath(raw_path, HERE)
            rec["байт"] = len(b)
            rec["длительность_с"] = round(metrics.duration_s(wav_path), 3)
            rec["ebur128"] = metrics.ebur128_lra(wav_path, name)
            rec["f0"] = metrics.f0_stats(wav_path)
            rec["паузы"] = metrics.silencedetect_pauses(wav_path)
            print(f"OK {model}/{vkey}: {rec['длительность_с']}s LRA={rec['ebur128']['LRA_LU']} "
                  f"F0std={rec['f0']['std_f0_hz']}", file=sys.stderr)
            results.append(rec)
            metrics.save_json(OUT_JSON, results)

    print("ГОТОВО:", len(results), "записей", file=sys.stderr)


if __name__ == "__main__":
    main()
