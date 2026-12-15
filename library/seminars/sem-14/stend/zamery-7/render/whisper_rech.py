#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Обратная расшифровка для рендерера выпуска (Замер 7, issue #383).

Запускать ИЗ каталога stend с `HF_HOME=$PWD/whisper/cache HF_HUB_OFFLINE=1`, иначе
faster-whisper молча перекачивает 484 МБ (notes/mcp-limitations.md [#383-7]).

Предел времени НА КАЖДЫЙ файл (`signal.alarm`) обёрнут вокруг И вызова
`transcribe()`, И обхода возвращённого им генератора — потому что работа идёт
во время обхода, а на вырожденном звуке декодер уходит в repetition-loop и
держит процесс десятками минут без всякой ошибки ([#383-4], измерено: 39+ минут
на 20-секундном файле). Таймаут записывается КАК РЕЗУЛЬТАТ («исход»:
«таймаут»), а не как отсутствие результата.

Берёт пути в argv, печатает последней строкой JSON-словарь путь -> {текст, исход, ...}.
"""
import json
import signal
import sys
import time

from faster_whisper import WhisperModel

PREDEL_NA_FAIL_S = 420


class Taimaut(Exception):
    pass


def _alarm(signum, frame):
    raise Taimaut()


def main():
    paths = sys.argv[1:]
    signal.signal(signal.SIGALRM, _alarm)
    t0 = time.time()
    model = WhisperModel("small", device="cpu", compute_type="int8")
    out = {"_модель": "faster-whisper small, cpu, int8",
           "_загрузка_модели_с": round(time.time() - t0, 2),
           "_предел_времени_на_файл_с": PREDEL_NA_FAIL_S}
    for path in paths:
        t1 = time.time()
        signal.alarm(PREDEL_NA_FAIL_S)
        try:
            segments, info = model.transcribe(path, language="ru", beam_size=5)
            text = " ".join(seg.text.strip() for seg in segments)
            signal.alarm(0)
            out[path] = {"текст": text, "исход": "готово",
                         "расшифровка_с": round(time.time() - t1, 2),
                         "язык": info.language,
                         "вероятность_языка": round(info.language_probability, 4)}
        except Taimaut:
            signal.alarm(0)
            out[path] = {"текст": "", "исход": f"таймаут {PREDEL_NA_FAIL_S} с",
                         "расшифровка_с": round(time.time() - t1, 2),
                         "комментарий": "предел времени на файл, см. notes/mcp-limitations.md [#383-4]"}
        except Exception as exc:  # noqa: BLE001
            signal.alarm(0)
            out[path] = {"текст": "", "исход": f"ошибка: {exc}",
                         "расшифровка_с": round(time.time() - t1, 2)}
        print(f"  asr {path}: {out[path]['исход']} [{out[path]['расшифровка_с']} с]", file=sys.stderr)
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
