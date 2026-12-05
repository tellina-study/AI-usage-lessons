---
seminar: 13
kejs: 4
title: "Кейс 4 — обзор-сессия: чем ручаемся перед выпуском"
issue: 358
knowledge_cutoff_agent: "январь 2026"
today: "2026-11-28"
method: "curl -s -L прямым чтением первоисточников (официальные блоги/документация/судебные акты/GitHub releases); WebSearch использован только для поиска адресов (п.2), не для подтверждения фактов. grep по кириллице не применялся — весь текст либо на английском, либо цитируется вручную."
status: собран
---

# Кейс 4 — обзор-сессия: чем ручаемся перед выпуском

Отчёт по §4.1 `PLAN-RABOT-PO-KEYSAM.md`. Все четыре пункта — прямым чтением (`curl`), без
WebFetch/WebSearch в роли подтверждения. Везде ниже: URL, что именно прочитано, точная
цитата, вывод.

---

## 1. Сверка двух анкеров

### 1.1 Приостановка генерации людей, Google Gemini, февраль 2024 — ПОДТВЕРЖДЕНО

**Источник:** официальный блог Google, `https://blog.google/products/gemini/gemini-image-generation-issue/`
(HTTP 200, прочитан прямым `curl`). Заголовок «Gemini image generation got it wrong. We'll
do better.», автор Prabhakar Raghavan (SVP), дата **23 февраля 2024**.

**Признание — точная цитата:**

> "It's clear that this feature missed the mark. Some of the images generated are inaccurate
> or even offensive. We're grateful for users' feedback and are sorry the feature didn't work
> well. We've acknowledged the mistake and temporarily paused image generation of people in
> Gemini while we work on an improved version."

**Причина — точная цитата (две вещи, обе названы):**

> "First, our tuning to ensure that Gemini showed a range of people failed to account for
> cases that should clearly not show a range. And second, over time, the model became way
> more cautious than we intended and refused to answer certain prompts entirely — wrongly
> interpreting some very anodyne prompts as sensitive."

**Решение — точная цитата:**

> "So we turned the image generation of people off and will work to improve it significantly
> before turning it back on. This process will include extensive testing."

Для кейса это даёт ровно то, что нужно как границу требования: публичное, именованное
(не анонимное) признание компании-разработчика, что выпущенная функция давала результат,
который компания сама не могла предсказать и не могла объяснить заранее — и единственным
доступным действием было отключение функции целиком, а не точечная правка.

### 1.2 Getty Images против Stability AI — статус на сегодня — ПОДТВЕРЖДЕНО (UK-ветка дела)

**Источник 1 (первичный) — сам судебный акт.** `judiciary.uk`, страница дела
`https://www.judiciary.uk/judgments/getty-images-v-stability-ai/`, оттуда PDF
`https://www.judiciary.uk/wp-content/uploads/2025/11/Getty-Images-v-Stability-AI.pdf`
(2.7 МБ, 205 страниц, HTTP 200, скачан и прочитан напрямую через `pypdf`, не через пересказ).
**Neutral Citation Number: [2025] EWHC 2863 (Ch)**, High Court of Justice, Business and
Property Courts, Intellectual Property List, **Mrs Justice Joanna Smith DBE**, решение
вынесено **4 ноября 2025**.

Раздел (L) CONCLUSION, п.757 — точная цитата:

> "In summary, although Getty Images succeed (in part) in their Trade Mark Infringement
> Claim, my findings are both historic and extremely limited in scope. The Secondary
> Infringement Claim fails."

П.758(viii) — прямо по тому вопросу, который интересует кейс (можно ли предъявить права на
обучающие изображения внутри самой модели):

> "Getty Images' claim of secondary infringement of copyright is dismissed. Although an
> 'article' may be an intangible object for the purposes of the CDPA, an AI model such as
> Stable Diffusion which does not store or reproduce any Copyright Works (and has never done
> so) is not an 'infringing copy' such that there is no infringement under sections 22 and
> 23 CDPA."

Единственное, в чём Getty выиграли, — узко и исторически: товарный знак (водяные знаки
Getty/iStock, видимые на выходах старых версий v1.x/v2.x через DreamStudio/Developer
Platform), не авторское право на обучающие изображения как таковые.

**Источник 2 (независимый) — юридический анализ.** Latham & Watkins LLP,
`https://www.lw.com/en/insights/getty-images-v-stability-ai-english-high-court-rejects-secondary-copyright-claim`
(HTTP 200, прочитан прямым `curl`), статья от **13 ноября 2025**. Подтверждает то же дело,
тот же номер `[2025] EWHC 2863 (Ch)`, ту же дату 4 ноября 2025, тем же языком:

> "The Court largely rejected the Getty infringement claims that were before it, save for
> limited findings on its trademark claim." / "The Court concluded that the Stable Diffusion
> models do not contain or store reproductions of the relevant works on which they were
> trained and thus are not 'infringing copies'... There are no 'copies in the model'."

**Важная оговорка для границы требования.** Исходный, самый широкий пункт претензии Getty —
прямое нарушение авторских прав **самим обучением** модели в Великобритании — был снят
истцом ещё до суда (обучение физически происходило вне юрисдикции Великобритании); до суда
дошла только secondary infringement claim (является ли сама модель «нарушающей копией»), и
эта claim **провалена целиком**. Вопрос «что именно случилось с правами на обучающие
изображения», поставленный максимально широко, по итогам британского дела остаётся
**открытым** — решение закрывает один узкий юридический вопрос (является ли веса модели
«копией» в смысле британского закона), не вопрос о легитимности обучения на защищённых
изображениях вообще. Отдельная ветка в США (федеральный суд, Делавэр) существует и не
закрыта этим решением — не проверялась в рамках этого обзора (вне анкера, см. §9 п.4 плана:
не подтвердится целиком — кейс остаётся на собственном замере; тут подтвердилась ровно та
часть, которая и нужна кейсу как граница).

**Вывод для границы требования кейса.** Анкер держит ровно то, что от него требуется:
даже крупнейший в мире фотобанк с прямым коммерческим интересом, подавший дело в
благоприятной для себя юрисдикции (где и находится штаб-квартира ответчика), после почти
трёх лет судебного разбирательства и недели заседаний **не смог установить**, что
использование защищённых изображений для обучения модели само по себе создаёт
ответственность по авторскому праву — граница публикации того, что произведено моделью,
по состоянию на сегодня **не защищена** определённостью закона об обучающих данных; то,
что удалось установить, — узкая, историческая претензия по товарному знаку на конкретные
видимые водяные знаки в выходах старых версий модели.

---

## 2. Что обещают поставщики — знак модели и манифест, именно для файла, отданного через API

Внутренний задел `library/lectures/lec-08/rework-v5/research/R2-part6-3d-raspoznavanie.md`
§9.3–9.4 уже разбирает устройство SynthID и C2PA подробно (жёсткая/мягкая привязка,
турнирный сэмплинг, ограничение по энтропии, случай Nikon Z6III) — не переоткрывается
здесь. Задача этого пункта — **именно свежесть и именно API-путь**, который внутренний
задел не разбирал отдельно.

### 2.1 SynthID (Google) — API-путь

**Источник:** страница продукта (идентична по содержанию на `deepmind.google` и
`ai.google.dev/responsible/docs/safeguards/synthid` — второй адрес сейчас редиректит
на первый; прочитаны оба, HTTP 200, `curl --compressed`). Общее обещание (приложения,
не API): «The watermarks are embedded across generative AI consumer products» — то есть
формулировка на главной странице продукта — про потребительские продукты, не про API
явно.

**Там, где обещание именно про API — отдельная страница.**
`https://ai.google.dev/gemini-api/docs/image-generation` (HTTP 200, `curl --compressed`,
документация Gemini API, не маркетинговая страница) — точная цитата, повторённая в двух
разных местах страницы:

> "All generated images include a [SynthID watermark](https://deepmind.google/technologies/synthid/)."

Это снимает ровно ту неопределённость, которую плановый пункт просил проверить:
обещание встраивания знака в изображения, отданные через Gemini API (`gemini-nano-banana-2.1`,
`gemini-2.5-flash-image` и др.), сформулировано безусловно и именно на странице для
разработчиков API, не только на витринной странице продукта.

### 2.2 Content Credentials / C2PA (OpenAI) — API-путь, с точной оговоркой по моделям

**Источник:** OpenAI Help Center,
`https://help.openai.com/en/articles/8912793-c2pa-in-dall-e-3`
(HTTP 200, `curl --compressed`), страница «Provenance signals in content processed by OpenAI
tools», **обновлена 9 дней назад** на момент чтения (т.е. примерно 2026-11-19) — свежее
внутреннего задела (R2-part6 ссылается на 2024 год, DALL·E 3/Sora).

Таблица на странице, строка «Images» — точная цитата:

> "Images generated with ChatGPT or the OpenAI API include both signals [Content Credentials
> and SynthID watermarks]."

И отдельная, явно сформулированная граница — именно то «не всё подряд», которое плановый
пункт просил найти:

> "API outputs are covered except for models planned for imminent deprecation, including
> gpt-image-1, gpt-image-1.5, and sora-2."

Audio — та же логика, точная цитата: «Audio generated by ChatGPT or the OpenAI API includes
an inaudible watermark embedded in the audio itself» (SynthID, не Content Credentials — у
аудио только один сигнал, не два).

**Находка свежести, не бывшая во внутреннем заделе:** строка «Video» на этой же странице —
«NA / NA / Sora is discontinued». Sora (видео-генератор OpenAI), который §9.3 внутреннего
задела называет среди поддержавших C2PA в 2024 году, на сегодня **снят с эксплуатации** —
обещание про видео сейчас неприменимо не из-за отказа от маркировки, а из-за того, что
самого продукта не существует. Это стоит внести как обновление в задел лекции при следующей
правке R2-part6, не только здесь.

**Вывод по п.2.** Для изображений оба поставщика (Google через Gemini API, OpenAI через
OpenAI API) дают **безусловное** обещание встраивания знака именно в выход API, не только
в потребительское приложение — с одной именованной оговоркой у OpenAI (три конкретные
модели на снятии с эксплуатации не покрыты). Разница между «обещано для приложения» и
«обещано для API» в итоге **не оказалась значимым расхождением** для изображений у обоих
поставщиков — но проверить это предметно стоило: страница-витрина Google формулирует
обещание в терминах «consumer products», и без отдельного чтения документации Gemini API
можно было бы ошибочно решить, что обещание не распространяется на API, что было бы
фактической ошибкой.

---

## 3. Общедоступный локальный проверятель — что есть, а чего нет

### 3.1 SynthID — локального проверятеля для изображений/аудио нет (подтверждено)

Та же страница `deepmind.google` (`https://ai.google.dev/responsible/docs/safeguards/synthid`)
прямо описывает механизм проверки — точная цитата:

> "Want to check if an image or video was generated, or edited, by Google AI? Simply upload
> the image, video or audio clip to your chat, and ask if it's been created or altered by
> Google AI... In 2025, we launched the SynthID Detector, a verification portal, to verify
> if a piece of content was watermarked with Google SynthID."

Это **хостинговый веб-портал/загрузка в чат**, не скачиваемый локальный инструмент: проверка
изображения/аудио физически требует отправки файла на сервер Google — то есть то самое
«опора на манифест зависит от пути, которым картинка пришла» (§4.2 плана эксперимента)
применимо и к самой проверке: без доступа к сервису Google проверить водяной знак
изображения нельзя вообще, ни локально, ни оффлайн. Ожидание плана подтвердилось.

**Уточнение, которого не было в плане и стоит знать эксперимент-сессии.** Для **текста**
(не изображений/аудио) существует открытый референс-код: репозиторий
`https://github.com/google-deepmind/synthid-text` (README прочитан прямым `curl`,
HTTP 200) — но это явно заявленная не-продакшен реализация («It is not intended for
production use»), работающая на моделях из демонстрации (Gemma 3, GPT-2) со своим
собственным ключом; она не способна проверить настоящий текстовый выход Gemini —
продуктовый секретный ключ Google не публикует. Для этого кейса (изображения) это
не меняет вывода п.3.1 — упомянуто как честная граница, не как исключение из «нет
локального проверятеля для изображений».

### 3.2 c2patool под linux x86_64 — ЕСТЬ публично, НЕ установлен локально на этой машине

**Локально (эта машина, проверено повторно сегодня):** `which c2patool` — ничего; подтверждает
запись §0.3 плана от 2026-11-28 («c2patool — нет»).

**Публично — есть, и свежий.** `https://api.github.com/repos/contentauth/c2patool/releases/latest`
(HTTP 200, `curl`) — **v0.29.0**, опубликован **2026-11-12** (16 дней назад от сегодня), в
составе релиза бинарь `v0.29.0-x86_64-unknown-linux-gnu.tar.gz` (12.6 МБ).

**Проверено практически, не только по имени файла в списке ассетов:** бинарь скачан, распакован
и запущен на этой же машине прямо сейчас:

```
$ ./c2patool --version
c2patool 0.29.0
$ ./c2patool sample/C.jpg
{ "active_manifest": "contentauth:urn:uuid:...", "manifests": {...} }
```

Инструмент реально работает под linux x86_64 без пересборки — читает манифест из тестового
JPEG и выдаёт JSON с assertions. Для эксперимент-сессии (§4.2 п.2 плана) это меняет план на
менее пессимистичный: криптопроверку подписи (не только «блок байт есть/нет») можно
выполнить реальным `c2patool`, скачав его тем же способом (прямая публичная ссылка на GitHub
Releases, без пересборки из исходников), а не ограничиваться записью «криптопроверка не
выполнялась».

---

## Итог обзора

| Пункт плана | Статус | Ключевой вывод |
|---|---|---|
| 1.1 Пауза Gemini (люди) | подтверждено | официальное признание + временное отключение функции, точные цитаты есть |
| 1.2 Getty v Stability AI | подтверждено (UK-ветка) | secondary copyright claim провалена целиком; узкий исторический выигрыш только по товарному знаку; вопрос легитимности обучения на защищённых изображениях остаётся открытым по существу |
| 2. SynthID/C2PA — API-путь | подтверждено, с находкой | оба поставщика безусловно обещают знак и для API-выхода изображений (не только consumer-приложение); у OpenAI — именованная оговорка на 3 моделях под снятием; Sora снята с эксплуатации (обновление к внутреннему заделу) |
| 3. Локальные проверятели | подтверждено | SynthID — нет локального проверятеля для изображений/аудио (только хостинговый портал); c2patool для linux x86_64 **публично доступен и работает** (проверено запуском), хотя не установлен на этой машине по умолчанию |

Кейс не упирается в решение владельца: оба анкера подтвердились прямым чтением, задел по
знаку/манифесту пополнен свежей находкой API-пути без противоречий. Единственная точка,
которую стоит иметь в виду при формулировке слайда по Getty v Stability AI, — явно говорить
про решение британского суда (ноябрь 2025) и не обобщать его на «вопрос решён», так как
основная претензия (к самому обучению) была снята истцом до суда, а не рассмотрена и
отклонена по существу.
