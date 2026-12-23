---
id: s31
type: comparison
title: В сезонных задачах корпус показывает меньше успехов
source: '584 перепроверенные записи · axis2_bucket · реестр #349'
distribution:
- label: Секунды и минуты
  counts:
  - 99
  - 52
  - 19
  - 2
- label: Часы и дни
  counts:
  - 72
  - 31
  - 14
  - 0
- label: Недели и месяцы
  counts:
  - 66
  - 31
  - 26
  - 3
- label: Сезоны и годы
  counts:
  - 32
  - 101
  - 14
  - 3
- label: Неясный срок
  counts:
  - 0
  - 4
  - 6
  - 9
---

## Видимый текст слайда

# В сезонных задачах корпус показывает меньше успехов

## Заметки лектора

Сегменты по группам (успех / провал / частичный / неясный):

- Секунды и минуты — 99 / 52 / 19 / 2
- Часы и дни — 72 / 31 / 14 / 0
- Недели и месяцы — 66 / 31 / 26 / 3
- Сезоны и годы — 32 / 101 / 14 / 3
- Неясный срок — 0 / 4 / 6 / 9

**Лектор**

first three buckets sit around 66–70; no simple gradient. The drop is at seasons–years. Do not say duration caused failure: buckets contain unlike domains, methods, and outcomes; “time to computation” differs from outcome horizon/project duration. See & Spray shows why naming the endpoint matters: herbicide use can be measured sooner than yield.

**Источник / знаменатель**

CSV `dataset=verified`, axis2_bucket, `B=S/(S+F)`; exact `n` and all counts: seconds n=172 (P19/U2), hours n=117 (P14/U0), weeks n=126 (P26/U3), seasons n=150 (P14/U3). Source pack; Deere 2025 source `https://roboticsandautomationnews.com/2025/11/05/john-deere-customers-use-autonomous-see-spray-technology-across-5-million-acres-in-2025/96266/` only supports deployment/acres, not yield causality.

**Переход**

«Если результат виден слишком поздно, особенно важно, можно ли отменить действие и какой у ошибки радиус».

В кадре подписаны доли успехов среди всех записей группы. Доли только среди успехов и провалов приведены в заметках для сравнения и используют другой знаменатель.
