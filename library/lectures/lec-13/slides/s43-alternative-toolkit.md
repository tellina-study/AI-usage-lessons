---
id: s43
type: assertion_visual
title: "Альтернативный toolkit инженера-логиста"
source: "—"
assertion: "Шесть альтернатив AI в логистике: OR, классические запасы, сценарное планирование, rule-based, гибридные сенсоры, человек в петле."
learning_goal: "Alternative toolkit матрица — карман инструментов инженера-логиста"
learning_outcomes: [LO7]
chapter_ref: "§4.6 — Альтернативный инструментарий: что должен знать инженер логистики"
failure_bucket: strict_in
table:
  headers: ["Инструмент", "Для какой задачи", "Вендор / open source", "Пример"]
  rows:
    - ["OR (операц. исследования)", "Маршрутизация TSP/VRP, scheduling", "Gurobi, CPLEX, OR-Tools", "UPS ORION — $300-400М/год"]
    - ["Классические запасы", "Inventory при stationary demand", "формулы 1913+", "EOQ, safety stock, ABC"]
    - ["Сценарное планирование", "Black-swan resilience", "Shell-style, McKinsey", "Maersk post-COVID redundancy"]
    - ["Rule-based vision", "Controlled-env QC", "OpenCV, HALCON, Cognex", "Bottle inspection (Лекция 11)"]
    - ["Hybrid CV + сигнал", "Multi-sensor inspection", "Cognex VisionPro + ultrasonic", "Container damage в портах"]
    - ["Human-in-the-loop", "Exception handling", "Jira, ServiceNow", "Maersk exception teams"]
status: draft
---

## Видимый текст слайда

Инженер-логист, который знает только AI/ML — incomplete engineer. AI — один инструмент из шести, не универсальное решение.

## Заметки лектора

Замыкая раздел четыре — alternative toolkit. Шесть классов инструментов, которые инженер-логист должен знать как альтернативы AI.

Первое — operations research. Маршрутизация, scheduling, network design. Gurobi и CPLEX — коммерческие, Google OR-Tools — open source. UPS ORION — canonical proof success.

Второе — классические запасы. EOQ, safety stock, ABC analysis — формулы 1913 года и далее, остаются relevant в 2026 для большой доли SKU. Аудит вашего inventory: какой процент SKU действительно требует ML? Часто менее двадцати процентов.

Третье — сценарное планирование. Это методология, не софт: Shell использует её с 1970-х, McKinsey предлагает как услугу. Maersk post-COVID начал серьёзное сценарное планирование для resilience. Pre-build сценарии — «что если Red Sea closed», «что если labor strike в Long Beach» — дают готовый playbook, когда событие случается.

Четвёртое — rule-based vision. OpenCV open source, HALCON и Cognex коммерческие. Используется в controlled-env с known defects. Bottle inspection на пивоварне — canonical example из Лекции 11, где CV была last line, не first.

Пятое — hybrid CV plus signal processing. Когда vision-only недостаточно: container damage inspection в портах — vision плюс ultrasonic плюс radar, multi-modal sensor fusion.

Шестое — human-in-the-loop. Workflow tools — Jira, ServiceNow. Используется при regulatory audit и в black-swan events. Maersk exception teams, разобранные несколько кадров назад — это HITL в действии.

Открытые источники: Google OR-Tools, OpenCV, Pyomo — все три production-grade и бесплатны.

Инженер-логист, который знает только ИИ и машинное обучение, — неполный инженер. Полный набор инструментов включает операционные исследования, классические формулы, сценарное планирование, компьютерное зрение по правилам, гибридные сенсоры, человека в петле. ИИ — один инструмент из шести, не «универсальное решение».

Lesson для вас — будущих инженеров. Когда вы выходите на работу в логистическую компанию, первая ставка должна быть classical tools — OR плюс EOQ плюс rule-based. Если они не работают для конкретной задачи — тогда добавляете ML, не наоборот. AI-first подход часто оказывается неверным выбором, и vendor proposals часто пытаются продать AI там, где OR-Tools достаточно.
