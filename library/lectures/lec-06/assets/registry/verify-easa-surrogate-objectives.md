# Проверка: EASA, §3.1.14 «Surrogate modelling», объективы SU-01 и SU-02

Проверка одного несущего утверждения реестра `cycle-03-modeling.yaml` (строки 68, 1852, 2009).
Заход по прототипированию сообщил, что объективов с такими обозначениями в прочитанной им
редакции 02 нет. Проверено: **есть, дословно, в редакции 02.**

## Вердикт

**ПОДТВЕРЖДЕНО С ПОПРАВКОЙ.**

Фактическое ядро подтверждено целиком и дословно: раздел про суррогатное моделирование в
документе есть, номер и название совпадают, обозначения `SU-01` и `SU-02` существуют именно в
таком виде и именно как **objectives**, содержание обоих — ровно то, что пересказано в реестре.

Поправки касаются не факта, а трёх мест точности:

1. **Абсолютное «единственный» в строке 2009 не проверено и документом не поддерживается.**
   Это утверждение об отсутствии аналога у всех прочих регуляторов мира; документ EASA о других
   регуляторах не говорит ничего. Собственное поле реестра `what_still_missing` признаёт:
   «Позиция FAA по машинному обучению в сертификационных расчётах — не проверена». Формулировка
   в поле `finding` (строка 1853) выставлена корректно — «ЕДИНСТВЕННЫЙ НАЙДЕННЫЙ ДОКУМЕНТ»; в
   строке 2009 ограничитель «найденный» потерян.
2. **Собственный стиль ссылки внутри документа — `C.3.1.14`**, не `3.1.14`: раздел лежит в главе
   C «AI trustworthiness guidelines» → 3 «AI assurance» → 3.1 «Learning assurance», и документ
   сам ссылается на соседей как «Sections C.3.1.1 to C.3.1.13». Сами объективы — в подразделе
   **3.1.14.4 «Considerations specific to surrogate modelling»**.
3. **У SU-01 и SU-02 нет «Anticipated MOC».** Поиск по полному тексту: `MOC SU` — ноль вхождений,
   при том что у большинства объективов документа анонсированный способ соответствия приложен
   (например `Anticipated MOC LM-07-SL`). Это усиливает уже стоящую в реестре оговорку о статусе:
   объектив объявлен, способ подтверждения соответствия к нему не предложен.

**Почему предыдущий заход не нашёл — установлено точно (дополнено 2026-10-08).** Причина не в
способе чтения, а в **подмене редакции**: прочитана была **ПРЕДЛОЖЕННАЯ редакция 02** — проект,
выложенный на публичное обсуждение в **феврале 2023**, `242` с. файла при собственной нумерации
`240`, `creationDate D:20230224134039+01'00'`, адрес
`https://www.easa.europa.eu/sites/default/files/dfu/easa_concept_paper_guidance_for_level_1and2_machine_learning_applications_proposed_issue_02_feb2023.pdf`.
Этот файл скачан и разобран независимо, и в нём всё, что сообщил тот заход, **верно**: `SU-0` —
ноль вхождений, раздела `3.1.14` нет, `Surrogate modelling` нет, а единственное упоминание
суррогата — определение в глоссарии на **печ. с. 207 из 240**, что дословно совпадает с
записанным в `cycle-04-prototyping.yaml`. Опубликованная редакция 02 вышла годом позже, 06.03.2024,
и это другой документ: `285` с. файла, `283` собственных, `SU-0` — четыре вхождения. То есть оба
захода читали честно и получили верные ответы о **разных файлах**; расхождение объяснено
полностью, и ошибка была в отождествлении «редакции 02» с одним документом.

Сверочно проверена и **Issue 01, 20.12.2021, 176 с.** (`https://www.easa.europa.eu/en/downloads/134357/en`)
— в её полном тексте `surrogate`, `Surrogate`, `SU-01`, `SU-02` тоже дают **ноль** вхождений.
Раздел про суррогаты появился только в опубликованной редакции 02. Правило на будущее записано в
`notes/mcp-limitations.md` `[#223-15]`: редакцию фиксировать номером **плюс** датой, объёмом и
`creationDate` из метаданных PDF.

## Что проверено и откуда скачано

| | |
|---|---|
| Документ | EASA Concept Paper: guidance for Level 1 & 2 machine learning applications |
| Редакция | **Issue 02** |
| Дата | **06.03.2024** — подтверждена метаданными PDF: `creationDate D:20240306113827+01'00'` |
| Адрес | `https://www.easa.europa.eu/en/downloads/139504/en` (HTTP 200, `application/pdf`, 7 770 171 Б) |
| Объём | 285 страниц PDF; собственная нумерация документа — «Page N of **283**» (обложка и один лист не нумерованы). Указанные в реестре «283 с.» — это собственный счёт документа, верно |
| Способ чтения | `curl -sL -o` + `pymupdf` (`fitz`), текстовый дамп, литеральный `grep -a`. WebFetch по PDF не применялся |
| Сверка | Issue 01, 20.12.2021, 176 с., `https://www.easa.europa.eu/en/downloads/134357/en` — для диагноза расхождения |

Ниже «печ. N» — собственная нумерация документа, «PDF N» — страница файла; смещение ровно 1.

## Что в документе есть на самом деле — дословно

### Раздел существует, номер и название совпадают

Заголовок, печ. с. 86 (PDF 87):

> **3.1.14. Surrogate modelling**
>
> In the aviation industry, surrogate models are often used to represent the performance of
> aircraft, propulsion systems, structural dynamics, flight dynamics, and other complex systems.
> They can be particularly useful when it is not practical or cost-effective to use physical models
> or prototypes for testing or evaluation.
>
> The objectives contained in Sections C.3.1.1 to C.3.1.13 of this document fully apply to
> surrogate ML models. Beyond this, specific aspects to be considered are developed in the rest of
> this section.

Подразделы: 3.1.14.1 «Considerations on definitions of validation and verification», 3.1.14.2
«Considerations on the determination of criticality level», 3.1.14.3 «Considerations on software
assurance», 3.1.14.4 «Considerations specific to surrogate modelling».

### Обозначения существуют именно как objectives

Печ. с. 87 (PDF 88), подраздел 3.1.14.4 — вводная фраза и первый объектив:

> Considering the existence of a high-fidelity reference model, the use of surrogate models raises
> specific concerns beyond those addressed for ML models in the generic set of learning assurance
> objectives from Sections C.3.1.1 to C.3.1.13. Thus, **the two following additional objectives are
> identified as necessary**:
>
> **Objective SU-01: The applicant should capture the accuracy and fidelity of the reference model
> in order to support the verification of the accuracy of the surrogate model.**

Там же, продолжение SU-01 (конец печ. с. 87 — начало печ. с. 88):

> In some cases the simulation output of the high-fidelity model would be used to derive the
> required analytical results and the surrogate model is, for example, only used for design
> optimisation. In other cases the surrogate model completely replaces the high-fidelity model in
> the simulation process and the output of the surrogate model defines the required results.
> Consequently, **the level of accuracy of a surrogate model should be at the same level as the
> credibility of the (high-fidelity) physics-based model, or be compensated for.**

Печ. с. 88 (PDF 89) — второй объектив:

> **Objective SU-02: the applicant should identify, document and mitigate the additional sources of
> uncertainties linked with the use of a surrogate model.**
>
> The management of uncertainties is already addressed under MOC SA-01-4 and SA-01-5. Nevertheless
> some additional sources of uncertainties may be specifically triggered by the use of surrogate
> modelling. Indeed, the use of a surrogate model may introduce an additional uncertainty; for
> example, if it replaces a physics-based model, **as the ML model is then ‘another step away from
> reality’.**
>
> In addition, strong discontinuities or non-linearities in the design space may pose a challenge to
> properly define a surrogate model.

Оба обозначения повторены в сводной таблице модуляции объективов главы D «Proportionality of the
guidance», печ. с. 145 (PDF 146) — то есть они входят в официальный инвентарь объективов
документа, а не упомянуты мимоходом в тексте:

> SU-01: The applicant should capture the accuracy and fidelity of the reference model, in order to
> support the verification of the accuracy of the surrogate model.
>
> SU-02: The applicant should identify, document and mitigate the additional sources of
> uncertainties linked with the use of a surrogate model.

Термин определён и в словаре документа, печ. с. 249 (PDF 250):

> **Surrogate model (or substitute model or emulation model)** — is generally a mathematical model
> that is used to approximate the behaviour of a complex system.

### Сопутствующая цитата реестра про воспроизводимость — проверена, с уточнением адреса

Реестр приписывает LM-07-SL слова «provide evidence of the reproducibility of the model training
process». Подтверждено, печ. с. 71 (PDF 72) — это вторая половина объектива:

> **Objective LM-07-SL: The applicant should account for the bias-variance trade-off in the model
> family selection and should provide evidence of the reproducibility of the model training
> process.**

А вот вторая часть той же фразы реестра — «преобразования данных — *fully reproducible* со следом
до каждой пары данных» — **к LM-07-SL не относится**. Эти слова стоят на печ. с. 168 (PDF 169), в
разборе примера применения (глава с образцовыми кейсами, § 2.1.3 «Learning assurance»), и
написаны как описание того, что делает заявитель в примере, а не как требование:

> These transformations are fully reproducible and a trace of the changes to the origin of each
> data pair is recorded. This applies also to the annotations.

То есть это иллюстрация, а не объектив. Нормативной силы у этой фразы нет даже в пределах
концепт-документа.

### Статус документа — оговорка реестра подтверждена дословно

Печ. с. 4 (PDF 5):

> This document provides a first set of usable objectives; however, **it does not constitute at this
> stage definitive or detailed guidance.** It will serve as a basis for the EASA AI Roadmap 2.0
> Phase II (‘AI/ML framework consolidation’) when formal regulatory development comes into force.

Печ. с. 20 (PDF 21):

> **This first set of usable objectives does not however constitute either definitive or detailed
> MOC.**

Подтверждена и вторая половина оговорки реестра — про отложенную таблицу уровней квалификации
инструментов, печ. с. 87 (PDF 88), подраздел 3.1.14.3:

> Based on the criticality level determination, the applicable objectives will be modulated through
> a tailored Tool Qualification Levels table **to be developed also in a future Issue.**

## Что исправить в `cycle-03-modeling.yaml` — три места

Файл в этой проверке не правился (запрет задания). Ниже предлагаемые формулировки.

### Строка 68 (`normative_anchor`)

Сейчас:

> `AIAA G-077, плюс объективы SU-01/SU-02 EASA по суррогатам. См. блок standards.`

**Правка не требуется по факту** — обозначения верны. Единственное желательное уточнение —
добавить номер раздела, чтобы ссылка была самодостаточной:

> `AIAA G-077, плюс объективы SU-01/SU-02 EASA по суррогатам (концепт-документ, редакция 02, § C.3.1.14). См. блок standards.`

### Строка 1852 (`designation`)

Сейчас:

> `"EASA Concept Paper Issue 02 (06.03.2024), §3.1.14 «Surrogate modelling», объективы SU-01 и SU-02"`

Факт верен целиком. Предлагается уточнить ссылку до собственного стиля документа и до подраздела,
где стоят сами объективы:

> `"EASA Concept Paper Issue 02 (06.03.2024), § C.3.1.14 «Surrogate modelling», подраздел 3.1.14.4, объективы SU-01 и SU-02 (печ. с. 87–88 из 283)"`

Дополнительно к этой записи стоит добавить в `status_caveat` один факт, которого там нет и который
усиливает уже сказанное:

> `У SU-01 и SU-02, в отличие от большинства объективов документа, НЕТ анонсированного способа соответствия: «MOC SU» — ноль вхождений в полном тексте. Объектив объявлен, способ подтверждения соответствия к нему не предложен.`

И поправить адрес цитаты про воспроизводимость преобразований данных: слова «fully reproducible»
принадлежат разбору примера применения (печ. с. 168), а не объективу LM-07-SL. Предлагается
разделить:

> `Плюс LM-07-SL: «should account for the bias-variance trade-off in the model family selection and should provide evidence of the reproducibility of the model training process» (печ. с. 71). Отдельно, и это НЕ объектив, а разбор примера применения (печ. с. 168): преобразования данных «fully reproducible» со следом до каждой пары данных — на слайд как требование не выносить.`

### Строка 2009 (вывод раздела) — здесь единственная содержательная правка

Сейчас:

> `EASA — единственный, кто написал суррогату собственные объективы (SU-01, SU-02), и делает это в документе, который сам себя называет не нормой, а концепцией.`

Абсолютное «единственный» — утверждение об отсутствии аналога у всех регуляторов мира; ни одним
прочитанным документом оно не поддержано, а FAA реестр признаёт непроверенной. Предлагается:

> `EASA — единственный в этой подборке, кто написал суррогату собственные объективы (SU-01, SU-02): требует показать точность эталонной модели и отдельно предъявить дополнительную неопределённость от самой подмены. И делает это в документе, который сам себя называет не нормой, а концепцией, — и даже не предлагает к этим двум объективам способа соответствия. Позиция FAA по машинному обучению в сертификационных расчётах в этой подборке не проверена.`

Ключевое слово здесь — «в этой подборке». Оно возвращает ограничитель, который в поле `finding`
(строка 1853) стоит правильно, а в выводе был потерян.

### Попутно, строка 1897

Запись `EASA Concept Paper Issue 02 (283 с.)` верна: 283 — собственная нумерация документа
(«Page N of 283»), файл при этом содержит 285 страниц PDF. Правка не нужна; расхождение
объясняется ненумерованной обложкой.

## Что НЕ проверялось

- Позиция FAA — вне рамок этого задания; остаётся непроверенной, как и записано в
  `what_still_missing`.
- Редакция 03 концепт-документа (если выпущена) — не искалась; проверялась именно та редакция,
  которую называет утверждение.
