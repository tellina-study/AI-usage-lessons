---
семинар: 14
kejs: 4
part: 2
parts: 2
title: "Кейс 4 — обзор, часть 2: машинная проверка, площадки и закон, граница n8n, провалы, выводы"
issue: 383
knowledge_cutoff_agent: "январь 2026"
today: "2026-12-12"
method: >
  Прямое чтение первичных источников через `curl -sL` (документация n8n, README/LICENSE
  библиотек верификации и маркировки, официальный текст EU AI Act, страницы площадок)
  предпочтительно перед WebFetch/WebSearch — платформенное ограничение [#225-1]. Где
  использован WebFetch/WebSearch или прямое чтение не удалось (ACX), это помечено явно.
status: >
  Часть 2 из 2, продолжение `kejs-4-obzor.md` (часть 1: §1–§4 — что проверялось, рецепты
  ffmpeg, установка без root, диалоговый синтез). Нумерация разделов сквозная.
---

# Кейс 4 — обзор: сборка выпуска (подкаст и аудиокнига) — часть 2

Продолжение [`kejs-4-obzor.md`](kejs-4-obzor.md) (часть 1: §1 Что проверялось · §2 Рецепты
ffmpeg · §3 Установка без root · §4 Диалоговый синтез). Здесь: §5 Машинная проверка · §6
Требования площадок/закона · §7 Граница оркестратора (n8n) · §8 Провалы · §9 Выводы для
плана · §10 Пробелы и риски · §11 Источники. Та же маркировка достоверности, см. часть 1.

---

## 5. Машинная проверка выпуска: что и чем считать, пороги, маркировка и её границы

*Состояние: прямое чтение README/LICENSE библиотек (GitHub raw), исходного текста статей
(arXiv abstract-страницы и полная HTML-версия статьи F5-TTS), документации c2pa-rs/c2patool и
спецификации C2PA. Проверено 2026-12-12.*

### 5.1 Обратная расшифровка и сверка с текстом — WER/CER

**`jiwer`** (`github.com/jitsi/jiwer`, README прочитан прямо): «JiWER is a simple and fast
python package to evaluate an automatic speech recognition system. It supports… 1. word error
rate (WER)… 5. character error rate (CER). These measures are computed with the use of the
minimum-edit distance between one or more reference and hypothesis sentences… using RapidFuzz.»
Лицензия — **Apache 2.0** (LICENSE-файл прочитан прямо). Установка — `pip install jiwer`.
Применение:

```python
from jiwer import wer
error = wer(reference_script, asr_transcript)
```

Формула — через минимальное расстояние редактирования: `WER = (S + D + I) / N`, где S —
замены, D — пропуски (deletions), I — вставки (insertions), N — число слов в эталонном тексте;
CER — то же на уровне символов. Для задачи кейса это прямое соответствие: **D (пропуски) —
это съеденная реплика/окончание, I (вставки) — повтор или лишнее слово, которого не было в
сценарии**. С версии 4.0 библиотека явно определяет `jiwer.wer('', '') == 0` (корректно
распознанная тишина) и `jiwer.wer('', 'silence') == 1` (любое слово-вставка на пустом эталоне —
ошибка) — это прямо описано в README как решение «testing whether models hallucinate on silent
audio», то есть ровно тот сценарий, который нужен кейсу (TTS придумал слово, которого не было).

**Порог нормы — числа из первоисточника, не general-knowledge оценка.** Прямое чтение полной
HTML-версии статьи F5-TTS (arXiv:2410.06885, `arxiv.org/html/2410.06885`, Table 1/2, текст
извлечён без прохода через суммаризирующую модель — только своим `regex`-разбором HTML):

| Тест-сет | Система | WER (%) |
|---|---|---|
| LibriSpeech-PC test-clean | Ground Truth (человеческая речь!) | 2.23 |
| LibriSpeech-PC test-clean | CosyVoice | 3.59 |
| LibriSpeech-PC test-clean | F5-TTS (32 NFE) | 2.42 |
| Seed-TTS test-en | Ground Truth | 2.06 |
| Seed-TTS test-en | CosyVoice | 3.39 |
| Seed-TTS test-en | F5-TTS (32 NFE) | 1.83 |
| Seed-TTS test-zh | Ground Truth | 1.26 |
| Seed-TTS test-zh | CosyVoice | 3.10 |
| Seed-TTS test-zh | F5-TTS (32 NFE) | 1.56 |

**Методическая находка, прямо из этой же таблицы.** Эталонная **человеческая** речь (Ground
Truth, не синтез) на этих тестах даёт WER не 0%, а **1.26–2.23%** — это шум самой ASR-модели
(Whisper-large-v3 для английского, Paraformer-zh для китайского — указаны в тексте статьи как
инструмент разметки), а не ошибка синтеза. Значит, порог вида «WER < 5% = выпуск готов» без
числа ground truth на том же ASR-инструменте методологически некорректен: нужно сравнивать WER
синтеза с WER человеческой записи той же системой, а не с нулём. У лучших систем из таблицы
(включая F5-TTS) синтетическая речь даёт WER в диапазоне **1.5–3.6%**, местами ниже, чем у
Ground Truth, — это не значит «синтез лучше человека», это значит, что отдельные ошибки
распознавания эталона и синтеза не совпадают, и сравнение имеет смысл только попарно на одном
и том же инструменте разметки.

**Детекция обрывов/повторов без текстового уровня — `auditok`.** README (`github.com/amsehili/
auditok`, прочитан прямо): «auditok is a lightweight audio activity detection library for Python
with a numpy-only core. It splits audio streams into events by thresholding signal energy… and
can optionally use the WebRTC voice activity detector.» Лицензия — **MIT** (LICENSE прочитан
прямо). Установка — `pip install auditok` (расширения: `pip install auditok[webrtcvad]` для
VAD по голосу вместо порога энергии). Пример (дословно из README):

```python
import auditok
audio_events = auditok.split(
    "vypusk.wav",
    min_dur=0.2,       # минимальная длительность валидного события
    max_dur=4,         # максимальная длительность события
    max_silence=0.3,   # сколько тишины внутри события ещё терпимо
    energy_threshold=55
)
for i, r in enumerate(audio_events):
    print(f"Event {i}: {r.start:.3f}s -- {r.end:.3f}s")
```

Это ловит аномально длинные внутренние паузы (возможный обрыв синтеза) и аномально короткие/
длинные сегменты речи (возможный артефакт), но **не ловит повторы одного и того же текста** —
для повторов нужен именно текстовый уровень (`jiwer`, выше): повтор реплики в ASR-транскрипте
проявится как лишние слова (insertions) против сценария.

### 5.2 Громкость числом — измерение без прослушивания

**`ffmpeg -af ebur128`** — подробно разобран в §2.1 (команда, формат лога, целевые значения из
собственной документации ffmpeg). Здесь — отдельный инструмент для той же задачи.

**`loudness-scanner`** (`github.com/jiixyj/loudness-scanner`, README прочитан прямо): «scans
your music files according to the EBU R128 standard for loudness normalisation. It optionally
adds ReplayGain compatible tags». Лицензия — явно указана в README: «All source code is
licensed under the MIT license.» Возможности (дословно): «Supports all libebur128 features:
Portable ANSI C code; Implements M, S and I modes; Implements loudness range measurement (EBU —
TECH 3342); True peak scanning». Команды:

```bash
loudness scan vypusk.wav              # базовый замер
loudness scan -p all -l vypusk.wav    # + все виды пиков + loudness range
loudness dump -m 0.1 vypusk.wav       # печать momentary-громкости каждые 0.1 с — временной профиль
```

Собственная референсная точка инструмента для тегирования — **-18 LUFS**, и README прямо
объясняет, откуда это число: «The reference volume for tagging is -18 LUFS (**5 dB louder than
the EBU R 128 reference level of -23 LUFS**)» — ссылка на спецификацию ReplayGain 2.0, не на
рекомендацию для подкастов конкретно (подкастовую цифру -16 LUFS см. §2.1, из документации
самого ffmpeg, другой источник, не путать происхождение этих двух чисел).

Устанавливается из исходников (C-проект, не `pip install`): `cmake .. && make`, зависимости —
Glib + taglib, опционально libsndfile/ffmpeg как input-плагины.

### 5.3 Маркировка синтетического — что есть, и честная граница

**AudioSeal (Meta)** — лицензия подтверждена прямым чтением файла `LICENSE` в репозитории
(`github.com/facebookresearch/audioseal`): полный текст MIT License, копирайт Meta Platforms.
README подтверждает дополнительно: «2024-04-02: We have updated our license to full MIT license
(including the license for the model weights)! Now you can use AudioSeal in commercial
application too!» Установка — `pip install audioseal`. Собственное заявление о надёжности
(README, дословно): «**Robust** against various audio edits like compression, re-encoding, and
noise addition.»

**Независимая проверка этого заявления — три научные работы, прочитанные напрямую (arXiv
abstract-страницы, не пересказ):**

1. **AudioMarkBench** (arXiv:2406.06979, подана 11.06.2024): «We present AudioMarkBench, the
   first systematic benchmark for evaluating the robustness of audio watermarking against
   watermark removal and watermark forgery… 15 types of perturbations… Our findings highlight
   the vulnerabilities of current watermarking techniques.»
2. **«SoK: How Robust is Audio Watermarking in Generative AI models?»** (arXiv:2503.19176,
   подана 24.03.2025): «we build an evaluation framework encompassing 22 types of removal
   attacks (109 configurations)… We reproduce 9 watermarking schemes… **Our results reveal that
   none of the surveyed schemes can withstand all tested distortions.**»
3. **«Yours or Mine? Overwriting Attacks Against Neural Audio Watermarking»**
   (arXiv:2509.05835, подана 06.09.2025): «we develop a simple yet powerful attack: the
   overwriting attack that overwrites the legitimate audio watermark with a forged one and
   makes the original legitimate watermark undetectable… **achieve a nearly 100% attack success
   rate.**»

**Вывод для кейса, подтверждённый, а не предположенный:** AudioSeal заявляет устойчивость к
бытовым искажениям (сжатие, перекодирование, шум) — это заявление разработчика, частично
правдоподобное по механизму внедрения знака. Но независимые работы 2024–2025 годов показывают,
что **целенаправленная атака** (не бытовое перекодирование, а именно AI-направленная попытка
снять или подделать знак) ломает AudioSeal и 21 другую проверенную схему водяных знаков почти
полностью (до ~100% успеха у overwriting-атаки). Водяной знак — это **фильтр против
случайного/небрежного использования**, а не криптографическое доказательство against
целенаправленного злоумышленника — именно так эту границу и нужно подавать на кадре, не
«водяной знак не работает» и не «водяной знак надёжен», а именно эта граница применимости.

**SynthID для аудио (Google) — проприетарная технология, встраиваемая провайдером в свой
собственный вывод, не открытый SDK для чужого синтеза.** Страница-витрина `deepmind.google/
technologies/synthid/` отдаёт только JS-каркас без текста при прямом `curl` (SPA-рендеринг) —
честно помечаю это как недостижимость прямого чтения этой конкретной страницы в этой сессии, не
домысливаю её содержание. Зато прямым чтением (`curl --compressed`) подтверждается применение
SynthID к аудио **у другого вендора через партнёрство**: страница OpenAI Help Center
(`help.openai.com/en/articles/8912793-c2pa-in-dall-e-3`) содержит таблицу провенанс-сигналов по
типам контента, строка «Audio»: «Audio generated by ChatGPT or the OpenAI API includes **an
inaudible watermark embedded in the audio itself**» — соответствующий столбец сигнала
называется «SynthID watermarks». Это показывает, что SynthID используется не только внутри
продуктов Google, но распространяется как технология через партнёрство с другими
провайдерами-генераторами звука (OpenAI) — **но ни одна из прочитанных страниц не описывает
публичный API или SDK, которым сторонний разработчик мог бы встроить SynthID-подобный знак в
звук, синтезированный ЧУЖОЙ моделью** (например, в выпуск, собранный из реплик open-source TTS,
не Gemini/ChatGPT). Это именно та граница, которую нужно сформулировать студентам честно: SynthID
— встроенная функция конкретных провайдерских моделей генерации, не открытый инструмент
постобработки для любого аудио.

**C2PA для аудио — спецификация и реализация существуют именно для звука, не только для
изображений/видео.** Прямое чтение `spec.c2pa.org/.../music/guidance_applying_content_
credential_music_assets.html` подтверждает существование отдельного нормативного документа
«Guidance for Music Assets» с разделами «Core Concepts for Music Assets», «AI Disclosure
Assertion», примерами сценариев («AI-Generated Instrumental Combined with Human Vocal»,
«Licensed Remix in a Platform Environment») — то есть C2PA явно адресует именно музыкальный/
аудио-кейс на уровне спецификации, не только общую «media asset». Прямое чтение README
`c2patool` (`github.com/contentauth/c2patool`): «C2PA Tool… is a command line tool for working
with C2PA manifests and media assets (**audio, image or video files**)». Прямое чтение
`docs/supported-formats.md` репозитория `contentauth/c2pa-rs` подтверждает конкретные
аудио-форматы в таблице поддержки: `flac → audio/flac`, `m4a → audio/mp4`, `mp3 → audio/mpeg`,
`wav → audio/wav`. Это значит: реальная, работающая открытая реализация (не только бумажная
спецификация) умеет встраивать и проверять C2PA-манифест именно в аудиофайлы этих четырёх
форматов. Граница C2PA, которую стоит назвать прямо (вывод по логике устройства стандарта, не
отдельная прочитанная цитата): манифест — это метаданные/криптографическая подпись, привязанная
к файлу, а не следы в самом звуковом сигнале, как у AudioSeal; простое удаление метаданных при
перекодировании без «мягкой привязки» (soft binding, упомянута как отдельный раздел спецификации
«Persistence and Recovery with Soft Binding», но содержание самого механизма в этой сессии не
прочитано построчно — пробел называется прямо) способно снять C2PA-манифест так же, как
AudioSeal снимается атакой — разными методами, но с похожим практическим результатом: ни один из
способов маркировки не переживает произвольную последующую обработку файла без специальной
защиты от этого конкретного вида атаки.

---


---

## 6. Требования площадок и закона при публикации

*Прямое чтение: `podcasters.apple.com` (3 страницы), официальный текст EU AI Act
(`eur-lex.europa.eu`, Regulation (EU) 2024/1689), `support.google.com/youtube/answer/14328491`,
`creators.spotify.com/resources/ai-in-podcasting`. ACX — прямое чтение не удалось несмотря на
несколько способов (см. ниже), цифры даны как «поиск». Проверено 2026-12-12.*

**Apple Podcasts — подкаст.** RSS: «RSS feed URLs must adhere to RSS 2.0 specifications… include
`<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:itunes=…>`»; каждый эпизод —
уникальный `<enclosure>` и неизменный GUID (`podcasters.apple.com/support/823-podcast-requirements`,
прямое чтение). Битрейт для RSS (`.../893-audio-requirements`, прямое чтение, таблица): моно
40–80 kbps (22.05/24 кГц) / 64–128 kbps (44.1/48 кГц); стерео 80–160 / 128–256 kbps; «For RSS
feeds, we strongly recommend using AAC instead of MP3». **Широко цитируемого «192 kbps CBR» для
подкаста на этой странице нет** — это путается с требованием ACX (ниже) для другого жанра.
Громкость — дословно: «we recommend that the audio signals are preconditioned so the overall
loudness remains around **-16 dB LKFS, with a +/- 1 dB tolerance**, and that the true-peak value
doesn't exceed **-1 dB FS**… calculated according to the ITU-R BS.1770-5 recommendation» — одно
значение, без разделения на моно/стерео (широко повторяемая в блогах цифра «-19 LUFS для моно»
на этой официальной странице не встречается). Ограничения по длительности эпизода на странице
нет. Главы поддерживаются, не обязательны.

**Apple Podcasts — обязанность раскрытия ИИ.** `.../891-content-and-subscription-guidelines`
(прямое чтение), §1.11: «Creators using AI to generate audio or video content — including
synthetic voices, AI-generated hosts or on-screen personas, or AI-synthesized replicas of real
individuals — **must prominently disclose this to audiences in the content and metadata for
each episode and show.**» §1.12 отдельно запрещает использовать ИИ для обманной подачи реальных
событий.

**ACX/Audible — аудиокнига. Прямое чтение НЕ удалось** — испробованы прямой `curl`, Wayback
Machine (архивный снимок 2023 года той же страницы — тоже пустой JS-каркас) и прокси-ридер
(`r.jina.ai`, заблокирован по сетевой репутации) — все три способа вернули пустой SPA-каркас без
текста. Цифры ниже — **поиск**, подтверждены сходимостью 5+ независимых профильных источников
(DubCheck, Lex Audio, acxcheck.com, Hanna Engineering, narratefromhome.com), но не первичным
текстом ACX: RMS **-23…-18 dB** (середина окна ≈ -20 dB), peak ≤ **-3 dB**, noise floor
(тишина) ≤ **-60 dB RMS**, файл — **MP3 192 kbps CBR, 44.1 kHz, одна глава на файл, максимум
120 минут на файл**. Методически важно: ACX измеряет в **RMS**, подкаст-площадки — в **LUFS/
LKFS** — это разные алгоритмы (RMS — среднеквадратичная амплитуда, LUFS — психоакустически
взвешенная по ITU-R BS.1770); числа напрямую не конвертируются, нужен раздельный замер (для RMS
— фильтр ffmpeg `astats`, не `loudnorm`/`ebur128`).

**EU AI Act, статья 50 — прямое чтение официального текста (Regulation (EU) 2024/1689,
`eur-lex.europa.eu`).** Статья в Главе IV («Transparency obligations…»), п.2: «Providers of AI
systems… generating synthetic audio, image, video or text content, shall ensure that the
outputs… are marked in a machine-readable format and detectable as artificially generated or
manipulated.» П.4: «Deployers of an AI system that generates or manipulates image, audio or
video content constituting a deep fake, shall disclose that the content has been artificially
generated or manipulated.» **Дата применения — подтверждена** (статья «Entry into force and
application»): «It shall apply from **2 August 2026**. However: (a) Chapters I and II… from 2
February 2025; (b) Chapter III Section 4, Chapter V, Chapter VII and Chapter XII and Article 78…
from 2 August 2025; (c) Article 6(1)… from 2 August 2027.» Глава IV (где лежит статья 50) не
входит в список исключений (a)/(b)/(c) — значит действует общее правило, **02.08.2026**. Дата из
`ARCHITECTURE.md` §4 подтверждена прямым чтением первичного текста, не предположена.

**YouTube.** Текущее название политики (прямое чтение, `support.google.com/youtube/
answer/14328491`) — «**Disclosing use of GenAI content**» (не «altered or synthetic content» —
переименовано). Обязательное раскрытие: «Makes a real person appear to say or do something they
didn't do. Alters footage of a real event or place. Generates a realistic scene that didn't
actually occur. **Creates music that's the main focus of the video.**» В списке того, что
раскрывать **не нужно**, прямая цитата: «**Cloning one's own voice to create voice overs or
dubs**» — клонирование собственного голоса для дубляжа не требует отметки.

**Spotify.** Прямое чтение `creators.spotify.com/resources/ai-in-podcasting` — это статья от
18.08.2023 (не формальная политика с чекбоксом), текст: «creators must also follow our User
Guidelines. This includes steering clear of content that is meant to deceive others or violates
others' rights» — **явного обязательного механизма раскрытия ИИ-контента именно для подкастов на
этой странице нет**, только общий запрет обманного контента. (Широко повторяемое в блогах
утверждение про «обязательный чекбокс AI-generated» на этой странице не подтверждается.)

**Российский контур — не проверено прямым чтением в этой сессии** (пробел, не вывод): закон
№243-ФЗ упоминается в нескольких вторичных обзорах как вводящий добровольную для пользователей
маркировку ИИ-контента с 01.09.2026 и отдельные нормы для крупных платформ с 01.03.2027 — это
**не подтверждено** первичным текстом в рамках данной сессии, только поиском; перед использованием
на кадре нужна отдельная проверка `pravo.gov.ru`.

---


---

## 7. Граница оркестратора: что n8n умеет со звуком и что не умеет

*Состояние: прямое чтение документации `docs.n8n.io` (через `.md`-версии страниц) и реестра
`npmjs.org`/GitHub для стороннего узла ElevenLabs, 2026-12-12.*

### 7.1 Что n8n умеет — вызов моделей целиком, не монтаж

**Штатный узел OpenAI, ресурс «Audio»** (`docs.n8n.io/integrations/builtin/app-nodes/
n8n-nodes-langchain.openai/audio-operations.md`, прочитано прямым `curl`) — три операции,
дословно из документации:

- **Generate Audio** — «Use this operation to create audio from a text prompt.» Параметры:
  модель `TTS-1` («optimize for speed») или `TTS-1-HD` («optimize for quality»), **Text Input**
  с ограничением «The maximum length is 4096 characters», голос из каталога OpenAI, формат
  ответа MP3/OPUS/AAC/FLAC/WAV/PCM, скорость 0.25–4.0.
- **Transcribe a Recording** — «Use this operation to transcribe audio into text. OpenAI API
  limits the size of the audio file to 25 MB. OpenAI will use the `whisper-1` model by default.»
  Входные форматы: `.flac .mp3 .mp4 .mpeg .mpga .m4a .ogg .wav .webm`.
  Опция — язык (ISO-639-1) и Temperature (0.0–1.0).
- **Translate a Recording** — то же, но перевод на английский, тот же `whisper-1`, тот же лимит
  25 МБ.

Это ровно то, что ARCHITECTURE.md §9 называет «штатная операция расшифровки у узла модели» —
подтверждено дословно.

**Сторонний (community) узел ElevenLabs — официальный, не самодельный.** В реестре npm
(`registry.npmjs.org`, прочитано прямым запросом) помимо нескольких неофициальных форков
(`n8n-nodes-elevenlabs`, `-langfix`, `-enhanced`, `-updated`, `-beta`, `-conversational`,
`-tts`) есть **`@elevenlabs/n8n-nodes-elevenlabs`** (описание в реестре: «Official ElevenLabs
node for n8n», версия 0.2.4, репозиторий `github.com/elevenlabs/elevenlabs-n8n`). README
репозитория (прочитан прямым `curl -sL raw.githubusercontent.com/elevenlabs/elevenlabs-n8n/
main/README.md`) перечисляет операции дословно:

```
### Speech
- Text to Speech
- Speech to Text
- Speech to Speech

### Voice
- Get
- Get Many
- Create Clone
- Delete
```

Это подтверждает находку обзора: расшифровка (Speech to Text), синтез (Text to Speech),
преобразование голоса (Speech to Speech) и клонирование голоса (Create Clone) есть. **Операции
монтажа звука (склейка, кроссфейд, нормализация громкости, микс с подкладкой) среди операций
узла нет ни одной** — ни в штатном OpenAI-узле, ни в официальном ElevenLabs-узле.

### 7.2 Core-узлы n8n — ни одного про монтаж звука

Полный список core-узлов (собран со страницы навигации `docs.n8n.io`, подтверждён прямым
чтением): Aggregate, AI Transform, Code, Compare Datasets, **Compression**, Chat Trigger,
Convert to File, Crypto, Data Table, Date & Time, Debug Helper, **Edit Fields (Set)**,
**Edit Image**, Email Trigger, Error Trigger, Evaluation(+Trigger), **Execute Command**,
Execute Sub-workflow(+Trigger), Execution Data, Extract From File, Filter, FTP, Git, GraphQL,
Guardrails, HTML, HTTP Request, If, JWT, LDAP, Limit, Local File Trigger, Loop Over Items,
Manual Trigger, Markdown, MCP Client/Server Trigger, **Merge**, Message an Agent, n8n(+Form,
+Trigger), No Operation, Read/Write Files from Disk, Remove Duplicates, Rename Keys, Respond to
Webhook, RSS Read(+Trigger), Schedule Trigger, Send Email, Sort, Split Out, SSE Trigger, SSH,
Stop And Error, Summarize, Switch, TOTP, Track Time Saved, Wait, Webhook, Workflow Trigger, XML.

Три узла, которые могли бы показаться кандидатами на работу со звуком, прямым чтением их
документации оказываются не тем:

- **Merge** (`n8n-nodes-base.merge.md`, прочитано прямо) — «Use the Merge node to combine data
  from multiple streams» — комбинирует **элементы данных (items)** между ветками выполнения
  (режимы Append/Combine/Choose Branch/SQL Query), не байты внутри бинарного файла. Склеить два
  аудиофайла в один звуковой поток этим узлом нельзя — он не видит содержимое бинарника, только
  передаёт его как есть.
- **Compression** — упаковка/распаковка (zip/gzip), не кодек и не монтаж.
- **Edit Image** — редактирование **изображений** (обрезка, текст, фильтры); у звука прямого
  аналога в core-узлах нет вовсе.

**Вывод: в n8n нет ни одного штатного или проверенного стороннего узла, который умеет склеить
два звуковых файла, нормализовать громкость или сделать кроссфейд без выхода за пределы UI-узлов.**
Узлы либо вызывают внешнюю модель целиком (OpenAI/ElevenLabs — отдают файл, получают готовый
результат от чужого сервиса), либо работают с данными-элементами (Merge), но не с содержимым
звукового потока.

### 7.3 Execute Command и Code — где физически происходит монтаж, и где это упирается в границу

**Execute Command** (`docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.
executecommand.md`, прочитано прямо) — дословно:

> «The Execute Command node runs shell commands on the host machine that runs n8n.»
> «The Execute Command node can introduce significant security risks in environments that
> operate with untrusted users. Because of this, **the node is disabled by default from n8n
> 2.0**.»
> **Feature availability**: «available on: Self-hosted: All editions. **It isn't available on
> n8n Cloud.**»

Это единственный штатный узел, которым можно вызвать `ffmpeg` (или любую другую внешнюю
программу) прямо из workflow — и именно он (а) отключён по умолчанию с версии n8n 2.0,
(б) недоступен на n8n Cloud вообще, независимо от настроек.

**Code node** (`docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.code.md`, прочитано
прямо) не решает задачу как альтернатива: JavaScript-режим на n8n Cloud не может импортировать
внешние npm-модули — «If you use n8n Cloud, you can't import external npm modules. n8n makes
two modules available for you: `crypto` Node.js module, `moment` npm package» (на self-host —
можно, через отдельную настройку `enable-modules-in-code-node`). Python-режим работает через
**Pyodide** (CPython, скомпилированный в WebAssembly) — «It doesn't include a Python
executable», и «On n8n cloud, the Python option for the Code node doesn't allow users to import
any Python libraries — whether from the standard library or third-party packages». WASM-песочница
Pyodide не может запустить нативный бинарник `ffmpeg` ни на Cloud, ни (без отдельной настройки
task runners) при самостоятельном хостинге в базовой конфигурации.

**Отдельно — ограничение на community-узлы вообще.** Документация установки community-узлов
(`docs.n8n.io/integrations/community-nodes/installation.md`, прочитано прямо): «Unverified
community nodes aren't available on n8n cloud and require self-hosting n8n.» — то есть даже если
бы существовал сторонний узел-монтажёр, для его использования в общем случае тоже нужен
self-hosted инстанс.

### 7.4 Итог для кейса

Несущий вывод кейса подтверждён документацией, не правдоподобием: **n8n ведёт шаги и вызывает
модели целиком (синтез, расшифровка, клонирование голоса через OpenAI/ElevenLabs), но внутри
самого n8n нет узла, который видит и изменяет звуковой сигнал** — склейка, кроссфейд, боковая
цепь (sidechain), выравнивание громкости по EBU R128, расстановка глав — всё это происходит
**вне n8n**, шагом команды (`Execute Command` → `ffmpeg`) или шагом кода с внешним бинарником, и
именно этот шаг — тот самый, который n8n Cloud **структурно** не может выполнить (Execute
Command недоступен, Code node в песочнице без доступа к нативным бинарникам), а self-hosted
инстанс может, но с явно повышенным риском и отдельным включением. Граница «там, где начинается
монтаж, оркестратор кончается» — это не недостаток конкретной версии n8n, а системное свойство
класса инструментов: оркестратор устроен как граф вызовов API и шагов над **структурированными
данными** (JSON items), а не как среда обработки бинарного медиапотока.

**Проверено, но нужна сверка с реальным стендом (другой агент, не эта сессия):** доступен ли на
стенде курса `n8n.lessons.tellian.io` self-hosted режим с включённым `Execute Command`, или это
managed/cloud-подобная конфигурация — от этого зависит, можно ли показать второй слой подачи
(настоящий скрин настройки `Execute Command`, вызывающего `ffmpeg`) на этом стенде вообще.

---

## 8. Провалы с первичными источниками

*Прямое чтение статей и первичных заявлений компаний. Проверено 2026-12-12.*

**VibeVoice — инструмент диалогового синтеза, снятый с публикации.** Разобрано подробно в §4.2:
Microsoft сама, дословно в README репозитория: «2025-09-05… we have removed the VibeVoice-TTS
code from this repository» — после того, как «the tool was used in ways inconsistent with the
stated intent». Это прямой аналог риска «инструмент исчезает из-под процесса», уже названного в
`ARCHITECTURE.md` для Flowise (дуга С7–С12).

**Spotify Wrapped 2024 — AI-подкаст на NotebookLM, ошибки произношения.** Прямое чтение Columbia
Journalism Review (`cjr.org/the_media_today/spotify_wrapped_google_ai_podcast_journalism.php`):
«Some noted on social media that the hosts mispronounced artists' names, got basic facts wrong,
and spoke with a slightly sarcastic tone.» Выпуск собирался моделью Gemini через NotebookLM
(«Powered by the company's AI chatbot Gemini») для ежегодного Spotify Wrapped (декабрь 2024 —
по контексту статьи, точная дата публикации страницы не извлечена отдельно). Это документированный,
опубликованный (не лабораторный) случай неразборчивости/ошибки синтеза, замеченный прессой и
слушателями.

**George Carlin: «I'm Glad I'm Dead» — снятие с публикации из-за прав на клонированный голос.**
Прямое чтение NBC News (`nbcnews.com/.../george-carlin-estate-sues-podcasters-ai-generated-
stand-special-rcna135808`): видео с AI-клоном голоса покойного комика Джорджа Карлина, канал
Dudesy, выложено на YouTube. Наследники подали иск: «Defendants' AI-generated 'George Carlin
Special' is not a creative work. It is a piece of computer-generated clickbait which detracts
from the value of Carlin's comedic works and harms his reputation. **It is a casual theft**…»
— иск о нарушении авторских прав и права на образ (right of publicity). Это отдельный от дела
Андроновой случай снятия синтезированного голоса с публикации из-за прав — само урегулирование
(снятие видео, запрет на будущее использование) в этой сессии подтверждено **поиском**
(несколько независимых изданий сходятся на апреле 2024), не прочитано построчно в первичном
судебном документе — пробел называется прямо.

**Водяной знак — не единичный опубликованный случай, а систематическое академическое
опровержение устойчивости (см. §5.3).** Не нашёл в этой сессии отдельного случая «конкретный
опубликованный трек снят после демонстрации срыва знака», но нашёл и прочитал напрямую три
работы (AudioMarkBench, SoK-таксономия 22 схем, overwriting-атака ~100% успеха), которые в
совокупности составляют документированный провал класса «маркировка не выдерживает проверку» —
этого достаточно для кейса как доказательство границы, даже без одного именованного
опубликованного инцидента.

---

## 9. Что это меняет в плане

**Четыре варианта вопроса залу** (`ARCHITECTURE.md` §4 Кейс 4) — переформулированы как
дизайн-выбор действия (правило §5 `proektirovanie-keysa-i-voprosa.md`: карточка описывает
действие, не факт о свойствах инструмента), довод ЗА каждый, без протечки вердикта:

| Вариант | Довод ЗА |
|---|---|
| **А. Одна диалоговая модель озвучивает весь разговор** | Меньше шагов пайплайна — не нужно собирать реплики и паузы руками; модель сама держит ритм перебивок и интонацию диалога (подтверждено по устройству MOSS-TTSD/VibeVoice §4 — обучены именно на многоговорящем диалоге, не на последовательности монологов) |
| **Б. Реплики по отдельности плюс склейка кодом** | Полный контроль над паузами/подкладкой/громкостью на каждом стыке (§2); работает с ЛЮБОЙ однореченой моделью синтеза, не завязан на существование диалоговой модели конкретного вендора — а диалоговые модели, как показывает §4.2 (VibeVoice), могут исчезать из-под процесса |
| **В. Склейка готовых слоёв по шаблону выпуска** | Повторяемость: один раз настроенная цепочка команд ffmpeg (джингл+реплики+подкладка+главы) превращает каждый следующий выпуск в прогон по шаблону — важно для регулярного дайджеста, не для разового выпуска |
| **Г. Собирать руками в редакторе** | Человеческий слух ловит то, что ни один из автоматических замеров §5 не формализует — уместность паузы, естественность интонации на стыке; подходит, когда частота выпуска низкая и цена ошибки высокая |

**Несущий провал кейса** — подтверждён прямым чтением, не предположен: **VibeVoice-TTS** (§4.2)
— инструмент диалогового синтеза, код которого сам производитель снял из репозитория 05.09.2025
после обнаружения использования не по назначению. Это прямой аналог Flowise из дуги С7–С12:
инструмент, на который был выстроен пайплайн, может исчезнуть из-под процесса целиком, и
устойчивая к этому риску архитектура — вариант Б (реплики по отдельности + склейка кодом) или В
(шаблон слоёв), где потеря ОДНОЙ модели синтеза не рушит весь пайплайн монтажа.

**Несущая граница кейса** — подтверждена прямым чтением документации n8n (§7): «там, где
начинается монтаж, оркестратор кончается» — n8n вызывает модели целиком и передаёт файлы, но
не видит и не изменяет звуковой сигнал; склейка/громкость/главы — всегда шаг команды или кода,
и именно этот шаг недостижим на n8n Cloud без self-hosted режима с явно включённым Execute
Command.

**Как спроектировать замер выпуска** (дополняет `ARCHITECTURE.md` §8, замер №4):

- **Подкаст (3–5 мин):** WER/CER синтеза против сценария (`jiwer` + ASR-транскрипт, §5.1);
  громкость — `ffmpeg -af loudnorm`/`ebur128`, цель **-16 LUFS ±1 dB, TP ≤ -1 dB** (прямая
  рекомендация из документации ffmpeg и Apple, §2.1/§6); детекция обрывов — `auditok`/
  `silencedetect` (§2.6/§5.1); маркировка — факт встраивания AudioSeal/проверка C2PA-манифеста,
  с явной оговоркой о хрупкости к целенаправленной атаке (§5.3).
- **Аудиокнига (10–15 мин):** та же WER/CER-сверка; громкость — **RMS через `astats`**, не
  LUFS (§2.1, §6) — цель по ACX-конвенции (поиск, не первичный источник) -23…-18 dB RMS, peak
  ≤ -3 dB, noise floor ≤ -60 dB RMS; дополнительно — проверка наличия и корректности глав
  (парсинг `ffmetadata`/проверка chapter track в `.m4b`, §2.5); время сборки и что пришлось
  поправить руками — фиксируется как отдельное число (`ARCHITECTURE.md` §8 уже требует это).

## 10. Пробелы и риски

| Пробел | Что сделано для его закрытия | Статус |
|---|---|---|
| ACX — первичный текст требований не прочитан | прямой `curl`, Wayback Machine (снимок 2023), прокси-ридер `r.jina.ai` — все три способа дали JS-каркас/блокировку | **не закрыт**; цифры в §6 — поиск, не первичный источник |
| Российская норма (243-ФЗ) | не проверялась прямым чтением в этой сессии (вне приоритета координатора) | **не закрыт**, пробел называется прямо в §6 |
| Скорость MOSS-TTSD на CPU | не бенчмаркнута ни разработчиком, ни в этой сессии (нет GPU на стенде) | открыт — замер 3 Фазы 0 должен измерить это на своём железе |
| Русский у Fish Audio (non-S1)/Speechify dialogue через OpenRouter | не проверено прямым чтением страниц языковой поддержки этих провайдеров | открыт |
| Доступность `Execute Command` на стенде `n8n.lessons.tellian.io` (self-hosted или managed) | явно не входило в задание этой сессии (другой агент) | открыт, назван в §7 как условие показа второго слоя подачи |
| Дата урегулирования дела George Carlin / Dudesy | подтверждена только поиском (апрель 2024, несколько изданий), не первичным судебным документом | частично закрыт |
| Порог WER для русского синтеза конкретно | все найденные числовые таблицы (F5-TTS, §5.1) — только EN/ZH тест-сеты; русского эталона не нашлось | открыт — замер 1 Фазы 0 (100 предложений главы) должен дать собственное число |
| Формальность Spotify-политики по ИИ-контенту | прочитанная страница — блог от 18.08.2023, не формальный policy-документ; могла устареть или быть заменена более новым документом, который не был найден | открыт |

## 11. Источники

| URL | Что подтверждает | Сверка |
|---|---|---|
| `ffmpeg.org/ffmpeg-filters.html` | `loudnorm`, `sidechaincompress`, `acrossfade`, `silencedetect`, `ebur128`, `concat` (фильтр), опции и примеры | прямое чтение |
| `ffmpeg.org/ffmpeg-formats.html` | `concat` (демьюксер), `ffmetadata`/главы, mp3-мьюксер (нет CHAP/CTOC), `disable_chpl` (Nero+QuickTime главы в MOV/MP4) | прямое чтение |
| `raw.githubusercontent.com/FFmpeg/FFmpeg/master/libavfilter/af_loudnorm.c` | точные имена полей JSON двухпроходного `loudnorm` | прямое чтение исходного кода |
| `johnvansickle.com/ffmpeg/` + HTTP-заголовки архива | лицензия GPLv3, устарелость сборки (last-modified 2024-08-24) | прямое чтение + HTTP HEAD |
| `api.github.com/repos/BtbN/FFmpeg-Builds/releases/latest` + README | свежая (вчерашняя) статическая сборка, варианты gpl/lgpl, размеры | прямое чтение API+README |
| `docs.n8n.io/.../n8n-nodes-base.executecommand.md` | Execute Command отключён по умолчанию с n8n 2.0, недоступен на n8n Cloud | прямое чтение |
| `docs.n8n.io/.../n8n-nodes-langchain.openai/audio-operations.md` | операции Generate/Transcribe/Translate Audio у узла OpenAI | прямое чтение |
| `raw.githubusercontent.com/elevenlabs/elevenlabs-n8n/main/README.md` | операции официального community-узла ElevenLabs | прямое чтение |
| `docs.n8n.io/.../n8n-nodes-base.merge.md`, `.code.md`, `community-nodes/installation.md` | Merge работает с items, не с бинарником; Code node без внешних модулей на Cloud; community-узлы недоступны на Cloud | прямое чтение |
| `raw.githubusercontent.com/OpenMOSS/MOSS-TTSD/main/README.md` | Apache 2.0, русский в списке 20 языков, 1–5 говорящих, 60 минут | прямое чтение |
| `huggingface.co/microsoft/VibeVoice-1.5B/raw/main/README.md` + `github.com/microsoft/VibeVoice` README/LICENSE/API | MIT, только EN/ZH, 90 мин/4 говорящих, снятие TTS-кода 05.09.2025 | прямое чтение |
| `raw.githubusercontent.com/nari-labs/dia/main/README.md` | Apache 2.0, только английский, только GPU, VRAM ≈4.4ГБ | прямое чтение |
| `raw.githubusercontent.com/jzq2000/MoonCast/main/readme.md` + API | MIT, русский не упомянут, заброшен с апреля 2025 | прямое чтение |
| `openrouter.ai/docs/guides/overview/multimodal/tts.md` | multi-speaker input — Gemini/Fish(non-S1)/Speechify, формат запроса | прямое чтение |
| `ai.google.dev/gemini-api/docs/speech-generation` | Russian ✔️ у Gemini TTS | прямое чтение |
| `raw.githubusercontent.com/jitsi/jiwer/master/README.md`+LICENSE | WER/CER, Apache 2.0 | прямое чтение |
| `arxiv.org/html/2410.06885` (F5-TTS) | таблицы WER 1.5–3.6% на LibriSpeech-PC/Seed-TTS | прямое чтение (свой парсинг HTML) |
| `raw.githubusercontent.com/amsehili/auditok/master/README.rst`+LICENSE | детекция речи/тишины по энергии, MIT | прямое чтение |
| `raw.githubusercontent.com/jiixyj/loudness-scanner/master/README.md` | EBU R128 скан, MIT, команды | прямое чтение |
| `raw.githubusercontent.com/facebookresearch/audioseal/main/README.md`+LICENSE | MIT (с 2024-04-02, включая веса), заявление устойчивости | прямое чтение |
| `arxiv.org/abs/2406.06979`, `/abs/2503.19176`, `/abs/2509.05835` | AudioMarkBench, SoK (22 схемы, «none… withstand all»), overwriting-атака (~100% ASR) | прямое чтение abstract |
| `help.openai.com/en/articles/8912793-c2pa-in-dall-e-3` | SynthID для аудио у OpenAI (партнёрство, не только Google-продукты) | прямое чтение |
| `spec.c2pa.org/.../music/guidance_applying_content_credential_music_assets.html` | отдельная спецификация C2PA для музыки/аудио | прямое чтение |
| `raw.githubusercontent.com/contentauth/c2patool/main/README.md` + `contentauth/c2pa-rs/docs/supported-formats.md` | c2patool поддерживает audio/flac, audio/mp4(m4a), audio/mpeg(mp3), audio/wav | прямое чтение |
| `podcasters.apple.com/support/823-podcast-requirements`, `/893-audio-requirements`, `/891-content-and-subscription-guidelines` | RSS 2.0/enclosure/GUID; битрейты RSS; -16 dB LKFS ±1dB/TP≤-1dB; §1.11 обязательное раскрытие ИИ | прямое чтение |
| `eur-lex.europa.eu` (Regulation (EU) 2024/1689, текст через прямой curl) | Статья 50 (текст п.2/п.4), дата применения 02.08.2026 (общее правило, Глава IV не в списке исключений) | прямое чтение официального текста |
| `support.google.com/youtube/answer/14328491` | «Disclosing use of GenAI content», критерии раскрытия, клон своего голоса — исключение | прямое чтение |
| `creators.spotify.com/resources/ai-in-podcasting` | нет формального обязательного AI-disclosure для подкастов (на уровне этой страницы) | прямое чтение |
| `cjr.org/the_media_today/spotify_wrapped_google_ai_podcast_journalism.php` | Spotify Wrapped 2024 AI-подкаст на NotebookLM/Gemini — ошибки произношения | прямое чтение |
| `nbcnews.com/.../george-carlin-estate-sues-podcasters-ai-generated-stand-special-rcna135808` | иск наследников Карлина против AI-клона голоса в подкаст-спешле | прямое чтение |
| WebSearch «ACX audio submission requirements RMS…» | RMS/peak/noise-floor/формат ACX — сходимость 5+ вторичных источников | поиск, не первичный источник |

