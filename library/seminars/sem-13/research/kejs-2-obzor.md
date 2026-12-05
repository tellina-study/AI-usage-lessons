---
семинар: 13
кейс: 2
issue: 358
фаза: обзор-сессия (§2.1 PLAN-RABOT-PO-KEYSAM.md)
дата: 2026-11-28
---

# Кейс 2 — обзор: изменение инструкцией, маской или операцией

Выполнено по PLAN-RABOT-PO-KEYSAM.md §2.1. Правило §0.4: сверка — только прямым чтением
(`curl -s -L`), WebSearch использован исключительно для поиска адресов, не для подтверждения.

## 1. Анкер 1 — дорисовка деталей Луны телефоном Samsung (2023)

### 1.1 Разбор ibreakphotos (Reddit, март 2023)

**Источник.** `https://www.reddit.com/r/Android/comments/11nzrb0/samsung_space_zoom_moon_shots_are_fake_and_here/`
(автор `ibreakphotos`, сабреддит `r/Android`, заголовок «...and here is the proof»).

**Техническая ловушка (зафиксирована, см. `notes/mcp-limitations.md` [#358-1]).** Прямой
`curl` на `www.reddit.com`, `old.reddit.com` и неофициальный `.json`-эндпоинт этого же поста —
во всех трёх случаях **403 с телом-заглушкой «Blocked»**, независимо от User-Agent и формата
запроса. Это блокировка сети/хоста, не отсутствие источника (§0.4: «источника не существует»
нельзя заключать из отказа чтения). Обход — Wayback Machine: снэпшот
`http://web.archive.org/web/20260924035047/https://www.reddit.com/r/Android/comments/11nzrb0/...`
(подтверждён доступным через `archive.org/wayback/available`) отдал **HTTP 200** и полный HTML
с текстом поста — то есть то же самое прямое чтение исходной страницы, снятое раньше архивом,
а не пересказ WebFetch.

**Что подтверждено прямым чтением тела поста:**

> I downloaded this high-res image of the moon from the internet... I downsized it to 170x170
> pixels and applied a gaussian blur, so that all the detail is GONE. This means it's not
> recoverable, the information is just not there... I full-screened the image on my monitor...
> moved to the other end of the room... Zoomed into the monitor and voila... In the side-by-side
> above, I hope you can appreciate that Samsung is leveraging an AI model to put craters and other
> details on places which were just a blurry mess... CONCLUSION: The moon pictures from Samsung
> are fake. Samsung's marketing is deceptive. It is adding detail where there is none (in this
> experiment, it was intentionally removed).

Автор отдельно цитирует встречное заявление Samsung внутри своего поста: *«No image overlaying
or texture effects are applied when taking a photo...»* — и прямо указывает, что это заявление
технически может быть верным при узком прочтении слова «overlay», но не снимает его вывода про
добавление детали ИИ-моделью там, где её физически не было.

### 1.2 Официальная страница Samsung

**Источник.** `https://www.samsungmobilepress.com/articles/how-samsung-galaxy-cameras-combine-super-resolution-technologies-with-ai-technology-to-produce-high-quality-images-of-the-moon`
(Samsung Mobile Press, официальный пресс-ресурс производителя, дата публикации на странице —
15 марта 2023). HTTP 200 на прямой `curl`, без блокировок.

**Что подтверждено прямым чтением:**

> Since the introduction of the Galaxy S21 series, Scene Optimizer has been able to recognize the
> moon as a specific object during the photo-taking process, and applies the feature's detail
> enhancement engine to the shot... The engine for recognizing the moon was built based on a
> variety of moon shapes and details, from full through to crescent moons... It uses an AI deep
> learning model to detect the presence of the moon and identify the area it occupies.

**Вывод по анкеру 1.** Подтверждается **частично и честно, без натяжки**: производитель на
собственной странице признаёт, что после многокадрового Super Resolution к распознанной Луне
применяется отдельный «detail enhancement engine» на основе AI-модели, **обученной на наборе
изображений Луны** — то есть деталь добавляется моделью, а не только восстанавливается оптикой.
Samsung не использует слова «добавляем несуществующее» и отдельно отрицает именно «image
overlaying or texture effects» — то есть в точной формулировке «производитель прямо признал,
что обработка добавляет детали» есть нюанс: признание есть на уровне механизма (AI detail
enhancement engine, обученный на формах Луны), но не на уровне риторики. Для кейса это
достаточно и даже удобнее тезиса-прямой-цитаты: двойная формулировка («наш ИИ дорисовывает» vs
«мы не накладываем текстуру») — сама по себе материал про то, как легко спорить о словах вместо
результата.

## 2. Анкер 2 — суд King County, Washington, дело Puloka (2024)

Два независимых новостных источника прочитаны прямым `curl` (без блокировок, оба 200):

**Источник A** — Greenberg Traurig LLP, юридический alert:
`https://www.gtlaw.com/en/insights/2024/5/washington-court-rejects-novel-use-of-ai-enhanced-video-in-trial`
(23 мая 2024).

> In *State of Washington v. Puloka*, the state of Washington charged Defendant Joshua Puloka
> with three counts of murder stemming from a 2021 shooting. The shooting was captured on a
> bystander's smartphone and the unaltered 10-second-long source video... had been entered into
> evidence. The defense, however, also sought to admit an AI-enhanced version of the video...
> through the use of an AI-video editing tool in the Topaz Labs AI program...
> According to the state's expert — a certified forensic video analyst — the AI tools the
> defense used made accepted forensic analysis of the video impossible... the video added 16
> times the number of pixels as existed in the original video, using an algorithm and
> enhancement method unknown and unreviewed by any forensic video expert, added information
> that was not in the original files, removed artifacts on individual images, and altered shapes
> and colors in the video... the court rejected the defendant's proffer of the AI-enhanced video,
> finding that the proposed evidence failed to meet the Frye standard.

**Источник B** — Tech Times (независимое технологическое издание):
`https://www.techtimes.com/articles/303183/20240402/ai-enhanced-videos-evidence-court-washington-state-judge.htm`
(2 апреля 2024).

> A Washington State Judge has officially barred artificial intelligence-enhanced videos from
> being used as evidence, after deeming the tech as an "opaque" method... according to the order
> signed by King County Superior Court Judge Leroy McCullogh... the Court determined that
> allowing the admission of AI-enhanced evidence would confuse the problems, muddy eyewitness
> testimony, and possibly result in a drawn-out trial within a trial concerning the AI model's
> non-peer-reviewable procedure... The King County Prosecutor's Office claims that forensic
> specialists examined the AI-enhanced version of the film and discovered visual data that was
> absent from the original.

**Вывод по анкеру 2 — точно ЧТО исключено и ПОЧЕМУ (оба источника согласуются):**

- **Исключено:** не сама съёмка (неизменное 10-секундное видео свидетеля уже было в
  доказательствах и осталось), а **версия того же видео, обработанная ИИ-инструментом
  Topaz Labs** (+ Adobe) по заказу защиты — она допущена не была.
- **Почему:** ИИ-улучшение не прошло стандарт Frye (новая научная методика должна быть
  общепринята в соответствующем научном сообществе) — улучшение добавило в 16 раз больше
  пикселей, чем было в оригинале, добавило информацию, которой не было в исходных файлах,
  убрало артефакты отдельных кадров и изменило формы и цвета; метод — «opaque»/непрозрачный,
  непроверяемый методом peer review. Отдельно суд учёл риск путаницы присяжных и «суда внутри
  суда» о самой технологии (аналог ER 403 — доказательная ценность против риска искажения
  разбирательства).
- Оба анкера **подтверждены** прямым чтением; цена кейса через них называется.

## 3. Режим маски у моделей рабочей тройки и у шлюза

### 3.1 Перечитан каталог шлюза прямым запросом (2026-11-28)

`curl -s https://openrouter.ai/api/v1/models` → рабочая тройка присутствует с точными id,
без сдвига относительно §0.2:

- `google/gemini-3-pro-image`
- `google/gemini-3.1-flash-image`
- `openai/gpt-5.4-image-2`

`supported_parameters` каждой модели по данным каталога — без `mask`/`markup` в списке ни у
одной из трёх:

| модель | supported_parameters (релевантная часть) |
|---|---|
| `google/gemini-3-pro-image` | `include_reasoning, max_tokens, reasoning, response_format, seed, stop, structured_outputs, tool_choice, tools, temperature, top_p` — **mask/markup нет** |
| `google/gemini-3.1-flash-image` | `include_reasoning, max_tokens, reasoning, reasoning_effort, response_format, seed, structured_outputs, temperature, top_p` — **mask/markup нет** |
| `openai/gpt-5.4-image-2` | `include_reasoning, logprobs, max_tokens, reasoning, reasoning_effort, response_format, seed, structured_outputs, top_logprobs, verbosity` — **mask/markup нет** |

### 3.2 Собственные страницы моделей (прямой `curl` на `openrouter.ai`, все три — 200)

- `https://openrouter.ai/google/gemini-3-pro-image` — собственное описание (Nano Banana Pro)
  говорит про «localized edits», но **не упоминает маску/markup** как вход.
- `https://openrouter.ai/google/gemini-3.1-flash-image` — собственное описание (Nano Banana 2)
  упоминает только `image_config` для соотношения сторон, **маски нет**.
- `https://openrouter.ai/openai/gpt-5.4-image-2` — собственное описание не упоминает маску
  вообще.

**Важная находка, не дающая ложного «нет совсем никогда».** На страницах двух моделей трио
встречается фраза *«...mask- and ink-based editing...»* — но это описание **другой, более
новой модели в том же семействе, Nano Banana 2.1** (отдельная карточка «похожая модель» на
странице, не описание самой `gemini-3-pro-image`/`gemini-3.1-flash-image`). В рабочую тройку
§0.2 эта модель не входит и в каталоге замеров не используется — упомянуто честно, чтобы не
создать впечатление, что ни у одной модели шлюза маски нет вообще никогда.

### 3.3 Документация шлюза (прямой `curl` на `https://openrouter.ai/docs/guides/overview/multimodal/image-generation`, 200)

У шлюза **есть** параметр, по смыслу равный маске — он называется `markup`, не `mask`:

> markup — a transparent PNG overlay (same dimensions as the first reference image) that marks
> where an edit applies. Image-to-image only; honored by models with markup-guided editing
> (OpenAI gpt-image-2.6).

Документация прямо называет единственную модель, которая этот параметр поддерживает —
**`OpenAI gpt-image-2.6`**. Этого id в живом каталоге `/api/v1/models` на 2026-11-28 нет как
отдельной записи (возможно, это внутренний движок, а не отдельно адресуемая модель шлюза); и
даже если он доступен, это **не `openai/gpt-5.4-image-2`** из рабочей тройки — собственное
описание `gpt-5.4-image-2` говорит, что оно использует «image generation capabilities from
GPT Image 2» (без «.6»), и `markup` в его `supported_parameters` нет (см. 3.1).

### 3.4 Итоговая строка (требуемый формат §2.1 п.2)

**Маски нет ни у одной модели рабочей тройки — вариант «маска» в замере §7 строка 2 собирается
склейкой** (вырезать область операцией → дорисовать только её инструкцией модели → вклеить
назад операцией), как и предусмотрено брифом эксперимент-сессии (PLAN-RABOT-PO-KEYSAM.md §2.2,
вариант B). У шлюза параметр `markup` формально существует, но заявлен только для одной модели
за пределами рабочей тройки (`gpt-image-2.6`) — для замера это не меняет вывод.

Этот исход ARCHITECTURE.md §9 п.2 (вступление плана) называет не угрозой кейсу, а его
усилением: при склейке за пределами области правки остаются буквально те же байты, и тезис
«вне маски не изменилось ничего» доказывается тривиально до всякого замера пикселей — контраст
с вариантом A (инструкция без маски) становится резче.

## 4. Как это используется в эксперимент-сессии

- Анкер 1 (Луна) — цитируемый пример «добавление детали поверх отсутствующей информации» для
  слайда про инструкцию/варианты A-C; цитата Samsung про детальный enhancement engine — опора
  для формулировки, что это признание механизма, а не признание слова «фальсификация».
  Двойная риторика (Samsung отрицает «overlay», но подтверждает AI-движок) — материал для
  раздела §2 строения («что работает / что не работает» в восприятии производителя vs по факту).
- Анкер 2 (Puloka) — опора для рамки «что суд считает недопустимым вмешательством модели в
  данные» (добавление отсутствовавшей информации, непрозрачность метода) — рядом с метрикой
  «доля изменившихся точек вне области» эксперимент-сессии: претензия суда и наша метрика
  измеряют близкий по смыслу эффект (новая информация там, где её не было).
- Решение по маске закрывает «Что остаётся неизвестным» п.2 плана (§5.2) — вариант-склейка
  подтверждён как путь по умолчанию, эксперимент-сессия может начинать сразу с шага 0 (риск §6,
  узел Edit Image) без дополнительной проверки документации моделей.
