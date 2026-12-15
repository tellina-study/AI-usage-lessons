#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Обратная расшифровка для Замера 5. Запускать ИЗ каталога stend (не zamery-5!) с
HF_HOME=$PWD/whisper/cache HF_HUB_OFFLINE=1, иначе faster-whisper молча качает 484 МБ
заново (notes/mcp-limitations.md [#383-7]). Берёт пути wav в argv, печатает JSON-список
{файл, текст, время_с, язык, вероятность_языка} в stdout.
"""
import json
import sys
import time

from faster_whisper import WhisperModel


def main():
    paths = sys.argv[1:]
    t0 = time.time()
    model = WhisperModel("small", device="cpu", compute_type="int8")
    load_s = time.time() - t0
    results = {"_загрузка_модели_с": round(load_s, 2)}
    for path in paths:
        t1 = time.time()
        segments, info = model.transcribe(path, language="ru", beam_size=5)
        text = " ".join(seg.text.strip() for seg in segments)
        results[path] = {
            "текст": text,
            "расшифровка_с": round(time.time() - t1, 2),
            "язык": info.language,
            "вероятность_языка": round(info.language_probability, 4),
        }
    print(json.dumps(results, ensure_ascii=False))


if __name__ == "__main__":
    main()
