# Материалы для показа

Сохранённый комплект аудио для подготовки презентации. Исходные материалы найдены в scratchpad Claude и PR #389; важные скрипты и JSON-метаданные скопированы рядом. Контрольные суммы WAV — в [SHA256SUMS](SHA256SUMS).

## «Хамелеон»

| Файл | Длительность | Что это |
|---|---:|---|
| [Финал со звуками](audio/chameleon/01-hameleon-final-with-sfx.wav) | 4:27.69 | Финал VoxCPM2: речь, джинглы и эффекты. Открывающий аудиопример семинара. |
| [Речь без звуков](audio/chameleon/02-hameleon-final-speech-only.wav) | 3:54.79 | Та же речь без звукового оформления. |
| [ESpeech, прямой вариант](audio/chameleon/03-hameleon-espeech-direct.wav) | 2:48.74 | Отдельная переозвучка ESpeech-TTS-1. Это альтернативная производственная версия; не использовать как точное количественное сравнение без сверки полноты текста и сегментации. |
| [ESpeech, побитные референсы](audio/chameleon/04-hameleon-espeech-bit-references.wav) | 4:00.93 | Вариант ESpeech с отдельным голосовым референсом для каждого бита. |
| [Гибрид Vox + ESpeech](audio/chameleon/05-hameleon-vox-espeech-accent-hybrid.wav) | 4:15.20 | Не чистый ESpeech: ESpeech-результат используется как аудио-подсказка, финальная генерация проходит через VoxCPM2. Полезно показывать как отдельный найденный путь, маркировать гибридом. |

Пять отдельных реплик ролей: [рассказчик](audio/chameleon/roles/bit-001-narrator.wav), [Хрюкин](audio/chameleon/roles/bit-005-khryukin.wav), [Елдырин](audio/chameleon/roles/bit-014-eldyrin.wav), [Очумелов](audio/chameleon/roles/bit-024-ochumelov.wav), [голос из толпы](audio/chameleon/roles/bit-038-crowd.wav).

Происхождение и этапы сборки: [паспорт финального аудио](source/hameleon-metadata.json), [скрипт озвучки Vox](source/build-hameleon-vox.py), [добавление звуков](source/add-sound-layer.py), [прямая ESpeech-версия](source/build-hameleon-espeech.py), [ESpeech с побитными референсами](source/build-hameleon-espeech-reference-v2.py), [двухшаговый гибрид: ESpeech](source/build-hybrid-stage-a-espeech-prompts.py) → [VoxCPM2](source/build-hybrid-stage-b-vox.py).

## Качество голоса и измерения

Новый раунд сравнения: полные составные WAV VoxCPM2 и ESpeech включают первые две фразы рассказчика и эмоциональную реплику Очумелова: [VoxCPM2](audio/comparison/chameleon-opening-emotion-voxcpm2.wav), [ESpeech](audio/comparison/chameleon-opening-emotion-espeech.wav). Для VoxCPM2 и ESpeech сохранён общий референс рассказчика. У Silero пока оставлен [старый короткий пример](audio/comparison/silero-eugene-chameleon-question.wav): веса для синтеза точной последовательности отсутствовали локально, загрузка модели не завершилась. Не показывать его как равный тест; перед полноценным сравнением заменить полным Silero WAV на тех же трёх репликах.

Три полных варианта одной реплики для исследования инструкции VoxCPM2: [без описания](audio/comparison/voxcpm-prompt-no-description.wav), [короткая инструкция](audio/comparison/voxcpm-prompt-short-description.wav), [полное описание](audio/comparison/voxcpm-prompt-full-description.wav). На всех трёх WAV одна фраза Очумелова; исходный референсный голос не использовался.

Длинный пример Очумелова собран из трёх рабочих прогонов: [одна инструкция, без голосового референса](audio/chameleon/long/01-ochumelov-long-one-instruction-no-reference.wav), [чанки без референса](audio/chameleon/long/02-ochumelov-chunks-no-reference.wav), [чанки с референсом](audio/chameleon/long/03-ochumelov-chunks-with-reference.wav). Это демонстрационные прогоны из scratchpad; формулировки и ограничения описаны в заметках докладчика.

- [Живой эталон, общественное достояние](audio/comparison/01-live-reference-public-domain.wav), [Silero KSENIYA](audio/comparison/04-silero-kseniya.wav), [Silero EUGENE](audio/comparison/10-silero-eugene.wav), [Piper DENIS](audio/comparison/03-piper-denis.wav), [Piper DMITRI](audio/comparison/09-piper-dmitri.wav).
- Это отдельный набор из четырёх одинаковых фраз для Silero/Piper/некоторых шлюзовых моделей и живого эталона; **это не прямой A/B/C прогон VoxCPM2/Silero/ESpeech**. [Паспорт набора](source/voice-comparison-metadata.json) и [сводка измерений замера 9](../../voxcpm2-lora-stress/docs/DVIZHKI-SRAVNENIE.md).
- В сводке измерялись диапазон F0 в полутонах, подъёмы тона, длительность и акустические признаки. Это метрики выразительности/просодии, не единая оценка качества. Примеры: живой эталон — 19,36 полутона, Silero KSENIYA — 11,49, Silero EUGENE — 7,41; у четырёх фраз нет основания обобщать числа на все тексты или модели.

## Обучение и ударение

Аудио первого LoRA-прогона и его повторной оценки хранится в [результатах первого прогона](../../voxcpm2-lora-stress/results/first-run/README.md) и [аудита](../../voxcpm2-lora-stress/results/audit/README.md). Рабочие выводы и графики должны строиться из этих файлов и CSV.

В [папке стресс-проб](audio/stress/) лежит пара Silero v3.1 (`aidar`): «Старый замок стоял на горе» с `+` и без него. В этих файлах знак изменил синтез; это не само по себе оценка правильности произношения. [JSON сравнения хешей](source/stress-pair-comparison.json) сохраняет исходную трактовку.

Полноценные WAV-пары ESpeech для минимального слова «замок» среди найденных результатов отсутствовали; здесь не добавлены файлы с неподтверждённым названием. По ESpeech есть производственные записи всего «Хамелеона», в скрипте размеченные через RUAccent. VoxCPM2-пробы с ударением и результаты обучения находятся отдельно в [пакете эксперимента](../../voxcpm2-lora-stress/results/first-run/README.md). Свойства `+` и знак ударения описаны в [сравнении движков](../../voxcpm2-lora-stress/docs/DVIZHKI-SRAVNENIE.md); для демонстрации A/B нужно отобрать и прослушать точные соответствующие WAV.

## Границы и отсутствующие материалы

- Полного «Хамелеона», синтезированного Silero, в комплекте нет.
- A/B/C-реплика есть на общем тексте, но голосовые условия не одинаковы: VoxCPM2 и ESpeech клонируют референс рассказчика, Silero использует фиксированный голос EUGENE. Не делать из короткой реплики общего рейтинга движков.
- Исходная запись преподавателя хранится вне Git. Синтетический клип по его запросу встроен в PPTX и сохранён как отдельный WAV.
- Первичные таблицы и аудио 60-парного аудита продолжения обучения пока не сведены в устойчивую папку проекта. Опубликованные числа требуют сверки с исходной сессией.

