---
status: numbers-lock, направление A (IMO · FrontierMath · Co-Scientist · Sakana · NeurIPS/ICLR · фейковые цитаты)
issue: 382
date: 2026-12-12
scope: строки 1-6 + 18 таблицы §3 plan-issledovaniy.md; карточки реестра №9, №11, №15, №18, №20
metod: прямое чтение (curl + разбор HTML/PDF); WebSearch — 4 вызова, только для поиска адресов
---

# Свежесть A — закреплённые числа на 12.12.2026

**Как читать.** Графа «прямое чтение» = `да` означает: страница/PDF скачан `curl`, текст
разобран локально, выписка ниже — из этого текста, а не из пересказа WebFetch/WebSearch.
`нет` означает: только поисковая выдача; такое число в главу **не вносить** без дополнительной
проверки.

---

## 1. Таблица закреплённых чисел

### 1.1. IMO: 2024 → 2025 → 2026 (карточка №9)

| Утверждение для главы | Число | База / контрфакт в той же единице | Источник | Прямое чтение | Дословная выписка | VFY |
|---|---|---|---|---|---|---|
| AlphaProof + AlphaGeometry 2 на IMO 2024 набрали 28 из 42 — серебро, на **один балл** ниже порога золота | 28 / 42 | порог золота IMO 2024 = **29** (официальные границы: золото ≥29, серебро ≥22, бронза ≥16; 58 золотых из 609 участников) | Hubert T. et al. «Olympiad-level formal mathematical reasoning with reinforcement learning», **Nature 651, 607–613 (2026)**, онлайн 12.11.2025, doi:10.1038/s41586-025-09833-y · границы — imo-official.org/results/individual/year/2024/ | да | «This yielded a total score of 28 out of 42 points …, placing our AI system's performance within the silver-medal range of the official competition, **one point below the gold-medal threshold**» | нет |
| AlphaProof решил P1, P2, P6; AlphaGeometry 2 — P4; P3 и P5 (комбинаторика) не решены | 4 из 6 | — | там же | да | «AlphaProof successfully discovered formal proofs for all algebra and number theory problems: **P1, P2 and P6** … **The two combinatorics problems (P3 and P5) remained unsolved by our systems**» | нет |
| Условия задач для AlphaProof формализовали в Lean **люди-эксперты**, вручную, после публикации заданий | 5 задач | человек-участник получает условие на естественном языке и ничего не формализует | там же | да | «The remaining five non-geometry problems (algebra, P1 and P6; number theory, P2; combinatorics, P3 and P5) **were manually formalized in Lean by experts** immediately after the competition's release» | нет |
| Каждое из трёх доказательств потребовало 2–3 суток вычислений | 2–3 суток на задачу | человек-олимпиадник: **4,5 часа на три задачи** (регламент IMO, два тура по 4,5 ч) | там же | да | «Each of these solutions **required 2–3 days of TTRL**» | нет |
| Обучение AlphaProof стоило ≈80 000 TPU-суток | 80 000 TPU-сут | эквивалент, названный самой статьёй: 4 000 TPU × 20 суток; поиск без TTRL — 12 TPU-часов на задачу | там же | да | «its main RL phase, which spanned approximately **80,000 tensor processing unit (TPU) days** of training (equivalent to, for instance, 4,000 TPUs utilized for 20 days)» | нет |
| IMO 2025: Gemini Deep Think — 35 из 42, уровень золота, решены 5 задач из 6 | 35 / 42 | порог золота IMO 2025 = **35** (ровно на пороге); 72 золотых из 630 участников = 11,4% | DeepMind, «Advanced version of Gemini with Deep Think officially achieves gold-medal standard at the IMO», 21.07.2025 · границы — imo-official.org/editions/2025/ | да | «An advanced version of Gemini Deep Think **solved five out of the six IMO problems perfectly, earning 35 total points**» | нет |
| Решения Gemini проверяли **координаторы IMO по тем же критериям, что и работы школьников** — не Lean | — | 2024: судья — верификатор mathlib (машина); 2025: судья — люди за жюри | там же | да | «we were amongst an **inaugural cohort to have our model results officially graded and certified by IMO coordinators using the same criteria as for student solutions**» · подтверждение от президента IMO Г. Долинара: «earning 35 out of a possible 42 points — a gold medal score» | нет |
| В 2025 модель работала **целиком на естественном языке и внутри регламентных 4,5 часа** | 4,5 ч | 2024: Lean + ручная формализация + 2–3 суток | там же | да | «This year, our advanced Gemini model operated **end-to-end in natural language**, producing rigorous mathematical proofs directly from the official problem descriptions – **all within the 4.5-hour competition time limit**» | нет |
| IMO 2026 (67-й, Шанхай, 10–21.07.2026): 666 участников из 117 стран; порог золота 29; **7 абсолютных результатов** у людей | 666 / 117 / 29 / 7 | ожидалось 685 участников из 119 стран (анонс IMO от 25.06.2026); порог золота 2025 был 35 — в 2026 на 6 баллов ниже | imo-official.org/editions/2026/ и /news/record-participation-imo-2026/ | да | «117 Countries · 666 Contestants … 55 Gold ≥29 pts · 105 Silver ≥23 pts · 189 Bronze ≥16 pts · 141 Hon. Mentions · 7 Perfect Scores» | нет |
| IMO 2026: открытая модель **Nemotron 3 Ultra** (NVIDIA) официально участвовала и набрала 30 из 42 — выше порога золота; все доказательства проверяли **официальные судьи IMO** | 30 / 42 | порог золота 29; полный балл за P1, P2, P4, P5 и **по 1 баллу** за P3 и P6 | Moshkov I. et al. «An Open Recipe for IMO Gold: Training Nemotron for Olympiad Mathematics», arXiv:2609.10712, 09.09.2026 | да | «The system participated officially in IMO 2026 and scored **30 out of 42 points, above the gold-medal cutoff of 29; all submitted proofs were graded by official IMO graders**. The submissions received full credit on Problems 1, 2, 4, and 5, and **one point each on Problems 3 and 6**» | нет |
| Цена результата Nemotron: 707 млн сгенерированных токенов и 1 464 GPU-часа на шесть доказательств | 707 млн ток. / 1 464 GPU-ч | человек: один мозг × 4,5 ч × 2 тура; полный прогон с «догоняющими» раундами — 2,31 млрд токенов и 4 800 GPU-часов | там же | да | «All six submitted proofs were found within approximately **707M generated tokens and 1,464 GPU-hours**. Completing the rounds already in flight brought the full competition run to approximately 2.31B tokens and 4,800 GPU-hours» | нет |
| Система Nemotron работает **без формального доказателя, инструментов и доступа в сеть** | — | AlphaProof 2024 — Lean + mathlib | там же | да | «The system operates entirely in natural language, with **no formal prover, external tools, or internet access**» | нет |
| IMO 2026: dots-note-3.0 (Xiaohongshu) — 42 из 42 при официальной проверке оргкомитета | 42 / 42 | у людей абсолютный результат получили **7 из 666** (1,1%) | studio-dots-ai.github.io/dots_imo_2026/en.html (страница команды) | да | «Following **official marking organized by the committee**, dots-note-3.0 received the full 7 points on all six problems, earning a perfect-score gold medal (42/42 points). **Only seven human contestants** achieved a perfect score at this year's competition» · «took part … with an **internal version** of dots-note-3.0» | да |

**Оговорки к последней строке (обязательны в главе).** (1) Источник — страница самой команды, не
IMO; отчёта о проверке на сайте IMO я не нашёл (см. §5). (2) Участвовала **внутренняя версия**,
не выпущенный продукт. (3) Аналогичная заявка Huawei («Celia», 42/42) **прямым чтением не
подтверждена** — см. §4.

### 1.2. FrontierMath (карточка №11)

| Утверждение | Число | База / контрфакт | Источник | Прямое чтение | Выписка | VFY |
|---|---|---|---|---|---|---|
| «GPT-5.5 Pro 52,4%» — **подтверждается**, но только для **старой версии** бенчмарка и только для **пре-релизной** сборки модели | 52,4% | знаменатель: 290 закрытых задач FrontierMath Tiers 1-3 v1 (из 300; 10 опубликованы) ⇒ ≈152 задачи | epoch.ai, `/data/benchmarks.csv` (прогоны, обновление 11.12.2026): task `FrontierMath-2025-02-28-Private`, модель **GPT-5.5 Pro pre-release (high)**, best_score 0.524, запуск 23.04.2026 | да | строка CSV: `FrontierMath-2025-02-28-Private, GPT-5.5 Pro pre-release (high), 0.524, verification_code:0.52±0.03, 2026-04-23` | да |
| Версия v1 бенчмарка **закрыта**: 12.06.2026 Epoch выпустила v2, «исправив ошибки в 42% задач» | 42% задач | майская тревога главы говорила про «⅓ задач с возможными ошибками» — теперь это измерено самим держателем бенчмарка и исправлено | epoch.ai/benchmarks/frontiermath-tier-4-v2 и /frontiermath-tiers-1-3-v1 | да | «On **2026-06-12, we released a major update, addressing errors in 42% of problems**. Following this update, the full FrontierMath dataset consists of **338 problems** … base set of **295** (Tiers 1-3) and an expansion set of **43** (Tier 4)» · на странице v1: «**This page is no longer updated**» | нет |
| Лидер FrontierMath Tiers 1-3 (v2) на день чтения — Claude Fable 5.2 (max), 95,1% | 95,1% | было 52,4% на v1 в апреле 2026; знаменатель 285 закрытых задач; второй — GPT-6.1 Sol (max) 93,7% | epoch.ai `/data/benchmarks.csv`, прогон 06.11.2026 | да | `FrontierMath-Tiers-1-3-v2-Private, Claude Fable 5.2 (max), 0.9509, verification_code:0.95±0.01, 2026-11-06` | **да** |
| FrontierMath Tier 4 (v2) — **насыщен**: три модели по 100% | 100% | 41 закрытая задача из 43; на v1 Tier 4 лидер был 47,9% (май 2026) | там же | да | `FrontierMath-Tier-4-v2-Private: Claude Fable 5.2 (max) 1.0 (06.11.2026); GPT-6.2 Astra (max) 1.0 (27.10.2026); GPT-6.1 Sol (max) 1.0 (29.09.2026)` | **да** |
| **Доля нерешённого**: там, где судья — Lean, а задачи действительно открыты, лучший результат 11,8% | 11,8% | 8 задач из 68; бюджет на задачу — **$300 и 72 часа**; 17 из 68 задач решены к 29.10.2026 кем угодно (включая людей) | epoch.ai/benchmarks/frontiermath-erdos + `/data/benchmarks.csv` (`FrontierMath-Erdos`) | да | «All **68 problems** in FrontierMath Erdős **were open** when we created the benchmark in August 2026. Since then, **17 of them have been solved**» · «Each model gets one attempt per problem, with a budget of **$300 and 72 hours** of working time» · CSV: `FrontierMath-Erdos, GPT-6.2 Sol (max), 0.1176, proof_scorer:0.12±0.04, 2026-11-27` | **да** |
| Загрязнение: Epoch заявляет, что ни одна оценённая модель не могла видеть решения | — | «самая поздняя опубликованная граница знаний — июнь 2026, раньше любого решения этих задач» | epoch.ai/benchmarks/frontiermath-erdos | да | «As of October 29, 2026, the **latest published knowledge cutoff of any model we have evaluated is June 2026, earlier than any solution to these problems**» | да |
| Конфликт интересов бенчмарка назван самим Epoch | — | — | epoch.ai/benchmarks/frontiermath-tier-4-v2 | да | «FrontierMath was **developed with funding from OpenAI, who has exclusive access to a subset** of the benchmark» | нет |
| Разрыв между «соревновательной» и выпущенной моделью, и между опубликованными и новыми задачами | 89,0% → 76,2% → 61,1% | Gemini Deep Think (IMO Gold) на IMO-ProofBench: Basic (30 задач) 89,0% · «робустифицированные» IMO 2024 (6) 76,2% · **18 новых задач, написанных медалистами IMO, — 61,1%**; выпущенная Gemini 2.5 Deep Think на Advanced — 37,6% против 65,7% | DeepMind, «Towards Robust Mathematical Reasoning» (IMO-Bench), arXiv:2511.01846, табл. 6 | да | строка табл. 6: `Gemini Deep Think (IMO Gold) 2025-08-02 | 89.0% | 65.7% | 61.1% | 76.2% | 69.0%` при шапке `Basic 30 | Advanced 30 | Novel 18 | IMO 2024† 6 | USAMO 2025 6` | нет |

### 1.3. Co-Scientist, Google DeepMind (карточка №18)

| Утверждение | Число | База / контрфакт | Источник | Прямое чтение | Выписка | VFY |
|---|---|---|---|---|---|---|
| Статья **опубликована в Nature**, не отозвана: Nature 655, 487–496 (2026) | — | получена 20.03.2025, принята 11.05.2026, опубликована 19.05.2026; препринт arXiv:2502.18864 v2 от 29.06.2026 переименован в «Accelerating scientific discovery with Co-Scientist» | doi:10.1038/s41586-026-10644-y | да | «Gottweis, J., Weng, WH., Daryin, A. et al. **Accelerating scientific discovery with Co-Scientist. Nature 655, 487–496 (2026)**. Received: 20 March 2025 · Accepted: 11 May 2026 · Published: 19 May 2026» — признаков отзыва/корригендума на странице нет | да |
| Проверки в лаборатории проводили **соавторы**, а не независимые группы | — | Стэнфорд (Jacob Blum, Yuan Guan, **Gary Peltz**) и Imperial College (Tiago Costa, **José Penadés**) стоят в списке аффилиаций статьи | там же | да | «Stanford University School of Medicine, Palo Alto, CA, USA — Jacob Blum, Yuan Guan & Gary Peltz» · «Fleming Initiative and Imperial College London — Tiago R. D. Costa & José R. Penadés» · «all experimental validations were conducted **in collaboration with expert scientists, who provided guidance to Co-Scientist and prioritized wet-laboratory experiments**» | нет |
| **Исходный код не открыт** — сказано в самой статье | — | ср. Sakana: код открыт (GitHub) | там же, раздел Code availability | да | «**The full source code for the Co-Scientist system is not publicly available.** Owing to the deep integration … with proprietary internal infrastructure, the immense computational resources required for massive test-time scaling and the safety implications of unmonitored autonomous agentic use…» | нет |
| Из новых кандидатов сработал один: KIRA6; лефлуномид и нанвуранлат — нет | 1 из 3 | «little to no effect» на линии MOLM-13 у Leflunomide и Nanvuranlat; KIRA6 селективен к одной линии (KG-1a) | там же | да | «the completely novel Co-Scientist-predicted candidate **KIRA6** (an IRE1α inhibitor) … **KIRA6 exhibits highly selective cytotoxicity against the KG-1a** AML cell line» · «**Leflunomide (b) and Nanvuranlat (d) showed little to no effect** on the MOLM-13 cell line» | нет |
| **Независимая переделка** существует и даёт отрицательный результат: 0 из 48 гипотез не совпали с опубликованными кандидатами | 0 из 48 | 20 прогонов, 48 гипотез по ОМЛ; совпадений с тройкой статьи (Nanvuranlat, KIRA6, Leflunomide) — ноль | Kuan-lin Huang (Icahn School of Medicine at Mount Sinai), «I Re-implemented Google's AI Co-Scientist (Nature 2026) & Made it Open Source», 28.05.2026, jrnlclub.com; код — github.com/Kaimen-Inc/Co-Scientist | да | «What the benchmarks actually showed (**20 benches, 48 AML hypotheses total**) … Whether it **helps** the underlying model is **not reproducible at n=1** … and **none of the 48 hypotheses ever hit the paper's original picks** (Nanvuranlat, KIRA6, Leflunomide)» · «**The paper's source code isn't public (?!)**» | нет |
| Рядом с публикацией Nature вышла **редакционная статья** с прямо названным ограничением | — | — | Nature Editorial, «Why AI cannot do good science without humans», 19.05.2026 (блок Associated content на странице статьи) | да | заголовок выписан дословно со страницы статьи | нет |

**Что это делает с графой реестра.** «Не проверена никем `[VFY]`» больше не верно и не должно
остаться. Верная формулировка: *прошла рецензию Nature; лабораторную проверку делали соавторы, не
третья сторона; код закрыт по решению авторов; единственная независимая переделка (Mount Sinai)
воспроизвела работу конвейера и не воспроизвела ни одного из трёх опубликованных кандидатов.*
Статус переделки — самиздат (эссе + репозиторий), не рецензированная работа; так и подавать.

### 1.4. Sakana AI Scientist (карточка №15)

| Утверждение | Число | База / контрфакт | Источник | Прямое чтение | Выписка | VFY |
|---|---|---|---|---|---|---|
| Статья про v2 — **arXiv:2504.08066, Yamada et al.** (майский ID 2503.07372 и автор «Lu» — ошибка) | — | первый автор — **Yutaro Yamada**; Cong Lu — третий; «Lu et al.» относится к **v1** (arXiv:2408.06292, 2024) | arxiv.org/abs/2504.08066 | да | «**The AI Scientist-v2: Workshop-Level Automated Scientific Discovery via Agentic Tree Search**», авторы: **Yamada, Yutaro**; Lange, Robert Tjarko; Lu, Cong; Hu, Shengran; Lu, Chris; Foerster, Jakob; Clune, Jeff; Ha, David. Submitted 10 Apr 2025. В самом тексте: «its predecessor (**v1, Lu et al., 2024 arXiv:2408.06292**)» | нет |
| Работа **опубликована в Nature**: Nature 651, 914–919 (2026), онлайн 25.03.2026; **здесь первый автор действительно Lu** | — | — | doi:10.1038/s41586-026-10265-5 | да | «**Towards end-to-end automation of AI research**», Nature volume 651, pages 914–919 (2026); авторы: **Lu, Chris**; Lu, Cong; Lange, Robert Tjarko; Yamada, Yutaro; Hu, Shengran; Foerster, Jakob; Ha, David; Clune, Jeff | нет |
| **Доля принятия того воркшопа — 70%**, и это написано в самой статье Nature | 70% | майская глава давала «workshop принимает 40-55%»; основная программа NeurIPS 2025 — 24,52% | там же | да | «**The workshop had an acceptance rate of 70%.**» | нет |
| Каскад: 3 ИИ-статьи среди 43 работ воркшопа; одна получила 6,33 (6, 7, 6); две не прошли; принятая была **отрицательным результатом** и **отозвана** до публикации | 1 из 3 | 43 работы воркшопа; доля принятия 70% | там же | да | «These three submissions were included among the **43 papers** reviewed for the workshop … One of the three AI-generated manuscripts received an **average score of 6.33** (individual scores were **6, 7 and 6**) … The organizers said that the paper **would have been accepted** in all likelihood **were it not withdrawn** … the accepted manuscript **reported a negative result**, aligning with the focus of the workshop on interesting negative results. **The other two papers did not meet the bar**» | нет |
| **v3 как продукта нет.** Следующая система называется **The Agentic Scientist** (15.10.2026); репозиторий при этом назван `AI-Scientist-v3` | — | — | sakana.ai/agentic-scientist/ + arXiv:2610.18933 (Lange, Grillotti, Yamada, Charakorn, Ha; 13.10.2026) | да | заголовок arXiv: «**The Agentic Scientist: Orchestrating Coding Agents for Automated Scientific (Co-)Discovery**»; на странице: «we developed **The Agentic Scientist, our next-generation AI Scientist**» · «Code: https://github.com/SakanaAI/**AI-Scientist-v3**» | да |
| Заявка Agentic Scientist: **70 исследовательских прогонов**, 9 моделей × 4 обвязки = 14 сочетаний; внешнюю человеческую рецензию прошёл **ровно один** результат | 1 из 70 | 70 прогонов / 1 статья с внешним рецензированием (ALIFE 2026, устный доклад) | sakana.ai/agentic-scientist/ | да | «**14 model/harness combinations and 70 research campaigns**» · сноска: «AI reviewer scores provide a proxy for paper quality, rather than independent evidence of scientific correctness; **only the Error Diffusion paper underwent external peer review**» | да |
| В удачном случае человек задал вопрос, ограничения, проверил ссылки и **переписал завышенные утверждения** | — | — | там же | да | «**We set the scientific question and the constraints** that any valid implementation had to satisfy … Before submitting it to the ALIFE 2026 conference, **we independently checked the implementations, results, and references, and revised claims that exceeded the evidence**» | нет |

### 1.5. Публикационный конвейер: NeurIPS 2025 → ICLR 2026 → NeurIPS 2026 (карточка №20)

| Утверждение | Число | База / контрфакт | Источник | Прямое чтение | Выписка | VFY |
|---|---|---|---|---|---|---|
| NeurIPS 2025: 21 575 поданных, 5 290 принятых, 24,52% — **подтверждено дословно** | 21 575 / 5 290 / 24,52% | 9 467 поданных в 2020 (рост в 2,28 раза); 20 518 рецензентов, 1 663 AC, 199 SAC | blog.neurips.cc/2025/09/30/reflections-on-the-2025-review-process-from-the-program-committee-chairs/ | да | «The main track this year received **21,575 valid paper submissions, of which 5,290 were accepted**. That is, the main track had an **acceptance rate of 24.52%**» · «growing from **9,467 submissions in 2020** to 21,575 in 2025 … **20,518 reviewers, 1,663 ACs and 199 SACs**» | нет |
| Фейковые цитаты в принятых работах NeurIPS 2025: **100 подтверждённых в 53 статьях**; просканировано **4 841 из 5 290** | 100 / 53 / 4 841 | 53 из 4 841 просканированных = 1,1%; каждую статью читали 3–5 рецензентов | GPTZero, «GPTZero finds 100 new hallucinations in NeurIPS 2025 accepted papers», gptzero.me/news/neurips/, 21.01.2026 | да | «After scanning **4841 papers accepted** by … NeurIPS, we discovered 100s of hallucinated citations missed by the 3+ reviewers» · «Table of 100 Hallucinated Citations in Published Across **53 NeurIPS Papers**» | нет |
| ↳ ***СЧЁТЧИК СТРАНИЦЫ КОНФЕРЕНЦИИ СЧИТАЕТ ДРУГОЕ — замок стоит, 12.12.2026.** Круг деки принёс снимок, где значится **5 858**. Наши 5 290 — это **основной трек**, официально и дословно: «21,575 valid paper submissions… 5,290 were accepted… 24.52%» (блог программных председателей NeurIPS, 30.09.2025). У конференции принятые работы идут НЕСКОЛЬКИМИ треками: основной — **5 290**; «Наборы данных и бенчмарки» — **163** принятых из 1 995 поданных; есть ещё трек позиционных работ и журнальный трек. 5 290 + 163 = 5 453, то есть остаток до 5 858 — **405 работ**, и он должен приходиться на позиционный и журнальный треки. **Эти 405 прямым чтением НЕ подтверждены** — след. действие: прочесть блог председателей трека позиционных работ либо пересчитать перечень трудов. Проверенная гипотеза о «5 858 = 5 290 + 163 + 568» ОПРОВЕРГНУТА счётом: 568 у трека наборов данных нет, у него 163. **Для деки:** знаменатель «5 290» произносится как «принятых по основному треку», и тогда снимок с 5 858 ему не противоречит, а считает все треки вместе; ставить на один кадр оба числа запрещено.* | 5 858 — не основной трек | 5 290 основной · 163 наборы данных · 405 остаток (не прочитан) | блог председателей NeurIPS 30.09.2025; блог председателей трека наборов данных | да, 12.12.2026 | «5,290 were accepted», «24.52%» | **да** |
| **Расхождение внутри источника:** во введении того же отчёта — «over 51 NeurIPS papers», в заголовке таблицы — «53» | 51 **или** 53 | — | там же | да | «we uncover 100 confirmed hallucinations in the table below, spanning **over 51 NeurIPS papers**» против «… Across **53** NeurIPS Papers» | нет |
| arXiv:2602.05930 существует, но это **не GPTZero**: автор — **Samar Ansari, University of Chester (Великобритания)**, один | — | GPTZero — источник данных, а не автор статьи | arxiv.org/abs/2602.05930 + PDF стр. 1 | да | «**Compound Deception in Elite Peer Review: A Failure Mode Taxonomy of 100 Fabricated Citations at NeurIPS 2025**» · «**Samar Ansari**, School of Computing and Engineering Sciences, **University of Chester**, Chester, CH1 4BJ, United Kingdom, m.ansari@chester.ac.uk. **February 6, 2026**» · в методах: «We obtained citation-level data from **GPTZero's** systematic analysis» · в благодарностях: «The author thanks the **GPTZero team** for making their NeurIPS 2025 hallucination analysis publicly available» | нет |
| Разбор Ансари: 100% галлюцинаций — составные; Total Fabrication 66%, Partial Attribute Corruption 27%, Identifier Hijacking 4%, Placeholder 2%, Semantic 1%; 92% заражённых статей несут 1–2 фальшивки, 8% — от 4 до 13 | — | знаменатель — те же 100 цитат / 53 статьи | arXiv:2602.05930 | да | «**every hallucination (100%) exhibited compound failure modes**» · «**92% of contaminated papers contain 1–2** hallucinations (minimal AI use) while **8% contain 4–13**» | нет |
| «50+ предварительных» = **ICLR 2026**: 50 поданных работ с минимум одной фальшивой ссылкой из **300 просканированных** при ~20 000 поданных | 50 / 300 | 50 из 300 = **16,7% поданных** против 53 из 4 841 = **1,1% принятых**; у некоторых средняя оценка 8/10 | GPTZero, «GPTZero finds over 50 new hallucinations in ICLR 2026 submissions», gptzero.me/news/iclr-2026/, 06.12.2025 | да | «we used our Hallucination Check tool to scan **300 papers under review** by … ICLR. We discovered that **50 submissions included at least one obvious hallucitation** … **each of these submissions has already been reviewed by 3-5 peer experts** … Some had **average ratings of 8/10** … Given that we've only scanned **300 out of 20,000 submissions**, we estimate that we will find 100s» | нет |
| Собственная оговорка инструмента о точности — **заявка поставщика, независимо не проверена** | 99 из 100 | «доля ложноположительных выше» — числом не названа | gptzero.me/news/neurips/ | да | «Hallucination Check has an extremely low false negative rate, so we **catch 99 out of 100** flawed citations. Because our tool will flag any citation that can't be verified online, the **false positive rate is higher**» | нет |
| **NeurIPS 2026: машинный скрининг ссылок внедрён**, чекер предоставил Google; статья с двумя и более галлюцинированными ссылками отклонялась | — | 463 апелляции на эти отклонения, удовлетворено **около 25** | blog.neurips.cc/2026/12/04/reflections-on-the-neurips-2026-main-track-review-process/ | да | «Papers were **programmatically checked for fake references via a citation checker provided by Google** … **Papers with two or more hallucinated citations were rejected.** The PC team processed **463 appeals** to these rejection decisions and **granted about 25** of them» | нет |
| NeurIPS 2026: 30 709 поданных, 7 899 принятых (25,7%) | 30 709 / 7 899 / 25,7% | 21 575 в 2025 (+42%); 7 495 постеров + 292 spotlight + 112 устных; 30 851 рецензент, 3 257 AC, 239 SAC; по **3** рецензента на статью вместо 4 | там же | да | «the NeurIPS Main Track received **30,709 valid paper submissions, up from 21,575 in 2025**. Through the efforts of **30,851 reviewers, 3,257 area chairs (ACs), and 239 senior area chairs (SACs)**, the final program consisted of **7,899 (25.7%)** papers in total (7,495 as posters, 292 as spotlight and 112 as oral)» · «we matched each paper to **3 reviewers**. **Over 95% of papers had at least three reviews**» | нет |
| **Известные промахи нового верификатора — числами** | 35 / 138 / 17 | «отклонить по ссылкам, но принято» — 35 статей; «отклонено по ссылкам при сильных рецензиях (ср. ≥4,0) + апелляция» — 138; «отклонено из-за нашей же метки» — 17 | там же, таблица проверок | да | «Recommended reject on references, accepted anyway … **35**» · «Rejected on references despite strong reviews … **138**» · «Rejected due to watermark — rejection potentially because the ACs/SACs thought the authors had added watermarks when it was the ones we added … **17**» | нет |
| NeurIPS 2026 ловил **рецензентов**, загружавших статьи в LLM: в PDF вшивали инъекцию промпта | 35 AC / 197 рец. | нарушители: ~1% AC и ~0,6% рецензентов ⇒ **550 отклонённых работ**, из них **185 были бы приняты** | там же | да | «we embedded a prompt injection in each submission pdf … The review found **35 ACs (~1%) and 197 reviewers (~0.6%) in violation, corresponding to 550 desk rejected submissions** …, **185 of which would otherwise have been accepted**» | нет |
| Честное признание программных председателей о согласованности нового слоя | — | — | там же | да | «it was **really hard to get consistency** across such a large number of ACs and even SACs **around hallucinated citations, unsanctioned LLM use**, etc. With >30k submissions and 8 PC team members, we knew we would not have bandwidth to micromanage every individual submission» | нет |
| Эксперимент с ИИ-ассистированным рецензированием на NeurIPS 2026 | 5 836 / 4 700 / 11 115 | 5 836 работ = **19,6% допущенных к эксперименту**; три условия: без помощи / свободная помощь LLM / структурированная | там же | да | «in total, **5,836 submissions (19.6% of eligible papers) and 4,700 reviewers took part, producing 11,115 reviews**» | нет |

### 1.6. Строка 18 §3 — «медалисты решают комбинаторику»

| Утверждение | Число | База | Источник | Прямое чтение | Выписка | VFY |
|---|---|---|---|---|---|---|
| **Вносить в таком виде нельзя** — официальная статистика IMO 2024 его не подтверждает | — | см. ниже | imo-official.org/results/individual/year/2024/ (609 участников, поля P1–P6 разобраны локально) | да | таблица «Contestant · Ctry · Rnk · Awd · Pts · P1…P6», подсчёт по 609 строкам | нет |
| Что показывает статистика IMO 2024 на самом деле: **P3 (комбинаторика) — вторая по трудности задача турнира для людей**; полный балл за неё получили 8 участников из 609 (1,3%), ноль баллов — 501 (82,3%); среди 326 медалистов полный балл у 2,5%, среди 58 золотых — у 10,3% | 8 / 609 | средний балл по P3 = 0,44 из 7 — ниже всех, кроме P6 (0,40) | там же | да | расчёт по официальным полям: P3 — n=609, mean 0,44, full7=8, zero=501; P5 — mean 2,25, full7=154 (25,3%), у золотых 89,7% | нет |
| **Правильная формулировка для главы:** модели не решили ровно те задачи, которые были труднее всего и людям; а единственную решённую «самую трудную» (P6) люди взяли ещё реже | P6: 5 / 609 | P6 — mean 0,40 из 7, полный балл у 5 участников (0,8%), у золотых 8,6%; её AlphaProof **решил** | там же + Nature 651, 607–613 | да | Nature: «solved three out of the five non-geometry problems, **including the competition's most difficult problem**»; статистика IMO: по P6 full7 = 5 из 609 | нет |
| То же в 2025: единственная задача, которую Gemini не взял, — P6, и у людей она самая трудная | 6 / 630 | P6 2025: mean 0,18 из 7, полный балл у 6 из 630 (1,0%), ноль у 569 (90,3%); у 72 золотых полный балл у 8,3% | imo-official.org/results/individual/year/2025/ | да | расчёт по 630 официальным строкам | нет |
| То же в 2026 у Nemotron: по 1 баллу за P3 и P6 — и это снова две задачи, на которых ломаются и люди | 1 + 1 из 14 | — | arXiv:2609.10712 | да | «**one point each on Problems 3 and 6**» | нет |

---

## 2. Что изменилось с мая 2026

1. **`[VFY]` в карточке №9 сработал: вывод раздела «Формальная верификация» надо переписать.**
   В мае глава говорила «серебро спецсистемы 2024» как про финал истории и ставила машинного
   судью (Lean) на ось. За семь месяцев ось **повернулась в обратную сторону**:
   2024 — Lean + ручная формализация людьми + 2–3 суток на задачу + 28/42 (серебро);
   2025 — Gemini Deep Think, **чистый естественный язык**, внутри 4,5 часа, 35/42 (золото),
   проверено **координаторами IMO по школьным критериям**;
   2026 — **открытая** модель Nemotron 3 Ultra, тоже естественный язык, **без формального
   доказателя вообще**, 30/42 (золото), проверено **официальными судьями IMO**; плюс заявка
   42/42 (dots-note-3.0) при официальной проверке.
   То есть на олимпиаде машинного судью **заменили люди** — ровно то, от чего глава ждала
   обратного. Вывод раздела не исчезает, но держаться он теперь должен на другой паре:
   **там, где судья машина и задачи действительно открыты (FrontierMath Erdős, Lean), лучший
   результат — 8 задач из 68 (11,8%) при $300 и 72 часах на задачу.** Это и есть честная
   «впадина цены проверки»: дёшево проверять — да; дёшево решать — нет.
2. **«Точных затрат DeepMind не публикует» — больше не верно.** Nature-статья 2026 года
   публикует и обучение (≈80 000 TPU-суток), и вывод (2–3 суток TTRL на задачу, 12 TPU-часов
   на базовый поиск). Снять оговорку, поставить числа.
3. **Выходные данные Nature у AlphaProof уточнились:** не «Nature 2025», а **Nature 651,
   607–613 (2026)**, онлайн 12.11.2025. Первый автор — **Thomas Hubert** (39 авторов).
4. **FrontierMath: «52,4%» устарело дважды.** (а) Это результат **пре-релизной** сборки
   GPT-5.5 Pro, и так её называет сам Epoch — в главе должно стоять «GPT-5.5 Pro pre-release
   (high)»; (б) бенчмарк v1 **закрыт** 12.06.2026, лидер на день чтения — **95,1%** (Claude
   Fable 5.2 (max)) на Tiers 1-3 v2, а Tier 4 v2 **насыщен** (три модели по 100%). Линия
   «<2% → 52,4%» в карточке №11 превращается в «<2% → 95,1% за два года, с заменой самого
   бенчмарка посередине».
5. **Майская тревога «⅓ задач с возможными ошибками» заменяется измеренным числом:**
   Epoch сама исправила ошибки в **42%** задач и урезала набор с 350 до 338 задач.
6. **Co-Scientist: «не проверена никем» снять.** Опубликована в Nature 655, 487–496 (2026),
   не отозвана. Но «независимые проверки», которые упоминал план (Стэнфорд, фиброз печени),
   независимыми **не являются** — соответствующие лаборатории стоят в соавторах. Независимая
   переделка одна (Mount Sinai, 28.05.2026) и её результат отрицательный: **0 из 48** гипотез
   не совпали с тремя опубликованными кандидатами. Плюс в самой статье написано, что **код
   закрыт**.
7. **Sakana: «v3» в тексте не писать.** Продукт называется **The Agentic Scientist**
   (15.10.2026, arXiv:2610.18933), хотя репозиторий назван `AI-Scientist-v3`. Числа новой
   заявки: 70 прогонов, 14 сочетаний модель/обвязка, внешнюю человеческую рецензию прошёл
   **один** результат (ALIFE 2026) — и то после того, как человек проверил реализации,
   результаты и ссылки и переписал завышенные утверждения.
8. **Sakana: «workshop принимает 40-55%» — ошибка, заменить на 70%.** Так написано в самой
   Nature-статье. Это **ухудшает** заявку, а не улучшает: 1 из 3 при пороге 70% — слабее,
   чем казалось в мае. Весь абзац «три знаменателя честно: 3% / 33% / 1%» пересчитать от 70%.
9. **Sakana: ID и автор v2 исправлены (2504.08066, Yamada et al.), но появилась новая ловушка.**
   У **Nature**-версии первый автор — **Chris Lu** («Towards end-to-end automation of AI
   research», Nature 651, 914–919). То есть «Lu et al.» верно для v1 и для Nature, и неверно
   для arXiv-v2. В «Источниках» это три разные записи, не одна.
10. **NeurIPS 2026 перестал быть «объявленными планами».** Машинный скрининг ссылок
    **внедрён**, чекер дал **Google**, порог «две и более галлюцинации — отклонение»,
    463 апелляции, ~25 удовлетворено. Формулировку «1-2 инженер-месяца на прототип» из
    модели-ответа карточки №20 надо снять или прямо назвать конструкцией: реально этот слой
    пришёл не как прототип комитета, а как сервис внешней компании.
11. **Разбор №20 должен говорить о текущем цикле.** Числа 2026: 30 709 поданных (+42%),
    7 899 принятых (25,7%), 3 рецензента на статью вместо 4. И главное для оси — **цена
    нового слоя названа самим комитетом**: 35 статей «отклонить по ссылкам, но приняли»,
    138 «отклонили по ссылкам при сильных рецензиях», 17 отклонили из-за **своей же** метки.
12. **Отдельный, более сильный сюжет того же цикла, которого в мае не было:** NeurIPS 2026
    вшил инъекцию промпта в каждый PDF и поймал **35 AC и 197 рецензентов**, загружавших
    статьи в LLM; следствие — **550 отклонённых работ, 185 из которых были бы приняты**.
    Это провал верификатора с другой стороны: не автор подсунул фальшивку, а **судья отдал
    суждение машине**. Прямо на «подпись» и «доверие».
13. **Атрибуция arXiv:2602.05930 в мае была неверной.** Не «GPTZero Research», а **Samar
    Ansari, University of Chester**. GPTZero — источник данных. И цифра «100+» принадлежит
    заголовку GPTZero, а разобранных цитат ровно **100**.
14. **«50+ предварительных» получило знаменатель, которого не было:** 50 из **300
    просканированных** поданных ICLR 2026 при ~20 000 поданных. Рядом с 53 из 4 841 принятых
    NeurIPS это даёт пару **16,7% поданных → 1,1% принятых**: фильтр работает и всё равно
    пропускает. Это сильнее, чем майская формулировка.

---

## 3. Что снять

| Из майских артефактов | Почему |
|---|---|
| «Nature 2025» у AlphaProof | печатный выпуск — **Nature 651, 607–613 (2026)** |
| «конкретика затрат DeepMind не публикует» | публикует: ≈80 000 TPU-суток обучения, 2–3 суток TTRL на задачу |
| «серебро спецсистемы 2024» как финал линии IMO | есть золото 2025 (35/42) и золото 2026 у открытой модели (30/42), оба — на естественном языке и при человеческой проверке |
| «GPT-5.5 Pro 52,4%» без оговорок | только для **pre-release (high)** и только для **закрытой v1**, которая больше не обновляется |
| «FrontierMath <2% → 52,4%» как линия | на день чтения 95,1% (Tiers 1-3 v2) и 100% (Tier 4 v2) |
| «⅓ задач с возможными ошибками» | заменено измеренным: ошибки в **42%** задач, исправлены 12.06.2026 |
| «Co-Scientist: не проверена никем» | рецензирована в Nature 655; есть независимая переделка (с отрицательным результатом) |
| «независимые проверки заявок Co-Scientist (Стэнфорд, фиброз печени)» | **не независимые**: Peltz (Стэнфорд) и Penadés (Imperial) — соавторы статьи |
| «Sakana v3» | такой версии нет; система называется **The Agentic Scientist** |
| «workshop принимает 40-55%» | в Nature-статье напечатано **70%** |
| «оценки 6/6/7» | в Nature напечатано «average score of **6.33** (individual scores were **6, 7 and 6**)» — множество то же, запись другая; брать запись статьи |
| «GPTZero Research, arxiv 2602.05930» как автор | автор — **Samar Ansari, University of Chester**; GPTZero — источник данных |
| «100+ выдуманных цитат» как число разбора | разобрано ровно **100**; «100+» — заголовок GPTZero |
| «NeurIPS 2026 / ICML 2026 / AAAI 2027 объявили планы» | NeurIPS 2026 **внедрил** (чекер Google); про ICML 2026 / AAAI 2027 я ничего не проверял — см. §4 |
| «машинный скрининг GROBID + Crossref — 1-2 инженер-месяца на прототип» | реальное внедрение пришло внешним сервисом (чекер Google; инструмент GPTZero), а не прототипом комитета; оставлять можно только как явно названную конструкцию |
| «медалисты решают комбинаторику» | **не вносить**: официальная статистика IMO 2024 показывает обратное для P3 (полный балл у 2,5% медалистов), и на P5 картина другая (42,6%) — одного утверждения про «комбинаторику» не существует |

---

## 4. Что искали и не нашли

| Что | Как искали | Исход |
|---|---|---|
| Отчёт **IMO** о проверке работ ИИ-систем (2025 и 2026) | прямое чтение imo-official.org: `/`, `/news/`, `/news/2/`, `/editions/2025/`, `/editions/2026/` | **не нашёл.** Публичный сайт IMO перестроен 16.05.2026 («Introducing the IMO Public Site»), новостей про ИИ-оценивание на обеих страницах новостей нет. Факт официальной проверки держится на двух сторонних прямых чтениях: блог DeepMind («officially graded and certified by IMO coordinators») и arXiv:2609.10712 («graded by official IMO graders») |
| Первичный источник про **провенанс оценивания у OpenAI на IMO 2025** | WebSearch (1 вызов, с ограничением по домену openai.com/arxiv/deepmind/imo-official); прямое чтение arXiv:2511.01846 (IMO-Bench) и arXiv:2609.10712 | **не нашёл первичного.** arXiv:2609.10712 подтверждает только результат: «Gemini Deep Think … and an experimental OpenAI model … both reached the gold-medal level with end-to-end natural-language systems». Утверждение «проверяли бывшие медалисты IMO, а не IMO» встречается только в поисковой выдаче ⇒ в главу **не вносить** как проверенное; если нужно — пометить `[VFY-day-of]` и проверить отдельно |
| Заявка **Huawei «Celia» 42/42 на IMO 2026** | WebSearch (1 вызов) + прямое чтение двух вторичных страниц (kamrancode.com, news.aibase.com) | **первично не подтверждено.** Страницы Huawei не читал. Разбор kamrancode.com, прочитанный напрямую, сам говорит: «Those are **company claims**, and I found **no marking report published by the IMO**» |
| Независимая **реплика** лабораторных результатов Co-Scientist третьей стороной | WebSearch (1 вызов) + прямое чтение Nature-страницы (блок Associated content) и эссе Mount Sinai | **не нашёл.** Есть независимая переделка **системы** (Mount Sinai) и смежные работы, вышедшие в тот же день (Ghareeb, Chang, Rodriques, «A multi-agent system for automating scientific discovery», Nature, 19.05.2026) и позже («An open agentic AI co-scientist for clinical and biomedical discovery», 16.11.2026) — но это **не реплики заявок** Co-Scientist |
| Числа **ICML 2026 / AAAI 2027** по скринингу ссылок | не искал (вне моих строк) | **не искали** — оставить пробелом явно, а не домысливать от NeurIPS |
| Отдельный блог NeurIPS про чекер ссылок Google | прямое чтение поста программных председателей | **ещё не вышел:** «described in a **separate blog post coming soon**». Это естественный `[VFY-day-of]`: к лекции пост может появиться и дать числа ложных срабатываний |
| IMO 2026 — попали ли вообще ИИ-результаты в официальные таблицы | прямое чтение `/results/individual/year/2026/` (666 строк) | ИИ-систем в индивидуальных результатах нет — они участвовали **вне зачёта**, их баллы в официальную таблицу не входят. Это важная оговорка: «набрал 30 из 42» не означает «занял место» |

---

## 5. Отказы доступа

| Источник | Что произошло | Чем заменено |
|---|---|---|
| `x.com/alexwei_/status/…` (объявление OpenAI про IMO 2025) | HTTP 200, но тело — JS-оболочка без текста | заменить не удалось; вопрос остался открытым (см. §4) |
| `openai.com/index/gpt-5-and-imo-2025/` | HTTP 404 | — |
| `pdftotext` отсутствует в окружении | обход `[#270-1]` для PDF недоступен в заявленном виде | написал локальный разбор PDF на Python (распаковка потоков zlib + сбор текстовых операторов) — им и прочитана стр. 1 arXiv:2602.05930 с аффилиацией автора. **Занести в `notes/mcp-limitations.md`**: на этой машине `pdftotext` нет, прямое чтение PDF требует своего разборщика |
| epoch.ai: числа лидербордов рендерятся на клиенте | ни в HTML, ни во внутреннем API (`/api/internal/v1/...` отдаёт 404 на угаданные пути) | нашёл реальный источник через разбор astro-островов и JS-бандла: **`https://epoch.ai/data/benchmarks.csv`** (4,4 МБ, последний прогон 11.12.2026) — это полная таблица прогонов с баллами, stderr и датами. Знаменатели (68 / 285 / 290 / 41 задачи) восстановлены из `best_score` и `stderr`. **Занести в `notes/decisions.md`** как рабочий приём для будущих проверок бенчмарков |
| `grep -oE` с жадным шаблоном по минифицированному JS | ушёл в катастрофический откат, процесс свалился в фон по таймауту 120 с | заменено разбором на Python `re` с ограниченными квантификаторами. То же предостережение, что в `tools/seminar-production/README.md` §8.6, но с другой причиной: не кириллица, а длина строки |

---

## 6. Реестр `[VFY-day-of]` для этого направления

Что **обязано** перепроверяться в день чтения, с объяснением, что именно поедет:

| Метка | Что проверять | Что может измениться |
|---|---|---|
| FrontierMath Tiers 1-3 (v2) — лидер и % | `https://epoch.ai/data/benchmarks.csv`, task `FrontierMath-Tiers-1-3-v2-Private` | обновляется еженедельно; на 11.12.2026 лидер 95,1% и упирается в объявленный потолок 0,95 — к лекции бенчмарк может быть **насыщен полностью**, как уже насыщен Tier 4 |
| FrontierMath Tier 4 (v2) | там же | уже 100% у трёх моделей — может появиться v3 набора |
| FrontierMath Erdős — лучший % и число решённых задач | epoch.ai/benchmarks/frontiermath-erdos + CSV | **самая подвижная цифра раздела**: 17 из 68 задач решены за три месяца; раздел «решено кем угодно» обновляется **вручную**, последнее обновление 29.10.2026 — к лекции и «17», и «11,8%» почти наверняка другие |
| Число Lean-доказательств открытых задач от OpenAI | epoch.ai/benchmarks/frontiermath-erdos (ссылка на релиз октября 2026) | «over 700 proofs» — заявка октября 2026; величина растущая |
| Статус Co-Scientist | doi:10.1038/s41586-026-10644-y | отзыв/корригендум; появление независимой **лабораторной** реплики; открытие кода (авторы обещали «experimental access program») |
| Версии Sakana | sakana.ai/blog/ | после 15.10.2026 вышло ≥8 постов; к лекции Agentic Scientist может быть не последней системой |
| Данные текущего цикла NeurIPS | blog.neurips.cc | обещанный отдельный пост про чекер ссылок Google; итоги конференции (она шла 6–13.12.2026 — **закрылась накануне**) |
| dots-note-3.0 / Huawei 42/42 | studio-dots-ai.github.io/dots_imo_2026/en.html | заявлено «модель будет открыта»; возможен официальный отчёт IMO, который снимет или подтвердит провенанс |
| IMO 2027 | imo-official.org/editions/2027/ | ничего не ждём раньше июля 2027, но проверить, не изменились ли правила участия ИИ |

---

## 7. Два подарка для оси, которых в майских артефактах нет

Выношу отдельно — это не правка чисел, а материал, прямо работающий на «проверку / подпись /
доверие». Решение о внесении — за владельцем, не за мной.

1. **NeurIPS 2026 вшил инъекцию промпта в каждый PDF и поймал судей.** 35 AC (~1%) и 197
   рецензентов (~0,6%) сдали работу, загруженную в LLM; следствие — 550 отклонённых статей,
   **185 из которых были бы приняты**. Полный разбор по форме «цена ошибки → классический
   режим → модель → что переехало» здесь складывается сам, и единица у всех ветвей одна:
   статьи. Источник прочитан напрямую, числа названы комитетом про себя.
   Дословно: «The review found **35 ACs (~1%) and 197 reviewers (~0.6%) in violation,
   corresponding to 550 desk rejected submissions**, **185 of which would otherwise have been
   accepted**».
2. **Независимое сравнение IMO 2026 с честно названной провенансой оценивания**
   (github.com/deedy/imo-2026, прочитан `README.md` напрямую). Судьи — **агенты на Claude**,
   не IMO, и репозиторий это сам говорит. Числа: Claude Fable 5 — 42/42 с первого прохода,
   2,5 ч, **$51,05**; GPT-5.6 Sol — **28/42 при default, 39/42 при xhigh, 30/42 при max**, то
   есть **одна настройка двигает результат на 14 баллов**; Grok 4.5 — 13/42; DeepSeek V4 Pro —
   19/42, и он же самый дешёвый ($6,05) и самый долгий (8,9 ч). И главное:
   «**Self-reports inflate.** Nearly every run claimed every attempted problem "solved";
   graders confirmed only the scores above».
   Это ровно курсовой урок — «кто проверял, сколько попыток, какие настройки, сколько стоило», —
   и он измерен. Но источник — личный репозиторий с ИИ-судьями: подавать только с названной
   провенансой, рядом с официальными 30/42 и 42/42, а не вместо них.

---

## §4. GNoME — прямое чтение 12.12.2026: что подтверждено, что снято и почему

Проверено по просьбе круга деки («долг 380 тысяч»). Путь — EuropePMC REST, тот же, которым
открылся Smart Leginon (см. `notes/mcp-limitations.md` `[#382-5]`); статья **открытого доступа**:
Merchant A. с соавторами, «Scaling deep learning for materials discovery», **Nature 624:80–85**
(2023), DOI 10.1038/s41586-023-06735-9, **PMC10700131**.

### 4.1 Подтверждено дословно — числа, на которых стоит §2.10 главы

> «improved efficiency enables the discovery of **2.2 million structures** below the current
> convex hull, many of which escaped previous human chemical intuition»
> «Of the stable structures, **736 have already been independently experimentally realized**»

**На кадр и в речь идут именно 736 и 2,2 миллиона.** Подтверждены первоисточником, не пересказом.

### 4.2 ~~«380 тысяч» — НЕ долг, а число не из статьи. Запрет главы подтверждён~~ — **ОТМЕНЕНО 12.12.2026, правка И-6. Моя ошибка, не долг главы**

> **СТАРЫЙ ВЫВОД, ЗАЧЁРКНУТ ЦЕЛИКОМ И ОСТАВЛЕН ВИДИМЫМ:** ~~в тексте статьи числа нет, потому
> что оно живёт в базе данных, а не в публикации; запрет главы правильный и подтверждённый; на
> кадр не идёт ни «380 тысяч», ни «почти 400 000».~~

**Прямое чтение полного текста (EuropePMC `PMC10700131`, `fullTextXML`, 12.12.2026) говорит
обратное. Оба числа — в теле статьи.**

> «Of these, **381,000** entries live on the updated convex hull as newly discovered materials»
> «the updated convex hull consists of **381,000** new entries for a total of **421,000** stable
> crystals, representing an-order-of-magnitude expansion from all previous discoveries»
> «performance improves steadily through **six rounds of active learning**»

`381,000` — **8 вхождений** в теле, включая абстракт. `six rounds of active learning` — дословно.

**Диагноз моей ошибки, и он того же класса, что `[#382-9]`: я искал округлённую форму.** Проход
шёл по строке «380» — `380,000` в статье действительно **0 вхождений**, потому что статья пишет
**381,000**. Ноль по округлённой форме я прочёл как «числа в статье нет» и затем **достроил к нему
объяснение** — «живёт в базе данных» — опираясь на вторичный источник с третьей огласовкой
(«Almost 400,000»). Это хуже простого ложного нуля: ложный ноль **получил обоснование**, и
обоснование сделало его убедительным. Искать надо было и точную форму, и соседние округления.

**Что из старого вывода всё же выжило — одно, и оно теперь стоит на своём основании.** Округление
**«почти 400 000»** (вторичный источник) запрещено по-прежнему: оно уводит 381 000 почти на 19
тысяч вверх. И **«380 тысяч»** на кадр не идёт — но **не потому, что числа нет в статье**, а
потому, что статья даёт точное 381 000, и округлять его вниз в лекции, которая учит дисциплине
числа, нельзя. **Это запрет формы, а не запрет источника.**

**Что обязано поехать в главе.** `chapter-part2.md:183` утверждает: «Числа "380 тысяч устойчивых" и
"шесть раундов активного обучения", ходившие по пересказам, прямым чтением первоисточника **не
подтверждаются** и здесь не используются». **Это утверждение ложно и стоит в абзаце, который учит
читать первоисточник.** Правка обязательна: оба числа первоисточником подтверждаются, и урок здесь
другой — про огласовку точного числа, а не про его отсутствие.

### 4.2а Найдено тем же чтением: 736 — это совпадения с ICSD, и 184 из них новые. База, которой в главе нет

Глава (`chapter-part2.md:183`) пишет «из 2,2 миллиона структур **736 уже реализованы
экспериментально независимыми группами**» и считает 0,03%. Авторская формулировка в разделе
методов **уже**:

> «Of the experimental structures aggregated in the **ICSD**, 736 match structures that were
> independently obtained through GNoME»
> «Overall, we found 736 matches, providing experimental confirmation for the GNoME structures.
> **184 of these structures correspond to novel discoveries since the start of the project.**»
> «our matching process is still relatively conservative and is **likely to yield a lower bound**»

**736 — это число совпадений с уже существующей экспериментальной базой, а не число синтезов,
сделанных после предсказания.** Проспективных из них — **184**; остальные 552 стояли в ICSD
раньше, то есть GNoME их **пере**открыл. Для заявки о предсказательной силе это разные величины, и
курс требует называть знаменатель: 0,03% от 2,2 миллиона — это про 736 совпадений, а про
проспективную проверку это **184, то есть 0,008%**.

**Судьбу заявки #5 это НЕ двигает, и вот почему — проверено по реестру, а не предположено.** Реестр
регистрирует #5 как «пережила **на DFT-уровне**, с названной границей (**синтез — не её
проверка**)». Экспериментальная реализация вынесена за границу заявки **по построению**, поэтому
уточнение 736 → 184 уточняет саму границу, а не исход. **Раскладка 6/10/6 стоит, каскад не
затронут.**

Авторская оговорка «likely to yield a lower bound» идёт вместе с числом **обязательно**: она
работает в другую сторону, чем 184, и без неё уточнение превращается в обвинение.

### 4.3 Найдена независимая перепроверка GNoME, которой в главе НЕТ

Cheetham A. K. и Seshadri R., «Artificial Intelligence Driving Materials Discovery? Perspective on
the Article: Scaling Deep Learning for Materials Discovery», **Chemistry of Materials 36:3490–3495**
(2024), DOI 10.1021/acs.chemmater.4c00643, **PMC11044265, открытый доступ, полный текст прочитан.**

> «We examine the claims of this work here, unfortunately finding **scant evidence for compounds
> that fulfill the trifecta of novelty, credibility, and utility**.»

Их критерий назван и по форме совпадает с нашим: предсказание обязано лежать в треугольнике
**достоверно · ново · полезно**, где новизна — «not being more than a **trivial extension** of
known compounds». Предъявляют: более **18 000** соединений прометия, актиния и протактиния,
«unlikely to have any utility in the materials world»; разбор примеров, где новизна возникла бы
только при упорядочении Zr, Hf и Nb по разным кристаллографическим позициям, «which is unlikely».

**Оговорка источника, обязательная к произнесению вместе с вердиктом:** разбор **не сплошной** —
«This has not been done comprehensively since this would be too time-consuming, but we examined
the **first 250 entries**». Это выборка из 250 записей, а не перемер базы. Подать её как замер
означало бы повторить ровно тот дефект, который этот же круг нашёл в собственной главе (правка
И-5: экстраполяция с трёх сеток, предъявленная замером).

### 4.4 Что это меняет в счёте — и что решает НЕ оркестратор

**Судьба №5 («пережила на DFT-уровне, с названной границей: синтез — не её проверка») по чтению
находку ВЫДЕРЖИВАЕТ:** удар идёт по новизне, достоверности и полезности, то есть по широкой
заявке об открытии материалов, а не по расчёту устойчивости в теории функционала плотности.
Глава ровно это и говорит. **Судьба не менялась, счёт 7/11/5 не двигался.**
*(Верно на день записи. Счёт стал 6/10/6 позже, 12.12.2026, Р-33/1 — по заявкам #7 и #16; судьба #5
при этом действительно не двигалась.)*

Меняется другое: у №5 появляется **внешнее второе измерение** вместо прежнего «перемерила сама
глава». То есть это, возможно, единственный случай в счёте, где второе измерение пришло со
стороны и заявка пережила его **в названном размере** — потому что размер был сужен заранее.
Для закрытия это разводящий случай к слабой форме утверждения о втором измерении: без него
«перемеряют редко, и где перемерили — не выдержало ни разу» читается как «перемер всегда
убивает», что неверно.

**Внесение источника в §2.10, в список источников и в закрытие — решение диспетчера/владельца,
не оркестратора** (часть 5 имеет запас доли 83 слова, любая добавка там требует прогона).
На 12.12.2026 источник **найден и в главе не использован** — записано здесь именно для того,
чтобы это состояние было видно, а не забыто.
