# Сверка идентификаторов источников — Лекция 14 (папка lec-15), ФАЗА 1 numbers-lock

**Issue:** #382 · **Ветка:** `issue-382-lec-14-glava` · **Дата сверки:** 2026-12-12
**Предмет:** `library/lectures/lec-15/chapter.md`, `chapter-part2.md`, `chapter-part3.md`, `chapter-part4.md`
(майские артефакты). Дополнительно — точечная проверка `deck.yaml`, `speech.md`, `slides/`.

**Метод.** Идентификаторы извлечены скриптом (Python `re`, `grep -P` не использовался —
даёт ложный ноль по кириллице). Каждый идентификатор резолвился **прямым чтением**:
arXiv API (`export.arxiv.org/api/query?id_list=`, с `-L`: без следования редиректу
отдаёт 301 и пустое тело — это и есть ловушка «ложного нуля»), Crossref REST
(`api.crossref.org/works/...`), Europe PMC REST (полный текст для проверки утверждений),
OpenLibrary (ISBN). Ни одна ссылка в этом отчёте не взята из памяти агента: для каждой
выписан дословный заголовок и первый автор из ответа API. WebSearch не использовался.

---

## 1. Сводка числом

| показатель | число |
|---|---|
| записей в списке «Источники» (`chapter-part4.md:441-509`) | 120 (+ `56-bis`) |
| из них несут машинно-резолвимый идентификатор (arXiv / DOI / том+страницы / URL / ISBN) | **52** |
| записей без всякого идентификатора (имя + год + название инструмента) | 68 |
| уникальных arXiv-ID, извлечённых скриптом (19 вхождений) | **10** |
| уникальных DOI, извлечённых скриптом (13 вхождений) | **6** + 1 bioRxiv-номер |
| цитат с томом/страницами без DOI в тексте | 29 |
| bare-domain URL | 9 |
| ISBN | 1 |
| **подтверждено прямым чтением** | **42 записи** (в т.ч. все 10 arXiv-ID и все 6 DOI) |
| **расхождений найдено** | **14** (из них 4 — P0-класса: ложная атрибуция / число без источника) |
| **выдуманных / несуществующих ID** | **0** — все 10 arXiv-ID и 6 DOI резолвятся на заявленные работы |
| не удалось проверить | 10 (причины в §4) |
| непроверенным осталось | 0 из приоритетных групп (12 болевых точек + arXiv + DOI + тома пройдены полностью) |

**Главный положительный результат.** Три выдуманных майских arXiv-ID
(`2412.01184` Boltz, `2509.03029` AlphaProof, `2503.07372` Sakana) **в артефактах
отсутствуют полностью** — проверено сплошным грепом по всей папке `lec-15`: встречаются
только в `rendered/iteration-log.md:169-171` как запись о собственном исправлении. Неверный
том `Nature 593` у Coscientist тоже исправлен (`Nature 624` везде). Дата BLS — 2002,
верно. Фабрикации идентификаторов в текущей главе нет.

**Главный отрицательный результат.** Исправления мая закрыли *номера*, но оставили
**атрибуцию**: у пяти работ первый автор в главе — не первый автор статьи, у одной
ссылки заголовок принадлежит одной статье, а DOI — другой, у одной (Phoenics) неверны и
год и том, а у одного утверждения («22 % остатков») число не подтверждается **ни одним**
из двух источников, на которые оно сослано, и прямо противоречит абстракту одного из них.

---

## 2. Подтверждено прямым чтением

`#N` — номер в списке «Источники» `chapter-part4.md`. Заголовки — дословно из ответа API.

| идентификатор | где в главе | дословный заголовок | 1-й автор | год | журнал / том / стр. | как читал |
|---|---|---|---|---|---|---|
| arXiv 2107.07511 | part4:499 (#101) | A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification | Anastasios N. Angelopoulos | 2021-07-15 | — | arXiv API |
| arXiv 2202.11214 | part4:447 (#11) | FourCastNet: A Global Data-driven High-resolution Weather Model using Adaptive Fourier Neural Operators | Jaideep Pathak | 2022-02-22 | — | arXiv API |
| arXiv 2302.13971 | part4:495 (#98) | LLaMA: Open and Efficient Foundation Language Models | Hugo Touvron | 2023-02-27 | — | arXiv API |
| arXiv 2405.13063 | part4:447 (#10) | A Foundation Model for the Earth System | Cristian Bodnar | 2024-05-20 | — | arXiv API |
| arXiv 2408.06292 | part4:451 (#17) | The AI Scientist: Towards Fully Automated Open-Ended Scientific Discovery | Chris Lu | 2024-08-12 | — | arXiv API |
| arXiv 2504.08066 | part4:451 (#18), chapter:51, speech:22/162 | The AI Scientist-v2: Workshop-Level Automated Scientific Discovery via Agentic Tree Search | **Yutaro Yamada** | 2025-04-10 | — | arXiv API |
| arXiv 2504.17587 | part4:455 (#29), part3:103, deck:365 | Enhancing gravitational-wave detection: a machine learning pipeline combination approach with robust uncertainty quantification | Gregory Ashton (+ Ann-Kristin Malz, Nicolo Colombo) | 2025-04-24 | **уже опубликовано: Phys. Rev. Lett. 136, 011402 (2026)** | arXiv API |
| arXiv 2510.15939 | part4:459 (#33), part2:51, part3:120, deck:381 | Hallucinations in AlphaFold3 for Intrinsically Disordered Proteins with disorder in Biological Process Residues | Shreya Gopalan (+ **Sundar** Narayanan) | 2025-10-08 | — | arXiv API |
| arXiv 2512.00967 | part4:455 (#25), part3:67, deck:333 | Machine Learning for Exoplanet Discovery: Validating TESS Candidates and Identifying Planets in the Habitable Zone | **Sarah** Huang (+ **Chen** Jiang) | 2025-11-30 | — | arXiv API |
| arXiv 2602.05930 | part4:459 (#36), part3:329, deck:469 | Compound Deception in Elite Peer Review: A Failure Mode Taxonomy of 100 Fabricated Citations at NeurIPS 2025 | **Samar Ansari** (единственный автор) | 2026-02-05 | — | arXiv API |
| 10.1038/s41586-021-03819-2 | part4:447 (#1) | Highly accurate protein structure prediction with AlphaFold | Jumper | 2021-07-15 | Nature 596, 583-589 | Crossref |
| 10.1038/s41586-024-07487-w | part4:447 (#2) | Accurate structure prediction of biomolecular interactions with AlphaFold 3 | Abramson | 2024-05-08 | Nature 630, 493-500 | Crossref |
| bioRxiv 2024.11.19.624167 (= 10.1101/2024.11.19.624167) | part4:447 (#3), part2:104 | Boltz-1 Democratizing Biomolecular Interaction Modeling | **Wohlwend** | 2024-11-20 | bioRxiv | Crossref |
| 10.1038/s41586-023-06735-9 | part2:121, part4:447 (#5), slides/s16:25 | Scaling deep learning for materials discovery | Merchant, Amil | 2023-11-29 | Nature 624, 80-85 | Crossref |
| 10.1038/s41586-023-06734-w | part2:129, part4:447 (#6) | An autonomous laboratory for the accelerated synthesis of inorganic materials | Szymanski, Nathan J. | 2023-11-29 | Nature 624, 86-91 | Crossref |
| 10.26434/chemrxiv-2024-5p9j4 | chapter:48, part2:147, part4:447 (#7), slides/s17:24 | Challenges in high-throughput inorganic material prediction and autonomous synthesis | **Leeman, Josh** (Schoop 6-й, Palgrave 7-й из 7) | 2024-01-07 | ChemRxiv (posted-content) | Crossref |
| 10.1038/s41586-023-06185-3 | part4:447 (#8) | Accurate medium-range global weather forecasting with 3D neural networks | Bi | 2023-07-05 | Nature 619, 533-538 | Crossref |
| 10.1126/science.adi2336 | part4:447 (#9) | Learning skillful medium-range global weather forecasting | Lam | 2023-12-22 | Science 382, 1416-1421 | Crossref |
| 10.1038/s41612-024-00638-w | chapter:66, part4:447 (#13) | Do AI models produce better weather forecasts than physics-based models? A quantitative evaluation case study of Storm Ciarán | Charlton-Perez, Andrew J. | 2024-04-22 | npj Climate and Atmospheric Science 7, article 93 | Crossref (`article-number: 93`) |
| 10.1038/s41586-023-06747-5 | part4:447 (#14) | Solving olympiad geometry without human demonstrations | Trinh | 2024-01-17 | Nature 625, 476-482 | Crossref |
| 10.1038/s41586-025-09833-y | chapter:63, part2:197, part4:447 (#15), speech:344 | Olympiad-level formal mathematical reasoning with reinforcement learning | **Hubert, Thomas** | 2025-11-12 | **Nature 651, 607-613** | Crossref |
| 10.1038/s41586-023-06792-0 | part4:451 (#16), slides/s09:26 | Autonomous chemical research with large language models | Boiko | 2023-12-20 | **Nature 624, 570-578** · PMID 38123806 · PMC10733136 | Crossref + Europe PMC |
| 10.1021/acscentsci.8b00307 | part4:451 (#20), chapter:396 | Phoenics: A Bayesian Optimizer for Chemistry | Häse | **2018-08-24** | **ACS Central Science 4, 1134-1145** | Crossref |
| 10.1038/s41586-021-03213-y | part4:451 (#21), chapter:396 | Bayesian reaction optimization as a tool for chemical synthesis | Shields | 2021-02-03 | **Nature** 590, 89-96 | Crossref |
| 10.1023/a:1008306431147 | part4:451 (#23) | Efficient Global Optimization of Expensive Black-Box Functions | Jones | 1998-12 | Journal of Global Optimization 13, 455-492 | Crossref |
| 10.3847/1538-3881/aa9e09 | part4:455 (#24) | Identifying Exoplanets with Deep Learning: A Five-planet Resonant Chain around Kepler-80… | Shallue | 2018-01-30 | The Astronomical Journal 155, 94 | Crossref |
| 10.1051/0004-6361:20020802 | part4:455 (#26), part3:63 | A box-fitting algorithm in the search for periodic transits | Kovács | **2002-07-29** | Astronomy & Astrophysics 391, 369-377 | Crossref |
| 10.1038/s41586-025-08790-w | chapter:47, part3:80, part4:455 (#27), speech:386 | **Functional connectomics spanning multiple areas of mouse visual cortex** | The MICrONS Consortium | 2025-04-09 | Nature 640, 435-447 | Crossref (абстракт прочитан) |
| 10.1038/s41586-025-08829-y | (в главе отсутствует) | Foundation model of neural activity predicts response to new stimulus types | Wang, Eric Y. | 2025-04-09 | Nature 640, 470-477 | Crossref |
| 10.1038/s41594-022-00849-w | part2:51, part3:120, part4:459 (#32), deck:381 | A structural biology community assessment of AlphaFold2 applications | Akdel | 2022-11 | Nat Struct Mol Biol 29, 1056-1067 · PMC9663297 | Crossref + Europe PMC |
| 10.1126/science.aac4716 | part4:461 (#37) | Estimating the reproducibility of psychological science | Open Science Collaboration | 2015-08-28 | Science 349, aac4716 | Crossref |
| 10.1126/science.aaf0918 | part4:461 (#38) | Evaluating replicability of laboratory experiments in economics | Camerer | 2016-03-25 | Science 351, 1433-1436 | Crossref |
| 10.1038/483531a | part4:461 (#39) | Raise standards for preclinical cancer research | Begley | 2012-03-28 | Nature 483, 531-533 | Crossref |
| 10.1371/journal.pmed.0020124 | part4:461 (#40) | Why Most Published Research Findings Are False | Ioannidis | 2005-08-30 | PLoS Medicine 2, e124 | Crossref |
| 10.1007/s11192-015-1765-5 | part4:475 (#64) | The journal coverage of Web of Science and Scopus: a comparative analysis | Mongeon | онлайн 2015-10-19, выпуск 2016 | Scientometrics 106, 213-228 | Crossref |
| 10.1103/PhysRev.140.A1133 | part4:487 (#66) | Self-Consistent Equations Including Exchange and Correlation Effects | Kohn | 1965-11-15 | Physical Review 140, A1133-A1138 | Crossref |
| 10.1063/1.1743957 | part4:487 (#67) | Phase Transition for a Hard Sphere System | Alder | 1957-11-01 | J. Chem. Phys. 27, 1208-1209 | Crossref |
| 10.1126/science.ade2574 | part4:491 (#77) | Evolutionary-scale prediction of atomic-level protein structure with a language model | Lin | 2023-03-17 | Science 379, 1123-1130 | Crossref |
| 10.1126/science.abj8754 | part4:491 (#78) | Accurate prediction of protein structures and interactions using a three-track neural network | Baek | 2021-08-20 | Science 373, 871-876 | Crossref |
| 10.1038/s41587-023-01773-0 | part4:493 (#87) | Fast and accurate protein structure search with Foldseek | van Kempen | 2023-05-08 | Nature Biotechnology 42, 243-246 | Crossref |
| ISBN 978-0-13-461099-3 | part4:503 (#108) | Artificial Intelligence (AIMA) | Stuart J. Russell, Peter Norvig | 2020-05-08 | Pearson | OpenLibrary API |
| Указ № 490 от 10.10.2019 | part4:234, 475 (#60) | «О развитии искусственного интеллекта в Российской Федерации» (вместе с Нац. стратегией до 2030) — ред. **от 15.02.2024** | Президент РФ | 2019 | kremlin.ru недоступен из этой среды; содержание и обе даты подтверждены вторым путём | consultant.ru/document/cons_doc_LAW_335184 |
| Указ № 124 от 15.02.2024 | part4:234, 475 (#61) | подтверждён как редакция Указа № 490 от 15.02.2024 | Президент РФ | 2024 | — | тот же источник |
| bioRxiv 10.1101/2025.06.14.659707 | part4:447 (#4, без ID) | Boltz-2: Towards Accurate and Efficient Binding Affinity Prediction | **Passaro** | 2025-06-18 | bioRxiv | Crossref |
| arXiv 2502.18864 | (в главе отсутствует) | Accelerating scientific discovery with Co-Scientist | Juraj Gottweis | 2025-02-26 | — | arXiv API (искал под #19) |
| rscf.ru · predictioncenter.org · alphafoldserver.com | part4:475, 499, part2:93 | — | — | — | HTTP 200 | `curl -sIL` |
| airi.net · materialsproject.org · ir.recursion.com | part4:202, 487, part2:71 | домены существуют, отдают 403 (бот-защита) — не «не существует» | — | — | — | `curl -sIL` |

---

## 3. РАСХОЖДЕНИЯ (главный результат)

Приоритет: **P0** — ложная атрибуция или число без источника; **P1** — неверный автор /
год / том; **P2** — уточнение формулировки.

| № | идентификатор | что написано в главе | что в действительности (прямое чтение) | что исправить дословно |
|---|---|---|---|---|
| **R1 · P0** | 10.1038/s41586-023-06792-0 (Coscientist) | `chapter.md:309`: «агентная система, использующая **GPT-4 и Claude (одновременно, в режиме разных ролей агентов)**»; `part4:451` (#16): «Coscientist CMU (**GPT-4 + Claude вместе**)»; `part4:385` (Q5): «GPT-4 + Claude, использование инструментов» | Абстракт Nature: «Coscientist, an artificial intelligence system **driven by GPT-4**». Полный текст (PMC10733136) упоминает Claude **дважды**, и оба раза — как **baseline для сравнения**: «Our baselines include OpenAI's GPT-3.5 and GPT-4, Anthropic's **Claude 1.3** and Falcon-40B-Instruct» / «with Claude v.1.3 demonstrating similar performance». Claude **не входит** в архитектуру Coscientist | во всех трёх местах: «система на **GPT-4**» (убрать Claude из архитектуры). Если нужно упоминание Claude — только так: «в работе GPT-4 сравнивался с Claude 1.3 и Falcon-40B как baseline» |
| **R2 · P0** | arXiv 2510.15939 + 10.1038/s41594-022-00849-w | `part2:51`: «**~22 % остатков** в IDP-регионах галлюцинированы AlphaFold (Akdel et al., NSMB 2022; продолжение — arxiv:2510.15939)»; `part3:120`: «из всех остатков в **AlphaFold DB с pLDDT < 50**, около **22 %** … для обновлённой AlphaFold DB». То же в `slides/s24-alphafold-idp.md:30,59`, `speech.md:428`, `speech.en.md:428` | Числа **22 %** нет ни в одном из двух источников. 2510.15939 (прямое чтение абстракта): **72 белка из DisProt**, модель — **AlphaFold3**, «**32 percent** of residues are misaligned with DisProt», «**10 percent** context-driven misalignment», «**18 percent** of residues associated with biological processes showed hallucinations». Никакого «AlphaFold DB / pLDDT < 50» в работе нет. Akdel 2022 (абстракт, PMC9663297) **не содержит** ни 22 %, ни оценки галлюцинаций и утверждает обратное по знаку: «AF2-based predictions of protein **disorder** and complexes **surpass dedicated tools**» | заменить на числа из работы: «**18 % остатков**, связанных с биологическими процессами, галлюцинированы AlphaFold3; 32 % остатков расходятся с разметкой DisProt — на выборке 72 белков DisProt (Gopalan & Narayanan, arxiv:2510.15939, 2025)». Снять «AlphaFold DB с pLDDT < 50» и «обновлённой AlphaFold DB». Akdel 2022 оставить как оценку применимости AF2, **не** как источник доли галлюцинаций. Правка каскадная: 6 мест (глава ×2, слайд ×2, речь RU+EN) |
| **R3 · P0** | 10.1038/s41586-025-08790-w (MICrONS) | `part4:455` (#27): заголовок «**Foundation model of neural activity predicts response to new stimulus types and anatomy**» при DOI `10.1038/s41586-025-08790-w` | Это **две разные статьи** одного выпуска Nature 640. DOI `…-08790-w` = «Functional connectomics spanning multiple areas of mouse visual cortex», The MICrONS Consortium, Nature 640, 435-447. Заголовок же (без «and anatomy») принадлежит `10.1038/s41586-025-08829-y` — Wang, Eric Y. et al., Nature 640, **470-477** | разбить на две записи: «**27.** The MICrONS Consortium (2025). Functional connectomics spanning multiple areas of mouse visual cortex. **Nature**, 640, 435-447, doi:10.1038/s41586-025-08790-w» и «**27-bis.** Wang, E. Y., Fahey, P. G., et al. (2025). Foundation model of neural activity predicts response to new stimulus types. **Nature**, 640, 470-477, doi:10.1038/s41586-025-08829-y» |
| **R4 · P0** | 10.1038/s41586-025-08790-w (число) | `chapter.md:47`, `part3:80`, `part3:84`, `part4:455`: «**более 200 000 нейронов**» | Абстракт: «co-registered with an electron microscopy reconstruction containing more than **200,000 cells** and 0.5 billion synapses»; кальциевая визуализация — «around **75,000 neurons**». 200 000 — это **клетки**, не нейроны | «более 200 000 **клеток**, ~500 млн синапсов, 4 км аксонов в 1 мм³» (и, где нужен счёт нейронов, «~75 000 нейронов функциональной визуализации»). ✓ подтверждено: «~500 млн синапсов» и «4 км аксонов» верны |
| **R5 · P1** | arXiv 2504.08066 (Sakana v2) | `part4:451` (#18): «**Lu, C.**, et al. (2025). Sakana v2» | Первый автор — **Yutaro Yamada** (далее Robert Tjarko Lange, Cong Lu, Shengran Hu; 8 авторов). Заголовок: «The AI Scientist-v2: Workshop-Level Automated Scientific Discovery via Agentic Tree Search» | «**18.** Yamada, Y., Lange, R. T., et al. (2025). The AI Scientist-v2: Workshop-Level Automated Scientific Discovery via Agentic Tree Search. **arxiv**, 2504.08066». Прожарка права. В `speech.md:162` уже стоит «Yamada и соавторы» ✓ — расхождение только в списке источников. #17 (Sakana v1, Lu, C. — Chris Lu) **верно** |
| **R6 · P1** | 10.1021/acscentsci.8b00307 (Phoenics) | `part4:451` (#20): «Häse, F., et al. (**2020**). Phoenics. **ACS Central Science, 6**»; `chapter.md:396`: «Häse et al. **2020**, Shields et al. 2021, **Nature Chemistry**» | Phoenics: **2018**, ACS Central Science **4**, 1134-1145. Shields et al. 2021 — **Nature** 590, 89-96, а **не** Nature Chemistry | «**20.** Häse, F., Roch, L. M., Kreisbeck, C., Aspuru-Guzik, A. (2018). Phoenics: A Bayesian Optimizer for Chemistry. **ACS Central Science**, 4, 1134-1145». В `chapter.md:396`: «Häse et al. **2018**, Shields et al. 2021, **Nature**» |
| **R7 · P1** | arXiv 2602.05930 (NeurIPS fake citations) | `part4:459` (#36): «**GPTZero Research** (2026). NeurIPS 2025 fake citations» | Единственный автор — **Samar Ansari**. Заголовок: «Compound Deception in Elite Peer Review: A Failure Mode Taxonomy of 100 Fabricated Citations at NeurIPS 2025». GPTZero в метаданных arXiv не фигурирует | «**36.** Ansari, S. (2026). Compound Deception in Elite Peer Review: A Failure Mode Taxonomy of 100 Fabricated Citations at NeurIPS 2025. **arxiv**, 2602.05930». Если «GPTZero Research» — отдельное независимое расследование, ему нужен свой идентификатор; сейчас его нет |
| **R8 · P1** | arXiv 2602.05930 (методология) | `part3:329`: «**Методология** (по анализу arxiv 2602.05930): **автоматическое разрешение DOI всех цитат** в принятых статьях NeurIPS 2025 … Затем ручная проверка помеченных» | В абстракте методология иная: анализ **100 уже выявленных** галлюцинированных цитат и построение **пятикатегорийной таксономии** отказов — Total Fabrication 66 %, Partial Attribute Corruption 27 %, Identifier Hijacking 4 %, Placeholder 2 %, Semantic 1 %; 100 % случаев — составные. Сплошного DOI-разрешения всего корпуса в работе не описано | переписать абзац под реальную методологию работы (таксономия 100 цитат), либо снять ссылку на 2602.05930 с описания конвейера. **Проверенные числа оставить** — они совпадают: «53 принятых статьи», «100+ фейковых цитат», «≈1 % принятых» (53/5290 = 1,0 %), «21 575 поданных / 5 290 принятых / 24,52 %» арифметически сходится |
| **R9 · P1** | arXiv 2512.00967 (TESS) | `part4:455` (#25): «**Huang, Y. & Jiang, X.** (2025). TESS CNN [**1 595 кандидатов**, 83,9 % точность]»; `part3:67`: «83,9 % точности **на отложенной валидации**» | Авторы — **Sarah Huang** и **Chen Jiang** → «Huang, S. & Jiang, C.». Абстракт: «83.9 % accuracy **in cross-validation**»; «applied to **3987** TESS candidates … identified **1595 new high-confidence planets**»; в слепой валидации «recovered 86 % (358/418)». То есть 1 595 — **планеты высокой уверенности из 3 987 кандидатов**, а не «1 595 кандидатов» | «**25.** Huang, S. & Jiang, C. (2025). Machine Learning for Exoplanet Discovery: Validating TESS Candidates and Identifying Planets in the Habitable Zone [1 595 планет высокой уверенности из 3 987 кандидатов; 83,9 % точности в перекрёстной проверке]. **arxiv**, 2512.00967». В `part3:67` — «83,9 % при перекрёстной проверке» (не «на отложенной валидации») и добавить базу «из 3 987 кандидатов» (требование Baseline Mandate). В `part3:67` само число 1 595 **верно** ✓ |
| **R10 · P1** | arXiv 2510.15939 (автор) | `part4:459` (#33) и `chapter.md:65`: «Gopalan, S., **Narayanan, A.**» | Второй автор — **Sundar** Narayanan → «Narayanan, S.» | «Gopalan, S., **Narayanan, S.** (2025)». Также: работа про **AlphaFold3**, а используется в главе для утверждений об AlphaFold2-эпохе — назвать модель явно |
| **R11 · P1** | bioRxiv 2024.11.19.624167 / Boltz | `part4:447` (#3): «**Corso, G., Wohlwend, J.**, et al. (2024). Boltz-1»; `part2:104`: «В **декабре 2024** года команда MIT (**Corso, Wohlwend** et al.)»; (#4): «**Wohlwend, J., Corso, G.**, et al. (2025). Boltz-2. **bioRxiv**» (без ID) | Boltz-1: первый автор **Wohlwend** (Crossref), выложено **2024-11-19/20**, не декабрь. Boltz-2: первый автор **Passaro**, DOI **10.1101/2025.06.14.659707**, 2025-06-18 | «**3.** Wohlwend, J., Corso, G., et al. (2024). Boltz-1: Democratizing Biomolecular Interaction Modeling. **bioRxiv**, 2024.11.19.624167 (**ноябрь 2024**)»; «**4.** Passaro, S., Corso, G., et al. (2025). Boltz-2: Towards Accurate and Efficient Binding Affinity Prediction. **bioRxiv**, 2025.06.14.659707». В `part2:104` — «в **ноябре 2024** года» |
| **R12 · P1** | 10.26434/chemrxiv-2024-5p9j4 (критика A-Lab) | `part4:447` (#7): «**Palgrave, R.** (UCL) & **Schoop, L. M.** (Princeton) (2024). Critique of A-Lab autonomous synthesis claims»; `part2:147`: «Роберт Палгрейв … и Лесли Шуп … опубликовали на ChemRxiv критику» | Заголовок: «**Challenges in high-throughput inorganic material prediction and autonomous synthesis**». Авторы (7): **Josh Leeman**, Yuhan Liu, Joseph Stiles, Scott Lee, Prajna Bhatt, **Leslie Schoop**, **Robert Palgrave**. Palgrave и Schoop — последние (старшие) авторы, не первые. Аффилиации UCL/Princeton верны ✓, дата 2024-01-07 ✓ | «**7.** Leeman, J., Liu, Y., …, Schoop, L. M. (Princeton), Palgrave, R. (UCL) (2024). Challenges in high-throughput inorganic material prediction and autonomous synthesis. **ChemRxiv**, DOI 10.26434/chemrxiv-2024-5p9j4». В `part2:147` — «группа Леймана с Шуп и Палгрейвом (старшие авторы)» |
| **R13 · P2** | 10.1038/s41586-025-09833-y (AlphaProof) | `part4:447` (#15): «**DeepMind AlphaProof Team** (2025). AlphaProof IMO 2024. **Nature**, doi:… (preprint at DeepMind blog, июль 2024)» — тома нет | Статья вышла: **Hubert, Thomas** et al. (39 авторов), «Olympiad-level formal mathematical reasoning with reinforcement learning», **Nature 651, 607-613**, **12 ноября 2025** | «**15.** Hubert, T., Mehta, R., Sartran, L., et al. (2025). Olympiad-level formal mathematical reasoning with reinforcement learning. **Nature**, 651, 607-613, doi:10.1038/s41586-025-09833-y (анонс — блог DeepMind, июль 2024)». DOI ✓ верен как есть |
| **R14 · P2** | 10.1038/s41612-024-00638-w (Charlton-Perez) | `part2:182`: «ML-модели систематически недопредсказывают пиковую интенсивность ветра на 5-15 м/с; … блокинг — на 20-40 геопотенциальных метров (**мета-анализ** Charlton-Perez et al., 2024)» | Работа — **case study одного шторма** («A quantitative evaluation **case study of Storm Ciarán**», внетропический шторм), не мета-анализ и не обзор тропических циклонов 2023-2024. Журнал/том/дата/DOI в #13 ✓ верны | снять слово «мета-анализ»; либо переформулировать как «разбор случая шторма Киаран (Charlton-Perez et al., 2024)», либо дать числам 5-15 м/с и 20-40 гпм **свой** источник. Числа этой работе не приписывать |

### Отдельно: хвосты в производных артефактах

| где | что | что сделать |
|---|---|---|
| `deck.yaml:341` | **ЖИВ хвост мая:** `assertion: "Allen MICrONS, апрель 2025: один кубический миллиметр зрительной коры мыши — 84 тысячи нейронов, 500 миллионов синапсов, 4 километра аксонов."` | исправить на «более 200 000 **клеток**» (см. R3/R4). Глава и `speech.md` уже исправлены, `deck.yaml` — нет |
| `chapter-changes-v2.md:35` | устаревшая атрибуция: «последующий arxiv:2510.15939 как separate 2025 follow-up (**Bryant et al.**)» — противоречит исправлению в `chapter.md:65` (Gopalan & Narayanan) | привести к Gopalan, S., Narayanan, S. |
| `deck.yaml:381` | `source_url: "nature.com/articles/s41594-022-00849-w + arxiv:2510.15939"` | оба идентификатора **верны** ✓ (Akdel NSMB 29 + Gopalan/Narayanan) — но число 22 % на `slides/s24` подлежит правке по R2 |
| вся папка `lec-15` | выдуманные майские ID `2412.01184`, `2509.03029`, `2503.07372` — **0 вхождений** в живых артефактах (только в `rendered/iteration-log.md:169-171` как запись об исправлении) ✓ | ничего |

---

## 4. Не удалось проверить

| идентификатор / запись | путь 1 | путь 2 | почему не вышло |
|---|---|---|---|
| #19 «Co-Scientist Team (DeepMind) (2026). Multi-Agent Hypothesis Generation. **Nature** (May 2026) [VFY-day-of]» | Crossref `query.bibliographic` по заголовку + «liver fibrosis» + «Gottweis» — ни одной записи Nature/DeepMind | arXiv API: нашёл **2502.18864**, «Accelerating scientific discovery with Co-Scientist», Juraj Gottweis, 2025-02-26 | **идентификатора в главе нет вовсе** (ни DOI, ни тома), запись помечена `[VFY-day-of]`. Утверждение «Nature, май 2026» прямым чтением **не подтверждено**; это не значит, что статьи нет — значит, у записи нечего резолвить. Рекомендация: до гейта либо подставить реальный DOI, либо сослаться на arXiv 2502.18864 (Gottweis et al.) |
| #28 «Brain Knowledge Platform Consortium (2025). 34M brain cells. **Cell**» | Crossref bibliographic search — релевантной записи нет | — | ни DOI, ни тома, ни страниц; название консорциума как автор не резолвится. Нужен идентификатор от автора главы |
| #22 Mockus (1989), Springer (книга) | — | — | книга без ISBN/DOI в записи |
| #30 North, D. O. (1943). RCA Lab Report | — | — | серая литература без номера отчёта |
| #31 Wiener (1949), MIT Press | — | — | книга без ISBN в записи |
| #65 Vaswani (2017), **NeurIPS**, 30 · #99 Brown (2020), **NeurIPS**, 33 | Crossref — труды NeurIPS в Crossref не индексируются как journal-article | — | в главе нет ни DOI, ни arXiv-ID (1706.03762 / 2005.14165 не приведены). Проверяемо только после добавления ID |
| #68 Krige (1951), **JSAfricanInstMining**, 52 | — | — | журнал вне Crossref/PMC; сокращение названия нестандартное |
| #34 MIT Tech Review (18.11.2022, Galactica) · #35 Frontiers «крыса» retraction · #41-#46 пресса | — | — | записи без URL и DOI |
| #47-#56, #62-#63, #69-#76, #79-#86, #88-#97, #100, #102-#107, #109-#120 | — | — | 68 записей из 120 — имя организации/инструмента + год, резолвить нечего. Не ошибка, но и не проверяемо |
| `kremlin.ru/acts/bank/44731` · `/50091` (#60, #61) | `curl http://kremlin.ru/...` → 0 байт; `https://` → 0 байт; `static.kremlin.ru` → 0 байт | `consultant.ru/document/cons_doc_LAW_335184` → «Указ Президента РФ от 10.10.2019 N 490 (ред. **от 15.02.2024**) "О развитии искусственного интеллекта в Российской Федерации"» | **URL недоступен из этой среды** (egress-блок, не «страницы нет»). Содержание, номера и обе даты указов подтверждены вторым путём ✓ |
| `airi.net` · `materialsproject.org` · `ir.recursion.com/news-releases` | `curl -sIL` → HTTP 403 | — | домены существуют, TLS и DNS в порядке, контент за бот-защитой. **Не** «источника не существует» |

---

## 5. Блок по 12 болевым точкам (поимённо)

| # | болевая точка | вердикт |
|---|---|---|
| 1 | **#18 Sakana v2, arxiv 2504.08066 — автор Lu или Yamada?** | **ИСПРАВИТЬ.** Прожарка права: первый автор — **Yutaro Yamada** (arXiv API, 8 авторов: Yamada, Lange, Cong Lu, Shengran Hu…). ID 2504.08066 ✓ верен, заголовок — «The AI Scientist-v2: Workshop-Level Automated Scientific Discovery via Agentic Tree Search». Исправить `chapter-part4.md:451` (#18) на «Yamada, Y., Lange, R. T., et al. (2025)». В `speech.md:162` уже «Yamada и соавторы» ✓. #17 (Sakana v1 = Chris Lu) верно как есть |
| 2 | **Coscientist: Boiko et al., Nature 624, декабрь 2023** | **ВЕРНО КАК ЕСТЬ** по тому/страницам/дате: Boiko, Nature **624, 570-578, 20.12.2023**, doi 10.1038/s41586-023-06792-0, PMID 38123806. Майский том 593 устранён полностью. **НО** — отдельное расхождение R1: «GPT-4 + Claude вместе» ложно, Coscientist «driven by GPT-4», Claude 1.3 был baseline (3 места: `chapter.md:309`, `part4:385`, `part4:451`) |
| 3 | **A-Lab: Szymanski et al., Nature 624, 2023, 41 из 58 за 17 дней** | **ВЕРНО КАК ЕСТЬ.** doi 10.1038/s41586-023-06734-w → «An autonomous laboratory for the accelerated synthesis of inorganic materials», Szymanski, Nathan J., **Nature 624, 86-91, 29.11.2023** ✓. Заявка 41/58/17 дней — каноническая формулировка статьи, в главе стоит с явной пометкой «[41/58/17 дней — каноническая]» и парной критикой (#7) ✓ |
| 4 | **BLS: Kovács 2002, A&A 391** | **ВЕРНО КАК ЕСТЬ.** doi 10.1051/0004-6361:20020802 → «A box-fitting algorithm in the search for periodic transits», Kovács, **A&A 391, 369-377, 29.07.2002** ✓. Майская ошибка «BLS 1976» устранена: `chapter-part3.md:63` — «разработанный в 2002 году Ковачем и др.» ✓ |
| 5 | **Charlton-Perez 2024, npj Clim Atmos Sci 7:93, 22.04.2024** | **ВЕРНО КАК ЕСТЬ** по идентификатору: doi 10.1038/s41612-024-00638-w → **npj Climate and Atmospheric Science 7, article-number 93, 22.04.2024**, Charlton-Perez, Andrew J. ✓ (GRL устранён). **НО** R14: в `part2:182` работа названа «мета-анализ» и ей приписаны числа по тропическим циклонам 5-15 м/с / блокингу 20-40 гпм — это case study шторма **Киаран** |
| 6 | **MICrONS: «более 200 000 нейронов», Nature 640; хвост «84 тысячи» в deck.yaml** | **ИСПРАВИТЬ, и хвост ЖИВ.** (а) `deck.yaml:341` — **«84 тысячи нейронов» на месте** (строка названа; глава и речь уже исправлены, дека нет). (б) Само «200 000» требует правки: абстракт говорит «more than 200,000 **cells**», нейронов с кальциевой визуализацией «around 75,000». (в) Nature **640** ✓ верен. (г) R3: заголовок #27 принадлежит другой статье (`…-08829-y`, Wang, Nature 640, 470-477), а DOI — статье «Functional connectomics…» (The MICrONS Consortium, Nature 640, 435-447) |
| 7 | **AlphaProof: doi 10.1038/s41586-025-09833-y** | **ВЕРНО КАК ЕСТЬ** (DOI резолвится), **дополнить**: «Olympiad-level formal mathematical reasoning with reinforcement learning», **Hubert, Thomas** et al. (39 авторов), **Nature 651, 607-613, 12.11.2025**. В главе тома и реального автора нет — добавить (R13) |
| 8 | **IDP: arxiv 2510.15939 и Akdel 2022 NSMB** | **ОБА ID ВЕРНЫ, числа и один автор — ИСПРАВИТЬ.** 2510.15939 = «Hallucinations in AlphaFold3 for Intrinsically Disordered Proteins…», Gopalan + **Sundar** Narayanan (не «Narayanan, A.»), 08.10.2025. Akdel = NSMB **29, 1056-1067** ✓. Критично (R2): «**22 % остатков**» нет ни в одной из двух работ — в 2510.15939 это **32 % / 18 % / 10 %** на 72 белках DisProt для **AlphaFold3**, а абстракт Akdel 2022 прямо говорит обратное по знаку. Правка каскадная на 6 мест |
| 9 | **LIGO ML: arxiv 2504.17587 (Ashton, Malz, Colombo 2025)** | **ВЕРНО КАК ЕСТЬ.** arXiv API: «Enhancing gravitational-wave detection: a machine learning pipeline combination approach with robust uncertainty quantification», Gregory Ashton; Ann-Kristin Malz; Nicolo Colombo, 24.04.2025 ✓. **Дополнение:** работа уже вышла в журнале — `journal_ref: Phys. Rev. Lett. **136, 011402 (2026)**`; стоит добавить к #29 |
| 10 | **TESS: arxiv 2512.00967 (Huang & Jiang)** | **ИСПРАВИТЬ инициалы и формулировку.** ID ✓, авторы — **Sarah Huang** и **Chen Jiang** → «Huang, S. & Jiang, C.» (в главе «Huang, Y. & Jiang, X.»). Числа: 83,9 % — **перекрёстная проверка** (в главе «отложенная валидация»); 1 595 — **планеты высокой уверенности из 3 987 кандидатов** (в #25 названы «кандидатами»). Сфабрикованной атрибуции мая (Cui) нет ✓ |
| 11 | **GPTZero Research: arxiv 2602.05930** | **ИСПРАВИТЬ атрибуцию.** ID ✓ резолвится: «Compound Deception in Elite Peer Review: A Failure Mode Taxonomy of 100 Fabricated Citations at NeurIPS 2025», автор — **Samar Ansari** (один), 05.02.2026. «GPTZero Research» в метаданных нет (R7). Методология в `part3:329` описана не та, что в работе (R8). Числа 53 статьи / 100+ цитат / 21 575-5 290-24,52 % — **сходятся** ✓ |
| 12 | **Boltz: какой ID стоит в главе сейчас** | **Выдуманного `2412.01184` в главе нет** ✓. Сейчас стоит **bioRxiv 2024.11.19.624167** — резолвится (10.1101/2024.11.19.624167, «Boltz-1 Democratizing Biomolecular Interaction Modeling») ✓. **Исправить (R11):** первый автор — **Wohlwend** (в главе «Corso, G., Wohlwend, J.»), дата — **ноябрь** 2024 (в `part2:104` — «декабрь»); у Boltz-2 ID отсутствует вовсе — добавить **10.1101/2025.06.14.659707**, первый автор **Passaro** (в главе «Wohlwend, J., Corso, G.») |

---

## 6. Что из приоритетной очереди пройдено

- **12 болевых точек** — пройдены все 12, каждая прямым чтением (§5).
- **Все arXiv-ID** — 10 из 10, arXiv API, выписаны заголовок + все авторы + дата.
- **Все DOI** — 6 из 6 плюс 2 bioRxiv и 1 дополнительный найденный DOI (`…-08829-y`), Crossref.
- **Цитаты с томом/страницами** — 27 из 29 подтверждены по DOI; 2 (NeurIPS 30 / NeurIPS 33) и Krige 1951 не проверяемы без добавления ID.
- **URL** — 9 из 9 проверены на доступность; 2 kremlin-ссылки недоступны из среды, содержание подтверждено вторым путём.
- **Непроверенным не осталось ничего из приоритетных групп.** 68 записей списка «Источники» идентификатора не имеют вовсе — это не пробел сверки, а пробел записей (§4, последняя строка).

**Ничего, кроме этого отчёта, не правилось. Коммитов нет.**
