---
status: numbers-lock, направление B (деливерабл фазы 1 производственного круга)
issue: 382
date: 2026-12-12
scope: строки 7-12 и 16 таблицы §3 plan-issledovaniy.md — AlphaFold DB · A-Lab/Палгрейв-Шуп · ECMWF AIFS · Нобель 2025-2026 · новые системы уровня 5 · NotebookLM/Elicit/Consensus · ECL · идентификаторы майской главы
method: прямое чтение (curl + arxiv API + Crossref API + Europe PMC + pdftotext + Wikidata SPARQL); WebSearch — 5 запросов, только на вендорские/пресс-вопросы, ни одно число из него в таблицу не попало неподтверждённым
verdict: REJECT — 6 находок P0 (число не в источнике / инверсия направления / надстроенная атрибуция / superseded corrigendum'ом)
---

# Свежесть направления B на 12 декабря 2026

## Вердикт и счёт

**REJECT.** Майская глава по моим темам содержит **6 утверждений P0** (факт неверен, а не
устарел) и **9 утверждений P1** (устарело, база потеряна или источник не держит число).

- **P0:** «~22% остатков галлюцинированы (Akdel 2022)» — числа в источнике нет, и направление
  вывода источника **обратное** · «5-15 м/с недопредсказание (Charlton-Perez)» — числа в
  источнике нет · «ML сопоставимы на 5-50 M☉, уступают на нейтронных звёздах (Ashton
  2504.17587)» — утверждения в статье нет · «Aurora 5000× быстрее» — в Nature-версии число
  **100 000×** и меряет другое · «A-Lab 41 из 58» — **superseded** авторской правкой Nature от
  19.01.2026 (36 из 57) · «из 36 разобранных 35 с ошибками, чистым остался 1» — опубликованная
  критика говорит иное и сильнее.
- Главное содержательное: **«ни одного подтверждённого успеха» на 12.12.2026 уже ложь в
  нынешней формулировке** — см. §2.6. Утверждение спасается расщеплением по верификатору, и
  это расщепление — ровно ось лекции.
- Хорошая новость: **все 5 проверенных arxiv-ID майской главы существуют и указывают на то,
  на что заявлено** (§1.8). Выдуманных идентификаторов в моих темах нет.

---

## 1. Таблица закреплённых чисел

Графы: утверждение (как должно звучать в главе) · число · база/контрфакт в той же единице ·
источник · прямое чтение · дословная выписка · `[VFY-day-of]`.

### 1.1. AlphaFold DB и экспериментальная база

| № | Утверждение для главы | Число | База в той же единице | Источник | Прямое чтение | Дословно | VFY |
|---|---|---|---|---|---|---|---|
| B1 | AlphaFold DB даёт открытый доступ к предсказанным структурам белков | **свыше 260 млн** предсказаний | PDB: **264 050** экспериментальных структур за 55 лет → отношение ≈ **1 000 : 1** | alphafold.ebi.ac.uk (главная) | да, curl | «AlphaFold DB provides open access to over 260 million protein structure predictions to accelerate scientific research» | **да** |
| B2 | Та же страница в другом месте называет другое число — и это надо произносить | «свыше **200 млн** записей» в последнем релизе | B1 (260 млн) — на том же экране | alphafold.ebi.ac.uk | да, curl | «The latest database release contains over 200 million entries, providing broad coverage of UniProt» | **да** |
| B3 | Экспериментальный PDB — полвека накопления | **264 050** структур (методология «experimental») | до начала 1977 года было выпущено **13** структур | RCSB Search API v2, `rcsb_entry_info.structure_determination_methodology = experimental`; счёт всех released записей (holdings API) — 264 460 | да, API | `total_count: 264050` · `total_count: 13` (release < 1977-01-01) | **да** |
| B4 | Веса AlphaFold 3 теперь скачиваются по открытой ссылке, но лицензия некоммерческая | — | Boltz: **веса под MIT**, разрешено коммерческое использование | github.com/google-deepmind/alphafold3 (README + WEIGHTS_TERMS_OF_USE.md) | да, raw.githubusercontent | README: «You can download the AlphaFold 3 model parameters from https://storage.googleapis.com/alphafold3/af3.bin.zst»; терms: «You **must not** use nor allow others to use… commercial activities, including research on behalf of commercial organisations», «You ***must not* publish or share AlphaFold 3 model parameters**» | нет |
| B5 | У AF3 появились варианты, которых в мае не было | SynthID Bio-structure (**водяной знак в структуре**), AF3-LA (Leaving Atom); коммерческий доступ — через Gemini Enterprise Agent Platform на Google Cloud | — (база не найдена: внедрения не объявлены) | тот же README (правка репозитория 10.12.2026) | да | «The model parameters for the SynthID Bio-structure version of AlphaFold 3, which predicts watermarked structures» | нет |
| B6 | По измеримому внедрению открытые альтернативы **позади**, а не впереди AF3 | AF3 — **16 630** цитирований; Boltz-1 — 623; Boltz-2 — 943; ESM3 — 470 | звёзды GitHub: AF3 8 866 · Boltz 4 373 · Chai-1 2 027; репозиторий Boltz не обновлялся с **29.05.2026** | Semantic Scholar Graph API по DOI; GitHub REST API | да, API | AF3 = Abramson et al., Nature **630**, 493–500 (08.05.2024), 48 авт.; Boltz-1 = Wohlwend et al., bioRxiv 10.1101/2024.11.19.624167; Boltz-2 = Passaro et al., 10.1101/2025.06.14.659707; ESM3 = Hayes et al., Science 2025, 10.1126/science.ads0018 «Simulating 500 million years of evolution with a language model» | **да** |
| B7 | Boltz-2 заявляет сопоставимость с физическим расчётом свободной энергии | «approach the accuracy of… FEP… while running **1000×** faster» | — (база не названа: единица «быстрее» не раскрыта) | README jwohlwend/boltz | да | «Boltz-2 is the first deep learning model to approach the accuracy of physics-based free-energy perturbation (FEP) methods, while running 1000x faster» | нет |

**Снять:** «Boltz обогнала AF3 по внедрению» (§3). **Поправить:** «200+ млн» → «свыше 260 млн,
при 200+ млн в последнем релизе — обе цифры на одном экране вендора»; «~200 тыс. структур PDB
с 1971» → «264 050 экспериментальных структур; к 1977 году — 13».

### 1.2. A-Lab и критика: спор закрыт правкой в Nature

| № | Утверждение для главы | Число | База в той же единице | Источник | Прямое чтение | Дословно | VFY |
|---|---|---|---|---|---|---|---|
| B8 | Исходная заявка A-Lab (ноябрь 2023) | **41 из 58** целей за 17 дней | ручной синтез — недели-месяцы на цель (число главы, мной не проверялось) | Szymanski et al., Nature **624**(7990):86–91, 29.11.2023, doi 10.1038/s41586-023-06734-w | да, Crossref | том **624** подтверждён (в мае ошибочно писали 593 у другой статьи) | нет |
| B9 | **Текущая, исправленная заявка** — её и надо называть | **36 соединений из 57** целей за 17 дней | B8: было 41 из 58 | тот же DOI, абстракт **после** правки | да, Crossref abstract | «Over 17 days of continuous operation, the A-Lab realized 36 compounds from a set of 57 targets» | нет |
| B10 | Berkeley ответил **авторской правкой в Nature**, спустя 25 месяцев; статья **не отозвана** | Nature **650**, E1 (2026), опубликована **19.01.2026**, doi 10.1038/s41586-025-09992-y; 31 тыс. обращений, 37 цитирований | — | nature.com/articles/s41586-025-09992-y | да, curl | «Following publication of this article, concerns were raised about the unambiguous identification of the compound structures using diffraction as well as the original claims of material novelty» | нет |
| B11 | Признание №1: «новый» значило «новый для платформы» | — | — | то же | да | «We acknowledge that the original claims of material novelty were subject to misinterpretation—their intention was to indicate that the materials were new to the prediction platform, **not necessarily new to science**» | нет |
| B12 | Признание №2: ручная переразметка дифрактограмм | платформа права в **36 из 40** заявленных успехов, **4** — неопределённы; одно соединение (**Zn2Cr3FeO8**) снято как попавшее в обучающие данные | B8/B9 | то же | да | «we have manually re-analyzed the diffraction patterns and have confirmed that the prediction platform came to the correct conclusion in 36 of its 40 reported successes, with 4 compounds being inconclusive. This re-analysis was peer-reviewed post-publication» | нет |
| B13 | Критика — **не препринт**, а статья с рецензированием | PRX Energy **3**, 011002, **07.03.2024**, doi 10.1103/prxenergy.3.011002; препринт ChemRxiv 10.26434/chemrxiv-2024-5p9j4 от **07.01.2024** | B10: Nature-правка вышла на 22 месяца позже критики | Crossref (оба DOI) | да, API | заголовок: «Challenges in High-Throughput Inorganic Materials Prediction and Autonomous Synthesis» | нет |
| B14 | Вывод критики — **сильнее**, чем «1 из 36» | разобраны **все 43** продукта синтеза, **четыре** типовых изъяна анализа, вывод: **ни одного нового материала** | B9: 36 реально сделанных соединений из 57 — синтез состоялся, новизна нет | абстракт PRX Energy 3, 011002 | да, Crossref abstract | «We discuss all 43 synthetic products and point out four common shortfalls in the analysis. These errors unfortunately lead to the conclusion that **no new materials have been discovered in that work**» | нет |
| B15 | Авторы критики — цитировать как **Leeman et al.** | 7 авторов: Josh Leeman (Принстон, первый), Yuhan Liu (UCL), Joseph Stiles (Принстон), Scott B. Lee (Принстон), Prajna Bhatt (UCL), **Leslie M. Schoop** (Принстон), **Robert G. Palgrave** (UCL) | — | Crossref, поле author с аффилиациями | да, API | аффилиации выписаны построчно | нет |
| B16 | Критика назвала **автоматическое чтение дифрактограмм** слабым звеном — и это предсказание сбылось коммерчески (см. B30) | — | — | абстракт PRX Energy | да | «Automated Rietveld analysis of powder x-ray diffraction data is not yet reliable» | нет |

**Что это делает с карточкой №12.** Заголовок «Чистым остался 1 из 36» — **снять**: ни одно из
двух чисел не держится источником. Честный и более сильный заголовок: **«36 соединений
сделано, ни одного нового для науки — и это признала правка в Nature»**. Ось «доверие»
переформулировать: асимметрии «Nature против ChemRxiv» больше нет — критика рецензирована
(PRX Energy), переразметка Berkeley тоже («peer-reviewed post-publication»), а градиент
доверия сработал **в обратную сторону**: заявку в Nature пришлось уменьшать дважды.

### 1.3. Погода: AIFS, Aurora, и уход внешних моделей

| № | Утверждение для главы | Число | База в той же единице | Источник | Прямое чтение | Дословно | VFY |
|---|---|---|---|---|---|---|---|
| B17 | AIFS в операциях с **25 февраля 2025** | — | IFS работает рядом, не вместо | ecmwf.int/en/about/media-centre/news/2025/ecmwfs-ai-forecasts-become-operational | да, curl | «ECMWF has taken the Artificial Intelligence Forecasting System (AIFS) into operations today, 25 February 2025, to run side by side with its traditional physics-based Integrated Forecasting System (IFS)» | нет |
| B18 | Классический контур кормит ИИ-модель теми же данными | **около 60 млн** проконтролированных наблюдений + предыдущий краткосрочный прогноз, каждые 6 часов | ранее в главе стояло «~50 млн» — **поправить на 60 млн** | тот же релиз | да | «based on the combination of a previous short-term forecast with around 60 million quality-controlled observations from satellites as well as many other streams, including from planes, boats, sea buoys» | нет |
| B19 | Разрешение сетки — лучшая база «чем платим» | AIFS — **28 км**; IFS — **9 км** | друг другу | тот же релиз | да | «The AIFS has a grid spacing of currently 28 km» · «the IFS uses physics-based capabilities to arrive at a forecast with a grid-spacing of 9 km» | нет |
| B20 | Выигрыш назван не скоростью, а энергией | «сокращение примерно в **1 000 раз** в потреблении энергии на прогноз»; по трекам тропических циклонов — выигрыш «до **20%**» | — | тот же релиз | да | «increased speed and a reduction of approximately 1,000 times in energy use for making a forecast» · «including tropical cyclone tracks, with gains of up to 20%» | нет |
| B21 | Консорциум — **35** стран | **23** члена + **12** сотрудничающих | — | ecmwf.int/en/about/who-we-are/member-states; подтверждено словами гендиректора Florence Rabier | да, curl | «ECMWF has 23 Member States and 12 Co-operating States» · «with ECMWF, 35 nations are working together» | нет |
| B22 | Версия на день чтения — **AIFS v2**, Single **и** Ensemble, с 12.05.2026, вместе с IFS Cycle 50r1 | 11 новых переменных по волнам; первые «data-driven» прогнозы снежного покрова | AIFS Single v2 по волнам и снегу **лучше IFS Cycle 50r1** (заявка ECMWF) | ecmwf.int/en/about/media-centre/news/2026/ifs-cycle-50r1-aifsv2-live | да, curl | «A significant upgrade to ECMWF's Integrated Forecasting System (IFS), Cycle 50r1, has gone live today (12 May 2026) alongside an update to the Artificial Intelligence Forecasting System (AIFS v2)» | **да** |
| B23 | Ансамбль AIFS появился в **июле 2025** | — | — | ecmwf.int/en/forecasts/documentation-and-support/changes-ecmwf-model | да, curl | «in February 2025 we launched the first operational version of our machine learning model… followed by an ensemble version in July» | нет |
| B24 | **ECMWF перестал гонять чужие ИИ-модели в реальном времени** — 11.05.2026 | в начале 2026 гонялись 4: Pangu-Weather (Huawei), GraphCast (Google DeepMind), Aurora (Microsoft Research), FourCastNet (Nvidia), дважды в сутки на анализе IFS | после обновления IFS до 50r1: Pangu и FourCastNet — нейтрально; **GraphCast, Aurora и сама AIFS v1.1 — хуже** | ecmwf.int/en/about/media-centre/aifs-blog/2026/farewell-external-ai-models | да, curl | «without adaptive measures in place, the impact of the IFS upgrade on ML model performance is neutral or negative… The models that are negatively impacted are those that have a fine-tuning step in their optimisation process» | нет |
| B25 | Почему классика улучшилась, а ИИ-модели испортились | ERA5, на которой учат ИИ-модели, построена на IFS **Cycle 41r2** — операционном цикле **2016 года**; AIFS v1.1 доучена на 7 годах операционного анализа, январь 2016 — январь 2023 | — | тот же блог | да | «ERA5 is based on IFS Cycle 41r2 – the operational cycle in 2016» · «AIFS v1.1 is fine-tuned on seven years of operational analysis spanning January 2016 to January 2023» | нет |
| B26 | **Aurora опубликована в Nature** 21.05.2025 | **1,3 млрд** параметров; предобучена на «более миллиона часов» данных о системе Земли | против операционных систем: воздух — лучше CAMS на **74%** целей; волны — **86%**; треки циклонов — лучше **семи** центров на **100%** целей; погода 0,1° — **92%**; против IFS и GraphCast на 0,25° — **>91%** | Bodnar et al., Nature **641**, 1180–1187, doi 10.1038/s41586-025-09005-y | да, curl + Crossref | «Aurora is a 1.3-billion-parameter foundation model for the Earth system» (подпись к рис. 1) | нет |
| B27 | «**5000× быстрее**» — **снять**: в Nature-версии число другое и меряет другое | **≈0,6 с** на час заблаговременности на одном A100 → «примерно **100 000**-кратное ускорение **относительно CAMS**» | CAMS расширяет IFS модулями аэрозолей и газов, что «увеличивает вычислительную стоимость примерно в **десять** раз» | та же статья | да | «Aurora generates these predictions in approximately 0.6 s per hour lead time on a single A100 GPU. This yields roughly a 100,000 times speed-up over CAMS» | нет |
| B28 | **«5-15 м/с» — снять.** Настоящий промах по ветру, 48 ч заблаговременности, пик 00 UTC 02.11.2023 | ИИ-модели: **25–26 м/с** | анализ IFS — **34 м/с**; прогноз IFS HRES — 36; прочие численные — 30–37 (NCEP 40); анализ ERA5 — 30 → недобор **8–9 м/с** против анализа IFS | Charlton-Perez et al., npj Clim Atmos Sci **7**, 93 (22.04.2024), doi 10.1038/s41612-024-00638-w | да, curl | «the value in the IFS analysis is 34 m s-1. The IFS HRES forecast predicts this well (36 m s-1)… The wind speeds forecast by the ML models are far too weak (25–26 m s-1), even in comparison with the analysis from ERA5 (30 m s-1)» | нет |
| B29 | На 850 гПа промах меньше — но у разных моделей разный | GraphCast и FourCastNet — на **4–6 м/с** ниже; PanguWeather и FourCastNet-v2 — на **6–8 м/с** | ERA5, прогноз на ERA5 и прогноз IFS: пик **48–50 м/с** | та же статья | да | «ERA5… and the IFS forecast all have peak 850-hPa wind speeds between 48-50 m s-1. GraphCast and FourCastNet exhibit peak wind speeds 4–6 m s-1 lower. PanguWeather and FourCastNet-v2 have a larger weak bias, with wind speeds underestimated by 6-8 m s-1» | нет |
| B30 | Давление модели взяли, ветер — нет. Это и есть урок кадра | минимум давления: ИИ-модели **951–955 гПа**, численные **950–953** | факт (анализ IFS и ERA5): **954 гПа**; углубление 988 → 954 за сутки | та же статья | да | «The minimum MSLP at the end of the forecast… is 954 hPa in both the IFS analysis and ERA5. This value varies between 951 and 955 hPa for the ML models and between 950 and 953 hPa for the six NWP models» | нет |
| B31 | Почему недобор ветра дорог | потеря от сильного ветра принимается растущей как **куб** нормированной скорости порыва выше порога (98-й процентиль) | наблюдённый максимум порыва в шторм — **111,7 узла (57,5 м/с)** на Pointe du Raz | та же статья | да | «The economic loss resulting from strong surface winds is often assumed to scale as the cube of normalised wind gust speed over a threshold (such as the 98th percentile value)… so even a small underestimation in predicted wind speed can be significant in terms of the subsequent losses» | нет |
| B32 | Тот же недобор ветра **ECMWF подтвердил на своей AIFS** в 2026 — свежее, чем B28 | AIFS ENS CF дал **~27 м/с**, выше AIFS Single; оба ниже наблюдений | шторм Amy (окт. 2025) и шторм Éowyn (янв. 2025); оговорка авторов: наблюдённые пики, скорее всего, недобраны — редкая сеть станций, отказ станции Tiree из-за ветра, верификация только по станциям ниже 500 м | ecmwf.int/en/about/media-centre/aifs-blog/2026/severe-storms-machine-learning (27.03.2026) | да, curl | «The wind verification shows ML forecasts underestimating peak winds. The AIFS ENS CF produced stronger values (~27 m/s) than the AIFS Single» | нет |
| B33 | 2026: ECMWF учит ИИ прогнозировать **прямо из наблюдений**, без анализа 4D-Var — но это **прототип**, не операции | два прогона в сутки: сетка O96 (**~100 км**) и N320 (**~30 км**, как у AIFS и ERA5); окно — последние **30 часов** шестичасовыми кусками; инфраструктура SAPP с **десятиминутным** циклом | операционный путь остаётся 4D-Var; AI-DOP пока на «ограниченном подмножестве» наблюдений | ecmwf.int/en/about/media-centre/aifs-blog/2026/observations-forecasts-bringing-ai-dop-real-time (03.11.2026) | да, curl | «AI-DOP is an approach in which a machine-learning model learns to forecast directly from observations, without relying on a real-time atmospheric analysis from ECMWF's Integrated Forecasting System (IFS) for initialisation, or historical reanalysis for training» · «AI-DOP currently operates with only a limited subset of the available observations» | **да** |
| B34 | Национальные службы: ИИ-инфраструктура общая, Anemoi | — | — (измеренного внедрения в нацслужбах не нашёл) | ecmwf.int/.../aifs-blog/2026/anemoi-european-framework-ai (07.04.2026) + B33 | да, curl | «Anemoi, the open-source AI software infrastructure jointly developed by ECMWF and several national meteorological services across Europe» | **да** |

**Главный подарок разбору №3.** B24+B25 — готовый кадр на ось: классическая система стала
лучше, и от этого ИИ-модели стали **хуже**, потому что доучены на её прежней версии; хуже
стала и собственная AIFS v1.1. Выигрыш ИИ-модели оказался привязан к конкретному возрасту
классического анализа. Это измеренный провал, которого в майской главе нет вовсе.

### 1.4. Нобелевские премии: 2024 остался единственным

| № | Утверждение для главы | Число | База | Источник | Прямое чтение | Дословно | VFY |
|---|---|---|---|---|---|---|---|
| B35 | **За 2025 и 2026 годы ИИ-премий нет.** 2024-й — пока единственный такой год | 2025: физика — Clarke, Devoret, Martinis; химия — Kitagawa, Robson, Yaghi; медицина — Brunkow, Ramsdell, Sakaguchi. 2026: физика — Francis Halzen; химия — Henri B. Kagan, Kensō Soai; медицина — Deisseroth, Hegemann, Nagel | 2024: физика — Hopfield, Hinton; химия — Baker, Hassabis, Jumper (**две премии в один год**) | два независимых пути: Wikidata SPARQL (P166 по трём премиям, 2024-2026) **и** raw wikitext «List of Nobel laureates» (Wikipedia API) | да (оба API), **но nobelprize.org недоступен** — см. §5 | списки совпали построчно по обоим путям | **да** (следующий цикл — октябрь 2027) |

**Зацепка лекции.** Формулировку «2024 — не разовый случай» **снять**: по двум независимым
путям два следующих года прошли без ИИ-премий. Честная зацепка: «премии 2024 года — пока
единственный год, когда ИИ-работы взяли сразу две; прошло два цикла, третьей не случилось».

### 1.5. Новые системы высокого уровня с мая 2026

| № | Утверждение для главы | Число | База в той же единице | Источник | Прямое чтение | Дословно | VFY |
|---|---|---|---|---|---|---|---|
| B36 | AlphaEvolve — **белая бумага**, не статья с рецензированием, спустя 18 месяцев | arxiv **2506.13131**, подана 16.06.2025, journal_ref пуст | — | arxiv API | да | «In this white paper, we present AlphaEvolve, an evolutionary coding agent» | **да** |
| B37 | **Главный разбор: заявку AlphaEvolve человек побил за 8 дней.** Задача о суммах и разностях множеств, показатель θ | было известно **θ = 1,14465** → AlphaEvolve (14.05.2025, на наборе из **54 265** целых) **θ = 1,1584** | Robert Gerbicz, arxiv **2505.16105**, **22.05.2025**: **θ = 1,173050** явной конструкцией множества U из более **10^43546** элементов, «на бесплатной библиотеке GMP». Прирост человека над моделью (**+0,01465**) **больше** прироста модели над прежним рекордом (**+0,01375**) | arxiv API, абстракты обеих работ | да | Gerbicz: «In the case of the sum and difference of sets problem, AlphaEvolve, using a set of 54265 integers, improved the known lower bound of θ=1.14465 to θ=1.1584. In this paper, we present an improved bound θ=1.173050… For fast integer and floating-point arithmetic, we used the (free) GMP library» | нет |
| B38 | И побили ещё раз через 19 дней после заявки | Fan Zheng, arxiv **2506.01896**, **02.06.2025**: **θ = 1,173077** | B37 | arxiv API | да | «improves upon recent results by both DeepMind's AlphaEvolve (θ=1.1584) and subsequent explicit constructions (θ=1.173050)… a new lower bound of θ=1.173077» | нет |
| B39 | Где AlphaEvolve действительно устоял — как **последняя доводка классического метода**, в соавторстве с математиками | показатель матричного умножения ω < **2,371177** | прежняя лучшая оценка **2,371339** | Dupont, Eisenberger, Kozlovskii, Mehrabian, Ruiz, See, Zhou, **Alman**, **Vassilevska Williams**, Balog, arxiv **2608.16884**, 17.08.2026 | да, arxiv API | «we refine the resulting optimization algorithm with AlphaEvolve. Our combined approach yields an upper bound of ω < 2.371177, improving the previous best bound of 2.371339» | нет |
| B40 | **Автономные результаты в математике появились** — и DeepMind сам ставит им потолок | «исследовательская статья (Feng26), созданная ИИ **без всякого человеческого участия**»; полуавтономный разбор **700** открытых задач базы гипотез Эрдёша, в том числе **автономные решения четырёх** открытых вопросов; до **90%** на IMO-ProofBench Advanced | — | deepmind.google/blog/accelerating-mathematical-and-scientific-discovery-with-gemini-deep-think (11.02.2026, Thang Luong, Vahab Mirrokni) | да, curl | «A research paper (Feng26) generated by AI without any human intervention» · «An extensive semi-autonomous evaluation… of 700 open problems on Bloom's Erdős Conjectures database, including autonomous solutions to four open questions listed there» | **да** |
| B41 | **Потолок, названный самим вендором** — это и есть честная замена фразы «ни одного успеха» | Level 2 («publishable quality») работы **поданы** в журналы; Level 3 и Level 4 — **не заявляются** | из второй работы (18 задач с экспертами): «около половины нацелены на сильные конференции, включая **одно принятие на ICLR'26**» | тот же блог | да | «Level 2 ("publishable quality") works have been submitted to reputable journals. **Currently, we do not claim any Level 3 ("Major Advance") and Level 4 ("Landmark Breakthrough") results**» | **да** |
| B42 | Верификатор у Aletheia — **на естественном языке**, не Lean. Это важно для оси | — | AlphaProof: Lean, машинная проверка (разбор №9) | тот же блог | да | «It features a natural language verifier to identify flaws in candidate solutions» | нет |
| B43 | **Где верификатор машинный — заявка стоит.** Команды агентов Gemini 4 + доказательства в Lean | термоядерный синтез с инерционным удержанием: стоимость счёта (кубиты + операции) **в 11,8×** ниже, память **5 650 → 4 338** кубитов с коррекцией ошибок; цитохром **P450**: **2,5×**, память **481 → 333** кубита; светочувствительная молекула — **8×**; алгоритм Гровера — **2,57×**; процедура arcsin — **290×** | каждое число — против прежней реализации того же алгоритма, в той же единице; библиотека Lean, постановки задач и проверенные решения **открыты на GitHub** | deepmind.google/blog/finding-faster-quantum-algorithms-with-agents-and-formal-verification (23.11.2026; Shirobokov, Jaderberg, Babbush и др., DeepMind + Google Quantum AI) | да, curl | «Our agent teams cut the required computing cost (a metric that combines required qubits and operations) by 11.8×, and lowered required memory from 5,650 to 4,338 error-corrected qubits» · «Our agent teams proved each result using Lean, a formal theorem prover» | **да** |
| B44 | И там же — **названная граница**, без которой кадр врёт | — | первым квантовым машинам с коррекцией ошибок этих ресурсов всё равно не хватит | тот же блог | да | «Running these algorithms in scientific simulations would still demand more computational resources than the first error-corrected quantum computers are likely to provide, but these improvements are significant» | нет |
| B45 | Co-Scientist: заявка **проверена экспериментом и опубликована** — но проверяла её сама лаборатория-пользователь | из **25** препаратов, прогнанных в человеческих печёночных микроорганоидах, значимую антифибротическую активность дали **5** | из этих пяти **три были уже известными** антифибротиками и только **два** — рекомендациями модели; у ворино­стата — снижение вызванных TGFβ изменений структуры хроматина на **91%** | Guan et al. (21 авт., последний **Gary Peltz**, Стэнфорд), «AI-Assisted Drug Re-Purposing for Human Liver Fibrosis», **Advanced Science**, 14.09.2025, doi 10.1002/advs.202508751; препринт bioRxiv 10.1101/2025.04.29.651320 (04.05.2025) | да, Crossref abstract | «three previously characterized anti-fibrotic drugs and two AI co-scientist-recommended drugs that targeted epigenomic modifiers exhibited significant anti-fibrotic activity» · «reduced TGFβ-induced chromatin structural changes by 91%» | нет |
| B46 | Линия продолжилась в 2026 — но это **препринт и по-прежнему в пробирке** | Guan & Peltz, bioRxiv 10.64898/2026.11.02.763750, **04.11.2026**, 2 автора | из многих препаратов, работавших **профилактически**, уже идущий фиброз снизил **только** вориностат | там же | да, Crossref abstract | «while multiple drugs prevented fibrosis when co-administered prophylactically with TGFβ1, only the FDA-approved pan-HDAC inhibitor Vorinostat (SAHA) successfully reduced an established, ongoing fibrosis» | **да** |

### 1.6. Инструменты литературной работы

| № | Утверждение для главы | Число | База в той же единице | Источник | Прямое чтение | Дословно | VFY |
|---|---|---|---|---|---|---|---|
| B47 | **NotebookLM переименован в Gemini Notebook.** Название в главе надо менять | — | — | notebooklm.google (заголовок страницы и весь текст) | да, curl | «Gemini Notebook \| AI Research Tool & Thinking Partner»; свежая запись блога Google — «Raising the bar on quality in Gemini Notebook», 09.12.2026 | **да** |
| B48 | «17 млн активных в месяц» — **снять**: числа Google прямым чтением не нашёл | — | — | — | **нет** | — | — |
| B49 | Корпус Elicit — **138 млн** статей, и у него теперь есть знаменатель | **≈138 млн** после дедупликации; обновление — **еженедельно** | Semantic Scholar **200+ млн** · OpenAlex **243 млн** из 260 000+ источников · PubMed **33+ млн** · Web of Science **71 млн** · Scopus **65 млн**. То есть корпус Elicit **меньше своего крупнейшего источника** | support.elicit.com/en/articles/553025 (статья от 30.09.2026) | да, curl | «Elicit searches across over 138 million academic papers from Semantic Scholar, PubMed, and OpenAlex… Elicit eliminates incomplete listings from its results, for a total of about 138 million papers from these sources» | **да** |
| B50 | «**~4× быстрее**» — **снять** (пользовательское исследование вендора). На замену — измеренные числа с человеческой базой | скрининг аннотаций: чувствительность **97%**, специфичность **93%**; полный текст: 99,5% и 70%; извлечение данных — **96%** точности | **человеческая пара рецензентов на аннотациях: 98% чувствительности и 69% специфичности** (сопоставление приводит сам вендор) | elicit.com/blog/evaluating-elicit-slr | да, curl | «97% sensitivity and 93% specificity on abstract screening… For comparison, human dual reviewers achieve 98% sensitivity and 69% specificity on abstracts» | **да** |
| B51 | **Независимая рецензируемая проверка Elicit существует** — это меняет судьбу заявки в счёте линии | **81,4%** точности у Elicit | **86,7%** у людей-рецензентов; разница **статистически незначима**; на 43 исследованиях и 602 точках данных против согласованного эталона; там, где Elicit и человек извлекли одно и то же, это было верно в **100%** случаев | Hilkenmeier et al., Social Science Computer Review, **03.12.2025**, doi 10.1177/08944393251404052, 4 авт. | да, Crossref abstract | «Elicit achieved an overall accuracy of 81.4%, compared to 86.7% for human reviewers—a difference that was not statistically significant» | нет |
| B52 | Есть и рандомизированное испытание — но **препринт**, и «ИИ-ассистированное», не «ИИ вместо» | точность: разница **0,57** по шкале 0–100 (95% ДИ −1,29…2,43) — нет разницы; время: быстрее на **24,82 минуты** (95% ДИ 18,80…30,84); пропуски данных **3,6% против 3,4%**, мелкие ошибки **6,7% против 6,5%**; дешевле на **$181,98** на 50 исследованиях | рука «только человек», 50 РКИ, слепой независимый оценщик, протокол заранее на osf.io/uykg8 | Lee et al. (10 авт.), medRxiv 10.64898/2026.11.02... → doi **10.64898/2026.02.25.26347053**, 27.02.2026 | да, curl medrxiv + Crossref | «AI-assisted data extraction using Elicit® showed noninferior accuracy, faster completion times… suggest AI-assisted data extraction can **replace one human-only data extractor**» | **да** |
| B53 | Consensus жив и растёт — числа вендорские | ищет по **400 млн** научных работ; **10 млн+** пользователей; **12 500+** организаций; **150 млн+** обработанных вопросов | B49 (OpenAlex 243 млн) — то есть «400 млн работ» шире любого источника Elicit | consensus.app/home/about-us | да, curl | «Free to use. Searches 400M scholarly works» · «10M+ researchers, students, and clinicians» | **да** |
| B54 | Elicit: аудитория — вендорская заявка | **8,9 млн** исследователей; «8 из 20 крупнейших фармкомпаний» | — (база не найдена) | elicit.com | да, curl | «Used by 8.9M researchers and 8 of the top 20 pharmaceutical companies» | **да** |

### 1.7. Облачные лаборатории: ECL

| № | Утверждение для главы | Число | База | Источник | Прямое чтение | Дословно | VFY |
|---|---|---|---|---|---|---|---|
| B55 | **«200+ приборов» подтверждено — но это ТИПЫ приборов, а не штуки** | «свыше **200 различных типов** приборов онлайн, включая ВЭЖХ, масс-спектрометрию и ЯМР» | — **база не найдена**: сопоставления с приборным парком крупного центра в источнике нет | emeraldcloudlab.com/how-it-works/run/ | да, curl | «ECL currently has over 200 different types of instruments online, including HPLC, Mass Spectrometry, and NMR» | **да** |
| B56 | Второе место у вендора формулирует это иначе — расхождение надо знать | «полный контроль над **200+ уникальными научными приборами**»; «никакого времени на освоение для **200+ приборов**, уже стоящих онлайн»; эксперимент стартует «в течение **24 часов** с момента отправки» | B55 | каталог приборов ECL, PDF 18 с. (emeraldcloudlab.com/ecl_catalog.pdf) | да, curl + pdftotext | «Full Control of over 200 unique scientific instruments» · «No onboarding time for the 200+ instruments already online and waiting» | **да** |
| B57 | **«1 400 м²» описывает площадку, которой у ECL больше нет** | адрес на всех страницах сайта — **15500 Wells Port Drive, Austin, TX 78728** | число 1 400 м² из Nature 2022 относилось к площадке в Южном Сан-Франциско | emeraldcloudlab.com (подвал всех страниц, © 2026) | да, curl | «15500 Wells Port Drive Austin, TX 78728 … © 2026 Emerald Cloud Lab, Inc.» | нет |
| B58 | Опросные числа вендора в его же каталоге **стары на 13 лет** — если брать, то с датой | «свыше **80%** сообщают о доступе к приборам как о серьёзном препятствии»; самый популярный обход — личные просьбы в чужие лаборатории (**73%**); освоение каждого нового типа эксперимента — около месяца | — | тот же каталог; подпись к опросу в тексте — «(industry and academia) (2013)» | да, pdftotext | текст каталога выписан построчно | нет |
| B59 | Ссылка на Nature подтверждена, **тело статьи — нет** | Carrie Arnold, «Cloud labs: where robots do the research», Nature **606**(7914):612–613, 13.06.2022, doi 10.1038/d41586-022-01618-x | — | Crossref | да (метаданные) | заголовок, автор, том, страницы, дата — сверены | нет |

**Числа «1 400 м²», «один-два техника», «нижний тариф от $24 000/мес», «CMU Cloud Lab — проект
$40 млн», «платформа ECL — $100 млн и 10 лет» подтвердить не удалось**: Nature 606 за пейволом,
в PMC не выложена (§5). В главу — только с пометкой источника и года, либо снять.

### 1.8. Идентификаторы майской главы: все пять существуют

Каждый — `curl` к arxiv API (не WebFetch), дословная выписка заголовка и первого автора.

| ID | Заголовок (дословно) | Первый автор | Дата / статус | Вердикт |
|---|---|---|---|---|
| **arxiv:2510.15939** | «Hallucinations in AlphaFold3 for Intrinsically Disordered Proteins with disorder in Biological Process Residues» | **Shreya Gopalan** (2 авт., второй Sundar Narayanan) | 08.10.2025, v2 11.11.2025; журнала нет | **существует**, тема совпадает; **числа в главе не те** — см. §2.1 |
| **arxiv:2504.17587** | «Enhancing gravitational-wave detection: a machine learning pipeline combination approach with robust uncertainty quantification» | **Gregory Ashton** (3 авт.: Ashton, Ann-Kristin Malz, Nicolo Colombo; все — Royal Holloway) | 24.04.2025, v3 12.01.2026; **опубликована: Phys. Rev. Lett. 136, 011402 (08.01.2026), doi 10.1103/yfb3-fgf2** | **существует**; **утверждения главы в ней нет** — см. §2.2 |
| **arxiv:2512.00967** | «Machine Learning for Exoplanet Discovery: Validating TESS Candidates and Identifying Planets in the Habitable Zone» | **Sarah Huang** (2 авт., вторая Chen Jiang; аффилиация в тексте — Max-Planck-Institut für Sonnensystemforschung) | 30.11.2025; журнала нет | **существует**; часть чисел надо поправить — см. §2.3 |
| **arxiv:2504.08066** | «The AI Scientist-v2: Workshop-Level Automated Scientific Discovery via Agentic Tree Search» | **Yutaro Yamada** (8 авт.) | 10.04.2025 | **существует**, автор «Yamada» подтверждён (в Источниках майской главы до сих пор стоит «Lu» — поправить) |
| **arxiv:2602.05930** | «Compound Deception in Elite Peer Review: A Failure Mode Taxonomy of 100 Fabricated Citations at NeurIPS 2025» | **Samar Ansari** (1 авт.) | 05.02.2026; журнала нет | **существует** (не моя тема, проверено попутно — закрывает строку 6 §3) |
| **Akdel 2022 NSMB** | «A structural biology community assessment of AlphaFold2 applications» | **Mehmet Akdel** (34 авт.) | Nature Struct Mol Biol **29**(11):1056–1067, ноябрь 2022, doi 10.1038/s41594-022-00849-w | **существует**; **приписанное ей число и направление вывода — ложны**, см. §2.1 |

---

## 2. Что изменилось с мая 2026 и что теперь неверно

### 2.1. P0: «~22% остатков в IDP галлюцинированы (Akdel 2022 NSMB)» — число не из той статьи, и вывод статьи обратный

Полный текст Akdel et al. прочитан напрямую (Europe PMC, PMC9663297, 88 тыс. знаков).
**Слова «hallucination» в статье нет ни разу. Строки «22%» нет ни разу.** Что в ней есть:

- «For 11 proteomes, an average of **25% additional residues** can be confidently modeled when
  compared with homology modeling»;
- «**AF2-based predictions of protein disorder and complexes surpass dedicated tools**»;
- «pLDDT and window averages of pLDDT or SASA **outperformed IUPred2**, indicating that AF2's
  low-confidence predictions are **enriched for IDRs**»;
- «Around half the residues in AF2 predictions of the 11 model species are of low confidence»;
- комплексы: **31%** верно предсказанных моделей против **7%** у GRAMM.

То есть статья, на которую майская глава ссылается как на обвинение AlphaFold по разупорядо­
ченным белкам, сообщает **ровно противоположное**: метрика уверенности AF2 **узнаёт**
беспорядок лучше специализированного предсказателя. Это инверсия направления — худший класс
ошибки атрибуции.

**Как должно звучать.** Числа провала на IDP брать **только** из arxiv:2510.15939 (и это
AlphaFold **3**, не 2): из 72 белков базы DisProt — **32% остатков** расходятся с DisProt,
**18% остатков**, связанных с биологическими процессами, галлюцинированы, **10%** —
контекстное расхождение; **30-40% протеома человека** — IDP (это единственное число главы,
которое в источнике есть дословно). Akdel 2022 переставить в **базу** разбора №1 («AF2
добавляет 25% уверенно смоделированных остатков к гомологичному моделированию; комплексы 31%
против 7% у классического докинга») и назвать её вывод по беспорядку как есть.

**Оговорка к 2510.15939, которую надо произнести:** препринт двух авторов без журнала, и в его
абстракте **пропущено число** («with percent representing hallucinations» — цифра выпала).
Класс источника — предел его веса на кадре.

### 2.2. P0: атрибуция LIGO — статья Ashton не говорит того, что ей приписано

В arxiv:2504.17587 / PRL 136, 011402 **нет** утверждения «ML-конвейеры сопоставимы на
5-50 M☉, уступают на нейтронных звёздах и экстремальных отношениях масс»: слов «mass ratio» и
«matched filter» в тексте нет вовсе, «neutron star» встречается дважды и в другом смысле. Нет
и «калиброванных 95%».

**Что статья действительно делает — и это сильнее для оси.** ML не заменяет согласованную
фильтрацию, а **стоит поверх неё**: модели (логистическая регрессия и MLP) комбинируют выходы
уже работающих конвейеров GstLAL, PyCBC, MBTA, CWB — признаками служат их же IFAR, SNR и
оценки масс и спинов. Конформное предсказание даёт калиброванную уверенность для отдельного
события. На GWTC-3 это поднимает уверенность по подпороговому кандидату **GW200311_103121**,
который, «если он реален, был бы лишь **третьим** зарегистрированным сигналом от слияния
нейтронных звёзд».

**Базы, которые надо забрать:** «As of GWTC-4.0… the LVK collaborations have detected **over
200 signals** arising from CBC sources» — значит «~150 подтверждённых событий к 2026» в главе
надо поправить на **более 200 по GWTC-4.0**. И оттуда же про классический режим: кандидаты с
p_astro > 0,5 считаются значимыми «с оценочной долей засорения неастрофизическими источниками
**10-15%**».

**Куда девать утверждение про массы.** Если оно нужно лекции — искать его настоящий источник
(обзоры по ML в гравитационных волнах, конкурс MLGWSC). Пока источник не найден — **снять**.

### 2.3. P1: TESS — «точность 83,9%» и «~16% ложных» надо переписать

Полный текст arxiv:2512.00967 прочитан. Поправки:

- **Лучшая модель — случайный лес, не свёрточная сеть**, и обучается не на кривых блеска, а
  на **11 табличных признаках** (параметры транзита, планеты и звезды). «Вход — кривые блеска
  (~50 000 звёзд)» в карточке №6 относится к Shallue & Vanderburg 2018, не к этой работе.
- **83,9% — это не «точность по планетам TESS», а показатели на тестовой выборке Kepler**:
  «precision (0.839), recall (0.852), accuracy (0.839)… F1 score of 0.846».
- **«~16% ложных» — снять**: в статье такого числа нет; 16,1% — это просто 100 − 83,9, то есть
  доля ошибок перекрестной проверки, а не доля ложных срабатываний. Настоящее число есть и
  лучше: из **559** TOI, уже помеченных как ложные срабатывания, модель отсеяла **384** —
  точность **68,7%**, то есть **175 из 559 (31,3%)** известных ложных она назвала планетами.
- Полнота по подтверждённым — **358 из 418 = 85,6%**, дословно: «correctly recovered 86%
  (**358/418**) of all previously confirmed TESS exoplanets in a blinded validation test».
  ~~Прежняя запись строки: «**361 из 418 = 86,4%**», и она стояла ПЕРЕД авторской скобкой.~~
  **Снято 12.12.2026, нашла сессия деки.** Числа 361 в источнике нет: оно получается, если взять
  авторские округлённые «86%», достроить их до «86,4%» и умножить на 418. То есть **наш пересчёт
  стоял впереди авторского числа и без пометки, что он наш**, — а поскольку при нём был процент,
  он выглядел точнее дословной скобки. Дека: «следующий, кто придёт в эту строку, с равным правом
  возьмёт 361». Снято, а не помечено, по тому же решению, что и AUC Ковача: **числа, которого в
  источнике нет, в замке не держим.**

  **Разница, которую эта строка показывает лучше любого правила.** `358/418 = 85,6%` — законная
  арифметика: **оба целых из источника**. `86% → 86,4% → ×418 → 361` — не арифметика, а
  **обращение округления**: оно выдумывает разряд, которого у автора не было, и выдаёт результат
  за измерение. Первое делать можно всегда, второе — никогда.
- **«AUC 0,89» СНЯТО 12.12.2026 — числа нет ни в одной из двух работ.** Прямое чтение полного
  текста работы 2026 года (`ar5iv` 2512.00967): **`AUC` — 0 вхождений, `area under` — 0
  вхождений.** Работа площади под кривой не сообщает вообще. Её таблица 4 даёт по лучшему
  алгоритму: Precision **0.839** · Recall **0.852** · Accuracy **0.839** · F1 **0.846** — то
  есть ровно три числа, которые глава и несёт. Единственное вхождение «0.89» в тексте — значение
  звёздного параметра внутри таблицы данных, не показатель качества. У Шеллу и Вандербурга (другая
  работа, Кеплер) — **0.988**. Применён прецедент перовскитов: **число без источника снимается, а
  не ищется в третьем месте**; заголовок заявки #6 переписан на измеренное — слепую проверку
  358 из 418, на которой судьба и держится.
- **Имя «TESS CNN» тоже снято:** таблица 4 той же работы даёт лучшим **Random Forest** (accuracy
  0.839) против Decision Tree 0.813 и KNN 0.792, а глава это и говорит прямо — «лучший результат
  там дал случайный лес на одиннадцати табличных признаках, а не свёрточная сеть». Реестр
  противоречил главе **именем**, а не числом, и ни один числовой проход этого поймать не мог.
- **Ловушка в этой же таблице, назвать обязательно:** **0.839 стоит в ней ДВАЖДЫ — как Precision
  и как Accuracy.** Русское «точность» покрывает оба, так что метка главы двусмысленна, а значение
  при этом верное в любом чтении — то есть ошибка здесь не случилась **по совпадению**, а не
  потому, что её поймали. Метку развести: «точность» → Precision, и добавить Accuracy отдельно
  либо не называть её вовсе.
- **1 595** — это новые высокоуверенные кандидаты, ещё не подтверждённые TFOPWG; всего же
  модель назвала планетами **2 449 из 3 987** прогнанных TOI. Абстракт статьи в одном месте
  даёт 1 595, в другом 2 449 — на кадре писать оба с расшифровкой.
- **Базы в той же единице, которые надо взять:** «over **5500** confirmed exoplanets via the
  transit method and around **10000** additional candidates awaiting validation»; AstroNet
  (Shallue & Vanderburg 2018) — **98,8%** точности ранжирования; AstroNet-Triage — **93%**
  сокращения непланетных сигналов; улучшение над AstroNet-Vetting — **11%**.

### 2.4. P0: Aurora и «5000×» · P0: «5-15 м/с»

Разобрано в B26–B32. Коротко: Aurora **опубликована** (Nature 641, 1180–1187, 21.05.2025),
1,3 млрд параметров **подтверждено**; «5000×» в Nature-версии **нет** — там ≈0,6 с на час
заблаговременности на одном A100 и «**примерно 100 000-кратное** ускорение относительно CAMS»,
и это по-прежнему скорость прогона, а не качество. «Недопредсказание пиковых ветров 5-15 м/с»
в Charlton-Perez **отсутствует**; настоящие числа — **25–26 м/с против 34 м/с** в анализе IFS
(недобор 8–9 м/с) и **4–8 м/с** недобора на 850 гПа. И отдельно: изученные в той статье модели
— FourCastNet, Pangu-Weather, GraphCast, FourCastNet-v2; **ни AIFS, ни Aurora в ней нет**, так
что приписывать этот промах им нельзя. Для AIFS есть собственное, свежее и прямое —
**B32** (блог ECMWF, 27.03.2026).

### 2.5. P0: A-Lab — оба числа карточки №12 не держатся

Разобрано в B8–B16. Заявка теперь **36 из 57** (авторская правка Nature 650, E1, 19.01.2026),
а не 41 из 58. Критика — **рецензируемая** (PRX Energy 3, 011002, 07.03.2024), цитировать как
**Leeman et al.**, и её вывод не «35 из 36 с ошибками», а **«ни одного нового материала не
открыто»** при 43 разобранных продуктах синтеза. «Истинная доля ближе к 1-2 из 58» — оценка
главы, в опубликованной критике её нет; **снять**.

Отдельно: майская глава транслитерирует Schoop как «Шуп». Немецкое «Schoop» по-русски —
«Шооп». Это не фактическая ошибка, но на кадре с именами стоит поправить; и первым автором
называть **Лимана (Leeman)**, а Шооп и Палгрейва — старшими авторами.

### 2.6. Держится ли «ни одного подтверждённого успеха автономной генерации гипотез» на 12.12.2026

**В нынешней формулировке — нет. Это уже ложь.** Три прямо прочитанных случая:

1. **B40.** DeepMind заявляет исследовательскую статью, «созданную ИИ без всякого
   человеческого участия», и **автономные решения четырёх** открытых вопросов из базы гипотез
   Эрдёша при полуавтономном разборе 700 задач (блог 11.02.2026).
2. **B43.** Команды агентов Gemini 4 улучшили квантовые алгоритмы, **каждый результат доказан
   в Lean**, библиотека и проверенные решения **открыты** — то есть проверяемы любым третьим
   лицом. Числа с базой в той же единице: 11,8× по стоимости, 5 650 → 4 338 кубита, 290× на
   arcsin (блог 23.11.2026).
3. **B45.** Гипотезы Co-Scientist **проверены экспериментом и опубликованы** с рецензией
   (Advanced Science, 14.09.2025): из 25 препаратов 5 сработали, и **два из пяти** — именно
   рекомендации модели, у вориностата 91% по изменениям хроматина.

**Как утверждение спасается — расщеплением по верификатору, то есть по самой оси лекции:**

> Там, где заявку проверяет **доказательство** — автономные результаты в 2026 году появились и
> устояли: четыре открытых вопроса базы Эрдёша, квантовые схемы с доказательствами в Lean и
> открытыми артефактами. Там, где заявку должен проверить **эксперимент**, ни одного случая
> независимо подтверждённой автономной генерации гипотез по-прежнему нет: единственный
> доведённый до рецензируемого журнала случай — ИИ-**ассистированный**, проверяла его сама
> лаборатория-пользователь, три из пяти сработавших препаратов были известны до модели, и
> дальше пробирки дело не ушло.

И у этой формулировки есть опора **в словах самого вендора** (B41): «Currently, we do not claim
any Level 3 ("Major Advance") and Level 4 ("Landmark Breakthrough") results», а работы уровня
«publishable quality» — **поданы**, не приняты (из 18 задач второй работы — одно принятие на
ICLR'26). Это сильнее любой нашей оценки, потому что это потолок, поставленный заявителем.

**Метка:** `[VFY-day-of]` обязательна на всё §2.6 целиком — ровно как и записано в §5 плана.

### 2.7. Новое, чего в майской главе нет вовсе, и что стоит внести

- **B24/B25 — уход внешних ИИ-моделей из ECMWF.** Измеренный провал на оси: классика
  улучшилась — ИИ-модели испортились, потому что доучены на её прежней версии. Кандидат в
  строку-наблюдение или внутрь разбора №3.
- **B37/B38 — AlphaEvolve побит человеком за 8 дней**, причём прирост человека больше прироста
  модели. Готовый разбор подмены с числами в одной единице.
- **B43 — квантовые алгоритмы с доказательствами в Lean.** Кандидат в пару или замену разбору
  №9 (AlphaProof): свежее на два года, числа с базой, артефакты открыты.
- **B30 — «давление взяли, ветер нет».** Один кадр, две плашки, безупречная база.
- **B51/B52 — независимая проверка Elicit**: 81,4% против 86,7% у людей (рецензируемая) и
  рандомизированное испытание (препринт) с «быстрее на 24,82 минуты» и «дешевле на $181,98».
  Судьбу заявки Elicit в счёте линии надо менять с «не проверена независимо» на **«проверена
  независимо, усохла на 5,3 процентных пункта точности — незначимо»**.
- **B45/B46 — судьба заявки Co-Scientist** меняется с «не проверена никем» на **«проверена
  экспериментом самой лабораторией-пользователем, независимой репликации нет»**.
- **Periodic Labs** (строка 8 §3, «не искали — закрыть»): прямое чтение periodiclabs.ai на
  12.12.2026. Запуск 30.09.2025; высокопроизводительные лаборатории в Менло-Парке «работают
  24/7»; 15.09.2026 объявлена **Periodic Neon** — модель на **1 трлн параметров**, доученная
  на данных собственных лабораторий и развёрнутая в них. Заявка — **не об открытии материалов,
  а о чтении дифрактограмм**: «Periodic Neon outperforms both Claude Fable 5.1 and GPT-6 Astra
  for diffraction analysis», «Pareto-optimal model for challenging XRD analysis». То есть
  коммерческая ставка сделана **ровно на то звено, которое критика A-Lab назвала ненадёжным**
  (B16), и проверена она только вендорским бенчмарком. Среди основателей — **Dogus Cubuk**,
  соавтор той самой статьи A-Lab в Nature и GNoME, и Liam Fedus (OpenAI). Измеренного открытия
  материалов на сайте нет.

---

## 3. Что снять

1. «~22% остатков в IDP-регионах галлюцинированы (Akdel 2022 NSMB)» — **снять число и
   атрибуцию**; взять 32%/18%/10% из arxiv:2510.15939, Akdel переставить в базу (§2.1).
2. «ML-конвейеры сопоставимы на 5-50 M☉, уступают на нейтронных звёздах и экстремальных
   отношениях масс (Ashton 2504.17587)» — **снять**: утверждения в статье нет (§2.2).
3. «Конформное предсказание — калиброванные 95%» — **снять**: числа в статье нет.
4. «~150 подтверждённых событий к 2026» — заменить на **более 200 по GWTC-4.0**.
5. «Aurora 5000× быстрее» — **снять**; в Nature-версии ≈100 000× относительно CAMS, и это
   скорость прогона (§2.4).
6. «Недопредсказание пиковых ветров 5-15 м/с» — **снять**; 25–26 против 34 м/с (§2.4).
7. «Aurora/GraphCast/Pangu не оперативны в нацслужбах» — переписать: с 11.05.2026 ECMWF
   **прекратил** их реальное время, и причина названа (B24).
8. «A-Lab: 41 из 58» — заменить на **36 из 57**, назвав исходную заявку как исходную (B8/B9).
9. «Из 36 разобранных 35 с ошибками», «чистым остался 1 из 36», «истинная доля ближе к 1-2 из
   58» — **снять все три**; у опубликованной критики другой и более сильный вывод (B14).
10. «Критика — ChemRxiv 01.2024» — дополнить: **PRX Energy 3, 011002, 07.03.2024**, автор
    первый — Leeman (B13/B15).
11. «TESS: точность 83,9%, ~16% ложных» — переписать по §2.3; «CNN» на случайный лес.
12. «Boltz обогнала AF3 по внедрению» — **снять**: все доступные мне метрики внедрения говорят
    обратное, 16 630 цитирований против 623 + 943 (B6).
13. «Elicit ~4× быстрее» — **снять**; заменить на B50/B51/B52.
14. «NotebookLM 17 млн активных в месяц» — **снять** (числа Google прямым чтением нет) и
    переименовать продукт в **Gemini Notebook** (B47/B48).
15. «ECL 1 400 м²» — либо снять, либо прямо сказать «площадка в Южном Сан-Франциско на 2022
    год; с 2023 ECL в Остине» (B57).
16. «AlphaFold DB 200+ млн» — поправить на **свыше 260 млн**, назвав и вторую цифру с того же
    экрана (B1/B2); «~200 тыс. структур PDB с 1971» — на **264 050** (B3).
17. «Sakana v2: автор Lu» в Источниках — на **Yamada** (§1.8).
18. «Ни одного подтверждённого успеха автономной генерации гипотез» — **в нынешнем виде
    снять**, заменить расщеплением по верификатору из §2.6.

---

## 4. Что искали и не нашли

| Что искали | Как | Исход |
|---|---|---|
| Число активной аудитории NotebookLM / Gemini Notebook от Google | прямое чтение notebooklm.google, blog.google (RSS, раздел продукта, запись 09.12.2026), gemini.google/notebook | **не нашли.** На страницах Google числа нет; тело записи блога собирается скриптами. Ходившие «17 млн» и «30 млн» — только вторичные блоги. Рекомендация: снять (это метрика использования, в счёт линии и так не входит) |
| База к «200+ типов приборов» ECL — приборный парк сопоставимого центра | каталог ECL (PDF, 18 с.), три страницы сайта | **не нашли.** Вендор сопоставления не даёт. Помечено «база не найдена» — это находка, а не пробел отчёта |
| Измеренное внедрение ИИ-прогнозов в национальных службах (не инфраструктура, а прогноз на столе дежурного) | индекс блога AIFS за 2025-2026 целиком, запись про Anemoi, страница изменений модели | **не нашли** измеренного. Нашли инфраструктурное: Anemoi разрабатывается ECMWF совместно с несколькими нацслужбами Европы (B34). Строку о нацслужбах держать как наблюдение без числа |
| Измеренное открытие материалов у Periodic Labs (а не заявка о модели) | periodiclabs.ai целиком: главная, лента новостей, запись 15.09.2026 | **не нашли.** Единственная заявка с числом — превосходство собственной модели над чужими на анализе дифрактограмм, на вендорском бенчмарке |
| Независимая проверка квантовых результатов B43 третьей стороной | индекс arxiv по AlphaEvolve-потомкам (15 работ, октябрь-декабрь 2026), блог DeepMind | **не нашли** (три недели с публикации — рано). Но артефакты открыты, и доказательства машинно проверяемы: это другой класс проверяемости, и так и надо сказать |
| Настоящий источник утверждения «ML уступает на нейтронных звёздах и экстремальных отношениях масс» | полный текст 2504.17587 (поиск по «mass ratio», «matched filter», «neutron star») | **не нашли.** Утверждение надо либо заново озаглавить источником, либо снять |
| Корригендум или отзыв у Coscientist (Boiko, Nature 624) — попутно | поле `updated-by` в Crossref у A-Lab; на Coscientist не проверялось | **не проверяли** — чужая тема (строка реестра №13); отмечаю, чтобы не считалось проверенным |
| Четвёртая премия, связанная с ИИ, за 2025-2026 | Wikidata SPARQL по P166 для трёх премий + raw wikitext Wikipedia | **не нашли** — и это и есть ответ (B35) |

---

## 5. Отказы доступа

| Источник | Что случилось | Чем заменено |
|---|---|---|
| **nobelprize.org** (все страницы и `api.nobelprize.org/2.1`) | **HTTP 403**, страница вызова Cloudflare «Just a moment… Enable JavaScript and cookies to continue». Повтор с полным набором браузерных заголовков — тот же 403. Проксирование через r.jina.ai — 401 «blocked… due to bad network reputation (AS20473)». Это свойство **сети**, не отсутствие источника ([#304-5]) | **два независимых пути, давшие совпадающий результат**: Wikidata SPARQL (`P166` + `P585`, 2024-2026) и raw wikitext страницы «List of Nobel laureates» через Wikipedia API. Класс источника — вторичный; отмечено в B35. **Если владельцу нужен первичный — попросить прочесть nobelprize.org из другой сети** |
| **Nature 606, 612–613** (ECL, doi 10.1038/d41586-022-01618-x) | пейвол: вместо текста отдаётся блок подписки («32.70 € / 30 days»). В Europe PMC: `isOpenAccess: N`, `pmcid: None`, `inEPMC: N` | метаданные ссылки сверены через Crossref (B59). **Тело не прочитано**: 1 400 м², один-два техника, от $24 000/мес, CMU $40 млн, ECL $100 млн и 10 лет — **остаются непроверенными** |
| **Nature Struct Mol Biol 29:1056** (Akdel 2022) | nature.com за пейволом | **обойдено**: Europe PMC `PMC9663297/fullTextXML`, открытый доступ, 88 тыс. знаков полного текста. Именно это чтение и дало находку §2.1 — её бы не было, остановись я на абстракте |
| **emeraldcloudlab.com/instrumentation/** | страница собирается скриптами: HTML 430 КБ, извлекаемого текста — 1 знак | **обойдено**: страница `/how-it-works/run/` (статическая, B55) + каталог приборов PDF через `pdftotext -layout` (B56). `pdftotext` в PATH нет — взят из `~/.local/lo-sysroot/usr/bin` с `LD_LIBRARY_PATH` по рецепту [#225-2] |
| **deepmind.google** (запись про квантовые алгоритмы) | без `--compressed` отдаёт сжатый поток, `curl` пишет бинарный мусор — выглядит как «страница пустая» | повтор с `curl --compressed` — текст получен полностью (B43/B44). Стоит занести в `notes/mcp-limitations.md` как отдельный случай |
| **periodiclabs.com** (без `.ai`) | HTTP 200 при теле 114 байт — пустая заглушка; легко принять за «сайта нет» | рабочие адреса — `periodiclabs.ai` и `periodic.com` (одно и то же тело, 187 КБ) |
| **RCSB Search API**, запрос «released before 1972» | пустое тело ответа при HTTP 200 → парсер падает. Это **пустой результат, а не ошибка**, и легко прочитать как сбой | взят работающий порог: released до 1977 года — **13** структур (B3) |
| **blog.google** (тело записи про Gemini Notebook, 09.12.2026) | текст за пределами вводной фразы собирается скриптами | числа не извлечены; см. §4, строка про аудиторию |

---

## 6. Что из этого нужно производственному кругу первым

1. **До правки главы** — переписать карточку №12 целиком (B8–B16) и шапку разбора №2 (§2.1):
   это не правка числа, а смена вывода.
2. **Счёт сквозной линии пересобрать**: судьба заявки Co-Scientist меняется (B45), судьба
   заявки Elicit меняется (B51), заявка Aurora «5000×» меняет формулировку усадки (B27),
   заявка A-Lab меняет и числитель, и знаменатель (B9). Итог «6 из 16» после этого
   **обязателен к пересчёту по файлу реестра** — я его не считаю, это не моя графа.
3. **Расщепление §2.6 вынести владельцу как решение**, а не вписывать молча: оно меняет вывод
   Раздела 5 и закрытие лекции.
4. Метки `[VFY-day-of]` на 12 строк таблицы (помечены в графе) + весь §2.6.
