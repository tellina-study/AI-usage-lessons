#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Замер 6, Путь 4 (issue #383): расчёт цены Amazon Polly Standard на три наших
выпуска — без единого вызова Polly (нет доступа: отдельный аккаунт AWS, не
наш шлюз n8n/OpenRouter). Реальные длины текстов — из `zamery-4/text/`
(тестовые тексты Замера 4: подкаст + аудиокнига) и из полной главы
`sem-12/GLAVA-POLNAYA.md` (источник, который озвучивался в Замере 4) как
прокси объёма «лекции» — финальные тексты Семинара 14 ещё не написаны, это
оценка объёма, не факт, и явно так помечена в выводе.

Цена и правило «только Standard» — прямое чтение (см.
`research/modeli-platnye-api.md` §5.7): `<amazon:breath>`/`<amazon:auto-
breaths>` работают только на Standard TTS, русские голоса Татьяна/Максим —
Standard-only. Лимиты на вызов (3000/100000 символов) — перепроверены прямым
чтением `docs.aws.amazon.com/polly/latest/dg/limits.html` в этом замере
(не взяты по памяти).

Запуск: `python3 path4_polly_raschyot.py` из zamery-6.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
STEND = os.path.normpath(os.path.join(HERE, ".."))
SEM12_CHAPTER = os.path.normpath(os.path.join(STEND, "..", "..", "sem-12", "GLAVA-POLNAYA.md"))
ZAMERY4_TEXT = os.path.join(STEND, "zamery-4", "text")
ZAMERY4_README = os.path.join(STEND, "zamery-4", "README.md")
OUT_JSON = os.path.join(HERE, "out", "path4_polly_raschyot.json")

PRICE_PER_CHAR_STANDARD = 4.00 / 1_000_000  # $4.00 / 1M символов, Polly Standard


def chars_of(*names):
    total = 0
    for n in names:
        total += len(open(os.path.join(ZAMERY4_TEXT, n), encoding="utf-8").read())
    return total


def chapter_prose_chars(path):
    """Проза главы без frontmatter/таблиц/кода/заголовков/markdown-синтаксиса —
    то, что реально читал бы диктор, не markdown-разметка. См. README §4 этого
    замера за разбор, почему так, а не wc -m по сырому файлу."""
    txt = open(path, encoding="utf-8").read()
    parts = txt.split("---\n", 2)
    body = parts[2] if txt.startswith("---\n") and len(parts) >= 3 else txt
    lines, in_code, narration = body.splitlines(), False, []
    for ln in lines:
        s = ln.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not s or s.startswith("|") or re.match(r"^#{1,6}\s", s):
            continue
        narration.append(s)
    prose = " ".join(narration)
    prose = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", prose)
    prose = re.sub(r"[*_`]", "", prose)
    return len(prose)


def main():
    podcast_chars = chars_of("podcast_a_denis_v2.txt", "podcast_b_dmitri_v2.txt")
    audiobook_chars = chars_of("audiobook_ch1.txt", "audiobook_ch2.txt",
                                "audiobook_ch3.txt", "audiobook_ch4.txt")
    lecture_chars = chapter_prose_chars(SEM12_CHAPTER)

    # Реальная скорость речи Piper, измеренная в Замере 4 (zamery-4/README.md
    # §3.2: денис, 4 главы аудиокниги) — не допущение "1000 симв/мин" из
    # research/modeli-platnye-api.md §5.7, а собственное измеренное число.
    audiobook_audio_sec = 203.52 + 227.80 + 127.18 + 93.44
    chars_per_min_measured = (audiobook_chars / audiobook_audio_sec) * 60

    def cost(chars):
        return round(chars * PRICE_PER_CHAR_STANDARD, 4)

    releases = {
        "подкаст (2 голоса, zamery-4/text/podcast_*_v2.txt)": podcast_chars,
        "аудиокнига (zamery-4/text/audiobook_ch1-4.txt)": audiobook_chars,
        "лекция (вся глава sem-12/GLAVA-POLNAYA.md, проза — ПРОКСИ объёма, "
        "не финальный текст Семинара 14)": lecture_chars,
    }

    out = {
        "_comment": "См. docstring path4_polly_raschyot.py — расчёт без вызова Polly.",
        "цена_за_символ_usd": PRICE_PER_CHAR_STANDARD,
        "источник_цены": "aws.amazon.com/polly/pricing/, Standard tier",
        "почему_standard_а_не_neural": (
            "<amazon:breath>/<amazon:auto-breaths> — только Standard TTS; "
            "русские Татьяна/Максим — Standard-only (research/modeli-platnye-api.md §5.7)"
        ),
        "скорость_речи_измеренная": {
            "символов": audiobook_chars, "аудио_с": round(audiobook_audio_sec, 2),
            "символов_в_минуту": round(chars_per_min_measured, 1),
            "источник": "zamery-4/README.md §3.2 (Piper denis) — наше измерение, не допущение",
            "оговорка": "скорость диктора Piper, не Polly — порядковый ориентир времени звучания",
        },
        "допущение_из_research_modeli_platnye_api_симв_мин": 1000,
        "по_выпускам": {},
    }
    total = 0.0
    for name, chars in releases.items():
        c = cost(chars)
        total += c
        out["по_выпускам"][name] = {
            "символов": chars, "цена_usd": c,
            "минут_при_измеренной_скорости_piper": round(chars / chars_per_min_measured, 2),
            "минут_при_допущении_1000_симв_мин": round(chars / 1000, 2),
        }
    out["итого_usd_все_три_выпуска"] = round(total, 4)
    out["итого_символов_все_три_выпуска"] = podcast_chars + audiobook_chars + lecture_chars
    out["доступ"] = {
        "через_наш_шлюз": "НЕТ — Polly не в каталоге OpenRouter /api/v1/models, не агрегируется шлюзом",
        "что_нужно": [
            "отдельная учётная запись AWS (не n8n.lessons.tellian.io)",
            "IAM-право polly:SynthesizeSpeech + polly:StartSpeechSynthesisTask (для длинных текстов)",
            "способ оплаты, привязанный к AWS-аккаунту — отдельный от n8n/OpenRouter",
        ],
        "лимит_на_вызов": (
            "Прямое чтение docs.aws.amazon.com/polly/latest/dg/limits.html (13.12.2026): "
            "синхронный SynthesizeSpeech — до 3000 billed characters (6000 total, SSML не "
            "считается billed); асинхронный StartSpeechSynthesisTask — до 100 000 billed "
            "characters (200 000 total). Лекция (" + str(lecture_chars) + " симв.) превышает "
            "ДАЖЕ асинхронный лимит — нужно минимум 2 задачи; подкаст и аудиокнига влезают в "
            "один асинхронный вызов, но не в синхронный."
        ),
    }
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    json.dump(out, open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
