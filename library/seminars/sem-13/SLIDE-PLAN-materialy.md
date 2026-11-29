---
семинар: 13
issue: 358
статус: >
  Вынесено из SLIDE-PLAN.md §6 по лимиту 600 строк (CLAUDE.md, «Document Size
  Limit») — правка добавила галерейное расширение Кейса 2 (n31a–n31h) и
  переполнила документ. Содержание не менялось, только перенесено; раздел
  дополнен ссылкой на материал галереи.
источники: SLIDE-PLAN.md §1-5 (основной документ, читать вместе).
---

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

**Кейс 2** (`zamery-2/`, числа: `README.md`, `raw/results_{a,b,c,chain}.json`):
- **галлюцинации патча (слайд-доказательство n25):** `raw/crops/b-gemini31flash-hard-01-artifact.jpg`
  («Hello, I'm [NAME]»), `raw/crops/b-gemini31flash-hard-03-artifact.jpg` («MARK JOHNSON»);
  стилевой шов: `raw/crops/b-gemini31flash-hard-04-artifact.jpg`;
- лицо/текст целы (n23): пары `raw/crops/source-hard-0N-{face,text}.jpg` ↔
  `raw/crops/a-<model>-hard-0N-{face,text}.jpg`;
- швы операции/склейки (n26): `raw/crops/b-gemini31flash-light-0{2,4}-seam.jpg`,
  `raw/results/c-operation-light-01.jpg`, `raw/results/c-operation-hard-03.jpg`;
- цепочка (n27): `raw/crops/chain-hard-01-step{1,5}-{face,text}.jpg` + `raw/results_chain.json`;
- исходники сцен: `raw/source/*.jpg`.

**Кейс 2 — галерея n31a–n31h** (issue #358, после первой сдачи деки): фигуры генерирует
`rendered/make_figures_k2_galereya.py` (ОТДЕЛЬНЫЙ файл от `make_figures_k2.py` n17–n31,
тот не трогался ни байтом), материал — тот же `zamery-2/` плюс новый мини-замер
`zamery-2-bauman/`:
- n31a (hard-02, 1×4 источник/A/B/C): `zamery-2/raw/source/hard-02.jpg`,
  `raw/results/{a,b}-gemini31flash-hard-02.jpg`, `raw/results/c-operation-hard-02.jpg`;
- n31b (шов операции C на сумке, light-04): `zamery-2/raw/results/c-operation-light-04.jpg`
  (регион правки `[420,95,600,580]` из `tasks.json`, кроп строится по месту сборки, крупный
  кроп на угол `[820,420,1300,768]`);
- n31c/n31d (было/стало крупно, hard-01/hard-03): те же файлы, что n25 —
  `zamery-2/raw/crops/source-hard-0{1,3}-text.jpg`,
  `raw/crops/b-gemini31flash-hard-0{1,3}-artifact.jpg`;
- n31e (стилевой шов, hard-04 — новый материал, впервые показан отдельным разбором):
  `zamery-2/raw/source/hard-04.jpg`, `raw/crops/b-gemini31flash-hard-04-artifact.jpg`;
- n31f (филмстрип пяти шагов, hard-01): `zamery-2/raw/results/chain-gemini31flash-hard-01-step{1..5}.jpg`,
  числа — `zamery-2/README.md` таблица hard-01 (SSIM 0,9506/0,9364/0,9226/0,8859/0,9126);
- n31g/n31h (сцена МГТУ им. Баумана, новый мини-замер `zamery-2-bauman/`, не трогает
  закрытый `zamery-2/`): исходник `raw/source/bauman-01.jpg`, результаты
  `raw/results/a-{gemini3pro,gemini31flash,gpt54img2}-bauman-01.jpg`, вырезки вывески
  `raw/crops/{source,a-gemini3pro,a-gemini31flash,a-gpt54img2}-bauman-01-sign.jpg`,
  числа — `zamery-2-bauman/README.md`.

**Кейс 3** (`zamery-3/final/` — куратировано и закоммичено; числа: `attack_results.json`,
`metadata_check.json`):
- **миниатюра с номером (слайд-доказательство n39):** `hard_thumbnail_number_crop4x.png`
  (извлечённая миниатюра, номер читается) + `hard_full_thumbnail_extracted.jpg`;
- нечитаемость глазом (n36): `hard_pixelated_crop5x.png`;
- способы: `easy_a_pixelated.png`, `hard_a_pixelated.jpg`, `easy_c_filled.png`,
  `hard_c_filled.jpg`; модель (n38): `b_easy_google_gemini-3.1-flash-image.png`,
  `b_easy_gpt_mosaic_crop2x.png` («мозаика»), `b_hard_google_gemini-3.1-flash-image.png`;
- материал: `easy_full.png`, `hard_full.jpg`.

**Кейс 4** (`zamery-4/`, числа: `README.md`, `graded-summary.json`, `stability-report.json`,
`judge-log.jsonl`, `manifest-bytes-report.json`):
- пары судьи (n47): `raw/pair-{e,h}N-{correct,broken}.png`;
- манифест (n50–n51): `raw/manifest-<model>.png` (сырые байты шлюза с C2PA),
  `raw/c2patool-manifest-*.json` (вывод криптопроверки), `raw/resaved-png-google_gemini-3-pro-image.png`
  / `raw/resaved-jpeg-...jpg` / `raw/cropped10pct-...png` (манифест мёртв);
- цитаты ответов судей (n49) — `judge-log.jsonl` (дата «из будущего», «CEM латиницей»,
  две идентичные строки).

**Правила сборки, повторённые здесь, чтобы не искать:** заметки 250–450 слов связным
текстом (публикуются на сайт); источники и адреса — настоящими гиперссылками
(`run.hyperlink.address`), проверка по `r:id` в XML; числа — плашками, научная запись
запрещена; два похожих числа не ставятся в одну фразу; таймингов и методкомментариев на
видимом слое и в заметках нет; `deck.yaml` и `SVODKA-SLAIDOV.md` генерируются из файлов
слайдов, руками не пишутся (§8.5); греп по кириллице — без `grep -P` (§8.6); дата на
бланках 28.11.2026 — учебная константа замера, в заметках n49 оговаривается, почему судьи
на неё реагируют.
