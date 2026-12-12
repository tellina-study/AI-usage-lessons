---
семинар: 14
issue: 383
кейс: 3 (звуки и музыка для выпуска)
фаза: обзор (Кейс 3, `sem-14/ARCHITECTURE.md` §4, §7, §8)
проверено: 2026-12-12
метод: >
  Прямое чтение первичных источников (`curl -sL`, Hugging Face API `huggingface.co/api/models/...`,
  GitHub raw LICENSE-файлы, WebFetch на страницы, которые не требуют JS) — приоритетно.
  Там, где страница рендерится только через JS и не отдаёт текст ни `curl`, ни WebFetch
  (ACX, BBC Sound Effects, часть Udio/Artlist/Pixabay), использован обход: архив Wayback Machine,
  встроенный Next.js JSON в HTML-пейлоаде, зеркальные страницы с тем же `license_link`, что у
  оригинала. Везде, где обход не сработал, факт помечен «поиск» или «не подтверждено» — не
  домысливается. Четыре направления (библиотеки · модели генерации · право · технические нормы)
  разведены параллельно; синтез и кросс-проверка — в этой сессии.
---

# Кейс 3 — обзор: звуки и музыка для публикуемого выпуска

Отчёт к Кейсу 3 Семинара 14 (`sem-14/ARCHITECTURE.md` §4: джингл, подкладка, 2–3 звука-
разделителя для **публикуемого** выпуска). Каждое утверждение помечено: **прямое чтение**
(первичный источник открыт и процитирован дословно в этой сессии) / **поиск** (вторичный
источник, первичный не открывался или открылся частично) / **не подтверждено** (пробел назван
прямо). Выдумывать запрещено — это правило курса (§8.7 канона семинаров), купленное двумя
ложными фактчеками в предыдущих занятиях.

## §1. Что проверялось и чем

Задание разведено на четыре параллельных направления: (1) свободные и покупные библиотеки
звука/музыки, (2) открытые модели генерации музыки/звука, (3) правовой ландшафт (RIAA/Suno/Udio,
позиция US Copyright Office, EU AI Act), (4) технические нормы подкаста/аудиокниги. Синтез и
прямая кросс-проверка ключевых фактов — самой этой сессией (EU AI Act Art. 50, лицензии
MusicGen/ACE-Step/YuE/Stable Audio Open через HF API и GitHub raw, Udio ToS, пресс-релиз NMPA,
требования Apple Podcasts).

**Повторяющаяся техническая трудность:** страницы с юридическим текстом всё чаще — React/Next.js
SPA без server-side рендера (ACX, BBC Sound Effects, Udio ToS при первой попытке, Pixabay Terms,
Artlist, Openverse about). Отрицательный ответ `WebFetch`/первого `curl` в таких случаях — не
доказательство отсутствия контента ([#225-1] в `notes/mcp-limitations.md`, этот пробел уже
каталогизирован): рабочие обходы, подтверждённые в этой сессии — Wayback Machine snapshot,
поиск встроенного JSON внутри самого HTML-пейлоада (`curl` без JS-исполнения всё равно получает
сырые данные, которые React должен был бы отрендерить), и зеркальные репозитории/карточки с тем
же `license_link`.

## §2. Библиотеки звуков и музыки

| № | Библиотека | Лицензия (ключевая дословная фраза) | Атрибуция | API | Публикуемый курс | Сверка |
|---|---|---|---|---|---|---|
| 1 | **Freesound** | лицензия **на каждый файл отдельно**: CC0 / CC-BY / CC-BY-NC / устаревший Sampling+ | для CC-BY — да, формат ниже | да, `filter=license:...` | Да, если фильтровать CC0/CC-BY и вести список атрибуций; CC-BY-NC исключить | прямое чтение (FAQ + API docs) |
| 2 | **Pixabay Audio** | «If Content contains any recognisable trademarks... you cannot use that Content for commercial purposes»; «You cannot sell or distribute Content... on a Standalone basis» | не требуется (общее правило) | не найдено | Условно да — полный «Content License» юридически обязывающий, прочитан только summary | прямое чтение summary + поиск по деталям |
| 3 | **Openverse** | агрегатор, не хостинг; лицензия = лицензия первоисточника (часто Freesound/Jamendo) | как у первоисточника | да, без ключа | Условно да — проверять лицензию на первичном источнике, не на метке Openverse | поиск (about-страница отдала 403 и `curl`, и WebFetch) |
| 4 | **BBC Sound Effects** | RemArc: «free of charge for personal, educational and research purposes»; «If... advertising-funded or commercially sponsored, then that counts as commercial use» | да, «credit it as the source» | нет | **Нет** для монетизируемого выпуска — донаты/реклама подпадают под «commercial use» | частично прямое чтение (noscript-фрагмент) + поиск (текст RemArc) |
| 5 | **Internet Archive** | «The Internet Archive does not make guarantees as to the copyright status of items» — лицензия у каждого item своя | как у item | да (metadata API) | Условно да — только после проверки лицензии конкретного item | прямое чтение (`help.archive.org/help/rights/`) |
| 6 | **YouTube Audio Library** | «If you're using a track with a Creative Commons license, you must credit the artist»; часть треков — без атрибуции | для CC-меток — да | нет | Не подтверждено для использования **за пределами** YouTube — страница этого не описывает | прямое чтение (support.google.com), но предмет не покрыт |
| 7 | **Incompetech / Kevin MacLeod** | «Licensed under Creative Commons: By Attribution 4.0» | да, конкретная форма (см. ниже) | нет | Да — коммерческое использование разрешено при атрибуции | прямое чтение (FAQ) |
| 8 | **Musopen** | классика: Public Domain, CC0, CC-BY-SA вперемешку; «responsible for determining the copyright status» — на пользователе | для CC-BY-SA — да + share-alike | не найдено | Условно да — PD/CC0 да, CC-BY-SA требует доп. обязательств | поиск (about-страница — 403) |
| 9 | **Epidemic Sound** (платно) | «Any content you publish while you have a free trial or plan is protected, **even after you cancel**» | не нужна | нет (для слушателя) | Условно да — защита только на то, что **опубликовано до отмены**; новые выпуски после отмены — не защищены | прямое чтение (FAQ-фрагмент HTML) + поиск (цены) |
| 10 | **Artlist** (платно) | заявлено (вторично): «any asset downloaded during an active subscription is licensed... forever, even if the subscription is canceled» | не нужна | нет | Условно да **по пересказу** — первичный текст не открыт (403 и curl, и WebFetch) | поиск, не подтверждено прямым чтением |
| 11 | **AudioJungle / Envato** (платно) | Music Standard: «Copies of downloaded or physical products (e.g. apps, DVDs, video games, **audiobooks**) Up to 10,000 copies» | не нужна | нет | Да — покрывает подкаст/аудиокнигу; но «Number of end products: 1» — одна лицензия = один эпизод | прямое чтение (обе страницы лицензий, HTTP 200) |

**Критичные детали, не влезающие в таблицу:**

- **Freesound**, рекомендованная форма атрибуции (дословно): *«This [work] uses these sounds from
  freesound: 'sound1' by user1 (http://freesound.org/s/soundID/) licensed under CCBY 4.0»*. Для
  многих файлов допустим свод-страница в шоу-нотах вместо построчного списка.
- **Incompetech**, форма атрибуции (дословно): *«Title / Kevin MacLeod (incompetech.com) / Licensed
  under Creative Commons: By Attribution 4.0»*, требование — «such that a person who wants to know
  where the music came from should have no difficulty in finding it». Есть платная Standard
  License без атрибуции для случаев типа «television broadcast».
- **BBC Sound Effects**: прямо прочитанный noscript-фрагмент главной страницы — *«use them in your
  own personal/educational projects, **or licence them for use**»* — уже на уровне главной страницы
  разводит бесплатное личное/образовательное использование и платное лицензирование.
- **Epidemic Sound vs Artlist — асимметрия, важная для курса.** Если подкаст продолжает выходить
  новыми выпусками, у Epidemic Sound подписка должна быть непрерывной (защищён только уже
  опубликованный контент); у Artlist по пересказу — лицензия на уже **скачанный** во время
  подписки трек держится и после отмены. Разница существенна для бюджетирования курса, но
  Artlist-версия **не подтверждена первичным текстом** (см. §8).
- **AudioJungle**, SFX лицензируется отдельно от музыки: *«Unlike music, our entire SFX library is
  covered by our SFX Licenses»* — две разные лицензионные линейки на одной площадке.

## §3. Модели генерации музыки и звука

| Модель | Лицензия кода | Лицензия весов | Права на выход | VRAM | CPU / время | Длина, качество | Годится |
|---|---|---|---|---|---|---|---|
| **ACE-Step v1 (3.5B)** | Apache 2.0 | Apache 2.0 | не прописаны отдельно, только дисклеймер об ответственности | **8 ГБ** (после «Memory Optimization Update») | нет полноценного CPU-режима, только `--cpu_offload` при GPU | до 4 мин, структурный контроль; 20 с на A100 на 4 мин трека | джингл (точный контроль) и подкладка (без вокала) |
| **ACE-Step 1.5** | **MIT** (сменилась с Apache-2.0 v1!) | **MIT** | «You can strictly use the generated music for commercial purposes» | **<4 ГБ** | не описан | не зафиксирована дословно — пробел | джингл и подкладка, низкий порог входа |
| **YuE v1** | Apache 2.0 | **Apache 2.0** | «we ENCOURAGE... to sample and incorporate outputs... and even monetize them. The only requirement is to credit» | 24 ГБ (до 80 ГБ для полных 4+ сессий) | нет | «several minutes», полная песня с вокалом; 30 с звука — 150–360 с счёта (медленнее реального времени) | подкладка/полный трек, не джингл (тяжело и медленно) |
| **YuE2** (текущий `main`, дек. 2026) | Apache 2.0 | **CC BY-NC 4.0 + доп. разрешение автора** | физлица — свободно монетизируют; **юрлица/компании — отдельный коммерческий договор** | **24 ГБ**, BF16 | «experimental», время CPU не задокументировано | 48кГц stereo, без квантования, полная песня | подкладка/трек; слишком тяжело для джингла |
| **MusicGen** (Audiocraft, Meta) | **MIT** | **CC-BY-NC 4.0** | не прописаны — только «research»-позиция | **≥16 ГБ** | «you must have a GPU» — официально не поддерживается | 32кГц, пример `duration=8` сек, есть stereo | подкладка-лупы; НЕ для публикуемого коммерческого выпуска |
| **AudioGen** (тот же пакет) | MIT | CC-BY-NC 4.0 | то же | ≥16 ГБ | то же | звуковые эффекты/атмосфера (не музыка), пример 5 сек | звуки-разделители, фон — не коммерчески |
| **MAGNeT** (тот же пакет) | MIT | CC-BY-NC 4.0 | то же | — (та же линейка) | то же | фиксированные 10 / 30 сек варианты, non-autoregressive, быстрее | короткий луп-джингл — технически, но не коммерчески |
| **Stable Audio Open 1.0** | MIT (`stable-audio-tools`) | **Stability AI Community License** — свободно до **$1M/год** выручки | явный пункт: **«You own any outputs generated from the Models»** | не найдено дословно | не описан | до 47 с, 44.1кГц; «not able to generate realistic vocals», лучше для FX | звуки/фактуры, не вокальная музыка |
| **Stable Audio Open Small** | MIT | то же соглашение | то же | не найдено дословно | **да, ARM CPU-оптимизация, готовые TFLite-сборки** | до **11 с**, 44.1кГц; «better at... sound effects and field recordings than music» | лучший кандидат курса для джингла/разделителя — короткий, CPU-дружелюбный |
| **Stable Audio 3** (май 2026) | MIT | то же соглашение + **доп. слой условий Gemma** (композитная цепочка) | то же, «You own any outputs» | — | «less than a few seconds on a MacBook Pro M4» | 180–380 с в примерах | подкладка нужной длины |
| **MusicGen/AudioGen/MAGNeT обучающие данные** | — | — | — | — | — | обучены на лицензированных источниках (Meta Music Initiative, Shutterstock, Pond5 / AudioSet, BBC SFX, FSD50K и др.) | показывает: лицензированное обучение ≠ разрешение на коммерческий вывод — NC выбрана бизнес-решением, не юридической необходимостью |
| **Riffusion** | MIT (код) | **CreativeML OpenRAIL-M** (не MIT!) | «Riffusion claims no rights on the outputs you generate» | — | CPU «supported but is quite slow»; для реального времени нужен GPU | короткие ~5-сек клипы спектрограмм (архитектурно, не дословно подтверждено) | историческая иллюстрация: проект выкуплен Google 24.02.2026, стал закрытым Google Flow Music — инструмент исчез из-под открытой марки |

**Несущий разрыв кода и весов (дословно подтверждён у каждой пары через GitHub `LICENSE` +
HuggingFace API `license`-тег):**
- `audiocraft` (MusicGen/AudioGen/MAGNeT): `LICENSE` — MIT; `LICENSE_weights` — «Attribution-
  NonCommercial 4.0 International».
- Stable Audio Open 1.0/Small, Stable Audio 3: код инструмента (`stable-audio-tools`) — MIT;
  веса — «Stability AI Community License Agreement», порог дословно: *«this Agreement preserves
  free access to the Models for people or organizations generating annual revenue of less than
  US $1,000,000»*; при превышении: *«any licenses granted to You under this Agreement shall
  terminate»*.
- Riffusion: код — MIT; веса (HF-тег) — `creativeml-openrail-m`.

**Версия меняет лицензию в обе стороны — два живых примера одного семинара:**
ACE-Step пошёл от более ограничительной к более свободной (Apache 2.0 → MIT, VRAM 8 ГБ → <4 ГБ
между v1 и 1.5); YuE пошёл в обратную сторону (Apache 2.0 → CC BY-NC 4.0 + отдельный коммерческий
договор для компаний между v1 и YuE2, с явной формулировкой на GitHub: *«2025.01.30 Announcement:
A New Era Under Apache 2.0»* для v1, а на `main` ветке сейчас — другой текст). Закреплять версию
в рецепте — не перестраховка, а условие, без которого «проверено один раз» не значит «действует
и сейчас».

## §4. Правовой разбор по вариантам

**А. Свободная библиотека.** Законно для публикации, если выполнено одно из двух: (а) файл —
CC0 (Freesound, часть Musopen/Internet Archive) — атрибуция не нужна; (б) файл — CC-BY
(Freesound, Incompetech, часть YouTube Audio Library) — нужен **именной список атрибуций**,
ведущийся файлом на каждый выпуск, с автором/названием/лицензией/ссылкой. CC-BY-NC и
Sampling+ — исключить программно (Freesound API это умеет: `filter=license:...`). BBC Sound
Effects — отдельный риск: формулировка RemArc прямо включает «advertising-funded or commercially
sponsored» в определение коммерческого использования, то есть курс с рекламой/донатами в будущем
подпадает под лицензирование через Pro Sound Effects, а не под бесплатный личный/образовательный
доступ.

**Б. Покупная библиотека.** Законно, если куплена лицензия, покрывающая формат «аудиокнига/
подкаст» и достаточный тираж. AudioJungle Music Standard прямо называет «audiobooks» среди
покрываемых продуктов (до 10 000 копий), но **одна лицензия = один конечный продукт** — для
многосерийного подкаста с одним и тем же треком в разных эпизодах это требует отдельного
уточнения в полном тексте лицензии (не открыт построчно в этой сессии). Подписочные сервисы
(Epidemic Sound, Artlist) требуют отдельного решения: продолжать ли подписку бессрочно (Epidemic
Sound защищает только уже опубликованное) или рассчитывать на разовую закупку с «вечной»
лицензией на скачанное (заявление Artlist, не подтверждённое первично).

**В. Генерация моделью.** Законность раскладывается на три независимых вопроса, которые курс
обязан не путать:
1. *Лицензия весов* — CC-BY-NC закрывает коммерческое использование (MusicGen/AudioGen/MAGNeT,
   YuE2-веса), Apache-2.0/MIT и «Stability AI Community License» (до $1M выручки) — открывают.
2. *Права на сгенерированный выход* — не всегда совпадают с лицензией весов: Stable Audio Open
   прямо пишет «You own any outputs», Riffusion — «claims no rights on the outputs», YuE2 прямо
   разводит физлиц (свободная монетизация) и юрлиц (нужен отдельный коммерческий договор) **при
   одной и той же NC-лицензии весов**. У MusicGen/AudioGen/MAGNeT права на выход вообще не
   прописаны отдельно — молчание, не разрешение.
3. *Происхождение обучающих данных* — отдельный от (1) и (2) вопрос. US Copyright Office сам
   развёл его на два разных доклада: Part 2 (копирайт на сам AI-выход — «material generated
   wholly by AI is not copyrightable», январь 2025, прямо прочитано) и незавершённый Part 3
   (обучение на копирайтном материале — «AI training is not categorically fair use... a matter
   of context and degree», pre-publication с мая 2025, статус на октябрь 2026 — всё ещё
   pre-publication). **Отсутствие копирайта на AI-выход НЕ означает, что публикация безопасна** —
   это ответ на вопрос (2), а не на вопрос (3), и именно вопрос (3) — предмет текущих исков.

**Suno/Udio — отдельный, самый острый случай варианта «В», статус на декабрь 2026 фрагментирован
и меняется быстрее, чем пишется методичка:**
- UMG ↔ Udio: иск **урегулирован 29.10.2025**, совместная лицензированная платформа — заявлен
  запуск в 2026, но **пока не запущена** (поиск, Music Business Worldwide/Variety).
- Sony Music ↔ Udio: **продолжается**; есть процессуальные сроки на декабрь 2026 (поиск).
- Sony + UMG ↔ Suno: **не урегулирован и эскалировал** — 18.09.2026 подан **новый, второй иск**
  против модели Suno v6 (которая заявлена как обученная «лицензированно»), с формулировкой истцов
  «the fruit of the same poisoned tree» (поиск, несколько изданий синхронно).
- Инди-артист **Zachary T. Bishop (Zanther) против Udio, 4.12.2026** — иск о том, что промпт
  «Song in the style of Zanther» воспроизвёл ядро хора конкретной песни; показывает, что сделки с
  мейджор-лейблами **не закрывают риск** по каталогам инди-артистов (поиск).
- **Прямое чтение действующих Условий Udio (`udio.com/terms-of-service`, встроенный JSON в
  HTML-пейлоаде, декабрь 2026):** *«you may use Output solely for your personal and
  non-commercial purposes, provided that you may not download any copies of your Output from the
  App for any purpose»*; отдельно — *«exploit the Services, any Output, or the outputs of other
  users for any commercial purpose»* — в списке прямо запрещённых действий. **Вывод: на момент
  проверки у Udio нет действующего официального пути превратить сгенерированный трек в легальный
  публикуемый актив — только у будущего, пока не запущенного, совместного сервиса с UMG.** Этот
  вывод соответствует [VFY-day-of]-случаю: условия менялись уже несколько раз за год, перед
  реальной сборкой выпуска нужна повторная проверка.
- Suno Pro/Premier (прямое чтение `suno.com/terms`): *«Suno hereby assigns to you all of its
  right, title and interest in and to any Output... generated from Submissions made by you»*, но
  коммерческое использование — *«solely to the extent... provided you have obtained a permitted
  download»*, и число разрешённых скачиваний в месяц зависит от тарифа (конкретные цифры —
  на странице аккаунта, не в самих Условиях). Free-тир — *«only use... for your lawful, personal
  and non-commercial purposes»*.

**Г. Без музыки вообще.** Полноправный, юридически нулевой по риску вариант. Поддержан не только
экономией, но и инженерным аргументом о разборчивости речи (см. §5, §6) — громкая/неудачная
подкладка систематически названа слушателями причиной жалоб на мониторинге общественного ТВ/радио
(PBS, SVT), то есть отказ от музыки не «бедный», а предсказуемо безопасный выбор для короткого
выпуска.

**EU AI Act — обязанность раскрытия синтетического контента (прямое чтение статьи и статьи о
применении, артикуляционные ресурсы на базе официального текста):**
> Ст. 50(2): *«Providers of AI systems, including general-purpose AI systems, generating
> synthetic audio, image, video or text content, shall ensure that the outputs of the AI system
> are marked in a machine-readable format and detectable as artificially generated or
> manipulated.»*
> Ст. 50(4): *«Deployers of an AI system that generates or manipulates image, audio or video
> content constituting a deep fake, shall disclose that the content has been artificially
> generated or manipulated.»* С исключением: *«Where the content forms part of an evidently
> artistic, creative, satirical, fictional or analogous work or programme, the transparency
> obligations... are limited to disclosure of the existence of such... content in an appropriate
> manner that does not hamper the display or enjoyment of the work.»*
> Ст. 113: *«It shall apply from 2 August 2026»* — применительно к Chapter IV (где лежит
> Ст. 50) это общая дата применения, не в списке более ранних/поздних исключений (a)/(b)/(c).

Дата **02.08.2026**, уже записанная в материалах курса, **подтверждена прямым чтением**.
Обязанность машиночитаемой маркировки (п.2) лежит на **провайдере модели** (Suno/Udio/Stability
AI и т.п.), а не на подкастере напрямую; подкаст/аудиокнига курса как «evidently... analogous
work» подпадает под смягчённый режим п.4 (если там вообще есть deepfake-элемент), а не под
полную покадровую маркировку.

## §5. Технические нормы подкаста и аудиокниги

| Параметр | ACX (аудиокнига) | Apple Podcasts | Spotify (подкаст) | EBU R128 (broadcast) |
|---|---|---|---|---|
| Громкость | **RMS -23…-18 дБ** | **-16 LKFS ±1 дБ** | **не нормировано** (прямое чтение Podcast Delivery Spec v1.10 — ни слова «LUFS»/«loudness») | **-23 LUFS ±1 LU** (±0.5 LU кроме live) |
| Пик | **≤ -3 дБ** | **≤ -1 дБ FS** true peak | не нормирован | **≤ -1 dBTP** |
| Шумовой пол | **≤ -60 дБ RMS** | не нормирован | не нормирован | — |
| Room tone (голова/хвост) | **≤ 5 сек** (не 0,5–1 сек — распространённое заблуждение) | — | — | — |
| Формат/битрейт | **192 kbps+ CBR MP3, 44.1кГц**, моно рекомендован | WAV/FLAC 44.1кГц+ или MP3 (моно 96–128, стерео 128–256 kbps) | MP3 128kbps+ или AAC-LC, до 12 ч/эпизод | — |
| Структура | 1 файл = 1 глава, диктор — **обязательно человек** («ACX doesn't accept text-to-speech») | — | — | — |

**EBU R128 vs подкаст-таргеты — разные целевые уровни для разных сред, подтверждено самим EBU**
(документ R128 s2 «Loudness in Streaming», ноябрь 2023, прямое чтение): *«Typically, these
[streaming] services use a higher Target Loudness Level than specified in Broadcast Loudness
standards»*, с допустимым промежуточным диапазоном *«in the range of −20.0 to −16.0 LUFS»* для
мобильных/шумных сценариев прослушивания. То есть -16 LUFS Apple Podcasts — не произвол площадки,
а EBU-признанная адаптация к типу устройства, а -23 LUFS R128 — расчёт на контролируемую
broadcast-среду.

**Громкость подкладки относительно голоса (ducking) — формальной нормы нет ни у одной площадки.**
Устоявшийся диапазон практики — **15–25 дБ** ниже пиков голоса (прямо процитированный источник
сам называет это «a rough guide, not a standard»); частотная причина (поиск, вторично) — речь и
музыка конкурируют за одну и ту же midrange-полосу (500–4000 Гц), что вызывает маскировку.

**Длина джингла — тоже только практика, не стандарт площадки.** Устоявшийся диапазон — **15–30
сек** на всё интро (с разбивкой: 10–15 сек короткий формат, до 20–30 сек максимум; свыше 30 сек —
риск потери слушателя), отдельно для чисто музыкальной части — **5–15 сек**.

**ACX про тишину между главами и музыку под текстом — формальных пунктов НЕТ** (важная поправка
к предположению задания): официальная спецификация требует «1 файл = 1 глава» и room-tone-предел
на голове/хвосте **каждого файла** (это функциональный аналог межглавной паузы, но не отдельно
названное число секунд), а правило «музыка только в intro/outro, не под текстом» — распространённая
практика продюсеров, не отдельный технический пункт спеки.

## §6. Провалы — с первичными источниками

| Случай | Дата | Что в нём | Источник |
|---|---|---|---|
| NMPA → Spotify, takedown-кампания | 04.02.2025 | **2 500+** уведомлений о нарушении за немаркированную музыку в подкастах; цитата президента NMPA: *«Spotify has thousands of unlicensed songs in its podcasts, which it has done nothing to remedy»* | прямое чтение пресс-релиза NMPA |
| Удаление подкастов по итогам чистки | 2025 | ряд шоу исчез из Spotify после кампании NMPA (точечные кейсы названы в прессе) | поиск (Billboard, recordoftheday.com) |
| Sony + UMG → Suno, новый иск | 18.09.2026 | второй иск против Suno v6 — «the fruit of the same poisoned tree»; 60 202+ записей | поиск (Music Business Worldwide, Variety) |
| Zanther → Udio | 04.12.2026 | промпт «Song in the style of Zanther» воспроизвёл ядро хора конкретной песни — риск сохраняется даже после сделок с мейджор-лейблами | поиск |
| Udio ToS — запрет на любую коммерцию и скачивание output | декабрь 2026 | *«you may not download any copies of your Output from the App for any purpose»* | **прямое чтение** (`udio.com/terms-of-service`) |
| CC-BY-NC веса MusicGen/AudioGen/MAGNeT | постоянно | коммерческая монетизация выхода — нарушение условий лицензии; документированного случая судебного применения **не найдено** — риск, не прецедент | прямое чтение лицензии, поиск по применению (не найдено) |
| YuE: смена лицензии весов между версиями | v1 (янв. 2025) → YuE2 (2026) | Apache 2.0 → CC BY-NC 4.0 + отдельный коммерческий договор для компаний — закреплённая в рецепте версия модели перестаёт быть законной при обновлении без перепроверки | прямое чтение README/LICENSE обеих версий |
| Riffusion — исчезновение инструмента из-под открытой марки | ребрендинг 2025, покупка Google объявлена 24.02.2026, переименован в Google Flow Music 17.04.2026 | открытый проект стал закрытым продуктом крупного игрока — класс риска «инструмент исчез из-под процесса», как Flowise в дуге С7–С12 | поиск (несколько источников согласуются) |
| PBS Ombudsman — жалобы на громкую подкладку | долгоиграющая, фиксируется письмами | *«...couldn't stand to watch more because of the non-stop, obnoxious, heavy-handed music»*; *«so loud at times... that it drowns out and dominates the narrative»*; названо *«a long-running complaint»* | прямое чтение (PBS ombudsman blog) |
| SVT Play — дакинг снижает жалобы | arXiv 2208.08960 | фоновая музыка/звуки — исторически самый частый тип жалобы зрителей SVT; внедрение dialogue-enhancement снизило число жалоб (точные цифры — PDF не распарсился, пробел) | поиск (аннотация доступна, полный текст PDF не прочитан) |

## §7. Что это меняет в плане

**Вопрос-дизайн кейса (четыре настоящих варианта, довод ЗА каждый — без протечки вердикта):**

| Вариант | Довод ЗА |
|---|---|
| А. Взять из свободной библиотеки | ноль стоимости, мгновенный доступ, при фильтрации по CC0 — вообще без атрибуционной нагрузки |
| Б. Купить в платной библиотеке | предсказуемый охват по тиражу/площадке одной покупкой, не нужно самому разбирать лицензию каждого файла |
| В. Сгенерировать моделью | точный контроль длины и темпа под монтаж — не нужно искать «подходящий по длине» готовый трек |
| Г. Обойтись без музыки | нулевой юридический риск и гарантированная разборчивость речи без борьбы с подкладкой |

Все четыре — реалистичные инженерные решения одной и той же задачи (джингл/подкладка/звук-
разделитель), ни один не решает только подзадачу — это полноценное сравнение по §6
`proektirovanie-keysa-i-voprosa.md`, не соломенное чучело.

**Несущий провал кейса** — не «какая-то одна модель запрещена», а структурная путаница, которую
кейс должен снять: **лицензия кода ≠ лицензия весов ≠ права на сгенерированный выход**, и
дополнительно **лицензия весов может смениться между версиями в любую сторону** (ACE-Step:
ограничительная → свободная; YuE: свободная → ограничительная, в обе стороны один семестр).
«Работает» и «можно применять» — разные проверки, выполняемые в разных местах (GitHub `LICENSE`,
HuggingFace `license`-тег карточки весов, явный пункт карточки про outputs) — и ни одна из трёх
не выводится из других.

**Граница варианта Г** (прямой формой, из материала §5–§6): когда подкладка не нужна вовсе —
если выпуск короткий и музыка систематически мешает разборчивости речи (эмпирически подтверждено
многолетней жалобной линией PBS и измеренным эффектом дакинга у SVT), сама эта граница — не
гипотеза курса, а задокументированная практика индустрии.

**Что мерить в замере слоёв (§8 замер 3 `ARCHITECTURE.md`) — с поправкой по нашему стенду.**
Стенд без видеокарты (`sem-14/ARCHITECTURE.md` §9): из разобранных моделей **ACE-Step 1.5
(<4 ГБ) и особенно Stable Audio Open Small (CPU/ARM-оптимизация, до 11 с)** — единственные
реалистичные кандидаты для настоящего прогона без GPU; MusicGen/AudioGen/MAGNeT (≥16 ГБ, «you
must have a GPU»— официально не CPU) и YuE2 (24 ГБ) на этом стенде не воспроизводятся. Замер
обязан зафиксировать: лицензию каждого файла **до** генерации (не после), время генерации на
нашем процессоре (а не только обещанное время на A100/RTX), и годность результата под подкладку
по ряду ducking (15–25 дБ ниже голоса — практика, не стандарт, но измеримая величина).

## §8. Пробелы и риски

| Пробел | Что сделано | Что осталось |
|---|---|---|
| Полный юридический текст Pixabay Content License | прочитан summary | полный текст — JS, не открылся ни `curl`, ни WebFetch |
| Artlist «вечная лицензия после отмены» | найдено только вторичным поиском | первичный Terms — 403 и у curl, и у WebFetch; верифицировать перед бюджетированием |
| Openverse / Musopen — охват и точные условия | поиск | about-страницы обеих — 403 при прямом чтении |
| ACX текущая (2026) страница требований | обойдено через Wayback-снэпшот 2023 + независимые источники, числа совпадают | живая страница 2026 не открылась (JS); не исключено точечное обновление после 2023 |
| Статус исков Sony/Warner против Udio | найдено расходящееся описание в разных источниках (один говорит «оба урегулированы», другой — «Sony и Warner ещё судятся») | явное расхождение не разрешено — требует [VFY-day-of] перед тем, как называть статус на кадре |
| VRAM Stable Audio Open 1.0/Small дословно | не найдено ни в карточке, ни в README | нужен отдельный тест на нашем или чужом стенде |
| CPU-время ACE-Step 1.5, HeartMuLa, Stable Audio Open Small дословно в секундах | не процитировано первично | прогон Фазы 0 — первый источник настоящих чисел |
| EU AI Act — дедлайн машиночитаемой маркировки GPAI (02.12.2026) | найден как «pending adoption» | статус принятия не подтверждён прямым чтением акта Совета ЕС |
| AudioSeal/маркировка — устойчивость к перекодированию именно НАШЕГО пайплайна | общий консенсус исследований («none... robust enough to withstand all tested distortions») | не измерено на наших файлах — предмет Кейса 4, не Кейса 3 |
| Эффект SVT dialogue-enhancement численно | аннотация подтверждает факт снижения жалоб | PDF (arXiv 2208.08960) не распарсился — конкретный % снижения не процитирован |

## §9. Источники

| URL | Что подтверждает | Сверка |
|---|---|---|
| `freesound.org/help/faq/`, `/docs/api/` | лицензии per-file, атрибуция, API-фильтр по лицензии | прямое чтение |
| `pixabay.com/service/license-summary/` | краткая сводка Content License | прямое чтение (summary) |
| `help.archive.org/help/rights/` | архив не гарант лицензии, лицензия per-item | прямое чтение |
| `support.google.com/youtube/answer/3376882` | YouTube Audio Library — два типа треков | прямое чтение |
| `incompetech.com/music/royalty-free/faq.html` | CC-BY 4.0, форма атрибуции | прямое чтение |
| `audiojungle.net/licenses/standard`, `/licenses/music` | модель покупки, покрытие «audiobooks», «1 end product» | прямое чтение |
| `web.archive.org/.../sound-effects.bbcrewind.co.uk` (noscript) | личное/образовательное vs коммерческое | прямое чтение (частично) |
| `raw.githubusercontent.com/facebookresearch/audiocraft/main/LICENSE`, `/LICENSE_weights`, `/model_cards/*_MODEL_CARD.md` | MIT код / CC-BY-NC-4.0 веса MusicGen/AudioGen/MAGNeT, «you must have a GPU», 16 ГБ | прямое чтение |
| `huggingface.co/api/models/facebook/musicgen-small` и аналоги | license-тег HF, кросс-проверка | прямое чтение (API) |
| `raw.githubusercontent.com/ace-step/ACE-Step/main/LICENSE`, `/README.md` | Apache 2.0 (v1), VRAM 8 ГБ, RTF-таблица | прямое чтение |
| `huggingface.co/api/models?search=ACE-Step` | MIT у ACE-Step 1.5 (смена лицензии) | прямое чтение (API) |
| `raw.githubusercontent.com/multimodal-art-projection/YuE/main/README.md` | YuE2: 24 ГБ VRAM, лицензия весов CC-BY-NC+доп.разрешение | прямое чтение |
| `huggingface.co/api/models?search=m-a-p/YuE` | Apache-2.0 (v1 чекпоинты) vs CC-BY-NC-4.0 (YuE2) | прямое чтение (API) |
| `huggingface.co/stabilityai/stable-audio-open-1.0` (через WebFetch) + зеркала `Comfy-Org/...`, `joeriben/...` | Stability AI Community License, порог $1M, «You own any outputs» | прямое чтение (WebFetch + зеркало LICENSE) |
| `raw.githubusercontent.com/riffusion/riffusion/main/README.md`, `LICENSE` | MIT код, CPU «supported but... slow» | прямое чтение |
| `huggingface.co/api/models/riffusion/riffusion-model-v1` | `license:creativeml-openrail-m` (веса ≠ код) | прямое чтение (API) |
| `artificialintelligenceact.eu/article/50/`, `/article/113/` | текст Art. 50(2)/(4), дата применения 02.08.2026 | прямое чтение |
| `nmpa.org/nmpa-announces-extensive-podcast-takedown-action-against-spotify/` | 2500+ takedown-уведомлений, цитата Israelite, дата 04.02.2025 | прямое чтение |
| `udio.com/terms-of-service` (встроенный JSON в HTML) | запрет на коммерцию и скачивание output | прямое чтение |
| `suno.com/terms` | права на output по тарифам, лимит скачиваний | прямое чтение |
| `podcasters.apple.com/support/893-audio-requirements` / `/audio-requirements` | -16 LKFS ±1дБ, -1dBFS peak, форматы | прямое чтение |
| `creators.spotify.com` / официальный Podcast Delivery Specification v1.10 PDF | отсутствие LUFS-нормы у Spotify для подкастов | прямое чтение |
| `tech.ebu.ch/docs/r/r128.pdf`, `/r128s2.pdf` | -23 LUFS ±1LU, -1dBTP; признание разрыва с -16…-20 LUFS у стриминга | прямое чтение (PDF) |
| `web.archive.org/web/20230925.../acx.com/help/acx-audio-submission-requirements` | RMS -23…-18дБ, peak -3дБ, noise floor -60дБ, room tone ≤5с, 192kbps CBR | прямое чтение (Wayback) |
| PBS Ombudsman blog («The Mailbag: Hey PBS, turn the music down») | цитаты зрителей о громкой подкладке | прямое чтение |
| arXiv 2208.08960 (SVT Play dialogue enhancement) | факт снижения жалоб после дакинга | поиск (аннотация), PDF не распарсился |
| US Copyright Office, «Copyright and AI, Part 2: Copyrightability» (янв. 2025) | AI-выход без человеческого вклада не защищён копирайтом | прямое чтение (PDF) |
| US Copyright Office, Part 3 (обучение) | статус «pre-publication» на окт. 2026 | поиск, сам текст не открыт |
| Music Business Worldwide, Variety, Billboard (RIAA/Suno/Udio статус) | фрагментированный статус урегулирований 2025–2026 | поиск, расхождения между источниками — см. §8 |

Все утверждения без отметки «прямое чтение» в этой таблице — «поиск»; ни одна цифра из графы
«поиск» не выносится на кадр или в главу без повторной проверки первичным источником, согласно
правилу §8.7 канона семинаров.
