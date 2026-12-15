#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 9: бесплатные (нулевая цена) модели озвучки каталога шлюза на том же
тексте `frazy.json`. Путь запуска — ровно тот, что уже отработан
`zamery-1/out/besplatnye_shlyuz/probe.py` и `zamery-6/path1_besplatnye_modeli.py`:
форма `s10-raw-openrouter` в n8n, ключ OpenRouter лежит в n8n, не у нас.

ТРИ ПРОГОНА каждого входа — не перестраховка, а прямое следствие Замера 6 §1:
один и тот же вход у `fish-audio/s3-pro:free` дал разброс F0 16,4 против
24,6 Гц. Без собственного шума движка разница между кандидатами неотличима
от разброса одного из них.

Учётные данные берутся из окружения (`set -a; . /home/harness/.n8n-lab-credentials;
set +a` перед запуском), в коде их нет, в выдачу они не попадают.

Запуск: python3 run_shlyuz.py
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
STEND = os.path.normpath(os.path.join(HERE, ".."))
Z1 = os.path.join(STEND, "zamery-1")
sys.path.insert(0, os.path.join(STEND, "shluz"))
sys.path.insert(0, HERE)
import harness_call as hc  # noqa: E402
import metriki  # noqa: E402

FRAZY = json.load(open(os.path.join(HERE, "frazy.json"), encoding="utf-8"))["фразы"]
OUT_RAW = os.path.join(HERE, "out", "shlyuz_raw")
OUT_WAV = os.path.join(HERE, "out", "wav")
OUT_JSON = os.path.join(HERE, "out", "render_shlyuz.json")
os.makedirs(OUT_RAW, exist_ok=True)
os.makedirs(OUT_WAV, exist_ok=True)
URL = "https://openrouter.ai/api/v1/audio/speech"
PROGONOV = 3

# Модели и их рабочие параметры — не угаданы, а взяты из уже измеренного:
# heygen отказывает на mp3 («Supported: pcm») и на voice="alloy"
# («Voice not found»); рабочий голос nadine — zamery-6/README §1.
MODELI = [
    {"id": "fish-audio/s3-pro:free", "golos": "alloy", "fmt": "mp3"},
    {"id": "fish-audio/s2.1-pro-free:free", "golos": "alloy", "fmt": "mp3"},
    {"id": "heygen/heygen-voice-1-turbo:free", "golos": "nadine", "fmt": "pcm"},
]
# PCM: формат не документирован API, подобран контролем правдоподобия
# (24000 Гц / 16 бит LE / моно) — zamery-6/README §1, здесь не перепроверяется.
PCM_SR = 24000


def login():
    src = open(os.path.join(Z1, "run_gateway.py")).read().split("def main()")[0]
    ns = {"__file__": os.path.join(Z1, "run_gateway.py"), "__name__": "zamer9"}
    exec(compile(src, "run_gateway_part", "exec"), ns)
    _cj, opener = ns["login_cookie"]()
    return opener, ns["download_binary"]


def dekodirovat(raw_path, fmt, wav_path):
    ff = metriki.find_ffmpeg()
    if fmt == "pcm":
        cmd = [ff, "-y", "-f", "s16le", "-ar", str(PCM_SR), "-ac", "1",
               "-i", raw_path, wav_path]
    else:
        cmd = [ff, "-y", "-i", raw_path, "-ac", "1", "-ar", "48000", wav_path]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg: {p.stderr[-500:]}")
    return wav_path


def main():
    rezultaty = []
    if os.path.exists(OUT_JSON):
        rezultaty = json.load(open(OUT_JSON, encoding="utf-8"))
    gotovo = {(r["движок"], r["фраза"], r["прогон"]) for r in rezultaty
              if r.get("статус") == "ok"}

    opener, download_binary = login()
    print("логин в шлюз получен", file=sys.stderr)

    for m in MODELI:
        korotko = m["id"].split("/")[-1].replace(":free", "").replace(".", "")
        for fr in FRAZY:
            for progon in range(1, PROGONOV + 1):
                kluch = (m["id"], fr["ключ"], progon)
                if kluch in gotovo:
                    print(f"skip {kluch}", file=sys.stderr)
                    continue
                name = f"shlyuz_{korotko}__{fr['ключ']}__p{progon}"
                raw_path = os.path.join(OUT_RAW, name + "." + m["fmt"])
                wav_path = os.path.join(OUT_WAV, name + ".wav")
                rec = {"движок": m["id"], "голос": m["golos"], "фраза": fr["ключ"],
                       "прогон": progon, "текст": fr["текст"],
                       "response_format": m["fmt"]}
                t0 = time.time()
                try:
                    r = hc.call_raw(URL, {"model": m["id"], "input": fr["текст"],
                                          "voice": m["golos"],
                                          "response_format": m["fmt"]}, timeout=180)
                    b, err = download_binary(opener, r["exec_id"])
                except Exception as e:  # noqa: BLE001
                    b, err, r = None, f"{type(e).__name__}: {e}", {}
                rec["wall_s"] = round(time.time() - t0, 2)
                rec["node_ms"] = r.get("node_ms")
                if not b:
                    rec["статус"] = "FAIL"
                    rec["ошибка"] = str(err) if err else str(r.get("response"))[:400]
                    print(f"FAIL {name}: {rec['ошибка'][:160]}", file=sys.stderr)
                else:
                    open(raw_path, "wb").write(b)
                    try:
                        dekodirovat(raw_path, m["fmt"], wav_path)
                        rec["статус"] = "ok"
                        rec["байт"] = len(b)
                        rec["файл"] = os.path.relpath(wav_path, HERE)
                        rec["sha256_raw"] = metriki.sha256(raw_path)
                        y, sr = metriki.read_wav_mono(wav_path)
                        rec["длительность_с"] = round(len(y) / sr, 3)
                        print(f"OK {name}: {rec['длительность_с']} с", file=sys.stderr)
                    except Exception as e:  # noqa: BLE001
                        rec["статус"] = "FAIL"
                        rec["ошибка"] = f"декодирование: {type(e).__name__}: {e}"
                        print(f"FAIL декод {name}: {e}", file=sys.stderr)
                rezultaty.append(rec)
                metriki.save_json(OUT_JSON, rezultaty)
    ok = sum(1 for r in rezultaty if r.get("статус") == "ok")
    print(f"ГОТОВО: {ok} из {len(rezultaty)} записей успешны", file=sys.stderr)


if __name__ == "__main__":
    main()
