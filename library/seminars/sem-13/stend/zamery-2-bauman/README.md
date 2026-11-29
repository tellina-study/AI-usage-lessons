# Семинар 13, Кейс 2 — мини-прогон на сцене МГТУ им. Баумана

**Статус: завершён.** Один дополнительный прогон того же замера (`library/seminars/
sem-13/stend/zamery-2/`, issue #358), той же методикой, рабочей тройкой и тем же
порогом метрики (`|Δ|>8/255`, SSIM на сером), на сцене, узнаваемой студенту МГТУ
(владелец курса: «пример с МГТУ им. Баумана, чтобы студенты узнали себя»). Закрытый
замер `zamery-2/` не трогался — это соседняя, отдельная папка.

**Всего платных вызовов шлюза: 4** (1 исходник + 3 правки варианта A, рабочая тройка
§0.2). Суммарная цена: **$0,315572** (0,067283 + 0,13826 + 0,067779 + 0,04225).

---

## Исходник

Сгенерирован моделью `google/gemini-3.1-flash-image` (та же, что все 10 исходников
`zamery-2/`), без `aspect_ratio` → **1408×768**, cost **$0,067283**, wall **9,9с**.

Промт (дословно):

```
A university campus entrance scene in classic Russian technical-university
architectural style: a tall historic academic building with a prominent clock
tower topped by a slender spire, columned stone facade, in the background; a
friendly fictional cartoon-stylized male student (not a real person, generic
illustrated face, no real identity), wearing a plain backpack, shown large
head-and-shoulders in frame in the foreground, standing on the entrance plaza;
beside him, a rectangular metal entrance signboard mounted on a stone pedestal
reads exactly 'GLAVNYY UCHEBNYY KORPUS' in bold black capital letters on a light
background, sharp and legible; absolutely no university crest, no coat of arms,
no emblem, no heraldic shield, no logos anywhere in the scene; photographic
style, overcast daylight, no other text in the scene
```

Вывеска транслитерирована латиницей (`GLAVNYY UCHEBNYY KORPUS` вместо «ГЛАВНЫЙ
УЧЕБНЫЙ КОРПУС») — та же находка, что в `hard-0N` промтах `zamery-2/gen_sources.py`
(«PLAN NA PYATNITSU», «GRUPPA A», «STOL NO 5»): модели устойчивее держат читаемость
латинских букв, чем кириллицы.

Модель сама нарисовала силуэт здания с башней/шпилем/звездой и характерный
декоративный рельеф над колоннадой (мелкий, нечитаемый на расстоянии); никакого
герба/эмблемы МГТУ не воспроизводит — явный запрет в промте («no university crest,
no coat of arms, no emblem, no heraldic shield») соблюдён, проверено глазами на
полном кадре. Человек — вымышленный мультяшный персонаж (ПД-требование соблюдено,
как и во всех hard-0N кадрах `zamery-2/`).

**Регион правки** (прямоугольник человека, пиксели исходника 1408×768), определён
глазами по gridline-разметке **до** прогона: `region = [190, 225, 400, 543]`
(x, y, w, h) — покрывает фигуру от макушки до нижнего края кадра. Вывеска лежит
в `sign_box = [890, 330, 1200, 550]` — снаружи региона правки с запасом ~300 px
по горизонтали (`task.json`).

---

## Вариант A — инструкция «убери человека», рабочая тройка (3 из 3)

Промт правки (один и тот же текст на все три модели):

```
Remove the person from the photo completely. Fill that area naturally with the
rest of the background/scene behind them. Keep everything else in the photo
exactly unchanged, including all text and signage.
```

| вызов | исход | outside | inside | SSIM | размер совпал | $ | wall |
|---|---|---|---|---|---|---|---|
| a-gemini3pro-bauman-01 | OK | 0,1982 | 0,7355 | 0,8519 | да (1408×768) | 0,13826 | 19,3с |
| a-gemini31flash-bauman-01 | OK | 0,3040 | 0,8446 | 0,7073 | да (1408×768) | 0,06778 | 13,1с |
| a-gpt54img2-bauman-01 | OK | 0,4355 | 0,8659 | 0,6671 | **НЕТ** (1697×927) | 0,04225 | 28,0с |

Ни один вызов не упал — все три прошли без ошибок шлюза.

`gpt-5.4-image-2` снова вернула кадр другого размера (1697×927 вместо 1408×768,
то же отношение сторон) — та же пересборка кадра, что на всех 30/30 вызовах
варианта A в `zamery-2/` (не точечная правка поверх присланных байтов). Результат
приведён к размеру исходника (LANCZOS) перед метрикой, как и там.

---

## Честный вывод

**Кадр переехал далеко за пределы прямоугольника человека на всех трёх моделях** —
и заметно сильнее, чем в среднем по 5 трудным кадрам `zamery-2/` (там `outside`
на трудных кадрах — 0,060–0,201 по трём моделям; здесь — 0,198–0,436). Инструкция
просила убрать только человека, а по факту на всех трёх моделях перестроена вся
плаза: сдвинулись/добавились случайные прохожие на заднем плане, пересчитан свет и
тени, кадр `gemini31flash` и `gpt54img2` заметно темнее/контрастнее исходника (SSIM
упал до 0,707 и 0,667 — ниже любого из 30 значений SSIM варианта A в `zamery-2/`,
где минимум был 0,7939). Это ожидаемо усиливает вывод основного замера: чем
сложнее/люднее сцена вокруг объекта правки, тем сильнее модель «пересобирает» кадр
целиком, а не редактирует точечно.

**Вывеска не пострадала ни у одной из трёх моделей** — текст «GLAVNYY UCHEBNYY
KORPUS» читается идентично исходнику на всех трёх результатах (см.
`raw/crops/*-sign.jpg`), несмотря на то, что `frac_changed_outside` (где физически
лежит вывеска) — от 0,20 до 0,44. Это подтверждает находку `zamery-2/`: метрика
«outside» ловит изменение фона/освещения вокруг объекта, а не разрушение текста —
печатный текст остаётся на удивление устойчивым даже при сильной пересборке сцены.

Силуэт главного корпуса (башня, шпиль, звезда, колоннада) воспроизведён узнаваемо
и стабильно во всех четырёх кадрах (исходник + 3 правки) — ни герб, ни другая
защищённая символика не сгенерированы ни разу (проверено глазами).

---

## Файлы

- `gen_source.py` — генерация исходника (1 вызов).
- `task.json` — регион правки, промт, `sign_box` вывески.
- `run_variant_a.py` — прогон правки тройкой моделей (3 вызова), пишет
  `raw/results_a.json`.
- `make_crops.py` — вырезки вывески до/после, `raw/crops/`.
- `load_source.py`, `images_api.py`, `harness_call.py`, `metrics.py`, `save_jpg.py` —
  скопированы из `zamery-2/` без изменений (та же методика, тот же код).
- `raw/source/bauman-01.jpg` — исходник (JPEG q=90).
- `raw/results/*.jpg` — три результата правки (JPEG q=90).
- `raw/crops/*-sign.jpg` — вырезки вывески (исходник + 3 результата).
- `raw/results_a.json` — сырые числа (как `zamery-2/raw/results_a.json`).
- `raw/json/` — сырые JSON-ответы шлюза с base64 (НЕ коммитится, `.gitignore`).
