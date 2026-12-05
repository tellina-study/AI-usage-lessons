---
id: s38
type: assertion_visual
title: "Хуситы в Красном море: ML слеп по определению"
source: "Atlas Institute; J.P. Morgan (Red Sea impact estimate)"
assertion: "Хуситы, Красное море, конец 2023 года. За 2 месяца контейнерный трафик упал на 90 процентов. Это область, в которой ML слеп по определению."
learning_goal: "Houthi crisis + Cape of Good Hope rerouting + ML out-of-distribution"
learning_outcomes: [LO2, LO7]
chapter_ref: "§4.1 — Чёрный лебедь: где ML слеп (Houthi Red Sea 2024)"
failure_bucket: strict_in
blocks:
  - {label: "Трафик через Red Sea", value: "−90% за 2 мес", note: "к февралю 2024, US DIA", key: true}
  - {label: "Daily transit volume", value: "4 млн т → 1,7 млн т", note: "−57,5%"}
  - {label: "Cape of Good Hope реroute", value: "+30% transit time", note: "−9% effective global container capacity (J.P. Morgan)"}
columns:
  left:
    head: "Что НЕ работало"
    items:
      - "ML demand forecast — полностью out-of-distribution, обучен на 2018-2023"
      - "Optimization solvers — нет данных о новых transit times для recalibration"
      - "Real-time tracking — данные есть, но это симптом, не причина"
  right:
    head: "Что РАБОТАЛО"
    items:
      - "Human dispatchers в exception-teams Maersk, MSC, CMA CGM, Hapag-Lloyd"
      - "Scenario planning — pre-built сценарии дали быстрый respond"
      - "OR с manual override — Gurobi/OR-Tools recalibrated с новыми ETA"
status: draft
---

## Видимый текст слайда

Шиппинг-rates вырос в 3-5 раз на Asia-Europe маршрутах за 2 месяца. Just-in-time supply chains broke — компании с minimum inventory оказались в shortage.

## Заметки лектора

Хуситы в Красном море — canonical black-swan example для логистики 2020-х. Этот кейс показывает фундаментальную ограниченность ML в логистике.

Хуситы — движение из Йемена — начали атаковать контейнеровозы в Красном море в конце ноября 2023 года. К февралю 2024 года, за два месяца, контейнерный трафик через Красное море упал на девяносто процентов.

Числа. Daily transit trading volume — четыре миллиона метрических тонн до crisis, один и семь десятых миллиона после, минус пятьдесят семь с половиной процентов. Прежде через Red Sea шло около пятнадцати процентов мировой морской торговли и около тридцати процентов global container traffic. Rerouting на Cape of Good Hope добавляет тридцать процентов transit time для Asia-Europe маршрутов. J.P. Morgan оценил снижение effective global container capacity на девять процентов.

Что произошло технически в ML domain. Demand forecast модели, обученные на данных 2018-2023, не имели никакого signal про Houthi disruption. Это не bias и не mis-calibration — это полный distribution shift. Модель не «была обучена плохо» — она была обучена на distribution, которое перестало существовать.

Шиппинг-rates вырос в три-пять раз на Asia-Europe маршрутах за два месяца. Just-in-time supply chains broke: компании, optimized на minimum inventory, оказались в shortage.

Что НЕ работало. ML demand forecast — полностью out-of-distribution. Optimization solvers — нет данных о новых transit times для recalibration на первой неделе. Real-time tracking — данных хватало, но это симптом, не причина: мы видели где корабли, но не могли предсказать, где они должны быть.

Что РАБОТАЛО. Человеческие диспетчеры в exception-командах Maersk, MSC, CMA CGM, Hapag-Lloyd — реальные rerouting decisions делали люди, не модели. Scenario planning — компании с pre-built сценариями для major Red Sea disruption могли быстро respond. И OR с manual override — Gurobi и OR-Tools recalibrated с новыми ETA от человеческих диспетчеров.

Главный pedagogical point. ML по определению слеп на out-of-distribution событиях — это не «AI плохо обучена», это структурная характеристика любого supervised ML. На уровне пять лестницы среды правильные инструменты — человеческие диспетчеры, сценарное планирование, OR. Не ML.
