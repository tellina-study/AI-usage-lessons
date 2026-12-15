---
status: разбор латиницы майской главы — вход для главы и для списка разрешённого
issue: 382
date: 2026-12-12
kto: оркестратор (свой прогон deep_latin_scan.py по связному тексту)
---

# Латиница майской главы, разобранная на две кучи

Замер и метод — `zamery-mayskoy-glavy.md` §4. В связном тексте (без фронтматтера, журнала
правок, оглавлений и списка источников) — **140 уникальных латинских токенов вне разрешённого
списка**. Порог канона: «уникальные минус разрешённые = ∅». Берётся он не вычёркиванием слов,
а разделением на две кучи, и вот они.

## Куча 1. Законные имена — остаются, но обязаны попасть в список разрешённого

Правило курса сильнее правила русификации именно здесь: **имена работ и авторов ставятся
названиями** (прецедент — Семинар 9, issue #299: сторож честно поднял имена авторов как
латиницу, и снимать их было нельзя). Каждое при первом появлении получает русское пояснение
строкой.

**Системы, модели, изделия:** AlphaFold · AlphaGeometry · AlphaProof · Aurora · GraphCast ·
AIFS · IFS · A-Lab · Coscientist · Co-Scientist · Sakana · Galactica · GNoME · Boltz ·
NotebookLM · Elicit · Consensus · Scite · PaperQA · Semantic Scholar · GPTZero · FrontierMath ·
MICrONS · TESS · Kepler · LIGO · Lean · VASP · Quantum ESPRESSO · OR-Tools · LaTeX · YaLM ·
Crossref.

**Организации и места:** ECMWF · Berkeley · CMU · MIT · AIRI · Allen Institute · Isomorphic ·
Recursion · Elsevier · Springer · Frontiers · NeurIPS · ICLR · IMO · ICMJE · ChemRxiv ·
UniProt · PDB · Materials Project · Nature · Science.

**Фамилии:** Akdel · Palgrave · Schoop · Jumper · Jiang.

**Технические обозначения и метрики:** AUC · ANOVA · BLS · BET · XRD · DFT · MSA · pLDDT ·
IDP · CNN · GPU · LLM · GPT · RAG · SEIR · evoformer · ab initio.

Итого законных — около 75 из 140. **Что с этим делать:** пополнить `BRAND_ALLOWLIST` в
`tools/presentation-build/deep_latin_scan.py` этими именами (там для такого уже есть
именованный блок с объяснением, зачем он появился), и тогда порог «минус разрешённые = ∅»
станет проверяемым, а не недостижимым.

## Куча 2. Настоящие англицизмы — переводятся

Это остаток, и он и есть работа. Около 45 токенов, по природе четырьмя группами.

**(1) Английские имена разделов майской главы** — уходят вместе с майским хребтом:
Hypothesis · Design · Experiment · Analyse · Write · Review. Новые названия разделов — термины
отрасли по-русски (бриф §7).

**(2) Терминологические англицизмы, у которых есть русский эквивалент в курсе:**
alignment · augmentation · autonomous · generation · human-in-the-loop · retrieval-augmented ·
peer review · paper mill · proposer · model · sequence · tool · use · vetoed · multiple ·
Least Squares · Distance · labs · Lab · Scientist · Scholar. Канонические замены — в
`tools/lecture-production/glossary-ru-en.md` (435 терминов, статус locked) и
`tools/presentation-build/README.md` §5.8; **брать оттуда, своих вариантов не изобретать** —
расхождение термина между лекциями само по себе возвращает вердикт «переработать».

**(3) Обрывки английских названий, попавшие в текст как слова:** Methods · Test · Box ·
Catalyst · Policy · Research · Russia · Open · Communications · Acknowledgements · PhD · for ·
com. Каждый — либо часть названия (тогда идёт целиком и в кучу 1), либо случайный хвост
(тогда снимается). Разбирать поимённо, не массовой заменой.

**(4) Служебные маркеры:** `for-slide-` · `VFY-day-of` · `WE-` · `AI-` · `ML-`. Маркеры
кадров по этому кругу пишутся **по имени кадра по-русски**, а не номером (бриф §13), так что
`for-slide-` уходит целиком. `VFY-day-of` остаётся — это долг проверки, он и должен быть
заметен.

## Чего этот разбор не решает

Он не называет русские замены для кучи 2 — это работа главы, и брать их надо из запертого
глоссария курса, а не придумывать здесь. Он также не проверяет, что у каждого имени из кучи 1
есть русское пояснение при первом появлении: это проверяется по готовой главе, выборкой.
