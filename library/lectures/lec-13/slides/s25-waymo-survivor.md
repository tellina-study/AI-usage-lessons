---
id: s25
type: assertion_visual
title: "Waymo — canonical survivor robotaxi"
source: "TechCrunch (март 2026); eWeek; Waymo press kit"
assertion: "Waymo март 2026: 500 000 поездок в неделю, 3 067 машин 5-го поколения, 10+ городов. HD-карта + лидар + удалённые операторы + формальное обоснование безопасности."
learning_goal: "Расширенное вступление — классическая диспетчеризация такси — ДО Waymo как canonical survivor"
learning_outcomes: [LO1]
chapter_ref: "§3.2 — Waymo: дисциплина ODD как условие выживания"
scheme:
  arrows: false
  rows:
    - label: "Классика до AV"
      steps: ["Zone-dispatch\nтакси по зонам", "Fixed-route vans\nрасписание + остановки", "Courier networks\nдиспетчер + радио"]
blocks:
  - {label: "Поездки/неделю", value: "500 000", note: "март 2026, рост в 10× за 19 мес", key: true}
  - {label: "Парк 5-го поколения", value: "3 067 машин", note: "по NHTSA disclosure декабря 2025"}
  - {label: "Города — Sun-Belt", value: "10+", note: "Phoenix, SF, LA, Austin, Atlanta, Miami… — без снега и льда намеренно"}
status: draft
---

## Видимый текст слайда

Стек: HD-карта + лидар + камеры + радар + удалённые операторы (assistance, не driving) + формальное обоснование безопасности. Что НЕ публикует: прибыльность на одну поездку.

## Заметки лектора

Прежде чем смотреть на сам Waymo — классическая диспетчеризация такси и доставки, задолго до AV. Zone-dispatch: таксопарк распределяет машины по зонам города, диспетчер назначает ближайшую. Fixed-route vans: расписание и фиксированные остановки — предсказуемость вместо гибкости. Courier networks: диспетчер плюс радиосвязь, человек в реальном времени разрешает конфликты маршрута. Все три — не AI, чисто операционная логистика. Это тот классический фундамент, над которым Waymo строит свой стек.

Waymo — canonical survivor robotaxi на 2026 год. Цифры на март 2026: пятьсот тысяч платных поездок в неделю, три тысячи шестьдесят семь машин пятого поколения по NHTSA disclosure декабря 2025, десять+ городов — Phoenix, San Francisco, Los Angeles, Austin, Atlanta, Miami, Dallas, Houston, San Antonio, Orlando. Кумулятивно за 2025 год — четырнадцать миллионов поездок. Рост — в десять раз за девятнадцать месяцев.

И важная деталь выбора городов — это сознательный Sun-Belt ODD: без снега, без льда, без зимней погоды. Это не случайность, это инженерное решение про границы ODD.

Стек Waymo — full-sensor approach без compromises. HD-карта с точностью около десяти сантиметров. LiDAR — основной 3D-сенсор. Камеры — RGB perception. Радар — secondary sensor для weather robustness. Удалённые операторы — human override в edge-cases, важно: не «driving» машину дистанционно, а assistance, advice в сложных ситуациях, машина сама исполняет. И формальное обоснование безопасности — регуляторно проверяемый документ, часть культуры компании, не PR.

Что Waymo не публикует — прибыльность на одну поездку. Это означает либо «still negative», либо «not disclosed for competitive reasons». Любой sceptic считает первое.

Survivor pattern Waymo — пять признаков: crawl-walk-run (Phoenix → SF → LA → каждый новый город), patient capital Alphabet, narrow ODD expansion, не overpromise, уважение к среде. Waymo выжил по тем же причинам, по которым Aurora выжила в trucking — не алгоритмическое превосходство. Cruise использовала похожий стек, но нарушила ODD-дисциплину и обанкротилась.
