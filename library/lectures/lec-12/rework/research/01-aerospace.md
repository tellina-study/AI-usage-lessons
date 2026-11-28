---
topic: "Аэрокосмическая отрасль — цифровые двойники космических кораблей и самолётов"
status: research-draft
issue: "#359 (ORCHESTRATION-PLAN.md на момент написания не найден ни в этой папке, ни на ветке issue-359-lec-12-twins-rework — см. «Пробы и ограничения» в конце файла)"
cases_total: 12
cases_with_ai: 8
---

# Цифровые двойники в аэрокосмической отрасли — досье для Лекции 12

> Рабочий файл. Факт в каждом пункте привязан к источнику (URL/издание/дата). Там, где цифра
> измеримая — рядом стоит база или counterfactual (per CLAUDE.md «Baseline / Counterfactual
> Mandate»). Там, где источники расходятся или не подтверждены первичным текстом — это сказано
> прямо, а не спрятано за уверенной формулировкой.

## Как читать таблицу кейсов

Для каждого кейса: объект → петля physical↔digital → участвует ли ИИ и как конкретно → источник →
база/counterfactual для чисел. Кейсы 1–8 — с явным ИИ/ML-компонентом (решение не сводится к
CAD/физической симуляции). Кейсы 9–12 — цифровые двойники без ML-ядра (данные/структура/физика),
нужны для контраста «что twin может без ИИ».

---

## Кейсы с явным ИИ/ML-компонентом (минимум 5 по заданию — ниже 8)

### 1. GE Aviation — Analytics-Based Maintenance (ABM), предиктивное обслуживание двигателей

**Объект.** Коммерческие авиадвигатели GE (программа создана в GE's John F. Welch Technology
Centre, Бангалор); пилотный проект — с Emirates Airline.

**Петля physical↔digital.** Датчики на двигателе (температура, давление, вибрация) → поток
телеметрии в облако → цифровая модель конкретного экземпляра двигателя (по serial number, не
усреднённая по парку) → предсказание деградации горячей части, износа подшипников → решение о
снятии на обслуживание ДО отказа.

**ИИ конкретно.** Гибридное приложение AI + ML поверх физической (термодинамической) модели
двигателя: ML-модели обучены предсказывать деградацию по serial number, детектировать аномалии,
направлять управление. Это явно названо «AI and Machine Learning Digital Twin», а не чистая CAD/
физ.-симуляция.

**Числа и база.** У одного клиента (пилот с Emirates) — улучшение «time on wing» (времени работы
двигателя до снятия) на **20%** и сокращение внеплановых снятий двигателей на **треть (~33%)**.
Отдельно по отрасли приводится цифра «обнаружение проблем ~на 60% раньше». **База**: «на треть» —
относительно внепланового графика снятий ДО внедрения ABM у этого клиента (не относится ко всему
парку GE и не датирован точной годовой когортой в открытых источниках — это ограничение, не
подтверждённое первичным пресс-релизом GE, только вторичными изданиями).

**Источник.** [SPS Aviation — "GE brings AI into preventive maintenance to reduce jet engine failure by one-third"](https://www.sps-aviation.com/story/?id=2646&h=GE-brings-AI-into-preventive-maintenance-to-reduce-jet-engine-failure-by-one-third); [Aviation Week — "GE Advances Analytical Maintenance With Digital Twins"](https://aviationweek.com/special-topics-pages/optimizing-engines-through-lifecycle/ge-advances-analytical-maintenance).

---

### 2. Rolls-Royce — IntelligentEngine, R2 Data Labs, Engine Condition Monitoring

**Объект.** Авиадвигатели Rolls-Royce (гражданская и военная линейка); R2 Data Labs — хаб данных
и AI/ML, запущен в декабре 2017.

**Петля physical↔digital.** Математическая модель двигателя (цифровой двойник) сверяется с данными
реального двигателя в полёте → Engine Condition Monitoring анализирует отклонения → integrated
lifing предсказывает остаточный ресурс узлов на основе фактических условий эксплуатации, а не
усреднённого расчётного ресурса.

**ИИ конкретно.** Rolls-Royce явно использует Big Data + machine learning + AI, чтобы сравнивать
поведение конкретного двигателя со всем парком двигателей этого типа и прогнозировать отклонения —
это не просто CAD-модель, а обучаемая на данных парка система.

**Числа и база.** Открытые источники не называют единую процентную экономию для всей программы (в
отличие от GE); baseline для «integrated lifing» — расчётный ресурс по консервативным инженерным
нормам (design life), который предиктивная модель уточняет вниз/вверх по факту условий —
количественная разница по конкретным моделям двигателей в открытых источниках не детализирована
(ограничение данных, зафиксировано явно).

**Источник.** [ComputerWeekly — "How artificial intelligence is fuelling engine maintenance innovation at Rolls-Royce"](https://www.computerweekly.com/feature/How-artificial-intelligence-is-fuelling-engine-maintenance-innovation-at-Rolls-Royce); [CIO.com — "Rolls-Royce turns to digital twins to improve jet engine efficiency"](https://www.cio.com/article/188765/rolls-royce-turns-to-digital-twins-to-improve-jet-engine-efficiency.html).

---

### 3. Airbus Skywise — флотовый цифровой двойник эксплуатации

**Объект.** Платформа данных Airbus, запущена в 2017; на неё подключено **более 12 000**
самолётов (по состоянию на источник 2026 года).

**Петля physical↔digital.** Телеметрия с бортов + данные MRO + данные завода → единая платформа →
более 200 предиктивных алгоритмов (совместно с Delta TechOps и GE Digital), покрывающих сотни
компонентов → рекомендации по обслуживанию конкретного борта.

**ИИ конкретно.** AI-based предиктивное обслуживание — явно названо так в источниках; это не
симуляция одной физической модели, а парк предиктивных ML-алгоритмов, обучаемых на флотовых данных.

**Числа и база.** AI-предиктивное обслуживание на базе Skywise снижает затраты на обслуживание на
**12–18%** и сокращает время простоя на **15–20%**. **База**: сравнение против традиционного
календарно-наработочного (scheduled) обслуживания без предиктивных алгоритмов — явно так не
расписано цифрами «было Х часов простоя → стало Y», но направление сравнения (plannable vs.
reactive maintenance) в источнике указано словесно.

**Источник.** [Airways Magazine — "Explained: The AI-Powered Predictive Maintenance Revolution"](https://www.airwaysmag.com/new-post/ai-powered-predictive-maintenance-revolution); [Airbus Newsroom — "With Skywise, Airbus is re-imagining the digital sky" (апрель 2026)](https://www.airbus.com/en/newsroom/stories/2026-04-with-skywise-airbus-is-re-imagining-the-digital-sky).

---

### 4. Lockheed Martin + NEC — AI-аномалии на Artemis II Orion (SIAT)

**Объект.** Космический корабль Orion (Artemis II, первый пилотируемый облёт Луны за 50+ лет).

**Петля physical↔digital.** Цифровой двойник Orion работает параллельно с реальным кораблём;
телеметрия с **более 150 000 датчиков** стримится в систему NEC System Invariant Analysis
Technology (SIAT), которая держит карту из **более 22 млрд логических соотношений** между
подсистемами корабля (питание, жизнеобеспечение, навигация и т.д.) → отклонение в одном узле,
коррелирующее с едва заметным сдвигом в другом, помечается как потенциальная деградация до отказа.

**ИИ конкретно.** Гибридная модель глубокого обучения (autoencoder + transformer-based anomaly
detection), интегрированная с цифровым двойником, работает автономно на борту — важно, потому что
во время облёта Луны связь с Хьюстоном пропадает на **до 50 минут**, и ИИ должен сам детектировать
и реагировать на аномалии без наземного подтверждения.

**Числа и база.** 150 000 датчиков и 22 млрд соотношений — абсолютные величины инфраструктуры
мониторинга, не относительные «улучшения»; явного baseline «было Х часов на диагностику → стало Y»
в открытых источниках нет на момент написания — отмечено как пробел.

**Источник.** [ELEKS — "AI in Space Exploration: Insights from Artemis II for Critical Systems"](https://eleks.com/blog/ai-in-space-exploration-artemis2/); [PYMNTS — "AI Takes on Mission Control as Artemis II Heads for the Moon"](https://www.pymnts.com/artificial-intelligence-2/2026/ai-takes-on-mission-control-as-artemis-ii-heads-for-the-moon/).

---

### 5. NASA — Human Digital Twin для здоровья астронавтов (BPS Digital AVATAR Challenge)

**Объект.** Не корабль, а человек: цифровой двойник конкретного астронавта — физиология,
биохимия, окружающая среда, когнитивные показатели.

**Петля physical↔digital.** Данные с миссии Inspiration4 + данные стресс-тестов на вертикальном
тредмиле (имитация невесомости) → ML-модели классифицируют астронавтов по устойчивости/уязвимости
к микрогравитации → модель предсказывает индивидуальную реакцию (потеря мышечной массы, плотности
костей, изменения зрения) и подсказывает, что конкретно нужно этому человеку для компенсации.

**ИИ конкретно.** Явно AI-driven predictive modeling — не единая физическая модель «среднего
человека», а индивидуализированная ML-модель на мультимодальных данных одного человека.

**Числа и база.** Конкретных процентных «улучшений» в открытых источниках нет — это фаза
R&D/конкурса (NASA BPS Digital AVATAR Challenge), не развёрнутая операционная система для всех
полётов. Зафиксировано явно: кейс на стадии раннего внедрения, не массовой эксплуатации.

**Источник.** [NASA — BPS Digital AVATAR Challenge](https://www.nasa.gov/directorates/stmd/prizes-challenges-crowdsourcing-program/center-of-excellence-for-collaborative-innovation-coeci/bps-digital-avatar-challenge/); [SpaceWar — "AI digital twins aim to protect astronaut mobility on deep space missions"](https://www.spacewar.com/reports/AI_digital_twins_aim_to_protect_astronaut_mobility_on_deep_space_missions_999.html).

---

### 6. ESA CWTWIN — AI-цифровой двойник спутниковой оптической связи

**Объект.** Не отдельный спутник, а оптические линии связи «спутник↔спутник» и
«спутник↔наземный терминал» (ESA ARTES 4.0, Activity Code 6C.084); разработчик — испанская Integrasys.

**Петля physical↔digital.** Модульный программный twin моделирует оптический линк-бюджет,
орбитальную динамику, атмосферные эффекты, параметры сигнала, захват и удержание луча → AI Engine
внутри платформы оптимизирует параметры связи и выдаёт решения для операторов ДО реального
развёртывания терминала.

**ИИ конкретно.** Явно заявлен «AI Engine for adaptive link optimisation and decision support» —
ML для оптимизации связи с требованием объяснимости (explainability) и прослеживаемости
(traceability) решений.

**Числа и база.** Проект финансируется ESA, идёт с Kick-off Meeting, предварительный ревью на T0+4
месяца, завершение — к T0+24 месяцам (ориентир — август 2026). Это **R&D-проект в процессе**, не
операционная система с измеримым пост-фактум результатом — явно помечено как незрелый кейс.

**Источник.** [ESA Resilience, Navigation and Connectivity — CWTWIN project page](https://resilience.esa.int/archives/projects/cwtwin).

---

### 7. Dassault Systèmes — «Virtual Twins» для Safran и Airbus (3DEXPERIENCE + NVIDIA)

**Объект.** Платформа 3DEXPERIENCE, используется Safran (авиадвигатели, аддитивное производство
деталей) и Airbus (следующее поколение программ).

**Петля physical↔digital.** CAD/PLM-модель детали или узла → валидация процесса (например,
аддитивное производство двигателя) в виртуальном двойнике до физического изготовления → по
партнёрству с NVIDIA (модели Nemotron + собственные «Industry World Models» Dassault) — агентные
«Virtual Companions» помогают инженеру синтезировать варианты конструкции, соответствующие
регуляторным нормам «by design».

**ИИ конкретно.** Dassault прямо говорит, что обучает и файнтюнит собственные модели на
инженерных данных, результатах симуляций и регуляторных стандартах — то есть ИИ-слой поверх
классического PLM/CAD-двойника, не просто визуализация геометрии.

**Числа и база.** Единственная конкретная измеримая цифра в источниках — **Safran Transmission
Systems: 30% роста производительности** и «zero defect design» на 3DEXPERIENCE. Эта цифра привязана
к производительности проектирования в целом (платформа PLM), а не изолированно к ИИ-слою — отмечено
явно, что вклад именно AI-компонента отдельно не выделен в открытых источниках.

**Источник.** [3DS.com — "Dassault Systèmes and NVIDIA Partner to Build Industrial AI Platform Powering Virtual Twins"](https://www.3ds.com/newsroom/press-releases/dassault-systemes-and-nvidia-partner-build-industrial-ai-platform-powering-virtual-twins); [3DS.com — Safran Transmission Systems customer story](https://www.3ds.com/insights/customer-stories/safran-transmission-systems).

---

### 8. Northrop Grumman + Luminary Cloud + NVIDIA — Physics AI для спутниковых двигателей

**Объект.** Элементы двигательной установки (thruster nozzle) космических аппаратов Northrop
Grumman Space Systems.

**Петля physical↔digital.** Традиционная CFD-симуляция одного варианта сопла занимает часы →
физически-информированная AI-модель (на базе NVIDIA PhysicsNeMo) выдаёт результат того же
инженерного класса точности за секунды → инженер перебирает кратно больше вариантов конструкции
за то же время.

**ИИ конкретно.** Явно «Physics AI» — модель-эмулятор физики, обученная на данных симуляций
(не на эмпирике, не на одной CAD-геометрии). Конечная цель, заявленная в источниках, —
«real-time digital twin внутри digital thread» для всего космического аппарата, но **на момент
публикации (октябрь 2025) это ускоритель проектирования, не полный операционный twin летающего
аппарата** — зафиксировано явно, чтобы не выдавать стадию R&D за готовое решение.

**Числа и база.** «Часы → секунды» для одного случая симуляции — качественное ускорение, точная
кратность (напр. ×100 или ×1000) не названа в открытых источниках. Это пробел, зафиксирован явно.

**Источник.** [DefenseScoop — "Northrop Grumman inks deal with tech startup for accelerated, AI-enabled spacecraft design" (28.10.2025)](https://defensescoop.com/2025/10/28/northrop-grumman-luminary-cloud-physics-ai-space/); [Space Connect — "Northrop Grumman, Luminary Cloud partner on AI-designed satellite propulsion element"](https://www.spaceconnectonline.com.au/manufacturing/6808-northrop-grumman-luminary-cloud-partner-on-ai-designed-satellite-propulsion-element).

---

## Кейсы без ядра ИИ/ML (данные/структура/физика — контраст к разделу выше)

### 9. NASA/USAF — «The Digital Twin Paradigm» (Glaessgen & Stargel, 2012)

Фундаментальная статья для аэрокосмоса: Digital Twin определён как интегрированная
мультифизическая, мультимасштабная, вероятностная (probabilistic) симуляция «as-built» машины,
использующая лучшие доступные физические модели + данные сенсоров + историю парка, чтобы
отражать жизнь конкретного летающего экземпляра — для управления структурным ресурсом планера,
силовой установки, систем жизнеобеспечения и т.д. Ядро — физика + вероятностное моделирование +
сенсорные данные конкретного борта, **не ML** (ML как компонент появится в индустрии позже, уже на
базе этой концепции). Представлена на 53-й конференции AIAA/ASME/ASCE/AHS/ASC по структурам (апрель
2012).

**Источник.** [NASA NTRS — "The Digital Twin Paradigm for Future NASA and U.S. Air Force Vehicles"](https://ntrs.nasa.gov/api/citations/20120008178/downloads/20120008178.pdf).

### 10. Lockheed Martin F-35 — Structural Digital Twin (CATDM)

Common Analysis Toolset Data Manager (CATDM) собирает по каждому бортовому номеру F-35 данные о
материалах, результатах испытаний, конфигурации и анализе force management в единую структурную
модель — визуальный «одностоп-шоп» данных по планеру, не ML-прогноз. **База/число**: Lockheed
Martin заявляет **75% снижение стоимости** доставки аналитических продуктов (Force Structure
Maintenance Plans, Individual Aircraft Tracking Reports) по сравнению с прежним документо-
ориентированным процессом. Это снижение стоимости агрегации/доставки данных, а не экономия на
лётной готовности или ресурсе — отмечено явно, чтобы не путать с эффектом предиктивного
обслуживания.

**Источник.** [F-35.com — "Delivering Digitally for F-35 Force Management Solutions"](https://www.f35.com/f35/news-and-features/delivering-digitally-for-f35-force-management-solution.html).

### 11. Boeing T-7A Red Hawk — цифровой двойник/digital thread в проектировании и сборке

T-7A спроектирован как единая 3D-модель (digital thread), управляющая проектированием,
изготовлением инструмента и сборкой; заявлено прохождение от концепции до первого полёта за
**~36 месяцев** с существенно меньшим числом часов на сборку, чем в традиционном процессе. Числа
по качеству сборки: **50% улучшение общего качества производства**, до **98% снижения дефектов
сверления**, **75% рост доли изделий с первого раза без дефектов (first-time quality)**. Ядро —
модельно-ориентированная инженерия (MBSE) и симуляция процесса сборки, **без ML-прогнозирования**
в описанной части. Этот же кейс — мост к разделу про провалы: цифровой двойник помог сборке, но не
избавил программу от проблем летной готовности (см. раздел «Провалы и ограничения» ниже).

**Источник.** [Defense Daily — "Boeing Wants to Scale Up T-7A Red Hawk Approach for Other Planes"](https://www.defensedaily.com/boeing-wants-to-scale-up-t-7a-red-hawk-approach-for-other-planes/air-force/); [The Aviation Geek Club — "First Boeing-Saab T-7A Red Hawk joined in less than 30 minutes thanks to Digital Design"](https://theaviationgeekclub.com/first-boeing-saab-t-7a-red-hawk-joined-in-less-than-30-minutes-thanks-to-digital-design/amp/).

### 12. NASA Orion / Artemis I — пилотный Digital Twin (SysML + Trick)

В 2015 главный инженер программы Orion зафиксировал: инсайта по подсистемам для штатной
инженерной поддержки полётных операций недостаточно. В 2020 запущен пилотный проект Orion Digital
Twin (в рамках NASA Digital Transformation): SysML-модель в MagicDraw с нуля (программа не имела
современной системной модели), **2208 портов** интегрированы для CD&H/Avionics/GNC, **500+ нагрузок**
— для архитектуры EPS. Физическая основа симуляции — NASA Trick (высокоточная физическая симуляция
движения корабля). Это модельно-ориентированная инженерия + физика, **ML добавлен отдельно и позже**
именно для Artemis II (см. кейс 4) — для самого пилота Artemis I ядро некогнитивное.

**Источник.** [INCOSE — "Orion SysML Model, Digital Twin, and Lessons Learned for Artemis I"](https://www.incose.org/wp-content/uploads/2026/01/Paper-40.pdf).

---

## Фактчек: «первый цифровой двойник, с которого всё началось»

Это не один факт с одним правильным ответом — это **три разных вехи одной истории**, и путать их
между собой — типичная ошибка популярных статей про digital twin. Фиксирую все три версии и то, как
они соотносятся, без выбора «правильной».

### (а) Физический двойник программы Apollo (1970) — РЕАЛЬНЫЙ ФАКТ, но это НЕ цифровой twin

NASA действительно располагала «живыми моделями» миссий Apollo — физическими симуляторами корабля,
подключёнными к компьютерам, способным воспроизводить условия полёта и аварийные сценарии. Когда в
1970 году на Apollo 13 взорвался кислородный бак, телеметрия с реального корабля в реальном времени
копировалась в условия на наземном физическом дубликате — это позволило локализовать повреждение,
оценить последствия и опробовать варианты спасения до передачи команд экипажу.

**Важное уточнение, зафиксированное явно**: это не вычислительный/виртуальный цифровой двойник в
смысле Grieves/NASA-терминологии 2010-х — это **физический twin** (идентичный наземный аппаратный
дубликат), к которому подключалась телеметрия. Сам Майкл Grieves — автор концепции 2002 года —
прямо называет версию «Apollo = первый digital twin» **мифом**: симуляторы были физическими
копиями настоящего корабля, а не интегрированной цифровой системой, которая характеризует
digital twin в его собственной формализации. Цитата по вторичному источнику (LinkedIn-пост
Grieves не открылся напрямую — 403 Forbidden при прямом запросе, см. ограничения внизу файла):
«Bringing Apollo 13 back safely might be the most amazing malfunction-recovery story ever, but it
had little to do with the Digital Twin... it is an attractive myth, but it is a myth.»

**Источник.** [Galactic Journey — репортаж об аварии Apollo 13, апрель 1970](https://galacticjourney.org/april-22-1970-houston-weve-had-a-problem-here-apollo-13-emergency-in-space/); пересказ позиции Grieves по вторичным источникам — [KOPENS — "The Digital Twin Lineage — NASA, GE, Siemens"](https://kopens.com/resources/digital-twin-lineage-nasa-ge-siemens/), [RF Globalnet — "Digital Twins: From Apollo 13 To Treating Cancer"](https://www.rfglobalnet.com/doc/digital-twins-from-apollo-to-treating-cancer-0001). Прямая статья Grieves («Physical Twins, Digital Twins, and the Apollo Myth», LinkedIn, 2022/2023) — URL зафиксирован, но недоступен напрямую (403); цитаты выше — из её пересказа поисковой выдачей, не из первичного текста. **Это явный пробел**, см. ограничения внизу.

### (б) Michael Grieves, 2002 — Mirrored Spaces Model, University of Michigan

В декабре 2002 Grieves представил на University of Michigan (презентация для индустрии по
формированию центра Product Lifecycle Management) концепцию «Conceptual Ideal for PLM»: модель из
трёх частей — реальное пространство, виртуальное пространство и механизм связи (двунаправленный
поток данных) между ними. Grieves называл эту модель **Mirrored Spaces Model** (2002/2005), затем
— **Information Mirroring Model** (2006). Это **первая формализация идеи вычислительного
двойника** — но ещё без слова «digital twin» и без привязки конкретно к аэрокосмосу: контекст
исходной презентации — управление жизненным циклом продукта (PLM) в целом, не спутники или
самолёты отдельно.

**Источник.** [ResearchGate — Michael Grieves, "Origins of the Digital Twin Concept"](https://www.researchgate.net/publication/307509727_Origins_of_the_Digital_Twin_Concept); [ResearchGate — Grieves, "Digital Twin: Mitigating Unpredictable, Undesirable Emergent Behavior in Complex Systems"](https://www.researchgate.net/publication/306223791_Digital_Twin_Mitigating_Unpredictable_Undesirable_Emergent_Behavior_in_Complex_Systems).

### (в) John Vickers, NASA, ~2010 — само название «digital twin»

Термин **«digital twin»** впервые использован сотрудником NASA **John Vickers** в 2010 году, в
технологической дорожной карте (technology roadmap) агентства. Сам Grieves применил название
«Digital Twin» в собственном тексте впервые в 2011 году — уже после того, как Vickers предложил
имя для концепции, которую Grieves формализовал девятью годами ранее. В 2012 году термин получает
развёрнутую аэрокосмическую формализацию в статье Glaessgen & Stargel «The Digital Twin Paradigm
for Future NASA and U.S. Air Force Vehicles» (см. кейс 9 выше) — именно эта статья закрепляет
digital twin как инструмент именно для авиационно-космических структур и ресурса планера.

**Источник.** [Machine Design — "How the Digital-Twin Concept is Shape Shifting"](https://www.machinedesign.com/automation-iiot/article/21167614/how-the-digital-twin-concept-is-shape-shifting); [Wikipedia — "Digital twin"](https://en.wikipedia.org/wiki/Digital_twin) (используется только как указатель на первичные источники, не как единственное подтверждение).

### Как эти три версии соотносятся — явно, без выбора «победителя»

| Что | Когда | Что это на самом деле | Это «digital twin»? |
|---|---|---|---|
| Наземный дубликат Apollo | 1970 | Физический аппаратный twin + телеметрия в реальном времени | **Нет** — физический, не вычислительный; сам Grieves называет версию «Apollo = первый digital twin» мифом |
| Mirrored Spaces Model, Grieves | дек. 2002 | Первая формализация идеи «физика + виртуальная копия + двусторонний поток данных» | **Концептуально да, по названию нет** — слова «digital twin» ещё не существует |
| Термин «digital twin», Vickers (NASA) | ~2010 | Название для уже существующей концепции Grieves | **Да, это и есть момент появления самого термина** |
| Аэрокосмическая формализация, Glaessgen & Stargel | 2012 | Применение термина к структурному ресурсу самолётов/космических аппаратов NASA и USAF | **Да — точка, с которой «digital twin» становится рабочим инструментом именно в аэрокосмосе** |

**Вывод для лекции**: нет единого «первого twin» — есть физический прото-twin NASA (1970, который
часто ошибочно называют первым digital twin), независимо придуманная концепция (Grieves, 2002) и
само имя для неё (Vickers/NASA, 2010), сведённые в аэрокосмический инструмент только в 2012 году.
Разница между (а) и (б)/(в) — ровно тот урок про «провалы и ограничения ИИ-терминологии», который
требует CLAUDE.md: красивая историческая легенда (Apollo) не равна тому, что индустрия реально
формализовала и назвала десятилетия позже.

---

## Провалы и фундаментальные ограничения digital twin в аэрокосмосе

### Ограничение 1 — Space Force: «цифровые двойники практически не существуют» (GAO, июль 2026)

Отчёт GAO (обозначение **GAO-26-108457**, опубликован 2 июля 2026) по крупным программам закупок
Space Force США: «digital twins» (виртуальные представления физических систем) **практически
отсутствуют** в крупных программах, а «digital threads» (интегрированные потоки данных по
жизненному циклу) реализованы лишь частично. Прямая цитата отчёта: *«Adopting digital engineering
in theory is not the same as implementing it in practice»* и *«Without fully realized digital
twins and integrated digital threads, the Space Force continues to rely on fragmented data, which
leads to late-stage design changes, integration failures, and subsequent schedule slips»*.

**Число и база**: из **48 проверенных программ** только **4 (т.е. 8,3%)** планируют разработать
system-level digital twin. GAO называет причины: стоимость, ограничения хранения данных, разрозненность
информации, техническая сложность. **Это прямой, количественно зафиксированный провал внедрения**,
а не гипотетический риск.

**Источник.** [Mobility Engineering Technology — "Digital Twin Adoption Remains Limited in Major Weapon Programs"](https://www.mobilityengineeringtech.com/component/content/article/55520-digital-twin-adoption-remains-limited-in-major-weapon-programs); [GAO — отчёты по Space Force](https://www.gao.gov/products/gao-26-107868).

### Ограничение 2 — «over-hyped»: признание ВВС США о пределах цифрового инжиниринга

Министр ВВС США Frank Kendall на Defense Writers Group (май 2023) прямо назвал цифровой
инжиниринг **«over-hyped»**: реалистичная экономия по затратам/срокам — **около 20%** («it's on
the order of 20 percent, as a ballpark number»), а не революционная трансформация. Прямая цитата:
*«We're so good at engineering now, we don't need to do testing anymore... that's not true»* и
*«When you're doing something that's going to be radically different than prior programs, you've
got to get into testing»* — то есть цифровой двойник НЕ заменяет физические испытания для
принципиально новых систем.

**Конкретный пример из того же источника** — программа **Boeing T-7A Red Hawk** (см. кейс 11):
несмотря на полностью цифровое проектирование («eT-7A», цифровой pathfinder), GAO зафиксировал
стойкие проблемы с системой спасения (escape systems), незрелым программным обеспечением системы
управления полётом (flight control software) и задержками симуляторов; серийное производство малой
серии (LRIP) перенесено с 2022 на не ранее начала 2025. **Вывод**: цифровой двойник ускорил сборку
и дал измеримый прирост качества производства (кейс 11), но **не предотвратил** содержательные
инженерные и программные проблемы готовности самолёта к эксплуатации.

**Источник.** [The War Zone (TWZ) — "Air Force Boss Gives Reality Check On 'Over-Hyped' Digital Engineering Revolution"](https://www.twz.com/air-force-boss-gives-reality-check-on-over-hyped-digital-engineering-revolution).

### Ограничение 3 — B-52: там, где twin нужнее всего, его решили не строить

Отчёт GAO (**GAO-26-109272**, 2026) по модернизации бомбардировщика B-52: ВВС США заявили, что
digital twin/thread будет **слишком сложно и дорого** разрабатывать — именно из-за 20-летнего
(по сути устаревшего) аппаратного дизайна радара, который модернизируется, — и что формального
требования создавать twin не было. GAO указывает: ВВС не оценили потенциал цифрового инжиниринга
для всех программ модернизации B-52, чтобы определить, практично ли, выгодно ли и по средствам ли
его применение. Модернизация программы вышла с перерасходом более **$3 млрд**.

**Урок**: digital twin не универсален — для старого, плохо документированного «as-built» железа
(а не «as-designed» CAD-модели) построение достоверного twin может быть дороже и сложнее, чем
сама модернизация, которую он должен поддержать. Это прямое структурное ограничение подхода, а не
временная недоработка одного проекта.

**Источник.** [National Defense Magazine — "BREAKING: B-52 Modernization Program $3 Billion Over Budget"](https://www.nationaldefensemagazine.org/articles/2026/7/31/b52-modernization-program-3-billion-over-budget); [GAO-26-109272](https://www.gao.gov/products/gao-26-109272).

### Ограничение 4 — даже у NASA свой пилотный twin (Orion) упёрся в методологические пределы

Собственный пилотный проект NASA Orion Digital Twin (кейс 12, Artemis I) в опубликованном разборе
«lessons learned» называет как ограничения: **позднее внедрение** цифрового моделирования в уже
зрелую программу (модель строилась «с нуля», потому что готовой современной системной модели не
было) и **отсутствие real-time метрологии** (реальных измерений в реальном времени, на которые
можно было бы опереться при валидации модели). Это признание исходит от самой NASA, не от
критиков со стороны — показывает, что ограничения digital twin касаются не только военных
закупочных программ, но и образцовых гражданских пилотов внутри агентства, которое само ввело
термин.

**Источник.** [INCOSE — "Orion SysML Model, Digital Twin, and Lessons Learned for Artemis I"](https://www.incose.org/wp-content/uploads/2026/01/Paper-40.pdf).

### Ограничение 5 — регулятор: twin-данные сами по себе НЕ являются основанием для сертификации

Ни FAA, ни EASA **не выпустили** руководств о том, допустимы ли AI-дополненные данные в
сертификационном пакете. Регуляторы **не предоставляют сертификационный зачёт на основе
исключительно теоретических моделей** — полный цифровой двойник сегодня **не признан заменой**
лётных или наземных испытаний; более широкое принятие возможно только через будущее регуляторное
руководство, которого пока не существует. **Важная оговорка, зафиксированная явно**: это
структурное НЕпринятие (регуляторы пока в принципе не выработали правило), а не единичный
документированный случай «регулятор отказал конкретному производителю в сертификации на основе
twin-данных» — такого именно прецедента в открытых источниках в ходе этого исследования найти не
удалось. Это прямой пробел задания, см. раздел ниже.

**Источник.** [DataNetIoT — "Aerospace Digital Twin: What Actually Delivers in 2026"](https://www.datanetiot.com/aerospace-digital-twin/).

### Контестируемый кейс (НЕ принимается как подтверждённый digital-twin provал) — Boeing 737 MAX / MCAS

В части академической литературы по рискам digital twin (например, статья «On Risk of Digital
Twin Implementation in Marine Industry: Learning from Aviation Industry») **крушения Boeing 737
MAX (2018, 2019)** приводятся как иллюстрация того, что симуляция/модель может не покрывать все
реальные сценарии эксплуатации. **Явная оговорка**: Boeing никогда публично не называл систему,
на которой тестировался MCAS, «цифровым двойником» — это был пилотируемый симулятор и анализ
отказов, а не twin в смысле определения Glaessgen/Stargel. Полный текст academic-статьи,
связывающей 737 MAX именно с риском digital twin, получить не удалось (ошибка 403 при прямом
запросе) — цитата дана только по пересказу поисковой системы, **первичный текст не проверен**.
**Решение**: не включать 737 MAX как подтверждённый кейс провала digital twin в лекцию без
дополнительной проверки первичного источника; если нужен твёрдый пример sim-to-real gap конкретно
для digital twin (не для симулятора вообще) — лучше опираться на Ограничения 1–4 выше, которые
подтверждены первичными/околопервичными источниками (GAO, INCOSE/NASA, TWZ с цитатами официального
лица).

**Источник (непроверенный первично).** [ResearchGate — "On Risk of Digital Twin Implementation in Marine Industry: Learning from Aviation Industry"](https://www.researchgate.net/publication/337248079_On_Risk_of_Digital_Twin_Implementation_in_Marine_Industry_Learning_from_Aviation_Industry) — доступ к полному тексту вернул 403 Forbidden.

---

## Итоговая сводка по заданию

- **Кейсов всего: 12** (минимум 10 по заданию выполнен).
- **Кейсов с явным ИИ/ML: 8** (минимум 5 по заданию выполнен) — помечены в заголовках разделов 1–8.
- **Фактчек «первого twin»**: зафиксированы три разные, не конкурирующие версии (Apollo-1970 —
  физический twin, не digital; Grieves-2002 — первая концептуальная формализация без названия;
  Vickers/NASA-2010 — само название термина), плюс точка аэрокосмической операционализации
  (Glaessgen & Stargel, 2012). Явно отмечено, что «Apollo = первый digital twin» — популярный миф
  по мнению самого автора концепции Grieves.
- **Провал/ограничение**: предоставлено пять независимых, разносторонних примеров (Space Force
  GAO-2026, признание ВВС США об «over-hyped» цифровом инжиниринге + T-7A, B-52, собственный пилот
  NASA Orion, регуляторный пробел FAA/EASA) — больше, чем минимально требуемый один.

## Пробы и ограничения этого исследования (для оркестратора)

1. **`library/lectures/lec-12/rework/ORCHESTRATION-PLAN.md` не найден** ни в текущей рабочей
   папке, ни на ветке `issue-359-lec-12-twins-rework` на момент начала работы — исследование
   выполнено по самодостаточному описанию задачи, без дополнительного контекста плана. Если план
   появится позже с иными формулировками темы/акцентов — может потребоваться сверка.
2. Ряд первичных PDF/страниц вернули ошибки доступа при прямом фетче (403/503): LinkedIn-статья
   Grieves «Physical Twins, Digital Twins, and the Apollo Myth», NASA NTRS PDF Orion Digital Twin
   v9, DLR SpaceOps-2025 PDF, ResearchGate-страница про риски digital twin и 737 MAX, SPS Aviation
   статья про GE. Во всех этих случаях цитаты и цифры в файле получены через пересказ поисковой
   системы по сниппетам этих страниц, **не через прямое чтение первичного текста** — отмечено в
   тексте каждый раз отдельно. Рекомендация: при фактчеке для финальной главы — перепроверить эти
   конкретные URL отдельным проходом (возможно, с иным User-Agent/через кэш Google/Wayback Machine).
3. **Явный прецедент «регулятор отказал в сертификации конкретно на основе twin-данных» не найден**
   — есть только структурное непринятие (FAA/EASA не выработали правило в принципе). Если для
   лекции нужен именно единичный именованный случай отказа — требуется отдельный целевой поиск,
   возможно по базе EASA Type Certificate Data Sheets/FAA ADs, не покрытой обычным веб-поиском.
   Boeing 737 MAX предложен как контестируемая, не подтверждённая первично альтернатива — решение
   о её использовании оставлено оркестратору/владельцу курса.
4. Числовые эффекты по Rolls-Royce (кейс 2) и Dassault/Safran ИИ-слою (кейс 7) не детализированы в
   открытых источниках до уровня «было X → стало Y» — baseline словесный, не числовой; отмечено
   явно в самих кейсах, не исправлено задним числом.
