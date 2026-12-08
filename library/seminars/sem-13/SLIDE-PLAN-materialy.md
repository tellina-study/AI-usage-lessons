---
семинар: 13
issue: 358
статус: >
  Вынесено из SLIDE-PLAN.md §6 по лимиту 600 строк (CLAUDE.md, «Document Size
  Limit») — правка добавила галерейное расширение Кейса 2 (n31a–n31h) и
  переполнила документ. Содержание не менялось, только перенесено; раздел
  дополнен ссылкой на материал галереи. Issue #358, раунд 3: владелец попросил
  распределить галерею Кейса 2 внутрь нарратива и подробнее разобрать картинки —
  ids `n31a`–`n31h` ниже остались СТАРОЙ нумерацией (как в SLIDE-PLAN.md §1.1/§6),
  файл-соответствие на действующую нумерацию дописано рядом с ними.
источники: SLIDE-PLAN.md §1-5 (основной документ, читать вместе).
---

> **ИСТОРИЯ.** Документ Фазы 1-4 старой 4-кейсовой структуры (issue #358). Семинар переделан на 3 блока × 3 такта решением владельца (issue #361, см. `ARCHITECTURE.md`) — текущий план там, этот файл сохранён как архив хода прежней производства, не читать как действующий план.

# Семинар 13 — готовый материал для сборщика деки

(бывший §6 `SLIDE-PLAN.md` — читать вместе с основным документом)

Все пути — от корня репозитория, `.../sem-13/stend/`. Каждая картинка — настоящий выход
прогона (no-mock-fallbacks); имя модели и настройки — в README соответствующего замера.

**Кейс 1** (`zamery-1/`, числа: `README.md`, `graded.json`, `transcriptions.json`):
- расхождения формы: `raw/a-google_gemini-3-pro-image-20.png` (вся строка заглавными),
  `raw/a-openai_gpt-5.4-image-2-{11,18,19}.png` (пропавший пробел) — кадр n11;
- невоспроизводимость стиля: `raw/a-google_gemini-3-pro-image-01.png` + `raw/repro-01-run2.png`
  + `raw/repro-01-run3.png` (три стиля одного промта, включая «на деревянном столе») — n14;
- чистая вёрстка/гибрид: `raw/b-*.png`, `raw/c-bg-*.png`, `raw/c-<model>-NN.png` — n10/n13;
  hero n01 — `raw/c-bg-google_gemini-3-pro-image.png`.

**Кейс 2** (`zamery-2/`, issue #358 раунд 3: транслит заменён кириллицей, весь замер
пересчитан независимо — пути ниже указывают на НОВЫЙ материал `raw/*-v2/`; числа:
`README-rework2.md`, `raw/results_{a,b,c,chain}_v2.json`; старый материал `raw/*` и
`README.md` остаются нетронутыми как отчёт о первом, транслит-прогоне):
- **галлюцинации патча (слайд-доказательство n25):** `raw/crops-v2/b-gemini31flash-hard-02-artifact.jpg`
  («Q3 Project Goals»), `raw/crops-v2/b-gemini31flash-hard-05-artifact.jpg` («OPEN Daily 7AM-5PM» +
  миниатюрное лицо); тональный/стилевой шов: `raw/crops-v2/b-gemini31flash-hard-01-seam.jpg`;
- лицо/текст целы (n23): пары `raw/crops-v2/source-hard-0N-{face,text}.jpg` ↔
  `raw/crops-v2/a-<model>-hard-0N-{face,text}.jpg`;
- швы операции/склейки (n26): `raw/crops-v2/b-gemini31flash-light-0{2,4}-seam.jpg`,
  `raw/results-v2/c-operation-light-01.jpg`, `raw/results-v2/c-operation-hard-03.jpg`;
- цепочка (n27): `raw/crops-v2/chain-hard-01-step{1,5}-{face,text}.jpg` + `raw/results_chain_v2.json`;
- исходники сцен: `raw/source-v2/*.jpg`.

**Кейс 2 — галерея n31a–n31h** (ids этого раздела — СТАРАЯ, довоенная до-консолидационная
нумерация §1.1/§6 этого документа, дивайдер кейса стоял на n17; issue #358, после первой
сдачи деки; раунд 3 — материал обновлён до `raw/*-v2/` вместе с остальным кейсом): фигуры
генерирует `rendered/make_figures_k2_galereya.py` (ОТДЕЛЬНЫЙ файл от `make_figures_k2.py`
n17–n32, тот не трогался ни байтом), материал — тот же `zamery-2/` плюс новый мини-замер
`zamery-2-bauman/`. **Файл-соответствие на ДЕЙСТВУЮЩУЮ нумерацию (issue #358, раунд 3,
перестановка внутрь нарратива — каждый слайд переехал буквенным хвостом сразу за
слайд-тезис, который он иллюстрирует, не единым блоком в конце кейса):**
`n31a`→`slides/n32b-k2-galereya-4-rezultata.md` (после n33), `n31b`→
`slides/n32a-k2-galereya-shov-sumka.md` (после n33), `n31c`→
`slides/n31a-k2-galereya-badge-hard01.md` (после n32), `n31d`→
`slides/n31b-k2-galereya-badge-hard03.md` (после n31a), `n31e`→
`slides/n31c-k2-galereya-stil-hard04.md` (после n31b), `n31f`→
`slides/n33a-k2-galereya-filmstrip.md` (после n34), `n31g`→
`slides/n29a-k2-galereya-bauman.md` (после n30), `n31h`→
`slides/n29b-k2-galereya-bauman-chisla.md` (после n29a). Пути и числа в описании ниже —
прежние, они не изменились, менялось только место слайда в деке:
- n31a (hard-02, 1×4 источник/A/B/C): `zamery-2/raw/source-v2/hard-02.jpg`,
  `raw/results-v2/{a,b}-gemini31flash-hard-02.jpg`, `raw/results-v2/c-operation-hard-02.jpg`;
- n31b (шов операции C на сумке, light-04): `zamery-2/raw/results-v2/c-operation-light-04.jpg`
  (регион правки `[420,95,600,580]` из `tasks.json`, кроп строится по месту сборки, крупный
  кроп на угол `[380,60,900,260]` — сумка в новой генерации легла меньше региона, регион
  красит фон вокруг неё наравне с объектом);
- n31c/n31d (было/стало крупно, hard-02/hard-05): `zamery-2/raw/crops-v2/source-hard-0{2,5}-text.jpg`,
  `raw/crops-v2/b-gemini31flash-hard-0{2,5}-artifact.jpg`;
- n31e (тональный/стилевой шов, hard-01 — переехал с hard-04, который на этом прогоне
  вышел чисто): `zamery-2/raw/source-v2/hard-01.jpg`, `raw/crops-v2/b-gemini31flash-hard-01-seam.jpg`;
- n31f (филмстрип пяти шагов, hard-01): `zamery-2/raw/results-v2/chain-gemini31flash-hard-01-step{1..5}.jpg`,
  числа — `zamery-2/README-rework2.md` таблица hard-01 (SSIM 0,9527/0,9300/0,9078/0,8677/0,8889);
- n31g/n31h (сцена МГТУ им. Баумана, мини-замер `zamery-2-bauman/`, кириллическая вывеска
  «ГЛАВНЫЙ УЧЕБНЫЙ КОРПУС»; находка этого прогона — `gemini-3-pro-image` инструкцию «убери
  человека» не выполнила, строка в таблице n46 помечена отдельно): исходник
  `raw/source-v2/bauman-01.jpg`, результаты
  `raw/results-v2/a-{gemini3pro,gemini31flash,gpt54img2}-bauman-01.jpg`, вырезки вывески
  `raw/crops-v2/{source,a-gemini3pro,a-gemini31flash,a-gpt54img2}-bauman-01-sign.jpg`,
  числа — `zamery-2-bauman/README.md` «Прогон на кириллице».

**Кейс 3** (`zamery-3/final/` — куратировано и закоммичено; числа: `attack_results.json`,
`metadata_check.json`):
- **миниатюра с номером (слайд-доказательство n40):** `hard_thumbnail_number_crop4x.png`
  (извлечённая миниатюра, номер читается) + `hard_full_thumbnail_extracted.jpg`;
- нечитаемость глазом (n37): `hard_pixelated_crop5x.png`;
- способы: `easy_a_pixelated.png`, `hard_a_pixelated.jpg`, `easy_c_filled.png`,
  `hard_c_filled.jpg`; модель (n39): `b_easy_google_gemini-3.1-flash-image.png`,
  `b_easy_gpt_mosaic_crop2x.png` («мозаика»), `b_hard_google_gemini-3.1-flash-image.png`;
- материал: `easy_full.png`, `hard_full.jpg`.

**Кейс 4** (`zamery-4/`, числа: `README.md`, `graded-summary.json`, `stability-report.json`,
`judge-log.jsonl`, `manifest-bytes-report.json`):
- пары судьи (n48): `raw/pair-{e,h}N-{correct,broken}.png`;
- манифест (n51–n52): `raw/manifest-<model>.png` (сырые байты шлюза с C2PA),
  `raw/c2patool-manifest-*.json` (вывод криптопроверки), `raw/resaved-png-google_gemini-3-pro-image.png`
  / `raw/resaved-jpeg-...jpg` / `raw/cropped10pct-...png` (манифест мёртв);
- цитаты ответов судей (n50) — `judge-log.jsonl` (дата «из будущего», «CEM латиницей»,
  две идентичные строки).

**Правила сборки, повторённые здесь, чтобы не искать:** заметки 250–450 слов связным
текстом (публикуются на сайт); источники и адреса — настоящими гиперссылками
(`run.hyperlink.address`), проверка по `r:id` в XML; числа — плашками, научная запись
запрещена; два похожих числа не ставятся в одну фразу; таймингов и методкомментариев на
видимом слое и в заметках нет; `deck.yaml` и `SVODKA-SLAIDOV.md` генерируются из файлов
слайдов, руками не пишутся (§8.5); греп по кириллице — без `grep -P` (§8.6); дата на
бланках 28.11.2026 — учебная константа замера, в заметках n50 оговаривается, почему судьи
на неё реагируют.
