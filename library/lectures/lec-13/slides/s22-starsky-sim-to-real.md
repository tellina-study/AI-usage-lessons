---
id: s22
type: assertion_visual
title: "Старски — первый, кто публично признал гэп"
source: "Seltz-Axmacher, Medium essay «The end of Starsky Robotics», март 2020"
assertion: "«Supervised machine learning doesn't live up to the hype. Sim-to-real has very real limits.» — Стефан Зельц-Аксмахер, март 2020."
learning_goal: "Honest first-person post-mortem"
learning_outcomes: [LO2]
chapter_ref: "§2.6.5 — Starsky Robotics + эссе Зельц-Аксмахера"
failure_bucket: strict_in
blocks:
  - {label: "Starsky Robotics", value: "закрыта март 2020", note: "основана 2015, ≈$200М сожжено", key: true}
  - {label: "Хронология", value: "первая волна жертв", note: "за 2 года до Argo, за 3 года до Embark и TuSimple"}
itog:
  yarlyk: "Три урока"
  text: "ML не оправдывает ожиданий · sim-to-real имеет реальные пределы · deal'ы не материализуются на pre-revenue scale"
status: draft
---

## Видимый текст слайда

> «Supervised machine learning doesn't live up to the hype. Sim-to-real has very real limits.»
> — Стефан Зельц-Аксмахер, основатель и CEO Starsky Robotics, март 2020

## Заметки лектора

Короткая остановка на одной цитате, которая лучше всего обобщает уроки autonomous-trucking failures 2020-2024 годов.

Стефан Зельц-Аксмахер был основателем и CEO Starsky Robotics, autonomous-trucking стартапа, основанного в 2015 году. К марту 2020 компания закрылась, сожгла примерно двести миллионов долларов capital. И Зельц-Аксмахер написал откровенное эссе на Medium «The end of Starsky Robotics» как post-mortem.

Главная цитата: supervised машинное обучение не оправдывает ожиданий; sim-to-real имеет реальные пределы.

Контекст. Starsky была первой волной жертв — за два года до Argo, за три года до Embark и TuSimple. Зельц-Аксмахер был первым, кто публично, на собственном имени, открыто признал технический гэп. До этого индустрия рассказывала, что вот-вот, через год-полтора, всё заработает.

Три урока из эссе. Первый — supervised ML не оправдывает ожиданий: стеки выглядели хорошо в demo, но edge-cases не масштабировались, а получить новые labeled данные требовало миллионов километров public roads, что требовало денег, которых на pre-revenue scale нет.

Второй — sim-to-real имеет реальные пределы: симуляция не покрывает long-tail, модель, обученная только на симулированных сценариях, плохо обобщает на public roads.

Третий — большие deal'ы с большими флотами не материализуются на pre-revenue scale: грузоперевозчики — консервативный customer, не покупают untested стек прежде, чем увидят production-history.

Pedagogical point. Зельц-Аксмахер — first-wave casualty с honest first-person post-mortem. Это редкий тип источника, потому что большинство founder'ов закрывают компании без публичных post-mortems. Когда вы — будущие инженеры — видите такое эссе, читайте внимательно: это самый ценный тип источника о failure modes индустрии. Я рекомендую вам после лекции найти и прочитать «The end of Starsky Robotics» полностью — это короткий текст, минут на десять-пятнадцать, и он даст интуицию об одной из главных причин, почему вся первая волна autonomous-trucking стартапов провалилась.
