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

Для сравнительного прослушивания на слайде 9 сделаны [нормализованные копии](audio/chameleon/roles/normalized/) с одинаковым RMS −20 dBFS. Исходные ролевые фрагменты сохранены отдельно: их уровни соответствуют производственному миксу и не выровнены.

Происхождение и этапы сборки: [паспорт финального аудио](source/hameleon-metadata.json), [скрипт озвучки Vox](source/build-hameleon-vox.py), [добавление звуков](source/add-sound-layer.py), [прямая ESpeech-версия](source/build-hameleon-espeech.py), [ESpeech с побитными референсами](source/build-hameleon-espeech-reference-v2.py), [двухшаговый гибрид: ESpeech](source/build-hybrid-stage-a-espeech-prompts.py) → [VoxCPM2](source/build-hybrid-stage-b-vox.py).

## Качество голоса и измерения

Новый раунд сравнения: полные составные WAV VoxCPM2, Silero EUGENE и ESpeech включают первые две фразы рассказчика и эмоциональную реплику Очумелова «Я этого так не оставлю. Я покажу вам, как собак распускать!»: [VoxCPM2](audio/comparison/chameleon-opening-emotion-voxcpm2.wav), [Silero](audio/comparison/chameleon-opening-emotion-silero.wav), [ESpeech](audio/comparison/chameleon-opening-emotion-espeech.wav). Порядок реплик и паузы одинаковые, общий RMS нормализован к −20 dBFS. VoxCPM2 и ESpeech используют общий референс рассказчика, Silero — фиксированный EUGENE; это сравнение практических режимов с разными условиями голосовой идентичности.

Три полных варианта одной реплики для исследования инструкции VoxCPM2: [без описания](audio/comparison/voxcpm-prompt-no-description.wav), [короткая инструкция](audio/comparison/voxcpm-prompt-short-description.wav), [полное описание](audio/comparison/voxcpm-prompt-full-description.wav). На всех трёх WAV одна фраза Очумелова; исходный референсный голос не использовался. Для слайда 6 встроены [нормализованные копии](audio/comparison/) с RMS −20 dBFS, чтобы сравнивать интонацию и не принимать разницу громкости за выразительность.

Длинный пример Очумелова собран из трёх рабочих прогонов. Это разные производственные итерации (цельный текст; 15 коротких частей без референса; 5 крупных частей с голосовым референсом), поэтому их не следует трактовать как строго однофакторный эксперимент: [одна инструкция, без голосового референса](audio/chameleon/long/01-ochumelov-long-one-instruction-no-reference.wav), [15 частей без референса](audio/chameleon/long/02-ochumelov-chunks-no-reference.wav), [5 крупных частей с референсом](audio/chameleon/long/03-ochumelov-chunks-with-reference.wav). Это демонстрационные прогоны из scratchpad; условия и ограничения описаны в заметках докладчика.

- [Живой эталон, общественное достояние](audio/comparison/01-live-reference-public-domain.wav), [Silero KSENIYA](audio/comparison/04-silero-kseniya.wav), [Silero EUGENE](audio/comparison/10-silero-eugene.wav), [Piper DENIS](audio/comparison/03-piper-denis.wav), [Piper DMITRI](audio/comparison/09-piper-dmitri.wav).
- Это отдельный набор из четырёх одинаковых фраз для Silero/Piper/некоторых шлюзовых моделей и живого эталона; **это не прямой A/B/C прогон VoxCPM2/Silero/ESpeech**. [Паспорт набора](source/voice-comparison-metadata.json) содержит условия и идентификаторы файлов.
- В сводке измерялись диапазон F0 в полутонах, подъёмы тона, длительность и акустические признаки. Это метрики выразительности/просодии, не единая оценка качества. Примеры: живой эталон — 19,36 полутона, Silero KSENIYA — 11,49, Silero EUGENE — 7,41; у четырёх фраз нет основания обобщать числа на все тексты или модели.

## Обучение и ударение

Сводка обучения, ограничения и компактные первичные таблицы находятся в [пакете свидетельств](../training-evidence.md): [loss первого прогона](source/training/first-run-loss-summary.csv), [loss аудита](source/training/audit-loss-summary.csv) и [результаты контролей синтеза](source/training/controls-results.csv). Сырые многогигабайтные аудиодатасеты и чекпоинты не входят в пакет презентации.

В [папке стресс-проб](audio/stress/) лежит пара Silero v3.1 (`aidar`): «Старый замок стоял на горе» с `+` и без него. В этих файлах знак изменил синтез; это не само по себе оценка правильности произношения. [JSON сравнения хешей](source/stress-pair-comparison.json) сохраняет исходную трактовку.

Полноценные WAV-пары ESpeech для минимального слова «замок» среди найденных результатов отсутствовали; здесь не добавлены файлы с неподтверждённым названием. По ESpeech есть производственные записи всего «Хамелеона», в скрипте размеченные через RUAccent. В пакете есть проверенная пара Silero и обучающие сводки; отдельные результаты ESpeech/VoxCPM2 без точных пар не выдаются за сопоставимый A/B-тест.

## Границы и отсутствующие материалы

- Для сравнения движков теперь есть полные составные WAV Silero, VoxCPM2 и ESpeech на одном порядке реплик. Полной версии всего рассказа «Хамелеон» на Silero в комплекте нет.
- A/B/C-реплика есть на общем тексте, но голосовые условия не одинаковы: VoxCPM2 и ESpeech клонируют референс рассказчика, Silero использует фиксированный голос EUGENE. Не делать из короткой реплики общего рейтинга движков.
- Исходная запись преподавателя хранится вне Git. Синтетический клип по его запросу встроен в PPTX и сохранён как отдельный WAV.
- Первичные таблицы и аудио 60-парного аудита продолжения обучения пока не сведены в устойчивую папку проекта. Опубликованные числа требуют сверки с исходной сессией.

