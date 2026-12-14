"""
Проверка звуковых вызовов шлюза n8n (Фаза 0 Семинара 14, §9 ARCHITECTURE.md).

Каталог моделей TTS/распознавания — публичный, читается прямым curl без ключа:
  GET https://openrouter.ai/api/v1/audio/speech/models
  GET https://openrouter.ai/api/v1/audio/transcriptions/models

Сам синтез — ОДИН дешёвый настоящий вызов через вебхук стенда `s10-raw-openrouter`
(workflow S4AMVj1hVmcs4fe8, узел «OpenRouter raw», универсален на любой POST URL) —
тот же путь, что зафиксирован в sem-13/stend/zamery-2/README.md §«Форма запроса/ответа
шлюза». Тело запроса — по openapi.json шлюза (/audio/speech, схема SpeechRequest):
{"input": str, "model": str, "voice": str, "response_format": "mp3"|"pcm"|"wav", "speed": float}.
"""
import base64
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
import harness_call as hc

RAW_DIR = Path(__file__).parent / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

SPEECH_URL = "https://openrouter.ai/api/v1/audio/speech"
PHRASE = "В две тысячи двадцать шестом году процесс озвучил главу."


def main():
    body = {
        "model": "qwen/qwen3-tts-1.7b",
        "input": PHRASE,
        "voice": "vivian",
        "response_format": "mp3",
        "speed": 1,
    }
    t0 = time.time()
    res = hc.call_raw(SPEECH_URL, body, timeout=120)
    res["_wall_total_s"] = round(time.time() - t0, 2)
    with open(RAW_DIR / "speech-probe.json", "w", encoding="utf-8") as f:
        # не пишем b64 аудио целиком в лог в полном объёме не нужно - но пишем как есть,
        # отдельно распакуем в файл
        safe = dict(res)
        resp = safe.get("response")
        f.write(json.dumps(safe, ensure_ascii=False, indent=2)[:20000])

    resp = res.get("response")
    print("status:", res.get("status"), "wall_s:", res.get("_wall_total_s"), "node_ms:", res.get("node_ms"))
    if not isinstance(resp, dict):
        print("НЕОЖИДАННЫЙ ОТВЕТ:", json.dumps(res, ensure_ascii=False)[:2000])
        return
    # Ищем аудио в разных возможных полях формы ответа
    audio_b64 = None
    media_type = None
    usage = resp.get("usage", {})
    if "data" in resp and isinstance(resp["data"], list) and resp["data"]:
        entry = resp["data"][0]
        audio_b64 = entry.get("b64_json") or entry.get("audio")
        media_type = entry.get("media_type")
    elif "audio" in resp:
        audio_b64 = resp["audio"]
    print("usage:", usage)
    print("media_type:", media_type)
    print("top-level keys:", list(resp.keys()))
    if audio_b64:
        audio_bytes = base64.b64decode(audio_b64)
        out_path = RAW_DIR / "speech-probe.mp3"
        with open(out_path, "wb") as f:
            f.write(audio_bytes)
        print("ЗАПИСАН АУДИО-ФАЙЛ:", out_path, len(audio_bytes), "байт")
    else:
        print("НЕТ АУДИО В ОТВЕТЕ. Полный response:", json.dumps(resp, ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main()
