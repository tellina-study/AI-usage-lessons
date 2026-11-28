---
направление: общий обзор — цифровой двойник как концепция, история, связь с ИИ
статус: черновик исследования (фаза 1)
не трогать: git (commit/push/branch — дело оркестратора)
---

# 00 — Цифровой двойник: концепция, история, связь с ИИ

Концептуальный фундамент главы (не кейсовый раздел — кейсы по 4 отраслям собирают
параллельные исследовательские сессии: аэрокосмос, производство, сложная/удалённая техника,
города).

## 1. Определение: двойник vs тень vs модель (Kritzinger 2018)

Канонический источник для различения трёх уровней — **Kritzinger, W., Karner, M., Traar, G.,
Henjes, J., Sihn, W. (2018). «Digital Twin in Manufacturing: A Categorical Literature Review and
Classification». IFAC-PapersOnLine, Vol. 51, Issue 11, pp. 1016–1022.
DOI: 10.1016/j.ifacol.2018.08.474.**

Таксономия строится по признаку: **автоматизирован ли поток данных между физическим и цифровым
объектом, и в какую сторону**:

| Уровень | Физика → цифра | Цифра → физика | Что это на практике |
|---|---|---|---|
| **Digital Model** (цифровая модель) | вручную | вручную | обычная CAD-модель, статическая симуляция; данные из реального объекта в модель заносит человек, обратной связи нет |
| **Digital Shadow** (цифровая тень) | автоматически | нет (или вручную) | датчики физического объекта автоматически обновляют цифровую модель, но модель не влияет на физический объект — однонаправленный поток |
| **Digital Twin** (цифровой двойник) | автоматически | автоматически | двусторонняя петля: цифровая модель не только получает данные от физического объекта, но и **автоматически** меняет его поведение (управляющий сигнал, рекомендация, действие) |

Источник: Kritzinger et al. 2018 (см. выше); таблица воспроизведена по описанию из статьи,
также цитируется в десятках последующих обзоров — например, обзорная статья «Digital Twin in
Manufacturing» (figure classification), ResearchGate:
https://www.researchgate.net/publication/327491752_Digital_Twin_in_manufacturing_A_categorical_literature_review_and_classification

**Критично для курса:** граница «twin vs shadow» — это **не про сложность модели**, а именно
про наличие замкнутой автоматической петли обратного действия. Большинство продуктов на рынке,
которые продают себя как «digital twin», по строгому определению Kritzinger — **digital
shadow** (см. §5 — провалы/ограничения).

«Просто симуляция» / CAD-модель — это нижний уровень таксономии, Digital Model: нет
автоматического потока данных в обе стороны, актуальность поддерживается человеком вручную.

## 2. История концепции

### 2.1 — Michael Grieves, 2002, University of Michigan — Mirrored Spaces Model

В 2002 году Майкл Гривз (Michael Grieves) представил концепцию на презентации для индустрии в
рамках формирования центра Product Lifecycle Management (PLM) в University of Michigan —
«Conceptual Ideal for PLM». Модель состояла из трёх частей: **real space** (физическое
пространство), **virtual space** (виртуальное пространство) и **linking mechanism** (механизм
связи/потока данных между ними). Изначально называлась **Mirrored Spaces Model** (2002/2005),
позже (2006) переименована в **Information Mirroring Model**.
Источник: Grieves, M. & Vickers, J. (2016/2017). «Origins of the Digital Twin Concept».
Florida Institute of Technology, 8: 3–20 — упоминается с обеими датировками в разных
библиографических записях (2016 vs 2017); первоисточник на researchgate
(https://www.researchgate.net/publication/307509727_Origins_of_the_Digital_Twin_Concept) отдаёт
403 при прямом скачивании — цитата восстановлена через вторичные обзоры и Wikipedia
(https://en.wikipedia.org/wiki/Digital_twin, раздел History).

**Термин «digital twin» в 2002 году ещё не использовался** — сам Гривз применил его только в
2011 году (в своей книге/материале), и, по его собственному изложению в «Origins» whitepaper,
имя **«Digital Twin» придумал Джон Викерс (John Vickers), NASA**, не он сам.

### 2.2 — John Vickers / NASA, 2010 — коинейдж термина «digital twin»

Термин официально введён в обороте **в 2010 году**, в черновике/отчёте технологического
роадмапа NASA — **«Technology Area 12: Materials, Structures, Mechanical Systems, and
Manufacturing Roadmap»** (Piascik, R., Vickers, J., Lowry, D., Scotti, S., Stewart, J.,
Calomino, A.; NASA Office of Chief Technologist, ноябрь 2010). Источник (пересказ через
verdict.co.uk timeline и вторичные обзоры):
https://www.verdict.co.uk/digital-twins-timeline/ ;
подтверждение в нескольких академических обзорах цитирующих этот роадмап.

**Отдельный, часто смешиваемый с этим документ** — академическая публикация
**Glaessgen, E. & Stargel, D. (2012). «The Digital Twin Paradigm for Future NASA and U.S. Air
Force Vehicles». 53rd AIAA/ASME/ASCE/AHS/ASC Structures, Structural Dynamics and Materials
Conference.** (PDF: https://ntrs.nasa.gov/api/citations/20120008178/downloads/20120008178.pdf).
Это не момент коинейджа термина, а **первая формальная академическая дефиниция** для
авиакосмического контекста: «The Digital Twin integrates ultra-high fidelity simulation with
the vehicle's on-board integrated vehicle health management system, maintenance history and all
available historical and fleet data to mirror the life of its flying twin and enable
unprecedented levels of safety and reliability» (цитата по тексту статьи).

**Расхождение источников, зафиксировано явно (не выбираю версию):** один блок источников
(verdict.co.uk и производные от NASA roadmap) датирует первое упоминание термина 2010 годом;
другой вторичный пересказ (через TechInformed, см. §2.3) указывает, что «NASA дало имя
концепции в 2005 году», а «первое упоминание DT по имени было в черновике технологического
роадмапа NASA в 2010». Это может быть путаница между годом внутреннего рабочего названия и
годом публикации роадмапа — первоисточник роадмапа 2010 года более надёжен и чаще цитируется
академическими обзорами, но расхождение в вторичных источниках существует и указано здесь как
есть.

### 2.3 — Протоформы до 2002 года (не называлось «digital twin», но имело структуру петли)

- **NASA Apollo 13, апрель 1970.** Часто называется «архетипическим» прецедентом цифрового
  двойника: 15 физических симуляторов использовались для тренировки экипажа и диспетчеров.
  Когда корабль был повреждён, диспетчеры **адаптировали симуляции под текущие параметры
  реального повреждённого корабля в реальном времени**, чтобы проверять варианты спасательных
  процедур до их выполнения на борту. Важная методологическая оговорка: сами симуляторы — не
  двойник; архетипом двойника делает именно практика синхронизации симуляции с текущим
  состоянием реального объекта и использования результата для реальных решений. Источник:
  TechInformed, «The original twin», https://techinformed.com/the-original-twin/ ; также
  CARTIF blog, «From Apollo 13 to the Digital Building Twins»,
  https://blog.cartif.es/en/apollo-13-digital-twin/.
- **David Gelernter, 1991, книга «Mirror Worlds».** Предвосхитил более широкую концепцию
  «зеркального мира» — программной модели, отражающей какой-то кусок реальности и обновляемой
  потоками данных из неё, — за 11 лет до презентации Гривза. Источник: раздел History статьи
  Wikipedia «Digital twin» (https://en.wikipedia.org/wiki/Digital_twin), со ссылкой на
  первоисточник книги Gelernter 1991.
- **Городские прото-двойники 1990-х: Helsinki Arena 2000 (1996) и Digital City Kyoto (1998).**
  Ранние практические демонстрации городских 3D-моделей с интеграцией данных в реальном
  времени — предшественники современных city digital twins (см. направление «Города» в
  параллельном исследовании `04-cities.md`). Источник: там же, Wikipedia «Digital twin»,
  History.

### 2.4 — Хронологическая сводка (сведено из источников выше, с явными разночтениями)

| Год | Событие | Источник |
|---|---|---|
| 1970 | Apollo 13 — симуляторы NASA используются как архетип замкнутой петли «реальный объект ↔ модель» (термина ещё нет) | techinformed.com |
| 1991 | D. Gelernter, книга «Mirror Worlds» — концептуальный предшественник | Wikipedia «Digital twin» |
| 1996 | Helsinki Arena 2000 — ранний city-twin прототип | Wikipedia «Digital twin» |
| 1998 | Digital City Kyoto | Wikipedia «Digital twin» |
| 2002 | M. Grieves, University of Michigan, «Mirrored Spaces Model» — первая формальная 3-частная модель (без термина «digital twin») | Grieves & Vickers 2016/2017 whitepaper |
| 2005–2006 | Переименования модели Гривза (Mirrored Spaces Model → Information Mirroring Model); по одному вторичному источнику — здесь же относят первое именование концепции NASA | TechInformed; расхождение зафиксировано в §2.2 |
| 2010 | J. Vickers, NASA roadmap «Technology Area 12» — термин **«digital twin»** впервые закрепляется в документе NASA | verdict.co.uk; NASA roadmap (Piascik et al. 2010) |
| 2011 | Гривз впервые публично использует термин «Digital Twin» (приписывая авторство имени Викерсу) | Grieves & Vickers whitepaper |
| 2012 | Glaessgen & Stargel, AIAA — первая формальная академическая дефиниция для авиакосмоса | ntrs.nasa.gov/20120008178 |
| 2018 | Kritzinger et al. — таксономия model/shadow/twin | IFAC-PapersOnLine 51(11), DOI 10.1016/j.ifacol.2018.08.474 |

## 3. Как ИИ встраивается в цифровой двойник — три режима

Разделение намеренно сделано по признаку **роль ИИ в самой петле**, а не по индустрии (индустрии
разбирают параллельные исследования).

### Режим (а) — двойник без ИИ: чистая физика / детерминированная симуляция

Двойник в строгом смысле Kritzinger (двусторонняя петля) существует и работает **без единой
модели машинного обучения** — расчёт идёт по физическим уравнениям (CFD, FEA, многотельная
динамика), а не по обученной статистике.

- **Пример:** классическая авиастроительная усталостная модель Glaessgen & Stargel (2012,
  см. §2.2) — «ultra-high fidelity simulation» описывается как физическая модель фюзеляжа и
  нагрузок, интегрированная с данными о состоянии борта; в оригинальной формулировке 2012 года
  ИИ/ML не упоминается как компонент.
- **Пример:** большинство traditional CFD/FEA-based twins в тяжёлой промышленности (турбины,
  трубопроводы) — замкнутая петля есть (датчики → модель → управляющее воздействие), но сама
  модель детерминированная, не обучена на данных. Это — легитимный, полноценный цифровой
  двойник по Kritzinger, просто без ИИ. Курсовой тезис: **«двойник» и «ИИ» — не синонимы**, и
  для многих задач с хорошо понятной физикой это разделение — не недостаток, а правильный
  инженерный выбор (детерминированная модель предсказуема и верифицируема, обученная модель —
  не всегда).

### Режим (б) — ИИ как слой НАД двойником (двойник как тренировочная среда)

Двойник (часто физическая симуляция) используется как **безопасная песочница**, в которой
обучается модель (чаще всего reinforcement learning), а затем перенесённая политика
применяется к реальному объекту — паттерн **sim-to-real transfer**.

- **Пример:** «A digital twin-based sim-to-real transfer for deep reinforcement learning-enabled
  industrial robot grasping» — RL-политика захвата объекта обучена в цифровом двойнике-симуляции,
  перенесена на физического промышленного робота. Источник: ScienceDirect,
  https://www.sciencedirect.com/science/article/abs/pii/S0736584522000539.
- **Пример:** связка Soft Actor-Critic (RL) + Unity-based digital twin + ROS2 для real-time
  управления роботом-манипулятором в замкнутой петле обучения. Источник: arXiv 2403.13090,
  «Digital Twin-Driven Reinforcement Learning for Obstacle Avoidance in Robot Manipulators»,
  https://arxiv.org/pdf/2403.13090.
- Центральная инженерная проблема режима (б) — **reality gap** (разрыв между симуляцией и
  реальностью): политика, идеально работающая в двойнике, может давать сбой на реальном
  объекте, если физика двойника неточна. Основные техники компенсации — domain randomization,
  system identification, донастройка на реальных данных. Источник: обзор arXiv 2609.16705,
  «The Robot Data Factory», https://arxiv.org/pdf/2609.16705.

### Режим (в) — ИИ как часть самой петли двойника (soft sensors, предиктивные модели внутри)

ИИ-компонент встроен **внутрь замкнутой петли двойника** как постоянно работающий элемент —
не инструмент обучения на стороне, а часть того, что делает двойник двойником в реальном
времени.

- **Soft sensors / виртуальные датчики:** для узлов оборудования без физического датчика ИИ
  выводит («infers») состояние по коррелирующим параметрам (ток, цикл работы и т.п.) — то есть
  сам вход в петлю двойника частично синтезирован моделью, а не измерен напрямую.
  Примеры архитектур: «physics-enhanced graph neural networks for soft sensing in industrial
  IoT» и «physics-guided graph learning soft sensors for chemical processes» (обзор найден через
  агрегированные источники по Edge-AI predictive maintenance + digital twin, researchsquare.com,
  https://www.researchsquare.com/article/rs-10331025/latest.pdf).
- **Предиктивное обслуживание внутри петли:** цифровой двойник взаимодействует с edge-слоем в
  непрерывной петле обратной связи, используя ML для имитации паттернов деградации
  оборудования и динамической донастройки решений об обслуживании (а не просто вывода текущего
  состояния). Источник: та же работа (Edge-AI Predictive Maintenance Based on Industrial IoT
  and Digital Twin System).
- Концептуальная граница между (б) и (в): в (б) ИИ-модель готовится **офлайн** в двойнике и
  потом переносится в реальный объект отдельно; в (в) ИИ работает **онлайн, постоянно, как
  часть самой петли** — без ИИ-слоя петля двойника перестаёт функционировать (нет способа
  получить нужные входные данные или нужное предсказание).

## 4. Рыночный контекст 2026 — платформы

| Платформа | Поставщик | Физический twin / AI-слой |
|---|---|---|
| **Xcelerator + Digital Twin Composer** | Siemens | Исторически — физический/CAD/PLM twin (Teamcenter, Tecnomatix). В 2026 добавлен явный AI-слой: Digital Twin Composer (анонс CES 2026, доступен на Xcelerator Marketplace с середины 2026) объединяет twin-данные с NVIDIA Omniverse-симуляциями и промышленным AI; плюс 9 AI-копилотов по портфелю (Teamcenter, Polarion, Opcenter). Партнёрство с NVIDIA — «Industrial AI Operating System», пилотный полностью AI-driven завод в Эрлангене (Германия), заявленный старт — 2026. Источник: Siemens news room, https://news.siemens.com/en-us/siemens-unveils-technologies-to-accelerate-the-industrial-ai-revolution-at-ces-2026/ |
| **NVIDIA Omniverse** | NVIDIA | Платформа создана **AI-first**: real-time 3D на базе OpenUSD, явно объединяет simulation + AI + visualization + real-world data в одном пространстве. Не отдельный «физический» продукт — ИИ (включая AI-агентов, собирающих сцены по natural-language инструкциям) заложен в саму архитектуру. 2026: Omniverse DSX Blueprint — референсная архитектура для AI factory digital twin. Источник: NVIDIA blog, https://blogs.nvidia.com/blog/gtc-2026-virtual-worlds-physical-ai/ |
| **PTC ThingWorx** | PTC | IIoT-платформа, изначально twin/prototyping-first (альянс с ANSYS Twin Builder для симуляционных twins). AI-слой — встроенный модуль ThingWorx Analytics: ML-модели на данных с датчиков предсказывают отказы оборудования, поддерживают переход от reactive к condition-based maintenance. Источник: PTC blog, https://www.ptc.com/en/blogs/iiot/the-three-components-of-predictive-service ; engineering.com, https://www.engineering.com/thingworx-8-releases-manufacturing-apps-and-simulation-for-the-digital-twin/ |
| **AVEVA (CONNECT)** | AVEVA (Schneider Electric) | Единая платформа CONNECT как основа для twin-кейсов на весь жизненный цикл актива. Собственная формулировка AVEVA: «AI digital twin» = twin + AI, который анализирует операционные данные, предсказывает исходы и рекомендует действия в реальном времени — AI и аналитика явно называются «мозгом» двойника. 2026: совместная с NVIDIA lifecycle digital twin архитектура для gigawatt-scale AI factories/дата-центров. Источник: AVEVA, https://www.aveva.com/en/perspectives/blog/how-ai-is-innovating-the-digital-twin/ ; https://www.arcweb.com/blog/aveva-develops-lifecycle-digital-twin-architecture-gigawatt-scale-ai-factories-collaboration |
| **Bentley Systems iTwin** | Bentley | Инфраструктурный twin (мосты, дороги, ж/д, вода, энергетика) на базе BIM + reality capture + IoT. AI-слой добавлен отдельными модулями: AI-copilot (OpenSite+) для проектирования, AI/ML для anomaly detection в мониторинге активов, интеграция с NVIDIA Omniverse для AI-enhanced визуализации. Источник: Bentley, https://www.bentley.com/software/itwin-platform/ ; engineering.com, https://www.engineering.com/bentleys-year-in-infrastructure-2024-the-ai-paradigm-shift/ |

**Вывод по рынку 2026:** ни одна из пяти крупных платформ не остаётся «чисто физической» —
у всех есть заявленный AI-слой к 2026 году, но **степень встроенности разная**: у NVIDIA
Omniverse ИИ заложен в архитектуру с нуля (ближе к режиму (в) из §3), у Siemens/AVEVA/
Bentley/PTC AI-слой **надстроен** над изначально физическим/CAD/IoT-ядром (ближе к режиму (б),
местами (в) — например soft sensors в ThingWorx Analytics). Это полезно для курсового тезиса
«двойник не обязан включать ИИ, но рынок 2026 года систематически его туда добавляет,
независимо от того, нужен он для конкретной задачи или нет» — см. провал в §5.

## 5. Провал / ограничение: двойник без решения организационных проблем ≠ работающий twin

### 5.1 — Основной документированный кейс: GE Digital / Predix (2011–2018)

**Что произошло.** General Electric построила Predix — промышленную IoT/digital-twin
платформу, которая должна была конкурировать с AWS/Azure как универсальный слой для
digital twins во всех дивизионах GE (авиация, энергетика, здравоохранение, нефть и газ)
одновременно. GE инвестировала **более $4 млрд** (по одной оценке — свыше $7 млрд, включая
консалтинг, найм и обучение разработчиков) в платформу. К 2018 году адаптация продукта была
слабой, GE Digital терял деньги, компания списала миллиарды убытков и **продала бизнес
цифровых активов** (сообщения о найме инвестбанка для аукциона GE Digital появились
30 июля 2018).

**База/counterfactual (CLAUDE.md Baseline Mandate):** $4 млрд инвестиций vs **$0 возврата** —
GE «потеряла всё» вложенное, по формулировке источника; для сравнения — это сопоставимо по
масштабу с годовым R&D-бюджетом среднего крупного индустриального игрока, то есть не точечная
неудача проекта, а провал программного масштаба всей корпорации.

**Почему это релевантно именно оси «twin vs AI», не просто «провал IT-проекта»:** названные
источниками корневые причины — (1) GE не сделала adoption пользователей стратегическим
приоритетом, потратив почти всё на разработку платформы и почти ничего на то, чтобы реальные
инженеры могли ей воспользоваться; (2) вместо того, чтобы довести один сфокусированный twin
(например, предиктивное обслуживание авиадвигателей — область, которую GE реально понимала
глубоко), проверить его и масштабировать, GE одновременно строила универсальную облачную
платформу **и** пыталась обслужить авиацию, энергетику, здравоохранение и нефтегаз сразу.
Источник: meltingspot.io, «GE's $4B Predix failure: digital transformation lessons»,
https://meltingspot.io/en/blog/general-electric-predix-digital-transformation-failure-4-billion ;
подробности сделки — tbri.com, «Predix is looking for a new owner»,
https://tbri.com/blog/predix-is-looking-for-a-new-owner/ ; общий контекст —
Wikipedia «GE Digital» (https://en.wikipedia.org/wiki/GE_Digital) и
Wikipedia «Predix (software)» (https://en.wikipedia.org/wiki/Predix_(software)).

**Урок для курса:** это не провал «AI без двойника» и не провал «двойника без AI» в чистом
виде — это провал **масштаба и организационного фокуса**, который прямо связан с §1: Predix
во многих реализациях у клиентов оставался на уровне digital shadow (данные идут от датчиков
в платформу), не доходя до полноценной двусторонней петли, которая была бы нужна, чтобы
оправдать обещанную ценность «twin». Отсюда — прямой мостик к курсовому правилу
«Baseline/Counterfactual»: обещание «цифровой двойник» без названного физического объекта,
конкретной замкнутой петли и измеримого решения, которое она меняет — маркетинговый label,
не инженерный факт.

### 5.2 — Вторичная (не самостоятельно верифицированная) иллюстрация: дата-центр, отменённый twin

Отдельно встречается описание кейса (без названия конкретной компании) о попытке построить
digital twin для охлаждения дата-центра: проект требовал данных в реальном времени
одновременно от facility-инженерии (управление зданием) и IT (сеть и серверы) — команды не
унифицировали форматы данных до начала проекта; калибровка датчиков на трёх площадках заняла
~9 месяцев; к 14-му месяцу финансовое руководство уже не могло назвать ни одного конкретного
решения, которое twin реально улучшил, и проект был закрыт. Источник: kms-technology.com,
«Why Digital Twin Projects Fail And How to Fix the Data Layer»,
https://kms-technology.com/blog/why-digital-twin-projects-fail-and-how-to-fix-the-data-layer/.

**Явная оговорка по надёжности:** эта страница недоступна для прямого WebFetch (403), и кейс
не удалось перепроверить по второму независимому источнику — он может быть анонимизированным
композитным примером из блога вендора, а не единичным документированным случаем с названной
компанией. **Использовать только как иллюстрацию с явной пометкой «неподтверждённый пример
из вторичного источника»**, не как основной документированный провал — основной провал для
главы — GE Predix (§5.1), у которого есть прямое подтверждение в нескольких независимых
источниках (Wikipedia, несколько отраслевых разборов, деловая пресса 2018 года).

### 5.3 — Статистика «80% digital twin проектов не доходят до полного внедрения»

Встречается широко (напр. maccelerator.la, «Why 80% of Digital Twin Projects Fail»), но
**первоисточник статистики не определён надёжно** — несколько материалов приписывают цифру
Gartner, но прямой Gartner-отчёт с этой цифрой не найден; отдельно встречается утверждение
(также без прямой ссылки на конкретный отчёт), что «Gartner: более 60% digital twin проектов в
производстве не масштабируются дальше pilot». **Не использовать «80%» в главе/слайдах как
проверенный факт без отдельного фактчека первоисточника** — зафиксировано здесь как открытый
gap для `fact-checker`.

## Источники — сводный список

1. Kritzinger, W. et al. (2018). IFAC-PapersOnLine, 51(11), 1016–1022. DOI: 10.1016/j.ifacol.2018.08.474.
2. Grieves, M. & Vickers, J. (2016/2017). «Origins of the Digital Twin Concept». Florida Institute of Technology, 8: 3–20. (дата у разных агрегаторов указана по-разному — 2016 vs 2017)
3. NASA — Piascik, R., Vickers, J. et al. (2010). «Technology Area 12: Materials, Structures, Mechanical Systems, and Manufacturing Roadmap». NASA Office of Chief Technologist.
4. Glaessgen, E. & Stargel, D. (2012). «The Digital Twin Paradigm for Future NASA and U.S. Air Force Vehicles». 53rd AIAA/ASME/ASCE/AHS/ASC SDM Conference. https://ntrs.nasa.gov/api/citations/20120008178/downloads/20120008178.pdf
5. Wikipedia, «Digital twin» — https://en.wikipedia.org/wiki/Digital_twin (раздел History — Gelernter 1991, Helsinki Arena 2000, Digital City Kyoto)
6. TechInformed, «The original twin» — https://techinformed.com/the-original-twin/
7. CARTIF blog, «From Apollo 13 to the Digital Building Twins» — https://blog.cartif.es/en/apollo-13-digital-twin/
8. ScienceDirect — «A digital twin-based sim-to-real transfer for deep reinforcement learning-enabled industrial robot grasping» — https://www.sciencedirect.com/science/article/abs/pii/S0736584522000539
9. arXiv 2403.13090 — «Digital Twin-Driven Reinforcement Learning for Obstacle Avoidance in Robot Manipulators» — https://arxiv.org/pdf/2403.13090
10. arXiv 2609.16705 — «The Robot Data Factory» — https://arxiv.org/pdf/2609.16705
11. ResearchSquare — «Edge-AI Predictive Maintenance Based on Industrial IoT and Digital Twin System» — https://www.researchsquare.com/article/rs-10331025/latest.pdf
12. Siemens Newsroom (CES 2026) — https://news.siemens.com/en-us/siemens-unveils-technologies-to-accelerate-the-industrial-ai-revolution-at-ces-2026/
13. NVIDIA Blog (GTC 2026) — https://blogs.nvidia.com/blog/gtc-2026-virtual-worlds-physical-ai/
14. PTC Blog — https://www.ptc.com/en/blogs/iiot/the-three-components-of-predictive-service ; engineering.com ThingWorx — https://www.engineering.com/thingworx-8-releases-manufacturing-apps-and-simulation-for-the-digital-twin/
15. AVEVA — https://www.aveva.com/en/perspectives/blog/how-ai-is-innovating-the-digital-twin/ ; ARC Web — https://www.arcweb.com/blog/aveva-develops-lifecycle-digital-twin-architecture-gigawatt-scale-ai-factories-collaboration
16. Bentley Systems — https://www.bentley.com/software/itwin-platform/ ; engineering.com — https://www.engineering.com/bentleys-year-in-infrastructure-2024-the-ai-paradigm-shift/
17. meltingspot.io — «GE's $4B Predix failure» — https://meltingspot.io/en/blog/general-electric-predix-digital-transformation-failure-4-billion
18. tbri.com — «Predix is looking for a new owner» — https://tbri.com/blog/predix-is-looking-for-a-new-owner/
19. Wikipedia — «GE Digital» (https://en.wikipedia.org/wiki/GE_Digital), «Predix (software)» (https://en.wikipedia.org/wiki/Predix_(software))
20. kms-technology.com — «Why Digital Twin Projects Fail And How to Fix the Data Layer» — https://kms-technology.com/blog/why-digital-twin-projects-fail-and-how-to-fix-the-data-layer/ (⚠ недоступен для прямой проверки, см. §5.2)
21. maccelerator.la — «Why 80% of Digital Twin Projects Fail» — https://maccelerator.la/en/blog/startup-strategy/digital-twin-implementation-for-industrial-companies/ (⚠ первоисточник статистики не подтверждён, см. §5.3)

## Что НЕ удалось проверить напрямую (открытые gaps для fact-checker)

- Первоисточник whitepaper Grieves & Vickers «Origins of the Digital Twin Concept» недоступен
  напрямую (researchgate отдаёт 403) — все цитаты восстановлены через вторичные обзоры и
  Wikipedia; год публикации расходится (2016 vs 2017) в разных библиографических записях.
- Расхождение в датировке «когда именно термин закрепился» — 2005 vs 2010 в разных вторичных
  источниках (см. §2.2) — не разрешено, зафиксировано как есть.
- Кейс «дата-центр, отменённый twin» (§5.2) — не подтверждён вторым независимым источником,
  страница недоступна для WebFetch; использовать только с явной пометкой неопределённости.
- Статистика «80% digital twin проектов проваливаются» (§5.3) — первоисточник (предположительно
  Gartner) не найден в проверяемом виде; не использовать как факт без отдельного фактчека.
