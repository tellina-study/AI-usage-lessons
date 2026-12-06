---
lecture: 13
title: "ИИ в логистике и транспорте — Часть 3"
parts_of: "chapter.md"
part: 3
---

# Глава 13. ИИ в логистике и транспорте — Часть 3

> **Многочастная структура.** Это часть 3 главы 13. Часть 1 — `chapter.md` (введение + §0 + §1 + §2). Часть 2 — `chapter-part2.md` (§3 + §4). Эта часть содержит §5 (замыкание + мост к Лекции 14) и Источники.

## Оглавление (Часть 3)

- [§5. Замыкание + мост к Лекции 14](#5-замыкание--мост-к-лекции-14)
  - [§5.0. Счёт сквозной линии: семнадцать из тридцати одного без базы](#50-счёт-сквозной-линии-семнадцать-из-тридцати-одного-без-базы)
  - [§5.1. Семь критериев «когда ИИ плохая идея в логистике» — краткий свод](#51-семь-критериев-когда-ии-плохая-идея-в-логистике--краткий-свод)
  - [§5.2. Карьерный угол: где работа инженера логистики и транспорта](#52-карьерный-угол-где-работа-инженера-логистики-и-транспорта)
  - [§5.3. Список для чтения: что прочесть после главы](#53-список-для-чтения-что-прочесть-после-главы)
  - [§5.4. Урок инженерного смирения: Cruise и Waymo](#54-урок-инженерного-смирения-cruise-и-waymo)
  - [§5.5. Мост к Лекции 14: что переносится, что — нет](#55-мост-к-лекции-14-что-переносится-что--нет)
  - [§5.6. Заключительная мысль](#56-заключительная-мысль)
  - [§5.7. Самопроверка по главе целиком](#57-самопроверка-по-главе-целиком)
- [Источники](#источники)

## §5. Замыкание + мост к Лекции 14

### §5.0. Счёт сквозной линии: семнадцать из тридцати одного без базы

<!-- for-slide-s46 -->

Прежде чем переходить к краткому своду семи критериев, стоит закрыть один счёт, который эта глава вела на протяжении всех четырёх разделов, не называя его явно до сих пор.

Реестр разборов этой главы (`rework/REESTR-RAZBOROV.md`) содержит **тридцать один случай** с хотя бы одним измеримым утверждением — числом эффекта, объёма, экономии. У **семнадцати из тридцати одного** такое измеримое утверждение приведено **без базы в той же единице измерения** — без числа, с которым его можно напрямую сопоставить.

Примеры повторяются по всей главе. Symbotic заявляет портфель заказов свыше пяти миллиардов долларов (§1.2) — но стоимость традиционного центра обработки заказов сравнимой мощности в той же валюте нигде не названа в источниках. UPS ORION экономит триста-четыреста миллионов долларов в год (§2.5) — но базовая линия маршрутизации до внедрения ORION, то есть во сколько обходилась ручная или более ранняя автоматизированная маршрутизация, публично не раскрыта. Waymo растёт в десять раз за девятнадцать месяцев (§3.2) — но экономика классической таксомоторной диспетчеризации на то же число поездок рядом не посчитана.

Три оговорки важны, чтобы это число не читалось как обвинение конкретным компаниям. Первая — отсутствие базы является **свойством жанра** публикаций поставщиков и прессы, не браком отдельных недобросовестных авторов: индустрия обычно публикует эффект и почти никогда — цену получения этого эффекта. Вторая — там, где классический режим действительно посчитан в одной единице измерения с моделью (UPS ORION — редкое исключение именно потому, что OR-база считается явно, см. §2.5), разбор читается яснее и вызывает меньше сомнений. Третья, и её стоит сказать прямо: материал этой главы прошёл через тот же счёт, которым он сам оценивает чужие разборы, и находка не щадит собственные примеры главы.

Чего это число не означает: оно не делает семнадцать случаев ложными утверждениями. Оно означает, что по этим случаям нельзя оценить **размер** эффекта, даже приняв на веру сам факт существования эффекта.

Рядом с этим счётом стоит другой, открывавший главу во Введении и в §0.1 — тройной разрыв в размере парка между уровнями лестницы: парк складских роботов (миллион единиц), парк Aurora на магистрали (свыше двадцати единиц на конец III квартала 2026 года), парк Waymo в городе (3 791 единица по подаче в NHTSA от 6 мая 2026 года) — разброс на пять порядков, объяснённый структурой среды, а не датой выхода технологии на рынок. Эти два счёта не конкурируют: один — про разрыв между уровнями лестницы, другой — про дисциплину чисел внутри каждого уровня. Оба складываются в одну практическую формулу, которая должна стать инженерной привычкой при чтении любого разбора применения ИИ в логистике: **у каждой цифры нужно спросить базу, знаменатель и в какой валюте считали**.

### §5.1. Семь критериев «когда ИИ плохая идея в логистике» — краткий свод

<!-- for-slide-s44 -->

В конце главы выкристаллизуем семь практических критериев, по которым инженер может в первые тридцать секунд разговора с поставщиком отличить **разумное предложение на ИИ** от **маркетингового пустословия**. Эти семь критериев — суть всей главы в компактной форме.

**Критерий первый. Среда контролируемая?** Если да — ИИ применим на уровне 1 (склад, порт, рельсы). Если нет — переходить к остальным критериям. Это **главный предсказатель**, и он работает быстрее и надёжнее остальных. Признак: контролируемые условия, известная геометрия, отсутствие пешеходов, известный каталог артикулов. Противопризнак: городская улица, погода, неожиданные ситуации.

**Критерий второй. Задача — чётко поставленная оптимизация?** Если да — **операционные исследования (OR) лучше, чем машинное обучение и обучение с подкреплением**. UPS ORION, управление доходностью в авиации, составление графиков транспорта — это всё **OR**, и Google OR-Tools открыт и бесплатен как базовая линия для сравнения. Если поставщик не может предоставить сравнение с OR-базовой линией — настаивайте.

**Критерий третий. Профиль спроса стационарный?** Если да — **EOQ, страховой запас и ABC-анализ лучше, чем машинное обучение** для большинства артикулов. Аудит-вопрос: какой процент артикулов реально требует машинного обучения вместо классических формул?

**Критерий четвёртый. Критично к безопасности и с регуляторным аудитом?** Если да — **нужны жёсткие правила и человек в петле**. Чёрный ящик машинного обучения не работает в авиации, фарме, медицине, атомной энергетике. Это **жёсткий регуляторный факт**, не предмет спора.

**Критерий пятый. Событие внутри обучающего распределения?** Если да — машинное обучение работает. Если нет (чёрный лебедь — геополитика, пандемия, забастовка в порту) — **человек-диспетчер + сценарное планирование**. Хуситы 2024, Суэц 2021, COVID 2020 — три урока за пять лет.

**Критерий шестой. Послужной список в промышленной эксплуатации шесть месяцев и больше?** Если да — продукт обоснован. Если нет — **риск пилот-чистилища**. Девяносто пять процентов GenAI-пилотов не доходят до промышленной эксплуатации (MIT Sloan 2025). Поставщик без полугода послужного списка до промышленной эксплуатации не дошёл, и вложение в него несёт значительно больший риск.

**Критерий седьмой. Базовая линия и контрфактуальное сравнение явно сформулированы?** Если поставщик не может назвать конкретную базовую линию и явное контрфактуальное сравнение — заявленный «ИИ экономит +25%» бессмысленен. Это **сигнал «покупатель, будь начеку»**.

Эти семь критериев — **быстрый инженерный тест**, который проводится в любой переговорной с поставщиком, не теоретическая модель на пять минут изложения. У каждого критерия есть конкретный ответ «да» или «нет», и в каждом случае есть **защитимая альтернатива**: OR, EOQ, сценарное планирование, жёсткие правила, человек в петле — или просто отказ от вложения.

### §5.2. Карьерный угол: где работа инженера логистики и транспорта

<!-- for-slide: без слайда-аналога после пересборки деки #363 (orphan, sync 2026-12) -->

Где строить карьеру в 2026 году инженеру, у которого сходятся ИИ, логистика и транспорт? Обрисую ландшафт коротко, без рекомендаций конкретных работодателей.

**В России** ландшафт включает несколько категорий компаний:

- **Производители грузового и пассажирского транспорта с автономным направлением.** КамАЗ (автономный КамАЗ-54901 с Cognitive Pilot стеком), несколько других автозаводов с пилотными программами.
- **Технологические компании с автономным стеком.** Cognitive Pilot (отделение Cognitive Technologies, специализация на восприятии для особых рабочих сред — агросектор, магистральный транспорт), Yandex SDG до санкционного раздела 2024 года и её выделенная Avride под голландской головной компанией для операций вне России.
- **Логистические компании со своей разработкой машинного обучения.** Сбер (включая Сберлогистику), Wildberries (распределительные центры и последняя миля), «Деловые Линии» (классификация грузов и оптимизация маршрутов), Pony Express, СДЭК. Публичных производственных показателей у этих компаний немного, но внедряют они активно.
- **Военно-космические и оборонные интеграторы** с технологиями автономности двойного назначения. Подробнее об оборонном контуре — в Лекции 9; в логистике они занимаются доставкой груза в труднодоступные зоны, военно-транспортной авиацией, специальными перевозками. Такие организации требуют особого допуска и обычно не ведут публичного найма.

**В мире** ландшафт значительно шире:

- **Выжившие в беспилотном транспорте:** Waymo (Alphabet), Aurora Innovation, Mobileye (дочерняя компания Intel), Apollo Go (Baidu), Pony.ai, WeRide, Tesla — с оговорками про ставку на одни камеры. Также Wayve (британское сквозное обучение), Plus.ai (поднадзорный L2+/L3), Kodiak (оборонное и коммерческое направление вместе).
- **Складская роботизация.** Symbotic, Amazon Robotics (внутренний), Locus Robotics, GreyOrange, Geek+, плюс партнёры по внедрению (Honeywell Intelligrated, KION Dematic, Vanderlande, Knapp).
- **Последняя миля.** Starship Technologies, Coco Robotics, Zipline, Nuro (разворот в лицензирование), Wing (Alphabet), Manna (Ирландия), Serve Robotics (США).
- **Поставщики программ для операционных исследований.** Gurobi Optimization, IBM ILOG CPLEX, Google (OR-Tools), Coupa (цепочки поставок), Flexport (электронный экспедитор), C.H. Robinson, Convoy (распущена в 2023 году, активы куплены Flexport).
- **Телематика и облачные платформы.** Samsara, project44, FourKites, FreightWaves, Loadsmart.

**Образовательная подготовка.** Технические университеты широкого профиля готовят инженеров со сходящимися навыками: системы управления, машинное обучение, операционные исследования, встраиваемые системы. **Профильные кафедры в области инфокоммуникаций и транспортных систем** обычно дают сильную базу по сетям + транспортной логистике. **Военно-космические академии** готовят инженеров по технологиям автономности двойного назначения: планирование задания, принятие решений в реальном времени при жёстких ограничениях на задержку, формальная верификация под регуляторным давлением. Эти навыки переносятся в гражданский сегмент через интеграторов двойного назначения. Магистерские программы по ИИ и работе с данными в профильных технических университетах России и мира — путь продолжения обучения для инженера логистики с базовой инженерной подготовкой.

**Ключевые навыки для инженера логистики и транспорта 2026 года.** Я перечислю набор, который **не зависит** от конкретного работодателя:

- **Основы операционных исследований** — линейное и целочисленное программирование, метод ветвей и границ, экономические эвристики, имитация отжига, поиск с запретами. Google OR-Tools — как минимум практический инструмент.
- **Основы машинного обучения** — обучение с учителем, основные архитектуры (свёрточные сети для восприятия, трансформеры для последовательностей, графовые сети для задач на графах), понимание сдвига распределения.
- **Слияние данных разных сенсоров** — лидар, камеры, радар, классические фильтр Калмана и фильтр частиц, понимание компромисса между типами сенсоров.
- **Регуляторный ландшафт** — SAE J3016, NHTSA SGO, ICAO Annex 10, IMO MASS, FAA Part 107, EU AI Act, российский экспериментальный правовой режим. Умение читать нормативные документы и говорить с регулятором.
- **Инженерия обоснования безопасности** — формальное обоснование безопасности, ISO 26262, ISO 21448 (SOTIF, Safety of the Intended Functionality — безопасность предусмотренной функциональности), Responsibility-Sensitive Safety (RSS) от Mobileye, методика отчёта Waymo о безопасности.
- **Критическое суждение.** Это самый важный навык, и весь курс — про это. Умение задать поставщику правильный вопрос, отличить демонстрацию от промышленной эксплуатации, распознать признаки «покупатель, будь начеку».

### §5.3. Список для чтения: что прочесть после главы

<!-- for-slide: без слайда-аналога после пересборки деки #363 (orphan, sync 2026-12) -->

Вот список из десяти источников, выстроенный по приоритету для инженера, который серьёзно интересуется ИИ в логистике и транспорте. Это **не исчерпывающий список**, и каждый источник имеет известные ограничения, но они **формируют базовый кругозор**.

**Высший приоритет — обязательное чтение для каждого инженера-логистика:**

1. **Stefan Seltz-Axmacher. «The end of Starsky Robotics» (Medium, март 2020).** Личное эссе основателя обанкротившегося стартапа автономных грузоперевозок. Точно объясняет разрыв между симуляцией и реальностью, разрыв между деньгами и прогрессом, переобещания контролируемого машинного обучения. **Предсказал в марте 2020 года всё, что произошло с Argo, Embark, TuSimple в 2022–2024 годах.**
2. **NTSB Highway Accident Report HAR-19/03.** Официальный отчёт о гибели человека в Uber Tempe в 2018 году. Защитимый источник: голос регулятора, не блогера. Показывает, как регулятор разбирает инциденты с беспилотниками.
3. **Waymo Safety Report 2025.** Самое подробное публичное обоснование безопасности для роботакси уровня L4. Показывает частоту аварий на миллион миль, разбор краевых случаев, дисциплину ODD.

**Второй приоритет — для развития картины индустрии:**

4. **ATA Driver Shortage Report (2024).** Базовая статистика дефицита водителей в США, структурные причины и прогноз на десятилетие. Отсюда понятно, почему беспилотник эту проблему не решает.
5. **Aurora Innovation press kit (май 2025).** Разбор запуска первых коммерческих беспилотных грузоперевозок уровня L4: подход «ползти — идти — бежать», стратегия расширения ODD, финансовая опора.
6. **CNBC «How Ford and VW's multibillion-dollar self-driving car project failed» (март 2023).** Полный разбор закрытия Argo AI: структурные причины, отношения автопроизводителя и инвестора, цена потери команды.
7. **Отчёт Goldman Sachs о китайском роботакси (2025).** Прогноз китайского рынка на 2035 год, ландшафт Apollo Go, Pony.ai и WeRide.

**Третий приоритет — фундамент OR и классические инструменты:**

8. **Bertsimas, Tsitsiklis. «Introduction to Linear Optimization» (классический учебник).** Базовый учебник по операционным исследованиям. Глава о VRP обязательна, чтобы понять, почему для чётко поставленной маршрутизации OR лучше обучения с подкреплением.
9. **Разбор UPS ORION от INFORMS.** Полная история того, как UPS внедрила маршрутизацию на операционных исследованиях и вышла на экономию 300–400 миллионов долларов в год без глубокого обучения.
10. **Hopp, Spearman. «Factory Physics» (классический учебник).** Книга не про логистику, но в ней есть глава о «точно-в-срок» против «на всякий случай» и основы страхового запаса. Помогает понять, почему «точно-в-срок» хрупко при чёрных лебедях.

**Дополнительные источники для специфических интересов:**

- Описание модели Responsibility-Sensitive Safety (RSS) от Mobileye.
- ICAO Annex 10 (регулирование воздушного движения).
- Статья «List of Tesla Autopilot crashes» в «Википедии» — постоянно обновляется, со ссылками на источники.
- Исследовательский портал J.P. Morgan по цепочкам поставок — для дальнейших обновлений по Красному морю и другим чёрным лебедям.

### §5.4. Урок инженерного смирения: Cruise и Waymo

<!-- for-slide-s47 -->

Перед мостом к Лекции 14 — один заключительный урок. Он формулируется через сравнение Cruise и Waymo, которое было исходной рамкой главы.

Cruise и Waymo использовали **сравнимые технологические стеки**. У обоих были лидар, камеры, радар, карта высокой точности и резерв из удалённых операторов. Оба работали в Сан-Франциско. Оба прошли регуляторную процедуру управления транспортных средств Калифорнии. Оба имели доступ к **практически бесконечному капиталу** материнской корпорации (GM и Alphabet соответственно).

И тем не менее: **Cruise сожгла десять миллиардов и закрылась**. Waymo продолжает рост и делает пятьсот тысяч поездок в неделю. **Различие — в дисциплине ODD и в отношениях с регулятором**.

Cruise попыталась масштабироваться в Сан-Франциско быстрее, чем позволяла проверка ODD, не была до конца прозрачна с регулятором после инцидента октября 2023 года, и доверие было нарушено. После нарушения доверия — независимо от качества технологии — программа не могла продолжаться, потому что регулятор не разрешал.

Waymo масштабируется медленно и методично, город «солнечного пояса» за городом, с явной проверкой каждого нового района перед открытием для коммерческой эксплуатации и с публичной отчётностью о безопасности. Это **дисциплинированная стратегия**, и она победила в долгосрочной перспективе.

**Урок инженерного смирения.** Беспилотный транспорт — это дисциплина, не самоуверенность. Выживают те, кто уважает среду, держится узкого ODD, не переобещает и выстраивает доверие с регулятором перед каждым расширением. Cruise и Waymo показывают, что разницу между выжившим и обанкротившимся чаще всего делает подход.

Это универсальный урок инженерии, не только для беспилотников. Любая сложная инженерная система — авиация, медицинское оборудование, атомная энергетика, химическое производство, а теперь и беспилотный транспорт — требует одного и того же: дисциплина ODD, прозрачность с регулятором, безоговорочный приоритет безопасности над скоростью масштабирования. Это дисциплина инженерного смирения, и она — главный навык, который инженер ИИ в транспорте должен освоить.

### §5.5. Мост к Лекции 14: что переносится, что — нет

<!-- for-slide-s47 -->

Следующая лекция переходит из физического мира в сетевой: телекоммуникации, сетевая инфраструктура, кибербезопасность. Это **другая среда** — сетевая вместо физической, — и поэтому многие конкретные инструменты, нормативные рамки и паттерны отказа будут другими. У сетевой среды своё устройство, и Лекция 14 раскроет его на собственных основаниях, не как «продолжение» нашей лестницы.

Что **переносится** — **вопросы критического суждения** (таксономия среды не переносится: у сетевой среды своё устройство, которое Лекция 14 раскроет на собственных основаниях):

- Где машинное обучение работает внутри своего распределения и где слепнет за его пределами?
- Где операционные исследования, классические алгоритмы и жёсткие правила остаются правильным выбором?
- Где человек в петле обязателен, а где допустима полная автоматизация?
- Как отличить демонстрацию от системы, доказанной в промышленной эксплуатации? По каким критериям — базовая линия, контрфактуальное сравнение, знаменатель?
- Когда ИИ — неподходящий инструмент, а подходящий лежит в политике, в инженерии или в классическом методе?

Эти **пять вопросов** — главное, что уносится с сегодняшней лекции, и они будут работать и завтра. Что **не переносится**: конкретный список инструментов (у Waymo, Aurora и Symbotic нет сетевых аналогов), конкретные нормативные рамки (NHTSA, FAA и IMO — не регулирование кибербезопасности) и конкретные паттерны отказа (инцидент с протаскиванием у Cruise — не утечка данных).

Лекция 14 покажет, как эти пять вопросов приспосабливаются к сетевой области. Слушая её, держите настоящую лекцию как опорную точку по физической логистике и прикладывайте те же критерии к новому материалу, не считая, что выводы переносятся механически.

### §5.6. Заключительная мысль

<!-- for-slide-s47 -->

Главу об ИИ в логистике и транспорте можно свести к одному предложению: **успех ИИ в этой области предсказывает структурированность среды — не амбиция стека и не объём капитала**.

В контролируемой среде (склад, порт) ИИ работает зрело, отдача измеряется, развёртывания массовые. В полуструктурированной (магистраль) — первые коммерческие операции 2025 года, рост медленный, выжившие компании немногочисленны. В городе — Waymo выжил, Cruise разорилась, Tesla только начинает; разница — в дисциплине ODD. В последней миле — узкие ниши, не общее решение. В чёрном лебеде — ИИ слеп по определению, и инструменты лежат в плоскости операционных исследований, сценарного планирования, классических формул и человека в петле.

Семь критериев «когда ИИ плохая идея в логистике» — это **набор инструментов** для критической оценки любого ИИ-предложения в этой области. Каждый критерий имеет конкретный ответ «да или нет», и в каждом случае есть защитимая альтернатива. Это **инструментарий инженерного критического суждения**, и его освоение — главная цель главы и одна из главных целей курса в целом.

В следующей лекции мы переходим в другую среду — сетевую. Конкретные инструменты будут другими; критическое суждение — тот же навык. Среда меняется, навык критического суждения — нет.

### §5.7. Самопроверка по главе целиком

<!-- for-slide: без слайда-аналога после пересборки деки #363 (orphan, sync 2026-12) -->

Финальный блок самопроверки на сквозное понимание главы. Эти вопросы проверяют **структурную ось** — лестницу среды — и **аналитический инструментарий** — семь критериев, — а не отдельные частные факты из разделов 1–4. Если связного ответа на все пять нет, стоит вернуться к разделам, на которые они опираются, прежде чем идти к Лекции 14.

1. **Лестница среды как главный предиктор.** Сформулируйте, **почему уровень структурированности среды** предсказывает успех ИИ сильнее в транспорте и логистике, чем (a) уровень SAE J3016, (b) объём венчурного капитала, привлечённого компанией, (c) количество лет разработки. Приведите по одному примеру **обанкротившейся компании с большим капиталом**, **обанкротившейся компании с долгой разработкой**, и **выжившей компании с дисциплиной среды**.

2. **Cruise vs Waymo — структурное сравнение.** Сравните Cruise и Waymo **по четырём структурным факторам**: (a) подход к ODD-дисциплине, (b) отношения с регулятором, (c) тип материнского капитала — терпеливый против квартального, (d) несовпадение культур производителя техники и программного стартапа. Какие три из этих факторов важнее остальных для предсказания выживания, и почему?

3. **Чёрные лебеди 2020–2024 годов и провал прогноза спроса на машинном обучении.** Назовите **три «чёрных лебедя»** этого периода из главы (Ever Given 2021, COVID 2020, хуситы 2024, дефицит дальнобойщиков как «не-лебедь») и для каждого объясните, **почему прогноз спроса на машинном обучении не сработал** и **какой класс инструментов** оказался правильным: диспетчеры-люди, сценарное планирование в духе Shell, классические операционные исследования, EOQ со страховым запасом.

4. **Семь критериев на реальном случае.** Примените семь критериев из §5.1 и §4.5 к **учебному случаю российского оператора 3PL**, который рассматривает закупку ИИ-системы маршрутизации для парка из ста пятидесяти грузовиков на маршруте Москва–Казань. По каждому критерию — (1) среда, (2) чёткая постановка оптимизации, (3) стационарный спрос, (4) критичность к безопасности, (5) попадание события в обучающее распределение, (6) промышленный послужной список, (7) базовая линия — сформулируйте конкретный вопрос поставщику. Какой альтернативный инструментарий вы порекомендовали бы руководству **вместо машинного обучения**, и почему?

5. **Проверка против подтверждения собственной догадки — на Tesla Robotaxi.** Tesla Robotaxi в Остине: 15 ДТП по подачам в NHTSA при 3,1 миллиона миль за период 22 января — 18 октября 2026 года (отчёт о безопасности от 21 октября). Сформулируйте **методологически корректное сравнение** этой статистики с Waymo (271,3 миллиона миль без водителя по июнь 2026 года по собственной странице воздействия; свыше 300 миллионов полностью автономных миль на 28 октября 2026 года со слов Сундара Пичаи). Порог статистической мощности по ДТП с травмами — около миллиона миль в группе — Tesla уже перешла, так что отговорка «выборка мала» не работает. Почему **категорическое суждение** в любую сторону всё равно некорректно? Разберите отдельно четыре препятствия: наблюдатель безопасности в салоне, отсутствие месячного знаменателя, вымаранные описания инцидентов и — главное — несовпадение единиц измерения (у Tesla их три, у Waymo с Alphabet две, ни одна пара не совпадает). Отдельным пунктом объясните, почему довод «парк Tesla в триста раз меньше» на декабрь 2026 года не работает **ни в какой огласовке**, и почему реестр автономных машин штата Техас (1 958 машин за Tesla на 3 декабря 2026 года) не является ответом на вопрос о размере парка.

## Источники

> Источники сгруппированы по категориям. Каждая ссылка реально findable в открытых источниках на момент написания главы (май 2026). Для volatile-цифр и адресов рекомендуется `[VFY-day-of]` re-check на дату использования.

### Регулятивные и государственные документы

1. **NHTSA Standing General Order on Crash Reporting** (2021, обновлено 2024–2026). National Highway Traffic Safety Administration. Mandate сообщения о всех ADAS L2+ и AV L3+ авариях. https://www.nhtsa.gov/laws-regulations/standing-general-order-crash-reporting
2. **NTSB Highway Accident Report HAR-19/03.** Uber Tempe 2018 fatal pedestrian crash investigation. National Transportation Safety Board. https://www.ntsb.gov/investigations/AccidentReports/Reports/HAR1903.pdf
3. **SAE J3016 (2021 edition).** «Taxonomy and Definitions for Terms Related to Driving Automation Systems for On-Road Motor Vehicles.» SAE International.
4. **FAA Part 107.** Small UAS (drone) commercial operations regulations. Federal Aviation Administration.
5. **ICAO Annex 10.** International Civil Aviation Organization — Aeronautical Telecommunications regulatory framework.
6. **IMO Maritime Autonomous Surface Ships (MASS) regulatory framework.** International Maritime Organization phased regulatory development for autonomous shipping, 2018–2026.
7. **EU AI Act (2024).** European Union Regulation on Artificial Intelligence. High-risk category coverage AV applications.
8. **Russian Federation ЭПР (Экспериментальный правовой режим).** Постановление Правительства РФ о пилотной эксплуатации беспилотного транспорта на федеральных трассах.
9. **NHTSA EA22002 investigation documents.** Engineering Analysis on Tesla Autopilot foreseeable misuse and Emergency Vehicle incidents. https://static.nhtsa.gov/odi/inv/2022/INCR-EA22002-14496.pdf
10. **NHTSA PE21-020.** Preliminary Evaluation Tesla Autopilot stationary emergency vehicles (August 2021).
11. **FMCSA exemptions** для AV-trucking pilots, 2017–2026 (Aurora, Embark, TuSimple, Plus.ai).
12. **California DMV AV testing and развёртывание regulations.** Section 38750-38755 of California Vehicle Code.
13. **California DMV Cruise suspension order** (October 24, 2023). Public regulatory document citing «misrepresentation».
14. **BMVI L4-Verordnung** (Germany). Federal regulation for L4 vehicles on approved routes.
15. **KBA approval framework** (Germany). Federal Motor Transport Authority for Mercedes Drive Pilot и Mobileye Chauffeur.

### SEC и регулятивные filings

16. **Cruise / GM impairment disclosure Q4 2024 10-K.** General Motors Form 10-K, Cruise segment financial reporting.
17. **TuSimple SEC delisting filings (January-February 2024).** SEC EDGAR.
18. **Embark Technology Mar 2023 bankruptcy filings.** US Bankruptcy Court filings; SEC closure documentation.
19. **Ford Q3 2022 10-Q.** Argo AI impairment disclosure ($2.7B non-cash impairment).
20. **Volkswagen Group annual report 2022.** Argo AI write-down disclosure.
21. **Symbotic Inc. 10-K FY2024.** Symbotic Walmart contract details, financial reporting. SEC EDGAR.
22. **Aurora Innovation Inc. 10-Q May 2025.** Driverless commercial launch disclosure, cash position. SEC EDGAR.
23. **Pony.ai Holding Inc. 6-K filings (2024–2026).** Unit economics disclosure: первый положительный per-machine operating profit в Гуанчжоу (ноябрь 2025 — **первый город**), затем повторение в Шэньчжэне (февраль 2026 — **второй город**, 338 RMB daily net income per vehicle). SEC EDGAR. См. также CnEVPost / Gasgoo / ChinaEVHome coverage о хронологии Guangzhou-first.
24. **WeRide Inc. 6-K Q3 2025.** Robotaxi revenue 35.3M yuan growth +761% YoY. SEC EDGAR.
25. **Mobileye Global Inc. 10-K FY2024.** Intel subsidiary, SuperVision развёртывание metrics, Chauffeur roadmap.
26. **Tesla Inc. 10-Q quarterly filings (2024–2025).** Autopilot/FSD revenue, fleet metrics.
27. **SEC TuSimple Schedule 13D** (November 2024). Asset transfer disclosure to Chinese entities. https://www.sec.gov/Archives/edgar/data/0001823593/000092189524002952/ex991to13d14283002_112724.pdf
28. **Wayve Series C/D announcement disclosures** (May 2024, February 2026).

### Корпоративные документы и press releases

29. **Waymo Safety Report 2025.** Annual public формальное обоснование безопасности document. https://waymo.com/safety/
30. **Waymo geographic expansion press releases 2024–2026.** Austin, Atlanta, Miami, Dallas, Houston, San Antonio, Orlando launch announcements.
31. **Aurora Innovation press release May 2025.** Dallas-Houston commercial driverless launch.
32. **Aurora Innovation crawl-walk-run technical white paper** (2024).
33. **Mobileye Chauffeur announcement** (2024–2025) для Polestar 4 и премиальных европейских OEM.
34. **Mobileye REM (Road Experience Management) white paper.** Crowdsourced HD-map methodology.
35. **Cruise October 2023 incident disclosure documents.** Initial communication к California DMV (partial footage); subsequent full disclosure under regulator pressure.
36. **GM Mary Barra Cruise exit statement** (December 10–11, 2024). Corporate communication.
37. **Apollo Go quarterly operating reports (Baidu).** 240M autonomous km global, 17M cumulative orders.
38. **КамАЗ-54901 М-11 развёртывание press release** (June 14, 2023 ПМЭФ).
39. **Cognitive Pilot company materials.** Stack architecture, Agro Pilot heritage, M-11 commercial pilot.
40. **Cognitive Pilot Agro reporting (2024).** 590 000 тонн зерновых с >130 000 гектаров.
41. **Pony.ai Robotaxi operating disclosure** — Guangzhou (November 2025, **first city** с per-machine operating profit) + Shenzhen (February 2026, **second city**).
42. **WeRide Nasdaq IPO prospectus** (2024).
43. **Symbotic-Walmart contract expansion press** (January 2025). 400 APD multi-year, backlog +$5B.
44. **Amazon Robotics fulfillment center metrics** (cumulative robots in network annual updates).
45. **Locus Robotics 5B+ picks announcement** (2024).
46. **ABB Marine cargo automation white papers.**
47. **Konecranes container terminal automation case studies.**
48. **ZPMC (Shanghai Zhenhua Heavy Industries) port automation customer references.**
49. **KONUX Deutsche Bahn turnout monitoring case study.**
50. **Starship Technologies milestones press releases** (9M+ deliveries, 2700+ robots, 270+ locations, 65+ universities).
51. **Coco Robotics LA развёртывание data** (1000+ robots, 500K deliveries).
52. **Zipline annual updates** (100M autonomous miles 2025, 2M commercial deliveries January 2026, $7.6B valuation).
53. **Zipline-US State Department partnership press release** (November 2025).
54. **Nuro pivot announcement 2024** (B2C to licensing).
55. **Avride launch press releases** (Seoul, Austin food delivery partnerships; Nebius Group parent disclosure).

### Trade press и аналитика

57. **TechCrunch Argo AI shutdown coverage** (October 26, 2022). https://techcrunch.com/2022/10/26/ford-vw-backed-argo-ai-is-shutting-down/
58. **CNBC «How Ford and VW's multibillion-dollar self-driving car project failed»** (March 22, 2023). https://www.cnbc.com/2023/03/22/how-ford-and-vws-multibillion-dollar-self-driving-car-project-failed.html
59. **Crunchbase News on Embark closure** (March 2023). https://news.crunchbase.com/transportation/embark-trucks-closes-autonomous-vehicles/
60. **TechCrunch Embark layoffs and liquidation** (March 3, 2023). https://techcrunch.com/2023/03/03/embark-trucks-lays-off-workers-explores-liquidation-of-self-driving-truck-assets/
61. **Reuters TuSimple delisting coverage** (January 2024).
62. **Bloomberg Cruise GM divest analysis** (December 2024).
63. **Wall Street Journal Cruise dragging incident coverage** (October-November 2023).
64. **New York Times Uber Tempe coverage** (March 2018, follow-up 2019–2020).
65. **Financial Times Aurora commercial launch coverage** (May 2025).
66. **CNBC GM Cruise shutdown** (December 15, 2024). https://www.cnbc.com/2024/12/15/end-of-gm-cruise-driverless-robotaxi.html
67. **NPR — GM retreats from robotaxis** (December 11, 2024). https://www.npr.org/2024/12/11/g-s1-37700/gm-to-retreat-from-robotaxis-and-stop-funding-its-cruise-autonomous-vehicle-unit
68. **Smart Cities Dive — GM shuts Cruise** (December 2024). https://www.smartcitiesdive.com/news/general-motors-shuts-cruise-robotaxi-unit-mary-barra/735205/
69. **CNBC Tesla Robotaxi Austin coverage** (June 2025 launch + follow-ups).
70. **National Today — 14 Tesla Robotaxi crashes** (February 2026). https://nationaltoday.com/us/tx/austin/news/2026/02/19/tesla-robotaxis-involved-in-14-crashes-in-austin-since-2025-launch/
71. **Electrek Tesla FSD fatal crash NHTSA investigation** (October 2024). https://electrek.co/2024/10/18/fatal-tesla-crash-with-full-self-driving-supervised-triggers-nhtsa-investigation/
72. **Wikipedia — List of Tesla Autopilot crashes** (continuously updated reference). https://en.wikipedia.org/wiki/List_of_Tesla_Autopilot_crashes
73. **Wikipedia — Death of Elaine Herzberg** (Uber Tempe 2018 reference). https://en.wikipedia.org/wiki/Death_of_Elaine_Herzberg
74. **Wikipedia — Tesla Robotaxi** (operational metrics, launch dates). https://en.wikipedia.org/wiki/Tesla_Robotaxi
75. **Wikipedia — 2021 Suez Canal obstruction** (Ever Given incident reference). https://en.wikipedia.org/wiki/2021_Suez_Canal_obstruction
76. **Atlas Institute — Red Sea shipping crisis 2024–2025** (Houthi attacks reference). https://atlasinstitute.org/the-red-sea-shipping-crisis-2024-2025-houthi-attacks-and-global-trade-disruption/
77. **J.P. Morgan Insights — Red Sea shipping impacts.** https://www.jpmorgan.com/insights/global-research/supply-chain/red-sea-shipping
78. **University of Gothenburg — Cost of the Suez Canal blockage analysis.** https://www.gu.se/en/news/the-cost-of-the-suez-canal-blockage
79. **Trucking Dive — «Truck driver shortage eases slightly in 2022»** (ATA MCE 2022, главный экономист ATA Боб Костелло). https://www.truckingdive.com/news/truck-driver-shortage-eases-slightly-in-2022-chief-economist-Bob-Costello-ATA-MCE-2022/634854/ — пик дефицита 81 258 в 2021 году, около 78 000 в 2022 году. **Прежняя ссылка этой главы на `trucking.org/news-insights/ata-releases-updated-driver-shortage-report-and-forecast` была ошибочной:** по этому адресу лежит пресс-релиз ATA от 23 июля 2019 года с другими числами (60 800 на конец 2018 года, 1,1 миллиона новых водителей за десятилетие), и ни одной из цифр, которые глава ему приписывала, там нет.
80. **Goldman Sachs China robotaxi market report 2025.** Projected $47B by 2035.
81. **McKinsey Future of Mobility 2025.**
82. **McKinsey Supply Chain Resilience 2024.**
83. **BCG transport AI report 2024.**
84. **Deloitte autonomous vehicles industry analysis 2025.**
85. **FreightWaves industry coverage of AV-trucking shutdowns 2023–2024.**
86. **Transport Topics quarterly market reports.**
87. **Robotics & Automation News — Starship milestones coverage.**
88. **Drone Girl Zipline coverage.**
89. **TechCrunch — Waymo growth coverage (2024–2026).**
90. **Carbon Credits / eWeek — Waymo 2025 cumulative metrics.**
91. **ComNews — КамАЗ + Cognitive Pilot M-11 «Нева» coverage.**
92. **IEEE Spectrum — Cognitive Pilot Agro coverage.**

### Академические источники и эссе

93. **Bertsimas, D., Tsitsiklis, J. (1997).** «Introduction to Linear Optimization.» Athena Scientific. Базовый учебник по OR.
94. **Bertsimas, D., Brown, D.B., Caramanis, C. (2011).** «Theory and Applications of Robust Optimization.» SIAM Review 53(3).
95. **Dantzig, G.B. (1954).** «The Traveling-Salesman Problem.» Operations Research 2(4). Founding paper TSP.
96. **Toth, P., Vigo, D. (eds.) (2014).** «Vehicle Routing: Problems, Methods, and Applications.» SIAM. VRP handbook reference.
97. **Bellman, R. (1957).** «Dynamic Programming.» Princeton University Press. Foundational text для DP applications в логистике.
98. **Russell, S., Norvig, P. (2021).** «Artificial Intelligence: A Modern Approach» (4th ed.). Pearson. RL chapter reference для OR vs RL comparison.
99. **Sutton, R.S., Barto, A.G. (2018).** «Reinforcement Learning: An Introduction» (2nd ed.). MIT Press.
100. **Hopp, W.J., Spearman, M.L. (2000, updated editions).** «Factory Physics.» McGraw-Hill. Little's Law, queueing theory для inventory + производство planning.
101. **Stefan Seltz-Axmacher (March 2020).** «The end of Starsky Robotics.» Medium. https://medium.com/starsky-robotics-blog/the-end-of-starsky-robotics-acb8a6a8a5f5 — Personal essay основателя обанкротившегося AV-trucking startup. **Must-read for every AV-engineer.**
102. **Anca Dragan papers on AV-human interaction** (UC Berkeley research, 2018–2024). Game-theoretic safety models для interaction between AV and human drivers.
103. **Chris Urmson Aurora founder essays** (Medium, 2017–2024). Public reflections от Aurora CEO on AV industry direction.
104. **Waymo Safety Methodologies paper** (2020, обновлено). Методика формального обоснования безопасности.
105. **Mobileye Responsibility-Sensitive Safety (RSS) whitepaper** (Shalev-Shwartz, Shashua, 2017). Mathematical framework для defining «safe driving». https://www.mobileye.com/responsibility-sensitive-safety/
106. **MIT Mobility of the Future report** (multi-year program reports).
107. **Pierre Wack — Shell scenario planning methodology** (Harvard Business Review reprint articles, 1985).
108. **PennLive / University of Pennsylvania — trucker real wage research** (2019).

### Industry analyst reports

109. **Frost & Sullivan AV market reports.**
110. **ABI Research warehouse robotics analysis.**
111. **Interact Analysis last-mile delivery reports.**
112. **LogisticsIQ цепочка поставок technology market sizing.**
113. **Gartner Hype Cycle Mobility 2025.**
114. **Forrester transport AI 2024.**
115. **IDC цепочка поставок technology 2025.**
116. **CB Insights AV startup tracking (2017–2026).**
117. **PitchBook AV venture analysis.**
118. **S&P Global automotive industry analysis (chip shortage impact).**
119. **J.D. Power AV consumer studies.**
120. **AAA Autonomous Vehicle public acceptance surveys.**
121. **Insurance Institute for Highway Safety (IIHS) AV crash data analysis.**
122. **Center for Auto Safety reports на Tesla Autopilot.**
123. **Consumer Reports Tesla Autopilot testing methodology and findings (2021–2025).**
124. **Statista last-mile cost percentage data 2018–2023.**

### Russian and CIS context references

125. **КамАЗ Press Service materials** (2023–2026). Autonomous КамАЗ-54901 развёртывание.
126. **Cognitive Pilot annual reports** (2023–2025).
127. **Yandex SDG 2024 split announcement** (sanctions-related entity restructuring).
128. **Sberlogistics automation press releases.**
129. **Wildberries automation case studies.**
130. **Russian Association of Trucking Companies (RATC) driver shortage report 2024.**
131. **Avride launch press materials** (post-Yandex spin-off, 2024).
132. **М-11 «Нева» и М-12 «Восток» — Госкомпания «Автодор» technical documentation.**
133. **ЭПР (Experimental Legal Regime) — постановления Правительства РФ** для беспилотного транспорта.
134. **Автостат — данные по российскому парку грузовых автомобилей** (2024).

### Open-source toolchain references

135. **Google OR-Tools documentation.** https://developers.google.com/optimization
136. **Gurobi Optimizer documentation.** https://www.gurobi.com/documentation/
137. **IBM CPLEX optimization studio.**
138. **INFORMS Impact: O.R. & Analytics Success Stories — UPS ORION case study.** https://www.informs.org/Impact/O.R.-Analytics-Success-Stories/Optimizing-Delivery-Routes
139. **Apollo open-source autonomous driving platform** (Baidu). https://github.com/ApolloAuto/apollo
140. **Autoware open-source autonomous driving platform** (Tier IV, Tokyo University).

### Источники, добавленные при фактологической правке (декабрь 2026)

> Этот блок заведён отдельно, чтобы было видно, какие утверждения главы опираются на первоисточники, прочитанные напрямую, а не на пересказ в прессе.

141. **Trucking Dive — ATA MCE 2024, Боб Костелло о дефиците водителей.** https://www.truckingdive.com/news/ata-mce-2024-driver-shortage-chief-economist-bob-costello/729792/ — дефицит 2023 года 60 000 или меньше; декадная оценка почти 1,2 миллиона водителей за десять лет преимущественно на замещение; выход дефицита за 160 000 к 2031 году без этого найма; оговорка ATA, что её счёт не учитывает стаж, историю вождения и критерии найма перевозчиков.
142. **FHWA Highway Statistics 2024, Table VM-1.** Federal Highway Administration. Средний годовой пробег седельного тягача (combination truck) — 55 276 миль; парк 3 482 896 машин; суммарный годовой пробег 192,5 миллиарда миль.
143. **Tesla quarterly updates Q4 2025 / Q1 2026 / Q2 2026.** График «Cumulative Paid Robotaxi Miles»: 610 тысяч на конец IV квартала 2025 года, 1,7 миллиона на конец I квартала 2026 года, свыше 2,4 миллиона на конец II квартала 2026 года. Разовое раскрытие около 500 тысяч миль — ноябрь 2025 года.
144. **Bloomberg (17 февраля 2026).** Четырнадцать ДТП Tesla Robotaxi по подачам в NHTSA; девять за июль–ноябрь 2025 года.
145. **Electrek — оценка частоты ДТП Tesla Robotaxi, статья от 17 февраля 2026 года** (прочитана напрямую): https://electrek.co/2026/02/17/tesla-robotaxi-adds-5-more-crashes-austin-month-4x-worse-than-humans/ — примерно одно ДТП на 57 тысяч миль. Знаменатель — экстраполяция издания, а не раскрытие Tesla: 14 ДТП на **≈800 тысяч платных миль**, причём сами 800 тысяч издание продлило от **≈700 тысяч** кумулятивных платных миль, раскрытых Tesla к ноябрю 2025 года («Extrapolating from Tesla's Q4 2025 earnings mileage data, which showed roughly 700,000 cumulative paid miles through November, the fleet likely reached around 800,000 miles by mid-January 2026»). **Кратность целиком задаётся выбором базы, и обе базы названы в самой статье.** База самого Electrek — отчёт Tesla о безопасности: средний американский водитель попадает в мелкое ДТП примерно раз в **229 тысяч миль** (в крупное — раз в 699 тысяч); отсюда опубликованный вывод «почти вчетверо хуже», 229/57 = 4,0. База NHTSA по ДТП с полицейским протоколом — около одного на **500 тысяч миль**; та же дробь даёт 500/57 = 8,8, то есть примерно в девять раз (сама статья округляет это место до «approximately 8 times»). Около одного ДТП на 200 тысяч миль — та же человеческая линия с учётом незарегистрированных. Смысл сноски: множитель в заголовке задаётся выбором знаменателя, а не измерением.
146. **«127 млн против 220,6 млн» — разобрано: это одна и та же величина на двух разных датах среза, а не две разные оценки.** Прочитаны напрямую живая страница waymo.com/safety/impact и её архивные копии в Wayback Machine (снимки от 17.02.2026, 25.03.2026, 02.07.2026, 01.10.2026). Waymo публикует там **один** счётчик — «мили без водителя» (в её формулировке rider-only miles), по тем городам, где работает её сервис перевозок, — и обновляет его с задержкой в несколько месяцев, всегда подписывая дату среза. Ряд по срезам: **по сентябрь 2025 — 127,0 млн** (Лос-Анджелес 25,470 + Сан-Франциско 38,816 + Финикс 56,535 + Остин 6,337); **по декабрь 2025 — 170,7 млн** (те же четыре города); **по март 2026 — 220,6 млн** (те же плюс Атланта); **по июнь 2026 — 271,3 млн** (те же пять). Сумма городских строк сентябрьского среза даёт 127,158 млн, а сам счётчик на той же странице подписан «127,0 млн»: Waymo публикует округлённый агрегат отдельно от городской разбивки, поэтому итог и слагаемые расходятся на 0,16 млн. На вывод это не влияет, но расхождение названо здесь, не оставлено читателю — глава требует того же от чужих чисел. Таким образом, «свыше 127 миллионов полностью беспилотных миль» у Electrek 17 февраля 2026 года [145] — **ровно то число, которое в тот день стояло на странице самой Waymo**, и ошибки в числе нет. Неверна была подача: дата среза (сентябрь 2025) не названа, и счётчик пятимесячной давности читается как сегодняшний. Первая редакция главы повторила это дважды — процитировала 127 млн как текущую величину и вывела из неё годовой темп «порядка 130 млн миль в год»; темп, посчитанный по самому ряду, — **около 200 млн миль в год** (50,7 млн за квартал между срезами «по март» и «по июнь» 2026 года). Действующее число для главы — 271,3 млн по июнь 2026 года, источник [153]. **Урок тот же, что у кадра про реестр Техаса: у числа спрашивают не только величину и территорию, но и дату среза — верное число на чужой дате лжёт не хуже неверного.**
147. **Aurora Innovation — письмо акционерам за IV квартал 2025 года** (11 февраля 2026). Свыше 250 000 беспилотных миль к январю 2026 года; расширение до 10 беспилотных грузовиков в декабре 2025 года с последующим **сознательным сокращением парка в начале 2026 года**; цель «выйти из 2026 года с более чем 200 беспилотными грузовиками».
148. **Aurora Innovation — письмо акционерам за II квартал 2026 года.** Почти 440 000 беспилотных миль с запуска по конец июня; ожидание 20–25 беспилотных грузовиков второго поколения к концу III квартала (фактический итог квартала — см. [154]); план Volvo «выйти из 2027 года с более чем 300».
149. **Aurora Innovation — День аналитика** (23 сентября 2026). Свыше 500 000 беспилотных миль с коммерческого запуска; загрузка «свыше 225 000 миль в год, более чем вдвое выше загрузки традиционного грузовика»; видение 2030 года — более 30 000 беспилотных грузовиков (помечено как forward-looking statement, опирается в том числе на **необязывающее** соглашение о намерениях с Hirschbach).
150. **СНЯТО из текста главы.** В первой редакции здесь стояло: «The Verge (октябрь 2026) — Tesla: свыше 3,3 миллиона unsupervised миль». Заменено собственными подачами Tesla: почти 2 миллиона кумулятивных беспилотных миль на 30 сентября 2026 года и 3,1 миллиона за период 22 января — 18 октября 2026 года — см. [155]. Пересказ в прессе не совпадает ни с одной из двух единиц, которые публикует сама компания, и это ровно тот случай, против которого §3.4 части 2 предупреждает.
151. **NHTSA — подача Waymo (6 мая 2026).** Парк 3 791 автомобиль. Прямо сопоставимо с 3 067 по той же форме отчётности за 10 декабря 2025 года: тот же тип источника, тот же способ счёта. Ходившая по прессе осенью 2026 года цифра «более четырёх тысяч машин» в главе НЕ используется: её источник — Semafor со ссылкой на анонимные источники, Waymo от комментария отказалась, а свой годовой итог компания даёт словами «тысячи машин» без числа.
152. **Waymo — блог компании (1 декабря 2026).** Пятнадцать метрополий и шесть аэропортов. Заменяет прежнюю формулировку «10+ городов».
153. **Waymo — собственная страница воздействия, waymo.com/safety/impact (прочитана напрямую).** Дословно: «Through June 2026, Waymo has driven 271.3M rider-only miles without a human driver» — 271,3 миллиона миль без водителя по июнь 2026 года; рубеж 200 миллионов пройден в феврале 2026 года, 220,6 миллиона к марту 2026 года. Отдельно: Сундар Пичаи на звонке Alphabet по итогам III квартала 2026 года (28 октября 2026) — свыше 300 миллионов **полностью автономных** миль. Две разные единицы названы здесь намеренно: «мили без водителя» и «полностью автономные мили» — разбор в §3.4 части 2.
154. **Aurora Innovation — письмо акционерам за III квартал 2026 года** (28 октября 2026, подача 8-K). Дословно: «20+ беспилотных грузовиков уже построено и входит в парк». В том же письме цель «выйти из 2026 года с более чем 200 беспилотными грузовиками» [147] перенесена — дословно: «Reflecting a production ramp about six weeks behind our prior plan… We anticipate exceeding the 200-truck milestone by the end of February» — то есть цель 200 грузовиков перенесена на **конец февраля 2027 года**, отставание около шести недель от собственного публичного обещания, объявленное за два месяца до срока. Там же: «20+ driverless trucks already built and coming into the fleet», выход на 20 грузовиков в неделю ожидается в начале декабря 2026 года, план «выйти из 2027 года более чем с 1 000 беспилотных грузовиков». Письмо прочитано напрямую: https://ir.aurora.tech/_assets/_6affd6bba55930bbebbd543f8275a4f8/aurora/db/956/10062/shareholder_letter/26Q3_Shareholder_Letter.pdf (с. 12).
155. **Tesla — обновление за III квартал 2026 (подача 8-K) и отчёт о безопасности от 21 октября 2026.** График, подписанный в обновлении за II квартал 2026 года «Cumulative Paid Robotaxi Miles» (ось размечена до 2 500 000), в обновлении за III квартал на том же месте той же презентации подписан «Cumulative Unsupervised Robotaxi Miles» (ось до 2 000 000), текст — «почти два миллиона кумулятивных беспилотных миль на конец квартала». Отчёт о безопасности от 21 октября 2026 года: 3,1 миллиона миль за период с 22 января по 18 октября 2026 года. Три числа, три разные единицы, одна компания.
156. **Реестр автономных транспортных средств TxDMV (департамент транспортных средств штата Техас).** На 3 декабря 2026 года за Tesla зарегистрировано 1 958 машин: 1 224 Cybercab и 734 Model Y. Реестр фиксирует **разрешённую ёмкость в одном штате**, не работающий парк: машина на стоянке зарегистрирована так же, как возящая пассажиров. Хронология «обгона»: 10 ноября 2026 года — 1 302 у Tesla против 1 297 у Waymo; Waymo вернулась вперёд, добавив 24 машины; Tesla снова вышла вперёд 17 ноября, зарегистрировав партию из 200 Cybercab. Первый публичный снимок этого реестра в конце мая 2026 года показал у Tesla 42 машины. Своего парка Tesla не раскрывает.
157. **Разведывательное управление Министерства обороны США — доклад «Yemen: Houthi Attacks Placing Pressure on International Trade»** (июнь 2024). Контейнерное судоходство через Красное море к середине февраля 2024 года упало примерно на 90% к уровню декабря 2023 года; измеряемая величина — проходы контейнеровозов, не тоннаж. Обход вокруг Африки: около 11 000 дополнительных морских миль, одна-две недели транзита и около 1 млн долларов топлива на рейс; военный риск в страховании дороже предвоенного примерно в одиннадцать раз. Маршруты сменили не менее 29 крупных энергетических и судоходных компаний, затронуты интересы 65 стран. Пересказ доклада с этими числами, прочитанный напрямую: https://datamarnews.com/noticias/defence-intelligence-agency-red-sea-container-shipping-down-by-90/ и https://www.portseurope.com/dia-report-about-the-red-sea-crisis/ — оба независимо называют базу «к декабрю 2023 года» и дату замера «середина февраля». Сам доклад: https://www.dia.mil/Portals/110/Images/News/Military_Powers_Publications/YEM_Houthi-Attacks-Pressuring-International-Trade.pdf
158. **МВФ, платформа PortWatch — «Red Sea Attacks Disrupt Global Trade»** (7 марта 2024, авторы Kamali, Koepke, Sozzi, Verschuur). https://www.imf.org/en/Blogs/Articles/2024/03/07/Red-Sea-Attacks-Disrupt-Global-Trade — объём торговли через Суэцкий канал за первые два месяца 2024 года упал на 50% к тому же периоду годом ранее; через мыс Доброй Надежды вырос примерно на 74%; через Суэц в норме проходит около 15% мировой морской торговли по объёму; срок доставки вырос «на десять дней и более» в среднем. Абсолютные суточные значения того же ряда (примерно 4,0 млн метрических тонн в конце 2023 года против примерно 1,7 млн к началу 2024 года, −57,5%) прочитаны с графика PortWatch в разборе Atlas Institute [76]. **Две меры одного кризиса различаются базой:** −50% считано год к году, −57,5% — от предкризисного уровня конца 2023 года.
