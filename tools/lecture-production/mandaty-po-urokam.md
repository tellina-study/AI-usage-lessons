# Мандаты, добавленные по урокам лекций (§3.7a–3.7g конвейера)

Вынесено из [`README.md`](README.md) по лимиту в 600 строк — по той же схеме, которой этот
каталог уже пользовался дважды (§3.7 → `storozha-i-zamery.md`, §3.7g → 
`metodika-podachi-po-fazam.md`): тематический раздел уходит в свой файл, на его месте остаётся
указатель. Нумерация разделов НЕ менялась: ссылка вида «README §3.7b» ведёт сюда, в §3.7b.

Семь подразделов одного рода: каждый — мандат, купленный уроком конкретной лекции, и каждый
применяется ко всем последующим. Разрезано 13.12.2026.

---

## 3.7a Anonymization mandate (ENFORCED — Лекция 9 lesson 2026-05-21)

**Источник:** рефлексия Лекции 9 (#118), user explicit feedback «убери конкретные ссылки на специальности и кафедры».

Все 3 артефакта (chapter / slides / speech) обезличены:
- Frontmatter `audience`: «студенты-инженеры 3 курса (универсальная)» — НЕ ИУ6 / МГТУ / Бауман
- Career section в родовой форме: «профильные технические университеты + военно-космические академии»
- 0 named institutions: МГТУ / Бауман / ИУ-N / Кафедра «...» / ВКА им. Можайского / МАИ / СПбГУ / bauman.ru / vka.mil
- Эталон pattern: lec-03 / lec-05 / lec-07 — 0 named institutions; lec-06 — единственная generic «профильные кафедры»

**Cost-of-omission:** Lec-09 v2 потребовала 1 revision cycle (v2→v3) anonymization. Lec-10+ — apply by default, не require user-intervention.

## 3.7b Russification (anti-anglicism) mandate (ENFORCED — memory rule `feedback_russification`)

Все 3 артефакта visible body Russified. Whitelisted: brand names + tech acronyms с RU расшифровкой при первом упоминании.

**Producer agents** имеют embedded mandate в `.claude/agents/book-editor.md`, `speech-writer.md`, `presentation-designer.md` — orchestrator не обязан повторять в каждом spawn brief.

**Pre-submission self-grep** обязателен для speech-writer (см. `.claude/agents/speech-writer.md` § ENFORCED Anti-anglicism mandatory pre-submission self-grep).

**Pre-GATE deep latin-token scan** (broad regex + brand allowlist) — обязательный orchestrator-INDEPENDENT check перед GATE B/C; pattern-narrow grep маскирует depth (см. `tools/presentation-build/README.md` §5.8).

**Cost-of-omission lec-08+09:** speech v1 self-report «0 hits» при 107-186 реальных → caught Phase 10 critic → speech revision 2-3ч × 3 passes.

## 3.7c Plan-level mandates carry-forward (ENFORCED — Лекция 8 lesson)

**Phase 1 plan-checklist** обязан содержать (carry-forward instructions для downstream chapter / slides / speech):

- [ ] **Hero images plan для s01 + s39** — какие real images планируются (entity + источник + 6-tier acquisition strategy). См. [[hero-images-required]] + `tools/presentation-build/README.md` §5.9.
- [ ] **Russification mandate в plan v1 sam** — никаких anglicisms в plan itself; carry-forward instruction для chapter / slides / speech ([[russification]] + `tools/presentation-build/README.md` §5.8).
- [ ] **6-tier real image acquisition strategy** sketched per case-study slide — minimum 12-15 real images на типичный deck из 32-35 слайдов ([[no-mock-fallbacks]] + `tools/presentation-build/README.md` §5.7).
- [ ] **Anonymization carry-forward** — generic «студенты-инженеры 3 курса», без named institutions (см. §3.7a).
- [ ] **Anti-anglicism таблица** ссылается на canonical replacements (см. §3.7b).

**Структурные обязательства плана (ENFORCED — чтение Лекции 6 2026-10-10, переработка Лекции 7).**
Полная механика и пороги — [`stroenie-i-povestvovanie.md`](stroenie-i-povestvovanie.md); план без
этих пунктов на Фазу 2 не уходит:

- [ ] **Ось двумя половинами** (наследуемая + своя) плюс абзац «чем это НЕ является» — проверка на
      переименование (§1.1 там же).
- [ ] **Вопрос лекции** — черновик плюс две запасные формулировки для выбора владельцем; две точки
      произнесения назначены (§1.2).
- [ ] **Keystone в Разделе 0** до первого погружения; заголовок про саму ось (§1.3).
- [ ] **Состав разделов таблицей** «№ · раздел · что держит · ядро»; каждый раздел ложится на карту
      вечера (§2).
- [ ] **Каждый раздел по пяти шагам**, шаг 1 — одна картина работы, перечень в заметки (§3).
- [ ] **Разборы по форме пяти шагов** с графой второго шага (а)/(б)/(в) и адресом оси (§4).
- ~~Один вопрос залу на раздел~~ — **требование снято со всего курса** (владелец, 2026-10-29). Вопрос не обязателен; если ставится по месту — про работу самих слушателей по-прежнему нельзя (`stroenie-i-povestvovanie.md` §3).
- [ ] **Сквозная линия названа по имени**, перечислены кадры пересчёта, назначено число закрытия (§6).
- [ ] **Минутный счёт и порядок резки** числом: слот владельца, темп 0,75 мин/кадр, cut-order (§9).

## 3.7d Phase 5 (Deck design) acceptance additions (ENFORCED — Лекция 8 lesson)

**Deck spec acceptance criteria additions:**

- [ ] ≥80% media coverage requires **REAL images** (no mocks) per [[no-mock-fallbacks]]. Self-report «X% coverage» НЕ trustworthy без per-image source URL.
- [ ] **Hero s01 + s39 mandatory** per [[hero-images-required]] — ≥40% area, real image via 6-tier, attribution.
- [ ] **Russification mandate** в visible body + speaker notes per [[russification]] — pre-submission deep latin-token scan.
- [ ] **Per-slide media kind explicit** в `deck.yaml` (см. `templates/slide-outline.md` `media:` block) — acquisition_tier + source_url + attribution_label.

## 3.7e Phase 7.5 (Critic pass) additions (ENFORCED — Лекция 8 lesson)

**Critic checklists augmented:**

- **presentation-critic:**
  - [ ] «Mock vs real» check per slide claiming external screenshot — identifiable real source URL?
  - [ ] Russification deep scan на rendered PPTX visible body — 0 critical anglicism hits.
  - [ ] Hero check: s01 + s39 ≥40% area, real image, attribution visible.
- **student-simulator:**
  - [ ] Comprehension check assuming real images present (если slide claims «вот скриншот от NYT» — студент должен видеть actual NYT page, не abstract case name).
- **reader-simulator (mode=rendered):**
  - [ ] Deep latin-token scan на speaker notes + visible body — sample 5 random slides.
- **methodology-critic:**
  - [ ] Real-image-check (см. presentation-critic Check 12) на bucket-контенте (cases, failures) — abstract case names без real visual = pedagogical gap.

## 3.7f Pre-USER-GATE B walkthrough additions (ENFORCED — Лекция 8 lesson)

Explicit checklist (расширяет existing Pre-USER-GATE Walkthrough Rule в CLAUDE.md):

- [ ] **Deep latin-token scan на rendered pptx visible body** (broad regex + brand allowlist; не только narrow Russification таблица patterns) — `unique - whitelist = ∅` для narrative content.
- [ ] **6-tier image acquisition log per image** (no blanket mocks; если Tier 6/6 failed — ≥6 documented attempts).
- [ ] **Hero on s01** (≥40% area, real image via 6-tier, attribution visible).
- [ ] **Hero on s39** (≥40% area, real image via 6-tier, attribution visible).
- [ ] **Visual sweep: каждый «screenshot» claim — actual real source identifiable?** Sample 5 slides → identifiable real source URL? matches what source would show?
- [ ] **Stylized Ocean-palette card с verbatim headline ≠ real image** — это mock, FAIL.

**Если P0/P1 found — NOT present GATE.** Spawn revision, re-run pre-gate, потом present.

## 3.7g Методика подачи занятия — обязательна по фазам (ENFORCED — issue #307, 2026-11-03)

**Вынесено в [`metodika-podachi-po-fazam.md`](metodika-podachi-po-fazam.md)** (лимит в 600 строк):
таблица обязанностей по фазам 1 / 2 / 5 / 6 / 7 / 8.5 / 9 / 10, двумя колонками — поток
повествования и поток кадра, с исполнителем на каждую клетку.

Канон — [`../metodika-podachi/README.md`](../metodika-podachi/README.md), **обязательное чтение**:
`povestvovanie/` + `shov/` (чем рассказываем: сборка линии, её запись, перевод линии в кадры) и
`kadr/` + `priyomka/` (чем показываем: язык кадра, 33 формы со слотами и бюджетом знаков, ритм
показа, приёмка по 14 числовым порогам). Решение владельца 2026-11-03.
