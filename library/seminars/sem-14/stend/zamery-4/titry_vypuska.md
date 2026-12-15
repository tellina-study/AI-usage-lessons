---
семинар: 14
issue: 383
замер: 4
назначение: >
  Готовый блок атрибуции для публикации подкаста и аудиокниги Замера 4 — собран из
  `zamery-3/proishozhdenie.json` (паспорт слоёв) и из карточек голосов Piper. Кладётся под
  публикацию без повторного поиска источников.
---

# Титры выпуска — Семинар 14, Замер 4

## Голоса (синтетическая речь)

| Голос | Движок | Датасет | Лицензия | Публикуемо |
|---|---|---|---|---|
| `denis` | Piper (`rhasspy/piper-voices`, медиум) | `OHF-Voice/voice-datasets` | **CC0** | да |
| `dmitri` | Piper (`rhasspy/piper-voices`, медиум) | `OHF-Voice/voice-datasets` | **CC0** | да |

Piper сам — MIT (движок синтеза). Голос владельца курса в этом выпуске **не используется** —
решение владельца (дообучение и клонирование голоса для Фазы 0 отложены, issue #383).

## Звуковые слои (джингл, подкладка, разделители)

Источник — `zamery-3/proishozhdenie.json` (прогон Замера 3, issue #383, проверено 2026-12-12).

| Назначение | Файл | Автор | Источник | Лицензия | Ссылка |
|---|---|---|---|---|---|
| Джингл (вступление/закрытие) | `jingle-osnovnoy.ogg` | Savant-fou et Malfidus | Wikimedia Commons | Public Domain (самостоятельная дедикация) | https://commons.wikimedia.org/wiki/File:Jingle_Transition.ogg |
| Музыкальная подкладка (под рассказ) | `podlozhka-osnovnaya-loop.mp3` | goulven | Openverse → Freesound | CC0 1.0 | https://freesound.org/people/goulven/sounds/371277 |
| Звук-разделитель между частями | `razdelitel-1-nudge.ogg` | unknown | Wikimedia Commons | CC0 1.0 | https://commons.wikimedia.org/wiki/File:Nudge.ogg |
| Звук-разделитель закрытия | `razdelitel-3-music-box.ogg` | Unknown author | Wikimedia Commons | CC0 1.0 | https://commons.wikimedia.org/wiki/File:Music_Box.ogg |

Ни один из четырёх слоёв не требует атрибуции по условиям лицензии (CC0/PD) — таблица
приведена для прозрачности происхождения, не потому что лицензия её требует.

## Исходный текст

Текст озвучки — реальный фрагмент главы курса `library/seminars/sem-12/GLAVA-POLNAYA.md`
(Семинар 12, «Теоретическая часть. Файл 1. Вход, счёт и два момента времени», §§1–4),
курс «AI-usage-lessons». Подготовка к озвучке — нормализация RUNorm (числа, латиница), без
изменения содержания; часть табличных данных пересказана прозой для слухового восприятия
(отмечено в `zamery-4/README.md` §«Что было изменено при подготовке текста»).

## Инструменты сборки

| Инструмент | Версия/вариант | Лицензия |
|---|---|---|
| ffmpeg | 7.0.2-static (johnvansickle.com) | GPLv3 |
| Piper | `piper-tts` 1.9.1 (PyPI) | MIT |
| RUNorm | 1.1 (PyPI) | см. `pypi.org/project/runorm` |
| faster-whisper | модель `small` | MIT (CTranslate2) |
| jiwer | Apache 2.0 | — |
| AudioSeal | Meta, MIT (с 2024-04-02, включая веса) | MIT |
| c2patool | 0.29.1 (contentauth/c2patool) | Apache 2.0 / MIT (двойная) |

## Маркировка синтетического содержания

Этот выпуск — синтетическая речь (Piper, два голоса, CC0) поверх звуковых слоёв CC0/PD.
Выпуск публикуется на собственном сайте владельца курса — внешний контролёр площадки
отсутствует, маркировка синтетического звука и это раскрытие — собственное решение
производства, не требование площадки (ARCHITECTURE.md §10 п.4). Числа по надёжности
маркировки — `zamery-4/README.md` §5.
