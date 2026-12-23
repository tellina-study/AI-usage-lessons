---
id: s22
type: comparison
title: При рубеже до действия в срезе больше успехов
source: 'Реестр #349 · Рубеж до действия · 525 записей, без Л15'
distribution:
- label: Есть рубеж
  counts:
  - 167
  - 13
  - 33
  - 6
- label: Рубежа нет
  counts:
  - 31
  - 103
  - 11
  - 1
- label: Неприменимо
  counts:
  - 22
  - 77
  - 20
  - 2
- label: Неясно
  counts:
  - 13
  - 9
  - 9
  - 8
---

## Видимый текст слайда

# При рубеже до действия в срезе больше успехов



## Заметки лектора

Сегменты по группам (успех / провал / частичный / неясный):

- Есть рубеж — 167 / 13 / 33 / 6
- Рубежа нет — 31 / 103 / 11 / 1
- Неприменимо — 22 / 77 / 20 / 2
- Неясно — 13 / 9 / 9 / 8

**Лектор**

объяснить operational definition: перед действием должен существовать контрольный рубеж, способный остановить/не принять действие. Человек, участвовавший в проектировании или проверивший результат потом, не автоматически gate. Не говорить «гейт повышает успех на 69,7 пункта» как причинное утверждение — это observed gap.

**Источник / знаменатель**

verified slice; gate analysis excludes lecture 15 because its science cases conflate gate status with checkability, per `plan-final-90min.md`, `chapter-part3.md`, and `18-konsolidacia...` §2.1. Среди строк без Л15: gate=yes total n=219, binary S=167/F=13, B=167/180=92.8%; gate=no total n=146, S=31/F=103, B=31/134=23.1%. Суммы B знаменателей — только success+failure; partial/undetermined остаются вне B. Не смешивать с full-verified rows incl L15 (yes total 255; no total 159; values differ).
