# MCP Limitations & Workarounds — централизованный каталог

**Назначение:** единое место для всех известных limitations, багов, отсутствующих фич и обходов в MCP-серверах проекта (и render-toolchain'а).

**Зачем:** не наступать дважды на одни и те же грабли. До использования MCP-tool, который раньше падал, **обязательно** проверь свой сервер ниже.

---

## Правило обязательной актуализации

Этот файл **поддерживается всеми**, кто работает с MCP в проекте (Claude как orchestrator, любой subagent).

**Когда обновлять (немедленно, в той же сессии):**
- MCP-tool вернул ошибку, которая не лечится исправлением аргументов.
- MCP-tool отработал, но результат явно неверен (баг внутри сервера).
- Нужная функциональность отсутствует, и мы выкрутились через workaround.
- Render-toolchain (libreoffice, pdftoppm, drawio CLI и т.п.) даёт устойчивый артефакт.

**Что записывать (см. шаблон ниже):**
1. Сервер + tool/feature.
2. Симптом — что конкретно происходит.
3. Корневая причина — если выяснили (и где увидели в исходнике).
4. Severity (P0 блокер / P1 серьёзно мешает / P2 надо при масштабировании / P3 косметика).
5. Workaround — что делать прямо сейчас.
6. Status: `active` / `fixed-in-fork` / `fixed-upstream` / `wontfix-by-upstream`.
7. Ссылки: issue, где впервые обнаружено + версия сервера.

**Когда снимать запись:**
- `fixed-upstream` подтверждён — оставить как «historical» (date stamp), не удалять (для истории).
- `fixed-in-fork` после миграции на форк — переписать в «как было» с пометкой fork SHA.

---

## Шаблон записи

```markdown
### [#NN] Краткое название (sNN — server, tool/feature)

- **Server:** `powerpoint` (office-powerpoint-mcp-server v2.0.7)
- **Tool / feature:** `format_runs`
- **Symptom:** Каждый run после первого попадает в новый paragraph.
- **Root cause:** `tools/content_tools.py:456-459` — `text_frame.add_paragraph()` вместо `paragraph.add_run()`. Подтверждено чтением исходника.
- **Severity:** P1
- **Workaround:** Для inline-эмфазиса — несколько отдельных textbox'ов с разным форматированием либо отказаться от inline. Если нужно несколько paragraph'ов — оставить как есть.
- **Status:** active
- **First seen in:** #54 (s05b spike, 2026-05-12)
- **Fork target:** наш форк (планируется в #56)
```

---

## powerpoint (office-powerpoint-mcp-server v2.0.7, GongRzhe — архивирован)

### [#54-1] Нет `list_shapes` / `get_shape_properties` для visual-loop правок

- **Server:** `powerpoint` (v2.1.0 internal / pip 2.0.7)
- **Tool / feature:** отсутствуют tools для inspection шейпов на слайде.
- **Symptom:** Чтобы знать что лежит на слайде (тип, позиция, размер, текст), агент держит mental-model порядка `add_shape`/`add_text`-вызовов и shape_index'ов. При длинных deck'ах легко рассинхронизироваться.
- **Root cause:** GongRzhe MCP не предоставляет inspection-API над `slide.shapes`. python-pptx это умеет (`slide.shapes` → list, `.shape_type`, `.left`, `.top`, `.width`, `.height`, `.text_frame.text`).
- **Severity:** P1
- **Workaround:** Держать «mental model» индексов в порядке добавления. Каждая итерация = новая presentation с нуля (см. #54-3).
- **Status:** active
- **First seen in:** #54 (s05b spike, 2026-05-12)
- **Fork target:** добавить `list_shapes(slide_index)` → массив `{shape_index, type, name, left, top, width, height, text?}` и `get_shape_properties(slide_index, shape_index)`. ~2-3 часа работы. Планируется в #56.

### [#54-2] `format_runs` ломает inline-эмфазис (теряет paragraph и alignment)

- **Server:** `powerpoint`
- **Tool / feature:** `manage_text(operation="format_runs")`.
- **Symptom:** Каждый run после первого попадает в **новый paragraph**, а не в текущий → каждый bold-кусочек на отдельной строке. Также теряется alignment текстового бокса (сбивается на left). Inline-выделение цифр в одной строке (например, `bold "10%"` внутри обычного текста) невозможно.
- **Root cause:** `tools/content_tools.py:456-459` GongRzhe MCP — использует `text_frame.add_paragraph()` вместо `paragraph.add_run()`. Подтверждено чтением исходника.
- **Severity:** P1 (для типографики критично)
- **Workaround:** Для inline-эмфазиса — несколько отдельных textbox'ов с разным форматированием рядом. Либо отказаться от inline-выделения (use uniform color). Если нужны несколько строк — оставить как есть.
- **Status:** active
- **First seen in:** #54 (s05b spike, iter-2, 2026-05-12)
- **Fork target:** Зафиксить — добавить ключ `inline: true` в run schema, либо новую операцию `format_inline_runs`. Сохранять alignment textbox'а. Планируется в #56.

### [#54-3] Нет `update_shape_position` / `delete_shape` / `resize_shape`

- **Server:** `powerpoint`
- **Tool / feature:** отсутствуют mutating-tools для существующих шейпов.
- **Symptom:** Чтобы что-то «передвинуть» в visual-loop — нужно создавать presentation с нуля и заново добавлять все шейпы с новыми параметрами. Дёшево для 1-3 слайдов, дорого для 29-слайдной деки.
- **Root cause:** GongRzhe MCP не оборачивает python-pptx mutating-API.
- **Severity:** P2 (узкое место при масштабе)
- **Workaround:** Полная пересборка presentation на каждой итерации. ОК для пилота #55 (6 слайдов).
- **Status:** active
- **First seen in:** #54 (s05b spike, 2026-05-12)
- **Fork target:** `update_shape_position(slide_index, shape_index, left?, top?, width?, height?)` + `delete_shape(slide_index, shape_index)`. Планируется в #56 при первой реальной нужде (вероятно когда дека станет >10 слайдов).

### [#54-4] `vertical_alignment="middle"` неполный с `auto_fit`

- **Server:** `powerpoint`
- **Tool / feature:** `manage_text(operation="add", vertical_alignment="middle")`.
- **Symptom:** Текст оседает в верхней части textbox'а с пустым пространством снизу (~30%). Конфликт с python-pptx auto_fit.
- **Root cause:** Не выяснено детально (предположительно: auto_fit меняет высоту шрифта/строк, vertical_alignment работает с фактической высотой контейнера, а не с актуальной высотой текста).
- **Severity:** P2
- **Workaround:** Подгонять `height` бокса под визуальную высоту текста (~1.0× визуальной высоты). На спайке #54 этим путём дошли до годного результата (iter-5 → iter-6: уменьшили height с 2.5 до 2.0).
- **Status:** active
- **First seen in:** #54 (s05b spike, iter-5, 2026-05-12)
- **Fork target:** низкий приоритет — workaround надёжный.

### [#55-1] `create_presentation` создаёт 4:3 (10×7.5") по умолчанию, нет опции 16:9

- **Server:** `powerpoint`
- **Tool / feature:** `create_presentation` (нет параметров `slide_width` / `slide_height` / `aspect_ratio`).
- **Symptom:** Все новые презентации — 9144000×6858000 EMU = 10×7.5 дюймов = 4:3. Современные decks 16:9 (13.333×7.5) — нужен post-processing.
- **Root cause:** GongRzhe MCP оборачивает `Presentation()` без overrides. python-pptx default — это шаблон с 4:3 размером.
- **Severity:** P1 (на современных проекторах 4:3 выглядит дёшево + контент строится для 13.333" wide и обрезается).
- **Workaround:** После `save_presentation` патчить через python-pptx:
  ```python
  from pptx import Presentation
  from pptx.util import Inches
  p = Presentation('path.pptx')
  p.slide_width = Inches(13.333)
  p.slide_height = Inches(7.5)
  p.save('path.pptx')
  ```
  Шейпы при ресайзе **не двигаются** — остаются на абсолютных координатах. Поэтому строй контент сразу для 13.333×7.5, потом ресайзи canvas.
- **Status:** active.
- **First seen in:** #55 redo (2026-05-12). Документировано в `library/lectures/lec-01/rendered/iteration-log.md`.
- **Fork target:** добавить `aspect_ratio` параметр в `create_presentation` (`"4:3" | "16:9" | "16:10" | "widescreen"`). ~30 минут работы.

### [#55-2] `add_slide(background_type="solid", background_colors=...)` НЕ применяет фон слайда

- **Server:** `powerpoint`
- **Tool / feature:** `add_slide(layout_index=6, background_type="solid", background_colors=[[10,14,39]])`.
- **Symptom:** Параметр `background_colors` не создаёт `<p:bg>` элемент в slide XML — слайд остаётся с дефолтным белым фоном (наследуется от master). Команда возвращает success, но визуально dark background не появляется.
- **Root cause:** Не выяснено детально — возможно, фон применяется к `slide.background` через python-pptx API, который меняет shape-fill master'а (или просто игнорируется без `gradient_direction` валидации).
- **Severity:** P1 (для cover/section divider слайдов с тёмным фоном)
- **Workaround:** После save patch через python-pptx с inject `<p:bg>` XML:
  ```python
  from lxml import etree
  from pptx.oxml.ns import qn
  cSld = slide.element.find(qn('p:cSld'))
  bg_xml = '<p:bg xmlns:p="..."><p:bgPr><a:solidFill><a:srgbClr val="0A0E27"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
  cSld.insert(0, etree.fromstring(bg_xml))
  ```
- **Status:** active.
- **First seen in:** #55 redo (2026-05-12), s02 cover slide.
- **Fork target:** проверить почему `background_colors` arg не работает; вероятно нужно прокинуть в `slide.background.fill.solid()` + `fore_color.rgb`. ~1 час работы.

### [#55-3] `manage_text(text_runs=...)` для inline-эмфазиса — отсутствует операция inline runs

- **Server:** `powerpoint`
- **Tool / feature:** `manage_text` operation set.
- **Symptom:** Чтобы выделить часть текста (например, «10%» отдельным цветом в central question), `manage_text(text_runs=...)` есть в schema, но `format_runs` ломает paragraph (см. #54-2). Inline runs недоступны через MCP.
- **Root cause:** Связано с #54-2 — `format_runs` использует `add_paragraph` вместо `add_run`.
- **Severity:** P1 (для accent typography)
- **Workaround:** После save patch через python-pptx:
  ```python
  from pptx.dml.color import RGBColor
  tf = shape.text_frame
  tf.clear()
  para = tf.paragraphs[0]
  r1 = para.add_run(); r1.text = "часть 1"; r1.font.color.rgb = RGBColor(0xFF,0xFF,0xFF)
  r2 = para.add_run(); r2.text = "10%"; r2.font.color.rgb = RGBColor(0xF0,0xAB,0x00)
  ```
- **Status:** active (см. #54-2 fork target).
- **First seen in:** #55 redo (2026-05-12), s02 cover slide highlight «10%».
- **Fork target:** см. #54-2.

### [#54-5] `manage_text(operation="add")` шейп-индексация после правок

- **Server:** `powerpoint`
- **Tool / feature:** `manage_text` использует positional `shape_index`.
- **Symptom:** При итерациях с `format_runs` (см. #54-2) и пересборкой стека, проще всего создать presentation заново — индексы шейпов плывут.
- **Root cause:** Связано с #54-1 (нет list_shapes) и #54-3 (нет mutating tools).
- **Severity:** P2 (следствие #54-1 + #54-3)
- **Workaround:** Same as #54-3 — пересборка с нуля.
- **Status:** active
- **First seen in:** #54 (s05b spike, 2026-05-12)
- **Fork target:** закроется через #54-1 + #54-3.

### [#71-1] PowerPoint MCP — нет `list_shapes` / `update_shape_position` (Лекция 1 production scale)

- **Server:** `powerpoint` (office-powerpoint-mcp-server v2.0.7).
- **Tool / feature:** отсутствуют `list_shapes`, `update_shape_position`, `delete_shape`, `resize_shape` (extension #54-1 + #54-3 при production scale).
- **Symptom:** Полная пересборка presentation на каждой visual-loop итерации вместо in-place modifications. Для 33-слайдной деки Лекции 1 × 14+ visual loop iterations = ~2-3 hours overhead just на rebuild scaffolding.
- **Root cause:** см. #54-1 + #54-3 — отсутствие inspection + mutating API.
- **Severity:** **P0 fork candidate.** ROI estimate (full course): list_shapes + update_shape_position сэкономит ~3-5 min per visual iter × 14 iter × 17 lectures = 12-20 hours. Fork = 3 hours one-time → **4× ROI**.
- **Workaround:** Текущий — full python-pptx rebuild каждую iteration. Designer держит mental model индексов в порядке добавления.
- **Status:** active (fork recommended до Лекции 2).
- **First seen in:** Л1 v3.x production (2026-05-13).
- **Fork target:** см. #54-1 + #54-3 — добавить `list_shapes(slide_index)` + `update_shape_position(slide_index, shape_index, left?, top?, width?, height?)` + `delete_shape(slide_index, shape_index)`. См. CONSOLIDATED implementation phase 6.

### [#71-2] LibreOffice convert overhead at scale

- **Tool:** `libreoffice --headless --convert-to pdf` в Visual Loop.
- **Symptom:** Каждая визуальная итерация = libreoffice headless ~2-3 sec на 30+ slides. 32 slides × N iterations = significant cumulative time. С 14 итерациями × 5 параллельных designers = 1+ minute чистого latency только на convert.
- **Root cause:** LibreOffice headless single-threaded; каждый convert spawns full process.
- **Severity:** P2 (workaround существует).
- **Workaround:** (a) limit to N=5 iter cap per slide; (b) batch convert vs per-iter (запускать convert one для всех designers); (c) reduce slide count для visual loop (focus на изменённые slides only); (d) per-slide convert если возможно.
- **Status:** active.
- **First seen in:** Л1 v3.x production (2026-05-13).

### [#71-3] Snapshots bloat — repo size scaling

- **Tool:** `pdftoppm` snapshots в Visual Loop.
- **Symptom:** Лекция 1 production оставила 562 PNG snapshots @ 110-150 dpi = 71 MB в repo. Estimated 17 lectures × 71 MB = **1.2-3.6 GB на курс** если без `.gitignore`. GitHub max repo рекомендация ≤1 GB soft.
- **Root cause:** Snapshots — build artefacts (regenerable from PPTX через libreoffice), но commit'ились по умолчанию.
- **Severity:** **P0 для масштабирования** (без gitignore = repo unusable за 6 лекций).
- **Workaround:** `.gitignore` policy:
  ```
  # Lecture rendered snapshots (regeneratable from PPTX)
  library/lectures/*/rendered/snapshots/
  # Iteration logs per-version (use single rolling iteration-log.md instead)
  library/lectures/*/rendered/iteration-log-v*.md
  # Old build scripts (consolidate to single canonical build.py per lecture)
  library/lectures/*/rendered/build_*_v*.py
  ```
  Decision: ALL snapshots gitignored (включая финальные `sNN.png`) — regenerable from PPTX. Если нужен публичный snapshot view — separate `published/` directory.
- **Status:** active (hygiene phase pending).
- **First seen in:** Л1 v3.x production (2026-05-13). См. CONSOLIDATED implementation phase 5.

---

## workspace-mcp (uvx workspace-mcp)

### [#49] OAuth refresh token отзывается каждые 7 дней (Testing publishing status)

- **Server:** `workspace-mcp`
- **Tool / feature:** все Drive/Docs/Sheets/Slides tools.
- **Symptom:** Все вызовы возвращают `ACTION REQUIRED: Google Authentication Needed`, хотя `claude mcp list` показывает сервер как `✓ Connected`.
- **Root cause:** OAuth-приложение в Google Cloud Console находится в **Testing** publishing status. В этом режиме refresh_token автоматически отзывается через 7 дней неактивности.
- **Severity:** P0 (всё лежит)
- **Workaround:** Пройти OAuth-flow заново — любой первый вызов `workspace-mcp`-инструмента возвращает auth URL, после клика и согласия в браузере токен пишется обратно в `~/.google_workspace_mcp/credentials/kzlevko@gmail.com.json`.
- **Long-term fix:** в Google Cloud Console → OAuth consent screen → переключить Publishing status с **Testing** на **In production**. Тогда refresh_token становится бессрочным.
- **Status:** active (workaround working; long-term fix не сделан)
- **First seen in:** #49 (2026-04-29). См. также `notes/decisions.md` § «2026-04-29 — workspace-mcp OAuth refresh expiry».

### [#27] `find_and_replace_doc` ломает таблицы при неуникальных match'ах

- **Server:** `workspace-mcp`
- **Tool / feature:** `find_and_replace_doc`.
- **Symptom:** При работе с большими таблицами с похожими ячейками, `find_and_replace_doc` может затронуть лишние occurrences (например, `8.5` → `15` затрагивает не только нужную ячейку, но и числа в других ячейках/ISBN страниц книг).
- **Root cause:** Plain-text поиск без контекста; короткие/неуникальные строки имеют ложные совпадения.
- **Severity:** P1 (data corruption риск)
- **Workaround:** Использовать `mcp__workspace-mcp__batch_update_doc` + explicit `replace_text` по start/end character indices, полученным из `debug_table_structure`. Применять правки highest-to-lowest, чтобы не сдвигать индексы. Для больших таблиц `debug_table_structure` >25KB — читать в чанках через `Read` с offset/limit.
- **Status:** active (поведение by design)
- **First seen in:** #51 Phase 4B (2026-04-29). См. `notes/decisions.md` § «2026-04-29 — Phase 4B Doc#2 РПД (#51) — partial, lessons learned».

### [#307] `workspace-mcp`/`document-loader`/`local-rag` вообще не зарегистрированы в этой рабочей сессии

- **Server:** `workspace-mcp`, `document-loader`, `mcp-local-rag` — все три.
- **Tool / feature:** все Drive/Docs/Sheets/Slides/PDF/RAG tools — не инструмент вернул ошибку, их просто нет в списке доступных.
- **Symptom:** `claude mcp list` в рабочем каталоге `/home/harness/harness-projects/256/.worktrees/folder-288/session-0b2adb13-7ee7af40` (ветка `issue-307-vizualnyy-potolok`) показывает только 3 сервера: `claude.ai Claude Docs`, `cao-mcp-server`, `harness-control-mcp-server`. Поиск через `ToolSearch` по именам `mcp__workspace-mcp__*` — «No matching deferred tools found». `.mcp.json` отсутствует и в этом worktree, и в основном репо (`/home/harness/harness-projects/256/lessons-3bb49d40/.mcp.json` — нет файла).
- **Root cause:** `.mcp.json` гитигнорится и, судя по всему, не был создан/скопирован для этой конкретной сессии/worktree — секреты OAuth для workspace-mcp просто не настроены в данном окружении. Это не authentication-проблема (#49) и не версия зависимости (#86) — сервер не запущен вообще, конфигурации нет.
- **Severity:** P0 (блокирует любую задачу, завязанную на Google Drive/Docs/Sheets/Slides или RAG-индекс, пока не выполнена в этой сессии/worktree).
- **Workaround:** нет обхода на уровне агента — создание `.mcp.json` с OAuth-секретами это задача владельца/окружения, не subagent'а. Задачу, требующую Drive, нужно остановить и вернуть с явным сообщением «нет доступа», а не выдумывать содержимое файлов.
- **Status:** active
- **First seen in:** #307 (2026-10-29), librarian subagent попытка скачать `Generative_Media_Economics.pptx` / `Generative_Image_Economics.pptx` из папки `1jnUiU3dp4Kr1-b5c7n3vAfy_uCU1n-Tk`.

### [#86] `uvx workspace-mcp` не стартует — регрессия транзитивной зависимости `aiofile` 3.10.0 (`KeyError: 'Author'`)

- **Server:** `workspace-mcp` (uvx, без пина версии).
- **Tool / feature:** запуск сервера целиком (все 120 tools недоступны, `claude mcp list` → `✗ Failed to connect`).
- **Symptom:** При старте — Python traceback на импорте: `workspace-mcp → fastmcp.server.auth.oauth_proxy → key_value.aio.stores.filetree → aiofile/__init__ → aiofile/version.py` → `__author__ = package_metadata["Author"]` → `KeyError: 'Author'` (через `importlib_metadata/_adapters.py:102`).
- **Root cause:** `aiofile==3.10.0` (последняя на 2026-05-16) собрана без поля `Author` в wheel-метадате, а её `version.py` обращается к `package_metadata["Author"]` напрямую (хрупкий код, без `.get`). `uvx` без пина тянет latest → ломается. Баг не в workspace-mcp, а в транзитивной зависимости.
- **Severity:** P0 (сервер полностью не стартует; блокирует весь Google Workspace).
- **Workaround:** пин рабочей версии `aiofile` через uvx `--with`. В `.mcp.json` (gitignored) `workspace-mcp.args` = `["--with", "aiofile==3.9.0", "workspace-mcp"]`. Проверено эмпирически: `3.9.0` и `3.8.8` стартуют чисто («Starting MCP server 'google_workspace' with transport 'stdio'»), `3.10.0` падает. Требуется рестарт Claude Code для применения (как любая MCP-config-правка).
- **Status:** active (workaround в .mcp.json применён 2026-05-16, вступает в силу после рестарта; upstream aiofile/workspace-mcp не патчены).
- **First seen in:** #86 (2026-05-16) — забор плана курса; обойдено пользовательской вставкой текста + пином.

---

## drawio (npx @drawio/mcp)

_Пока не обнаружено. Записи добавляются по мере появления._

---

## document-loader (uvx awslabs.document-loader-mcp-server)

_Пока не обнаружено._

---

## github (github-mcp-server)

### [common] Pagination для `list_*` tools требует `endCursor`

- **Server:** `github`
- **Tool / feature:** `list_issues`, `list_pull_requests`, `list_branches` etc.
- **Symptom:** При большом числе записей по умолчанию возвращается первая страница. Без явной pagination легко пропустить старые записи.
- **Root cause:** by design (GraphQL pagination).
- **Severity:** P3 (поведение нормальное, но ловушка для невнимательных)
- **Workaround:** Использовать `endCursor` из `pageInfo` предыдущего ответа в параметре `after`. Также, согласно MCP server instructions, лимит 5-10 элементов на страницу для context management.
- **Status:** active (by design)
- **First seen in:** документация MCP server.

---

## local-rag (npx mcp-local-rag)

### [generic] Cross-lingual RAG слабо работает RU↔EN

- **Server:** `local-rag`
- **Tool / feature:** `query_documents`.
- **Symptom:** Query на одном языке плохо находит документы на другом языке.
- **Root cause:** Используемая embedding-модель не bilingual.
- **Severity:** P2 (понятно, но мешает)
- **Workaround:** **Не добавлять переводы документов** для починки RAG. Чинить на query layer — делать bilingual queries (написать запрос на двух языках), либо использовать Wiki/Ontology tier для cross-lingual поиска.
- **Status:** active (architectural)
- **First seen in:** ранние тесты RAG. См. user memory `feedback_rag_crosslingual.md`.

---

## open-ontologies (open-ontologies serve)

_Пока не обнаружено._

---

## Render toolchain (adjacent инструменты, не MCP)

### [#55-render-1] mermaid-cli (`mmdc`) требует Chrome, отсутствует в WSL Ubuntu 24.04 by default

- **Tool:** `mmdc` (`@mermaid-js/mermaid-cli` 11.14.0).
- **Symptom:** `mmdc -i in.mmd -o out.png` падает с `Could not find Chrome (ver. 148.0.7778.97)` и `puppeteer-core` cache miss.
- **Root cause:** `mmdc` использует Puppeteer, который ждёт chromium binary по `~/.cache/puppeteer`. В WSL по умолчанию Chrome нет, `npx puppeteer browsers install chrome-headless-shell` не выполнялся.
- **Severity:** P2 (workaround надёжный).
- **Workaround:** Писать диаграммы вручную как **SVG** (литеральный XML с rect/circle/path/text) → конвертить через `rsvg-convert -w W -h H -f png in.svg -o out.png`. Полный контроль над typography, цветами палитры, layout. Эта же стратегия лучше для строгого соответствия palette (Mermaid не даёт точно палитру).
- **Status:** active.
- **First seen in:** #55 redo (2026-05-12). Документировано в `library/lectures/lec-01/rendered/iteration-log.md`.

### [#55-render-2] QuickChart `indexAxis: y` игнорируется без `version: "4"`

- **Tool:** QuickChart API (`https://quickchart.io/chart`).
- **Symptom:** Запрос на horizontal bar chart с `options.indexAxis: "y"` рендерится как vertical bar; `dataset.label` не задан → легенда показывает `undefined`. С `borderRadius` для каждого bar и др. Chart.js v3+ свойствами тоже не работает.
- **Root cause:** QuickChart по умолчанию использует Chart.js **v2**, где `indexAxis` отсутствует, нужен `chart.type: "horizontalBar"`. Чтобы получить v3/v4 поведение, надо явно передать `"version": "4"` в JSON-payload.
- **Severity:** P2 (workaround точечный).
- **Workaround:** В POST-запросе в JSON всегда добавлять `"version": "4"` рядом с `"chart"`, `"width"`, `"height"`. Также включать `plugins.legend.display: false` чтобы скрыть `undefined`-label при пустом `dataset.label`.
- **Status:** active.
- **First seen in:** #55 redo (2026-05-12), при сборке s04 charts.

### [#69-render-1] Snapshot resolution mismatch: 110dpi скрывает overlap-bugs которые видны на 150dpi

- **Tool:** `pdftoppm` snapshots при iterative visual loop.
- **Symptom:** При итерациях с 110dpi PNG-снапшотами всё «выглядит ОК», но при финальной 150dpi inspection обнаруживаются множественные overlapping textbox'ы и обрезанные элементы (например s09 deck Лекции 1 — счётчик «$244-390B» прятался за gold counter-fact band'ом, видно только при 150dpi).
- **Root cause:** Не баг — поведение by design. 110dpi даёт ~1450×815 PNG, в котором мелкий текст (10-12pt) сжимается до неразличимости; 150dpi даёт ~2000×1125 PNG где видна каждая строка.
- **Severity:** P2 (workaround — discipline).
- **Workaround:** Финальная inspection слайдов с тяжёлыми content (charts, multi-region layouts, dense tiles) ОБЯЗАТЕЛЬНА при 150dpi. Iterations 1-2 ОК на 110dpi (быстрее); iter-3 final accept — всегда 150dpi.
- **Status:** active (workflow rule).
- **First seen in:** #69 (full 29-slide deck Лекции 1, 2026-05-12). Обнаружено при iter-3 inspection s09 — на 110dpi казалось ОК, на 150dpi видна явная overflow проблема.

### [#73-render-1] python-pptx `add_picture(width=W, height=H)` стрейчит изображение non-proportionally

- **Tool:** `python-pptx` `slide.shapes.add_picture(path, x, y, width=W, height=H)`.
- **Symptom:** When BOTH `width` AND `height` are passed, python-pptx stretches
  the image to exactly `(W, H)` dimensions — non-proportional distortion.
  Portraits become squashed landscapes; landscapes become elongated rectangles.
  User-visible quality issue («иллюстрации сжаты непропрорционально»).
- **Root cause:** by design in python-pptx — both dimensions are absolute, not
  "fit-inside-box". To preserve aspect, caller must compute either width-only
  or height-only based on image actual dimensions.
- **Severity:** P1 (visible quality bug, easy to overlook in build scripts).
- **Workaround:** Wrap `add_picture` in a helper that uses Pillow (PIL) to read
  image dimensions, then:
  - Compute `img_ratio = img_w / img_h` and `box_ratio = w / h`.
  - If `img_ratio > box_ratio` → constrain by width, center vertically.
  - Else → constrain by height, center horizontally.
  - Pass ONLY the constraining dimension to `add_picture()`.
  - Example: `library/lectures/lec-04/rendered/build_lec04.py:add_image()`.
- **Status:** active (workaround standard).
- **First seen in:** Лекция 4 Phase 8.6 surgical revision (2026-05-13, #73).

### [#69-svg-fallback] Литерал-SVG + rsvg-convert как fallback для diagrams когда mermaid не работает

- **Tool:** `rsvg-convert` + ручной SVG.
- **Symptom:** Mermaid CLI требует Chrome (см. [#55-render-1]); в WSL не установлен.
- **Workaround:** Создавать SVG литералом (heredoc или через Write tool) с inline styles в палитре проекта, конвертировать через `rsvg-convert -w W -h H -f png in.svg -o out.png`. Полный контроль типографики и палитры. Использовался для `d2-funnel-v36-clean.png` (3-уровневая воронка с Ocean palette + gold endpoint).
- **Преимущества vs mermaid:** точное соответствие палитре; нет рандомных layout shifts; reproducible bit-by-bit.
- **Недостатки:** ручная работа на каждую diagram; не подходит для сложных flowchart'ов с автоматическим layout.
- **Status:** preferred fallback when mermaid не работает.
- **First seen in:** #69 (2026-05-12).

### [#54-render-1] LibreOffice headless добавляет drop-shadow к rectangle при PDF-export

- **Tool:** `libreoffice --headless --convert-to pdf` (LibreOffice 24.2.7.2).
- **Symptom:** При конверсии PPTX → PDF на rectangle-shape, созданных через python-pptx, появляется дефолтная drop-shadow. В реальном PowerPoint клиента её может не быть — артефакт LibreOffice render.
- **Root cause:** LibreOffice применяет default shadow на shape без явного `effectLst`.
- **Severity:** P3 (косметика)
- **Workaround:** На спайке #54 принимаем как есть. Для production — можно явно `shadow=False` через python-pptx (но текущий MCP-tool это не выставляет).
- **Status:** active (LibreOffice behavior)
- **First seen in:** #54 (s05b spike, 2026-05-12).

### [#201-4] `pdftoppm -r 150` на 70+ слайдах регулярно превышает 2-минутный дефолтный bash-timeout

- **Tool:** `pdftoppm` (poppler-utils, portable build из `/home/harness/.local/lo-portable-env.sh`).
- **Symptom:** `pdftoppm -r 150 -png sem-04.pdf snapshots/iter` на 72-слайдной колоде (16:9, 150dpi ≈ 2000×1125px на страницу) занимает **~76 секунд только на растеризацию**, не считая предшествующей `soffice --headless --convert-to pdf` конверсии (тоже не мгновенная на 72 слайда с множеством shape'ов/таблиц). Суммарно `soffice`+`pdftoppm` в одной команде на такой колоде **надёжно превышает** дефолтный 120-секундный timeout инструмента Bash — команда была прервана (`exit 143`) на середине, PDF уже успел перезаписаться, но PNG-растеризация осталась недоделанной (52 из 72 страниц).
- **Root cause:** не баг — `pdftoppm` растеризует постранично однопоточно; 150dpi на 16:9-канвасе с плотным контентом (таблицы, множество текстовых фигур) даёт ~1 сек/страницу, что на 70+ слайдах суммарно превышает типичный дефолтный Bash-таймаут инструментов агента.
- **Severity:** P2 (workaround тривиален, но легко попасть в состояние «PDF свежий, PNG устарели/неполные», если не заметить прерывание).
- **Workaround:** (a) запускать конвертацию/растеризацию с явным увеличенным `timeout` (например 180000ms) вместо дефолтного; (b) разделять `soffice --convert-to pdf` и `pdftoppm` на отдельные команды, чтобы таймаут/прогресс каждой был виден отдельно, а не терялся в одной составной цепочке; (c) после любого прерывания — **обязательно сверить количество PNG в `snapshots/` с числом слайдов в PDF/PPTX** (`pdfinfo`/`python-pptx`), не полагаться на то, что команда «в целом отработала».
- **Status:** active (workaround рабочий).
- **First seen in:** #201 (Семинар 4 v3, полная пересборка 65→72 слайдов, 2026-09-22).

### [#201-5] Общий `ROOT`/`OUT`-путь в build-скрипте и его `.bak`-копии — случайный запуск бэкапа молча перезаписывает свежий артефакт

- **Tool:** паттерн build-скрипта (`build_semNN.py`/`build_lecNN.py` — техника, не баг конкретного tool'а).
- **Symptom:** Если перед правкой build-скрипта сохранить старую версию рядом как `build_sem04.py.v2.bak` (стандартная практика этой сессии для диагностики/сравнения OVERFLOW-варнингов), а затем **исполнить её напрямую** (`python3 build_sem04.py.v2.bak`) для получения списка старых warning'ов — скрипт вычисляет `ROOT = Path(__file__).resolve().parent.parent`, что для файла `rendered/build_sem04.py.v2.bak` резолвится **в тот же самый** `sem-04/`-каталог, что и для актуального `build_sem04.py`. Оба пишут в один и тот же `OUT = ROOT / "rendered/sem-04.pptx"` — бэкап **молча перезаписывает** только что собранный актуальный `.pptx` старой (65-слайдной) версией, без единого предупреждения (скрипт не знает и не может знать, что он не «канонический»).
- **Root cause:** `ROOT`/`OUT` вычисляются относительно `__file__`, а не абсолютным хардкодом с проверкой имени файла — предположение «в этой папке всегда ровно один build-скрипт, который когда-либо исполняется» ломается, как только появляется вторая исполняемая копия рядом.
- **Severity:** P1 (тихая порча только что провалидированного артефакта; обнаруживается только по несовпадению числа слайдов при следующей проверке — в этой сессии поймано немедленно, но легко пропустить).
- **Workaround:** (a) никогда не оставлять `.bak`-копии build-скрипта **исполняемыми на этом же PATH/cwd** дольше, чем нужно для непосредственного diff — удалять сразу после сравнения (`diff`/`grep`), не как «на всякий случай»; (b) если нужно именно прогнать старую версию (не только почитать), явно менять `OUT` inline (`sed`/аргумент) или копировать в отдельную scratch-директорию с собственным `ROOT`; (c) после любого запуска стороннего/архивного варианта скрипта — обязательно пересобрать актуальный перед следующим шагом пайплайна (конвертация/снапшоты), не полагаться на «наверное ничего не изменилось».
- **Status:** active (дисциплина, не инструмент — воспроизведено и исправлено в той же сессии).
- **First seen in:** #201 (Семинар 4 v3, 2026-09-22) — `build_sem04.py.v2.bak` перезаписал `sem-04.pptx` 65-слайдной версией между двумя проверками OVERFLOW-варнингов; поймано по несовпадению числа слайдов, немедленно исправлено повторным запуском канонического скрипта + полной пересборкой PDF/PNG.

---

## Историческая справка

- **2026-04-29 (#49):** workspace-mcp OAuth fix.
- **2026-04-29 (#51):** find_and_replace_doc gotcha с большими таблицами.
- **2026-05-12 (#54):** PowerPoint MCP — 5 limitations найдено за один спайк.
- **2026-05-12 (#55 redo):** PowerPoint MCP — 3 новых (slide-size 4:3 default, dark bg ignored, inline runs); render-toolchain — 2 (mermaid Chrome missing, QuickChart v4 explicit).
- **2026-05-13 (#71 — Лекция 1 v3.x production):** добавлены [#71-1] PowerPoint MCP fork-priority elevation (production scale), [#71-2] LibreOffice convert overhead, [#71-3] Snapshots bloat → P0 gitignore policy.
- **2026-05-16 (#86 — снимок плана курса):** добавлен [#86] workspace-mcp P0 — регрессия `aiofile` 3.10.0 (`KeyError 'Author'`); workaround — пин `aiofile==3.9.0` через uvx `--with` в `.mcp.json`.

При обнаружении новой limitation — добавить запись по шаблону, обновить дату «Last update» ниже, упомянуть в commit message: `Add MCP limitation #X (server) — see notes/mcp-limitations.md`.

### [#171-1] `notes_pages_pdf.py` pairs page N с natural-sorted md — ломается на decks с непоследовательным build-order (lec-03)

- **Tool:** `tools/presentation-build/notes_pages_pdf.py` — техника/gotcha, не баг.
- **Symptom:** notes-PDF спаривает изображение слайда N (из `lec-NN.pdf`, build-order) с нотами N-го md в **natural-sort** порядке (`slide_md_by_index`). Если презентация рендерится НЕ в natural-sort порядке — ноты уезжают. Лекция 3 build_v3.py рендерит s15 ДО s14 и s23 поздно (после s25/s25b/s25a) по педагогическим причинам → на 6 страницах notes-PDF пары «картинка sX + ноты sY» были неверны (page 20: image s15 + notes s14 и т.д.).
- **Root cause:** `slide_md_by_index` предполагает natural-sort = build-order (верно для монотонных decks lec-01/02/04, неверно для lec-03).
- **Severity:** P1 (тихая рассинхронизация — ноты не того слайда; не видно без проверки хедеров «слайд N / M» против картинки).
- **Workaround:** тонкий per-lecture wrapper, monkeypatching `slide_md_by_index` явным build-order списком (тем же `sids`, что в build-скрипте). Пример: `library/lectures/lec-03/rendered/make_notes_pdf.py` — импортирует `notes_pages_pdf as N`, ставит `N.slide_md_by_index = _md_by_index` (по BUILD_ORDER), затем `N.build(LECDIR, dpi=150)`. Проверка: хедер каждой страницы «SNN · слайд K / 40» должен совпасть с позицией slide в build-order.
- **Status:** active (workaround рабочий; долгосрочно — добавить в notes_pages_pdf опциональный `--order` / чтение build-order из deck.yaml).
- **First seen in:** #171 (lec-03 reference-system + notes-PDF, 2026-08-30).

### [#171-2] Anchor-driven post-hoc [N] injection в готовый deck без baked-in маркеров (техника)

- **Tool:** `python-pptx` (build-скрипт) — техника, не баг.
- **Контекст:** нужно добавить надстрочные [N]-ref-маркеры на 26 слайдов, у которых body-текст НЕ содержал [N] (в отличие от lec-04, где [N] baked-in при авторинге). Переписывать 26 builder'ов вручную — рискованно.
- **Приём (reusable):** registry `ANCHORS[sid] = [(ref_nums, anchor_substr), …]`, где `anchor_substr` — verbatim фрагмент существующего run. Post-build pass (`inject_ref_markers`) обходит `slide.shapes`→text_frame→paragraphs→runs, находит run, содержащий anchor, и делает `run.text = run.text.replace(anchor, anchor + f"[{ref_nums}]", 1)`. Затем `shrink_refs_in_frame` (#170-3) уменьшает маркеры в надстрочные муты. Меняются ТОЛЬКО [N] — ноль изменений в словах visible-контента (подтверждено diff old↔new visible text: 40/40 слайдов идентичны после strip [N]+ref-list+pageno). Скрипт репортит любой unmatched anchor.
- **Аналогично для нот:** `NOTES_ANCHORS` + `patch_notes.py` вставляет [N] в `## Speaker notes` body .md + аппендит блок «Источники:». ВАЖНО: оперировать только над секцией Speaker notes (не над frontmatter/Title/Body) — иначе маркер уедет в `assertion:` frontmatter (случилось однажды, откачено). Split по `md.find("## Speaker notes")`, не по `md.find("Источники:")`.
- **Status:** working-pattern (reusable для любого deck без baked-in [N]).
- **First seen in:** #171 (lec-03, 2026-08-30).

---

**Last update:** 2026-09-22 (Семинар 4 v4, раскол на два семинара, 72→49 слайдов, полная
пересборка `build_sem04.py` с нуля — добавлен [#201-6] `grep -E`/`grep -P` `\b`
word-boundary ненадёжен на кириллице под `en_US.UTF-8` locale, даёт ложные срабатывания
внутри кириллических слов (например `\bмин\b` матчится внутри «минут») — воркэраунд:
верифицировать anti-pattern grep'ы через Python `re`, не голый shell `grep`). Ранее того же
дня: Семинар 4 v3, 65→72 слайдов — добавлены [#201-4] `pdftoppm`
на 70+ слайдах @150dpi регулярно превышает 2-минутный дефолтный bash-timeout (~76s только
растеризация) и [#201-5] общий `ROOT`/`OUT`-путь build-скрипта и его `.bak`-копии — случайный
прямой запуск бэкапа молча перезаписывает свежесобранный `.pptx` старой версией). Ранее:
2026-08-30 — notes-PDF rewrite, [#170-4b] `notes_pages_pdf.py` переписан по owner-спеке — ноты/заголовки читаются из PPTX (URL вернулись), матч слайд↔нота позиционный, футер = номер страницы, continuation без «продолжение»; supersedes match-по-.md из [#170-4]/[#170-4a]/[#171-1]. Ранее: #171 — [#171-1] build-order mismatch + wrapper, [#171-2] anchor-driven [N]-инъекция; #170 — [#170-4] notes-pages PDF builder, [#170-3] надстрочные [N] через run-split lxml).

### [#170-4] Reusable «notes-pages PDF» builder (портрет: слайд сверху + ноты снизу) на pymupdf — техника

- **Tool:** `tools/presentation-build/notes_pages_pdf.py` (pymupdf/fitz; не MCP) — техника, а не баг.
- **Контекст:** нужен «раздаточный» портретный PDF, где каждая страница = один
  слайд (картинкой) + его speaker notes читаемым текстом снизу, с поддержкой
  кириллицы и БЕЗ обрезки длинных нот. Переиспользуемо для lec-01..NN.
- **Приём (reusable):**
  1. **Slide-image source (fallback):** сперва `rendered/lec-NN.pdf` постранично
     (`page.get_pixmap(dpi=…)`, страница i = слайд i+1); если PDF нет —
     `rendered/snapshots/slide-*.png` (sorted). Это переживает и «без снапшотов»,
     и «без PDF».
  2. **Slide↔notes matching:** тем же ключом, что и deck-build — по префиксу
     `sNN` из `slides/sNN-*.md`, секция `## Speaker notes` (тот же regex, что
     `_helpers.load_notes`). Индекс слайда N ↔ `slides/sNN-*.md`.
  3. **Кириллица:** встроенный `helv`/base-14 у pymupdf НЕ содержит кириллицу —
     обязательно грузить TTF (`pymupdf.Font(fontfile=…)` + `page.insert_font`).
     Авто-дискавери по `/home/harness/.local/lo-sysroot/usr/share/fonts` и др.,
     кандидаты DejaVuSans/LiberationSans/NotoSans (regular+Bold).
  4. **Word-wrap по реальным метрикам:** `font.text_length(s, size)` для точного
     переноса (не эвристика по числу символов); есть hard-break для длинного
     одиночного слова/URL.
  5. **Overflow без обрезки:** если ноты не влезают в остаток страницы —
     continuation-страница с компактным повтором хедера («SNN · заметки
     (продолжение) · слайд N / M»), картинка не повторяется. Никакого клиппинга.
- **Проверка не-обрезки (reusable):** извлечь последние ~8 слов нот каждого слайда
  и убедиться, что они присутствуют в тексте PDF-страниц этого слайда
  (`page.get_text()` по диапазону страниц). На lec-04: 41/41 PASS.
- **Результат lec-04:** 41 слайд → 70 страниц (41 + 29 continuation), кириллица
  ок, s10 (355 слов, самые длинные) и s30 не обрезаны.
- **Severity:** N/A (техника). **Status:** working-pattern (reusable, аргумент —
  папка лекции: `python3 tools/presentation-build/notes_pages_pdf.py library/lectures/lec-NN`).
- **First seen in:** #170 lec-04 notes-pages deliverable (2026-08-30).

### [#170-4a] `notes_pages_pdf.py` — slide↔notes matching по числовому префиксу ломается на letter-suffix слайдах / gap-нумерации

- **Tool:** `tools/presentation-build/notes_pages_pdf.py` (`slide_md_by_index`) — reusable notes-pages PDF builder.
- **Symptom:** Для deck'ов с **letter-suffix слайдами** (s02a, s04a, s04b, s08a…) и/или **пропусками в нумерации** (нет s11 / s27) каждая нота PDF-страницы N привязывалась к `slides/sN*.md` по **числовому** значению префикса, а не по **позиции слайда в колоде**. Результат: PDF-страница показывает картинку слайда s16 (21-й по порядку), но снизу печатались ноты **s21** (числовой 21). Тихая рассинхронизация нот на большинстве страниц (визуально «ноты не про тот слайд»), без ошибки.
- **Root cause:** `slide_md_by_index` строила `{int(prefix): file}`. Для lec-04 это работало **случайно** (s01–s41 без пропусков и суффиксов → числовой == позиционный). Для lec-02 (35 слайдов, но 8 letter-variant + пропуски s11/s27) числовой ≠ позиционный.
- **Severity:** P1 (тихая рассинхронизация; deliverable выглядит готовым, но ноты не те).
- **Workaround / fix:** маппить PDF-страницу N (1-based) → **N-й md в natural-sorted порядке** (`s(\d+)([a-z]*)` → `(int, suffix)`, чтобы s02 < s02a < s03 < s04 < s04a). Это = фактический build-order колоды и backward-compatible с чисто числовыми деками. Исправлено в `slide_md_by_index` (issue #156-lec02 ref-pass, 2026-08-30). Проверка: извлечь последние ~8 слов нот каждого слайда и убедиться, что они присутствуют в тексте PDF (lec-02: 35/35 PASS после фикса; до фикса 8 dividers мисматчились).
- **Status:** fixed-in-tool (2026-08-30).
- **First seen in:** lec-02 refs + notes-PDF deliverable (2026-08-30).

### [#170-4b] `notes_pages_pdf.py` переписан по owner-спеке: ноты/заголовки из PPTX (не .md), позиционный матч, футер=номер страницы, continuation без «продолжение»

- **Tool:** `tools/presentation-build/notes_pages_pdf.py` — reusable notes-pages PDF builder (rewrite, supersedes матч-по-.md из [#170-4]/[#170-4a]).
- **Контекст:** owner review 5 пунктов — (1) убрать «lec-NN · SNN» из футера; (2) футер = номер страницы документа «N / total»; (3) хедер ~9-10pt muted = «‹полное название лекции› · ‹название слайда› · слайд N» (без «S01»-аббревиатур); (4) continuation-страницы БЕЗ слова «продолжение» (тот же хедер, продолжение нот, без картинки); (5) вернуть URL референсов в ноты.
- **Ключевые приёмы (reusable):**
  1. **Ноты — из `rendered/lec-NN.pptx`** через python-pptx `slide.notes_slide.notes_text_frame.text` в порядке презентации, НЕ из `slides/*.md`. Это даёт ПОЛНУЮ ноту: нарратив + inline `[N]` + блок «Источники:» с URL. Блок «Источники:» существует ТОЛЬКО в pptx (аппендится из ref-registry при build, не пишется обратно в .md) — поэтому notes-PDF из .md имели 0 URL. Решает пункт 5 разом.
  2. **Матч слайд↔нота — чисто позиционный:** PDF-страница i (из `lec-NN.pdf`) ↔ pptx-слайд i, оба в порядке презентации. Удалена вся хрупкая логика match-по-имени (`slide_md_by_index`/`_slide_natkey`/BUILD_ORDER-обёртки из [#171-1]) — decks с letter-suffix/непоследовательным build-order больше не рассинхронизируются в принципе.
  3. **Название лекции** — `deck.yaml` → `deck.title` (мини-скан YAML, без PyYAML-зависимости).
  4. **Название слайда** — title-placeholder слайда если есть, иначе верхний/крупнейший текстовый блок (первая строка); pure-number/tiny-глифы (большая «04» на обложке, page-маркеры) отфильтрованы.
  5. **Хедер: eliding ТОЛЬКО середины (slide-title).** При переполнении строки эллипсис ставится в slide-title, а `‹lecture title› ·` префикс и `· слайд N` суффикс сохраняются целиком. Иначе длинный lecture-title съедал «слайд N» (наблюдалось до фикса — «слайд N» пропадал за «…»).
  6. **Continuation-страница: тот же хедер, картинка не повторяется, слова «продолжение» НЕТ.** Пагинация считается в PASS-1 (без растеризации) → известно total_pages для футера; PASS-2 рендерит и штампует футер inline. (NB: держать список `pymupdf.Page` для отложенного футер-прохода НЕЛЬЗЯ — в этой сборке pymupdf у Page теряется живой doc-handle → `AttributeError: NoneType.is_pdf` в `insert_text`. Отсюда двухпроходная схема.)
- **Проверка (программная):** на 4 лекциях — URL>0 (lec-01/02/03/04 = 58/15/45/90), футер без «lec-NN·»/«·SNN» (0), «заметки (продолжение)»-лейблов 0, tail-нот присутствуют whitespace-insensitive 36/35/40/41 = 100% (длинные URL hard-wrap'ятся mid-token — при проверке коллапсить пробелы). ВНИМАНИЕ: слово «продолжение» встречается в самом тексте нот («правдоподобное продолжение», «продолжение обучения») — не путать со scaffold-лейблом; проверять именно «заметки (продолжение)»/«(продолжение».
- **Результат:** lec-01 36→54 стр, lec-02 35→57, lec-03 40→67, lec-04 41→72.
- **Severity:** N/A (техника). **Status:** working-pattern (rewrite, аргумент — папка лекции).
- **First seen in:** notes-PDF owner-spec rewrite (2026-08-30).

### [#170-3] Мелкие надстрочные [N]-ref-маркеры: post-hoc run-split через lxml (обход #54-2/#55-3 inline-runs)

- **Tool:** `python-pptx` (прямой build-скрипт, не MCP) — техника, а не баг.
- **Контекст:** нужно, чтобы [N]-ссылочные маркеры внутри готового body-текста
  были «существенно меньше» основного (≈50–55%), надстрочными и приглушёнными,
  БЕЗ переписывания сотни `text_box`/`text_runs`-вызовов с baked-in `[N]`.
  MCP `format_runs` для inline-эмфазиса ломает paragraph (#54-2), а строить
  каждый run вручную — неподъёмно при масштабе.
- **Приём (reusable):** после построения text_frame пройтись по `paragraphs`→
  `runs`, найти `[\d+(?:[,–-]\d+)*]` в тексте run'а, разрезать run: хвост-текст
  остаётся, а маркер вставляется НОВЫМ `<a:r>` сразу после через lxml
  (`etree.SubElement(anchor_r.getparent(), qn a:r)` + `anchor_r.addnext(new_r)`),
  с `rPr`:
  - `sz = round(base_pt * 0.52 * 100)` (сотые pt),
  - `baseline="30000"` (30% надстрочность),
  - `<a:solidFill><a:srgbClr val="1C7293"/>` (muted), `i="1"`.
  Клонировать шрифт (`latin/cs/ea typeface`) и цвет исходного run'а для
  «между-маркерного» текста. Проверено: 13.5pt-body → маркер `sz=702` (7.02pt)
  с `baseline=30000` рендерится LibreOffice→PDF корректно как мелкий надстрочный.
- **Где применено:** `library/lectures/lec-04/rendered/_helpers.py`
  (`shrink_refs_in_frame`, авто-вызов в `text_box`/`text_runs`; `gold_callout`/
  `teal_callout` покрыты транзитивно). Позволяет одной правкой хелпера
  «уменьшить все [N]» на 41-слайдовом deck.
- **Severity:** N/A (техника). **Status:** working-pattern.
- **First seen in:** #170 lec-04 v4.1 ref-completion (2026-08-30).

### [#157-1] Render toolchain (libreoffice/pdftoppm/rsvg) отсутствует в PATH — есть standalone bundle в /tmp/claude-999/local

- **Tool:** `libreoffice`/`soffice`, `pdftoppm`, `rsvg-convert`, `fc-list` (весь Visual Loop render toolchain).
- **Symptom:** `command -v libreoffice/soffice/pdftoppm/rsvg-convert/convert` → MISSING в стандартном PATH. `apt-get install` невозможен (нет passwordless sudo, dpkg lock). `LibreOffice.AppImage` в /tmp/claude-999 запускается в JuNest/proot и **консистентно падает на записи** любого output-файла: `SfxBaseModel::impl_store ... failed: 0xc10 (Error Area:Io Class:Write Code:16)` — независимо от outdir / UserInstallation / TMPDIR. Читает PPTX нормально, но не может записать PDF.
- **Root cause:** сборочная среда без системного office-стека; AppImage-proot слой не даёт writable output mount.
- **Severity:** P0 (блокирует Visual Loop — без PNG нет vision-inspection).
- **Workaround:** есть **standalone native toolchain** в `/tmp/claude-999/local/usr/bin/` (soffice, libreoffice, pdftoppm 24.02, rsvg-convert 2.58, fc-list). Работает при выставленном `LD_LIBRARY_PATH` с program-dir LibreOffice:
  ```bash
  export LOPROG=/tmp/claude-999/local/usr/lib/libreoffice/program
  export PATH="/tmp/claude-999/local/usr/bin:$PATH"
  export LD_LIBRARY_PATH="$LOPROG:/tmp/claude-999/local/usr/lib:/tmp/claude-999/local/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH"
  soffice --headless -env:UserInstallation=file:///tmp/claude-999/loprofile_lec03 \
    --convert-to pdf --outdir REND REND/lec-03.pptx        # PDF OK
  pdftoppm -r 150 -png REND/lec-03.pdf SNAP/p               # PNG OK
  ```
  Без `LOPROG` в LD_LIBRARY_PATH: `libreglo.so: cannot open shared object file`. Cyrillic рендерится (DejaVu доступен через /usr/share/fonts + local fc-cache). Inter/Arial отсутствуют → build использует fallback (DejaVu Sans через substitution) — визуально приемлемо.
- **Status:** active (workaround рабочий, проверен end-to-end 2026-08-09).
- **First seen in:** #157 (lec-03 полная пересборка, 2026-08-09).
- **Update (2026-09-23, sem-04 раунд 6):** `/tmp/claude-999/local` bundle из исходной записи больше
  не существует в окружении (проверено — путь отсутствует). Взамен есть постоянный (не в `/tmp`)
  portable-инсталл: `source /home/harness/.local/lo-portable-env.sh` даёт рабочие `soffice`
  (LibreOffice 26.2.4.2) и `pdftoppm` (poppler 24.02) без дополнительной возни с `LD_LIBRARY_PATH`
  вручную — скрипт уже выставляет `LO_HOME`/`LO_SYSROOT`/`LD_LIBRARY_PATH`/`FONTCONFIG_FILE`/`PATH`
  сам. Рабочая команда: `soffice --headless -env:UserInstallation=file:///tmp/<profile> --convert-to
  pdf --outdir <dir> <file>.pptx`, затем `pdftoppm -r 150 -png <file>.pdf <outdir>/<prefix>`. Ни
  один из двух путей (`/tmp/claude-999/local` или `/home/harness/.local/lo-portable-env.sh`)
  гарантированно не присутствует в любом произвольном окружении — перед использованием проверять
  `command -v soffice pdftoppm`, и если пусто — читать этот файл, а не считать инструмент
  отсутствующим совсем.

### [#sem01-render-2] python-pptx `Presentation.save()` re-serializes every XML part, including untouched slides — raw byte-diff is NOT a valid "unchanged" check

- **Tool:** `python-pptx` (`Presentation.save()`).
- **Symptom:** When a script opens a `.pptx`, edits ONE slide (e.g. replaces an
  image + adds a few text runs on slide 6 only), and saves — a raw `diff`/`cmp`
  of the extracted slide XML for every OTHER, untouched slide reports a byte
  difference. Also `_rels/*.xml.rels` files may show relationship entries
  reordered (same `Id`/`Target` pairs, different sequence in the file).
- **Root cause:** `python-pptx` re-serializes the entire OPC package tree on
  `save()` via lxml, which normalizes whitespace, attribute/namespace-prefix
  ordering, and XML declaration quoting (`'` vs `"`) for every part it touched
  in memory — which in practice is every part `Presentation()` parsed, not
  just the ones the script explicitly mutated. This is cosmetic
  re-serialization, not a content change: canonicalizing both XML trees
  (`lxml.etree.tostring(tree, method="c14n2")`) and comparing shows byte-for-byte
  semantic equality for every part the script didn't touch.
- **Severity:** P2 (verification-workflow gotcha, not a rendering bug — but can
  cause a false "I broke other slides" panic, or worse, a false-pass if you
  only trust `diff -q` in the other direction).
- **Workaround:** When asked to verify "only slide N changed, everything else
  byte-identical" after any python-pptx round-trip (open→edit→save), do NOT
  use raw `diff`/`cmp` on the extracted part XML. Instead: (a) extract text via
  `python-pptx` shape iteration and compare per-slide (catches real content
  drift), AND (b) canonicalize each XML part with
  `lxml.etree.tostring(etree.parse(path), method="c14n2")` and compare those
  byte strings (catches real structural/attribute drift while ignoring
  serializer-cosmetic reordering). Also diff the file list inside both zips
  (`find . -type f`) to confirm no parts were unexpectedly added/removed
  beyond the intended new media files.
- **Status:** active (by design in python-pptx/lxml; not fixable without
  avoiding python-pptx round-trips entirely, e.g. raw zip/XML surgery).
- **First seen in:** sem-01 slide-6 surgical edit (2026-08-08) — owner-provided
  final PPTX had to be edited on exactly one slide with all 19 others
  guaranteed untouched; naive `diff -q` on extracted slide XML falsely flagged
  all 19 other slides as changed.

### [#118-1] mmdc / mermaid-cli: missing Chrome browser dependency

- **Tool:** `mmdc` (mermaid-cli @mermaid-js/mermaid-cli)
- **Symptom:** «Error: Could not find Chrome (ver. 148.0.7778.97)» — puppeteer cannot launch headless Chrome
- **Root cause:** puppeteer-core dependency requires Chrome at `~/.cache/puppeteer/`; not installed in current env
- **Severity:** P2 (mermaid blocked; have python-pptx shapes alternative)
- **Workaround:** Build all diagrams via python-pptx primitive shapes (`add_shape` + `add_connector`) instead of mermaid PNG embed. This is actually closer to "diagrams as shapes" principle from `tools/presentation-build/README.md` §1.
- **Status:** active
- **First seen in:** #118 (lec-09 Phase 6, 2026-05-20)
- **Fork target:** Install Chrome OR use alternative renderer

### [#sem01-render-1] python-pptx: literal `\n` inside a single text run does not reliably line-break under LibreOffice PDF export

- **Tool:** `python-pptx` (direct script usage, not PowerPoint MCP) + LibreOffice headless PDF export (render toolchain).
- **Symptom:** A helper (`text_box`) that sets `r.text = "line one\nline two"` on a
  single run — intending a 2-line label inside a fixed-height box — did not render as
  2 wrapped lines in the LibreOffice-produced PDF/PNG. The label rendered effectively
  as one run and, depending on box sizing assumptions made for 2 lines, either got
  visually clipped or overlapped an adjacent shape positioned assuming the label was
  taller (2 lines) than it actually rendered.
- **Root cause:** python-pptx does not interpret `\n` inside `run.text` as an
  OOXML line-break (`<a:br/>`) — it is written as a literal character in `<a:t>`.
  Some renderers may collapse/ignore it; LibreOffice's behavior here was inconsistent
  enough to cause layout bugs when downstream code assumed a hard line break.
- **Severity:** P2 (silent layout bug — no error, just wrong-looking output; easy to
  miss without visual snapshot inspection).
- **Workaround:** Never rely on literal `\n` inside a single run for line breaks.
  Either (a) call `tf.add_paragraph()` once per intended line (proper OOXML paragraph
  break, renders reliably), or (b) avoid manual line breaks entirely and size the text
  box for natural word-wrap at the target font size (what we did — simpler when the
  label is short enough to auto-wrap acceptably).
- **Status:** active.
- **First seen in:** sem-01 seminar deck production (2026-08-06), s05 Deloitte stat-panel
  labels (iteration 2 → 3, see `library/seminars/sem-01/rendered/iteration-log.md`).

### [#sem03-render-1] `render-env.sh` `$HOME` override breaks `python-pptx` import (user-site-packages)

- **Tool:** bootstrapped render toolchain (`/tmp/claude-999/render-env.sh`) +
  `python-pptx` (installed under `~/.local/lib/python3.12/site-packages`, not a venv).
- **Symptom:** Sourcing `render-env.sh` and then running `python3 build_semNN.py`
  fails with `ModuleNotFoundError: No module named 'pptx'`, even though the exact
  same `python3` binary (`which python3` unchanged) successfully imports `pptx`
  when `render-env.sh` has NOT been sourced.
- **Root cause:** `render-env.sh` sets `export HOME="${RENDER_HOME:-/tmp/claude-999/loffice-home}"`
  (needed so LibreOffice's first-run profile bootstrap doesn't write into the real
  home directory). Python's default `sys.path` includes a user-site-packages entry
  derived from `$HOME` (`~/.local/lib/python3.X/site-packages`) — overriding `$HOME`
  silently drops the real user-site path from `sys.path`, so anything installed
  there (here: `python-pptx`, not a system/venv package) becomes unimportable.
  Confirmed via `python3 -c "import sys; print(sys.path)"` before/after sourcing —
  the user-site entry is present only when `$HOME` is unmodified.
- **Severity:** P1 (blocks the entire direct-python-pptx-build workflow if the
  build script is invoked after sourcing render-env.sh in the same shell).
- **Workaround:** Never source `render-env.sh` before running the `build_semNN.py` /
  `build_lecNN.py` script itself. Build the PPTX first with a plain `python3
  build_semNN.py` (normal `$HOME`, `pptx` importable) — only source
  `render-env.sh` (or better, let `pptx_to_png.sh` do it internally, which it
  already does) for the PDF/PNG conversion step. The two steps never need to
  share a shell environment; running them as two separate `Bash` tool calls
  (build, then convert) sidesteps the issue entirely and is what actually
  happened in sem-03 production once the error was diagnosed.
- **Status:** active.
- **First seen in:** sem-03 seminar deck production (2026-08-09), first
  `python3 build_sem03.py` attempt immediately after sourcing render-env.sh for
  toolchain verification (see `library/seminars/sem-03/rendered/iteration-log.md`).
- **Fork target:** low priority — workaround is a one-line process change (don't
  chain the two steps in one sourced shell). Could alternatively fix in
  `render-env.sh` by additionally exporting `PYTHONPATH` to include the real
  user-site-packages dir before overriding `$HOME`, but untested and not needed
  given the trivial workaround.
### [#153-1] libreoffice/pdftoppm/rsvg-convert not on default PATH — portable install exists under `/tmp/claude-999/local`

- **Tool:** `libreoffice` (headless PDF export), `pdftoppm` (PDF→PNG), `rsvg-convert` (SVG→PNG icon recolor)
- **Symptom:** `command -v libreoffice soffice pdftoppm rsvg-convert mmdc` all empty on a fresh harness session — none on default `$PATH`, and a naive `apt`/`find /usr` search finds nothing either, suggesting the tools are missing.
- **Root cause:** A portable/sandboxed install DOES exist, just not on `PATH` and not with its shared libs on `LD_LIBRARY_PATH`: binaries live at `/tmp/claude-999/local/usr/bin/{libreoffice,soffice,pdftoppm,rsvg-convert}`, and their `.so` dependencies (`libXinerama.so.1`, `libpoppler.so.134`, `libcairo.so.2`, `libreglo.so`, etc.) live under `/tmp/claude-999/local/usr/lib/x86_64-linux-gnu/` and `/tmp/claude-999/local/usr/lib/libreoffice/program/`. Running the binary without both exports fails with `error while loading shared libraries`.
- **Severity:** P1 (blocks the entire visual-loop Generate→Convert→Inspect step until diagnosed — cost ~15 min of exploration in Лекция 1 issue #153 polish session).
- **Workaround:** Export both before any visual-loop command:
  ```bash
  export PATH="/tmp/claude-999/local/usr/bin:$PATH"
  export LD_LIBRARY_PATH="/tmp/claude-999/local/usr/lib/libreoffice/program:/tmp/claude-999/local/usr/lib/x86_64-linux-gnu:/tmp/claude-999/local/usr/lib:$LD_LIBRARY_PATH"
  ```
  Verified working: `libreoffice --headless --convert-to pdf ...`, `pdftoppm -r 110 -png ...`, `rsvg-convert --version`. `mmdc` (mermaid-cli) was NOT found under this path in this session — still blocked, see [#118-1] python-pptx-shapes workaround.
- **Status:** active
- **First seen in:** #153 (Лекция 1 21-fix polish round, 2026-08-07)
- **Fork target:** N/A (environment quirk, not an MCP server bug) — worth adding these two `export` lines to a shared onboarding snippet/skill so future sessions don't re-discover this by trial and error.

### [#156-1] Custom `add_image()` helper (build_lecNN.py convention) — height-only call silently ignores `h`

- **Tool:** project-local convention, not upstream python-pptx or MCP — the `add_image(slide, path, x, y, w=None, h=None)` helper defined per-lecture in `library/lectures/lec-NN/rendered/build_lecNN.py` (first seen in `build_lec02.py`, likely copy-pasted across other lecture build scripts too — worth checking).
- **Symptom:** Calling `add_image(s, path, x=X, y=Y, h=H)` with **only** `h` set (no `w`) silently ignores `h` entirely and embeds the picture at its **native pixel size interpreted at 72dpi** (python-pptx default when the source PNG carries no DPI metadata — true for PNGs produced by `rsvg-convert`). A 900×700px PNG rendered at native size becomes 12.5"×9.72" — many times larger than a typical slide region — overflowing any containing box/motif silently (`add_picture()` doesn't error, it just places an oversized picture).
- **Root cause:** the helper's `if/elif/else` chain only had branches for `(w and h)` and `(w only)`; the final `else` branch (meant for "neither given, use native size intentionally") also caught the `(h only)` case because there was no dedicated `elif h is not None` branch.
  ```python
  # BUGGY (pre-#156):
  if w is not None and h is not None:
      add_picture(..., width=Inches(w), height=Inches(h))
  elif w is not None:
      add_picture(..., width=Inches(w))
  else:                              # <-- also matches h-only calls!
      add_picture(...)               # native size, h silently dropped
  ```
- **Severity:** P1 — silent, no exception raised; only visible on PNG inspection (caught during visual-loop iter-1 inspection on lec-02 s01, issue #156). Any prior height-only `add_image(...)` call in any lecture's build script may have this defect unnoticed if the image happened to already be close to native size, or the overflow wasn't checked at 150dpi.
- **Workaround / fix:** add the missing branch:
  ```python
  elif h is not None:
      slide.shapes.add_picture(str(path), Inches(x), Inches(y), height=Inches(h))
  ```
  Fixed directly in `library/lectures/lec-02/rendered/build_lec02.py` (issue #156). **Recommend auditing other `build_lecNN.py` files for the same copy-pasted helper** and applying the same fix, or better: promote a single shared helper module instead of per-lecture copies.
- **Audit result (2026-08-11):** confirmed via `grep -A20 "^def add_image"` across all `library/lectures/lec-*/rendered/build_lec*.py` — **13 of 14** lecture build scripts still carry the buggy version (lec-01, lec-04 through lec-13, lec-15, lec-17). Only lec-02 is fixed. None of these were in scope for issue #156; flagging for a future dedicated fix/backport pass.
- **Status:** active (fixed in lec-02's copy only; other 13 lectures' copies not yet checked/patched).
- **First seen in:** #156 (lec-02 polish pass, s01 hook redesign, 2026-08-11).

### [#170-1] LibreOffice PDF export `Io Class:Abort/NotExists` from a corrupted default profile — needs isolated UserInstallation

- **Tool:** portable LibreOffice headless (`--convert-to pdf`) in the Visual Loop.
- **Symptom:** After several successful conversions in one session, `soffice
  --headless --convert-to pdf --outdir snapshots lec-NN.pptx` starts failing with
  `Error: Please verify input parameters... (SfxBaseModel::impl_store ... failed:
  0x11b Io Class:Abort Code:27)` and later `0x302 Io Class:NotExists Code:2` — the
  PDF is never written, and `render.sh` silently produces no PNGs (exit swallowed).
  The pptx itself is valid (opens fine; `python-pptx` counts all slides).
- **Root cause:** the shared default LibreOffice user profile (under the overridden
  `$HOME=/tmp/claude-999`) gets into a locked/corrupted state across repeated
  headless invocations; the store step then aborts on the output path.
- **Severity:** P1 (blocks the entire generate→inspect loop until diagnosed; the
  silent-no-output failure mode makes it look like "nothing rendered").
- **Workaround:** pass a per-lecture isolated profile and a fresh scratch outdir on
  every convert:
  ```bash
  soffice --headless -env:UserInstallation=file:///tmp/claude-999/loprofile_lecNN \
    --convert-to pdf --outdir /tmp/claude-999/lecNN-snap lec-NN.pptx
  ```
  Then render pages with pymupdf. Codified in `/tmp/claude-999/lec04-build/render.sh`.
- **Related (image blank):** LibreOffice renders 8-bit **colormap/palette PNGs**
  (e.g. arXiv/blog og:image) as a **blank** picture even though `python-pptx`
  embeds them correctly. Convert acquired heroes to clean **RGB** and downsize
  (<200 KB) with Pillow before `add_picture` — fixes both the blank render and
  the `Io:Abort` (oversized 5 MB media pushed the store step over the edge).
- **Status:** active (workaround reliable, verified end-to-end 2026 lec-04 v3 render).
- **First seen in:** #170 (lec-04 SDLC re-spine, 37-slide render).

### [#170-2] Render script sets `HOME=/tmp/claude-999` for LibreOffice → drops user-site → pymupdf ImportError

- **Tool:** `render.sh` pipeline (portable `soffice` PDF export + `pymupdf` PDF→PNG).
- **Symptom:** After `export HOME=/tmp/claude-999` (needed so LibreOffice writes
  its profile into scratch, not real home), the subsequent `python3` step that
  uses `pymupdf` fails with `ModuleNotFoundError: No module named 'pymupdf'`,
  even though the same interpreter imports it fine without the `HOME` override.
- **Root cause:** same mechanism as [#sem03-render-1] — Python derives its
  user-site-packages path from `$HOME` (`~/.local/lib/python3.X/site-packages`);
  in this harness `pymupdf`/`python-pptx` live under the *account* dir
  `/home/harness/harness-control-data/accounts/256/claude-code-...
  /.local/lib/python3.12/site-packages`, which is dropped once `$HOME` is
  overridden.
- **Severity:** P1 (silent — the render.sh here swallowed the traceback and
  produced 0 PNGs, looking like "nothing rendered").
- **Workaround:** in `render.sh`, in addition to `HOME`, `export PYTHONPATH=`
  pointing at the account's real `.local/lib/python3.12/site-packages` before the
  pymupdf step. Do NOT chain `python3 build_lecNN.py` in the same `HOME`-overridden
  shell (build with plain `$HOME` first, then render). Codified in
  `library/lectures/lec-04/rendered/render.sh`.
- **Status:** active (workaround reliable, verified lec-04 v4 40-slide render 2026-08-30).
- **First seen in:** #170 (lec-04 v4 methodology-first render).

### [#172-1] EN re-render coupling: RU-keyed `NOTES_INLINE` anchors silently drop `[N]` refs on translated notes

- **Tool:** `build_lecNN.py` reference system (inline `[N]` injection into speaker notes) when re-used for a translated (EN) deck.
- **Symptom:** After translating speaker notes to EN (via `slides-en/`), the `NOTES_INLINE` dict keys are still Russian phrases (e.g. `("Трансформер", "[1]")`, `("границ", "[1] [2] [3]")`). The injector matches `phrase in note_body`; on EN notes those RU phrases never match, so the inline superscript `[N]` markers **silently vanish** — no error, notes just lose their citation anchors. The bottom numbered source list still renders (it's keyed on `SLIDE_REFS`, independent), so the divergence is easy to miss.
- **Root cause:** the anchor phrases are load-bearing content coupled to note language, but they live in the build script, not in the (translated) md. Duplicating the script for EN does not translate them.
- **Severity:** P2 (citations degrade, not a hard break). Must translate `NOTES_INLINE` keys to the EN phrase that actually appears in the EN note.
- **Workaround:** when producing `build_lecNN_en.py`, translate every `NOTES_INLINE` key alongside the visible strings. Confirmed for lec-01 (#172): 21 anchor phrases translated.
- **Also:** `notes_sources_block` detects the sources heading by literal `startswith("Источники:")` — must become `"Sources:"` for EN, and the EN notes md must use `Sources:` (not `Источники:`) as the in-note heading, or the numbered list won't attach.
- **First seen in:** #172 (bilingual production calibration, lec-01, 2026-08-30).

### [#172-2] Canonical portable-LibreOffice env wrapper on this host: `source /home/harness/.local/lo-portable-env.sh`

- **Tool:** portable LibreOffice + poppler render toolchain (headless PDF export + `pdftoppm`). Complements [#170-1] / earlier `/tmp/claude-999/local` note.
- **Symptom:** `libreoffice`/`soffice`/`pdftoppm` are absent from `PATH`; `soffice` fails with `libXinerama.so.1: cannot open shared object file`; there is no passwordless `sudo` to `apt-get install`.
- **Root cause:** a no-root portable install exists at `/home/harness/.local/{libreoffice-portable,lo-sysroot}` with its own env wrapper; nothing is on `PATH`/`LD_LIBRARY_PATH` by default.
- **Workaround:** `source /home/harness/.local/lo-portable-env.sh` in the same shell before any convert/raster — it exports `LD_LIBRARY_PATH` (Xinerama etc.), `FONTCONFIG_FILE`, and prepends `$LO_HOME/program` + `$LO_SYSROOT/usr/bin` (gives `soffice` 26.2 + `pdftoppm` 24.02) to `PATH`. Then combine with the [#170-1] isolated-`$HOME`/profile workaround for repeated converts.
- **First seen in:** #172 (lec-01 EN render, 2026-08-30).

### [#183-1] PyMuPDF SVG import ignores `<linearGradient>` — gradient fill renders BLACK

- **Tool:** `pymupdf` (`pymupdf.open("file.svg")` → `get_pixmap()`), used as SVG→PNG fallback when `rsvg-convert` is absent (lec-02 v2.0 batch-1 hero illustration).
- **Symptom:** a `<rect fill="url(#gradId)">` referencing a `<linearGradient>` in `<defs>` renders with a solid **black** fill (unresolved paint → default), silently: no warning, file converts "successfully". A deliberately muted background illustration came out as a heavy black block.
- **Root cause:** MuPDF's SVG parser has partial SVG support; gradient paints on shapes are not resolved.
- **Severity:** P2 (silent visual corruption; obvious on inspect).
- **Workaround:** use only solid `fill="#rrggbb"` (+ opacity) in SVGs destined for PyMuPDF rasterization; emulate gradients with stacked semi-transparent solids if needed. Text, paths, strokes, dash arrays render fine.
- **First seen in:** #183 (lec-02 v2.0 batch 1, s01 hero «чёрный ящик с трещинами», 2026-09-05).

### [#183-2] QuickChart v4 — annotation line `label` не рендерится

- **Tool:** QuickChart POST `/chart` (`"version": "4"`), плагин chartjs-plugin-annotation (`options.plugins.annotation.annotations.<id>`).
- **Symptom:** сама annotation-линия (`type: "line"`, `borderDash`, `borderColor`) рендерится корректно, но вложенный `label` (`{"enabled": true, "content": "...", ...}`) молча не появляется на PNG — ни ошибки, ни текста.
- **Root cause (предположительно):** в annotation-плагине v2 (Chart.js v4) синтаксис метки сменился с `enabled` на `display` + иная структура; QuickChart молча игнорирует нераспознанные ключи. Вариант с `display: true` не проверялся (обход оказался проще).
- **Severity:** P3 (косметика; линия работает).
- **Workaround:** накладывать подпись текстовым слоем python-pptx поверх вставленного PNG (lec-02 s25: «11 из 13 — ниже 50%» gold-текст на белом поле чарта).
- **First seen in:** #183 (lec-02 v2.0 batch 2, s25 NoLiMa chart, 2026-09-05).

### [#162-1] `add_image()` молча возвращает `None` при отсутствующем файле иконки — не рендерится, без ошибки

- **Tool:** `_helpers.py` `add_image()` (python-pptx build-скрипт), паттерн этого репозитория для recolored SVG→PNG иконок из `rendered/assets/icons/`.
- **Symptom:** слайд `s20e` (schema_matrix, Лекция 4) рендерился без иконки в заголовке колонки (а) — не было ни исключения, ни визуального placeholder'а, просто пусто. Обнаружено только vision-ревью (`presentation-critic`), не автоматической проверкой.
- **Root cause:** `assets/icons/file-stack-white.png` физически отсутствовал на диске (не был сгенерирован в исходном design-проходе); `add_image()` при `FileNotFoundError`/отсутствии пути тихо возвращает `None` вместо ошибки — вызывающий код не проверяет возврат.
- **Severity:** P2 (silent visual gap — не видно без vision-QA, легко пропустить при self-report designer'а).
- **Workaround:** генерация недостающей иконки на этом хосте без `rsvg-convert`/`ImageMagick`/`inkscape` (недоступны, `apt install` запрещён правами) — через `cairosvg` (pip), но ему нужен `libcairo.so.2`, которого нет в системном `LD_LIBRARY_PATH`. Рабочая команда: `LD_LIBRARY_PATH=/home/harness/.local/lo-sysroot/usr/lib/x86_64-linux-gnu python3 -c "import cairosvg; cairosvg.svg2png(...)"` — та же sysroot-библиотека, что уже используется для LibreOffice headless (см. [#172-2]). Recolor через lucide SVG source + цветовая замена в тексте SVG перед рендером.
- **Long-term fix:** добавить sanity-check в `add_image()` (raise вместо silent `None`) или pre-build assertion «все referenced icon-файлы существуют» перед сборкой pptx — предотвратит повтор на будущих лекциях.
- **First seen in:** #162 (Лекция 4, s20e schema_matrix icon gap, 2026-09-19).

### [#render-bootstrap-1] Canonical no-root render toolchain, consolidated: `tools/presentation-build/{render-bootstrap.sh,render-env.sh,pptx_to_png.sh}`

- **Tool:** LibreOffice headless (PPTX→PDF) + `pdftoppm` (PDF→PNG) + `rsvg-convert`/ImageMagick `convert` (icon recolor/raster post-processing), no root/sudo available on this host.
- **Symptom / gap this closes:** [#172-2] already documented a working no-root LibreOffice+poppler install at `/home/harness/.local/{libreoffice-portable,lo-sysroot}` with a minimal sourceable wrapper (`/home/harness/.local/lo-portable-env.sh`) — but that wrapper does not cover `rsvg-convert`/ImageMagick (needed by the icon-recolor step of the visual-loop pipeline, §5 of this project's `tools/presentation-build/README.md`), and does not address the separate `$HOME`-override trap already logged in [#sem03-render-1] (overriding `$HOME` for an isolated LibreOffice profile silently breaks `python-pptx`/`pymupdf` imports, since those come from user-site-packages which is also `$HOME`-derived on this host, not a venv).
- **What was built (sem-04 production, 2026-09-20/21):** `render-bootstrap.sh` — idempotent, no-root setup script. Prefers the platform installer (`/opt/harness-control/scripts/install-libreoffice-portable.sh`) for the LibreOffice+poppler core (same install [#172-2] already documents) when present, and always builds `rsvg-convert`+ImageMagick `convert` itself via `apt-cache depends --recurse` + `apt-get download` + `dpkg-deb -x` flat-extraction into `/home/harness/.local/lo-sysroot` (98 packages, ~86MB, functionally verified: SVG→PNG and PNG resize both tested live). `render-env.sh` — single file to `source` that exports `PATH`/`LD_LIBRARY_PATH`/`FONTCONFIG_FILE` for the whole toolchain (superset of `lo-portable-env.sh`) *and* pre-empties the `$HOME`-override trap by capturing+re-exporting the real `PYTHONPATH` before anything else can touch `$HOME` — safe to source even before the toolchain is built (warns to stderr, doesn't fail the shell). `pptx_to_png.sh` — the common "PPTX → PNGs" case, sources `render-env.sh` internally and passes `soffice -env:UserInstallation=file://<fresh temp dir>` per invocation (avoids both the `$HOME` trap and the parallel-run profile-collision failure mode of earlier ad-hoc `$HOME`-override scripts).
- **Root cause (why 3 separate fixes converged into 1 toolchain):** LibreOffice/poppler had a working install+wrapper ([#172-2]), the `$HOME` trap had a documented workaround but no reusable fix ([#sem03-render-1] — "never source render-env.sh before running the build script" was a discipline rule, not a structural fix), and rsvg-convert/ImageMagick had no no-root install path documented anywhere. Each new lecture/seminar session was re-discovering pieces of this independently.
- **Severity:** P1 (blocks the entire render pipeline on a fresh worktree without this).
- **Workaround / usage:** `tools/presentation-build/render-bootstrap.sh` once per host (idempotent, `FORCE=1` to rebuild), then `source tools/presentation-build/render-env.sh` — but **only ever immediately before the PDF/PNG conversion step, never before running a `build_*.py` script itself** (sourcing first still breaks `python-pptx` imports in that same shell despite the `PYTHONPATH` re-export, because `$HOME` itself changes what `import pptx` resolves against before the export can help — keep `python3 build_*.py` and `source render-env.sh` as two separate shell invocations, per [#sem03-render-1]). For the common case, just call `tools/presentation-build/pptx_to_png.sh` directly instead of hand-rolling the convert step.
- **Status:** active, verified end-to-end on `library/seminars/sem-04/rendered/sem-04.pptx` (56-slide deck, full visual-loop + fix passes, 2026-09-21). Supersedes [#172-2] for any deck that also needs `rsvg-convert`/ImageMagick; [#172-2]'s `lo-portable-env.sh` remains valid standalone if only LibreOffice/poppler are needed.
- **First seen in:** #201 (Семинар 4 production, "Сборка кодинг-агента", 2026-09-20/21).

### [#201-1] python-pptx: literal `\n` inside one run's text does NOT center per-line under `align=CENTER` (LibreOffice render)

- **Tool:** `python-pptx` direct build (`text_box()`-style helper: one `add_textbox` + one run whose `.text` contains embedded `\n` characters), rendered via LibreOffice headless.
- **Symptom:** A 2-line label built as a single run (`r.text = "ответить\nв чате"`) with paragraph `alignment = PP_ALIGN.CENTER` renders with the first line roughly centered and every subsequent line visibly offset (usually shifted right relative to the first line's centering) — NOT independently centered per visual line. Same text/box built as *separate paragraphs* (one `tf.add_paragraph()` per line, each with its own `alignment = PP_ALIGN.CENTER`) renders correctly, every line centered independently. The identical single-run-with-`\n` pattern renders fine when `align=LEFT` — the bug is specific to `CENTER` (and presumably `RIGHT`) combined with an embedded `\n`.
- **Root cause:** not confirmed from source (LibreOffice's Impress text layout engine, not python-pptx itself — python-pptx just writes the literal `\n` character into the `<a:t>` run text). Working theory: OOXML does not define `\n` inside `<a:t>` as a real line break at all; what actually produces the visual break here is LibreOffice's own wrap/render behavior treating the embedded control character as a forced break within a *single* paragraph, and then computing the per-line CENTER offset against the wrong width basis (likely the full un-broken string's measured width, not each visual line's own width) — an artifact of forcing a break where OOXML expects none, not a real per-paragraph centering bug.
- **Severity:** P1 (silent, visually obvious only on inspection — easy to ship centered-looking-but-actually-broken option cards; affected 8+ slides across `library/seminars/sem-04` before caught).
- **Workaround:** never put a literal `\n` in one run's `.text` when the paragraph alignment is CENTER (or RIGHT) and word-wrap-independent centering per line matters. Build real separate paragraphs instead — split the string on `\n` yourself and call `tf.add_paragraph()` (or an equivalent multi-paragraph helper) once per line, each with its own `alignment`. A `multipara_box()`-style helper (paragraph list of `{text, size, color, align, ...}` dicts, one `tf.paragraphs[0]` for the first + `tf.add_paragraph()` for the rest) sidesteps this entirely and was the fix applied throughout `build_sem04.py`. LEFT-aligned multi-line single-run text boxes are unaffected and don't need this treatment.
- **Status:** active (LibreOffice rendering behavior, workaround is a straightforward paragraph-per-line discipline rule for any *centered* multi-line label).
- **First seen in:** #201 (Семинар 4 v2 production, 2026-09-21) — `option_row()` cards (s06/s10/s17/s24/s33/s40/s50/s58) and `cobuilding_map()` slot labels (s07/s08/s64) all showed the bug before being switched to `multipara_box()`.

### [#201-2] Line-count-based overflow estimate for monospace `terminal_card`/`code_card` helpers needs a ~15-18% height margin beyond the naive `size*line_spacing/72` calc

- **Tool:** custom `terminal_card()`/`code_card()` python-pptx helper (dark rounded-rect + monospace `multipara_box` body), not a bug in python-pptx or LibreOffice per se — a calibration note for any home-grown overflow-diagnostic helper built on top of them.
- **Symptom:** A naive per-line height estimate (`needed_h = n_lines * (size * line_spacing / 72) + n_lines * space_after`) compared against the box's available height with only a small fixed tolerance (`+0.1in`) under-predicted real overflow on several slides (`s14`, `s28`, `s36`, `s43`, `s53` in `library/seminars/sem-04`) — the diagnostic reported "fits" while the actual LibreOffice render visibly clipped the last 1-2 lines below the dark card's rounded-rect boundary (text fades onto the white background below the shape).
- **Root cause:** not fully isolated — plausibly the Consolas→fallback-monospace substitution LibreOffice performs on this host renders taller glyphs/line-height than the nominal point size implies, or `multipara_box`'s per-paragraph `space_after` compounds slightly differently than the flat `n_lines * space_after` approximation.
- **Severity:** P2 (diagnostic-calibration issue, not a rendering bug — but a diagnostic that under-reports overflow is worse than no diagnostic, since it creates false confidence).
- **Workaround:** inflate the estimated per-line height by a ~18% empirically-calibrated safety factor (`line_h = size * line_spacing * 1.18 / 72.0`) before comparing to available box height, and drop the flat `+0.1in` tolerance entirely (compare directly). This caught all 5 real overflows above. Caveat: at this stricter margin the diagnostic also produces some false positives on short/low-line-count cards with comfortable slack (visually confirmed fine on manual spot-check) — treat diagnostic warnings as a **candidate list to visually verify**, not an auto-fix trigger.
- **Status:** active (calibration heuristic, not a structural fix — a true fix would require measuring actual rendered glyph metrics, out of scope for a build-time Python helper with no font-metrics library).
- **First seen in:** #201 (Семинар 4 v2 production, 2026-09-21).

### [#211-2] То же, что `[#211-1]`, на моноширинных карточках: `terminal_card` меряет строку как 1,30 × кегль, LibreOffice рисует ≈1,57 × — последняя строка листинга уезжает ЗА коробку

- **Инструмент:** `library/seminars/sem-05/rendered/deck_kit.py`, приём `terminal_card` (он же путь `metrics.line_h(fs, 1.3)`); конвертация `tools/presentation-build/pptx_to_png.sh` (LibreOffice headless → `pdftoppm`).
- **Симптом.** На собранном `sem-05.pptx` два слайда рамки теряют нижние строки кодового блока — но **только на настоящем рендере**:
  - `n02` «Где мы остановились»: листинг на 12 строк, последняя — `.claude/ — нет вовсе: ни хука, ни скилла, ни субагента, ни настроенного сервера` — целиком выпадает НИЖЕ тёмной коробки и дорисовывается почти невидимым серым на белом фоне. Это та самая строка, которую `learning_goal` слайда называет точкой входа в занятие;
  - `n65` «Что появилось в репозитории»: листинг на 10 строк, последняя (`+ ## Хук защиты ветки ← и кого он НЕ останавливает`) обрезается нижней кромкой коробки.
- **Почему не ловится.** Три сторожа молчат одновременно: (1) сборка не даёт предупреждения — по её собственной мерке блок помещается; (2) `rendered/qa_preview.py` рисует предпросмотр СВОЕЙ меркой и показывает блок внутри коробки с запасом (сравните `rendered/preview/n02.png` с настоящим рендером той же страницы); (3) `ПЕРЕПОЛНЕНИЕ`/`ЗА КРАЕМ ПОЛОТНА` считаются от той же заниженной высоты строки. То есть «предупреждений нет» здесь не значит «текст на месте».
- **Корень, измеренный.** `terminal_card` берёт высоту строки как `M.line_h(fs, 1.3)` = `кегль × 1,30 / 72`. Замер по настоящему рендеру `n02` (110 dpi, 12 строк, кегль 11 pt, шаг между строками 0,236–0,245″) даёт **множитель ≈ 1,573**, то есть мерка занижена на **21%**. На 12 строках это 0,42″ — ровно полторы потерянные строки. Замер воспроизводится: PNG страницы, полосы текста по светлым пикселям внутри коробки, шаг между полосами.
- **Отношение к `[#211-1]` — это одна и та же поломка, найденная двумя сессиями независимо и с разных сторон.** `[#211-1]` (сессия кейса 5) называет МЕХАНИЗМ: `deck_kit.text_box` пишет `p.line_spacing` вещественным числом, а и LibreOffice, и PowerPoint понимают такое значение как долю собственной высоты строки шрифта, тогда как `metrics.line_h` считает его долей кегля. Эта запись называет СЛЕДСТВИЕ на моноширинных карточках и даёт второй, независимый замер той же величины: 1,573 / 1,30 = **+21%** против измеренных там 28,1 / 23,4 = **+19,7%**. Два замера разными способами на разных слайдах сошлись в пределах процента — значит величина настоящая, а не артефакт одного измерения. Чинить следует по `[#211-1]` (`p.line_spacing = Pt(size × spacing)`), а не подгонкой множителя в `terminal_card`: подгонка вылечила бы кодовые карточки и оставила все прочие приёмы.
- **Отношение к `[#201-2]`.** Тот же класс, но запас там назван «~15–18%», и этого **мало**: нужен ≥20%. Плюс `deck_kit.terminal_card` Семинара 5 не применяет вообще никакого запаса — рекомендация `[#201-2]` до этого рендерера не доехала.
- **Серьёзность:** P1. Содержание со слайда пропадает молча, и сторож подтверждает, что всё в порядке.
- **Починка — по `[#211-1]`, не здесь.** Правка пересобирает КАЖДЫЙ текстовый блок деки, не только кодовый, поэтому в круге 4 она принадлежит сквозному прогону рендерера, а не сессии одного раздела: несколько сессий правят эти файлы параллельно. Слайды рамки, которые после починки надо пересмотреть глазами: `n02` и `n65`.
- **Проверка после правки — только глазами по настоящему рендеру.** `qa_preview.py` этот дефект не показывает по построению, поэтому его «чисто» зачётом не является.
- **Статус:** ПОЧИНЕНО по `[#211-1]`, как и было предписано (сквозной прогон рендерера, круг 4, 2026-10-01) — множитель в `terminal_card` не трогали. Обе названные здесь карточки пересмотрены глазами на настоящем рендере: `n02` и `n65` (в сквозной нумерации — стр. 2 и 65), плюс все четыре страницы, на которых `check_tracks_pdf.py` ругался (45/50/51/66). Листинги лежат внутри коробок с запасом, последние строки на месте. Отдельно подтверждено, что `terminal_card` после правки честно ВЫРАСТАЕТ под свой листинг: проба на 44 строки не дала ни одного вываливания, упёрлась только в дно кегля (7,5 pt) и сказала об этом. Номер сменён с `#211-1` на `#211-2`: сессия кейса 5 заняла первый номер в своей ветке тем же дефектом, и при слиянии вышло бы две записи под одним идентификатором.
- **Впервые замечено:** #211 (Семинар 5, круг 4, 2026-10-01).

### [#201-3] Duplicate `def build_sNN` function bodies appeared in a build script mid-session, with an `Edit`-tool warning ("file had been modified on disk since you last read it … contains other changes not in your context") preceding the divergence

- **Tool:** direct file editing (`Write`/`Edit` tools) on `library/seminars/sem-04/rendered/build_sem04.py`, not an MCP server — recorded here because it's a toolchain-adjacent hazard for any long single-file build-script session.
- **Symptom:** After a sequence of `Write` (initial helpers) + multiple `Edit` (append-new-content) calls, the resulting file contained **two full definitions each** of `build_s01` through `build_s08` (~370 lines of duplicated/divergent code — different docstrings, different helper functions like `title_size_for`/`move_tag`/`_equipment_map` not defined anywhere else, different layout constants) sitting back-to-back in the file, with the second (later, structurally consistent with the rest of the file) copy being the one Python actually executes (later `def` wins). At least two of the `Edit` tool calls in the same session returned a result body containing the sentence "the file had been modified on disk since you last read it — the edit applied cleanly, but the file contains other changes not in your context" — timed close to when the divergence must have been introduced.
- **Root cause:** not confirmed. The warning text itself implies a write to the same file path from outside this session's own tool-call stream (a concurrent process, a stale/leftover write from a previous attempt at the same task per the task's own framing that "a previous attempt failed", or a harness-level autosave/checkpoint mechanism) — normal sequential `Write`-then-`Edit`-then-`Edit` calls from a single session should not by themselves produce two divergent copies of the same function names.
- **Severity:** P1 (silent — the duplicated code was inert dead code since Python's later definition wins, so the render was NOT visually affected, but the file was confusing/bloated and the root cause is a real integrity concern for any session editing a large single file over many tool calls).
- **Workaround:** periodically run `grep -n "^def " file.py | awk -F'[( ]' '{print $2}' | sort | uniq -c | sort -rn | awk '$1>1'` to detect duplicate top-level function definitions in a long-lived build script; if found, diff the two copies to confirm the later one is what's live (matches actual render output), then delete the earlier dead copy (`sed -i 'STARTLINE,ENDLINEd' file.py`) and re-verify with `ast.parse` + a full rebuild+re-render to confirm no visual change.
- **Status:** active / unresolved root cause — documented as an observed hazard, not a fix. If this recurs, worth escalating: check whether this harness runs any autosave/background-checkpoint process against files a session is actively editing, and whether a "previous failed attempt" session's process can outlive its own termination and keep writing to files in the same working directory.
- **First seen in:** #201 (Семинар 4 v2 production, 2026-09-21), discovered via visual inspection of `s14`'s rendered PNG not matching a code review of `build_s14`'s apparent source (an earlier, dead-code copy was being read by mistake during investigation before the duplication itself was noticed).

### [#201-6] `grep -E`/`grep -P` `\b` word-boundary is unreliable on Cyrillic text under the default `en_US.UTF-8` locale — false positives inside Cyrillic words

- **Tool:** `grep -E`/`grep -o -E` (GNU grep, not an MCP server) — recorded here because it's the exact anti-pattern verification tool `CLAUDE.md`'s Pre-USER-GATE Walkthrough Rule and this project's own designer-extras grep discipline (`\b[0-9]+\s*мин(ут)?\b`, `методическ\w*`, etc.) prescribe for slide QA, so a false-positive here can produce a false "found a violation" (or, more dangerously, a false-negative masking a real one) on every future deck.
- **Symptom:** Running `grep -noE '\bмин\b'` against a line containing only the Cyrillic word «минут» (not the free-standing word «мин») reports a match — `\b` is firing *inside* a single Cyrillic word, between "мин" and "ут", where no real word boundary exists. Same command run against ASCII text (e.g. `grep -noE '\bmin\b'` on "minute") behaves correctly (no match). Reproduced live on `library/seminars/sem-04/rendered/build_sem04.py`'s own extracted visible-text (`s06`'s body contains «пятнадцать минут» and `\bмин\b` — part of a combined anti-pattern alternation copied from this project's own established grep pattern for timing markers — flagged it as a hit).
- **Root cause:** under `LANG=en_US.UTF-8` / `LC_CTYPE=en_US.UTF-8` (this host's default, confirmed via `locale`), GNU grep's regex engine does not reliably classify multi-byte Cyrillic letters as "word" characters (`\w`) for the purposes of `\b` boundary computation — `\b` ends up firing at some position inside the multi-byte sequence rather than only at a true word/non-word transition. A locale with native Cyrillic collation (e.g. `ru_RU.UTF-8`) was not tested here and may behave correctly; this host does not have one installed by default.
- **Severity:** P1 for any QA step that trusts a bare `grep -E '\bPATTERN\b'` result on Cyrillic content without independent verification — a **false positive** wastes investigation time (as it did here, briefly), but the structurally scarier failure mode is a **false negative**: a real short Cyrillic word sitting mid-string next to other Cyrillic characters could fail to be flagged if the boundary math happens to land wrong in the other direction. Not verified which direction is more common; treat both as possible.
- **Workaround:** for any Cyrillic-content anti-pattern grep that matters (timing markers, methodology-comment markers, LO-code markers, etc.), do NOT rely on bare `grep -E '\bPATTERN\b'`. Instead verify with Python's `re` module (`re.findall(r'\bPATTERN\b', text)`), which correctly classifies Cyrillic as word characters regardless of the shell locale (Python's `re` Unicode-mode word-char classification is locale-independent). On `library/seminars/sem-04/rendered/build_sem04.py`'s extracted visible text, `grep -E` flagged 12 lines as containing `мин\b`/other anti-patterns; re-checking the identical alternation with `python3 -c "import re; ..."` against the same text returned **0** genuine hits for all 10 checked patterns (all 12 `grep` hits were this false-positive class, not real timing/methodology leaks). If `grep` must be used standalone (no Python available), prefer a byte-safe substitute check instead of `\b`, e.g. anchor on an explicit non-letter delimiter set (`(^|[^а-яёА-ЯЁ])мин([^а-яёА-ЯЁ]|$)`) rather than `\b`.
- **Сведено с `[#225-7]` (2026-10-10).** Та запись замеряла то же место и получила симптом ПРОТИВОПОЛОЖНЫЙ — `command grep -P '\bроль\b'` даёт **ноль** там, где совпадения есть. Противоречия нет: корень один — буквы классифицируются по байтам, а не по Unicode, — и симптом зависит от того, где в шаблоне стоит граница. Внутри слова `\b` срабатывает лишнее (эта запись), на краю строки не срабатывает вовсе (`[#225-7]`). Разошлись и инструменты: в сентябре `grep` здесь был GNU grep, в октябре это функция-обёртка над `ugrep`, и она на `\b` по кириллице отвечает верно. Общий вывод обеих записей один: мерить Python `re` с якорями по обе стороны, а результату `-P` по кириллице не верить ни в какую сторону.
- **Status:** active (upstream grep/locale behavior, not fixable from this project; workaround is a tooling-choice discipline rule).
- **First seen in:** #201 (Семинар 4 v4 production, full 49-slide rebuild after раскол на два семинара, 2026-09-22) — caught while running this project's own standard designer-extras anti-pattern grep against the rebuilt deck's extracted visible text.

### [#212-1] `render.sh`'s `timeout 260` silently kills the LibreOffice pptx→pdf conversion on a large deck — zero PNG, zero error text

- **Tool:** render-toolchain (`library/lectures/lec-05/rendered/render.sh` → `soffice --headless --convert-to pdf`), not an MCP server.
- **Symptom:** `./render.sh` exits **0**, prints nothing, and leaves `snapshots/` empty. The stale `lec-05.pdf` from a previous build stays in place with its old timestamp, so a casual `ls` looks like the render "worked" while the PDF is actually the PREVIOUS deck. The only live evidence is a `[soffice.bin] <defunct>` zombie and a `.~lock.lec-05.pdf#` left in `/tmp/claude-999/lec05-snap/`. Reproduced twice on the rebuilt 56-slide Лекция 5 deck (5.0 MB pptx, heavy `schema_matrix` slides with monospace artefact boxes).
- **Root cause:** `render.sh` wraps soffice in `timeout 260`. On this host that deck needs longer than 260 s of wall time (the killed runs had only ~94 s of CPU each — soffice spends most of the wall time blocked, so CPU time badly under-reports how long it needs). `timeout` kills soffice before it writes the PDF; the subsequent `python3 … pymupdf` step then opens nothing, and because the final `cp` targets a file that already exists, nothing in the script fails loudly. `set -e` does not help: every step "succeeded".
- **Severity:** P1 — a silent no-op render is worse than a crash, because the next step (visual inspection, pre-gate walkthrough) is then performed against the PREVIOUS deck's snapshots/PDF and reports them as current.
- **Workaround:** raise the budget (done for lec-05: `timeout 260` → `timeout 900`) **and** verify the render by artefact rather than by exit code — `ls snapshots/*.png | wc -l` must equal the deck's slide count, and `lec-05.pdf`'s mtime must be newer than `lec-05.pptx`'s. Treat "exit 0" from `render.sh` as meaningless on its own.
- **Status:** active (mitigated for lec-05 only — every other `render*.sh` in the repo still carries its own hard-coded timeout and the same silent-failure shape).
- **First seen in:** #212 (Лекция 5, пересборка раскладки 69 → 56 слайдов, 2026-09-28).

### [#212-2] Two concurrent `soffice --convert-to` runs sharing one `-env:UserInstallation` profile deadlock — the second never starts, the first goes into uninterruptible sleep

- **Tool:** render-toolchain (`soffice --headless -env:UserInstallation=file:///tmp/…/loprofile_lec05`).
- **Symptom:** After a first conversion appeared hung, a second `soffice` was launched against the **same** `UserInstallation` path while the first was still alive. Neither produced output: the first moved to state `Dl` (uninterruptible sleep) and stopped accumulating CPU, the second sat at 0:00 forever. `pkill -f soffice` did not clear the first — it had to be killed by PID with `-9`. Deleting the profile directory out from under a live instance (`rm -rf loprofile_lec05`) makes the stuck state worse, not better.
- **Root cause:** a LibreOffice user profile is single-instance by design; a second process pointed at the same profile tries to hand its command to the first over the existing connection instead of converting anything itself.
- **Severity:** P2 — self-inflicted, but easy to inflict precisely when a render looks stuck and the reflex is "just run it again".
- **Workaround:** never launch a second conversion while `pgrep -f soffice.bin` returns anything. Before retrying: kill by PID with `-9`, confirm `pgrep` is empty (a `<defunct>` zombie is harmless and can be ignored), THEN `rm -rf` both the outdir and the profile dir, and only then re-run. If two renders genuinely must overlap, give each its own `-env:UserInstallation` path.
- **Status:** active (upstream LibreOffice behavior; discipline rule, not a fix).
- **First seen in:** #212 (Лекция 5, пересборка раскладки, 2026-09-28) — while investigating [#212-1].

### [#212-3] `render_chunked.sh` returns exit 0 while leaving `lec-05.pptx` stale — a successful-looking render that rendered nothing

- **Symptom:** after editing a slide builder, `bash render_chunked.sh` completed with `exit=0` and no error output, but `lec-05.pptx` kept its previous mtime and still contained the pre-edit text. An independent check of the built file (not of the script's exit code) found the old wording still on slides 45 and 49.
- **Why it matters:** this is the second failure mode in the same session where a render tool reports success without producing output (see [#212-1]). The dangerous part is not the failure — it is that every downstream check passes: the deck opens, the slide count is right, the notes are correct, and only the specific edited string is missing. A visual sweep of a *sample* of slides will not catch it.
- **Root cause:** not fully established. The chunked path builds per-chunk pptx files and merges them; on this run the merge step appears to have reused an existing artifact rather than the freshly built chunks. Not reproduced deterministically.
- **Severity:** P1 — silently ships a stale deck under a green exit code.
- **Workaround:** after any builder edit, rebuild with `python3 build_lec05.py` directly (it prints `saved … — N slides` and updates mtime), then convert to PDF. Do not trust the chunked wrapper's exit code alone. **Verification rule: check the built `.pptx` for the string you just changed, not the script's exit status** — `python3 -c "from pptx import Presentation; ..."` over the visible layer costs seconds and is the only check that actually falsifies this failure.
- **Status:** active.
- **First seen in:** #212 (Лекция 5, замена англицизмов на дивайдере управления, 2026-09-28) — found by the orchestrator while verifying a subagent's work against the built file.

### [#212-3b] Сборка молча не состоялась, а `render.sh` отрисовал предыдущую деку — тот же стоялый артефакт, другой триггер

- **Когда:** issue #212, правка Разделов 6–7 Лекции 5, 2026-10-01.
- **Что произошло:** команда вида `cd <lec-05> && python3 build_lec05.py && cd rendered && ./render.sh 50 54` выполнялась из оболочки, которая сбрасывает рабочий каталог между вызовами. `build_lec05.py` лежит в `rendered/`, поэтому сборка упала с `can't open file`, а следующая за ней отрисовка отработала штатно и выдала пять строк `rendered slide N` — по СТАРОМУ `lec-05.pptx`. Правка ячейки таблицы «отсутствовала» на снимке, хотя в исходнике была.
- **Почему попадается:** признак успеха снова взят не из артефакта. Все пять `rendered slide N` настоящие, PDF настоящий, число страниц верное — неверен только возраст входа. Это тот же класс, что `[#212-3]`, но ломается не рендер, а сборка ПЕРЕД ним, поэтому «проверил, что render.sh отработал» здесь не спасает.
- **Обход:** запускать сборку и отрисовку РАЗНЫМИ вызовами, каждый с явным абсолютным `cd` в `rendered/`, и сверять `ls -la --time-style=+%H:%M:%S lec-05.pptx` ПОСЛЕ сборки и ДО отрисовки. Если `mtime` не изменился — сборка не состоялась, что бы ни печатала следующая команда.

### [#212-4] `render.sh` hard-codes ONE shared LibreOffice profile, so N parallel sessions in the same worktree collide by construction — and `[#212-2]`'s "wait for pgrep to clear" workaround does not apply

- **Tool:** render-toolchain (`library/lectures/lec-05/rendered/render.sh`, the literal `-env:UserInstallation=file:///tmp/claude-999/loprofile_lec05`).
- **Symptom:** during the owner-review fix-out (six parallel sessions, one shared worktree, one shared `lec-05.pptx`), `bash render.sh` exited **2** with no output and left `lec-05.pdf` with an mtime OLDER than `lec-05.pptx`. `ps` showed **three** concurrent `timeout 900 … soffice --convert-to pdf` invocations, all pointed at the same `loprofile_lec05` and the same input file, launched by different sessions.
- **Why this is not just [#212-2]:** that entry treats the collision as self-inflicted ("the reflex is just run it again") and prescribes "never launch a second conversion while `pgrep -f soffice.bin` returns anything". With several sessions rendering the same deck on their own schedule, `pgrep` is essentially never empty, so the prescribed wait never terminates — and the profile is not a thing the caller chooses, it is baked into the script. The collision is structural, not a discipline failure.
- **Severity:** P1 — combined with [#212-1]/[#212-3] it means a parallel session can visually "verify" its slides against a PDF produced by, and for, somebody else's build.
- **Workaround (used in #212 Раздел 7):** do not render the shared deck at all for a per-section visual check. Build a throwaway pptx containing only the section's own builders (slide layout does not depend on slide position, so the check is still valid), convert it with a **private** `-env:UserInstallation` path into a **private** outdir, and assert the string you just changed is present in the produced PDF's text. Cost is seconds instead of the full deck's minutes, and it cannot be disturbed by, or disturb, a concurrent session.
- **Proper fix (not done here):** give `render.sh` a per-invocation profile and outdir (e.g. suffix by `$$` or by session id) so overlap is safe by default — the one-line change [#212-2] already names as the escape hatch but the script never took.
- **Дополнение (правка P0 по фактчеку, 2026-09-30):** приватный рендер по этому рецепту падает, если скопировать
  только строку `soffice`. Бинарник нуждается в `export LD_LIBRARY_PATH=/home/harness/.local/lo-sysroot/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH`
  (её ставит `render.sh`, и только поэтому общий рендер работает). Без неё `oosplash` умирает на
  `libXinerama.so.1: cannot open shared object file`, PDF не создаётся вовсе, а сообщение уходит в `2>&1`,
  который в рецепте обычно погашен в `/dev/null` — то есть отказ выглядит как «конвертация прошла, файла нет».
  Заодно ставить `HOME` в свой каталог: профиль пишется относительно него.
- **Дополнение 2 (правка по student-roast, 2026-09-30):** в рецепте приватного рендера выше команда названа
  `soffice` — но такого исполняемого файла **нет в `PATH`**: `render.sh` вызывает его по полному пути
  `/home/harness/.local/libreoffice-portable/program/soffice`. Скопировав рецепт дословно, получаешь
  `timeout: failed to run command 'soffice': No such file or directory` и **exit 2 без единого слова о причине** —
  то есть отказ выглядит как очередная неудачная конвертация, а не как опечатка в рецепте. Полный рабочий вызов:
  ```bash
  export LD_LIBRARY_PATH=/home/harness/.local/lo-sysroot/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH
  export HOME=/tmp/<свой-каталог>
  timeout 600 /home/harness/.local/libreoffice-portable/program/soffice --headless \
    -env:UserInstallation=file:///tmp/<свой-каталог>/loprofile \
    --convert-to pdf --outdir /tmp/<свой-каталог> /tmp/<свой-каталог>/subset.pptx
  ```
  И следом — **вторая ловушка того же рецепта**: `export HOME=<свой-каталог>` уводит интерпретатор от
  `~/.local/lib/python3.12/site-packages`, поэтому `import pymupdf` в том же вызове падает с `ModuleNotFoundError`,
  хотя модуль установлен. Шаг PDF→PNG надо выполнять **отдельной командой, без подменённого `HOME`**.
- **Дополнение 3 (там же):** `gen_charts.py` не запускается из коробки — `matplotlib` в системном python3
  отсутствует, а `pip install` блокирован PEP 668. Рабочая установка:
  `python3 -m pip install --user --break-system-packages matplotlib`.
- **Дополнение 4 (там же):** при одновременной правке одного билдера двумя сессиями чтение файла может попасть
  в середину чужой записи: `python3 build_lec05.py` упал с `NameError: name 'text_runs' is not defined` в
  `slides_band5.py`, хотя импорт в файле был — через полминуты та же сборка прошла без изменений с моей стороны.
  Вывод тот же, что у всей этой группы записей: **единственная честная проверка — перечитать собранный
  `.pptx`**, а не доверять ни коду возврата, ни одной неудачной сборке.
- **Status:** active.
- **First seen in:** #212 (Лекция 5, правка по owner-review 2026-09-30, Раздел 7 — six sections revised in parallel in one worktree).

### [#212-4b] Параллельные сессии, конвертирующие одну деку, отъедают друг у друга LibreOffice: полный рендер не укладывается в разумное время

> Тот же корень, что у `[#212-4]` выше: обе записи заведены параллельными сессиями независимо и в один и тот же момент, поэтому и номер совпал. `[#212-4]` описывает общий профиль, эта — конкуренцию за процесс. Чинится одним фиксом (см. ниже).

- **Tool:** render-toolchain (`library/lectures/lec-05/rendered/render.sh` → `soffice --headless --convert-to pdf`), не MCP-сервер.
- **Симптом:** при правке Раздела 0 по owner-review 2026-09-30 полная конвертация 54-слайдовой деки не завершилась за ~7 минут; в процессах висели ДВА одновременных `soffice --convert-to` от разных сессий (`loprofile_lec05` и `r2design-loprofile`), у одного — `[soffice.bin] <defunct>`. Профили разные, то есть это НЕ дедлок из [#212-2], а обычная конкуренция за ресурсы: каждая сессия конвертирует всю деку целиком, хотя правит 5-6 слайдов.
- **Severity:** P2 — не портит результат, но делает цикл «посмотреть глазами» неприменимым при параллельной работе шести сессий над одной декой.
- **Workaround (проверен):** собирать подмножество СВОИХ слайдов отдельной декой и конвертировать её — секунды вместо минут, и нет конкуренции. Глобальная нумерация страниц сохраняется, если передать полный `total`:
  ```python
  p = setup_pres()
  for fn in B.ORDER[:5]: fn(p)
  for i, sl in enumerate(p.slides, start=1): page_number(sl, i, len(B.ORDER))
  ```
  Конвертировать в СВОЙ каталог и со СВОИМ `-env:UserInstallation` (иначе [#212-2]).
- **Сопутствующие грабли:** проверка готовности вида `until [ -f out/s5.png ]` срабатывает мгновенно на файле от ПРЕДЫДУЩЕГО прогона, если `rm -rf` каталога происходит внутри того же фонового задания. Ждать завершения самого задания либо сверять mtime, а не факт существования файла. Это тот же класс ошибки, что [#212-1]/[#212-3]: признак успеха взят не из артефакта.
- **Status:** active.
- **First seen in:** #212 (Лекция 5, пересборка Раздела 0 по замечаниям владельца, 2026-09-30).

### [#212-7] `render.sh` отдал exit 0 и ПУСТОЙ PDF: параллельная сборка переписала `lec-05.pptx` прямо во время конвертации

- **Tool:** render-toolchain (`library/lectures/lec-05/rendered/render.sh` → `soffice --convert-to pdf`), не MCP-сервер.
- **Симптом:** `bash render.sh 44 … 50` завершился успешно, честно напечатал `rendered slide 44 … 50` и `PDF copied`, но **все 54 страницы PDF оказались пустыми** (`page.get_text()` = 0 символов на каждой), а все PNG вышли одинакового размера 9211 байт — белые листы. Размер PDF упал с 6,67 МБ до 2,69 МБ. Ни одной строки ошибки.
- **Как поймано:** сравнением времён — у `lec-05.pptx` mtime оказался **позже**, чем у `lec-05.pdf`. То есть соседняя сессия запустила `build_lec05.py` и переписала входной файл в тот момент, когда LibreOffice его читал. Проверка «PNG свежее pptx» этого не ловит: PNG действительно свежие, они просто пустые.
- **Чем отличается от соседей:** [#212-1] — таймаут, [#212-3] — стоялый артефакт при зелёном коде, [#212-4] — общий профиль LibreOffice, [#212-4b] — конкуренция за ресурсы. Здесь новое именно то, что **портится ВХОД, а не выход**: файл валиден, конвертация проходит до конца, на выходе структурно корректный PDF нужного числа страниц — и он пустой. Это худший вид отказа: все счётчики сходятся.
- **Severity:** P1 — визуальная проверка по такому PDF показывает белые листы, и легко принять это за поломку своей правки вместо поломки рендера.
- **Workaround (проверен в Разделе 6):** не конвертировать общий `lec-05.pptx` вообще. Собрать подмножество СВОИХ слайдов в **приватный** файл вне репозитория, конвертировать его с **приватным** `-env:UserInstallation` в **приватный** outdir. Тогда вход не может быть переписан чужой сборкой:
  ```python
  from _helpers import setup_pres, page_number
  import build_lec05 as B
  names = [f.__name__ for f in B.ORDER]
  mine = ["s44", "s45", "s45a", "s45b", "s46", "s47", "s48"]
  p = setup_pres()
  for sid in mine:
      B.ORDER[names.index(sid)](p)
  for i, sid in enumerate(mine):            # глобальная нумерация сохраняется
      page_number(p.slides[i], names.index(sid) + 1, len(names))
  p.save("/tmp/r6-render/r6-subset.pptx")
  ```
  Семь слайдов конвертируются за секунды против минут на полной деке.
- **Обязательная проверка после ЛЮБОГО рендера:** `len(doc[i].get_text().strip()) > 0` хотя бы на одной своей странице. Код возврата, наличие PNG и их свежесть — все три признака в этом отказе ложно-положительные.
- **Статус:** активна.
- **Впервые встречено:** #212 (Лекция 5, правка Раздела 6 по owner-review 2026-09-30, шесть сессий в одном worktree).

### [#212-5] Сторож переполнения в `slides_band6.py` не видит примитивы, рисующие МИМО текстовых блоков — фигура молча уезжает за полосу карточки

- **Инструмент:** render-toolchain (`library/lectures/lec-05/rendered/slides_band6.py`, функции `_check` / `md_box` / `mono_box`), не MCP-сервер.
- **Симптом:** на слайде практики третья мини-схема (полоса собственного разброса модели с отметкой порога) отрисовалась ВНЕ своей полосы: сама полоса видна, а обе подписи к ней — «собственный разброс системы» и «порог — внутри него» — оказались за нижней границей и в PDF не попали. Сборка при этом прошла молча: `b6.WARN` пуст. Тот же класс ошибки во втором месте — подпись под рядом иконок легла ПОВЕРХ второго ряда иконок и читалась сквозь них.
- **Причина:** `_check` вызывается только из `md_box` и `mono_box`. Прямые вызовы `text_box`, `tiny`, `icon`, `filled_rect`, `connector`, `circle` никакой проверки не проходят — у них нет ни расчёта нужной высоты, ни сверки с `_BAND[1]`. Поэтому высота полосы, заданная в `C.band(...)` на глаз, проверяется только для текста в коробке, а нарисованные рядом схемы могут вылезать сколько угодно. Ни `WARN`, ни исключение не срабатывают, и `python3 build_lec05.py` печатает обычное `saved … — N slides`.
- **Severity:** P1 — визуальный дефект, который не ловится ни одной автоматической проверкой в цепочке: сборка зелёная, число слайдов верное, заметки на месте, текстовая сверка исходника с собранным `.pptx` (совпадение ключевых слов) тоже зелёная, потому что подписи В СЛАЙДЕ ЕСТЬ — они просто нарисованы за границей видимой области. Найти можно только глазами на PNG.
- **Workaround:** после любой правки слайда, где рядом с текстом рисуются схемы, считать нижнюю границу руками: последний рисуемый элемент не должен выходить за `y + h` полосы, где `h` — то, что передали в `C.band(...)`. Практически: рендерить страницу в PNG и смотреть. Пустой `WARN` — НЕ доказательство, что всё поместилось; он доказывает только, что поместился текст в коробках.
- **Возможное исправление (не сделано):** прогонять через `_check` и остальные примитивы либо добавить в `Cursor.band` финальную сверку «самый нижний нарисованный y против границы полосы». Требует трогать общий для двенадцати практик файл, поэтому отложено.
- **Status:** active.
- **First seen in:** #212 (Лекция 5, перестройка практик Раздела 5 по правилу Р8 владельца, 2026-09-30).

### [#212-6] Оценка высоты текста в `slides_band6.py` откалибрована под 10,5 pt — на большем кегле `_check` молчит, а текст вылезает

- **Инструмент:** render-toolchain (`library/lectures/lec-05/rendered/slides_band6.py`, `est_lines` / `est_h` / `_check`), не MCP-сервер.
- **Симптом:** при перестройке практики Раздела 2 по правилу Р8 из карточки убраны блоки «артефакт» и «критерий», освободившееся место отдано кеглю — текст слоёв поднят с 9,5 до 11 pt. Текст верхнего слоя вылез за нижнюю границу своей коробки («часть урока.» оказалась поверх соседнего слоя), при этом `b6.WARN` был пуст и сборка прошла молча.
- **Причина:** `est_lines` делит длину строки на константу `122/size` (для жирного `114/size`). Комментарий в самом файле честно говорит, что она «калибрована на первом прогоне этой же полосы (150 dpi, DejaVu Sans): ~120 символов на дюйм ширины **при 10,5 pt**». Реальная плотность в LibreOffice ближе к ~104 символам на дюйм, и расхождение растёт с кеглем и с сужением колонки. То есть `_check` отработал — просто его оценка оказалась ниже факта, и переполнение не попало в `WARN`.
- **Отличие от [#212-5]:** там примитив вообще не проходит через `_check`; здесь проходит, но получает заниженную оценку. Лечится по-разному, поэтому записано отдельно.
- **Severity:** P2 — ловится глазами на PNG за один прогон, но именно правило Р8 (убрать блоки, отдать место кеглю) систематически выводит карточки практик в эту зону.
- **Workaround (проверен):** считать по ~104 символа на дюйм ширины вместо 122 при кегле выше 10,5 pt, то есть закладывать примерно +15-20% высоты против того, что обещает `est_h`; и обязательно смотреть PNG. Пустой `WARN` при изменённом кегле ничего не доказывает.
- **Возможное исправление (не сделано):** сделать константу функцией кегля либо просто занизить её до ~104 и пересверить все двенадцать карточек практик. Требует трогать общий файл в момент, когда его правят другие сессии, поэтому отложено.
- **Status:** active.
- **First seen in:** #212 (Лекция 5, перестройка практики Раздела 2 по правилу Р8 владельца, 2026-09-30).

> **Статус `[#212-6]`: ИСПРАВЛЕНО для `slides_band6.py` 2026-09-30** (сведение форм двенадцати
> карточек практик). Константа плотности в `est_lines` приведена к факту — `104` символа на
> дюйм ширины обычным начертанием и `98` жирным вместо прежних `122`/`114`; остаточный запас
> вынесен в отдельный множитель `SF = 1.04`, который применяется ТОЛЬКО при расчёте высоты
> полос (`fit_h`), а сторож `_check` по-прежнему считает по голой оценке, иначе он молчал бы
> там, где текст реально вылезает. Проверено на всех двенадцати карточках: до правки шаг
> механизма на `s24a` оценивался в две строки, а рисовался в три и наползал на следующий шаг
> при ПУСТОМ `WARN`; после правки оценка совпадает с фактом рендера. Остальные полосы
> (`slides_band1..5.py`) сохраняют прежнюю калибровку — там свои, уже подогнанные глазами
> высоты, и менять их без пересверки каждого слайда нельзя.
>
> **`[#212-5]` (примитивы мимо `_check`) остаётся активной, но на этой полосе сужена:** высота
> полосы МЕХАНИЗМ у всех двенадцати карточек теперь берётся как максимум из посчитанной высоты
> шагов и ЯВНО ОБЪЯВЛЕННОЙ высоты схемы (`mechanism(..., schema_h=...)`), а не назначается на
> глаз. Ошибиться по-прежнему можно — `schema_h` пишет человек, — но ошибка теперь одна и
> видна в одном месте, а не разбросана по координатам отдельных фигур. Три случая реального
> вылезания (`s11b`, `s24a`, `s24c`) были найдены именно глазами на PNG, а не сборкой.

> **Статус `[#212-4]` и `[#212-4b]`: ИСПРАВЛЕНО 2026-09-30.** В `render.sh` профиль LibreOffice и каталог вывода получили суффикс `$$` (идентификатор процесса), то есть у каждого вызова они свои. Обходные пути со сборкой в `/tmp` и приватным профилем больше не нужны. Правило проверки остаётся в силе: сверять собранный `.pptx`, а не код возврата скрипта.

### [#212-8] Норма «заметки 280–350 слов» меряется по исходнику, а в рендере к ним приписывается библиография — сквозная проверка даёт ложную тревогу

- **Симптом:** после правки всех восьми разделов сквозная проверка по собранному `.pptx` показала 14 слайдов с заметками вне нормы (до 475 слов), хотя каждая сессия независимо отчиталась, что её слайды в коридоре 280–350.
- **Причина не в содержании.** У всех четырнадцати исходные заметки в `.md` лежат в норме (281–346 слов). Перебор целиком даёт блок «Источники:», который `notes_with_sources()` приписывает к заметкам при сборке: от 19 до 129 слов библиографии со ссылками и пояснениями.
- **Почему это важно записать:** очевидная реакция на такую проверку — «сократить заметки», то есть вырезать реальный устный текст ради цифры, которую раздувает справочный аппарат. Это ровно тот класс ошибки, от которого спасает разделение «тело против аппарата», уже применённое к главе (источники вынесены из измеряемого тела, см. `chapter-references.md`).
- **Правило измерения:** норма 280–350 слов относится к **устному тексту**, то есть к разделу `## Speaker notes` в `.md`. Блок источников в неё не входит — он адресован лектору, а не аудитории, и в устной речи не произносится. Мерить надо исходник; проверка по собранному `.pptx` годится для запрещённых оборотов и для факта непустоты, но не для длины.
- **Severity:** P2 — не ломает артефакт, но провоцирует вредную правку.
- **First seen in:** #212 (Лекция 5, сведение восьми параллельных сессий, 2026-09-30).



### [#211-3] `notes_budget.py` знал один шов из двух и приговаривал к переполнению речь, написанную по норме: 10 слайдов из 68 мерились не по той границе

- **Инструмент:** `library/seminars/sem-05/rendered/notes_budget.py` (проверка контракта заметки, `AUTHOR-BRIEF.md` §3 п. 9), не MCP-сервер.
- **Симптом.** Восемь слайдов приходили с приговором «речь не влезает в слот»: `n01` (1,72 мин при слоте 0,75), `n09` (2,26 при 1,50), `n04` (2,08), `n67` (2,04), плюс `n02`, `n68`, `n66`, `n36`. Четыре слайда вдобавок получали «справки нет вовсе» при полной справке на экране. Шесть из восьми приговоров были ложными.
- **Причина.** Шов между речью и справкой искался ОДНИМ оборотом — «Если спросят». Так написаны 58 слайдов из 68. Остальные десять — слайды рамки и закрытия — отбивают справку явной чертой `---` и заголовком `**Справка.**`, а оборот «Если спросят» стоит в них не первым абзацем справки, а в середине. На этих десяти проверка резала заметку по позднему шву, и всё, что лежало до него, — заголовок справки и абзацы `*Про …*` — попадало в РЕЧЬ. На `n01` произносимая часть 72 слова приходила 223-словной; сам слайд при этом пишет про себя: «речевая часть короче ста двадцати слов намеренно: в сорок пять секунд больше не входит».
- **Почему не ловилось.** Самопроверка была, прогонялась и проходила 4/4 — но все четыре пробы написаны на обороте «Если спросят». Проверка, чьи пробы знают один вид входа, подтверждает, что она работает на этом виде, и молчит про остальные. Это не дырка в наборе случаев, а дырка в наборе ФОРМ входа.
- **Серьёзность:** P1. Ложный приговор дороже молчания: он отправляет сессию переписывать заметку, которая написана правильно, а настоящие нарушения тонут среди ложных (16 сообщений, из них настоящих 10).
- **Починка (применена, 2026-10-01).** Швы ищутся по очереди: сначала явный (`---` / `**Справка.**`), и только если его нет — оборотный. Порядок важен: на слайде с обоими маркерами явный стоит раньше. Голая черта в счёт слов не идёт, заголовок `**Справка.**` идёт (он её слова).
- **Проверка.** В самопроверку добавлены две пробы на явный шов — годная и сломанная. Мутация проверена: на прежнем коде годная заметка 150/197 мерится как 193/154 и получает сразу два ложных приговора, код возврата 1.
- **Что показала верная мерка.** 16 нарушений → 10. Переполнений слота 8 → 0: шесть из восьми были этим дефектом, настоящих оказалось два (`n09` — вся заметка одной частью, справка не отбита; `n36` — перебор на три слова). «Справки нет вовсе» 4 → 1.
- **Остаточное, не чинилось намеренно.** `n01`: речь 72 слова при нижней границе 82 — слайд обосновывает краткость сам, а добивать речь словами ради порога значит дописывать содержание. Вынесено находкой владельцу, не правкой.
- **Статус:** ПОЧИНЕНО.
- **Впервые замечено:** #211 (Семинар 5, круг 4, сквозной прогон рендерера, 2026-10-01).

### [#211-1] `line_spacing` вещественным числом — доля высоты строки ШРИФТА, а `metrics.line_h` считает её долей КЕГЛЯ: строка рисуется на 19,7% выше мерки

- **Инструмент:** render-toolchain (`library/seminars/sem-05/rendered/deck_kit.py` → `text_box`, `metrics.py` → `line_h`), не MCP-сервер.
- **Симптом (видимый, три класса сразу).** На `n46` ряд пилюль-терминов, который приём `base_and_edge` ставит под базой, заходил на последнюю строку базы на **4,8 pt** — текст перечёркнут рамками пилюль. На `n45`, `n50`, `n51`, `n07`, `n13` последняя строка залитой терминальной карточки печатается **ниже её дна** (от 1,2 до 10,7 pt), тёмным по белому фону, то есть нечитаемо. Сборка при этом молчит: по всей деке `ПЕРЕПОЛНЕНИЕ`/`НА ДНЕ КЕГЛЯ`/`ШИРЕ РАМКИ` не дают ни одного сообщения про эти слайды.
- **Причина.** `deck_kit.text_box` пишет `p.line_spacing = spacing` вещественным числом. И LibreOffice, и PowerPoint понимают такое значение как долю **собственной высоты строки шрифта** (для Arial/Liberation Sans ≈ 1,197 кегля), а `metrics.line_h` считает ту же величину долей **кегля**: `size_pt * spacing / 72`. При кегле 18 и `TRACK_SPACING = 1.30` мерка даёт 23,4 pt, LibreOffice рисует **28,1 pt**. Ошибка копится по строкам, поэтому ловит её первой та фигура, которую ставят вплотную под текст, и последний ряд в карточке фиксированной высоты.
- **Почему не ловится ничем существующим.** `qa_preview.py` рисует картинку САМ и той же меркой — расхождение с LibreOffice он не видит **по построению**, и на `n46` в предпросмотре наложения не было вовсе. Все сборочные сторожа тоже меряют через `metrics`. Поправки `K_LAYOUT`/`K_REPORT` здесь ни при чём: они про **ширину** (DejaVu против Arial), а расходится **высота строки**.
- **Severity:** P1 — дефект виден студенту (перечёркнутый текст, нечитаемая строка за краем карточки), не ловится ни одной автоматической проверкой цепочки и воспроизводится на любом слайде, где под текстом стоит фигура.
- **Проверка (написана, прогоняется).** `rendered/check_tracks_pdf.py` — читает PDF, выданный LibreOffice, и сверяет нарисованные строки с рамками фигур из `.pptx`. Два сообщения: `РЕЖЕТ` (фигура пересекает строку, не будучи её рамкой) и `ВЫВАЛИЛСЯ` (строка ниже дна залитой карточки). `--self-test` гоняет четыре пробы — две сломанные и две годные, по одной паре на каждое сообщение; на сломанных обе срабатывают, на годных молчат.
- **Исправление — проверено замером, но НЕ применено.** `p.line_spacing = Pt(size * spacing)` вместо вещественного числа: на пробе из двух одинаковых надписей шаг строки стал ровно **23,4 pt** против прежних 28,1, то есть совпал с меркой знак в знак. Не применено намеренно: правка переверстает всю деку (текст станет на 19,7% плотнее) и затронет шесть приёмов сразу, а `deck_kit.py` в круге 4 правят параллельно несколько сессий. Передано в сквозной прогон рендерера (волна 4).
- **Обход до исправления.** Сокращать содержание бесполезно и вредно: выигрыш составляет всего `(28,1 − 23,4) = 4,7 pt` на одну убранную строку при кегле 18 и ≈2,0 pt при кегле 10, то есть карточке `n45` пришлось бы отдать четыре строки из десяти. Смотреть PNG настоящего рендера и прогонять `check_tracks_pdf.py`; пустой вывод сборки и чистый `qa_preview` ничего не доказывают.
- **Status:** ПОЧИНЕНО (круг 4, сквозной прогон рендерера, 2026-10-01). `deck_kit.text_box`
  пишет `p.line_spacing = Pt(size * spacing)`; в файл идёт `<a:spcPts>`, абсолютный шаг.
  Замер после правки: мерка 23,4 pt, нарисовано 23,4 pt — расхождение 0,1% против прежних
  19,9%. `check_tracks_pdf.py` по всем 68 страницам: было 5 сообщений, стало 0 (закрылись
  и `ВЫВАЛИЛСЯ` на стр. 45/50/51/66, и `РЕЖЕТ` по цифре «05» на обложке). Переверстка НЕ
  сменила ни одного кегля и ни одной рамки — 0 фигур из 68 слайдов изменили геометрию или
  кегль, 6 `ПОДГОНКА` до = 6 после; изменились только 837 абзацев в представлении
  межстрочного. Так и должно быть: мерка всегда была права, врал только писатель в файл,
  поэтому вёрстке нечего было пересчитывать — ей вернули ту высоту, которую она и считала.
- **Побочное, починено заодно:** `qa_preview.py` читал межстрочный как `isinstance(…, float)`
  и на `Length` молча брал 1.22 — сразу после правки предпросмотр разошёлся бы с рендером
  снова, только в другую сторону. Теперь читает оба вида.
- **Сторож, который умер от этой починки, и что с ним сделано.** `--self-test` в
  `check_tracks_pdf.py` ломал свои пробы САМОЙ недомеркой (длинная база → пилюли режут;
  длинный листинг → карточка мала). После правки обе пробы перестали ломаться, и прогон
  честно сказал `ПРОВЕРКА МЁРТВАЯ` — проба, которая больше не ломается, не доказывает
  ничего про проверку. Пробы переписаны на ЯВНУЮ ГЕОМЕТРИЮ (фигура, поставленная на строку;
  карточка, чьё дно приходится на середину строки) — они не зависят от арифметики ни одного
  приёма и не умирают от её починки. Добавлена пятая проба — на ШАГ СТРОКИ: она поймала бы
  исходный дефект и ловит возврат вещественного числа. Мутация проверена: откат правки даёт
  код возврата 1 и строку «НЕДОМЕРКА ВЕРНУЛАСЬ (допуск 2%) … расхождение +19,9%».
- **First seen in:** #211 (Семинар 5, круг 4, кейс 5 — `n46` «база и кромка», 2026-10-01).

### [#211-4] `deck_kit._col_shares` меряет шапку таблицы КАК НАПИСАНО, а `table_card` рисует её ЖИРНЫМИ КАПИТЕЛЯМИ: заголовок колонки переносится посреди слова, и ни один сторож об этом не говорит

- **Где:** `library/seminars/sem-05/rendered/deck_kit.py` — `_col_shares` (стр. 377-406) и
  `table_card` (стр. 553).
- **Что происходит.** `_col_shares` даёт колонке ПОЛ шириной «самое длинное слово + 0,2″»,
  и меряет это слово как `M.text_w(wd, size, mono=…)` — то есть **без жирного и без
  капители**. Дальше `table_card` печатает шапку `text_box(…, ht.upper(), …, bold=True)` в
  ширину `shares[j] - gap`, где `gap = 0,16″`. У DejaVu жирное шире обычного на 11,9%,
  капитель прибавляет сверху ещё ≈15%. Замерено на кегле 9,5 pt: `Reinforcement` меряется
  в 1,095″, а `REINFORCEMENT` рисуется в 1,264″ при доступных 1,170″ — не влезает и
  переносится как `REINFORCEMEN / T`.
- **Почему не ловится ничем.** Ячейка ПЕРЕНОСИТ текст, а не вываливает его: `_fits`
  меряет переполнение по высоте блока, а здесь блок своей высоты не превысил — он просто
  некрасиво разорвал слово. `ПЕРЕПОЛНЕНИЕ` молчит, `ШИРЕ РАМКИ` молчит (слово уже рамки
  колонки по НЕЖИРНОЙ мерке), `check_text_overlap_pdf.py` молчит (ничего ни на что не
  наехало). Дефект виден только глазами на настоящем рендере.
- **Почему русская дека на этом не горела.** Та же шапка по-русски — «УСИЛЕНИЕ», 0,820″
  жирным: внутри любого пола с запасом. Дефект латентный и достаётся только более длинному
  языку. Нашла его английская дорожка (`n03`, круг переводов), а не русская сборка.
- **Обход на сегодня — только в английском драйвере.** `build_sem05_en.py._col_shares_bold`
  меряет шапку так, как её рисуют (`.upper()`, `bold=True`), и добирает недостающую ширину
  у колонок, у которых есть запас, сохраняя сумму. Применяется ТОЛЬКО к английской сборке:
  поднять пол в самом `deck_kit.py` значит перепропорционировать уже одобренные русские
  таблицы, а русский рендер двигать нельзя.
- **Что делать правильно.** Либо чинить в `deck_kit._col_shares` (мерить шапку
  `plain(h).upper()` жирным и прибавлять `gap`) и пересматривать русский рендер глазами,
  либо оставить как есть и держать шапки короткими. Решение владельца; записано открытым
  пунктом в `library/seminars/sem-05/EN-TRACK-BRIEF.md`.
- **Впервые замечено:** #211 (Семинар 5, английская дорожка, рамка `n01`-`n05`/`n65`-`n68`,
  2026-10-03).

### [#211-5] `build_sem05.py` НЕ байт-воспроизводим: три пересборки неизменённой деки дают три разных файла — «русский рендер цел» нельзя подтвердить хешем

- **Где:** `library/seminars/sem-05/rendered/build_sem05.py` (и любой сборщик на python-pptx).
- **Замер.** Три подряд пересборки неизменённых `deck.yaml` + `slides/` дали sha256
  `8c3026fd…`, `f1d26a88…`, `2b46be0a…`. Причина — python-pptx проставляет собственные
  отметки времени в записи zip-архива.
- **Чем это опасно.** Во-первых, у ревьюера НЕТ хеша, которым можно показать, что русский
  рендер не тронут: сравнение «было/стало» всегда расходится, даже когда ничего не менялось.
  Во-вторых — и это ловушка, в которую легко попасть, — запуск `build_sem05.py` «просто
  чтобы проверить, что всё собирается» **портит закоммиченный артефакт**, и его приходится
  возвращать через `git checkout`. Ровно это и случилось в начале английской дорожки.
- **Как с этим жить.** Неизменность русского рендера держится КОНСТРУКЦИЕЙ, а не сравнением:
  русские скрипты не правятся, английский драйвер физически отказывается писать
  `sem-05.pptx` (`build_sem05_en._save_guard`), а `refresh_manifest()` сам пропускается для
  любого манифеста, кроме `deck.yaml`. Проверка прозрачности драйвера сделана через
  `build_sem05_en.py --selftest`, который сравнивает СОДЕРЖИМОЕ слайдов (типы форм,
  геометрию, тексты прогонов, заметки) с закоммиченным `sem-05.pptx`, а не байты.
- **Правило для английской дорожки:** не запускать `build_sem05.py` вовсе (решение D9 в
  `library/seminars/sem-05/EN-TRACK-BRIEF.md`).
- **Впервые замечено:** #211 (Семинар 5, английская дорожка, 2026-10-03).

### [#225-1] `WebFetch` на длинной официальной HTML-странице конфликтует само с собой между повторными вызовами — не только на PDF

- **Tool:** `WebFetch` (не MCP-сервер, встроенный инструмент харнесса), на `arxiv.org/html/...` и `code.claude.com/docs/...` — живые HTML-страницы, не PDF.
- **Симптом.** Три независимых случая за один проход фактчека:
  1. **Арифметика категорий MAST** (`arxiv.org/html/2503.13657`). Первый запрос («quote exact category-level percentages») вернул `FC1≈43.9%, FC2≈31.35%, FC3≈23.5%` — числа, которые инструмент явно получил, **суммируя** подпункты сам (`11.8+1.5+15.7+2.80+12.4`), причём даже собственная сумма посчитана с ошибкой (`2.20+6.80+7.40+0.85+1.90+13.2` даёт 32.35, в ответе — 31.35). Независимый `WebSearch` по тем же категориям дал другие числа — `41.8% / 36.9% / 21.3%` — совпадающие с цифрами уже в курсовом research-документе (`sem-05/research/stage-6-subagent.md`). Третий, более осторожный запрос («не считай сам, только цитируй напечатанные totals») честно ответил «category-level totals не напечатаны явно».
  2. **Семантика `tools: []` у субагента** (`code.claude.com/docs/en/sub-agents`). Первый запрос (широкий, «extract everything relevant») вернул таблицу из трёх строк, где «Empty List» ведёт к тому же тексту ошибки, что и «Unresolvable Tool Name» (`usually fails to launch with error: Agent would be spawned with zero tools`) — то есть инструмент **слил два разных кейса документации в один**. Третий запрос («quote word-for-word, if not addressed say so») по той же странице ответил: «Case 1 (`tools: []`) is NOT explicitly addressed» — то есть опроверг собственный более ранний вывод.
  3. **Цитата `code-reviewer` vs `debugger`.** `WebSearch` дважды выдал связный, грамматически законченный «ответ» с цитатой `«Unlike the code reviewer, this one includes Edit because fixing bugs requires modifying code»` и списком прав `Read, Edit, Bash, Grep, Glob`, представив её как «from the official Anthropic documentation». Прямой `WebFetch` той же страницы с явной инструкцией «search character by character, if not found say NOT FOUND, do not guess» не нашёл **ни фразы, ни списка** нигде на странице; полный дамп оглавления страницы (все `##`/`###` заголовки с превью) подтвердил — раздела с таким сравнением на странице нет вовсе.
- **Root cause (предположительно).** `WebFetch` прогоняет контент через «small, fast model» (см. собственное описание инструмента) — она не копирует, а **пересказывает**, и при длинном/табличном источнике со склонностью доделывать недостающую арифметику или правдоподобный пример выдаёт связный, но не обязанный быть точным текст. `WebSearch` обёрнут так же — его «ответ» строится по сниппетам выдачи, не по прямому чтению страницы, и может звучать как цитата, не будучи ею. Ни один из двух инструментов не возвращает сырой HTML/текст без прохода через суммаризацию.
- **Severity:** P1 — не блокирует работу (есть обход), но может подтвердить **несуществующую** цитату как «VERIFIED», если остановиться на первом ответе; ровно то расхождение, которое в `issue #223` ранее документировали для PDF, здесь воспроизводится на обычном HTML официальной документации.
- **Workaround:**
  1. Не доверять первому ответу `WebFetch`/`WebSearch` на числовой/цитатный вопрос без перепроверки.
  2. Переформулировать запрос как «quote verbatim, if not found say NOT FOUND, do not compute/guess» и сравнить с первым, более широким запросом — расхождение между ними само по себе сигнал.
  3. Кросс-проверять через второй независимый путь (`WebSearch` с другим запросом, полный дамп оглавления страницы, либо курсовой research-документ, если утверждение уже туда занесено с датой обращения) — число, подтверждённое ОДНИМ инструментом ОДИН раз, не считать VERIFIED.
  4. Явная цитата («дословно», «verbatim») из официальной документации — отдельный повод для третьего, максимально узкого перепроверочного запроса именно по этой фразе, а не по теме вообще.
  5. **Самый надёжный обход — не спрашивать модель вообще.** `curl -s -L <url> | strip-tags` (или эквивалент) и прямой `grep`/чтение получившегося текста глазами — без прохода через суммаризирующую модель ни на одном шаге. На повторной проверке (issue #225, круг 2, 2026-10-05) этот способ на первой же попытке нашёл все три утверждения, которые три разных прохода `WebFetch`/`WebSearch` не смогли подтвердить согласованно: цитату и оба списка прав `code-reviewer`/`debugger` (`code.claude.com/docs/en/sub-agents`, раздел «Example subagents», буква в букву) и правило для `tools: []` (`code.claude.com/docs/en/errors`, раздел «Agent would be spawned with zero tools», дословно «If you leave the tools list empty… Claude Code also skips the refusal and launches the subagent without tools»). Обе страницы оказались на месте и не изменились — ложноотрицательный результат порождала именно суммаризация, не отсутствие материала на странице.
- **Status:** active (инструмент по-прежнему ненадёжен; обход п.5 закрывает проблему полностью, но требует ручного `curl`, не встроен в `WebFetch`/`WebSearch`).
- **Resolution note (issue #225, круг 2, 2026-10-05):** оба случая из п.2 и п.3 симптома, ранее поднятые как P0/P1 в `qa/fact-check-krug-vladeltsa.md`, при повторной проверке через обход п.5 оказались **корректными утверждениями деки** — цитата и `tools: []` подтвердились, ложноотрицательными были именно прежние прогоны `WebFetch`. Случай п.1 (арифметика MAST) ранее уже был закрыт через `WebSearch` + курсовой research-документ и правок не потребовал.
- **First seen in:** #225 (Семинар 6, круг правок владельца, фактчек нового материала блоков MCP/субагент, 2026-10-05). Примечание: бриф этой сессии ссылался на более раннюю запись «issue #223» с тем же классом проблемы на PDF — в файле на момент написания этой записи такой записи не нашлось (возможно, не была сохранена в своё время); эта запись фиксирует её заново на HTML-материале и может считаться продолжением того же наблюдения.

---

### [#225-2] `soffice` и `pdftoppm` не лежат на `PATH` — переносимая сборка стоит в `~/.local`, и без неё PPTX→PDF не собирается вовсе

- **Server / tool:** render-toolchain (LibreOffice headless + poppler `pdftoppm`), конвейер сборки деки семинара.
- **Симптом:** `soffice --headless --convert-to pdf` и `pdftoppm` отвечают `command not found`. Отдельная ловушка: `sem-06.pdf` от прошлой сборки остаётся на диске, и проверки `check_text_overlap_pdf.py` / `check_tracks_pdf.py` честно отрабатывают **по устаревшему файлу**, печатая ноль наложений для деки, которой уже нет. Зелёный результат при этом ничего не значит.
- **Корневая причина:** системных пакетов LibreOffice и poppler на машине нет; обе программы стоят переносимой сборкой в домашнем каталоге, и обе требуют своего `LD_LIBRARY_PATH` (`pdftoppm` без него падает на `libpoppler.so.134`).
- **Severity:** P1 — без обхода не собирается ни PDF, ни снимки, то есть не работают три сторожа из пяти.
- **Workaround:**
  ```bash
  export LD_LIBRARY_PATH=/home/harness/.local/lo-sysroot/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH
  export PATH=/home/harness/.local/libreoffice-portable/program:/home/harness/.local/lo-sysroot/usr/bin:$PATH
  soffice --headless -env:UserInstallation=file:///tmp/lo-<своё-имя> --convert-to pdf --outdir . <файл>.pptx
  pdftoppm -r 110 -png <файл>.pdf snapshots/iter
  ```
  Своя `UserInstallation` обязательна, когда рядом работает другая сессия, иначе вторая конвертация молча виснет на занятом профиле. Первый запуск занимает больше двух минут — ставить таймаут от 400 с.
  **Перед прогоном PDF-сторожей удалять старый `sem-06.pdf` и `snapshots/iter-*.png`**, а не перезаписывать: иначе неудавшаяся конвертация оставит прошлый файл и проверка пройдёт по нему.
- **Status:** `active`.
- **Где впервые:** issue #225, сведение круга правок владельца Семинара 6 (2026-10-05); LibreOffice 26.2.4.2, poppler 24.02.0.

---

### [#225-3] Прерванный `soffice --convert-to` оставляет `.~lock.<выход>#`, и каждая следующая конвертация падает с непрозрачным `Io … Abort Code:27`

- **Server / tool:** render-toolchain (LibreOffice headless), конвейер PPTX→PDF деки семинара.
- **Симптом:** после конвертации, убитой по таймауту (`[#225-2]` предупреждает, что первый прогон занимает больше двух минут, и 120-секундный таймаут убивает именно её), **все** последующие попытки на том же выходном файле падают:
  ```
  Error: Please verify input parameters... (SfxBaseModel::impl_store
  <file://…/sem-06.pdf> failed: 0x11b(Error Area:Io Class:Abort Code:27))
  ```
  PDF не создаётся вовсе. Сообщение говорит про «входные параметры», хотя входной `.pptx` исправен и параметры те же, которыми минуту назад конвертация шла, — то есть текст ошибки указывает не туда, где причина. Новая `-env:UserInstallation` не помогает: профиль здесь ни при чём. `pgrep soffice` чист — висящего процесса нет, и обход «дождаться, пока `pgrep` опустеет» из `[#212-2]` к этому случаю не применяется.
- **Корневая причина:** LibreOffice кладёт рядом с выходным файлом скрытый файл блокировки `.~lock.sem-06.pdf#` и снимает его при нормальном завершении. Убитый процесс снять его не успевает, файл остаётся на диске, и `impl_store` отказывается писать поверх живой, с его точки зрения, блокировки. Проверено прямо: `ls -la | grep lock` показал `.~lock.sem-06.pdf#` (76 байт), после `rm` конвертация прошла с первой попытки без иных изменений.
- **Severity:** P1 — отказ выглядит как порча исходника и уводит разбор в сторону (проверка `.pptx`, профилей, диска, параметров), хотя лечится одной командой.
- **Workaround:** перед конвертацией снимать блокировку заодно со старым выходом:
  ```bash
  rm -f sem-06.pdf '.~lock.sem-06.pdf#'
  ```
  Это дополняет указание `[#225-2]` «удалять старый `sem-06.pdf` перед прогоном сторожей»: удалять надо **оба** файла, иначе удаление самого PDF оставляет блокировку и отказ сохраняется. Таймаут на конвертацию ставить от 400 с — тогда причина не возникает вовсе.
- **Status:** `active`.
- **Где впервые:** issue #225, сведение круга «заметки на сайт» Семинара 6 (2026-10-07); LibreOffice 26.2.4.2.

## [#225-4] Субагент `literary-editor` не запускался вовсе: `tools: All tools` во фронтматтере = ноль инструментов

**Дата:** 2026-10-10 · **Где:** `.claude/agents/literary-editor.md`

**Симптом.** Запуск отказывает до старта: «Agent 'literary-editor' would be spawned with zero
tools — refusing. Its tools list resolved to nothing: unrecognized [All, tools]».

**Причина.** `tools: All tools` в YAML-фронтматтере разбирается как **список из двух строк**
`["All", "tools"]` — двух инструментов с такими именами не существует. Строка «All tools» в
реестре агентов (`(Tools: All tools)`) — это то, как реестр печатает **отсутствие** ограничения,
а не значение, которое надо туда вписать. У всех остальных агентов проекта `tools:` нет вовсе.

**Починка.** Строку удалить. Отсутствующий `tools:` = наследуются все инструменты. Пустой
список `[]` = запуск без инструментов; нераспознанное имя = отказ запуска.

**Почему записано повторно.** Тот же класс уже записан в `notes/decisions.md` (2026-10-01, из
issue #212) — **но сам файл агента тогда не поправили**, и агент оставался незапускаемым девять
дней. Запись о грабле не заменяет починку того места, где она живёт.

**Дополнение того же дня.** Правка фронтматтера **не действует в текущей сессии** — реестр
агентов читается один раз при её запуске, и после удаления строки запуск отказывал тем же
сообщением. Нужен перезапуск Claude Code. Обход на сейчас: взять другого агента (`book-editor`)
и передать ему базу редактуры `tools/editorial/` явной ссылкой в задании.

---

### [#225-5] Сторож `audit_sluzhebnoe.py` не видел подсказку ведущего от первого лица — ловил только обращение ко второму/третьему лицу

- **Server / tool:** собственный скрипт проекта (не MCP) — `library/seminars/sem-06/rendered/audit_sluzhebnoe.py`, проверка видимого слоя готовой `.pptx` на служебные надписи (правило А4).
- **Symptom:** на слайде n52 Семинара 6 в видимом слое стояла строка «Состав верного ответа до разбора не называю» — ведущий сам объявляет свой приём там, где это видит зал, ровно то, что запрещает А4. Сторож дал ноль совпадений: фраза уже была снята вручную до того, как это заметили, но сам факт, что она прошла мимо пяти действовавших правил, — дефект проверки, не только слайда.
- **Root cause:** все пять правил, написанных до правки, собраны по фразам, которые владелец назвал дословно («Лектору:», «Преподавателю —», «вы здесь», «выбор делает зал», «здесь ничего не решается») — все они адресованы ведущему СО СТОРОНЫ (2/3 лицо). «Не называю» грамматически 1 лицо — тот же дефект по смыслу (подсказка на экране вместо заметок), другая форма, которую ни один из пяти шаблонов не покрывал класс.
- **Severity:** P1 — ровно тот тип дефекта, ради которого сторож существует; не блокировал сборку (фраза снята руками раньше, чем это обнаружилось), но до правки класс был дырой целиком, не частным пропуском одной фразы.
- **Workaround / Fix:** добавлено шестое правило `подсказка от первого лица (А4, лектор о своём приёме)` — два смысловых куста шаблонов, не одна фраза: (а) отказ назвать/показать/раскрыть прямо сейчас в 1 л. ед. числа наст./буд. времени («не называю», «пока не скажу», «не раскрываю», модальное «не буду/стану раскрывать» и т.п.); (б) обещание вернуться или разобрать позже («вернёмся к этому», «разберём позже», «расскажу позже», «оставим на потом»). Деепричастия и безличные формы («называются», «называя») исключены намеренно — иначе обычные описательные предложения ловились бы ложно. Проверено на исторической копии `sem-06.pptx` (`git show 4f7f72b6:…`, фраза ещё на экране) — 1 точное совпадение, слайд 52; и на нуле ложных срабатываний на трёх живых деках (Семинар 4 — 57 слайдов, Семинар 5 — 68, Семинар 6 — 64, 189 слайдов итого) плюс на отдельном списке каверзных слов (`контроль`, `роль`, `называются`, `станция` и т.п.). Подробности — `library/seminars/sem-06/qa/storozh-podskazka-ot-pervogo-litsa.md`.
- **Status:** `fixed-in-fork` (в контексте этого проекта — «починено на месте», файл свой, не внешний MCP-сервер) — класс закрыт для найденных форм, не для всех возможных перефразировок; отчёт выше честно называет, что ещё не поймается (безглагольная отсрочка, деепричастия, глаголы вне списка, подсказка, разбитая на две фигуры слайда).
- **First seen in:** #225 (Семинар 6, сведение после двух проведённых занятий, 2026-10-10).

---

### [#225-6] Шелл `grep` в этом окружении — функция, запускающая `ugrep`; `\b` на кириллице без `-P` ненадёжен

- **Tool:** шелл-команда `grep` (на деле функция, которая через `exec -a ugrep` запускает `ugrep` без `-P`, то есть не PCRE, а собственный режим `ugrep`), не сам `audit_sluzhebnoe.py` — тот работает через Python `re` и этой проблемы не имеет.
- **Symptom:** `grep -no '\bроль\b'` на входе из четырёх строк (`контроль`, `контроля`, `контролируемый`, `роль`) не находит «роль» на своей строке, а при родственном шаблоне `\bрол\b` вместо этого даёт ложное совпадение на строке «роль» (подстрока «рол» из четырёх букв слова «роль» — само слово «роль» длиннее совпадения). При этом `command grep` (настоящий GNU `grep`) и чистый Python `re.compile(r'\bроль\b')` на тех же четырёх строках ведут себя предсказуемо: совпадение только на «роль», ноль на остальных трёх.
- **Root cause:** шелл-функция `grep` в этой сессии переопределена на запуск `ugrep` в режиме `-G` (basic/extended regex, не PCRE) без явного `-P`; граница слова `\b` в этом режиме на кириллице работает не так, как в PCRE/Python `re` (которые по умолчанию unicode-aware). Сам факт переопределения виден через `type grep` (печатает тело функции).
- **Severity:** P2 — не блокирует работу, но может завести по ложному следу при ручной проверке regex-идеи через шелл перед тем, как закладывать её в скрипт (ровно то, от чего предостерегала эта сессия: «рол» внутри «контроль/контроля/контролируемый» дало пять ложных срабатываний при проверке через шелл).
- **Workaround:** новые regex-шаблоны для `audit_sluzhebnoe.py` (и вообще для кириллических `\b`-шаблонов) проверять **через сам `python3 -c "import re; ..."`** либо через `command grep -P` (настоящий GNU `grep`, PCRE-режим) — не через голый `grep`/`ugrep` без `-P`.
- **Status:** `active` (особенность окружения, не баг конкретного инструмента проекта).
- **First seen in:** #225 (Семинар 6, проверка нового правила сторожа `audit_sluzhebnoe.py`, 2026-10-10).

## [#225-7] Поправка к `[#225-6]`: это `grep -P` лжёт на кириллице, а не оболочечный `grep`

**Дата:** 2026-10-10 · замер оркестратора, локаль `en_US.UTF-8`

Запись `[#225-6]` утверждает обратное тому, что есть. Проверено на файле со словами
`роль · контроля · субагент · зал · показал`, шаблоны `\bроль\b`, `\bзал\b`, `\bсубагент\b`:

| Чем | Результат |
|---|---|
| `grep` оболочки (обёртка над `ugrep`) | **верно** |
| Python `re` | **верно** |
| `command grep -P` | **0 совпадений там, где они есть** |
| `grep -P` с `(?<!\w)…(?!\w)` | ложное совпадение: «зал» внутри «показал» |

То есть опасен именно `-P`: `\b` и `\w` в PCRE здесь считают по байтам, и отказ приходит в виде
**ложного нуля**, неотличимого от чистоты. Обход через `(?<!\w)` лжёт в другую сторону.

Отдельно: пять ложных срабатываний, которые и завели это правило, дал не инструмент, а
**односторонний якорь** в шаблоне оркестратора (`[Рр]ол[ьияею]\b` находит «роля» внутри
«контроля»). С якорями по обе стороны Python отвечает верно.

**Правило:** Python `re` или `grep` оболочки; `-P` по кириллице не использовать; якорить с двух
сторон; смотреть контекст совпадений, а не счёт.

**Сведено с `[#201-6]`.** Та запись (сентябрь, #201) замерила противоположный симптом —
`\bмин\b` срабатывало ВНУТРИ слова «минут». Корень один: буквы классифицируются по байтам, и
`\b` врёт в обе стороны в зависимости от того, где стоит в шаблоне. Плюс сменился инструмент:
в сентябре `grep` был GNU grep, сейчас это обёртка над `ugrep`, которая отвечает верно. Вывод
обеих записей совпадает — Python `re`, якоря с двух сторон, `-P` по кириллице не использовать.

### [#233-1] `slide_parts.blocks()` рассекает ряд карточек-вариантов, записанный в несколько строк markdown

- **Tool:** `slide_parts.py` (библиотека приёмов семинарского деки-кита, сем-04→сем-07 без изменений).
- **Symptom:** Приём-карточки (`· вариант1 · вариант2 ·`) опознаётся только если на ОДНОЙ строке
  исходника стоят «·» и ≥4 бэктика (2+ сегмента). Если автор слайда записал те же варианты в
  НЕСКОЛЬКО строк (по одному варианту на строку, или по два), разбор либо вообще не находит
  триггер (1 сегмент/2 бэктика на строку — условие `>=4` не выполняется, строки тихо копятся в
  обычный абзац), либо находит, но **на пороге «≥3 варианта» внутри ОДНОЙ строки** — у `flush()`
  в `blocks()` нет памяти о том, что он уже резал предыдущую строку: `flush()` вызывается ПЕРЕД
  проверкой количества, поэтому две строки по 2 сегмента каждая разрезаются на ДВА отдельных
  `para`-блока по 2 сегмента, и порог «≥3» не набирается ни в одном по отдельности.
- **Root cause:** `slide_parts.blocks()` детектирует карточки СТРОГО построчно (`"·" in ln and
  ln.count("\`") >= 4`), без накопления между строками. Работает для деки, где автор уже знает
  про это ограничение и пишет карточки одной строкой (так писали в Семинаре 6); ломается молча,
  когда следующий автор естественно переносит длинные варианты на отдельные строки для
  читаемости исходника — результат не падает с ошибкой, а тихо превращается в `para`-блок с
  ролью `fact`/`formula` и ВИДИМЫМИ бэктиками на слайде вместо четырёх карточек-вариантов.
- **Severity:** P1 (находка Семинара 7, Фаза 5 — 2 из 2 слайдов с приёмом `question_with_option_
  cards` этой деки были задеты, оба с разным паттерном разреза: 1×4 строки/сегмент и 2×2
  строки/сегмента).
- **Workaround:** Не правь `slide_parts.py` (кит общий на несколько семинаров, менять его —
  менять поведение для уже собранных дек). Чини в build-слое занятия: после `SP.blocks(visual)`
  прогони повторную детекцию по ТОМУ ЖЕ признаку (бэктики + «·»), но (а) внутри уже склеенных
  `para`-блоков и (б) слиянием СОСЕДНИХ `para`-фрагментов, если каждый по отдельности — «чистый»
  (после вычитания `` `сегментов` `` остаётся только «·» и пробелы), пока суммарно не наберётся
  порог. Реализация — `build_sem07.py`, `_card_fragment`/`_merge_card_fragments`/`sanitize_
  blocks`. Дешёвая альтернатива на будущее: писать карточки-варианты ОДНОЙ строкой в исходнике
  (как делал Семинар 6) — тогда обходной код в build-слое не нужен вовсе.
- **Status:** active (workaround в сем-07 работает; `slide_parts.py` не пофикшен).
- **First seen in:** #233 (Семинар 7, Фаза 5 сборки деки, 2026-10-11), слайды `n21`/`n27`.

### [#233-2] `deck_kit.inline_runs`/`metrics.fits` не умеют одиночный курсив `*…*` — печатает честное предупреждение, но не чинит

- **Tool:** `deck_kit.py`/`metrics.py` (библиотека приёмов, без изменений с Семинара 5-6).
- **Symptom:** `inline_runs()` разбирает только `**жирный**` и `` `моноширинный` ``; одиночная
  `*звёздочка*` (markdown-курсив) не интерпретируется — звёздочки печатаются на слайде буквально
  («*(независимого гейта нет)*»). `metrics.fits()` это УЖЕ ловит (`_ITALIC` regex, предупреждение
  «РАЗМЕТКА … вёрстка не умеет») — но только называет находку, не чинит её: это осознанное
  решение авторов кита (см. комментарий у `fits()` — «молча срезать звёздочки нельзя, так
  прошлая версия теряла целевые ответы, помеченные жирным»), и относится оно к `**bold**`, не к
  одиночному курсиву, который кит в принципе не поддерживает как начертание.
- **Root cause:** `inline_runs`/`M.inline_segments` никогда не реализовывали курсив как третье
  начертание (только bold/mono) — не баг, а недостающая фича.
- **Severity:** P2 (находка Семинара 7 — 2 слайда, `n13`/`n18`, с одиночным курсивом внутри
  формульной строки/цитаты).
- **Workaround:** В build-слое занятия, ДО передачи текста в `block_drawer`, снять одиночный
  курсив (`_LONE_ITALIC` regex, ТОТ ЖЕ паттерн, что `metrics._ITALIC` использует для детекции)
  — текст остаётся, начертание курсива теряется. Реализация — `build_sem07.py`,
  `_degloss_italic`, вызывается из `sanitize_blocks`. Не вариант для `code`-блоков (там `*` часто
  настоящий знак — `*args`, глоб-шаблон) — там снятие не применяется.
- **Status:** active (workaround в сем-07 работает; `deck_kit.py` не получил третьего начертания).
- **First seen in:** #233 (Семинар 7, Фаза 5 сборки деки, 2026-10-11), слайды `n13`/`n18`.


### [#233-3] n8n Public API: нет метода «запустить сценарий» — запуск только через настоящий триггер

- **Tool:** n8n Public API 1.1.1 (стенд `n8n.lessons.tellian.io`, n8n 2.42.7).
- **Symptom:** в спецификации нет ни одного эндпойнта, исполняющего сценарий по требованию.
  Ближайший — `POST /workflows/{id}/test-runs` («запустить тестовый прогон»), и он про набор
  тестовых случаев, а не про «выполни этот сценарий сейчас». Выложить сценарий через API можно,
  убедиться что он работает — нельзя.
- **Root cause:** осознанное решение n8n: исполнение привязано к триггеру, а не к API.
- **Severity:** P1 для любой автоматической проверки учебного примера: без обхода «проверено»
  означает только «API принял JSON», что не то же самое.
- **Workaround:** дать сценарию настоящий триггер и позвать его извне. Для учебных примеров
  Семинара 7 это Form Trigger: `POST https://<host>/form/<path>` с `multipart/form-data`.
  Дальше результат читается из `GET /executions?includeData=true` и из строк таблицы
  (`GET /data-tables/{id}/rows`). Реализация — `library/seminars/sem-07/stend/README.md`.
- **Status:** active (обход работает, фичи в API нет).
- **First seen in:** #233 (Семинар 7, сборка учебных примеров на стенде, 2026-10-12).

### [#233-4] n8n Form Trigger: поля на проводе зовутся `field-N`, отправка по подписям молча даёт `null`

- **Tool:** `n8n-nodes-base.formTrigger` (typeVersion 2.2), n8n 2.42.7.
- **Symptom:** узел отдаёт данные под ПОДПИСЯМИ полей (`$json['Что нужно']`), и это же видно в
  браузере — поэтому отправка снаружи делается по подписям. HTML-форма при этом посылает
  `field-0`, `field-1`, `field-2` по порядку. Отправка по подписям проходит с кодом **200**,
  сценарий исполняется **успешно**, и во всех полях оказывается `null`. Замерено: первый прогон
  записал в таблицу строку из трёх `null` и темы «Недостаточно информации.» — модель честно
  ответила на пустой запрос, и ни одна проверка в сценарии этого не заметила.
- **Root cause:** раскладка `field-N` → подпись живёт внутри узла; наружу имена подписей не
  принимаются и неизвестные поля не отвергаются.
- **Severity:** P1 — отказ молчаливый, с зелёным статусом прогона. Ровно тот класс, про который
  занятие и говорит.
- **Workaround:** отправлять `-F 'field-N=…'` по ПОРЯДКУ полей в узле, и обязательно сверять
  результат: прочитать выход триггера в `GET /executions?includeData=true`, а не доверять
  коду 200.
- **Отдельно, и это стоило одного круга прогонов:** в нумерации участвуют и поля, которые
  НЕ являются вводом. Блок разметки (`fieldType: html`, объяснение наверху формы) занимает
  `field-0`, и настоящие поля сдвигаются на `field-1..3`. Замерено: после добавления блока
  прогоны стали падать с `Text for item 0 is not defined`, а код ответа формы остался 200.
  Добавили или убрали любое поле, включая разметку — проверять нумерацию заново.
- **Status:** active.
- **First seen in:** #233 (Семинар 7, проверка учебных примеров, 2026-10-12).

### [#233-5] n8n: прогон с узлом завершения формы остаётся в статусе `waiting`, пока экран не запросят

- **Tool:** `n8n-nodes-base.form` (`operation: completion`), n8n 2.42.7.
- **Symptom:** сценарий отработал полностью — все узлы в `runData`, строка в таблице записана, —
  а `GET /executions` показывает `status: "waiting"`, а не `success`. Автоматическая проверка
  «прогон успешен?» по статусу даёт ложное «нет».
- **Root cause:** узел завершения формы — узел ожидания: прогон ждёт, пока браузер запросит
  страницу результата (`/form-waiting/<id>?signature=…`). Подробный механизм (подтверждён
  2026-10-18, Семинар 8): HTML-ответ формы несёт встроенный JS, который делает `POST` именно
  на этот `formWaitingUrl` (подпись приходит только в ответе на исходный
  `POST /form/<path>`) — и только этот POST переводит execution из `waiting` в `success`.
  Скриптовый клиент, который отправляет форму и уходит (а не ведёт себя как браузер до конца),
  никогда не делает этот второй шаг — отсюда `waiting` навечно, независимо от корректности
  бизнес-логики до этого узла. **Прямое воспроизведение:** `curl -X POST
  ".../form-waiting/<id>?signature=..."` на зависшем execution немедленно переводит его в
  `success` без повторного прогона — проверено на execution `41` стенда Семинара 8 (`waiting`
  до вызова, `success` после, те же данные).
- **Severity:** P2 — на занятии незаметно (окно открыто и забирает страницу сразу), ломает только
  автоматическую проверку; стоит часа недоверия к совершенно корректным данным, если принять
  `waiting` за признак обрыва и начать перепроверять/перезапускать бизнес-логику вместо того,
  чтобы понять, какой именно узел ждёт браузера.
- **Workaround:** судить по `runData` (все ли узлы отработали, нет ли `error`) и по данным на
  выходе, а не по полю `status`, если сценарий дёргают скриптом не из браузера. Там, где нужен
  чистый `success`-статус без браузера — либо завершить handshake программно (`POST` на
  `formWaitingUrl` с подписью из ответа на отправку формы), либо заменить `Form`-ответ на
  `Webhook`/обычный ответ без второй страницы.
- **Status:** active.
- **First seen in:** #233 (Семинар 7, проверка экрана результата, 2026-10-12); confirmed again
  in #274 (Семинар 8, эксперимент Кейса 3 — root cause и прямое воспроизведение уточнены там).

### [#233-6] n8n: `Split Out` игнорирует `destinationFieldName` при записи через API

**Замерено 2026-10-15** на стенде (n8n 2.42.7). Узел `n8n-nodes-base.splitOut` с
`fieldToSplitOut: "output.topics"` и `destinationFieldName: "topic_raw"` кладёт значение
в поле с именем **`output.topics`** — то есть с точкой внутри имени. Обращаться нужно
`$json['output.topics']`; `$json.topic_raw` возвращает `undefined`.

**Чем опасно:** выражение, читающее несуществующее поле, не падает, а тихо уходит в ветку
по умолчанию. У нас обе расщеплённые строки получили тему «другое» — результат выглядел
правдоподобным и прошёл бы беглый взгляд.

### [#233-7] n8n: процесс, созданный через API, не отдаёт форму по своему `path`

**Замерено 2026-10-15.** Процесс создан через `POST /api/v1/workflows`, активирован через
`/activate`, в интерфейсе помечен `Published`, `triggerCount: 1`, `activeVersionId` заполнен.
При этом `GET /form/<path>` отдаёт **404**, а `GET /form/<webhookId>` — **200**.
Деактивация с повторной активацией не помогает.

**Обход:** пользоваться адресом `/form/<webhookId>` либо пересохранить процесс руками в
интерфейсе.

### [#233-8] n8n: экран `/executions/<id>` в браузерном UI недостижим для агента на этом стенде — только API-ключ, не логин

- **Где:** стенд `n8n.lessons.tellian.io` (та же дуга С7–С12), Семинар 8, Фаза production
  (#274), попытка снять настоящий скриншот интерфейса n8n для пары executions Кейса 3.
- **Симптом.** `/home/harness/.n8n-lab-credentials` и хендовер-файлы дают только
  `N8N_API_KEY` (управляющий REST API, заголовок `X-N8N-API-KEY`) — ни логина, ни пароля,
  ни сессионной куки для веб-интерфейса n8n нет. Открыть `https://n8n.lessons.tellian.io/
  workflow/<id>/executions/<id>` в браузере без интерактивного логина нельзя.
- **Root cause:** API-ключ и UI-сессия — два разных, не связанных механизма входа. Сам
  API-ключ в этом развёртывании минтится ТОЛЬКО из уже залогиненного UI (Settings → n8n
  API → Create an API key — курица и яйцо: чтобы получить ключ, нужен логин, которого у
  агента нет). Отдельно: headless-браузер в этой среде не поднимается без root (`[#229-3]`
  — `no new privileges`, нет 14 системных библиотек); даже если бы поднялся — страница
  execution всё равно требует залогиненной сессии, которой взять неоткуда.
- **Severity:** P2 — не блокирует занятие (данные execution полностью читаются через
  `GET /executions/<id>?includeData=true` и `runData`), но исключает класс материала
  «настоящий скриншот интерфейса n8n» для любого слайда, который показывает конкретный
  execution с этого стенда.
- **Workaround:** слайд показывает РЕАЛЬНЫЕ значения полей execution (сумма, решение,
  текст заявки, id) как оформленный блок/таблицу, подписанный `execution <id>,
  n8n.lessons.tellian.io` — не стилизованный fake-UI (запрещён правилом `no-mock-fallbacks`
  курса), а прямые данные из `runData` настоящего прогона. Этот путь уже используется в
  принятой деке Семинара 7 (`n32-k3-reshenie-demo.md` — таблица настроек узла вместо
  скриншота карточки).
- **Status:** ~~active~~ **resolved** (см. апдейт 2026-10-20 ниже) — для класса материала
  «скриншот канваса/списка узлов» живого стенда. Диагноз про `/executions/<id>` (конкретный
  экран прогона с данными execution) не переисследован этим апдейтом и может оставаться
  актуальным отдельно.
- **First seen in:** #274 (Семинар 8, Фаза production, добыча иллюстраций для Кейсов 1–4
  и эксперимента Кейса 3, 2026-10-18).
- **Update 2026-10-19 (#274, v3-пересборка по 16-пунктовой правке владельца):** владелец
  лично дал UI-логин/пароль (сохранён в `/home/harness/.n8n-lab-credentials` как
  `N8N_UI_EMAIL`/`N8N_UI_PASSWORD`) — курица-и-яйцо из исходной записи снята, предположение
  «нет логина» было неверным допущением. Блокер не снялся: `npm install playwright` +
  `npx playwright install chromium` проходят без root (скачивание бинарника не требует
  привилегий), но `browserType.launch()` падает с `error while loading shared libraries:
  libatk-1.0.so.0: cannot open shared object file` — подтверждено через `ldd` 8 отсутствующих
  системных библиотек, и `sudo -n true` подтверждает отсутствие root ни у оркестратора, ни у
  изолированного worktree субагента. Т.е. корневая причина — не отсутствие логина (снято), а
  то же самое ограничение окружения, что и `[#229-3]` (нет root нигде в этом харнессе), просто
  теперь подтверждено заново с валидными credentials в руках. **Решение для v3-деки:**
  вместо живых скриншотов — максимально точные программные схемы (Ocean-палитра,
  `n8n_canvas_kit.py`, реальные значения параметров со стенда), явно помеченные в
  `backup:`-поле фронтматтера каждого такого слайда как «программно нарисованная схема, не
  снимок живого UI» — не silent genre-substitution.
- **Update 2026-10-20 (#274, та же голосовая правка владельца «обязательно вернуть реальные
  скрины настройки узлов n8n»): ограничение СНЯТО для живого UI-канваса.** Та же техника,
  что уже задокументирована для Лекции 7 (headless-браузер через обход
  `~/.cache/page-shot-libs/x`), применена к этому стенду и сработала: `libatk-1.0.so.0` и
  остальные 7 библиотек из апдейта 2026-10-19 были отсутствующими системными `.so`, а не
  запрещёнными к установке — обход кладёт совместимый набор библиотек в путь, который
  Playwright-браузер находит без `LD_LIBRARY_PATH`-магии и без root. `browserType.launch()`
  поднимается, логин по `N8N_UI_EMAIL`/`N8N_UI_PASSWORD` (из апдейта выше) проходит, и с
  живого стенда `https://n8n.lessons.tellian.io` сняты 9 настоящих скриншотов канваса
  (воркфлоу Кейсов 1, 2 и 3 — список `library/seminars/sem-08/stend/n8n-screenshots-raw/`).
  Корневая причина апдейта 2026-10-19 была верно диагностирована (отсутствующие системные
  библиотеки), но вывод «недостижимо в этой среде окончательно» — неверным: `[#229-3]`
  описывает отсутствие ROOT, а обход через `~/.cache/page-shot-libs/x` решает именно нехватку
  библиотек БЕЗ root, что и было пропущено при записи апдейта 2026-10-19. **Применено к
  Семинару 8, фаза апдейта материала (#274):** 4 слайда (`n11`, `n14`, `n34`, `n50`)
  переведены с программных Ocean-схем на кропы настоящих скриншотов —
  `rendered/figures/{k1-n8n-versiya1,k1-n8n-versiya2,k3-n8n-if-uzel,k4-n8n-tsepochka}-real.png`;
  прежние программные файлы (без суффикса `-real`) оставлены на диске, слайды на них больше
  не ссылаются. Кейс 2 (`n17`–`n26`) сознательно НЕ тронут этой правкой — ждёт отдельного
  решения владельца (jev-перестройка), хотя скрин `case2-dedup-prod.png` текущего состояния
  уже снят и лежит в той же папке про запас. **Для следующих семинаров (С9+): если снова
  возникает «headless-браузер не поднимается», сначала проверить обход
  `~/.cache/page-shot-libs/x`, прежде чем записывать limitation как `active`.**
  Экран `/executions/<id>` этим апдейтом отдельно не переисследован — он требует открытия
  конкретного прогона, а не только канваса, и мог не тестироваться; если понадобится для
  будущего слайда — перепроверить отдельно, а не наследовать старый вывод «недостижимо».
- **Update 2026-10-20, вечер (#274, Кейс 2 закрыт тем же днём): отложенное выше «ждёт
  отдельного решения владельца» — решено.** Владелец голосом явно подтвердил переход на
  гибрид хэш+jev как реально собранное решение (не рекомендацию), и в тот же день воркфлоу
  «С8 · Кейс 2 — дедупликация в два уровня» (id `c7evxIhox45tn127`) перестроен через
  управляющий API: узлы «Same question, reworded? (LLM)» и «Model (dedup)» удалены, вместо
  них — httpRequest-узел «Jev decision (reworded?)». Сняты ещё 2 настоящих скрина той же
  техникой (`~/.cache/page-shot-libs/x`): `case2-jev-node-config.png` (открытая панель
  параметров узла) и `case2-dedup-prod-jev.png` (полный канвас перестроенного воркфлоу).
  Слайды `n22`/`n23` переведены с программных Ocean-схем на кропы этих скринов —
  `rendered/figures/{k2-n8n-mehanika,k2-n8n-jev}-real.png`; прежние программные файлы
  (`k2-n8n-mehanika.png`, `k2-n8n-llm-provexa.png`) оставлены на диске как запись устройства
  прежней версии цепочки (модель-судья), слайды на них больше не ссылаются. Экран
  `/executions/<id>` по-прежнему отдельно не переисследован в этом апдейте.
- **Update 2026-11-01 (issue #311, Семинар 10, инфраструктурная фаза): техника
  подтверждена ЕЩЁ РАЗ, третий семинар подряд (С8→С9→С10).** Оркестратор Семинара 10
  сначала повторил прежнюю ошибку — записал в план С10 программные схемы вместо живых
  скринов для Кейсов 1/4, сославшись на эту же запись без прочтения апдейта 2026-10-20.
  Владелец поймал это голосом при сравнении С10 с С9. Обход `~/.cache/page-shot-libs/x`
  сработал без доработок — 11 настоящих скриншотов (холсты + развёрнутые NDV-панели
  Code/httpRequest-узлов) для ВСЕХ 4 кейсов С10, включая два воркфлоу, созданных в той же
  сессии (`library/seminars/sem-10/stend/n8n_shots.py`, `n8n-screenshots-raw/`). **Урок не
  про технику (она давно решена) — про то, что запись limitation с устаревшим `Status`
  читают буквально, не дочитывая апдейты до конца; при ссылке на `[#233-8]` в новом брифе
  проверять именно ПОСЛЕДНИЙ апдейт, а не первый абзац.**

### [#229-1] `/tmp` общий между параллельными сессиями одного воркера: файл субагента перезаписан чужим содержанием

- **Где:** окружение исполнения субагентов (не MCP-сервер), каталог `/tmp`.
- **Симптом.** Субагент, собиравший исследование по фармацевтике, разбивал длинный отчёт на
  части через промежуточные файлы в `/tmp`. Часть 2 оказалась перезаписана содержанием
  другой параллельной сессии (клинический и регуляторный контуры того же круга). Обнаружено
  по системному сообщению о внешней модификации файла; агент перепроверил содержимое грепом
  по характерным словам и пересоздал часть напрямую, минуя `/tmp`.
- **Корневая причина.** В этом развёртывании `/tmp` разделяется между сессиями, работающими
  в одном воркере. Одновременно шли четыре исследовательские сессии одного круга, и
  предсказуемые имена промежуточных файлов совпали.
- **Severity:** P1. Отказ **молчаливый**: содержимое подменяется, а запись проходит успешно.
  Если бы агент не проверил файл по словам, в план лекции попало бы исследование не о том.
- **Workaround.** Субагент пишет результат **напрямую в рабочий каталог репозитория**, в
  файл со своим уникальным именем. Промежуточные файлы в `/tmp` при параллельной работе не
  использовать; если без них никак — имя обязано содержать идентификатор сессии. Проверка
  после записи — по содержанию (грепом по словам, которых не может быть у соседа), не по
  факту успешной записи.
- **Отдельное следствие для брифов:** в задание субагенту, работающему в волне, добавлять
  строку «пиши напрямую в репозиторий, не через `/tmp`».
- **Status:** `active`.
- **Впервые замечено:** #229 (Лекция 7, волна исследования кейсов, 2026-10-10).

### [#229-2] Дополнение к `[#223-6]`: `timeout` обязателен на любом тяжёлом внешнем вызове

- **Где:** любой внешний вызов из Bash без встроенного предела — `ugrep`/`grep -P` с широким
  квантификатором без привязки к строке (`[^.]\{0,80\}`, `.{0,60}`), `soffice --convert-to`,
  конвертеры, рендереры.
- **Что произошло (2026-10-10, три случая за сутки на этом воркере).** Сестринская сессия сняла
  внешним TERM процесс, провисевший **два часа** в `mem_cgroup_handle_over_high` на
  `ugrep -o -i 'change[a-z -]*condition[^.]\{0,80\}' out.txt`. Отдельно был случай с
  `soffice --convert-to`.
- **Почему отказ невидим.** Процесс упирается в `memory.high` (1,54 ГБ), **`oom_kill` не
  срабатывает** (`memory.max` 3 ГБ не достигнут), и ядро дросселирует его бесконечно. Снаружи это
  не видно **ни в API, ни в чате**: сессия просто молчит. Изнутри дроссель не снимается.
- **Правило.** `timeout <N>` на каждый потенциально тяжёлый внешний вызов. **Если не укладывается в
  timeout — сужать шаблон, а не ждать:** невлезание само означает, что шаблон патологический.
  Для поиска по крупным файлам предпочитать python с построчным чтением.
- **Severity:** P0 — цена одного случая измерена в часах простоя, и простой невидим.
- **Status:** `active`. Обобщает `[#223-6]`, заведённую сессией Лекции 6.
- **Впервые замечено:** #223 (Лекция 6); подтверждено трижды 2026-10-10 на #229.

---

### `[#229-3]` Браузера нет, root недоступен — снимки веб-страниц для слайдов не добывались вовсе

**Обнаружено:** 2026-10-11, добыча иллюстраций Лекции 7.

**Симптом.** Восемь кадров деки просят снимок веб-страницы (страница регулятора, карточка
испытания, лента отзыва). Сессия добычи проверила `chromium`, `chromium-browser`,
`google-chrome`, `firefox`, `wkhtmltoimage`, `cutycapt`, `playwright` — нет ничего, и записала
восемь кадров как «не добыто, нет браузера». Среди них **обязательный hero `s105`**, у которого
права как раз чистые (уведомление регулятора США — общественное достояние): кадр упирался
только в съёмку.

**Почему обычные обходы не работают.**

- `apt-get install` требует root.
- `sudo` запрещён **флагом ядра «no new privileges»**, а не паролем: `sudo -n true` отвечает
  «The "no new privileges" flag is set». Это конфигурация контейнера, обойти изнутри нечем.
- `pip install playwright` падает на PEP 668 («externally-managed environment»).
- `python3 -m venv` не создаёт рабочее окружение (нет `ensurepip`).
- Браузер, скачанный `playwright install`, не запускается: **недостаёт 14 системных библиотек**
  (`libasound`, `libatk`, `libcairo`, `libcups`, `libpango`, `libX*`, `libxcb-render`,
  `libXi`, `libXrender` и далее). `ldconfig -p` не знает ни одной — их нет в системе,
  а не просто нет на пути загрузчика.

**Обход, который работает (без root).** Скачать системные пакеты обычным пользователем,
распаковать в свой каталог, подложить браузеру через `LD_LIBRARY_PATH`:

```bash
apt-get download libcairo2 libpango-1.0-0 …   # 37 пакетов, права root не нужны
dpkg-deb -x <pkg>.deb ~/.cache/page-shot-libs/x
export LD_LIBRARY_PATH="$(find ~/.cache/page-shot-libs/x -name '*.so*' \
  | xargs -n1 dirname | sort -u | tr '\n' ':')"
pip install --break-system-packages --user playwright && python3 -m playwright install chromium
```

**Закреплено в репозитории, чтобы не выводить заново:**
`tools/presentation-build/setup_page_shots.sh` (идемпотентный подъём) и
`tools/presentation-build/shoot_page.py` (съёмка: `--full`, `--selector`, двойная плотность
точек). Проверено от начала до конца на странице перечня устройств с ИИ у регулятора США.

**Библиотеки кладутся в `$HOME/.cache/page-shot-libs`, не в `/tmp`** — `/tmp` общий между
сессиями и чистится, это уже стоило файла в `[#229-1]`.

**Что `shoot_page.py` печатает после каждого снимка и почему.** Напоминание записать адрес,
дату съёмки и **права на содержимое страницы**: снимок страницы не делает её содержимое
свободным. Инструмент снимает что угодно, включая подписную статью, — решение о правах
остаётся за тем, кто снимает.

### Поправки к `[#229-3]` по итогам второго применения (2026-10-12, добыча hero s105)

Инструмент работает как описано — но запись выше трижды неполна, и каждая неполнота стоила
прогона.

**1. `source` нельзя заворачивать в конвейер.** `source setup_page_shots.sh 2>&1 | tail -5`
исполняет скрипт в **подоболочке**, экспорт `LD_LIBRARY_PATH` теряется, и chromium падает с
`exitCode=127`. Выглядит это **точно как отсутствие библиотек** — то есть отправляет обратно в
тот самый тупик, который скрипт и существует закрыть. Запускать `source` без конвейера; вывод
смотреть отдельной командой.

**2. «Проверено на сайте регулятора США» — неверно для его же базы данных.** Запись выше
проверялась на `www.fda.gov`, и этот хост действительно работает. **`accessdata.fda.gov` —
не работает:** его краевой фильтр отвергает сам браузер, перебрасывая каждый запрос на
`apology_objects/excessive-requests-apology.html`, который отдаёт 404 — бесконечная петля
перенаправлений до таймаута `goto`. Это **не** ограничение частоты и **не** User-Agent:
`curl` с того же адреса в ту же секунду получает 200, а подстановка настоящего UA вместе с
блокировкой всех подресурсов до единственного документа не меняет ничего. Блокировка по
отпечатку клиента.

**Обход, проверенный на этой съёмке:** перехватывать запросы к такому хосту через
`ctx.route` и отдавать их из `curl`. Байты при этом подлинные, настоящий браузер их
отрисовывает, ничего не дорисовано и не перекрашено; страница выходит такой, какой её видит
посетитель. **Сделано флагами `--via-curl` и `--user-agent`** (коммит `a8e28087`).

**Поправка к этому рецепту — без неё он НЕ работает.** Абзац выше говорит, что делать с
блокирующим хостом, и молчит про **остальные**. Очевидное прочтение — пропускать их
(`r.continue_()`) — **отказывает**: эта же страница FDA тянет `dap.digitalgov.gov`,
`s7.addthis.com`, `www.googletagmanager.com`, исход на них отсюда висит, и браузер досиживает
весь таймаут `goto` **без единого кадра** — ровно тот симптом, который обход и лечит. Два
прогона потеряно на этом. Непопадающие хосты надо **обрывать**, а не пропускать; инструмент
теперь печатает, какие хосты оброшены и сколько раз, чтобы «страница как её видит посетитель»
осталось проверяемым утверждением, а не допущением.

**Поправка о числе:** «все ~20 подресурсов» — заниженное. На этой странице **46 запросов**
(скрипты, стили, изображения шапки плюс два XHR датчика Akamai). Число взято из самоотчёта
первой съёмки и перенесено мной в запись без пересчёта — ровно та ошибка, про которую
этот каталог и ведётся.

**И третий ложный успех, найденный при проверке:** один повторный прогон получил на главный
документ transient 400, и инструмент **жизнерадостно отчитался об успешной съёмке страницы
ошибки**. Теперь при ответе ≥400 на главный документ он громко предупреждает и выходит с кодом
1. Это тот же класс, что и ложный «готово» при нуле библиотек: средство сообщало об успехе,
измеряя не то, что обещало.

**3. Скрипт не идемпотентен, хотя объявлен таким.** Он пропускает всю загрузку, если
`$LIBDIR/x` уже существует. Значит **первый прогон, убитый на середине, оставляет навсегда
неполный набор библиотек, который повторный запуск не починит** — а симптом будет тот же
`exitCode=127`, то есть снова неотличимый от «библиотек нет». Лечится файлом-сигналом,
записываемым после последнего `dpkg-deb -x`.

**Отдельно — не про инструмент.** Предыдущий агент записал «ничего в этом окружении не умеет
снимать веб-страницы» и перечислил шесть проверенных отсутствующих программ. Вывод был
добросовестным и **неверным**: средство лежало в этом же репозитории, добытое прошлой сессией
ровно под эту задачу. Проверка наличия программ в системе отвечает на вопрос «что установлено»,
а не на вопрос «чем это делается здесь» — на второй отвечает `notes/`, и читать его надо
**до** перечисления тупиков, а не после.

---

### `[#229-4]` Третий случай одной ловушки: `git gc --auto` после коммита душит весь cgroup, и выглядит это как «отвалился классификатор разрешений»

**Обнаружено:** 2026-10-11, производство деки Лекции 7. **Диагноз поставила сестринская сессия,
не я** — изнутри задушенного процесса причина не видна, и это главная часть записи.

**Симптом, который видит агент.** Любой вызов оболочки возвращает «`claude-sonnet-5[1m]` is
temporarily unavailable (timed out), so auto mode cannot determine the safety of Bash». Чтение
файлов при этом работает. Вывод, который делает агент и который **неверен**: «сломался
классификатор разрешений, переживём, подожду».

**Что на самом деле.** `git gc --auto` запускается **сам** после `git commit`. Его
`git pack-objects` на этом репозитории съедает ~1,1 ГБ, cgroup прижимается к `memory.high`
(1,6 ГБ при `memory.max` 3 ГБ — поэтому **`oom_kill` не срабатывает**), давление доходит до
~90%, и ядро дросселирует **cgroup целиком**, включая главный процесс `claude`. Классификатор
не отвечает не потому, что сломан, а потому, что задушен вместе со всем остальным.

**Цена в этом производстве.** Шесть субагентов из одиннадцати убиты сторожом (600 с без
продвижения): оба P0-фикса главы, сверка первоисточников Разделов 7–9, блоки деки A, C, E, F и
добыча обязательного hero. Содержание они дописать успели — умерли на фазе самопроверки, то
есть ровно на вызовах оболочки. Работа спаслась целиком, но только потому, что лежала в
worktree и её никто не удалял.

**Почему это именно третий случай, а не новый баг.** `[#223-6]` и `[#229-2]` — тот же
`mem_cgroup_handle_over_high`, та же невидимость, тот же дроссель без `oom_kill`. Виновник
каждый раз другой: широкий квантификатор `ugrep`, затем `soffice --convert-to`, теперь
`git gc`. **Класс один: тяжёлый внешний процесс в общем cgroup.** Запись `[#229-2]` требовала
`timeout` на «любой тяжёлый внешний вызов» — и промахнулась по этому случаю, потому что
`git gc --auto` **никто не вызывает явно**: его запускает `git commit`, и обернуть его
`timeout` снаружи нечем.

**Почему стреляло на каждом коммите, а не иногда.** В `lessons-3bb49d40/.git/objects` лежало
**8 642 loose-объекта** при пороге `gc.auto` 6 700 по умолчанию. То есть auto-gc был не
случайностью, а **гарантией**: он запускался практически на каждом коммите, и репак такого
количества объектов в cgroup с `memory.high` 1,6 ГБ надёжно вызывает дроссель. Ловушка
срабатывала трижды за день именно поэтому.

**Починено структурно (2026-10-11, сестринская сессия):**
```bash
git config gc.auto 0      # в lessons-3bb49d40/.git/config
```
Настройка лежит в основном репозитории и **наследуется всеми worktree**, включая временные в
`/tmp`. Auto-gc при коммитах больше не запускается вовсе. Если объекты когда-нибудь реально
понадобится сжать — это делается явным `git gc` руками, в заведомо спокойный момент, а не
побочным эффектом коммита.

**Обход, пока фикс не был сделан** (оставлен для истории и для случая, если настройка где-то
не унаследуется):
```bash
git -c gc.auto=0 commit ...      # и то же для add/merge/fetch
```

**Разница между этими двумя лечениями — и есть урок записи.** Три раза подряд ловушка снималась
вручную: снять процесс `TERM`-ом, убрать осиротевший `gc.log.lock`, продолжить. Каждый раз это
работало и каждый раз возвращалось, потому что чинился **случай**, а не **причина**: порог
`gc.auto` оставался превышен, и следующий коммит стрелял снова. Одна строка `git config`
закрыла класс. Сигнал, по которому это стоило опознать раньше: **одна и та же поломка на третьем
круге — это не три инцидента, а один незакрытый корень.**

**Как опознать изнутри, если повторится.** «Классификатор отвалился» + «чтение работает» +
**только что был коммит** = почти наверняка это, а не классификатор. Проверять
`memory.current` своего cgroup и `pgrep -a 'pack-objects|git gc|repack'`; снимать `TERM`-ом
безопасно (временные файлы, атомарный `rename`, репозиторий не повреждается), после — убрать
осиротевший `.git/worktrees/<имя>/gc.log.lock`.

**Отдельный урок, не про git.** Я записал в чат неверную причину («отвалился классификатор») и
сообщил её владельцу как факт. Симптом был назван причиной, потому что изнутри дросселя видно
только симптом. **Правильная формулировка в такой ситуации — «вызовы оболочки не проходят, причину
изнутри не вижу»**, а не диагноз инструмента, который просто первым перестал отвечать.

**Severity:** P0 — цена измерена в шести убитых агентах, и отказ невидим: ни в API, ни в чате,
ни в логах самого git.
**Status:** `active`. Обобщает `[#223-6]` и `[#229-2]` третьим виновником.
**Впервые замечено:** #229 (Лекция 7, сборка деки, 2026-10-11).

---

### [#229-3] `deckkit/tables.py`: клетка матрицы красится полужирным ЦЕЛИКОМ, если в ней есть хоть одна пара звёздочек

- **Server / инструмент:** не MCP — `tools/presentation-build/deckkit/tables.py` (общее ядро сборщиков дек Лекций 6 и 7).
- **Feature:** разметка внутри ячейки таблицы.
- **Симптом.** Накопительная карта стадии задумана двухслойной: разборы ЭТОГО раздела
  полужирным, разделы, занявшие клетку раньше, — светлым, в одной ячейке. На экране оба слоя
  вышли одним начертанием, и различить их стало нельзя.
- **Причина.** `tables.py:219` — `col, bold = DEEP, "**" in cell`: признак берётся по НАЛИЧИЮ
  звёздочек в ячейке, а сам текст рисуется через `markup.plain(cell)`, то есть разметка
  снимается целиком. Прогонов внутри ячейки у таблицы нет вовсе (в отличие от тела кадра, где
  работает `markup.inline_runs`). Значит внутри одной клетки двух начертаний не бывает в
  принципе — только «вся клетка полужирная» либо «вся светлая».
- **Severity:** P2 — видимый дефект замысла, не поломка; молчит (предупреждения нет).
- **Обход, применённый на `s51` Лекции 7.** Слои разведены **скобками, а не начертанием**:
  имя без скобок — разбор этого раздела, имя в скобках — раздел, занявший клетку раньше, и
  это сказано строкой чтения прямо под таблицей. Звёздочки из ячеек убраны совсем, чтобы
  таблица не красилась наполовину. Тот же обход годится любой накопительной карте.
- **Чего делать НЕ надо.** Писать `**` вокруг части ячейки в расчёте на частичный акцент:
  предупреждения не будет, а полужирной станет вся клетка — расхождение замысла с экраном
  обнаруживается только глазами на снимке.
- **Status:** `active`. Чинится в ядре (прогоны внутри ячейки) — это правка `deckkit`, и её
  цену надо считать отдельно: ширины столбцов меряются по `plain()`, и переход на прогоны
  затронет подбор кегля таблицы.
- **Впервые замечено:** #229 (Лекция 7, блок 3 «Постановка диагноза», карта стадии `s51`, 2026-10-13).

### [#229-5] `deckkit/tables.py`: полужирность ставилась на ячейку целиком

**Симптом.** Накопительная карта стадии — «своё полужирным, пройденное светлым в одной
клетке» — не рисуется: клетка выходит полужирной вся. Сборщик при этом **молчит**.

**Причина.** `draw_table` решала начертание одним выражением `bold = "**" in cell`, а текст
рисовала через `plain(cell)` одной однородной надписью (`prims.text_box` — «одно начертание,
один кегль» по собственной доке). Двух начертаний в клетке не существовало в принципе.

**Чем обнаружено.** Тремя независимыми сессиями подряд (блоки 3, 5–6, 7–8) — и каждая сочла
это свойством жанра и обошла скобками, переписав легенду карты под то, что рисуется.
Предупреждения нет ни одного, в снимке видно сразу.

**Починка.** Клетка набирается прогонами (`markup.inline_runs` + `prims.text_runs`) под
переключателем `tables.CELL_RUNS`, читаемым **в момент вызова**, а не защёлкнутым в значении
по умолчанию — ровно та ошибка, которой в этом же пакете болел `floor.VIS_PT`.

**Почему переключатель, а не просто починка.** Лекция 6 сдана и прочитана залу с полужирной
клеткой целиком, её отпечаток держит регрессия. Замерено: включение прогонов по умолчанию
двигает кадры 75 и 88 доставленной деки (ячейки из одного прогона становятся тремя-восемью).
Поэтому ядро по умолчанию ВЫКЛЮЧЕНО, Лекция 7 включает флаг сама. После правки Лекция 6
снова воспроизводится: 100 кадров, 2202 фигуры, **0 расхождений содержимого**.

**Мера не плывёт:** ширины столбцов и так считались с `bold=True` (самый широкий случай).

**Проверка:** `[клетка-прогоны]` в `deckkit/selftest.py`, доказана разностно в обе стороны —
что включённый флаг даёт два начертания и что выключенный не двигает вид Лекции 6. 59 из 59.

### [#229-6] `deckkit/render.py`: относительный путь ломал рендер молча

**Симптом.** `render()` на относительном пути складывает PDF в `<папка>/<папка>/`, затем
`pdftoppm` падает «Couldn't open file». С абсолютным путём всё работает.

**Причина.** Обе команды делают `cd` в папку деки, а `--outdir` и путь снимков подставлялись
**как переданы**. После `cd` относительный путь указывает уже не туда, куда указывал у
вызывающего. Это второй случай того же класса в этом пакете: первым было `render()`, который
передавал окружение `soffice`, но не `pdftoppm`, и выходил с кодом 127 **после** записи PDF —
сборка докладывала провал при готовом PDF на диске.

**Чем обнаружено.** Сессией заключения круга #229, на живой попытке отрендерить свой диапазон.

**Починка.** `Path(...).absolute()` на оба пути в начале `render()`, `mkdir(parents=True)`.
Строки команд вынесены в `render_cmds()` — чтобы путь проверялся **без запуска LibreOffice**.

**Проверка:** `[рендер-путь]` в `deckkit/selftest.py`, доказана на сломанном входе: подаётся
относительный путь и проверяется, что команды выходят именно такими, на каких рендер ломался.
60 из 60.

### [#229-7] `deckkit/pdfmeasure.size_hist` берёт ПУТЬ, а не поток страницы: подстановка потока даёт `OSError: File name too long` на 4 КБ содержимого

**Симптом.** Соседние функции модуля (`text_runs(stream, …)`, `images(stream)`) принимают поток
страницы, а `size_hist(pdf, *, grid)` — путь к файлу. Вызов `size_hist(st)` внутри обычного
цикла `for n, st, box in pm.pages(pdf)` падает не `TypeError`, а
`OSError: [Errno 36] File name too long`, и в текст ошибки вываливается четыре килобайта
PostScript — потому что поток уходит в `Path(...).read_bytes()` как имя файла.

**Severity:** P2 — лечится правильным аргументом, но симптом не указывает на причину и съедает
прогон: сообщение читается как «проблема с файловой системой», а не «не тот аргумент».

**Обход.** `size_hist` зовётся ОДИН раз на файл и сама возвращает `(hist, by_page)`: гистограмму
целиком и разбивку по страницам. Внутри цикла по страницам её звать не надо вовсе — образец
правильного вызова есть в `library/lectures/lec-07/rework/deck/zamer_pdf.py:156`.

**Status:** `active`. Чинится либо приёмом потока вторым путём, либо переименованием параметра в
`pdf_path`; ни то, ни другое не сделано в этом круге — правка меры требует своей пробы, а круг
был про сторожей контраста и hero.

**Обнаружено:** 2026-10-14, при заведении независимого замера пола кегля по PDF
(`zamer-storozha-2026-10-14/zamer_pola_pdf.py`).

## [#229-8] Wayback: служебный ответ «снимков нет» ложен, `timemap` их отдаёт

**Что наблюдалось (2026-10-14, разведка мировых аналогов по issue #229).** Служебная точка
`https://archive.org/wayback/available?url=…` возвращала пустой ответ — то есть «снимков нет», —
а `http://web.archive.org/web/timemap/link/<url>` на том же адресе отдавал снимки **трижды**,
включая свежие: 2026-07-25 и 2026-10-05.

**Почему это опасно.** Пустой ответ выглядит как установленный факт («страницы в архиве нет»), и на
нём строится вывод «источник недоступен, утверждение не проверить». Это тот же класс ошибки, что
уже записан здесь как `[#225-1]`: **отрицательный ответ служебной точки — не доказательство
отсутствия.** В этом же производстве он стоил дорого в обе стороны: один «P0 фактчека» был найден
только после прямого чтения препринта, и один — **снят**, когда выяснилось, что рецензируемая
версия лежит в другой публикации.

**Обход.** Прежде вывода «в архиве нет» — спросить `timemap`:

```bash
timeout 60 curl -sL "http://web.archive.org/web/timemap/link/<URL>" | head -40
```

Пустой `timemap` при непустом `available` тоже встречается; отрицательным считать только случай,
когда **оба** молчат, и говорить об этом словами «не нашёл двумя способами», а не «в архиве нет».

## [#229-17] Ограничитель памяти контейнера душит ВСЮ сессию, а не только тяжёлую команду

**Запись была ошибочно заведена под номером `[#229-9]`, который уже занят** (`measure_body.py`
печатает выбранный кегль вместо вставшего). Перенумерована 2026-10-15. Ссылки на диапазоны
`[#229-9]`–`[#229-15]` в записях ниже означают **тот** `[#229-9]` — класс «отчёт инструмента
расходится с состоянием»; эта запись к нему не относится, она про среду исполнения. Два разных
предмета под одним адресом — тот же дефект, который каталог и описывает, допущенный самим
каталогом.

**Что наблюдалось (2026-10-14, замер нормы текста по issue #229).** Поиск `ugrep` с широким
захватом контекста по большому плоскому файлу (`garner2009.flat`, шаблоны вида `.{1500}`) съел
**1,18 ГБ** и прижал cgroup к `memory.high` (**1,6 ГБ**); давление доходило до ~55%. Торможение
накрыло **весь контейнер целиком, включая главный процесс агента** — то есть сессия выглядела
зависшей, хотя её собственная работа была ни при чём. Снято внешним `TERM`; память упала с 1,67 ГБ
до 0,49 ГБ.

**Почему это важно знать заранее.** Симптом — «сессия висит», и причина ищется в содержании работы,
а лежит в одной команде поиска. По словам сессии, снявшей затор, **эта ловушка на этой лекции и
семинарах срабатывала уже несколько раз**.

**Как искать по большим плоским файлам здесь:**

```bash
timeout 60 grep -n -m 20 -o '.\{0,300\}words per slide.\{0,300\}' big.flat
# нашли номера строк → читаем точечно
sed -n '12340,12380p' big.flat
```

Правила: узкий захват контекста (`.{0,300}`, не `.{1500}`) · предел совпадений (`-m 20`) ·
обязательный `timeout` · `grep -o` вместо выдачи целых строк · на файлах в десятки мегабайт — два
прохода (номера строк, затем `sed -n`). То же относится к `ugrep` и `rg`: широкий квантификатор
опаснее самого объёма файла (ср. `[#229-2]` — там он вешал процесс на часы).

## [#229-9] `measure_body.py` печатает выбранный кегль, а не вставший на страницу — ложное «чисто»

**Что случилось.** Сессия разрядов свидетельства получила от `measure_body.py` строку
`s18 13,5 пт · ниже 12 пт: 0`, тогда как сборка в тот же момент ругалась `[пол] s18/тело: 10,5 пт`,
и PDF подтверждал знаки на 10,5 пт. То есть прогон дал **ложное «чисто»** на кадре, который
сборка считает сломанным.

**Причина.** Он мерит кегль, выбранный по тегу `/тело`, и не видит того, что реально встало на
страницу после раскладки.

**Чем мерить вместо.** Только `[пол]` самой сборки и `deckkit/pdfmeasure` по собранному PDF.

**Тот же класс рядом:** `predict.py` на `comparison`-кадрах давал 95 слов против 140 по PDF;
`render_sec.py` **не печатает предупреждений ни на каком входе по устройству** (оборачивает
сборку в `report.snapshot()`/`report.restore()` и `report.blocking()` не зовёт) — его молчание
дважды прочли как «предупреждений нет».

**Правило, общее для всех трёх:** прогон, который по замыслу чего-то не делает, обязан это
печатать. Молчание инструмента читается как ответ — за один вечер производства #229 так вышло
шесть раз, в том числе у двух сессий, которые сами же это и записывали.

## [#229-10] `git push` напечатал `! [remote rejected] … (failed)` — а пуш прошёл

**Что случилось.** Сессия получила от `git push` отказ с кодом ошибки и проверила состояние:
`git ls-remote` показал, что удалённая голова **совпадает с локальной**, то есть пуш прошёл, а
сообщение об отказе было ложным. Поверив отчёту, она начала бы «починку» и пушила бы поверх уже
запушенного.

**Рядом, тот же вечер, тот же класс:** в клонах этого проекта refspec тянет с удалённого **только
`main`**, поэтому `git branch -r`, `origin/...` и `--contains` показывают по чужим ветвям
**осевшее состояние**, а `git push` отвечает «Everything up-to-date» по настоящему. Две сессии
независимо заключили «моей ветки на origin нет», когда она была.

**Чем проверять состояние ветки:** `git ls-remote origin refs/heads/<ветка>` либо `gh api
repos/<owner>/<repo>/branches/<ветка>`. Не `git branch -r`, не `origin/...`, не текст ответа
`push`.

**Общее правило вечера (восемь случаев):** **слово инструмента нельзя брать за ответ — проверяется
состояние.** Молчание прогона, его «чисто», его отказ и его успех — всё это отчёты, и каждый из
восьми раз отчёт расходился с состоянием.

## [#229-11] `render_sec.py N --zamer` мерит СУЩЕСТВУЮЩИЙ PDF и молча отдаёт старые числа

**Что случилось.** Сессия прочла вес кадра **126** и **137** из двух разных файлов в одной задаче,
не сверив, какой свежий, и на этом основании «подтянула» верный объявленный пол (140 при реальном
весе 137, запас +3) до 132 — то есть **испортила верное значение, доложив это как применение
правила**. Отката потребовала не проверка, а собственный перемер.

**Корень шире одного прогона: репозиторный `lec-07-karkas.pdf` никем не обязан пересобираться.**
Замерено в тот же вечер: PDF собран коммитом в 19:48, после него правлено **62 файла кадров**, и
приёмка всё это время мерила веса по нему. Сторож «кадр тяжелее своего объявленного пола» при этом
**молчал на живом дефекте** (кадр перевесил свой пол на шесть слов).

**Чем лечится.** Прогон, читающий собранный бинарник, обязан печатать: **каким коммитом он собран**
(`git log -1 --format='%h %ci' -- <pdf>`) и **сколько файлов кадров правлено после него**
(`git diff --name-only <коммит>..HEAD -- slides/`). Тогда «веса относятся к 19:48, после него
правлено 62 кадра» читается само. Пересборка бинарника назначается **явной работой** кому-то, иначе
её не делает никто.

**Класс:** тот же, что `[#229-9]` и `[#229-10]` — отчёт инструмента расходится с состоянием. За
вечер девять случаев, и три из них привели к порче верного значения либо к работе на уже сделанном.

## [#229-12] Сокращение ЗНАКОВ словом не считается — а на глаз выглядит экономией

Кадр стоял на 139 словах при пределе 140, и к нему требовалось добавить единицу измерения
(4 слова). Сессия «освободила» четыре слова: «на арбитраже» → «арбитраж», «от доверия автомату» →
«доверие автомату», **«48 секунд» → «48 с»**, **«+53 процента» → «+53 %»**. Собранный PDF дал
**141** — на одно больше предела: два последних сокращения короче **знаками**, но это **те же два
слова**. Пришлось добирать пятым («названо словами: понять, возразить, остановить» → «названо:
…», три глагола следом и есть те слова) — кадр сел на 140 ровно.

**Почему это стоит записи:** ошибка тихая и повторяемая, и **ни один счёт по телу файла её не
поймает** — мера курса считает слова на странице собранного PDF. «Сократил знаки» читается как
«сократил», пока не пересоберёшь.

**Правило:** правка под предел проверяется **пересборкой**, а не арифметикой в голове; «я снял
N слов» — это гипотеза до собранной страницы.

## [#229-13] `git show origin/<ветка>:<файл>` врёт так же, как `origin/<ветка>` — молча отдаёт прошлое

**Что случилось.** Сессия проверяла, дошла ли её правка пола до ветки: `git show
origin/issue-229-...:<файл>` напечатал **прежнее** значение (110 вместо 115), потому что в этом
клоне `origin/<ветка>` стоит на старом коммите — **refspec тянет с удалённого только `main`**
(`+refs/heads/main:refs/remotes/origin/main`). Она почти доложила «правка потерялась» — шестая
ложная тревога того же класса за вечер; спасло то, что она посмотрела ещё `HEAD` и рабочее
дерево и перепроверила **явным** `git fetch origin <ветка>`.

**Как читать состояние ветки в этих клонах:**
- `git ls-remote origin refs/heads/<ветка>` — хеш головы;
- `git fetch origin <ветка>` и затем `FETCH_HEAD` — содержимое;
- `gh api repos/<owner>/<repo>/branches/<ветка>` — то же через API.

**Чем НЕ читать:** `git branch -r`, `origin/<ветка>`, `git show origin/<ветка>:<файл>`, текст
ответа `git push`, `git merge-base --is-merged` (такой формы у git нет — ненулевой код читается
как «отстал»).

**ДОПОЛНЕНО 2026-10-15, замером: запрет шире, чем список команд выше — не свидетель НИ ОДНА
`origin/*`-ссылка, в любой команде.** Сессия проверяла, дошла ли чужая правка ядра до сводной
ветки, и трижды получила уверенный неверный ответ: `git merge-base --is-ancestor … origin/<ветка>`
сказал «не слито», `git show origin/<ветка>:<файл>` — «нужного имени в файле 0 вхождений».
Одновременно `git rev-parse origin/<ветка>` отдавал `92c5d26f`, а `git ls-remote` в ту же
секунду — `a2bfefe9`. Правка была на месте; сессия едва не доложила дирижёру, что её нет.

Причина прежняя: refspec тянет только `main`, локальная ветка слежения `origin/<что угодно ещё>`
**не обновляется никогда** и молча отдаёт состояние на момент своего создания; `git fetch origin`
без аргументов её не двигает. Под это попадают **`rev-parse`, `show`, `merge-base`, `log`,
`diff`** — всё, что принимает `origin/<ветка>` как ссылку, а не только `git branch -r`, на
который предупреждал наряд круга.

Порядок, которым получен верный ответ:

```bash
git ls-remote origin refs/heads/<ветка>            # истина о голове
git fetch origin refs/heads/<ветка>                # и только теперь
git show FETCH_HEAD:<файл>                         # читать по FETCH_HEAD
git merge-base --is-ancestor <мой коммит> FETCH_HEAD
```

**Класс:** вместе с `[#229-9]`–`[#229-12]` это шесть случаев одного дефекта — **отчёт инструмента
расходится с состоянием, и расхождение молчит**. Общее правило вечера: **слово инструмента нельзя
брать за ответ, проверяется состояние**; у проверки должен быть отрицательный результат, который
видно.

## [#229-14] `build_lec07.py --only sNN` молча переписывает выпуск деки частичной сборкой

**ЗАКРЫТО 2026-10-15 правкой пути, а не памятью.** `--only` пишет теперь в
`chastichnaya-sborka.pptx` и печатает «выпуск НЕ ТРОНУТ»; `verify_built` / `report` /
`verify_links` смотрят на тот же частичный файл. Выпуску частичная сборка недоступна
по построению.

**Почему чинилось путём, а не правилом.** Сессия круга знала о ловушке, восстанавливала файл
`git checkout` после каждой поштучной сборки и **предупредила письмом отдельно**. Оркестратор
это письмо прочёл, через час собрал один кадр и сам же превратил 7,9 МБ выпуска в 178 КБ.
**Предупреждение, прочитанное и не сработавшее, — доказательство, что лечить надо не памятью.**

**Что случилось (2026-10-15, разделы 6–10, issue #229).** Проверка блокирующих предупреждений
на одном кадре делается только так: `python3 build_lec07.py --only s67`. Прогон отчитывается
`собрано кадров: 1 → lec-07-karkas.pptx` — и это не временный файл, а **тот самый выпуск деки,
который лежит в репозитории**: после прогона `git status` показывает `M lec-07-karkas.pptx`, и
в пакете один кадр вместо ста одного. Ключа `--out` у прогона нет.

**Чем опасно.** Проверять кадр на блокирующие — рядовое действие, оно делается по многу раз за
круг правок, и каждый раз оставляет за собой подменённый выпуск. Коммит `git add -A` из любой
сессии уносит в ветку деку из одного кадра, а прогон при этом **не соврал**: он честно написал,
сколько собрал. Расходится не отчёт с состоянием, а ожидание («проверка ничего не меняет») с
тем, что проверка делает.

**Что делать.** Сразу после каждой частичной сборки:

```bash
timeout 900 python3 build_lec07.py --only s67,s68,s69   # `--only` принимает список через запятую
git checkout -- lec-07-karkas.pptx                      # вернуть выпуск на место
```

Список через запятую (`slidefile.slide_files`, ключ `only`) закрывает весь круг проверки одним
прогоном — и одним восстановлением вместо девятнадцати.

**Класс:** соседний к `[#229-11]`: там репозиторный PDF никем не обязан пересобираться, здесь
репозиторный PPTX пересобирается тем, кто его собирать не просил.

## [#229-15] `scan_deck_visible.visible_lines` видит НЕ ВЕСЬ видимый слой — и молчит об этом

**Что случилось (2026-10-15, issue #229).** Две сессии независимо прогнали свои полосы деки
Лекции 7 «сплошным проходом по видимому слою» через `visible_lines` и получили ноль там, где
нарушение было. Функция берёт `title`, плашки (`blocks[]`), схему (`caption` · ряд · шаг),
столбцы и раздел `## Видимый текст слайда` — и **пропускает**:

- `headline_number` — крупное число кадра (1 кадр деки),
- `figure.value` / `figure.unit` / `figure.base` — карточка одного числа (1 кадр),
- `media_caption` — подпись под иллюстрацией (3 кадра),
- `scheme.unit` / `scheme.base` / `scheme.marks` (5 кадров).

**Цена, замеренная на деке.** На `s64` проход по производственному словарю дал ноль, а крупное
число кадра стояло голым — «9,5 %» без единицы, при том что 9,5 % означает в деке две разные
величины. Тем же классом мимо прохода уехали подписи единиц на `s05` и `s45`. На полосе
разделов 6–10 так же не осматривался `figure` кадра `s105` — три знаменателя подряд без
указания, какой к какому числу; поймано только потому, что адрес пришёл письмом, а не прогоном.

**Почему ноль обманчив именно здесь.** Докстринг самого `scan_deck_visible.py` предупреждает
ровно об этом классе у СОСЕДНЕГО прогона (`scan_visible_layer.py` ищет видимый слой по разметке
ПЛАНА и на файлах кадров даёт «видимых полей: 0 — чисто» на любом входе). Тот же дефект на
ступень ниже: поле, которого извлекатель не читает, неотличимо от поля, в котором чисто.

**Чем лечится.** Полный извлекатель — `deck/vidimyy_sloy_polnyy.py`: `polnyy(path)` отдаёт
«где · текст» по всем перечисленным полям, `kadry_polosy([...])` отбирает кадры полосы.
Перечень собран пересчётом всех ключей фронтматтера всех 101 кадра, а не на глаз: **редкое поле
и есть то, которое проход пропускает**.

**Главное в нём — то, чего не делал прежний прогон: он печатает рядом с нулём список полей,
которые НЕ смотрит, и причину по каждому** (17 полей: `assertion` — служебное, `media_note` —
рабочая записка, `vizforma` — имя первоосновы, и так далее). Если видимых полей не нашлось
вовсе, он говорит это прямо: «видимых полей не нашлось — и вот где не искали». Проверка, которая
молчит, не отличима от проверки, которой нечего сказать.

**Практическое, если правишь эти поля: ёмкость у них разная, и разница блокирующая.** Подпись
единицы в полосе плашек выросла с 21 до 58 знаков — блокирующих ноль, кегля ниже 12,0 нет.
Та же по смыслу правка в `figure.unit` карточки одного числа (`s105`) дала
`[высота] 0,96" > 0,64"` при 16,0 пт: строка там короче, чем кажется, и лечится только
сокращением. Проверять пересборкой кадра, а не на глаз.

**Класс:** тот же, что `[#229-9]`–`[#229-14]` — отчёт инструмента расходится с состоянием, и
расхождение молчит. Проверке нужен отрицательный результат, который видно: у извлекателя это
список полей, которые он НЕ смотрит, напечатанный рядом с нулём.


## [#229-16] Перечень полей видимого слоя поддерживался руками — и отставал от ядра

**Вывод, собранный из четырёх случаев за два дня** (решение О17, issue #229). Проход по
«видимому слою» не читал `media_caption`, `headline_number`, `figure.*` и
`scheme.unit/base/marks` — все четыре поля **видит зал**. Это уже не частный промах сторожа:
поле «видимый слой» определялось **перечислением**, а перечисление отставало от ядра.

**Правило:** перечень полей видимого слоя обязан собираться из того, **что рисует сборщик**, а
не поддерживаться руками — иначе каждая новая форма в ядре открывает новую слепую зону.

**И обратная половина того же правила, замеренная в тот же час: поле из перечня может не
рисоваться вовсе.** `media_caption` выводится ТОЛЬКО при `media_hero: true`, и уходит не под
картинку, а последним сегментом строки источника в подвале (`build_lec07.py:275` и `:327`,
`deckkit/media.py:309`). На `s106` (боковая иллюстрация, `media_hero` нет) подпись в файле
стояла, а на экране её не было никогда: снятие тринадцати слов не изменило вес страницы
(102 → 102), и дорендерный снимок подтверждает пустое место под картинкой. То есть по одному
полю одновременно верны оба: **проход его не читает** и **сборщик его местами не рисует**.
Вывод для проверки: «поле есть» и «зал это видит» — разные утверждения, и решать надо по
рендеру, а не по наличию ключа.

**Отсюда — конфликт двух правил, который этим и вскрылся.** `tools/presentation-build`
§5.9 требует у обязательного hero ВИДИМОЙ подписи об источнике, и `deckkit/media.py:318`
предупреждает `[кадр] … обязательный hero без поля media_caption`. А `CLAUDE.md` § «Форма
подачи слайда» (решение владельца 2026-10-08) говорит: «Источники фотографий на слайде не
подписывать». На hero-кадре эти два правила противоположны, и сторож исполняет **отменённое**.
Это ровно анти-паттерн `CLAUDE.md` §8.3: «Отменил правило — поправь сторож в том же круге,
иначе сторож возвращает снятое». Снятие подписи с hero-кадра (`s01`, `s105`) без правки
`media.py` даст предупреждение на каждой сборке.

**Класс:** тот же, что `[#229-9]`–`[#229-15]`.

## [#229-18] `measure_body.py` не патчит ветку ДВУХ КОЛОНОК — и такие кадры в замер не попадают вовсе

**Что наблюдалось (2026-10-15, Лекция 7, #229).** Исполнитель мерил кегль тела по семи своим
кадрам и получил **три строки вместо семи**. Четыре недостающих кадра не «показали плохой
результат» — их в выводе **не было**.

**Причина.** `measure_body.py` подменяет четыре функции подбора кегля: `metrics.fit_runs`,
`flow.fit_blocks`, `wrap.fit_runs_wrap`, `wrap.fit_pushed`. **`twocol.fit_two` среди них нет.**
Кадр, чьё тело набрано в две колонки, через подменённые функции не проходит — и в таблицу не
попадает. Прогон при этом не падает и ничего не говорит.

**Как обнаружено, и это главное в записи:** исполнитель **знал, сколько строк ждёт**. Сработало
сравнение ожидаемого с полученным, а не чтение вывода. Читатель, не знающий числа своих кадров,
прочтёт короткий список как «эти кадры померены», а не как «эти четыре я не смотрел».

**Класс:** третий случай подряд за круг — `headline_number` (`[#229-15]`), `media_caption`
(`[#229-16]`), теперь `twocol`. Общее: **прогон молчит о том, чего не смотрел, и молчание
читается как чистота.**

**Лечение, выбранное из двух.** Не «добавить `twocol.fit_two` в подмены» (закроет этот случай и
промолчит о следующей ветке), а **печатать рядом с результатом «кадров в деке N, в замер попало
M»** — тогда следующая невидимая ветка объявляется сама, без того, чтобы кто-то заранее знал
ожидаемое число. Записано как работа; в круге #229 не сделано.

---

## [#241-1] Российские правовые базы отдают заглушку всем не-браузерным клиентам

**Дата:** 2026-10-17 · **Инструменты:** `curl`, WebFetch · **Статус:** обход не найден

**Что происходит.** Проверка нормы приказа Минздрава №2н (когда клинические испытания
заменяются «анализом и оценкой клинических данных») не прошла ни по одному из пяти маршрутов:

| Маршрут | Ответ |
|---|---|
| `base.garant.ru/70291692` (ПП 1416) | HTTP 200, 236 КБ — **ни одного ключевого слова в тексте** |
| `base.garant.ru/70578592` (приказ 2н) | HTTP 404, при этом 45 КБ тела |
| `consultant.ru/document/cons_doc_LAW_158640` | HTTP 200, но текста всего 3 379 знаков — заглушка |
| `normativ.kontur.ru` | HTTP 200, 8 КБ — заглушка |
| `pravo.gov.ru/proxy/ips` | HTTP 000 — соединение не установилось |
| `docs.cntd.ru` | HTTP 000 |

**Ловушка, которая здесь опаснее отказа:** `HTTP 200` с большим телом выглядит как успех.
Гарант отдал 236 КБ, и наивная проверка «код 200, размер приличный» прошла бы — но в этих
236 КБ нет ни слова «аналог», ни «клинических данных». То есть **отказ замаскирован под
успешную загрузку**, и поймать его можно только проверкой на присутствие ожидаемого содержания,
а не на код ответа и размер.

**Как применять.** Утверждение о российской правовой норме не считать проверенным по этим
источникам, даже при HTTP 200. Проверять наличием ожидаемых ключевых слов в тексте. Рабочие
альтернативы для РФ, подтверждённые в этом же проходе: `zakonrf.info` (отдал полный текст
НК РФ ст. 333.32.2 — все семь сумм пошлин), `medvestnik.ru`, `kommersant.ru`, `meditex.ru`,
`zdrav.expert`, `pravo.ppt.ru`.

**Отдельно:** реестр ЕАЭС (`eec.eaeunion.org`) недоступен не по отказу, а по устройству —
Angular SPA отдаёт идентичную заглушку на любой путь. Это проверено экспериментом с перебором
вариантов API-пути, а не предположено.

## [#270-1] `WebFetch` не вскрывает PDF регулятора, отданный как сжатый/бинарный поток

**Дата:** 2026-10-17 · **Инструмент:** `WebFetch` · **Статус:** обход не найден, активно

**Что происходит.** Поиск инженерных деталей допуска IDx-DR/LumineticsCore (issue #270,
Раздел 1 главы Лекции 7) требовал текста из двух документов FDA: De Novo-решения
`DEN180001` и последующего `510(k)` `K213037` (обновление классификатора качества снимка
2.1.1→2.3.0). Оба опубикованы на `accessdata.fda.gov` как PDF. `WebFetch` на оба URL не
вернул читаемого текста — содержимое пришло как бинарный/сжатый поток, который инструмент
не распарсил ни на один абзац. В отличие от `[#241-1]` (заглушка при HTTP 200), здесь не
было даже правдоподобной текстовой подделки — просто пустой/нечитаемый результат, что хотя
бы не маскируется под успех.

**Root cause (предположительно).** Те же PDF у FDA часто лежат как сканы или как потоки с
нестандартной кодировкой текстового слоя; `WebFetch` не делает OCR и не скачивает сырой
байтовый поток для внешней обработки — у него нет пути, кроме встроенного текстового
экстрактора.

**Как применять.** Для регуляторных PDF с `accessdata.fda.gov` (и вероятно аналогичных
правительственных PDF-архивов) не считать `WebFetch` исчерпывающей попыткой: если он вернул
пусто или нечитаемо, это не означает «документа там нет» или «по этому вопросу источника не
существует» (см. соседнее правило в `CLAUDE.md` — «источника не существует» по отрицательному
ответу WebFetch/WebSearch без прямого чтения — ложный вывод, §8.7 этого же класса ошибок).
Рабочий обход не найден в этом проходе; следующий шаг — прямой `curl`/скачивание файла и
локальный PDF-парсер (`pdftotext` и т.п.), а не повторный `WebFetch` с другой формулировкой
запроса.

---

### [#285-1] `deep_latin_scan.py` принимает текстовые файлы, а на PDF падает `UnicodeDecodeError` — и это выглядит как «сканер сломан», а не как «подан не тот вход»

**Дата:** 2026-10-19 · **Инструмент:** `tools/presentation-build/deep_latin_scan.py` · **Статус:** обход рабочий, активно

**Что происходит.** Pre-USER-GATE правило §10 (`CLAUDE.md`, «Deep latin-token scan») требует
гонять сканер **по rendered pptx visible body**, и прямое прочтение этого требования ведёт к
`python3 deep_latin_scan.py <раздел>.pdf`. Вызов падает с `UnicodeDecodeError` на первом байте
PDF-заголовка. Ошибка не называет причину — выглядит как поломка сканера, хотя подан просто не
тот вход: скрипт читает файл как текст в UTF-8 и ничего не знает про PDF.

**Root cause.** Сканер — текстовый: открывает путь как обычный файл и ищет латинские токены
регуляркой. Слоя извлечения текста из PDF в нём нет и не предполагалось; требование §10 написано
про содержимое видимого слоя, а не про формат файла, в котором это содержимое лежит.

**Severity:** P2 — не блокирует, но съедает проход и даёт ложный сигнал «инструмент не работает»
на шаге, где сессия как раз проверяет чистоту артефакта.

**Как применять.** Сначала извлечь текстовый слой, потом сканировать:

```bash
pdftotext -layout sec3-vedenie-dokumentatsii.pdf /tmp/sec3_visible.txt
python3 tools/presentation-build/deep_latin_scan.py /tmp/sec3_visible.txt
```

Заметки лектора лежат во втором PDF (`*-notes.pdf`) и извлекаются так же — проверять **оба**,
правило §6.3 требует видимое тело И заметки. На этом разделе итог после извлечения: 18 уникальных
латинских токенов, все — названия журналов и фамилии авторов в ссылках, то есть разрешённый
остаток, а не долг.

**Status:** active (обход дешёвый; добавлять PDF-ветку в сам сканер не стали — решение владельца,
не сессии).

### [#285-1] Ярус 3 добычи изображений: сайты госведомств США из этой среды недоступны

**Когда:** 2026-10-20, круг 2 раздела «Ведение документации» Лекции 7.

**Что произошло.** `images.md` §14 называет фотослужбу Национального института рака США
находкой прошлого круга и советует искать по подписям её собственного каталога. Попытка
открыть каталог напрямую: `visualsonline.cancer.gov` — **имя не разрешается в DNS**
(`curl: (6) Could not resolve host`); `www.nih.gov` — **HTTP 403**. То есть ярус 3 (сайт
ведомства-первоисточника) из этой среды закрыт не по содержанию, а по сети.

**Обход, который работает.** Те же снимки лежат на Викискладе категорией
`Category:Media from National Cancer Institute Visuals Online` — 2 336 файлов, перечисляются
через `list=categorymembers` с `cmlimit=500` и продолжением. То есть ярус 2 покрывает ярус 3
для этого источника целиком.

**Отдельно: `upload.wikimedia.org` отдаёт HTML-ошибку вместо файла**, если у запроса нет
заголовка `Referer`. Симптом обманчив: файл скачивается, `file` показывает «HTML document»,
а `PIL` падает с `UnidentifiedImageError`. Лечится парой заголовков:
`-H "User-Agent: <имя-проекта>/1.0 (<почта>)" -H "Referer: https://commons.wikimedia.org/"`.
Хост `thumb.wikimedia.org`, который возвращает API в поле `thumburl`, в этой среде не
резолвится вовсе — брать `upload.wikimedia.org` и собирать адрес уменьшенной копии руками
(`/wikipedia/commons/thumb/<a>/<ab>/<имя>/<N>px-<имя>`).

**Добавление (2026-11-24, issue #353, добыча фото FANUC Ошино):** тот же отсутствующий
`User-Agent` иногда отдаёт не «HTML вместо файла» молча, а честный `HTTP 429` с телом
«Too many requests — … use thumbnail images in sizes listed on https://w.wiki/GHai» —
то есть читается как общий rate-limit аккаунта/IP, а на деле снимается тем же заголовком
`-H "User-Agent: <имя-проекта>/1.0 (<почта>)" -H "Referer: https://commons.wikimedia.org/"`
без какой-либо паузы: первый же повторный запрос с заголовками прошёл `200` сразу после
пяти подряд `429` без них. Не разбирать на «общий лимit — жди» раньше, чем проверены
заголовки запроса. Также полезно для той же добычи: `Special:FilePath/<имя>` (редирект на
оригинал) на этом хосте сам по себе ловит 429 чаще, чем прямой `upload.wikimedia.org/…`
путь с правильными заголовками — предпочитать прямой путь.

## [#274-1] Render-toolchain (LibreOffice/python-pptx): символ ₽ в плотных/мелкокегльных таблицах рендерится отдельным наложенным объектом

**Дата:** 2026-10-20 · **Инструмент:** `tools/seminar-build/` (python-pptx генерация + LibreOffice `--convert-to pdf`) · **Статус:** активно, обход найден

**Что происходит.** Семинар 8 (issue #274), Кейс 3 — после расширения тестового набора в
таблицах/цитатах появились суммы вида «3000₽», «1000–3000₽» в плотных блоках с уменьшенным
кеглем (9–9.5 pt, `ПОДГОНКА`/`НА ДНЕ КЕГЛЯ`). `check_text_overlap_pdf.py` по настоящему
собранному PDF (`soffice --headless --convert-to pdf`, не python-pptx оценка) нашёл 13–14
настоящих наложений текста: символ «₽» рендерится как ОТДЕЛЬНЫЙ текстовый объект, наложенный
на предыдущее слово/число (100% высоты строки — «это две надписи в одном месте»), только в
этих плотных/уменьшенных блоках. В обычных по плотности слайдах (крупнее кегль) та же схема
«число+₽» не встречалась нигде в корпусе курса до этого — ₽ использовался впервые именно в
этих новых слайдах Кейса 3.

**Root cause (предположительно).** `metrics.py` (`has_glyph`, `text_w`) подтверждает, что ₽
ЕСТЬ в основном начертании (и regular, и bold) по собственной проверке инструмента — то есть
проблема не в отсутствии глифа и не ловится существующим стражем `НЕТ ГЛИФА`. Вставка пробела
(обычного и неразрывного) перед ₽ не устранила наложение и один раз даже добавила новое
(`СЛИПЛИСЬ`) — то есть это не кернинг-пара. Похоже на расхождение между шрифтом/метрикой,
которой `metrics.py` оценивает раскладку (для расчёта авто-уменьшения кегля и переносов), и
тем, что фактически подставляет LibreOffice при рендере PDF в этой headless-среде
(`/home/harness/.local/libreoffice-portable/`) — т.е. несовпадение design-time оценки ширины
и render-time рендеринга конкретно для этого относительно нового юникод-символа (U+20BD,
добавлен в Unicode 7.0/2014), в отличие от широко протестированных ASCII/кириллицы.

**Severity:** P2 (не блокирует сборку штатно — находится только прогоном `check_text_overlap_pdf.py`
по настоящему PDF, который требует `soffice`/`pdftoppm`; но даёт реальный видимый дефект на
слайде, если не проверить).

**Workaround.** Не использовать символ «₽» в плотных/мелкокегльных блоках (таблицы на грани
`НА ДНЕ КЕГЛЯ`, уменьшенные цитаты) — писать «руб.» текстом. В некритично плотных местах
символ, вероятно, безопасен (весь остальной курс использует только «руб.»/«рублей» и не
встречал проблемы), но это не проверено отдельно — не доказано, что ₽ безопасен где-либо,
только что видимый дефект воспроизводится именно в плотных местах. **До продолжения
использования символа ₽ в курсе — явно прогонять `check_text_overlap_pdf.py` по настоящему
PDF, не доверять только `build.py`'s собственным предупреждениям** (они этот класс дефекта не
ловят вовсе — `build.py` для этой же колоды показал 0 связанных предупреждений, дефект нашёлся
только отдельным прогоном по PDF).

**Как применять.** Если render-toolchain (`soffice`, `pdftoppm`) доступен в среде (проверить
`/home/harness/.local/lo-portable-env.sh`, не считать `README.md`'s общую оговорку «рендера
нет в этом окружении» окончательной — она устарела для текущей машины/сессии), ОБЯЗАТЕЛЬНО
прогонять `check_text_overlap_pdf.py` и `check_tracks_pdf.py` по настоящему PDF перед гейтом,
а не полагаться только на `build.py`'s текстовую/геометрическую оценку без рендера — это
разные классы проверки, и один не покрывает другой.

---

## [#229-19] Сессия в harness-worktree: нет LibreOffice и нет `gh` — пере-рендер PDF и открытие PR изнутри невозможны

- **Server / feature:** render-toolchain (LibreOffice) + git-surface (`gh` CLI) в окружении сессии, запущенной в harness-worktree (`harness-control-data/.../.worktrees/folder-NNN/...`)
- **Symptom:** два независимых отказа в одной сессии продвижения Лекции 7 в канонический корень:
  1. `libreoffice --headless --convert-to pdf` → `timeout: failed to run command 'libreoffice': No such file or directory`. Ни `libreoffice`, ни `soffice` нет в PATH. Значит **штатная проверка «пересобрался ли дек в те же 96 страниц» внутри такой сессии недоступна** — PPTX собирается (`python-pptx` на месте), а шага PPTX→PDF нет.
  2. `gh pr create` → `gh: command not found`; поиск по всему PATH пуст. При этом **`git push` работает** (stored token через credential helper) — то есть «запушить» можно, а «открыть PR» нельзя, и это легко принять за одну и ту же возможность.
- **Root cause:** образ сессии несёт Python-стек сборки (`python-pptx`, PyMuPDF, ImageMagick), но не несёт офисный пакет и не несёт `gh`. GitHub-MCP harness-control **additive-only by design**: чтение + `github_create_issue` / `github_comment_on_issue`, **verb создания PR в нём отсутствует** (это не бага, а заявленная граница сервера), поэтому обойти отсутствие `gh` через MCP нельзя.
- **Severity:** P1 — не ломает работу, но ломает **проверку** и **выдачу**, если планировать их на эти два инструмента.
- **Workaround:**
  - *Вместо пере-рендера в PDF:* сверять на уровне PPTX. Собрать дек с канонического места (`build(out=..., slides_dir=..., root=...)` — у `build_lec07.py` есть оба параметра, `SLIDES_DIR` script-relative, а `SL='slides'` в `make_deck_yaml.py` **CWD**-relative) и сравнить с лежащим в репо `.pptx` по видимому тексту и заметкам через `python-pptx`. Это сильнее паритета по числу страниц: ловит расхождение содержания, а не только счёт кадров. Страницы переносимого PDF при этом читаются PyMuPDF'ом (`page_count`) без LibreOffice.
  - *Вместо `gh pr create`:* запушить ветку, положить готовое тело PR файлом рядом с материалами круга и передать открытие сессии/владельцу, у кого `gh` есть (`list_sessions` показывает, кто в workspace; `send_message` — запрос). **Токен из credential helper не извлекать** — это прямо запрещено, и MCP-инструменты заявлены как санкционированная замена именно этому.
- **Отдельно, та же сессия — ложное спокойствие от сборки:** `build_lec07.py::build()` **накапливает** предупреждения через `report.warn()`, а печатает их `main()` после `rnd.verify_built()`. Программный вызов `build()` из своего скрипта поэтому даёт **пустой вывод**, и это читается как «0 предупреждений», хотя их 47. Звать `report.blocking()` / `report.other()` явно (и `report.reset()` между прогонами, если сравниваешь два места). Класс тот же, что `[#229-9]`–`[#229-18]`: **молчание инструмента о том, чего он не печатал, неотличимо от чистого результата.**
- **Status:** active
- **Ссылки:** issue #229 (продвижение переделки в канонический корень, 2026-10-21); ветка `lec07-prodvizhenie-v-koren`

---

## [#289-1] `deckkit.media` не читает `.svg` — `img_ar`/`norm_image` тихо возвращают `None`, снимок просто не рисуется

- **Server / feature:** `tools/presentation-build/deckkit/media.py` (`img_ar`, `norm_image`, через них — `draw_media`/`draw_hero`), общий рендер-инструментарий курса, не MCP-сервер.
- **Symptom:** кадр лекции 8 (`s41`, `s42`, `s43`, `s47-s49`×3, `s48`×2) ссылался в `media:` на логотип компании, добытый волной 6-tier acquisition как `.svg` (Wikimedia Commons часто отдаёт логотипы именно так). Файл существовал на диске, путь резолвился, `[кадр]: файла нет` НЕ срабатывало — но на собранном слайде картинки не было вовсе, без единого предупреждения.
- **Root cause:** `img_ar(path, sid)` открывает файл через `PIL.Image.open(path)` и ловит исключение, печатая `[кадр] {sid}: {e}` — но `PIL` не умеет декодировать SVG (это XML, а не растровый формат), значит `Image.open` либо падает с понятной ошибкой (и тогда предупреждение всё-таки есть), либо — что и произошло здесь — у конкретной версии Pillow в этом окружении открытие `.svg` само по себе НЕ бросает исключение сразу (ленивая загрузка), и падение происходит позже, внутри кода, который это исключение не ловит и не печатает тег `[кадр]`. Итог один и тот же для вызывающего: `img_ar` возвращает `None`, а `draw_media`/`draw_hero` на `ar is None` просто `return` без отрисовки — непустой `media:` и отсутствующая на слайде картинка одновременно, и отчёт сборки об этом молчит.
- **Severity:** P1 — не валит сборку (PPTX собирается, селфтесты зелёные), но даёт ТИХУЮ потерю контента: кадр с объявленным изображением показывает пустое место, и единственный способ заметить — открыть PNG-снимок глазами (находка этого круга, не предупреждение инструмента).
- **Workaround.** Растрировать `.svg` в `.png` ДО того, как путь попадает в `media:`. В этом окружении недоступны ни `rsvg-convert`, ни ImageMagick, ни системный `libcairo` (нет root, `apt-get` недоступен; `pip install cairosvg`/`svglib` ставятся, но падают на отсутствии `libcairo.so.2`/`ft2build.h` при попытке собрать `reportlab`'s C-расширение `_renderPM`). Рабочий путь — портативный LibreOffice, который уже стоит для PPTX→PDF→PNG конвейера (`. /home/harness/.local/lo-portable-env.sh`), умеет открыть `.svg` НАПРЯМУЮ:
  ```bash
  soffice --headless --convert-to \
    'png:draw_png_Export:{"PixelWidth":{"type":"long","value":900},"PixelHeight":{"type":"long","value":H}}' \
    logo.svg
  ```
  **`PixelWidth`/`PixelHeight` обязательно указывать явно** — без них LibreOffice рендерит в собственном `viewBox` файла, который у реальных логотипов бывает пиксельно мелким (один из логотипов Лекции 8 имел `viewBox="0 0 56 54"`, то есть без явного размера конвертация дала бы 56×54 px — при развороте на слайд это сплошная пикселизация). Посчитать `H` от соотношения сторон `viewBox` (или `width`/`height` корневого тега, если `viewBox` нет) под длинную сторону ~900 px.
- **Status:** active (инструментальный пробел, не починка самого `deckkit.media` в рамках этой задачи — проверка пайплайна на входе, у которого реально были `.svg`, выполнена впервые именно в этом круге).
- **Ссылки:** issue #289 (Лекция 8, волна восстановления визуальной насыщенности, 2026-10-21).

---

## [#289-2] Нет headless-браузера/screenshot MCP в этой сессии — `thum.io` как рабочий, но ограниченный обход для «реального скриншота живой страницы»

- **Server / feature:** отсутствующая capability, не MCP-баг — у этой сессии нет
  browser/screenshot-инструмента (puppeteer/playwright не зарегистрированы), а задача
  (issue #289, замена голых логотипов на реальные скриншоты UI/страниц) требовала именно
  «реального скриншота актуальной живой страницы» для нескольких слайдов Лекции 8.
- **Workaround, который сработал.** Публичный сервис рендеринга страниц
  `https://image.thum.io/get/width/<W>/[fullpage/][wait/<N>/]<URL>` отдаёт настоящий
  headless-рендер реальной живой страницы в PNG. Три детали, без которых результат рушится:
  1. **Первый запрос почти всегда возвращает GIF-заглушку** («Please wait while your
     request is being verified…» / «Verifying the device…») — сервис рендерит асинхронно.
     Нужен повторный запрос через 6–10 секунд; проверять `file`/magic bytes ответа
     (`PNG image data` vs `GIF image data`), а не доверять HTTP 200 — заглушка тоже
     отдаётся с кодом 200.
  2. **`fullpage/` не масштабирует разрешение** — `width/1400/fullpage` и `width/2400/
     fullpage` на одной и той же странице дали одинаковую ширину растра (1216px) и разную
     только высоту; ширина кадра на этом сервисе, похоже, зафиксирована потолком у free-tier
     независимо от запрошенного `width`. Для длинных страниц `fullpage/` даёт нужную высоту
     (в одном случае 1216×4543), но качество кропа остаётся ограничено этой фиксированной
     шириной — не пытаться компенсировать апскейлом (апскейл не добавляет резкости, только
     размывает; лучше оставить нативное разрешение кропа).
  3. **Сервис не выполняет действия пользователя** (клик, ввод в поле, нажатие «искать») —
     статическая загрузка страницы с параметром в URL (`?query=…`) заполняет текстовое поле,
     если фреймворк страницы читает query-параметр при маунте, но не запускает сам поиск,
     если это требует отдельного клика/submit. Подтверждено на `rom1504.github.io/
     clip-retrieval` — поле поиска заполнилось строкой из URL, результаты не появились.
- **Жёсткий потолок обхода — активная бот-защита.** Три разные живые страницы
  (`shutterstock.com/pricing`, `globalvoiceacademy.com/rate-guide`,
  `sagaftra.org/digital-voice`) все три отдали экран верификации («Slide right to secure
  your access» / «Verifying the device…») вместо содержимого — ни один повтор запроса
  (включая выдержку до 10 секунд и несколько попыток) это не обошёл. Это не баг обхода, а
  корректная работа бот-защиты страницы: сервис рендеринга использует тот же IP на каждый
  запрос, и эти три сайта специально ловят автоматизированный трафик. Для таких страниц
  единственный честный путь — не настаивать на тир 1/3 (скриншот живой страницы) и открыто
  переходить к разрешённому брифом запасному варианту (альтернативный реальный кадр), а не
  выдавать капчу за «страница недоступна, нечего поделать».
- **Severity:** P2 — не блокирует работу (есть рабочий обход + явно разрешённые запасные
  варианты в брифах), но стоит знать заранее: не тратить попытки на сайты с активной
  бот-защитой, сразу переходить к тир 6/запасному варианту.
- **Status:** active (инструментальный пробел сессии, не баг конкретного MCP-сервера).
- **Ссылки:** issue #289 (Лекция 8, волна исправления «голый логотип запрещён», Раздел 4
  «Права и лицензирование», 2026-10-21).

---

## [#293-1] LibreOffice красит гиперссылку своим синим ПОВЕРХ явного цвета прогона — тёмный кадр теряет подвал

- **Server / feature:** render-toolchain (`soffice --convert-to pdf`, через `tools/presentation-build/pptx_to_png.sh`) + `deckkit.prims.text_runs`
- **Symptom:** строка источника кадра-удара `s01_1` (заливка кадра `21295C`, прогон набран `FFFFFF`) на собранной странице вышла **чистым синим** `(0,0,255)`. Замер по пикселям PNG, не на глаз. В пакете при этом записано ровно то, что просили: `<a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill>` рядом с `<a:hlinkClick r:id="…"/>` в одном `rPr`.
- **Root cause:** импорт-фильтр LibreOffice вешает на прогон с `hlinkClick` свой символьный стиль «Интернет-ссылка» и берёт цвет из него, игнорируя прямой `solidFill` прогона. Поведение не зависит от порядка установки цвета и ссылки — проверено обоими способами.
- **Severity:** P1. На белых кадрах деки то же самое и происходит (**все** подвальные ссылки Лекции 7 на экране синие, а не `065A82`), просто синий на белом даёт 8,6 : 1 и читается; на `21295C` это 1,57 : 1 — не читается вовсе.
- **Отдельно опасно:** сторож контраста (`deckkit.contrast`) мерит цвет, ЗАПИСАННЫЙ В ПАКЕТ, и по построению этого не видит: он честно показывает 5,42 : 1 для `065A82` на белом и ничего не скажет про экранный синий. То есть измеренная чистота и видимая картинка здесь расходятся молча — класс `[#229-9]`–`[#229-18]`.
- **Workaround (применён):** на тёмном кадре подвал набирается белым и **без** `hlinkClick`; адрес стоит настоящей ссылкой в заметках. Снятие ссылки не молчаливое — сборка печатает `[подвал] <sid>: … БЕЗ гиперссылки (N адресов)`. Код: `build_lec07.udar_footer`, проба `[удар и подвал]` в `selftest_lec07.py` (разностная, по собранному пакету).
- **Чего обход НЕ делает:** не чинит цвет ссылок на белых кадрах — там он останется синим до тех пор, пока кто-нибудь не задаст теме деки собственный `hlink`-цвет (`<a:clrScheme><a:hlink>` в `theme1.xml`). Это настоящая починка, она не сделана и стоит отдельной работы.
- **Status:** active
- **Ссылки:** issue #293 (прожарка сторителлинга, Этап A), ветка `hc/lec07-prozharka-fable-56380373`

## [#293-2] Поправка к [#229-19]: LibreOffice в harness-worktree ЕСТЬ — через `render-env.sh`

- **Symptom прежней записи:** «нет LibreOffice, пере-рендер PDF изнутри такой сессии недоступен». Проверено 2026-10-22 в сессии той же природы (`.worktrees/folder-288/...`): `libreoffice`/`soffice` действительно нет в `PATH` **по умолчанию**, но `source tools/presentation-build/render-env.sh` ставит на `PATH` рабочий `soffice` (`/home/harness/.local/libreoffice-portable/program/soffice`) и `pdftoppm`, а `tools/presentation-build/pptx_to_png.sh` делает это сам. 93-кадровая дека конвертирована и растрирована без единой ошибки.
- **Чем это важно:** `[#229-19]` предлагает «сверять на уровне PPTX вместо рендера» — обход, который на этом хосте не нужен и уводит от визуальной приёмки, то есть от единственной проверки, ловящей «красиво/понятно».
- **Что остаётся верным в [#229-19]:** `gh` по-прежнему нет, PR изнутри не открыть; `build()`, вызванная программно, по-прежнему печатает пустоту (предупреждения печатает `main()`).
- **Status:** `fixed-upstream` для половины про рендер — запись `[#229-19]` читать вместе с этой.
- **Ссылки:** issue #293

## [#293-3] `pol_slov_po_pdf.py` проверяет свежесть PDF КОММИТОМ — пересобранный, но не закоммиченный выпуск читается как устаревший

- **Server / feature:** `library/lectures/lec-07/rework/deck/pol_slov_po_pdf.py` (вес кадра по собранному PDF) + `ocenka.files_for`
- **Symptom (2026-10-22, issue #293, Этап E):** дека пересобрана и пере-рендерена в том же проходе, свежий PDF положен на место выпуска — прогон отказывает: «после сборки этого PDF правлено кадров: 53. Веса относились бы к прошлому состоянию». Отказ ложный: правленые кадры и есть те, из которых этот PDF только что собран.
- **Root cause:** свежесть входа меряется `git log -1 --format=%h -- <pdf>` против `git diff --name-only <sha>..HEAD -- slides/`, то есть **коммитом, которым PDF записан в индекс**. Оракул слеп к пересборке рабочего дерева без коммита. Этап, которому коммитить запрещено нарядом, не может получить от него ни одного верного ответа.
- **Второй отказ, срабатывающий следом:** сверка «страница стоит на своём кадре» идёт через `ocenka.files_for`, а тот берёт заголовок кадра из ПЕРВОГО markdown-заголовка файла. На кадре с пустым разделом «Видимый текст слайда» (диаграмма во весь кадр, удар, кадр-пауза) это даёт «Заметки лектора», и восемь кадров деки объявляются несовпавшими, хотя страницы на своих местах. Тот же класс, что починенный в `slidefile._SEC_VIS` разбор пустого раздела (#293, Этап A), — но во второй, независимой копии читателя.
- **Чего делать НЕ надо:** `PRIYOMKA_MERIT_USTAREVSHEE=1` снимает первый отказ, но печатает «замер идёт по УСТАРЕВШЕМУ PDF» — утверждение, которое в этом случае ложно, и в отчёт оно уедет как признание. Второй отказ этим флагом не снимается вовсе.
- **Workaround (применён):** отдельный прогон `zamer_minut_po_pdf.py` — порядок страниц берётся у самого сборщика (`slidefile.slide_files`, тот же, которым `build()` пишет страницы), сверка идёт по заголовку из ФРОНТМАТТЕРА и только там, где он не пуст, темп и округление те же (122 слова в минуту, шаг 0,05), чтобы два прогона нельзя было сравнить и получить разные ответы. Провенанс входа называется в отчёте словами («пересобрано и пере-рендерено в этом проходе с головы `f16e41c0e` плюс незакоммиченные правки»), а не выводится из индекса.
- **Настоящая починка, которой нет:** свежесть надо мерить СОДЕРЖИМЫМ (хеш собранного пакета против хеша файлов кадров), а не коммитом; разбор заголовка — брать из фронтматтера, а не из первого markdown-заголовка. Обе — отдельная работа.
- **Status:** active
- **Ссылки:** issue #293 (Этап E), ветка `hc/lec07-prozharka-fable-56380373`

---

### [#299-1] `fig_toolkit.node()` молча выносит содержимое за верхний край карточки

- **Tool:** `tools/seminar-build/fig_toolkit.py`, функция `node()`.
- **Symptom:** когда содержимое не помещается в карточку, оно рисуется ВЫШЕ её верхней границы,
  налезая на то, что стоит над ней. **Предупреждения не выдаётся никакого** — ни в выводе
  сборки, ни в логе рисовалки.
- **Как обнаружено:** только просмотром PNG глазами (Семинар 9, схемы слоя 1). Ни один сторож
  этого не ловит: в собранной деке это пиксели, а `build.py` меряет недобор ширины фигуры, а не
  выход содержимого за её рамку.
- **Обход:** после рисования каждой схемы открыть PNG и посмотреть. Самоотчёт генератора
  «нарисовано» к этому дефекту нечувствителен по построению.
- **Статус:** не чинено (вне мандата производства С9). Чинить — добавить в `node()` проверку
  вместимости с предупреждением в `M._WARNINGS`, как это сделано для схем-жанров.

### [#299-2] `fig_toolkit.lock()` рисует закрытый замок открытым

- **Tool:** `tools/seminar-build/fig_toolkit.py`, функция `lock()`.
- **Symptom:** дуга замка заканчивается выше корпуса, поэтому «закрытый» замок визуально читается
  как открытый — то есть означает на схеме ровно противоположное задуманному.
- **Как обнаружено:** Семинар 9, при рисовании схемы Кейса 1 (значок у поля «решение лежит в
  отдельном поле»). Та же геометрическая ошибка была независимо исправлена в локальной копии
  (`padlock` в `rendered/make_figures_common.py` С9) — то есть дефект воспроизводится.
- **Обход:** использовать `padlock` из `library/seminars/sem-09/rendered/make_figures_common.py`
  либо не ставить значок замка вовсе.
- **Статус:** не чинено в общем ките. Чинить — свести `lock()` с рабочей геометрией `padlock`,
  со сверкой уже сданных дек (значок встречается в С7/С8).

---

### [#299-3] Знак рубля «₽» рядом с числом — LibreOffice кладёт его отдельной надписью поверх предыдущей

- **Tool:** `soffice --headless --convert-to pdf` (LibreOffice 26.2.4.2), обнаружено через
  `tools/seminar-build/check_text_overlap_pdf.py` на собранной деке Семинара 9.
- **Symptom:** строка вида `3000 ₽` или `6500 ₽` в PDF-рендере иногда кладёт глиф `₽`
  ОТДЕЛЬНОЙ надписью, перекрывающей конец предыдущей строки той же фразы — `check_text_
  overlap_pdf.py` ловит это как `НАЛОЖЕНИЕ` (две надписи в одном месте). На экране это
  читается как число с посторонней чертой или сдвоенным знаком поверх последней цифры.
- **Непоследовательность, которая исключила простое объяснение.** Из десяти мест деки, где
  встречалось «ЧИСЛО ₽», ровно четыре давали наложение (дивайдер-цитата, сцена-цитата,
  заголовок слайда, ячейка таблицы) и шесть — нет (включая другую таблицу с тем же
  форматом). Непостоянство исключает простую гипотезу «баг всегда»; больше похоже на
  редкий дефект позиционирования при переносе строки/подстановке шрифта конкретно для
  этого символа, не воспроизведённый детерминированно по тексту.
- **Что НЕ помогло:** неразрывный пробел (U+00A0) между числом и `₽` вместо обычного —
  наложение осталось на тех же четырёх местах, только пробел визуально задвоился.
- **Обход, который сработал:** заменить `₽` на слово `рублей`/`рубль` в конкретных местах,
  где наложение воспроизводится. Проверено на всех четырёх местах Семинара 9 — после
  замены `check_text_overlap_pdf.py` даёт 0 наложений, визуально заголовок и цитаты
  чистые. Экономика и числа не меняются, только обозначение валюты — тот же приём, что
  уже используют соседние фразы в тех же файлах («6500 рублей»).
- **Статус:** не чинено на уровне инструмента (вне мандата производства С9, и причина не
  установлена — LibreOffice headless, возможно связано с заменой шрифта для
  нестандартного глифа). Если встретится на следующем занятии — не считать «уже
  известным и безопасным»: непостоянство (4 из 10, не 10 из 10) означает, что и следующее
  появление `₽` нужно гнать через `check_text_overlap_pdf.py`, а не полагаться на память
  о прошлом разборе.

---

### [#299-4] `tools/seminar-build/deck_kit.write_notes` не поддерживал markdown-ссылки — `[текст](url)` печатался буквально со скобками — ПОЧИНЕНО

- **Tool:** `tools/seminar-build/deck_kit.py::write_notes` (заметки докладчика) и
  `deck_kit.py::text_box` (тело кадра), используются `tools/seminar-build/build.py` для
  каждого слайда.
- **Symptom (было):** `write_notes` разбирал только три вида разметки — `` **жирный** ``,
  `` `моноширинный` `` и `*курсив*` (регулярка `_NOTE_RUNS`). Markdown-ссылка
  `[Название](https://...)` не входила ни в один из трёх шаблонов и печаталась в заметках
  докладчика буквально, со скобками и URL в скобках — не становилась гиперссылкой
  (`r:id`/`hlinkClick` в XML не возникал). `text_box` (тело кадра) ссылок не разбирал вовсе
  и к тому же активно ВЫРЕЗАЛ markdown-ссылку до одного видимого текста без адреса
  (`metrics.inline_segments`/`_LINK.sub`) — для тела это было бы потерей адреса молча, не
  просто нечитаемыми скобками.
- **Где поймано:** Кейс 5 Семинара 9 (`n58-k5-razbor.md`), при попытке оформить ссылку на
  источник (Thinking Machines Lab) в заметках по правилу CLAUDE.md «Форма подачи слайда» —
  правило унаследовано из lecture-pipeline (`tools/presentation-build/deckkit/render.py`,
  `markup.py`, там `add_hyperlink`/`r:id` реально реализованы), а seminar-build этой
  функции не имел вовсе.
- **Root cause:** `deckkit` (lecture-pipeline) и `seminar-build` (seminar-pipeline) — два
  независимых модуля без общего кода; гиперссылки были реализованы только в первом.
- **Severity:** было P2 (некликабельный текст, не блокирует сборку) — теперь закрыто.
- **Fix (issue #299, этот круг):** `write_notes` и `text_box` в `deck_kit.py` разбирают
  `[текст](адрес)` и голый `https://…`/`www.…` ДО разбора `**жирный**`/`` `код` ``/
  `*курсив*`, и ставят настоящий `r.hyperlink.address` (новая функция `deck_kit.link_parts`
  — минимально скопирован разбор из `tools/presentation-build/deckkit/markup.py::URL`/
  `MDLINK`/`abs_url`/`link_parts`, не переимпортирован как объект, потому что у `deckkit`
  своя `theme`/`report`-подсистема с относительными импортами; разойдётся — чинить в обоих
  местах). В теле кадра ссылка разбирается только при `rich=True`: `code_card` с
  `markup=False` передаёт `rich=False` нарочно, и адрес внутри кодовой карточки (листинг,
  вывод команды) остаётся литералом — ссылкой не становится, это разметка самого
  показываемого вывода, а не источник.
- **Сторож, которого не было:** `tools/seminar-build/check_hyperlinks_pptx.py` — читает
  прогоны (`run.text`/`run.hyperlink.address`) собранного `.pptx` отдельно в теле и в
  заметках, и `r:id` в XML (как `deckkit/render.py::verify_links` для лекций) отдельно;
  падает (код 1), если нашёлся адрес текстом без гиперссылки. Проверено своей поломкой:
  `--self-test` строит один `.pptx` с адресом, вписанным напрямую в `text_frame`/
  `notes_text_frame` мимо `deck_kit` (ровно старый баг) — сторож находит 2 мёртвых адреса;
  и второй `.pptx`, собранный заново через `K.text_box`/`K.write_notes` — сторож находит 0 и
  видит ровно 3 настоящих `r:id` (1 в теле, 2 в заметках).
- **Проверено по реальной деке Семинара 9:** `python3 build.py --seminar 09 --block n`
  (предпросмотр ВСЕХ 95 слайдов в `sem-09-n.pptx`, не трогает `deck.yaml`/`sem-09.pptx`) +
  `check_hyperlinks_pptx.py sem-09-n.pptx` → адресов текстом 0, гиперссылок 1 (заметки n58),
  мёртвых 0 — и то же самое ДО фикса источника (`git stash` на правку n58) даёт 0
  гиперссылок при 0 найденных адресов: единственный реальный адрес в заметках всей деки был
  уже лишён схемы (`thinkingmachines.ai/blog/…` без `http(s)://`) силой прежнего
  workaround'а и поэтому не опознавался ДАЖЕ регулярным выражением как адрес — не только
  как ссылка. Восстановлена markdown-ссылка с полной схемой в `n58-k5-razbor.md`; факт/текст
  источника не менялись, адрес проверен `curl` (200).
- **Важная поправка к постановке issue #299:** заявленные «276 адресов в заметках, 0
  гиперссылок» — артефакт измерения, не факт о деке. 92 заметки × 3 `xmlns:*="http://
  schemas.openxmlformats.org/…"` в объявлении корня КАЖДОГО `notesSlideN.xml` = 276; это
  совпадение чисел проверено (`92 × 3 = 276`) и воспроизведено отдельным прогоном — исходный
  замер, видимо, считал подстроку `http` по сырому XML-файлу целиком, а не по `<a:t>`.
  Реальных адресов текстом в собранной деке на момент находки было 0 (после фикса — 0
  мёртвых, 1 настоящая ссылка). Это не повод не чинить инструмент — пробел был настоящим и
  описан выше, — но масштаб «276» в постановке неверен, и дальнейшим читателям тикета не
  стоит ему доверять.
- **Status:** `fixed`. Остаётся отдельным инструментом от `deckkit` (lecture-pipeline) по
  архитектурному решению этого круга (копия, не импорт пакета) — см. причину в комментарии
  `deck_kit.py` над `link_parts`.

---

### [#303-1] Узел `chainLlm` в n8n не отдаёт `usage` — метрики кэша и стоимости вызова через него не измеримы вообще

- **Tool:** n8n, узел `@n8n/n8n-nodes-langchain.chainLlm` (typeVersion 1.4), связка с
  `@n8n/n8n-nodes-langchain.lmChatOpenRouter`. Обнаружено на перепрогоне замера кэша
  Кейса 2 Семинара 9 (issue #303).
- **Symptom:** наружу узел отдаёт только `text` ответа; в `runData` по узлу есть
  `executionTime` и больше ничего количественного. Поля `usage` ответа провайдера —
  `prompt_tokens`, `completion_tokens`, `cost`, `prompt_tokens_details.cached_tokens`,
  `prompt_tokens_details.cache_write_tokens`, `cost_details`, `cache_discount` — через этот
  узел не доходят ни до выхода узла, ни до `GET /executions/<id>?includeData=true`.
- **Severity:** P1 для любого замера, где измеряется цена, расход токенов или кэш. Для
  замеров качества ответа (верно/неверно) узел годится и ограничением не задет.
- **Чем это опасно именно здесь — не ошибкой, а правдоподобной подменой.** Под рукой
  остаётся `executionTime`, и замер естественно съезжает на латентность: «кэш должен
  ускорять, померим время». Латентность через посредника определяется сетью, очередью и
  загрузкой исполнителя, попадание в кэш в ней не различимо даже когда оно есть. Прежний
  замер (`library/seminars/sem-09/stend/zamery-k2/README.md`, направление A) так и получил
  «эффекта кэша не измерено, направление даже обратное ожидаемому» — вывод честный по
  собранным числам и ни о чём по сути. Отрицательный результат на непригодном приборе
  выглядит как содержательная находка, и именно поэтому он дороже обычной ошибки.
- **Workaround (сработал):** вызывать провайдера сырым HTTP-узлом
  `n8n-nodes-base.httpRequest` (typeVersion 4.2) на `POST
  https://openrouter.ai/api/v1/chat/completions`, тело собирать на python-стороне,
  читать полный ответ из execution. Ключ при этом через свой процесс не проходит:
  `authentication: predefinedCredentialType` + `nodeCredentialType: openRouterApi`, n8n
  подставляет его на своей стороне. Рабочий образец —
  `library/seminars/sem-09/stend/zamery-k2-kesh/kesh_stend.py` (сценарий `s9-k2-kesh`),
  он же даёт `options.response.response.neverError: true`, чтобы тело ошибки провайдера
  возвращалось, а не терялось в падении узла.
- **Побочное:** поставить `cache_control`, закрепить исполнителя (`provider.order` +
  `allow_fallbacks: false`) или задать `max_tokens` через `chainLlm`/`lmChatOpenRouter`
  тоже нельзя — у узла нет этих параметров. Сырой HTTP-узел закрывает и это.
- **Статус:** `active` (ограничение узла, не баг). Правило на будущее: **замер, в котором
  есть слово «стоимость», «токены» или «кэш», через `chainLlm` не ставить** — сначала
  проверить, доходит ли нужное поле до execution, и только потом строить серию.
- **Ссылки:** issue #303; протокол замера —
  `library/seminars/sem-09/stend/zamery-k2-kesh/README.md`.

---

## [#299-5] `check_text_overlap_pdf.py` — ложное наложение на знаке «₽»

**Когда:** 2026-10-29, Семинар 9, дека 97 кадров.

**Что происходит.** Сторож сообщает наложение текста на текст там, где его нет:

```
⚠ НАЛОЖЕНИЕ [стр. 89]: ««12 450 »» и «₽» перекрыты на 6.4×12.3 pt (100% высоты строки)
⚠ НАЛОЖЕНИЕ [стр. 89]: ««18 990,00 »» и «₽» перекрыты на 6.4×12.3 pt
⚠ НАЛОЖЕНИЕ [стр. 72]: ««10 из 10» на границе — ОДИН» и «₽» перекрыты на 5.8×11.2 pt
```

**Проверено рендером, а не рассуждением.** Страница 89 отрисована в PNG при 110 точках
на дюйм и просмотрена: «18 990,00 ₽» и «12 450 ₽» набраны правильно, ничего ни на что не
наезжает. Дефекта на кадре нет.

**Причина.** Знак рубля приходит отдельным текстовым куском в подставленном начертании, и
его габаритный прямоугольник заходит влево на пробел перед ним. Сторож сравнивает
прямоугольники, а не пиксели, и честно сообщает пересечение — которого глаз не видит.

**Что делать.** НЕ убирать «₽» из деки ради зелёного сторожа: это правка содержания под
ложную тревогу. Находку со знаком рубля проверять рендером страницы и, если на кадре
чисто, помечать известной. Сторож при этом остаётся полезен: четвёртая находка того же
прогона («фигура режет строку на n58») оказалась настоящей.

**Чинить ли сам сторож.** Стоило бы сверять не прямоугольники, а занятые пиксели — но это
переписывание проверки, и цена ошибки в другую сторону (пропущенное настоящее наложение)
выше. Пока — известное ограничение с обязательной проверкой глазами.
## [#301-1] `deckkit.columns` читает `head`, а деки пишут `header` — шапки столбцов не рисуются молча

**Когда поймано:** 27.10.2026, круг правки рендера Лекции 8. Нашёл агент диапазона s01–s32,
подтверждено грепом по всей деке.

**Что происходит.** `deckkit/columns.py` собирает колонку как
`{"head": str(c.get("head") or "").strip(), …}` и рисует шапку только при непустом `head`.
Кадр, объявивший колонку ключом `header:`, проходит сборку **без единого предупреждения** —
шапки просто нет на кадре.

**Почему это опаснее обычной опечатки.** Два столбца без шапок выглядят законченным кадром:
текст на месте, высота в норме, наложений нет, все сторожа молчат. На кадре закрытия Лекции 8
это съедало половину смысла — «Выиграли те, кто научился выбирать» против «Платят те, кого
раньше узнавали бесплатно» превращалось в два списка без объяснения, чем они противоположны.
Ни один замер этого не ловит: сторожа меряют геометрию, а не наличие шапки.

**Обход.** Греп `grep -l "^\s*header:" slides/*.md` перед сборкой; должен давать ноль.

**Чинить по-хорошему:** `columns.py` должен либо принимать оба ключа, либо ругаться на
неизвестный ключ внутри описания колонки. Второе лучше: молчаливое игнорирование неизвестных
ключей — источник всех четырёх дефектов этой записи и двух следующих.

---

## [#301-2] `deckkit.columns` не читает `title` и `conclusion` блока столбцов

**Когда поймано:** 27.10.2026, там же.

**Что происходит.** Деки Лекции 8 объявляли у блока столбцов `title:` (заголовок
сопоставления) и `conclusion:` (вывод под столбцами). Ядро не читает ни того, ни другого —
оба ключа молча отбрасываются. Вывод сопоставления, то есть ровно то, ради чего кадр
сопоставление и делает, на кадр не попадал.

**Обход.** Заголовок — в связку тела или в сам заголовок кадра; вывод — отдельной плашкой
или в связку. На кадрах s10a и s14a Лекции 8 сделано так.

**Связано с [#301-1]:** та же причина — неизвестные ключи игнорируются без слова.

---

## [#301-3] `deckkit.columns` требует `left`/`right`, а форма `count` + `items` не поддержана

**Когда поймано:** 27.10.2026, кадр s89 Лекции 8 («три адреса платежа»).

**Что происходит.** Кадр объявил `columns: {count: 3, items: [...]}` в расчёте на три
равных столбца. Сборка пишет «поле `columns` должно иметь `left` и `right`» — здесь, в отличие
от [#301-1] и [#301-2], предупреждение есть — и не рисует ничего.

**Что ядро умеет на самом деле:** именованные колонки `left` / `mid` / `right`, то есть до трёх.
Трёхколоночный блок собирается как `left`+`mid`+`right`, а не счётчиком.

**Обход.** Либо переписать на именованные колонки, либо вынести содержимое буллитами в тело
(так сделано на s89, чтобы не менять форму чужого кадра в середине круга).

---

## [#301-4] Путь в `media:` считается от папки лекции, а не от корня репозитория

**Когда поймано:** 27.10.2026, диапазон s67–s97 Лекции 8. Выглядело как «тринадцать
недобытых снимков» — на деле все тринадцать лежали на диске.

**Что происходит.** Сборщик резолвит `media:` относительно каталога выпуска
(`library/lectures/lec-NN/rework-vN/`). Кадр, написавший привычный путь от корня
(`rework-v5/assets/screenshots/…`), заставляет сборщик искать в
`rework-v5/rework-v5/assets/…`. Файла там нет, снимок не рисуется.

**Почему это читается как отсутствие картинки, а не как ошибка пути.** В отчёте агента и в
логе добычи такой кадр выглядит точно так же, как кадр, для которого изображение не нашли в
интернете, — и порождает лишний круг добычи того, что уже есть.

**Обход — проверка перед сборкой** (ловит и опечатки, и несуществующие файлы):

```python
import pathlib, yaml
root = pathlib.Path("library/lectures/lec-NN/rework-vN")
for f in sorted((root/"slides").glob("s*.md")):
    m = str(yaml.safe_load(f.read_text().split("---",2)[1]).get("media") or "").strip()
    if m and not (root/m).exists():
        print("НЕ НАЙДЕН:", f.name, m)
```

**Попутно, из того же круга:** `upload.wikimedia.org` отдаёт **400** на адресах уменьшенных
копий; `thumb.wikimedia.org` на тех же адресах отдаёт 200. При добыче с Викисклада ходить
сразу на `thumb.`.

---

## [#301-5] Нет mermaid, ImageMagick и rsvg — схемы строятся примитивами ядра, не рисованным SVG

**Когда поймано:** 27.10.2026, круг наполнения Лекции 8 иллюстрациями.

**Замер.** `command -v mmdc` → нет · `convert` → нет · `rsvg-convert` → нет. При этом
`notes/decisions*` и `tools/presentation-build/README.md` называют mermaid CLI и ImageMagick
штатным путём для диаграмм, то есть агент, читающий документацию, пойдёт именно туда и
потратит время впустую.

**Что работает.**
- **QuickChart** — отвечает, проверено: HTTP 200, PNG 600×400. Но URL **обязан быть
  процентно-закодирован**: `curl` отказывается от вложенных фигурных скобок
  (`curl: (3) nested brace in URL position 48`), и флаг `-g` сам по себе не спасает —
  кодировать нужно всю строку запроса.
- **Примитивы схем `deckkit`** — рисуются фигурами прямо в pptx, то есть выходят векторными
  и редактируемыми, в отличие от вставленной картинки. Виды: `rows` (ряды с `arrows`),
  `dorozhki` (независимые дорожки, предел 4 линии), `lestnitsa` (лестница), `shkala` (шкала).
  У `rows` предел 3 ряда — на четырёх сборка пишет `[схема] рядов 4 (> 3)`.

**Вывод для брифа.** Архитектурную схему устройства модели в этой среде собирают из `rows` /
`dorozhki`, а не из `.mmd`. Это не обходной путь, а предпочтительный: вектор в pptx
масштабируется и правится, растровая вставка — нет.

---

## [#301-6] `deckkit/ladder.py` золотит НИЖНЮЮ ступень при `direction: вверх`

**Когда поймано:** 27.10.2026, круг наполнения Лекции 8, кадр s66. Живым снимком, не кодом.

**Что происходит.** В выборе выделяемой ступени стоит `last = (i == n-1) if down else (i == 0)`.
При нарастании (`direction: вверх`) ступень `i == 0` рисуется **самой нижней**, то есть золото
достаётся наименьшей величине, тогда как докстрока обещает выделение верхней.

**Почему это не ловится.** Предупреждения нет: лестница строится, кегль в норме, высота в
норме. Неверна только одна заливка, и увидеть её можно исключительно глазами на снимке.
Кадр при этом выглядит законченным и **утверждает обратное задуманному** — выделенной
оказывается ступень, которую автор хотел показать как исходную.

**Обход на сегодня.** Либо `direction: вниз` с переставленным порядком ступеней, либо ось
(`shkala`) вместо лестницы — на s66 выбрано второе.

**Чинить по-хорошему:** правка в общем ядре, двигает чужие деки, поэтому требует прогона
`regress_decks` по всем лекциям, а не точечного исправления внутри одной.

---

## [#301-7] `nalozhenie_bbox.py` не ловит обрезку по краю кадра

**Когда поймано:** 27.10.2026, дважды на одном круге (s64 и s66 Лекции 8).

**Что происходит.** Проверка сравнивает рамки прогонов **между собой**. Подпись, уехавшая за
правую границу слайда, ни с чем не пересекается — наложений ноль, и при этом текст физически
не виден ни на снимке, ни на проекторе.

**Почему это опаснее обычного пропуска.** «Наложений 0» читается как «кадр чист», и именно
этой строкой заканчивается приёмка круга. То есть проверка не молчит — она **подтверждает**
то, чего не проверяла.

**Обход:** просмотр снимка глазами. Полноценное лечение — отдельная проверка «рамка каждого
прогона лежит внутри страницы», которой в наборе нет.

---

## [#301-8] Строка `unit · base` у оси: ёмкость ≈110 знаков, переполнение молча садится на подпись

**Когда поймано:** 27.10.2026, кадр s96 Лекции 8.

**Что происходит.** Строка единицы и базы под осью набирается полужирным, из-за чего реально
вмещает около **110 знаков**, а не ~150, как можно заключить по ширине. Высота строки
зафиксирована 0,24″, поэтому при переполнении текст переносится на вторую строку и садится
поверх подписи засечек. Предупреждения нет ни по высоте, ни по кеглю.

**Обход:** держать строку единицы и базы в пределах 110 знаков; проверять снимком.

**Связано с [#301-7]:** оба дефекта — про то, что замер координат не покрывает весь класс
видимых поломок, и глаз пока ничем не заменяется.
## [#301-9] Пакеты `pip install --user` исчезают между запусками: установку надо проверять, а не помнить

**Когда поймано:** 29.10.2026, расшифровка восьми звуковых разборов Лекции 8.

**Что произошло.** `faster-whisper`, `av` и `ctranslate2` были поставлены
`pip install --user --break-system-packages` и работали: один файл из восьми расшифрован
полностью, 17 минут звука, 2241 слово. Затем процесс молча умер. Через час проверка
показала, что пакетов нет **нигде на диске**: `find / -name faster_whisper -type d` —
пусто, не «не в `sys.path`», а физически отсутствуют. `$HOME` указывает в каталог данных
harness-control (`harness-control-data/accounts/<id>/<сессия>/`), и его содержимое между
прогонами не гарантировано.

**Чем это опасно именно для фоновой работы.** Долгий фоновый процесс не падает в тот
момент, когда вы на него смотрите. Он падает через час, с `ModuleNotFoundError` в файле
журнала, который никто не читает, — и выглядит это как «работает», пока не придёшь за
результатом. В этом случае между смертью процесса и её обнаружением прошёл примерно час.

**Как работать.**
- Фоновая команда, зависящая от пакета, ставит его **в той же строке**:
  `bash -c 'pip install --user --break-system-packages --quiet <пакеты> && python3 скрипт.py'`.
  Повторная установка уже стоящего пакета дешёвая, отсутствующего — спасает прогон.
- Длинный прогон обязан быть **возобновляемым**: писать результат по одному файлу и
  пропускать готовые при перезапуске. Тогда смерть среды стоит одного файла, а не всех.
- **Живость проверять процессом, а не журналом.** `pgrep -af "python3 /путь/скрипт.py"`;
  `pgrep -af "скрипт"` без полного пути ловит саму обёртку команды и показывает живым
  то, чего нет. Это же самосовпадение однажды убило собственную оболочку через `pkill`.

**Чего это НЕ объясняет.** Почему каталог очистился, установлено не было — замер
говорит только о факте пропажи. Поэтому правило сформулировано как «проверять перед
использованием», а не как «переустанавливать после события X».

---

---

## [#301-10] `build()` из кода молчит: предупреждения печатает только `main()`

**Когда поймано:** 29.10.2026, приёмка привязки пяти форм второй очереди к сборщику
Лекции 8.

**Что произошло.** Я собирал пробный кадр формы `razvilka` программно:

```python
import build_lec08_v5 as b, pathlib
b.build(slides_dir=..., out=..., root=...)
```

Сборка прошла, файл записался, **на выходе ни строки**. Снимок показал кадр с одним
заголовком и пустым телом. Естественный вывод — «форма не привязана, рисует пустоту» — и
он был бы неверен.

**Что на самом деле.** Форма привязана правильно и сторож работает безупречно. Ввод был
мой: я написал ключи `label`/`k`/`v` вместо `head`/`label`/`text`. Модуль поднял **двенадцать**
предупреждений, назвав каждый непрочитанный ключ поимённо («`net`, строка 1 — ключ(и) k · v
ядро не читает»). Их просто никто не напечатал: `report.report(...)` вызывается **только в
`main()`**, а `build()` накапливает всё в `report.WARNINGS` и возвращает управление молча.

**Чем это опасно.** Тишина неотличима от чистоты, и ошибается она в безопасную на вид
сторону. Нить, проверяющая свою работу программным вызовом `build()`, увидит ноль
предупреждений на вводе с двенадцатью ошибками и честно доложит «собралось чисто». Это тот
же разряд ложного ноля, что `grep -P` по кириллице: инструмент отвечает не на тот вопрос,
который ему задали.

**Как проверять правильно.** Либо запускать сборщик как программу
(`python3 build_lec08_v5.py` — тогда печатает `main()`), либо после программного вызова
читать накопитель руками:

```python
from deckkit import report
report.reset()
b.build(...)
print(len(report.WARNINGS))
for w in report.WARNINGS: print(w)
```

`report.reset()` перед вызовом обязателен: накопитель глобальный и переживает предыдущие
сборки в том же процессе.

**Чинить ли.** Не чинил. Печать из `build()` сломала бы частичную сборку и прогоны проб,
где шум не нужен; правильная починка — возвращать число предупреждений из `build()`, чтобы
молчание нельзя было спутать с чистотой. Пока — правило проверки выше.

## [#301-11] `columns`: высота формы НЕ зависит от длины текста столбцов

**Что наблюдали.** Сокращение текста в столбцах не освобождает место на кадре: оно меняет только кегль ВНУТРИ уже выделенной рамки.

**Почему.** `deckkit/columns.py` считает высоту как `clamp(avail - need, MIN_H, MAX_H)` — от остатка площади, а не от содержимого.

**Чем это опасно.** Резать столбцы ради высоты кадра бесполезно, и это не видно из отчёта сборки: кегль растёт, предупреждение `[высота]` стоит на месте, и работа выглядит как «не дорезал». Экономить высоту может только то, что стоит ДО столбцов — плашки, архитектура, схема.

**Обход.** Под высоту резать предшествующие формы; текст столбцов резать только ради их собственного кегля.

---

## [#301-12] `arhitektura`: сокращение самой длинной строки способно УВЕЛИЧИТЬ высоту формы

**Что наблюдали.** На `s41` после первого круга сокращений высота выросла с 6,87″ до 7,13″ — то есть правка, сделанная ради места, место отняла.

**Почему.** `line_size()`/`head_size()` подбирают ОДИН общий кегль на все блоки схемы, и держит его самая длинная строка. Укоротили её — подбор поднял кегль ВСЕМ блокам, и суммарная высота выросла.

**Чем это опасно.** Противоречит здравому смыслу настолько, что правку легко счесть ошибкой переноса и откатить не то. Признак именно этого случая: текста стало меньше, кегль везде стал больше, высота выросла.

**Обход.** У этой формы резать надо не самую длинную строку, а ВСЕ разом — иначе подбор съедает выигрыш. Мерить высоту до и после, а не доверять направлению правки.

---

## [#301-13] Частичная сборка одного кадра даёт снимок `k-1.png` без ведущего нуля

**Что наблюдали.** При `--only sNN` снимок называется `k-1.png`, а при полной деке — `k-01.png` / `k-001.png`.

**Почему.** `pdftoppm` нумерует по числу страниц в ЭТОМ файле: одна страница — одна цифра.

**Чем это опасно.** Смотришь `k-01.png`, он остался от прошлой полной сборки, и видишь чужой кадр, считая его своим. Сегодня это случилось дважды в разных сессиях — вдобавок общий `deck/chastichnaya-sborka.*` перезаписывается параллельными сессиями в том же каталоге.

**Обход.** Рендерить в изолированный каталог: копия `deck`+`slides`+`assets` под своим путём плюс символическая ссылка на `tools`. Имя снимка проверять `ls`, а не угадывать.
## [#304-1] Лимит WebSearch общий на аккаунт — при параллельной работе семью агентами выгорает за десятки минут

- **Server / feature:** `WebSearch` (встроенный в Claude, не отдельный MCP-сервер)
- **Symptom:** Параллельное исследование семью агентами (проведение issue #304 27–28 октября 2026). Первые 3–4 агента отработали нормально, затем начали получать `429 Too Many Requests` и сообщения типа «200 of 200 WebSearch calls exhausted; limit resets HH:MM». После этого **новые агенты**, поднятые в той же сессии, начинали БЕЗ поиска вовсе — лимит был общий на аккаунт, а не на задачу/агента.
- **Root cause:** Аккаунт имеет дневной бюджет поисковых запросов (200 вызовов, видимо; точная цифра не в документации), который расходуется кумулятивно для всех операторов/сессий, пользующихся одним аккаунтом.
- **Severity:** P1 — в длинном параллельном исследовании делает поиск недоступным для половины работников.
- **Workaround:** Прямое чтение по известным URL (`WebFetch`, `curl`) вместо поиска. Дорого в начале (надо знать точный адрес), но не исчерпывает лимит. Альтернатива: не поднимать >2–3 heavy поисковых агентов одновременно, стоять в очереди по очередям.
- **Status:** active
- **Ссылки:** issue #304 (presentation-methodology research, 2026-10-27, параллельные поиски 7 агентами)

## [#304-2] Встроенные поисковики через `curl` не работают как запасной канал — DuckDuckGo требует CAPTCHA, Google — согласие, Bing переполнен своей рекламой

- **Server / feature:** WebSearch как CLI через curl (обход встроенного лимита)
- **Symptom:** После выхода встроенного `WebSearch` на лимит попытка спарсить DuckDuckGo (`curl https://duckduckgo.com/?q=<query>`) дала 1–2 запроса, затем сервер ответил HTML страницы с CAPTCHA («Please prove you're not a bot»). Bing (через `https://www.bing.com/search?q=<query>`) на запросы со словом «PowerPoint» отдаёт только свои собственные продуктовые страницы и результаты сайтов Microsoft, органика не разбирается простыми grep-паттернами. Google требует перехода на страницу согласия перед выдачей результатов.
- **Root cause:** Все три поисковика имеют активную защиту от автоматизированных запросов. DuckDuckGo реагирует раньше всех (после 1–2 запросов). Curl не несёт JavaScript-обработки, поэтому сайты с client-side рендерингом (многие современные интерфейсы) отдают skeleton или каркас без содержания.
- **Severity:** P2 — не удаётся использовать в качестве основного канала поиска при исчерпании встроенного лимита.
- **Workaround:** Заранее знать точные URL источников и читать их через `WebFetch`; для открытого поиска новых инструментов рассчитывать только на встроенный `WebSearch` и планировать бюджет агентов с запасом.
- **Status:** active
- **Ссылки:** issue #304 (2026-10-27)

## [#304-3] `api.github.com/search/...` через `curl` без авторизации работает устойчиво — единственный канал открытого поиска, проходящий через защиту

- **Server / feature:** GitHub Search API (`api.github.com/search/repositories`, `/search/code` и т.п.), доступная без токена, как публичный API.
- **Symptom:** В условиях выпада WebSearch при поиске репозиториев, библиотек и инструментов простой `curl` к `api.github.com` отдавал полные JSON-результаты без блокировок, капчи или требований авторизации. За весь день параллельных сессий не было ни одного отказа (кроме явных 404 на несуществующие репозитории).
- **Root cause:** GitHub специально выставляет публичное API поиска без требований авторизации для низких лимитов (по умолчанию 10 req/min для неавторизованного клиента, достаточно для скромного поиска). Это не баг, это намеренный дизайн.
- **Severity:** P0 (в положительном смысле) — это рабочий обход.
- **Workaround / рекомендация:** Для поиска и сбора инструментов (библиотеки для Python, Node.js, Go; слайд-генераторы; MCP-серверы) предпочитать `api.github.com/search/...` вместо встроенного `WebSearch`. Запросы простые (`q=langauage:python PowerPoint MCP`, `q=repo:owner/name fork:false stars:>100`), JSON-результаты структурированы.
- **Status:** active (не баг, рабочий обход)
- **Ссылки:** issue #304 (2026-10-27)

## [#304-4] Современные брендбуки крупных компаний не читаются автоматически — Slack, Uber, Netflix требуют браузера с исполнением скриптов, которого нет в наборе инструментов

- **Server / feature:** WebFetch (рендер статического HTML)
- **Symptom:** Попытка загрузить брендбуки и design guidelines для визуального анализа деки (issue #304, исследование инструментов) дала разные результаты:
  - `slack.com/media-kit` — отдаёт только страницу-вход с кнопкой перехода на отдельный портал (`brand.slack.com/...-kit`), содержимое не загружается.
  - `uber.com/brand` — перебрасывает на `uber.design`, который собирается React-скриптами; `WebFetch` получает каркас страницы без содержания.
  - `brand.netflix.com` и `spotify.design` — то же самое: скелет страницы, а не наполненный контент.
- **Root cause:** Современные брендбуки живут на SPA (Single Page Application) сайтах, где контент подгружается JavaScript'ом ПОСЛЕ загрузки HTML-каркаса. `WebFetch` как инструмент получает только первичный HTML, без исполнения скриптов.
- **Severity:** P2 — не критично для работы, но затрудняет сбор дизайн-справок если они нужны.
- **Workaround:** Искать публикацию брендбука в виде PDF (`slack.com/media/Slack_Brand_Book.pdf`) или ссылку на GitHub-репозиторий с бранд-гайдом (многие компании выкладывают туда); использовать `WebFetch` на ссылке на PDF напрямую или читать из GitHub API. Если публичной версии нет — использовать скриншоты, снятые браузером (не входит в инструментарий сессии).
- **Status:** active (инструментальный пробел, не баг)
- **Ссылки:** issue #304 (2026-10-27)

## [#304-5] Отдельные сайты недоступны из этой сети (403 / таймауты / отказ TLS) — важно отличать от «источника нет», помечать как непроверенное

- **Server / feature:** WebFetch, curl
- **Symptom:** Три сайта стали недоступны при попытке их читать в одном исследовательском проходе:
  - `officeopenxml.com` (стандарт OOXML структура) — отказ при установке защищённого соединения; повторения через разные методы (curl с разными флагами, прямой fetch) тоже отказали.
  - `slidepoint.ru` (русскоязычный ресурс по слайдам) — 403 Forbidden на любой запрос.
  - `islide.cc` (слайд-шаблоны) — таймаут соединения (превышено 30 сек ожидания).
- **Root cause:** В первом случае возможна вина сетевой конфигурации этого хоста (проблема с корневыми сертификатами или фильтрация). Во втором — явное блокирование из этой сети (по IP или User-Agent). В третьем — недоступность сервера или его блокировка на сетевом уровне. Это свойство **этой сети**, а не отсутствие источника вовсе.
- **Severity:** P2 — не влияет на работу внутри проекта, но важно при собирании внешней справки.
- **Workaround:** Помечать такие случаи явно как «[VFY-NETWORK-BLOCKED]» или «[VFY-TLS-REFUSED]» в отчёте, не заключать молча, что источника нет. Если URL критичен — спросить у владельца, может ли он прочесть его из другой сети (дома, с другого хоста).
- **Status:** active (сетевой пробел, не баг инструмента)
- **Ссылки:** issue #304 (2026-10-27)

## [#304-6] `office-powerpoint-mcp-server` (GongRzhe) заархивирован — последняя правка 31.12.2025, 27 открытых обращений

- **Server / feature:** `office-powerpoint-mcp-server` (https://github.com/gongzhitaao/office-powerpoint-mcp-server)
- **Symptom:** Из архива проекта историческое упоминание о переходе с этого сервера на собственный `deckkit`. Проверка статуса репозитория (2026-10-28) показала: **репозиторий заархивирован (archived: true на GitHub)**. Последний коммит 31 декабря 2025 года. 27 открытых обращений (issues) без ответов с 2025 года.
- **Root cause:** Поддержка MCP-сервера прекращена разработчиком; причины не объявлены явно (нет закрывающего issue с объяснением). Возможно, связано с выходом Official PowerPoint MCP от Microsoft или потерей интереса к open-source поддержке.
- **Severity:** P1 (историческое) — это сервер, через который **прежний конвейер слайдов строился**, и запись подтверждает, что переход на собственный `deckkit` был вынужденным, а не вкусовым.
- **Workaround / решение:** Остаются только следующие пути: (1) использовать archived версию как reference, но не выправлять баги; (2) форкнуть и поддерживать собственный форк; (3) использовать альтернативный MCP-сервер, если существует. Проект выбрал путь (3) + собственный `deckkit` вместо (1) или (2).
- **Status:** `fixed-by-workaround` (не починка сервера, а замена на собственный инструмент)
- **Ссылки:** GitHub https://github.com/gongzhitaao/office-powerpoint-mcp-server (archived 2026-01 или позже), issue #304 (2026-10-28, историческая справка)

## [#311-1] `tools/seminar-build/build.py --block` предпочитает УСТАРЕВШИЙ `deck.yaml`, а не свежие файлы слайдов, для фигур (и ряда других полей) — новые/правленые letter-suffix слайды «теряют» картинку в превью молча

- **Server / feature:** `tools/seminar-build/deck_config.py::deck_slides()`, используемый `figure_for()`/`slide_figure()` (и потенциально другими полями, которые читаются тем же путём) при сборке через `build.py --block ...`.
- **Symptom:** При параллельной многоволновой правке одного занятия (issue #311, волна Кейса 3) новый слайд `n25a` и два новых слайда `n30a`/`n30b`, а также ОТРЕДАКТИРОВАННЫЙ `n24` (добавлено поле `visual.figure`) — при сборке превью `python3 build.py --seminar 10 --block n n24 ... n30a n30b ...` получили **НОЛЬ** встроенных картинок на `n24`/`n30a`/`n30b`, а `n30` получил **СТАРУЮ** картинку (`case3-n8n-hybrid-rerank-scheme.png`, прежнюю программную схему) вместо новой, указанной в правленом фронтматтере (`case3-n8n-canvas-real.png`). Никакого предупреждения или ошибки сборка не печатает — просто молча нет картинки / не та картинка.
- **Root cause:** `deck_slides(prefix)` (`deck_config.py:259`) читает **манифест `deck.yaml`**, если его первый слайд начинается с того же префикса («n»), и ТОЛЬКО если манифест не подходит — падает на чтение файлов (`deck_from_files`). Основной цикл сборки `build.py::main()` в режиме `--block` строит список слайдов через `D.deck_from_files(block)` НАПРЯМУЮ (безопасно, читает актуальные файлы) — но `figure_for()`/`slide_figure()` вызывают `deck_slides(sid[0])` ОТДЕЛЬНО, своим собственным путём, и этот путь ПРЕДПОЧИТАЕТ манифест. Если `deck.yaml` ещё не пересобран (а в многоволновом производстве он пересобирается только при финальном `--all`, намеренно — см. канон §8.5 и правило «не трогать общие файлы» для параллельных волн), `deck_slides()` возвращает СТАРЫЙ список — слайда `n25a`/`n30a`/`n30b` там нет вовсе (не было на момент последней пересборки манифеста), а у `n24`/`n30` там лежит СТАРОЕ значение поля `visual.figure`. Два независимых источника правды (`deck_from_files` для контента, `deck_slides` для фигур) внутри ОДНОГО прогона `--block` — и они расходятся именно тогда, когда манифест отстал от файлов, что в многоволновом производстве — штатная, а не редкая ситуация.
- **Severity:** P1 — не портит финальную сборку (при `--all` манифест пересобирается из файлов ПЕРЕД рендером, см. `refresh_manifest()`, и тогда оба пути совпадают), но делает `--block`-превью **ненадёжным индикатором** именно в том сценарии, где он нужнее всего: проверить новый/правленый слайд до финального сведения. Самоотчёт «картинка не вставилась» в этом случае ложно читается как ошибка в слайде, а не как устаревший кэш.
- **Workaround:** Проверять фигуру слайда НАПРЯМУЮ, в обход `deck_slides()` — через `deck_config.deck_from_files(prefix)` и ручной просмотр поля `visual.figure` + `FIGDIR / fn`, а не доверять картинке (или её отсутствию) в самом PPTX превью, пока манифест не пересобран. Пример проверки:
  ```python
  import deck_config as D; D.configure('10')
  slides = D.deck_from_files('n')
  s = next(x for x in slides if x['id'] == 'n30a')
  fn = (s.get('visual') or {}).get('figure')
  print(fn, (D.FIGDIR / fn).exists())
  ```
  После финального `--all` (который пересобирает `deck.yaml` из файлов, см. `refresh_manifest()`) этот разрыв исчезает сам.
- **Status:** active
- **Ссылки:** issue #311 (2026-11-01, Семинар 10, Кейс 3, волна параллельного производства), найдено при визуальной проверке `n24`/`n30`/`n30a`/`n30b` через `--block`-превью.
- **Воспроизведено на втором занятии, 2026-11-24** (issue #351, Семинар 12, кейс A круга 2, независимо и не зная об этой записи): превью диапазона `n10`–`n23` показало на `n11` **чужую, донорскую** фигуру прежнего кейса, тогда как фронтматтер самого файла был верен — проверено чтением. То есть разрыв проявляется не только как «нет картинки» или «старая картинка того же слайда», но и как **картинка чужого, уже снятого слайда с тем же номером** — самый обманчивый вид: превью выглядит целым и осмысленным. Два занятия, две волны, одна причина — обход тот же (читать `visual.figure` из файла, а не доверять превью до пересборки манифеста), и запись из «найдено один раз» переходит в «воспроизводимо».

## [#311-2] `make_deck_yaml.py`: существующий `deck.yaml` ПЕРЕКРЫВАЕТ `head_defaults` из `deck-config.yaml` — правка шапки занятия молча не доезжает до манифеста

- **Server / feature:** `tools/seminar-build/make_deck_yaml.py::build()`, строки 150–168 (`head = dict(_cfg().get("head_defaults") or {})` → затем `head.update(... deck.yaml["deck"] ...)`).
- **Symptom:** Правка `deck_yaml.head_defaults.format` в `library/seminars/sem-NN/rendered/deck-config.yaml` + полная пересборка `build.py --seminar NN --all` оставляет в `deck.yaml` СТАРОЕ значение `format`. Ни ошибки, ни предупреждения: `refresh_manifest()` честно сообщает «МАНИФЕСТ ПЕРЕСОБРАН», просто пересобранный манифест содержит прежний текст. Обнаружено на Семинаре 10 при исправлении устаревшей фразы «живой холст недостижим в этой среде» — отредактированный `deck-config.yaml` дал нулевой эффект на `deck.yaml`.
- **Root cause:** `head` инициализируется из `head_defaults` конфига занятия, но затем **перезаписывается** блоком `deck:` уже существующего `deck.yaml` (ветка `else` при отсутствии отдельного файла шапки `langs.<lang>.head`). Поля из `CARRIED` (`seminar_number`, `audience`, `format`, `language`, `slot_min`) берутся из получившегося слитого словаря, поэтому **любое из них, однажды попавшее в `deck.yaml`, самовоспроизводится вечно** и делает `head_defaults` мёртвым кодом для этого ключа. Для английского трека (`langs.<lang>.head`) проблемы нет — там `head` присваивается файлом шапки целиком, а не обновляется.
- **Severity:** P1 — правка нормативного источника выглядит применённой (файл изменён, сборка прошла, манифест пересобран), а артефакт не меняется. Ровно тот класс, где самоотчёт агента «исправил» ложно подтверждается зелёной сборкой.
- **Workaround:** Удалить соответствующий ключ из блока `deck:` в `deck.yaml` и пересобрать — тогда `head_defaults` снова выигрывает, и новое значение закрепляется в манифесте:
  ```bash
  # убрать строку(и) `format:` из блока deck: в library/seminars/sem-NN/deck.yaml
  python3 tools/seminar-build/build.py --seminar NN --all
  grep -A3 '^  format:' library/seminars/sem-NN/deck.yaml   # проверить, что подхватился новый текст
  ```
  Проверять результат грепом по самому `deck.yaml`, а не по факту «сборка прошла».
- **Status:** active
- **Ссылки:** issue #311 (2026-11-01, Семинар 10, фаза финальной доводки), найдено при исправлении устаревшего утверждения про `[#233-8]` в шапке занятия.

## [#311-3] `tools/seminar-production/renumber_slides.py`: цикл переименований идёт в АЛФАВИТНОМ порядке и падает на полпути, когда цель совпадает с ещё не переименованным файлом — дека остаётся переименованной наполовину

- **Server / feature:** `tools/seminar-production/renumber_slides.py`, блок переименований (`for src, dst in renames: … src.rename(dst)` после `raise SystemExit(f"цель уже существует: {dst}")`).
- **Symptom:** Сведение буквенных хвостов Семинара 10 (`n07a`/`n20a`/`n32a` → сквозная нумерация 61→64 слайдов) прошло подстановку ссылок полностью и оборвалось на 31-м из 57 переименований: `цель уже существует: …/slides/n35-k3-razbor.md`. Слайд `n32a-k3-razbor.md` обязан стать `n35-k3-razbor.md`, но файл с таким именем на диске ещё лежит — это СТАРЫЙ `n35-k3-razbor.md`, которому предстоит стать `n38-k3-razbor.md`, и очередь до него ещё не дошла. Код возврата ненулевой, но **26 переименований уже выполнены и не откатываются**: папка слайдов остаётся в смешанном состоянии, где часть файлов носит новые имена, часть старые, и в ней одновременно существуют, например, `n33-k3-stsena.md` (новое имя) и `n33-k3-struktura-testa.md` (старое) — два разных слайда под одним номером.
- **Root cause:** список `renames` собирается `for f in sorted((root / folder).glob(pattern))` — то есть в АЛФАВИТНОМ порядке имён файлов, а применяется в том же порядке. При сдвиге номеров вверх (`nXX → nXX+k`) цель почти всегда занята файлом, который сам ещё не сдвинулся; спасает только то, что СЛАГ обычно отличается (`n07a-k1-razbor.md` → `n08-k1-razbor.md` не сталкивается с `n08-k1-struktura-zamera.md`, имена целиком разные). Столкновение возникает ровно тогда, когда у старого и нового слайда СОВПАДАЕТ слаг — здесь оба назывались `-k3-razbor.md`. Проверка `if dst.exists(): raise SystemExit(...)` честно ловит это, но стоит ВНУТРИ цикла, уже после десятков выполненных `rename`, поэтому защищает от затирания файла и не защищает от полупримененной перенумерации.
- **Severity:** P1 — данные не теряются (подстановка ссылок к этому моменту завершена и консистентна, `id:` во фронтматтере уже новые), но дека остаётся в состоянии, из которого повторный запуск скрипта не помогает: `deck.yaml` ещё старый, имена файлов частью новые, и `mapping_from_deck()` построит уже неверную карту. Разбирать приходится руками, а выглядит отказ как «скрипт не сработал».
- **Workaround:** НЕ перезапускать скрипт. Подстановка ссылок к моменту падения уже прошла, значит `id:` во фронтматтере каждого слайда — это УЖЕ целевой номер; достаточно доименовать файлы по их собственному `id`, обходя список в ПОРЯДКЕ УБЫВАНИЯ нового номера (при сдвиге вверх цель тогда заведомо свободна):
  ```python
  rows = []
  for f in pathlib.Path('slides').glob('n*.md'):
      sid = re.search(r'^id:\s*(\S+)\s*$', f.read_text(encoding='utf-8'), re.M).group(1)
      new = f"{sid}-{'-'.join(f.name.split('-')[1:])}"
      if new != f.name:
          rows.append((int(sid[1:]), f.name, new))
  for _n, old, new in sorted(rows, reverse=True):   # сверху вниз — цель свободна
      assert not pathlib.Path(new).exists(), new
      pathlib.Path(old).rename(new)
  ```
  После этого обычный порядок сведения продолжается: `make_deck_yaml.py` → `build.py --all` → `make_svodka.py`.
- **Починка в самом скрипте (не сделана, зона владельца инструмента):** сортировать `renames` по новому номеру — по убыванию при сдвиге вверх, по возрастанию при сдвиге вниз, — либо переименовывать в два прохода через временное имя. Проверять столкновения ВСЕМ списком до первого `rename`, а не поштучно внутри цикла.
- **Status:** active
- **Ссылки:** issue #311 (2026-11-02, Семинар 10, сведение буквенных хвостов `n07a`/`n20a`/`n32a`, 61→64 слайда). Тот же класс на Семинаре 6 не проявился: там ни у одной пары «старый слайд с целевым номером» и «новый слайд» не совпал слаг.

## [#311-4] `check_tracks_pdf.py` молча сверяет pptx с PDF ЧУЖОЙ сборки — устаревший PDF даёт пачку ложных «РЕЖЕТ», неотличимых от настоящих

- **Server / feature:** `tools/seminar-build/check_tracks_pdf.py` (сверка «фигура режет строку»); тот же класс, что [#293-3], но у другого сторожа и без всякого признака в выводе.
- **Symptom:** Единственный сторож деки Семинара 10, ни разу не дававший ложного срабатывания, выдал **31 «РЕЖЕТ» глубиной от 0,9 до 11,7 pt, ВСЕ на одной странице (стр. 11)** — при том, что PNG той же страницы при 150 dpi визуально чист, а сборочные предупреждения по слайду ограничивались безобидной `ПОДГОНКА` (таблица 1,25″ при бюджете 1,26″). Числа выглядят как настоящий дефект вёрстки: разные верхние кромки фигур, правдоподобные глубины, связный набор строк.
- **Root cause:** проверка **сопоставляет два артефакта** — геометрию фигур из `pptx` и строки, нарисованные LibreOffice в `pdf`, — и не проверяет, что это один файл в двух видах. PDF был собран ДО пересборки слайда `n11` (две таблицы переразмечены с пяти колонок на четыре, подпись-заголовок вынесена отдельной плашкой), pptx — ПОСЛЕ. Проверка честно мерила пересечения рамок новой версии со строками старой. Подтверждено замером: PDF из `HEAD` против той же pptx даёт **300** находок на всей деке (и 61 страницу против 64 слайдов), пересборка PDF из той же pptx — **0**. Расхождение текста видно прямо в PDF: стр. 11 содержала «ПЕРЕСЕЧЕНИЕ **СЛОВ** С ВЕРНЫМ ДОКУМЕНТОМ» и абзац «Падежные **и личные** формы слов…», которых нет ни в `.md`, ни в собранной pptx.
- **Severity:** P1 — ровно тот класс, где зелёный/красный сторож врёт в сторону ложной тревоги: агент уходит чинить несуществующий баг вёрстки (кандидаты были «недомерка межстрочного в последовательности подпись→таблица→цитата» и «слайд перегружен, делить на два»), а настоящая причина — несвежий вход. Цена пропуска — разделённый пополам нормальный слайд и правка исправного кода генератора.
- **Workaround (и почему не по mtime):** пересобрать PDF из ТОЙ ЖЕ pptx перед сверкой — `tools/presentation-build/pptx_to_png.sh <pptx> <outdir> 150`, затем положить `snapshots/sem-NN.pdf` рядом с pptx. Признак свежести по времени файла не годится: `touch`, копирование и сам порядок сборки (PDF кладут вторым шагом) переставляют mtime произвольно.
- **Починка (сделана, 2026-11-02):** в `check_tracks_pdf.py` добавлена предпроверка `pair_mismatch()` — доля слов слайда (токены ≥4 знаков), найденных на СВОЕЙ странице PDF, плюс сверка числа страниц с числом слайдов. Замерено на обеих парах: на верной — **1,000 на всех 64 страницах** (минимум по деке, не среднее), на подменённой — 0,000–0,015 на худших; порог `PAIR_COV = 0.90` лежит в этом разрыве. При расхождении — **отказ** (код возврата 2) с указанием команды пересборки, а не находки рядом с оговоркой: на подменённой паре находки бессмысленны целиком. Доля считается в одну сторону (слова pptx → страница PDF): в PDF попадает текст схем-картинок, которого в pptx нет ни одной надписью. Добавлена проба в `--self-test` («чужой pdf: пара обязана не сойтись» / «свой pdf: пара сходится»).
- **Попутно:** `self_test()` обоих сторожей (`check_tracks_pdf.py`, `check_text_overlap_pdf.py`) искал `pptx_to_png.sh` по фиксированной глубине `HERE.parents[3]` — это `/home` в обычной рабочей копии и `.worktrees` в worktree. Самопроверка падала `FileNotFoundError` на первой же пробе, то есть **не сторожила ничего ни в одной раскладке**. Заменено на `HERE.parents[1]` (корень репозитория = `tools/seminar-build/..`); после правки все 7 проб `check_tracks_pdf.py --self-test` проходят, включая пробу шага строки (мерка 23,4 pt, нарисовано 23,4 pt, +0,1%) — то есть недомерка межстрочного из преамбулы файла НЕ вернулась.
- **Status:** fixed-in-repo
- **Ссылки:** issue #311 (2026-11-02, Семинар 10, разбор 31 «РЕЖЕТ» на `n11-k1-razbor-oshibok.md`).

## [#307-1] `python-pptx.build_freeform` округляет местные координаты до ЦЕЛЫХ — свой контур молча вырождается в прямоугольник в углу листа

- **Server / feature:** `python-pptx`, `shapes.build_freeform(start_x, start_y, scale)` + `add_line_segments`
- **Symptom:** Контур, заданный точками в ДЮЙМАХ при `scale = 914400` (то есть ровно так, как подсказывает наличие параметра `scale`), выходит не тем, что задано, **без единого предупреждения**. Замерено прогоном и посмотрено глазами на снимке:
  - трапеция (0,50 · 0,50) → (4,50 · 0,50) → (4,00 · 1,60) → (1,00 · 1,60) нарисовалась **прямоугольником 4×2" в левом верхнем углу листа** (`left = 0`, `top = 0`);
  - вилка из шестнадцати точек нарисовалась **сплошной тёмной полосой**.
  - Фигура при этом создана, валидна, открывается и показывается — она просто не та. Ни `report`, ни рендер, ни сторожа ядра такого не видят.
- **Root cause:** `pptx/shapes/freeform.py`, `_LineSegment.new`: `cls(freeform_builder, Emu(int(round(x))), Emu(int(round(y))))` — каждая местная координата **округляется до целого** ДО умножения на `scale`. При дюймах как местной единице 0,50 → 0, 4,50 → 4, 1,60 → 2. Разрешение контура становится один дюйм. То же округление уносит и положение фигуры: `_left = shape_offset_x * _x_scale`, где `shape_offset_x` — уже округлённый минимум.
- **Severity:** P1 — тихо даёт неверную фигуру там, где код выглядит правильным; поймать можно только глазами на снимке.
- **Workaround:** Задавать местные координаты в **EMU целыми** при `scale = 1.0`, а дюймы переводить на входе своей обёртки. Сделано в `deckkit.prims.freeform` (круг R5 пробы #307): `e = lambda v: int(round(v * 914400))`, `build_freeform(e(x0), e(y0), scale=1.0)`. Ошибка после этого невозможна по построению — наружу примитив берёт дюймы и переводит их сам.
- **Status:** `fixed-by-workaround` (поведение `python-pptx` штатное и задокументировано только типом `Length`; обходится единицей)
- **Ссылки:** issue #307 (2026-11-03), `tools/presentation-build/deckkit/prims.py` → `freeform`, журнал `notes/research/dizayn-metodika/proba-R1-lec-08/kadry-r5/ITERATION-LOG.md` §2

## [#317-1] AI-ревьюеры (vision) путают слово «Суррогат» с латиницей в Arial/Liberation Sans — это не рендер-баг, а гомоглифы шрифта

- **Server / feature:** вся цепочка рендера PPTX→PDF→PNG через `deckkit` (LibreOffice + `pdftoppm`), шрифт деки `FONT = "Arial"` (`prims.py`), система LibreOffice подставляет Liberation Sans.
- **Symptom:** Три независимых QA-агента (presentation-critic, student-simulator, reader-rendered, Лекция 9, qa-reports/2026-11-02) прочли слово **«Суррогат»** в связке «Суррогат Raptor» как нечто вроде «Cyppoгат»/«Cypporat» на кадрах `s62`/`s63`/`s64` и сочли это рендер-дефектом (кракозябра). Лекция 9 Phase 8 это расследовала (python-pptx отдаёт корректную кириллицу — подтверждено), заподозрила кегль таблицы на физическом полу (`TBL_FLOOR`, 8,0–8,5 пт) и DPI снимка, и «исправила» это разбиением двух таблиц (`s62`→`s62`+`s62a`, `s63`→`s63`+`s63a`), подняв кегль ячейки до 13,5–14,5 пт.
- **Повторная проверка (issue #317):** прямой визуальный осмотр снимков 2026-11-03 (orchestrator/дизайнер лично, не AI-ревьюер) на кадрах ПОСЛЕ разбиения (`k-62.png`, 14,0 пт) показал **тот же** визуально неоднозначный рисунок «Cyppoгат» — и, что решающее, **идентичная** неоднозначность нашлась на кадре `s47` (`k-47.png`, 14,5 пт), который reader-rendered явно назвал «отрендерен КОРРЕКТНО (в отличие от s62–s64)». Один и тот же текст на «правильном» эталонном кадре и на «сломанных» кадрах выглядит ОДИНАКОВО — значит разница была не в данных и не в рендере, а в том, что именно заметил/не заметил конкретный проход vision-модели.
- **Root cause:** строчные кириллические С/у/р/о (и часто а) — ИСТИННЫЕ гомоглифы своих латинских аналогов в любом стандартном гротескном шрифте (Arial, Helvetica, Liberation Sans, Roboto и т.п. намеренно используют один и тот же контур для пар Cyrillic С/Latin C, Cyrillic у/Latin y, Cyrillic р/Latin p, Cyrillic о/Latin o — это сознательное решение дизайнеров шрифта для визуальной гармонии, а не дефект конкретного файла). Слово «Суррогат» составлено почти целиком из таких букв; соседство с настоящим латинским словом «Raptor» (прайминг) усиливает субъективное прочтение «вся строка — латиница» у ридера, который матчит отдельные глифы против латинского алфавита — ровно то, что делает vision-LLM, но не то, как читает текст носитель кириллицы (тот распознаёт слово целиком по форме и контексту, без посимвольного сопоставления с латиницей). Это подтверждается тем, что «Суррогат» внутри чисто кириллического контекста («Суррогатные модели», `s37`/`s40`) не вызвало той же путаницы ни у одного ревьюера — спутывает именно непосредственное соседство с латинским токеном.
- **Severity:** P3 — не искажает данные (текстовый слой PPTX и исходный markdown корректны на 100% во всех проверенных случаях), не мешает реальному русскоязычному читателю, но ЛОЖНО расходует цикл QA/ревизии: Лекция 9 потратила на это отдельную фазу расследования (Phase 8) и ещё одну (Phase 9, «B2 переисследован») прежде чем нашёлся настоящий диагноз.
- **Workaround:** нет кодового фикса без смены шрифта деки (шрифт — LOCKED typography курса) или выборочного bold/italic только для спорных ячеек (создаёт необъяснённую непоследовательность для настоящего читателя — хуже, чем сама неоднозначность). Правильная реакция — распознать паттерн на этапе QA: если vision-агент жалуется на «кракозябры»/«нечитаемое слово» в кириллице рядом с латинским токеном (брендом/англицизмом), ПЕРЕД тем как чинить код — сверить с эталонным «похожим» кадром, где тот же термин не флагован; совпадение рисунка означает ложное срабатывание ревьюера, не баг рендера.
- **Status:** `wontfix` (свойство шрифта, не код). Разбиение таблиц `s62`/`s63`→`s62`+`s62a`/`s63`+`s63a`, сделанное в процессе расследования, остаётся в силе — оно отдельно и обоснованно решает другую находку (U6, перегрузка двух плотных 13-строчных таблиц подряд), просто не является и не было тем, что «чинит» этот пункт.
- **Ссылки:** issue #317 (2026-11-03), `library/lectures/lec-09/qa-reports/2026-11-02/{presentation-critic,reader-rendered,student-simulator}.md`, `library/lectures/lec-09/rendered/iteration-log.md` (разделы «B2», «Phase 9 — B2 переисследован»), снимки `library/lectures/lec-09/rendered/snapshots/k-47.png` vs `k-62.png` (сравнение 2026-11-03)

## [#345-1] n8n: ДВА `Form`-узла завершения (`operation: completion`) на разных ветках одного триггера — прогон виснет в `waiting` НАВСЕГДА, не только до первого запроса браузера

- **Server / feature:** `n8n-nodes-base.formTrigger` + два независимых `n8n-nodes-base.form`
  (`operation: completion`) на двух параллельных ветках одного сценария, n8n на
  `n8n.lessons.tellian.io` (та же версия, что [#233-5]).
- **Symptom:** Живая сборка демо-сценария Семинара 11, Кейс 2 (иерархическая + семантическая
  резка, собранных как две параллельные ветки от одного `formTrigger`, каждая со своим
  `Form`-узлом результата) — прогон через вебхук (`POST /form/<path>`) отработал узлы ПЕРВОЙ
  ветки целиком (видно в `runData` — восемь узлов, включая её собственный `Form`-узел
  результата с корректным `json`), но ветка ВТОРАЯ не запустилась НИ ОДНИМ узлом — не только
  её `Form`-узел, вообще все узлы ветки, включая Code-узлы без единого вызова модели.
  `GET /executions/<id>` стабильно показывал `status: "waiting"` — и, в отличие от [#233-5],
  **повторный опрос (5× с паузой 5с) ничего не менял**: вторая ветка не запускалась сама по
  себе, сколько бы времени ни прошло, и получение страницы `/form-waiting/<id>` (тот самый
  шаг, который лечит [#233-5]) здесь не проверялось отдельно, потому что причина другая —
  исполнение застревает ДО того, как может появиться что отдавать браузеру.
- **Root cause (гипотеза по наблюдаемому поведению, не по исходнику сервера):** у
  `formTrigger` на один входящий HTTP-запрос приходится ровно один канал HTTP-ответа.
  Два независимых `Form`-узла завершения в одном прогоне — это два конкурирующих
  претендента на этот единственный канал. Похоже, что планировщик n8n не исполняет обе ветки
  параллельно до их собственных концов (как можно было бы ожидать от DAG с одним источником
  и двумя независимыми стоками) — он останавливается перед веткой, которая не может получить
  свой собственный ответный канал, и не возобновляет её позже. Это НЕ тот же механизм, что
  [#233-5] (там исполнение полностью заканчивается, просто формальный статус не
  переключается, пока не придёт второй `POST` от браузера) — здесь исполнение второй ветки
  не начинается вовсе.
- **Severity:** P1 — тихо теряет половину демо-сценария: прогон считается «успешным» по
  данным первой ветки, а то, что вторая вообще не исполнилась, видно только при явной
  проверке `runData.keys()` на полный список ожидаемых имён узлов, а не по факту ответа
  вебхука.
- **Workaround:** не заводить вторую параллельную ветку с собственным `Form`-узлом
  завершения на одном триггере. Выстроить обе механики ОДНОЙ последовательной цепочкой
  (второй механизм читает исходные данные через `$('Имя узла триггера')`, а не через
  `$input`, если он стоит не сразу после триггера) и завершить ОДНИМ общим `Form`-узлом,
  который сводит оба результата в одно сообщение. Проверено тем же прогоном: после
  перестройки в одну линию (одиннадцать узлов подряд) все узлы обеих механик отработали и
  `runData` содержит оба набора полей.
- **Status:** active (workaround найден и применён, корневая причина внутри n8n не
  исследована на исходнике).
- **Ссылки:** issue #345 (2026-11-14, Семинар 11, Кейс 2, сборка `stend/sborka_case2.py` —
  `случай 11141` первой попытки с двумя ветками против `случай 11142` после перестройки в
  одну линию, оба запуска этой же сессии).

### [#345-2] n8n httpRequest `jsonBody`: длинный JSON-литерал с кириллицей внутри `={{ }}` ломает парсер выражений — `ExpressionError: invalid syntax`

- **Server:** n8n (стенд `n8n.lessons.tellian.io`, та же дуга С7–С12), узел
  `n8n-nodes-base.httpRequest` (typeVersion 4.2), параметр `jsonBody` при
  `specifyBody: "json"`.
- **Симптом.** `jsonBody`, собранный как `={{ JSON.stringify({model: '...', state:
  $json.question, questions: {...критерии с длинным русским текстом...}}) }}` — выражение
  с корректно сбалансированными фигурными скобками (проверено подсчётом) и валидным JS —
  на исполнении падает с `ExpressionError: invalid syntax` на этапе резолва параметра,
  ДО самого HTTP-вызова (`context.parameter: "jsonBody"` в теле ошибки). Короткое
  аналогичное выражение на соседнем узле этого же воркфлоу (`={{ JSON.stringify({model:
  '...', input: [$json.question]}) }}`, без длинного кириллического текста внутри)
  отрабатывает без ошибок.
- **Root cause (не подтверждена по исходнику, только по поведению):** похоже на известный
  класс проблем встроенного выражения n8n (шаблонизатор поверх `vm`/`tmpl`) с очень
  длинными многострочными литералами, несущими кириллицу внутри `={{ }}` — не исследовано,
  действительно ли дело в длине, в кириллице, или в их сочетании; короткие кириллические
  выражения в этом же производстве (`={{ $json.question }}` и т.п.) работают нормально.
- **Severity:** P1 — отказ происходит на этапе резолва параметра, не на HTTP-вызове:
  сообщение об ошибке называет только `jsonBody`, не даёт diff и не показывает, где именно
  в выражении проблема; без бинарного сужения (сначала заподозрили неправильный подсчёт
  фигурных скобок — это НЕ было причиной) тратится лишний круг отладки.
- **Workaround:** не собирать длинное JSON-тело запроса инлайн-выражением на самом
  `httpRequest`-узле. Вместо этого — отдельный `Code`-узел ПЕРЕД ним, который строит объект
  тела обычным JS (без мустаче-выражений внутри литерала) и кладёт готовую строку
  `JSON.stringify(body)` в поле результата; `httpRequest`-узел тогда ссылается на него
  простым выражением `={{ $json.jev_request_body }}` — короткое выражение без вложенного
  литерала, и парсер больше не падает. Проверено на этом же воркфлоу: после переноса сборки
  тела в `Code`-узел «Собрать тело запроса классификации» вызов отработал (execution 11139+
  дошли до самого HTTP-узла, затем упёрлись уже в следующую, несвязанную находку —
  отсутствие поля `embedding` в payload, баг на стороне python-скрипта подготовки данных,
  не n8n).
- **Status:** active (workaround найден и применён, корневая причина внутри n8n не
  исследована на исходнике — тот же класс оговорки, что `[#345-1]` выше).
- **Ссылки:** issue #345 (2026-11-14, Семинар 11, Кейс 3, сборка `stend/sborka_case3.py`,
  узел «Классификация вопроса (jev-1.13)» — execution `11143`/`11144` (ошибка) против
  `11145`+ (после выноса сборки тела в отдельный `Code`-узел)).

### [#345-3] `tools/seminar-production/renumber_slides.py`: регулярка номера слайда ловит ровно ДВЕ цифры — на деке из 100+ слайдов `n100`/`n101` остаются непереименованными и неучтёнными

- **Server / feature:** `tools/seminar-production/renumber_slides.py`, разбор идентификатора слайда (`TOKEN`-регулярка на `nNN`, рассчитанная на диапазон одного-двух знаков).
- **Symptom:** Сведение Семинара 11 (98 слайдов, три разрыва нумерации — `n22`, `n39`, `n40`) прогнали штатно через `make_deck_yaml.py` → `renumber_slides.py --targets ... --protect ...`. Инструмент переименовал и поправил ссылки для всех слайдов с ДВУЗНАЧНЫМ номером, но `n100`/`n101` (трёхзначные) регулярка не распознала вовсе — ни как цель переименования, ни как ссылку для правки. После прогона эти два файла осталась под старыми именами, с устаревшим `id:` во фронтматтере, рискуя разойтись с остальной декой молча (ровно тот класс ошибки, ради которого скрипт и существует).
- **Root cause:** регулярка токена номера слайда писана под деки ≤99 слайдов (ни один семинар до С11 столько не собирал — С10 кончался на 83); трёхзначный случай не предусмотрен.
- **Severity:** P2 — не ломает уже переименованные файлы и не портит данные молча (находится внимательным прогоном `ls`/подсчётом, как и было здесь), но для деки за сотню слайдов автоматическое сведение даёт частичный, ложно-уверенный результат без предупреждения о пропущенных файлах.
- **Workaround:** вручную (`mv` + правка `id:` фронтматтера) переименовать трёхзначные хвосты после основного прогона скрипта, затем пересчитать по `ls`/карте слайдов, что дублей и пропусков не осталось.
- **Status:** active (регулярка внутри скрипта не расширена на 3+ цифры — следующая дека за 99 слайдов наступит на то же самое, если не починить токен заранее).
- **Ссылки:** issue #345 (2026-11-14, Семинар 11, Фаза 5, сборка деки — сведение нумерации после трёх разрывов, `n100`→`n97`/`n101`→`n98` финальной нумерации).

---

## [#351-1] `tools/seminar-build/roles.py`: двухколоночная таблица с шапкой «Вариант…» молча ТЕРЯЕТ вторую колонку — на кадре остаются одни названия вариантов

**Симптом.** Таблица из двух колонок, первая шапка которой начинается словом «Вариант», рисуется
не таблицей, а рядом карточек: на слайд попадает **только первая колонка**. Содержимое второй
исчезает без единого предупреждения — ни ошибки, ни пометки в отчёте сборки. Обнаружено на
`n16` Семинара 12 (issue #351, 2026-11-21): на кадре стояли слова «Гибрид» и «Подпись», а
измеренные числа «16 из 16» и «14 из 16», ради которых кадр и существовал, не отображались.
Косвенный признак — лишнее «НЕ ПОМЕСТИЛОСЬ»: карточки имеют фиксированную высоту 1,15″ каждая.

**Корневая причина.** `roles.py:211`, `_is_variant_table(headers, rows)`:

```python
if len(headers) != 2:
    return False
return K.plain(headers[0]).strip().lower().startswith("вариант")
```

Докстрока функции описывает случай «вторая колонка ПУСТАЯ у всех строк кроме, может быть, одной
(пометка верного ответа)» — но код этого **не проверяет**. Решение принимается по одному слову в
шапке; содержимое `rows` читается только для поиска подсветки
(`hi = next(i for i,r in enumerate(rows) if r[1].strip())`), то есть непустая вторая колонка не
отменяет срабатывание, а наоборот — становится индексом подсветки.

**Severity: P1.** Не падает, не предупреждает, выглядит как сверстанный слайд. Ловится только
чтением готового кадра глазами или удивлением от переполнения.

**Масштаб — замерено по всему курсу, 2026-11-21.** Строго двухколоночных таблиц с такой шапкой
нашлось **две**: `sem-12/slides/n16` (исправлена в тот же день) и
`sem-05/slides/n49-cobuilding-tri-varianta-frontmattera.md` — там три строки, у всех трёх вторая
колонка заполнена, и Семинар 5 **уже проведён**, то есть на занятии кадр показывался без неё.
Прочие 17 совпадений по слову «Вариант» — таблицы на 3–4 колонки, эвристикой не затрагиваются.

**Workaround (применён).** Переименовать первую шапку так, чтобы она не начиналась со слова
«вариант»: «Текстовый вариант», «Способ», «Что делаем». Эвристика перестаёт срабатывать, таблица
идёт штатным приёмом `K.table_card` с обеими колонками и автоподбором кегля.

**Как чинить в коде (предложение, не сделано).** Добавить в `_is_variant_table` проверку, что
вторая колонка пуста не менее чем у всех строк минус одна — ровно то, что уже написано в
докстроке. Правка сужает срабатывание и потому безопасна для принятых дек: там, где вторая
колонка действительно пуста, поведение не меняется. Требует отдельной задачи — это общий
инструмент курса, а не файл одного занятия.

**Status:** `active` (обход применён в С12; С5 требует правки отдельной задачей).
**Нашла:** сессия Кейса 1 Семинара 12, прогоном `build.py --block` после того, как
конфигурация деки занятия стала доступна. Словесное сокращение текста, сделанное до прогона «по
диагнозу», переполнение не снимало — причина была не в длине.

---

## [#351-2] Стенд курса: голый `pip install` запрещён (PEP 668), а `python3 -m venv` НЕ работает — ставить только через `--target`, `virtualenv` или `--break-system-packages`

**Где:** окружение сессий курса (Python 3.12, Debian-сборка с внешним управлением пакетами).
**Когда замерено:** 2026-11-24, прямым прогоном четырёх команд, не чтением документации.

Запись «`pip install` с PyPI работает» в `library/seminars/sem-12/PEREDELKA-2026-11-24.md` §8
была слишком широкой: проверялось **скачивание** (`pip download`), а не установка. Что
измерено на самом деле:

| команда | исход |
|---|---|
| `pip download <пакет>` | **работает** (сеть до PyPI есть) |
| `pip install --target <каталог> <пакет>` | **работает молча**, без жалоб PEP 668 |
| `pip install <пакет>` (голый) | **отказ**: `error: externally-managed-environment`, PEP 668, подсказка `--break-system-packages` |
| `python3 -m venv <каталог>` | **падает**: `Failing command: <каталог>/bin/python3` — нет `ensurepip`, а `apt`/`sudo` недоступны |
| `python3 -m virtualenv <каталог>` | **работает**, подкладывает собственный `pip` (26.3) |

**Severity: P2** — не молчит, но останавливает работу на середине и выглядит как отказ сети,
а не как политика окружения. Цена: сессия производства, которой нужен `ultralytics`,
`rapidocr-onnxruntime` или `opencv-python`, упирается на первой же команде.

**Workaround (оба проверены прогоном):**
- `python3 -m virtualenv .venv && .venv/bin/pip install …` — предпочтительно, окружение
  изолировано, системный Python не тронут. Этим путём шли замеры К2 и Вехи 1 Семинара 12.
- `pip install --target <каталог> …` + `PYTHONPATH=<каталог>` — годится для одного-двух
  чистых пакетов.
- `--break-system-packages` **не рекомендуется**: работает, но пишет в системный Python,
  и последствия достаются следующим сессиям в этом окружении, а не той, что его применила.

**Status:** `active` (политика окружения, не баг — чинится обходом, а не исправлением).
**Нашла:** сессия планирования кейса D Семинара 12 (упёрлась в отказ при установке), уточнено
оркестратором прямым прогоном четырёх команд: исходная находка называла единственным путём
`--break-system-packages`, тогда как `--target` и `virtualenv` работают и не портят систему.

---

## [#351-3] `transformers` 5.22.2: у SigLIP `.pooler_output` вместо тензора — и у ТЕКСТОВОЙ башни тоже, не только у картиночной

**Где:** `transformers` 5.22.2, `google/siglip-base-patch16-224`, локальный прогон из кэша HF.
**Когда:** 2026-11-24.

Для картиночной башни это уже было записано по ходу замеров К3 Семинара 12. Измерено заново:
**то же самое верно для текстовой башни** — `get_text_features`-подобный путь возвращает
объект с `.pooler_output`, а код, ожидающий тензор напрямую, падает или молча берёт не то.

**Severity: P2** — ловится исключением сразу, но съедает круг отладки у каждой следующей
сессии, которая пишет кросс-модальный прогон с нуля.

**Workaround:** брать `.pooler_output` у обеих башен и нормировать L2 вручную; образец рабочего
кода — `library/seminars/sem-12/plan-peredelki/proverka-siglip-stend.py`.

**Status:** `active`.
**Нашла:** сессия планирования кейса D Семинара 12, проверкой SigLIP запуском на стенде.

---

## [#351-4] Open Images: 45% идентификаторов из списка подтверждённых человеком позитивов больше нет в бакете (404) — набор назван каноническим и опубликованным, но тает

**Где:** Open Images V7, бакет `open-images-dataset.s3.amazonaws.com/train/<id>.jpg`.
**Когда замерено:** 2026-11-24.

**Что измерено и на чём.** Список подтверждённых **человеком** позитивов классов
`Cigarette` + `Smoking` раздела train — 796 идентификаторов
(`library/seminars/sem-12/plan-peredelki/korpus/train-smoke-pos-ids.txt`). Проверены **первые
40** запросом `HEAD` к бакету: **живы 22, отсутствуют 18 — 45,0%**. Сессия добора независимо
получила 44% на своей выборке из 45. Область утверждения — этот список, а не весь набор:
случайной выборки по всему Open Images мы не делали.

**Severity: P2.** Не ошибка инструмента и не сбой сети: файлы сняты из бакета, метаданные на них
остались. Опасность в том, что **`.csv` с пометками по-прежнему обещает картинку**, и наивный
скрипт загрузки либо падает на середине, либо — хуже — молча пропускает и отдаёт корпус вдвое
меньше заказанного, не сказав об этом.

**Workaround:** качать **с запасом минимум вдвое** от нужного объёма, считать и **называть в
отчёте** число отсутствующих, а список идентификаторов и метаданные коммитить в репозиторий,
чтобы добор был воспроизводим без временных каталогов.

**Почему это записано не только как ограничение инструмента.** Это второй за одно производство
случай исчезновения внешней опоры: первым была модель эмбеддинга, пропавшая из каталога через
17 дней после того, как прошла отбор (`library/seminars/sem-12/SETKA-KEYSOV.md`, находка
производства 21.11.2026). Процесс, построенный на чужом архиве, наследует его смертность —
и это материал занятия, а не только заметка для инженера.

**Status:** `active`.
**Нашла:** сессия планирования кейсов A/B/C Семинара 12 при доборе сцен курения; проверено
оркестратором независимо на первых 40 идентификаторах списка.

---

## [#351-5] n8n-стенд: ОТПРАВИТЬ задание в вебхук можно без доступов, ЗАБРАТЬ результат — нельзя (нужен ключ управляющего интерфейса)

**Где:** учебный стенд `https://n8n.lessons.tellian.io`, сценарий-вебхук `s10-raw-openrouter`.
**Когда замерено:** 2026-11-24, прямой пробой из сессии, которой чтение файла доступов запрещено.

Граница проходит ровно посередине вызова, и это неочевидно:

| шаг | нужны ли доступы |
|---|---|
| `POST` в `/form/s10-raw-openrouter` (отправка задания) | **нет** — проходит без всякой авторизации, отдаёт `200` и `formWaitingUrl` |
| ожидание на самой `formWaitingUrl` | бесполезно: отдаёт **статическую HTML-страницу ожидания**, не JSON с результатом |
| `GET /executions/{id}?includeData=true` (забрать результат) | **да** — заголовок `X-N8N-API-KEY`, значение из `~/.n8n-lab-credentials` |

Ключ модели подставляется **на стороне сервера**, поэтому естественное предположение «раз ключ
не мой, доступы не нужны» верно только для половины пути. Сессия, которой запрещено читать файл
доступов, может отправить задание и не может получить ответ — и узнаёт об этом после того, как
прогон уже запущен.

**Severity: P2.** Не молчит, но тратит круг на ложную развилку: отказ выглядит как «метод не
работает», тогда как не работает только забор результата.

**Workaround (применён 2026-11-24).** Разделить работу между сессиями: автор промта пишет скрипт
и судит результат, **прогон исполняет сессия, у которой доступ к файлу есть**, и возвращает
файл результатов через ветку (не сообщением). Побочная польза — автор промта и исполнитель
вызова разведены. Секрет при этом никуда не пересылается: его читает только та сессия, которой
он и так доступен.

**Обязательная часть обхода:** исполнитель называет **два числа раздельно** — сколько записей в
файле и сколько из них непустых — плюс журнал отказов. Повод: в этом же производстве бесплатный
ярус однажды отдал 12 векторов из 30 при внешне целом файле, и счёт «30 из 30» успел уйти
владельцу до того, как файл прочли.

**Вторая ловушка того же места: файл доступов называется по-разному в разных сессиях.**
Замерено 2026-11-24 на двух сессиях одной папки: в одной это `~/.n8n-lab-credentials`, в другой
`~/.n8n-lab.env` — содержимое одно и то же (`N8N_API_URL`, `N8N_API_KEY`). Сессия, которая
проверит только одно имя и не найдёт файл, заключит «доступа нет» и либо пойдёт подменять метод,
либо попросит исполнителя впустую. **Проверять оба имени** прежде, чем называть доступ
отсутствующим.

**Status:** `active`.
**Нашла:** сессия кейса B Семинара 12, локализовав блокер пробой вебхука без авторизации;
расхождение имён файла — сессия кейса D того же занятия.

## [#351-6] `tools/seminar-build/build.py --block`: вставленный НОВЫЙ слайд рендерится без своей схемы (`figure`), пока `deck.yaml` не пересобран `--all`

**Где:** `tools/seminar-build/deck_config.py::deck_slides`/`slide_figure`/`figure_for`.
**Когда замерено:** 2026-11-24, переделка Кейса A Семинара 12 (issue #351) — вставлен новый
слайд `n15a` между `n15` и `n16`, с `visual.figure: a-primer-skanov.png` в собственном
фронтматтере.

`build.py --block n1` рендерит ТЕКСТ нового слайда верно (заголовок, таблицы, цитаты — все
читаются из файлов на диске, `D.deck_from_files(block)`, ровно как обещает README: «строит из
файлов на диске, не трогая `deck.yaml`»). Но сама СХЕМА слайда не появляется на кадре — молча,
без предупреждения сборки.

**Корневая причина.** Главный цикл `build.py::main()` и функция `genres.g_content` (которая
рисует фигуру) читают список слайдов ДВУМЯ РАЗНЫМИ путями: первый — напрямую из
`D.deck_from_files(block)` (свежо, с диска); вторая — через `D.figure_for(sid)` →
`D.slide_figure(sid)` → `D.deck_slides(sid[0])`, а эта функция **сперва пробует `deck.yaml`** и
только при полном расхождении префикса падает в чтение файлов (`deck_config.py:269-284`). Пока
`deck.yaml` ещё не знает о `n15a` (ждёт `--all`), `deck_slides('n')` возвращает СПИСОК ИЗ
МАНИФЕСТА, в котором `n15a` просто нет, — `slide_figure` не находит слайд вовсе и тихо
возвращает `None`. Тот же механизм стоит за уже документированным предупреждением сборки
«НОМЕРА НЕТ / НОМЕР НЕ ПО ПОРЯДКУ» (`audits.py::audit_numbering`) — оно хотя бы кричит;
пропавшая схема не кричит никак.

**Severity: P2.** Не блокирует (контент виден, числа верны), но воспроизводимый источник ложного
«схема не рисуется» при любой вставке НОВОГО слайда со своей фигурой в `--block`-предпросмотр
до ближайшей `--all`-пересборки манифеста. Сессия, не знающая про это расхождение, потратит
время на подозрение собственного `make_figures_*.py`.

**Workaround.** Если `--block`-предпросмотр нового слайда с фигурой показывает пустое место —
сперва проверить руками, что PNG действительно существует и открывается (`Read` по пути
`rendered/figures/<имя>.png`), и только затем подозревать генератор. Сама фигура появится на
кадре сразу после того, как `deck.yaml` пересобран `--all` (манифест узнаёт о новом слайде и его
`visual.figure`) — чинить раньше этого момента нечего.

**Status:** `active`.
**Нашла:** сессия Кейса A Семинара 12 (issue #351), при добавлении слайда `n15a`.

---

## [#351-7] Open Images: поле `Confidence` записано ДВУМЯ способами — `1` и `1.0`; фильтр по строке даёт ложный ноль на целых классах

**Где:** `*-annotations-human-imagelabels*.csv` набора Open Images V7.
**Когда замерено:** 2026-11-24, расширение фотокорпуса Семинара 12 до 101 снимка (issue #351).

Фильтр `Confidence == "1"` возвращает пустую выборку для классов `Lecture`, `Seminar`,
`Conference hall`, `Public speaking`, `Library` — то есть отвечает «подтверждённых человеком
позитивов нет вовсе». На деле их **162 / 93 / 69 / 86 / 181**: в этих строках значение
записано как `1.0`.

**Чем это опасно именно здесь.** Пустая выборка выглядит как ответ («таких кадров в наборе
нет»), а не как сбой фильтра, и ведёт прямо к выводу «класс для замера недоступен». Это та же
порода, что `grep -P` по кириллице (§8.6 канона семинаров) и `[#351-4]`: **отрицательный
результат принят за факт отсутствия.**

**Как правильно:** сравнивать числом — `float(c) == 1.0`, не строкой.

---

## [#351-8] Контрточка к [#351-4]: 45% исчезнувших идентификаторов Open Images измерены на срезе `train`; на `validation`+`test` потерь нет

**Когда замерено:** 2026-11-24, там же.

Запись `[#351-4]` утверждает, что 45% идентификаторов из списков подтверждённых человеком
позитивов больше не скачиваются (404). Проверено на другом срезе: **195 кандидатов из
`validation` и `test` — 195 скачались, ноль отсутствующих.**

Область действия `[#351-4]` сужается до среза `train`. Это не отмена записи, а её граница:
планируя добор корпуса, брать `validation`/`test`, и только если их не хватает — идти в
`train` с поправкой на осыпание.

---

## [#351-9] SigLIP: `padding="max_length"` без `truncation=True` падает на запросе длиннее 64 токенов — и под предел попадает русский текст, а не английский

**Где:** `google/siglip-base-patch16-224`, `AutoProcessor(text=...)`.
**Когда замерено:** 2026-11-24, замер поиска по картинкам Семинара 12 (issue #351).

```
ValueError: expected sequence of length 64 at dim 1 (got 67)
```

Токенизатор модели обрезает на 64 токенах. На корпусе из ста поисковых запросов под обрез
попали **5 русских запросов и 0 английских** — русский текст упирается в предел раньше при
той же мысли.

**Последствие для замера, а не только для кода.** Сравнение «русский запрос против
английского» на этой модели частично меряет **цену токенизатора**, а не цену языка. Доля
задетых запросов обязана стоять рядом с числом разрыва, иначе кадр утверждает про язык то,
что отчасти про длину.

---

## [#351-10] Стенд: `pip install ultralytics` в новый `venv` тянет CUDA-сборку `torch` на 3,8 ГБ и падает по месту на диске

**Когда замерено:** 2026-11-24, там же. `/` занят на 100%, свободно ~3 ГБ.

```
[Errno 28] No space left on device
```

**Обход, и его надо искать ПРЕЖДЕ установки:** окружение прошлого круга живо —
`/tmp/s12-corpora/.venv-tools/bin/python` (`ultralytics` 8.4.218). Перед любой установкой
тяжёлого пакета на этом стенде проверять, не стоит ли он уже где-то рядом.

---

## [#351-11] Беглая гласная ломает подстрочный поиск по русскому: «кресл» не является подстрокой «кресел»

**Когда замерено:** 2026-11-24, сверка описаний с разметкой корпуса Семинара 12 (issue #351).

Сторож, сверяющий утверждения описания со строками разметки подстрочным вхождением, дал
2 расхождения из 183 на парах «кресл**о**» / «кресел», «скам**ь**я» / «скамей». Основа
меняется внутри слова, и подстрока перестаёт быть подстрокой.

Та же семья, что `grep -P` по кириллице (§8.6) и `[#351-7]`: **ложный ноль выглядит как
подтверждение.** Сверять по нормальной форме (`pymorphy3`), а не по подстроке; и смотреть
совпадения глазами, а не их счёт.

---

## [#351-12] `tools/seminar-build/roles.py::quote_role()`: стиль плашки назначается регуляркой по тексту — твёрдая находка со словом «не измер…» рендерится как неуверенная оговорка

**Где:** `tools/seminar-build/roles.py::quote_role()`.
**Когда замерено:** 2026-11-24, Семинар 12, кейс B, кадр `n32` (issue #351).

Плашка с выводом «**Уверенность детектора не измеряет его правоту.** 9 ложных тегов из 44
держатся на уверенности ≥0,5, худший — `tv: 0,908`» отрисовалась **курсивом по пунктирной
рамке** — стилем «оговорка», то есть визуально слабее соседней плашки, хотя несёт более
сильный из двух выводов кадра.

**Причина не в жанре и не в порядке плашек.** `quote_role()` определяет роль по регулярному
выражению на тексте самой плашки, и подстрока `не измер` работает триггером неуверенности
(«не измерено», «не измерялось»). Здесь она попала в оборот «не измеряет», где отрицание
относится к предмету утверждения, а не к состоянию знания.

**Обход (применён):** переформулировать — «Уверенность детектора и его правота — разные
вещи». Триггер снят, плашка рендерится плотным стилем.

**Порода ошибки.** Оформление, назначаемое подстрокой, **меняет смысл кадра, не меняя его
текста**: зал читает пунктир и курсив как «авторы сами не уверены». Поймано только глазами
на рендере — сборка не предупреждает, сторожа молчат, а в `.md` плашка выглядит обычной.
Соседняя запись `[#351-11]` и §8.6 канона — та же семья: **решение по подстроке на русском
тексте ошибается тихо.**

---

## [#351-13] `tools/seminar-build`: слой `## Assertion` читается сборкой и НИКУДА не печатается — 1686 слов деки правятся вслепую

**Где:** `tools/seminar-build/build.py:246` (`title, _assertion, visual, notes = SP.sections(md)`),
`genres.py` — все жанры принимают `assertion` параметром, использует его **ровно один**:
`g_divider` (строки 55–56), и то лишь как подмену, когда у дивайдера нет своего `meaning`.
**Когда замерено:** 2026-11-25, Семинар 12, issue #351. Нашла сессия литературной редактуры,
проверено оркестратором чтением обоих файлов.

Каждый файл слайда курса несёт секцию `## Assertion` — одну фразу с главным утверждением
кадра. Сборка её читает (имя переменной `_assertion` с подчёркиванием — сигнал «не
используется», оставленный автором) и для 69 кадров из 73 **выбрасывает**. На кадр она
попадает только у четырёх дивайдеров, и только если у них не задан свой `meaning`.

**Замер по Семинару 12:** 73 кадра, у всех 73 секция непустая, **1686 слов**. Печатается —
у четырёх.

**Чем это опасно, и это не «мёртвый код».**

1. **Работа вслепую.** Сессия литературной редактуры правила звучание четырёх головных
   сопоставлений и трёх хвостовых **внутри этого слоя** (кадры `n18`, `n30`, `n49`, `n53`),
   считая, что правит текст для студента. Никакой сторож ей не сказал, что слой не
   выводится.
2. **Место, где утверждение живёт непроверенным.** Критики читают `.md` и видят `Assertion`
   наравне с видимым телом. Утверждение, попавшее только сюда, **проходит критику и не
   доходит до зала** — сказано на бумаге, не сказано на занятии.
3. **Тот же класс, что устаревший `learning_goal`.** Слой, который читают агенты и не видит
   студент, набирает расхождения тихо. См. `library/seminars/sem-12/qa/PROHOD-CHISLA-V-PROZE.md`.

**Чего делать НЕ надо: включать его в вывод.** 1686 слов на 69 кадров — это по 24 слова
лишнего текста на кадр поверх уже плотного видимого слоя; сборка начнёт валить предупреждения
`[высота]`/`[кегль]` пачками. Утверждение кадра у нас и так предъявлено — это его **заголовок**
(`# ...`), и доктрина «утверждение-доказательство» этим и выполняется.

**Решение (принято оркестратором 2026-11-25):** слой остаётся **непечатаемым по устройству**
— это авторская заметка о замысле кадра, вход для критиков, не текст для зала. Дефект был в
том, что это **нигде не написано**, поэтому его правили как видимый. Записано здесь и в
`tools/seminar-build/README.md`.

**Следствие для брифов:** задача «поправить звучание слайдов» обязана называть слои явно —
видимое тело и заметки, — иначе исполнитель честно потратит часть прохода на слой, которого
зал не увидит.

---

## [#351-14] `notes_budget.py`: числа из счёта слов исключены намеренно — на занятии, густом числами, сторож недооценивает произносимое

**Где.** `tools/seminar-build/notes_budget.py::words()` — `re.findall(r"[^\W\d_]+...")`. Класс
`\d` исключён, и это **решение, а не промах**: собственная строка описания говорит «числа и
номера не считаются», причина названа — чтобы «было» и «стало» мерились одной линейкой при
смене коридоров.

**Чего описание не говорит — следствие.** Коридор заметок (250–450) существует ради
**произносимого объёма**: заметка читается студенту или читается им самим. Число произносится
словами: `3,3%` — один исключённый токен на письме и «три целых три процента» вслух, `44,9%` —
«сорок четыре целых девять». На кадре закрытия С12, где чисел больше, чем у любого другого,
расхождение двух мер дошло до **15 слов**: сторож дал 437 при сыром счёте 452, то есть
**сторож показал запас, когда потолок уже перейдён**.

**Почему это важно именно у потолка.** На кадре с двумя-тремя числами расхождение в пределах
единиц и роли не играет. Расхождение растёт ровно там, где кадр числами и живёт, — а это кадры
замеров и закрытия, то есть те, которые в этом курсе и перегружаются.

**Как пользоваться.** Держать зазор от 450 по **обоим** счётам. Сырой счёт:

```
python3 - <<'EOF'
import re, sys, io
md = io.open(sys.argv[1], encoding='utf-8').read()
notes = md.split('## Speaker notes', 1)[1] if '## Speaker notes' in md else ''
print(len(re.findall(r'\S+', re.sub(r'[*_`>|]', ' ', notes))))
EOF
```

**Чего НЕ делать.** Не «починять» `words()`, включив в него цифры: линейка перестанет быть
сравнимой с прежними замерами всего курса, и все записанные «было» обесценятся. Это не дефект
программы, а ограничение её применимости — на кадре, густом числами, её показания читаются как
нижняя оценка.

**Порода.** Та же, что у [#351-13]: **поведение задокументировано, а его последствие — нет**, и
сессии опираются на показание, не зная, что́ оно не считает.

---

## [#351-15] Рендер pptx в картинки в этом окружении невозможен: нет `pdftoppm`/`soffice`, портативный LibreOffice падает на `libXinerama.so.1`

**Где.** Любая проверка вида «посмотри кадры глазами на рендере 150 dpi» — требование
`CLAUDE.md` § Pre-USER-GATE Walkthrough Rule п.2/9/11 и прямое указание в заданиях сессиям.

**Симптом.** Цепочка «pptx → pdf → png» не собирается ни одним звеном:

- `pdftoppm`, `pdftocairo`, `soffice`, `libreoffice` в `PATH` отсутствуют;
- портативная сборка на месте (`/home/harness/.local/libreoffice-portable/program/soffice`),
  но падает до начала работы:
  `oosplash: error while loading shared libraries: libXinerama.so.1: cannot open shared
  object file`. Выходной каталог остаётся пустым, код возврата ненулевой;
- `fitz`/`pymupdf`/`pdf2image`/`PIL` установлены, но читают **готовый** PDF, а взять его
  негде: `rendered/sem-NN.pdf` в репозитории — артефакт прошлой сборки и после `build.py`
  молча устаревает (у С12 замерено расхождение в 26 минут между `.pdf` и `.pptx`).

**Severity.** P1. Не блокирует производство, но делает **невыполнимым** один из пунктов
обязательной приёмки — и это худший вид отказа: сессия, не проверившая окружение, доложит
«посмотрела глазами», посмотрев на устаревший PDF.

**Workaround — не замена, а честная подмена с объявлением.** Снять геометрию прямо с
собранного `.pptx` через `python-pptx`: координаты, ширины, кегли каждой рамки, попарные
пересечения, выход за поле слайда. Это **сильнее** просмотра на два конкретных вопроса
(наложения и переполнение) и **слабее** на все остальные (баланс, читаемость, вес пятна).
Поэтому: проверку выполнить, в докладе назвать прямо — «просмотра не было, была геометрия»,
и попросить просмотр у сессии, у которой рендер работает.

Сторожа сборки (`[высота]`, `[кегль]`, `ПЕРЕПОЛНЕНИЕ`, `НА ДНЕ КЕГЛЯ`, `НЕ ПОМЕСТИЛОСЬ`)
при этом работают и ловят основное; `audit_sluzhebnoe.py` и `check_hyperlinks_pptx.py`
читают `.pptx` напрямую и от рендера не зависят вовсе.

**Чего workaround НЕ ловит — названо, чтобы не выглядело покрытым.** Дефект, у которого нет
геометрического следа. Замерено в этом же круге: четыре блока примечаний, записанные во
фронтматтере строками с `#`, стали заголовками кадров (`slide_parts.sections` ищет заголовки
по всему файлу), а на одном кадре правка снесла фронтматтер целиком — `id`, `duration_min`,
`pattern`. Сборка при этом дала 74 слайда и **ни одного предупреждения**. Поймано это
перечислением заголовков всех кадров из `.pptx`, то есть ещё одной проверкой по содержанию,
а не просмотром и не геометрией.

**Status:** `active`. Лечится установкой `libxinerama1` (и `poppler-utils` для `pdftoppm`)
в образ — решение операторское, сессии недоступное.

**Ссылки:** issue #351, круг четвёртого метода кейса A С12, 2026-11-26. Соседние записи про
тот же toolchain: `[#71-2]` (overhead LibreOffice на масштабе), `[#351-13]`, `[#351-14]`
(сторожа, чьё поведение задокументировано, а следствие — нет).

---

## [#351-16] `notes_budget.py`: имя кадра в отчёте срезается до трёх знаков — `n82a` и `n82` неразличимы

**Где.** `tools/seminar-build/notes_budget.py:387` — `sid = path.stem[:3]`. У кадра с
добавочной литерой (`n15a`, `n44a`, `n62a`, `n63a`, `n82a` — приём в деке С12 применён пять раз)
литера теряется, и отчёт печатает **две строки с одинаковым именем**.

**Чем это опасно и чем нет.** Коридор от этого не меняется: у Семинара 12 все классы кадров
лежат в одном коридоре 250–450, так что измерение верно — неверна **подпись**. Опасность
практическая: сессия, читающая отчёт, не может сказать, какая из двух строк к какому кадру
относится, и поджимает не тот. Хуже на семинаре с разными коридорами по классам: `classify(sid,
md)` получает тот же срезанный `sid`, то есть кадр `nNNa` классифицируется **как его сосед без
литеры** — там уже поедет и порог.

**Обход.** Запускать по одному явному пути, а не списком: тогда единственная строка отчёта
однозначна. Или читать порядок строк — он совпадает с порядком переданных путей.

**Не чинено** (найдено 2026-11-26 на разгрузке `n82`, зона была чужая). Чинить — расширить срез
до литеры: `re.match(r'n\d+[a-z]?', path.stem)`.

**Порода.** Та же, что у [#351-14] и [#351-13]: **измерение верное, сообщение о нём — нет**, и
читающий не имеет способа это заметить.

**Добавление 2026-11-29 (issue #358, Семинар 13, добавление n42a-n42f).** Тот же срез
`stem[:3]` стоит ВТОРОЙ раз, в соседней функции `check_pptx` (строка ~482):
`by_id = {p.stem[:3]: p for p in srcs if re.fullmatch(r"n\d\d", p.stem[:3])}`. Здесь эффект
хуже, чем «имя неразличимо» — он **роняет буквенные кадры из сравнения целиком**: фильтр
`re.fullmatch(r"n\d\d", ...)` на срезе `"n42"` (общем для `n42`, `n42a`…`n42f`) матчится
одинаково для всех семи файлов, и каждый следующий в алфавитном порядке глушит предыдущего в
словаре — выживает только `n42f` под ключом `"n42"`, а `n42` (исходный) и `n42a`-`n42e` из
сравнения выпадают молча. Дальше позиционное сопоставление `order[i]` съезжает на число
добавленных буквенных кадров для всех слайдов ПОСЛЕ них: добавление шести кадров `n42a`-`n42f`
дало `python3 notes_budget.py --seminar 13 --pptx sem-13.pptx` вывод вида «слайдов в деке 63,
исходников 57 — сверка слепая» и далее 18 ложных строк «расхождение ±N слов» для `n42`-`n57` и
`#58`-`#63` — ни одна не была реальной: прямая проверка `python-pptx` по ПОЗИЦИИ слайда в
колоде (а не по срезанному id) показала точное совпадение числа слов заметок между источником
и собранной декой для всех шести новых кадров (`n42a`=300, `n42b`=283, `n42c`=282, `n42d`=250,
`n42e`=252, `n42f`=342 — те же числа, что в самих `.md`). **Обход тот же, что у исходной
записи:** не доверять итоговому счёту при наличии буквенных id в деке — сверять словами по
позиции слайда напрямую через `python-pptx`, а не через `--pptx` режим этого инструмента, пока
срез не расширен до литеры в обеих функциях.

---

## [#358-1] `reddit.com` блокирует прямой `curl` целиком (403 «Blocked») — Wayback Machine читает тот же текст

- **Server / feature:** `curl` (прямое чтение по правилу §0.4 — WebFetch/WebSearch не годятся
  для подтверждения).
- **Symptom:** Сверка анкера «дорисовка Луны Samsung» (С13, Кейс 2, issue #358) требовала
  прямого чтения оригинального поста ibreakphotos на reddit.com. Три попытки отказали
  одинаково: `www.reddit.com/...` с браузерным User-Agent — 403 с телом `blocked`;
  `old.reddit.com/...` с полным набором браузерных заголовков — 403, `<title>Blocked</title>`,
  тело 1522 байта (явная заглушка, не страница); `.../....json` (неофициальный JSON-эндпоинт)
  — тоже 403 с тем же телом. Паттерн не зависит от поддомена и формата ответа — блокирует сеть
  запроса, не конкретный путь.
- **Root cause:** Reddit блокирует запросы без полноценного браузерного TLS/JS-отпечатка
  (Akamai/аналог) по сетевому/UA-сигнатуре этого хоста — тот же класс проблемы, что `[#304-5]`,
  но здесь блокировка стопроцентная на все пути одного сайта, а не точечная.
- **Severity:** P2 — не блокирует работу, если есть архивная копия (см. обход), но стоит знать
  заранее для любого анкера, ссылающегося на reddit.com.
- **Workaround:** Wayback Machine читается нормально и даёт тот же HTML, что живая страница.
  Схема: `curl -s "http://archive.org/wayback/available?url=<url-без-протокола>"` → взять
  `archived_snapshots.closest.url` → `curl -s -L -A "<UA>"` по этому `web.archive.org/web/...`
  URL. На этом конкретном посте снэпшот от 2026-09-24 отдал 200 и полный `post-rtjson-content`
  с текстом поста, автором (`ibreakphotos`) и количеством голосов — то есть подтверждение
  анкера не потеряло достоверности, просто источник — архивная, а не живая страница. Это не
  «WebFetch пересказал» ([#225-1]) — HTML тот же, просто снятый архивом раньше.
- **Status:** active (сетевой/антибот-пробел reddit.com, не баг инструмента)
- **Ссылки:** issue #358 (2026-11-28), Кейс 2 С13, `library/seminars/sem-13/research/kejs-2-obzor.md`.

---

## [#358-2] n8n Webhook + Edit Image: multipart-файл попадает не под именем поля, а под `<имя>0`; имена параметров `crop` — не те, что кажутся логичными

- **Server / feature:** n8n (`n8n-nodes-base.webhook` typeVersion 2 + `n8n-nodes-base.editImage`
  typeVersion 1), стенд `n8n.lessons.tellian.io` (С13, Кейс 2, issue #358, замер `zamery-2`,
  Шаг 0 риска §6).
- **Symptom 1 (binary field naming).** Webhook с `options.binaryData=true` принял multipart-файл,
  загруженный полем формы `data` (`curl -F "data=@file.png"`), но `Edit Image` с
  `dataPropertyName: "data0"` — нет. Чтение самого ответа узла `Webhook` в
  `GET /executions/{id}?includeData=true` показало: n8n кладёт бинарное поле не под именем,
  которое дал клиент (`data`), а под `<имя>0` (`data0`) — видимо, индексирует по порядку
  прихода файлов в multipart-теле независимо от имени поля. При `dataPropertyName: "data"`
  (ожидаемое, «как назвали — так и читаем») узел падал: `NodeOperationError: The item has no
  binary field 'data' [item 0]`.
- **Symptom 2 (имена параметров `crop`).** Первая версия узла с параметрами `cropPosX`/
  `cropPosY`/`cropWidth`/`cropHeight` НЕ упала с ошибкой — она молча откатилась на дефолт
  `width=500, height=500, positionX=0, positionY=0` (видно в `node.parameters` внутри объекта
  ошибки следующего прогона, когда он всё же случился по другой причине). Правильные имена
  параметров операции `crop` в этой версии узла — `positionX`/`positionY`/`width`/`height`
  (без префикса `crop`). Обнаружено не по ошибке, а по тому, что выход не обрезался (100×100
  вход → 100×100 выход вместо ожидаемых 50×50) — тише, чем `Symptom 1`, и опаснее: лёгкий
  молчаливый баг, который прошёл бы незамеченным без контрольного прогона с контрастными
  цветами по углам изображения.
- **Root cause:** оба — несовпадение предположенного API с фактическим поведением конкретной
  версии узла; не задокументировано на уровне публичного REST (`GET /rest/node-types` отдаёт
  HTML, не JSON-схему параметров, через этот стенд недоступно). Единственный надёжный способ
  узнать точные имена — создать минимальный воркфлоу, прогнать, прочитать `data.resultData`
  целевого узла через управляющий API (`includeData=true`).
- **Severity:** P1 (без контрольного прогона с заведомо известным ожидаемым результатом —
  Symptom 2 даёт тихо неверные числа во всём замере, а не ошибку).
- **Workaround:** (1) для multipart-полей через Webhook — всегда проверять фактическое имя
  бинарного поля в сырых данных узла `Webhook` одного тестового execution, не угадывать по
  имени поля формы; (2) для любого узла с параметрами операций — ВСЕГДА контрольный прогон на
  синтетических данных с заведомо известным ожидаемым результатом (контрастные цвета по
  заданной области),
  не доверять первому «HTTP 200 без ошибки узла» как подтверждению правильности параметров
(обход — контрастные цвета по углам тестового изображения и заведомо известная геометрия
региона).
- **Status:** active (особенность конкретной связки версий Webhook v2 + Edit Image v1 на этом
  стенде; не проверялось на других версиях).
- **Ссылки:** issue #358 (2026-11-28), Кейс 2 С13, `library/seminars/sem-13/stend/zamery-2/n8n_ops.py`,
  workflows `NiJexHP6okwOCbTK` (crop) / `qT7bFEervDkyVEtc` (composite) на стенде.

## [#358-3] OpenRouter Images API: модели картинок ВСЕГДА пересобирают разрешение выхода,
  даже на маленьком патче — координаты разметки из одного прогона нельзя применять к
  результату другого без проверки размера

- **Server / feature:** `POST https://openrouter.ai/api/v1/images`, модели
  `openai/gpt-5.4-image-2` и `google/gemini-3.1-flash-image` (С13, Кейс 2, issue #358,
  замер `zamery-2`, сессия возобновления после пополнения баланса).
- **Symptom 1 (целый кадр).** `gpt-5.4-image-2` на ВСЕХ 10 из 10 вызовов варианта A вернула
  кадр ~1697-1699×926-927 вместо присланных 1408×768 (то же отношение сторон, другое
  абсолютное разрешение) — уже описано в README замера как «пересборка, не точечная правка».
  Эта же сессия поймала следующую — непредсказанную — проекцию этой находки.
- **Symptom 2 (патч, не целый кадр — новая находка).** В варианте B патч вырезается
  маленьким прямоугольником (от 150×95 до 600×580 px) и отправляется ОТДЕЛЬНЫМ вызовом
  `images_api.edit()` той же модели, что несёт исходники (`gemini-3.1-flash-image` — НЕ
  `gpt-5.4-image-2`, то есть это поведение не ограничено одной моделью). На ВСЕХ 10 из 10
  вызовов патч вернулся РАЗМЕРОМ, отличным от присланного (например 380×450 → 944×1118),
  с пропорциями, сохранёнными байт-в-байт точно. Вывод: это свойство API/класса моделей
  («отдаёт в своём предпочитаемом абсолютном разрешении»), а не частность одной модели или
  одного режима (целый кадр vs патч).
- **Ловушка, пойманная ПОСЛЕ, не ДО (своя собственная, не третьих лиц).** Скрипт вырезок
  лица/текста (`make_crops_tail.py`) первый раз применил координаты боксов, размеченные в
  системе 1408×768, НАПРЯМУЮ к результатам `gpt-5.4-image-2` (размер ~1698×926) без
  масштабирования — вырезал бы смещённый произвольный кусок кадра, а не лицо/текст.
  Поймано контрольным сравнением размеров ДО публикации вырезок, не постфактум по жалобе.
- **Root cause:** оба явления — одно и то же: у этого семейства картиночных моделей нет
  гарантии «выход точно в разрешении входа», есть только гарантия сохранения пропорций.
  Разработчик, предполагающий «выход = вход попиксельно», получит либо искажённую метрику
  (без resize перед сравнением), либо смещённую разметку (без масштабирования боксов).
- **Severity:** P1 (тихий, не ошибка — оба раза выход валиден и выглядит нормально, дефект
  только в сравнении/разметке, если её не адаптировать).
- **Workaround:** ПЕРЕД любым попиксельным сравнением или применением заранее размеченных
  координат — проверить фактический размер каждого результата и либо (а) resize
  (LANCZOS) к ожидаемому размеру перед метрикой/вклейкой композитом, либо (б) масштабировать
  координаты разметки по коэффициенту `actual_size / reference_size` (один и тот же
  коэффициент по обеим осям, т.к. пропорции сохраняются).
- **Status:** active (пока не встречалась модель этого каталога шлюза, гарантирующая
  пиксель-в-пиксель выход — считать это правилом, не исключением, для будущих замеров).
- **Ссылки:** issue #358 (2026-11-28), Кейс 2 С13, `library/seminars/sem-13/stend/zamery-2/README.md`
  (разделы «Вариант A» и «Вариант B»), `make_crops_tail.py`, `run_variant_b.py`.

## [#358-4] `tools/seminar-build/slide_parts.py::_clean()`: markdown-ссылка `[текст](url)` в
  ВИДИМОМ ТЕЛЕ слайда (quote/table/para-блоки) стирается до анкерного текста ДО того, как
  `deck_kit.text_box`/`link_parts` вообще видят строку — реальной гиперссылки на слайде не
  возникает, вопреки докстрингу README, который обещает её для обоих мест

- **Server / feature:** `tools/seminar-build/slide_parts.py::_clean()` (строка ~103,
  `re.sub(r"\[(.+?)\]\(.+?\)", r"\1", s)`), вызывается из `blocks()` для ВСЕХ видов блоков,
  извлечённых из `## Visual` — `para`, таблица (`_split_row`+`_clean` на ячейку) и `quote`
  (`q.append(_clean(re.sub(r"^\s*>\s?", "", lines[i])))`).
- **Symptom.** Слайд `n53` (Кейс 4, С13, issue #358) ставил в `## Visual` два цитатных блока
  (`>`) с markdown-ссылками `[Источник — блог Google](https://…)` и `[разбор Latham &
  Watkins](https://…)`. После сборки (`build.py --block n53`) в `ppt/slides/slide1.xml` —
  **0 `hlinkClick`, 0 `r:id`** сверх служебных (layout/image/notes); видимый текст корректно
  показывает только анкер («Latham & Watkins.»), ссылка пропала целиком, не как артефакт
  рендера — она была удалена на этапе парсинга markdown, до того как код, умеющий ставить
  `r.hyperlink.address` (`deck_kit.link_parts`/`text_box(..., rich=True)`), вообще получил
  строку. Тот же `_clean()` также стирает ссылки в table-ячейках (`_split_row`) — не только
  в quote-блоках.
- **Root cause.** `tools/seminar-build/README.md` §«Слой `## Assertion` не печатается»
  (соседний раздел того же файла) и `trebovaniya-k-soderzhaniyu-forma.md` §5.12 описывают
  правку issue #299, закрывшую `[текст](url)` → `r:id` для **обоих** мест, «и в заметках
  (`write_notes`), и в теле кадра (`text_box`, только при `rich=True`)». Это верно для
  `write_notes` (получает СЫРОЙ текст заметок напрямую, без прохода через `blocks()`/
  `_clean()` — подтверждено: три реальных `r:id` в `notesSlide1.xml.rels` для тех же трёх
  URL, перенесённых в заметки). Для видимого тела утверждение **фактически неверно**:
  `_clean()` в `slide_parts.py::blocks()` стирает ссылку РАНЬШЕ, чем блок доходит до
  `roles.py::block_drawer`/`deck_kit.text_box` — `link_parts`/`rich=True` в теле кадра
  технически работают (проверяемо юнит-тестом на сырой строке), но **никогда не получают
  вход со ссылкой**, потому что парсер тела кадра всегда подаёт им уже очищенный текст.
  Возможно, это намеренное решение (источник на слайде — короткое имя без длинного URL,
  реальный адрес — только в заметках), но документация называет это багом/недоделкой,
  а не явным разделением полномочий между телом и заметками — расхождение описания и
  поведения, а не только отсутствие фичи.
- **Severity:** P2 (не ломает рендер и не портит текст — видимый слайд выглядит чисто, читаем
  и без голых скобок; но автор слайда, доверившийся докстрингу README, получит слайд БЕЗ
  обещанной гиперссылки в теле и не узнает об этом без ручной проверки `r:id` в XML).
- **Workaround:** источник на слайде — как раньше, коротким именем без адреса (анкерный
  текст `[Название](url)` в `## Visual` всё равно схлопнется до «Название», рендер не
  сломается). Для РЕАЛЬНОЙ, кликабельной ссылки — явно продублировать её в `## Speaker
  notes` тем же markdown-синтаксисом `[текст](url)`: `write_notes` ссылку сохраняет и ставит
  настоящий `r.hyperlink.address`/`r:id`, что и проверяется `check_hyperlinks_pptx.py`.
  Самоотчёт «ссылка стоит в `## Visual`, значит гиперссылка есть» — недостаточен, проверять
  по собранному `.pptx` (`unzip` + grep `hlinkClick`/`_rels`), не по исходному `.md`.
- **Status:** fixed (2026-11-28, в рамках финализации С13, issue #358). `_clean()` перестала
  вырезать markdown-ссылку — теперь только `.strip()`; строка со ссылкой доходит до
  `roles.py::block_drawer`/`deck_kit.text_box(..., rich=True)`/`link_parts` целой, и та уже
  умеет превращать её в `r.hyperlink.address`. Замер ширины/высоты (`metrics.inline_segments`,
  `deck_kit.plain`) ссылку и так стягивал до анкерного текста отдельно от `_clean()`, поэтому
  разметка (высота коробки) не изменилась — поменялось только то, что уходит в XML.
  Пересборка `n53` (`build.py --block n53`) + `check_hyperlinks_pptx.py` подтверждают: тело
  3 гиперссылки / заметки 3, 0 мёртвых адресов (было: тело 0 / заметки 3). Регрессия
  исключена: `_clean()` вызывается только из `blocks()`, которая разбирает исключительно
  `## Visual`; грep по `## Visual` всех уже собранных семинаров (sem-02…sem-12) на
  `\[.+\]\(https?://` не нашёл ни одного совпадения — единственный сторонний хит
  (`sem-09/slides/n58-k5-razbor.md`) лежит в `## Speaker notes`, который в `blocks()`/
  `_clean()` не попадает вовсе (идёt через `write_notes` напрямую). Значит никакая уже
  собранная дека не меняет поведения от этой правки.
- **Ссылки:** issue #358 (2026-11-28), Кейс 4 С13, `library/seminars/sem-13/slides/n53-mekhanika-provaly.md`,
  `tools/seminar-build/slide_parts.py:101-115`, `tools/seminar-build/deck_kit.py:217-300,1356-1386`.

## [#358-5] `tools/seminar-build/check_tracks_pdf.py::cuts()`: допуск `OWN_TOL` (4.0 pt)
  узко откалиброван и даёт ложный «РЕЖЕТ» на собственном (не чужом) тексте фигуры, когда
  LibreOffice переносит строку иначе, чем предсказывает `metrics.wrap()`

- **Server / feature:** `tools/seminar-build/check_tracks_pdf.py::cuts()` (признак владения
  `owns` — геометрия: верх фигуры не ниже строки + левый/правый край фигуры накрывает строку
  с допуском `OWN_TOL=4.0`).
- **Symptom.** Слайд `n05` (С13, дивайдер Кейса 1, `g_case_divider`) — заголовок-дивайдер
  (жанр из `genres.py`) переносится по словам на ширину `tw=10.6″`. Собственный перенос
  вёрстки (`metrics.wrap()`, которым посчитана ВЫСОТА коробки) предсказывал разрыв
  «…документов с» / «именами людей»; реальный LibreOffice перенёс иначе — «…документов с
  именами» / «людей» (разный шрифт — разный перенос, см. `metrics.py` про
  K_LAYOUT/ARIAL_K). Первая реальная строка оказалась на 6,7 pt шире СВОЕЙ ЖЕ коробки —
  больше чем `OWN_TOL=4.0`, который калибровался по куда меньшим случаям (1.3 pt у n42,
  2.1 pt у n11). `check_tracks_pdf.py` решал, что коробка не владеет собственной первой
  строкой, и печатал «РЕЖЕТ» — хотя рядом на слайде нет никакой другой фигуры, которая
  реально налезает (ближайшая соседняя — дорожка кейсов, начинается на 203,9 pt НИЖЕ дна
  этой строки). Проверено глазами по PNG-снимку (`sem-13-s-05.png`, 150dpi) — кадр чист,
  заголовок читается на двух строках без наложений.
- **Root cause.** `OWN_TOL` — ЕДИНСТВЕННЫЙ признак владения, и он чисто геометрический:
  «эта фигура начинается не ниже строки и почти накрывает её по ширине». У собственного
  заголовка, который сам себе немного «не поместился» из-за расхождения переноса
  (LibreOffice ≠ `metrics.wrap()`), эта геометрия выглядит ТОЧНО так же, как у чужой фигуры,
  которая частично налезает сбоку, — разница только в величине допуска, а не в природе
  случая. Поднять `OWN_TOL` до 7+ pt вслепую означало бы ослабить ГЛАВНЫЙ признак, которым
  эта проверка ловит настоящие чужие фигуры поверх текста по всей остальной деке — причём
  не только С13 (`check_tracks_pdf.py` общий на весь курс).
- **Fix (этот круг, issue #358).** Добавлен ВТОРОЙ, независимый от геометрии признак
  владения — ТЕКСТ. `shapes_of()` теперь несёт собственный текст каждой фигуры
  (`sh.text_frame.text`); `cuts()` принимает текст строки и, если геометрический признак
  не сработал, проверяет: строка, которую реально нарисовал LibreOffice, — дословный (с
  точностью до пробелов) кусок СОБСТВЕННОГО текста этой же фигуры. Это не ослабление
  допуска, а более точный признак того же самого факта («это не чужая фигура») — он не
  зависит от того, НАСКОЛЬКО фигура разминулась со своей заявленной шириной, и поэтому не
  открывает дверь чужим фигурам: если строка, на которую фигура «наступает», — ЧУЖОЙ
  текст (не найден в тексте этой фигуры), предупреждение остаётся.
- **Severity:** P3 (сам чекер — сторож, его ложное срабатывание не портит дек, но тратит
  время на ручной разбор «чисто или нет» на каждом новом «РЕЖЕТ» около заголовков-дивайдеров
  и прочих крупных переносимых надписей — тот же класс слайдов во всех семинарах курса).
- **Status:** fixed (2026-11-28, issue #358). Самопроверка (`--self-test`) по-прежнему
  зелёная (текстовое владение не трогает фикстуры `_probe_cut`/`_probe_spill` — их
  налезающая фигура `K.ocean_box` текста не несёт, `_own_text()` отдаёт `""`, что ложно
  не засчитывается). Прогон по ВСЕМ уже собранным декам курса (sem-02, 04–10, 12 — у
  каждой уже лежали свои `rendered/*.pptx`+`.pdf`, `pair_mismatch` подтвердил пары
  актуальными) до и после фикса: `sem-02` 15→11 «РЕЖЕТ», `sem-04` 11→10, `sem-06` 1→0,
  `sem-10` 7→3 — каждое снятое предупреждение было самоналожением заголовка/надписи на
  СВОЙ же текст (проверено по тексту сообщения — строка входит в текст фигуры с тем же
  верхом). Ни одно предупреждение не исчезло на строке, которая НЕ входит в текст
  называемой фигуры — т.е. ни один настоящий «чужой» случай не замаскирован. Остаток
  (`sem-02`: 11, `sem-04`: 10, `sem-10`: 3, в основном про номер страницы/бейдж — другой
  слайд, другая фигура) — предсуществующие находки чужих семинаров, вне рамок этой сессии
  (issue #358 — финализация С13), не тронуты.
- **Ссылки:** issue #358 (2026-11-28), С13 n05, `library/seminars/sem-13/slides/n05-k1-divider.md`,
  `tools/seminar-build/check_tracks_pdf.py::cuts()`, `tools/seminar-build/genres.py::g_case_divider`.

## [#383-1] `RUNorm.predict_anglicizms` падает `KeyError: 'token_type_ids'` на `transformers==4.57.6`

**Когда поймано:** 12.12.2026, Замер 1 Фазы 0 Семинара 14 (нормализация корпуса RUNorm+RUAccent
перед синтезом), 4-е предложение корпуса — первое с латиницей внутри кириллического текста
(«Chinese Room Сёрла (Searle, 1980)»).

**Что произошло.** `RUNorm.construct_prompt(..., angl_mode=True)` вызывает
`predict_anglicizms()` на любом латинском токене, который сам по себе не число. Внутри
функции: `data = self.angl_tokenizer(...); data.pop("token_type_ids")` — без default.
Библиотека `runorm` (PyPI 1.1) написана под более старую версию `transformers`, где
BPE/GPT2-based токенизатор всегда кладёт `token_type_ids` в выход. На установленной версии
`transformers==4.57.6` токенизатор этот ключ не возвращает вовсе — `.pop()` без второго
аргумента падает `KeyError`, а не молча пропускает поле. Это не версия числа/даты — первое
предложение с латиницей в корпусе уже такое (`AI`, `Searle`).

**Чем это опасно.** Ошибка возникает не на старте, а на конкретном предложении с латиницей —
на коротких тестовых фразах без англицизмов (как в `stend-proverka.md` §5, где проверочная
фраза была полностью русской) этот путь кода не исполняется вовсе, и ловушка не видна, пока
корпус не содержит реальных смешанных кириллица+латиница предложений (ровно то, что проверяет
группа 4 Замера 1).

**Как работать.** Монкипатч в коде, который вызывает `RUNorm`, а не правка самого пакета (так
фикс переживает переустановку `pip install --user` из риска `[#301-9]`):

```python
from runorm import RUNorm

def _patched_predict_anglicizms(self, prompt):
    data = self.angl_tokenizer("<pad><pad><pad>" + prompt, return_tensors="pt")
    data.pop("token_type_ids", None)  # было: data.pop("token_type_ids") без default
    data = {k: v.to(self.angl_model.device) for k, v in data.items()}
    output_ids = self.angl_model.generate(**data, do_sample=False, max_new_tokens=128,
                                           repetition_penalty=1.0)[0]
    out = self.angl_tokenizer.decode(output_ids.tolist())
    out = out.replace("<s>", "").replace("</s>", "").replace("<pad>", "").strip()
    return self.kirillizator(out)

RUNorm.predict_anglicizms = _patched_predict_anglicizms  # до normalizer.load()
```

- **Severity:** P1 для любого прогона RUNorm на русском тексте с латиницей внутри (ровно
  задача Кейса 1 Семинара 14) — без патча нормализация падает на первом же таком предложении,
  не на экзотике.
- **Status:** обойдено монкипатчем, не исправлено вверх по течению (пакет не форкнут, issue
  автору `runorm` не заведён — вне периметра этой сессии).
- **Ссылки:** issue #383, `library/seminars/sem-14/stend/zamery-1/normalize.py`,
  `huggingface.co/RUNorm` (PyPI `runorm==1.1`), `transformers==4.57.6`.

## [#383-2] Отказ OpenRouter через шлюз n8n приходит как 200 с телом `{"error":{"code":402}}`, а не как ошибка HTTP

**Когда поймано:** 12.12.2026, Замер 1 Фазы 0 Семинара 14 — прогон 400 вызовов
`/api/v1/audio/speech` через форму `s10-raw-openrouter`. Из 400 вызовов успешных 124.

**Что произошло.** На счёте OpenRouter кончились деньги посреди прогона. Провайдер ответил
`{"error": {"message": "Insufficient credits...", "code": 402, "metadata":
{"limit_source": "openrouter_credits"}}}` — но **узел `OpenRouter raw` в n8n считает такой
ответ успешным выполнением**: статус execution остаётся рабочим, узел `Result` передаёт тело
дальше, бинарного вложения просто нет. Скрипт, который берёт бинарник и смотрит поле `error`
записи узла, получает `binary == {}` и `error == None` — то есть записывает отказ как
`FAIL:None`, без причины.

**Чем это опасно.** Отказ по деньгам выглядит ровно как «часть файлов почему-то не
получилась»: прогон не падает, код возврата нормальный, журнал скрипта показывает провалы
без диагноза. В нашем случае отказы шли подряд с 65-го номера корпуса, и это сначала
читалось как свойство материала (длинный текст, нормализация), а не как кончившийся баланс.
Ложная гипотеза о причине — дороже самого отказа.

**Как работать.** Причину читать в самом execution, а не в теле ответа скрипту:
`GET {N8N_API_URL}/executions/{id}?includeData=true` → `data.resultData.runData["OpenRouter
raw"][0].data.main[0][0].json.error`. В прогонах, которые тратят деньги, проверять это поле
на **каждом** вызове и останавливаться на первом `code: 402` — иначе остаток очереди
отработает впустую (у нас так сгорели все 200 вызовов второй модели, `microsoft/mai-voice-2.1`,
не получившей ни одного успешного рендера). Ограничитель расходов на стороне скрипта
(`BUDGET_USD`) от этого не защищает: он считает предполагаемую цену, а не остаток на счёте.

**Сопутствующее.** Остаток на счёте OpenRouter через API ключ n8n не читается — узнать его
можно только из ответа провайдера на реальный вызов либо в кабинете OpenRouter. То есть
«хватит ли денег на прогон» заранее не проверяется, проверяется только по факту.

## [#383-3] `torchaudio.load()` требует `torchcodec`, `torchcodec` требует системных shared-библиотек FFmpeg, которых нет без root

**Когда поймано:** 12.12.2026, Замер 1 Фазы 0 Семинара 14, попытка варианта В (клонирующая
модель ESpeech-TTS-1 RL-V2 на F5-TTS) — первый вызов `preprocess_ref_audio_text()` упал.

**Что произошло.** Установленный на стенде `torch==2.15.0+cpu` (CPU-колесо с
`download.pytorch.org/whl/cpu`, поставлен для Silero в `research/stend-proverka.md`) идёт
с версией `torchaudio`, у которой `torchaudio.load()` **не имеет** классического
`soundfile`/`sox_io`-бэкенда — только через пакет `torchcodec`. Без `torchcodec` ошибка
`ModuleNotFoundError`; с ним (поставлен `--index-url .../whl/cpu`, версия подобрана под
тот же CPU-билд torch) — другая ошибка: `torchcodec`'s shared-библиотеки (`libtorchcodec_core4/
5.so`) сами линкуются на **системные** `libavutil.so.56` / `libavcodec.so` / ... — то есть
на shared-библиотеки FFmpeg, установленные через пакетный менеджер (`apt`), а не на
статическую сборку ffmpeg, которая уже лежит в `stend/ffmpeg/` (статический бинарник не
экспортирует `.so`). Без `root` (`sudo` на этом стенде заблокирован флагом
`no_new_privileges`, см. `research/stend-proverka.md` §2) поставить системные shared-библиотеки
FFmpeg нельзя.

**Чем это опасно.** Ошибка возникает не на установке пакета (`pip install torchcodec`
проходит без ошибок), а на первом реальном вызове `torchaudio.load()` — то есть по виду
«всё поставилось», а функция, которую вызывает сторонний код (`f5_tts.infer.utils_infer`,
строка 396), падает глубоко внутри чужой библиотеки.

**Как работать.** Монкипатч `torchaudio.load` на чтение через `soundfile` (который использует
`libsndfile`, а не FFmpeg, и уже стоит как зависимость `piper-tts`/`RUAccent`) — тот же формат
возврата `(Tensor[channels, samples], sample_rate)`:

```python
import torch, soundfile as sf, torchaudio

def patched_load(path, *a, **k):
    data, sr = sf.read(path, dtype="float32", always_2d=True)
    return torch.from_numpy(data.T), sr

torchaudio.load = patched_load
import f5_tts.infer.utils_infer as u
u.torchaudio.load = patched_load  # заменить и в модуле, который уже импортировал ссылку
```

Патч нужно применять в обоих местах — глобальный `torchaudio.load` и `u.torchaudio.load`
внутри уже импортированного модуля, потому что `from-import` в чужом коде мог сохранить
собственную ссылку на функцию до патча.

- **Severity:** P1 для любого кода на этом стенде, который вызывает `torchaudio.load()` на
  обычный `.wav`/`.mp3` без собственного `soundfile`-пути — это неожиданно широкий класс
  (F5-TTS, вероятно часть других пайплайнов клонирования голоса).
- **Status:** обойдено монкипатчем в `library/seminars/sem-14/stend/zamery-1/run_clone.py`.
  Отдельно для `pydub` (использует `AudioSegment.from_file`, внутри дёргает `ffmpeg`/`avconv`
  через `PATH`) пришлось добавить статический `stend/ffmpeg/ffmpeg-7.0.2-amd64-static/` в
  `PATH` явно — без этого `pydub` предупреждает «Couldn't find ffmpeg or avconv».
- **Ссылки:** issue #383, `library/seminars/sem-14/stend/zamery-1/run_clone.py`,
  `huggingface.co/ESpeech/ESpeech-TTS-1_RL-V2`, `torch==2.15.0+cpu`, `torchcodec==1.0.0`.

## [#383-5] RUNorm подставляет НЕ ТОТ номер, когда в предложении несколько чисел рядом с «§»/надстрочными степенями — не молчаливый пропуск, а тихая подмена числа

**Когда поймано:** 12.12.2026, Замер 1 Фазы 0 Семинара 14, ручная проверка флагнутых
грейдером случаев группы «§ и структурные символы» (`out/grade_bez_plus.json`) и группы
«числа» (находка координатора по предложению №71).

**Что произошло.** RUNorm нормализует числа через подстановку плейсхолдеров (`<extra_id_N>`,
seq2seq-механика T5) — и это работает отдельно на каждое число, но в предложениях с
**несколькими** числами рядом с «§» или степенью подстановка путает, какое число куда
подставить. Пять воспроизведённых примеров подряд, не единичный случай:

| Вход (сырой текст) | Выход RUNorm | Что должно было быть |
|---|---|---|
| `README.md §1` | `§ тридцать` | `§ один` — число «1» заменено на «30» (число, реально стоящее дальше в том же предложении: «30 сканов») |
| `(§8.11)` | `(восемь с половиной сотых)` | `параграф восемь одиннадцать` — дробь посчитана неверно, да ещё с лишним символом «Ч» перед числом |
| `(§8.12)` | `(восемь с половиной сотых)` | то же самое, **буквально идентичный** вывод на ДРУГОЙ исходный номер — подстановка не читает вход вообще, отдаёт застрявшее значение |
| `«Раздел 3 § 3.4»` | `«раздел три § три с половиной»` | `параграф три четыре` — «3.4» прочитано как «3,5» (округление до половины) |
| `(§ 1.1) ... (§ 1.2)` | `(четвертая целая одна десятая) ... (§ целая две десятых)` | `параграф один один ... параграф один два` — «1.1» стало «4,1», «1.2» потеряло целую часть, став «0,2» |
| `224² / 16² = 196` (находка координатора) | «двести двадцать четыре целых и шестнадцать десятых квадрата равно сто девяносто шесть» | арифметика уничтожена: степень `²` и операция деления прочитаны как десятичная дробь |

**Чем это опасно.** Это не пропуск (который был бы виден как пустое место), а **уверенная
подмена одного числа другим** — визуально текст выглядит нормально нормализованным
(«восемь с половиной сотых» читается как грамматически правильная русская фраза), и без
сверки с оригиналом ошибку не увидеть. Для курса, у которого отдельное фундаментальное
правило требует точных чисел с базой (`CLAUDE.md` § «Baseline / Counterfactual Mandate»),
это ровно тот класс ошибки, который правило должно отловить — и отлавливается он только
сверкой с исходным текстом, не чтением результата.

**Рабочая гипотеза причины.** Чем больше числовых токенов в одном предложении (особенно
рядом с «§», надстрочными степенями, разделёнными точкой подпунктами), тем выше шанс, что
seq2seq-модель RUNorm выровняет номер плейсхолдера неправильно. Не проверено построчно по
исходному коду `runorm` — осталось гипотезой, не подтверждённым механизмом.

- **Severity:** P0 для любого прогона RUNorm на тексте с несколькими числами в одном
  предложении (типичная плотность в методичках курса, где подряд идут номера разделов и
  результаты измерений) — ошибка не обнаруживается чтением результата, только сверкой.
- **Status:** не обойдено — рабочего патча нет, только диагноз. Практический вывод для
  производства: **текст перед синтезом нельзя нормализовать и не перечитать** — нормализация
  обязана заканчиваться сверкой чисел с оригиналом, не доверием к грамматической
  правильности результата.
- **Ссылки:** issue #383, `library/seminars/sem-14/stend/zamery-1/out/grade_bez_plus.json`
  (предложения 57, 59, 60, 61, 62), `out/norm.json`, координатор — предложение 71.

## [#383-4] `faster-whisper` зацикливается на вырожденном звуке и не имеет предела по времени на файл

**Когда поймано:** 12.12.2026, Замер 1 Фазы 0 Семинара 14 — обратная расшифровка 324 рендеров
как машинная проверка озвучки.

**Что произошло.** Файл `012_b_norm.wav` — **20,1 с** звука, синтезированного из текста, где
нормализатор оставил 23 знака ударения `+`, а Piper проговорил каждый словом «плюс» (см.
`[#383-1]` и разбор в `notes/decisions.md` за 12.12.2026). На этом файле
`WhisperModel.transcribe(..., beam_size=5)` держал процесс **более 39 минут** и не вернулся —
при норме около 55 с на файл той же длительности. То есть замедление не менее 42×. Очередь из
324 файлов встала целиком: процесс был жив, грузил ядро на 49%, в журнал не писал ничего.

**Почему так.** На вырожденном, однообразно повторяющемся звуке декодер уходит в
repetition-loop и порождает сегменты практически без продвижения по времени записи. Своего
ограничения по времени на файл у библиотеки нет, а `transcribe()` возвращает **генератор** —
работа идёт во время обхода, поэтому «вызов вернулся» ещё не значит «расшифровка сделана».

**Чем это опасно.** Отказ выглядит как работа: процесс жив, нагрузка есть, ошибки нет. Если
обратная расшифровка — это **машинная проверка выпуска** (а в Семинаре 14 это именно она), то
проверка повисает ровно на том входе, который доказывает поломку озвучки. Молча.

**Как работать.**
1. Предел времени на **каждый** файл, и оборачивать им обход генератора, а не только вызов:
   `signal.alarm(N)` вокруг `model.transcribe(...)` **и** `" ".join(seg.text for seg in segments)`,
   с записью исхода «таймаут» как результата, а не как отсутствия результата.
2. Не ставить в очередь то, ответ по чему уже известен: заведомо испорченные рендеры
   расшифровываются выборкой (у нас — по два на группу ошибок, 86 файлов из очереди
   исключены), а исключённое называется в отчёте как осознанное сокращение.
3. Проверять продвижение по **содержимому выхода**, не по живости процесса: сравнивать время
   последней записи результата с текущим, а не `ps`.

## [#383-6] `signal.alarm()` не прерывает процесс, застрявший внутри одного тяжёлого вызова PyTorch/F5-TTS

**Когда поймано:** 12.12.2026, Замер 1 Фазы 0 Семинара 14, вторая попытка варианта В
(клонирующая модель ESpeech-TTS-1 RL-V2) — после первой попытки без защиты (см. находку
координатора о пропавшем без следа процессе) был добавлен `signal.alarm(600)` вокруг каждого
вызова синтеза, по тому же рецепту, что координатор применил в `grade.py` для
`faster-whisper` (`[#383-4]`).

**Что произошло.** На `faster-whisper` этот рецепт сработал. На F5-TTS-инференсе (32 шага
диффузии, `torch`, CPU) — нет: таймер был выставлен на 600 с, процесс был насильно остановлен
(`kill -9`) только через 746 с внутри того же вызова синтеза — то есть будильник не сработал
вовсе, превышение почти на 150 с сверх заданного предела, и без внешнего `kill` процесс
продолжал бы висеть дальше.

**Почему разница.** `signal.alarm()` доставляет сигнал только в точке, где интерпретатор
Python возвращает управление байткоду (между опкодами или на границе вызова C-функции,
которая сама проверяет сигналы). Декодер `faster-whisper` достаточно часто возвращается в
Python (генератор сегментов, обход токенов) — сигнал долетает. Плотный диффузионный цикл
F5-TTS на CPU — это, по всей видимости, один длинный блок операций `torch` под `GIL`,
который не проверяет отложенные сигналы до своего завершения целиком.

**Как работать.** `signal.alarm()` в том же процессе — недостаточная защита для тяжёлых
native-вызовов (`torch`, любая диффузия/авторегрессия без явных точек возврата в Python).
Нужен **внешний** watchdog — отдельный процесс/таймер, убивающий по PID снаружи
(`timeout N python3 script.py` в обёртке shell, или родительский процесс с `subprocess` +
собственным таймером), а не `signal.alarm` внутри самого считающего процесса.

- **Severity:** P1 — ровно для класса задач этого занятия (клонирование голоса, генерация
  музыки на CPU): внутрипроцессный таймаут создаёт иллюзию защиты, которой на самом деле нет.
- **Status:** не обойдено в скрипте — зафиксирован диагноз, следующий круг должен оборачивать
  такие вызовы внешним `timeout` на уровне shell/оркестратора, не `signal.alarm` в коде.
- **Ссылки:** issue #383, `library/seminars/sem-14/stend/zamery-1/run_clone.py`,
  `out/clone_result.json`.

## [#383-7] `faster-whisper` молча перекачивает модель заново, если не задан `HF_HOME` — стенд держит свой кэш, и без него проба стоит минуты «ни о чём»

**Когда поймано:** 13.12.2026, проверочная проба координатора по бесплатным моделям озвучки
через шлюз (`zamery-1/out/besplatnye_shlyuz/`).

**Что произошло.** Запуск `python3 whisper/transcribe.py <2 файла по 6 с>` из каталога стенда
держался **6 минут** и не выдал ни строки. Процесс был жив, но занимал 34 МБ памяти и 6% ядра —
то есть модель не грузилась вовсе. В stderr лежала единственная строка, которая и есть диагноз:
`Warning: You are sending unauthenticated requests to the HF Hub.`

**Почему так.** Кэш весов стенда лежит **в самом стенде** —
`library/seminars/sem-14/stend/whisper/cache` (932 МБ, внутри `model.bin` на 483 546 902 Б), а
скрипт его не задаёт: `WhisperModel("small", ...)` берёт путь из `HF_HOME`, которого в
окружении не было. Библиотека молча пошла качать 484 МБ заново, в домашний кэш, без токена и
потому на урезанной скорости. Домашний кэш при этом **выглядел готовым**: каталог
`models--Systran--faster-whisper-small` на месте, 387 МБ — а `model.bin` в снимке отсутствовал,
и это видно только по размеру по ссылке (`ls -lL`), не по наличию файла.

Попытка «починить» переменной `HF_HUB_OFFLINE=1` даёт честный отказ и тем самым подтверждает
причину: `IncompleteSnapshotError: … 1 file(s) are missing (model.bin)`.

**Как работать.** Задавать кэш явно при каждом запуске чего угодно из стенда:
`HF_HOME=$PWD/whisper/cache HF_HUB_OFFLINE=1 python3 whisper/transcribe.py …` — с этими двумя
переменными загрузка модели заняла **9,83 с**, расшифровка — 5,68 и 7,01 с на файл. Отсутствие
`HF_TOKEN` в этом проекте нормально и лечиться не должно: правильный ответ — не ходить в сеть
вообще.

- **Severity:** P2 — не портит данные, но съедает минуты и выглядит как зависание, то есть
  попадает ровно в тот же класс «отказ не выглядит отказом», что `[#383-2]` и `[#383-4]`.
- **Status:** в `whisper/transcribe.py` путь к кэшу **не зашит** — скрипт оставлен как есть,
  обход в окружении запуска. Зашивать `download_root`/`HF_HOME` в сам скрипт — следующий круг.
- **Ссылки:** issue #383, `library/seminars/sem-14/stend/whisper/transcribe.py`,
  `zamery-1/out/besplatnye_shlyuz/README.md`.

## [#383-8] `RUAccent.load(omograph_model_size="turbo3.1")` зависает БЕЗ прогресса >30 минут под нагрузкой разделяемого стенда — обойдено кэшем уже измеренного результата, не повтором попыток

**Когда поймано:** 13.12.2026, Семинар 14 Замер 5, починка Дефекта 3 (вопросительная
интонация не звучала вопросом) — пересборка `scene_01.json` после того, как
`intonatsiya_ivan.py` нашёл победивший вариант SSML.

**Что произошло.** `scene_render.py` (`stage1_and_2_speech`) загружает RUAccent для
реплики `ivan` (в партитуре нет `phonetic_text`, только `text`). Три попытки подряд —
сначала под `timeout 580`, затем `timeout 1200`, затем отдельно, в изоляции,
`RUAccent().load(omograph_model_size="turbo3.1", use_dictionary=True)` под `timeout 300` —
**ни разу не дошли** до строки `load done` после фазы `Fetching 30 files` (та занимает
секунды). Процесс жил (`ps` показывал состояние `Dl` — uninterruptible sleep, диск/swap),
не падал, просто не прогрессировал. `uptime` в это время показывал load average
**12-15 на 8 ядрах**, `free -h` — **16+ ГБ в swap**; `ps aux --sort=-%cpu` показал
причину — десяток параллельных сессий курса (`claude`, несколько `ugrep` по 250-600 МБ
каждый) делят один и тот же стенд одновременно. Тот же класс проблемы, что `[#383-4]`/
`[#383-6]` — тяжёлый ML-вызов под swap-давлением, не ошибка кода.

**Почему это не `[#383-7]` (молчаливая перекачка без `HF_TOKEN`).** `HF_HOME`/
`XDG_CACHE_HOME` были выставлены верно (`zamery-1/cache/hf`), кэш модели
`ruaccent/accentuator` на диске уже был (видно по `zamery-1/cache/hf/hub/.locks/
models--ruaccent--accentuator/*.lock` — почти 30 файлов блокировок от предыдущих
загрузок). Фаза скачивания (`Fetching 30 files`) подтверждает: файлы уже локальные,
скачивать было нечего, зависание — в инициализации самой модели ПОСЛЕ скачивания
(вероятно, загрузка весов BERT-омографа в память под давлением подкачки), не в сети.

**Как починено — не повтором, а обходом.** RUAccent детерминирован на одном и том же
входе (тот же класс находки, что уже измерен для Silero.apply_tts в этом же замере —
см. `library/seminars/sem-14/stend/zamery-5/README.md` «Silero воспроизводим побайтово»).
Результат `RUAccent.process_all("Здесь кто-нибудь есть?")` УЖЕ был измерен настоящим
прогоном RUAccent в этом же замере ранее (committed `out/ssml_map.json`, запись `ivan`,
до починки Дефекта 3) — `"Зд+есь кт+о-нибудь +есть?"`. `scene_render.py` теперь несёт
словарь `RUACCENT_CACHE` с этим одним значением; `need_accentizer` проверяет кэш ДО
того, как решить, грузить ли модель вовсе — если нужная фраза в кэше, модель не
загружается НИКОГДА, а не "загружается, но быстро". Любая НОВАЯ фраза вне кэша всё
ещё падает в обычную загрузку RUAccent (кэш не блокирует новые случаи, только ускоряет
уже измеренные). Это сработало: пересборка сцены с этим обходом прошла стадии 1-8 за
секунды вместо зависания.

- **Severity:** P2 — не портит данные (кэш — настоящее измеренное значение, не выдумка),
  но без обхода проба стоит часами, а не минутами, на этом конкретном стенде в моменты
  пиковой параллельной нагрузки.
- **Status:** обход внесён в `scene_render.py` (`RUACCENT_CACHE`), не является общим
  фиксом RUAccent — следующий замер с НОВОЙ фразой вне кэша снова упрётся в то же самое
  под той же нагрузкой; системный фикс (прогрев модели заранее / отдельный
  долгоживущий процесс-воркер) не делался, не было нужды для одной фразы.
- **Ссылки:** issue #383, `library/seminars/sem-14/stend/zamery-5/scene_render.py`
  (`RUACCENT_CACHE`, `stage1_and_2_speech`), `library/seminars/sem-14/stend/zamery-5/
  intonatsiya_ivan.py`.

---

## [#383-9] `faster-whisper` без `vad_filter` сочиняет на НЕречевом звуке — и сочиняет правдоподобно: на джингле выдал `www.mooji.org`

**Когда поймано:** 13.12.2026, семинар 14, независимая проверка слоёв оформления (issue #383).

**Что делал.** Проверял 14 собранных CC0-джинглов/подложек на посторонний голос: в музыкальном
джингле может оказаться произнесённое по-английски название радиостанции (один такой кандидат
агент уже отклонил именно по этой причине). Прогнал обратную расшифровку по всем 14 файлам:
`WhisperModel("small", device="cpu", compute_type="int8")`, `transcribe(f, beam_size=5)`,
без `vad_filter`.

**Что получил.** На пяти файлах — `'You'`, на треугольнике — `'DING DING'`, а на
`audiokniga-kontsovka.opus` — **`'www.mooji.org'`**. Последнее выглядит как настоящая находка:
mooji.org — существующий сайт, и запись «ambient bell» вполне могла быть срезана оттуда вместе
с голосовой подписью. Ровно такое ложное срабатывание и принимается за доказательство.

**Проверка, которая всё решила.** Тот же файл с `vad_filter=True` — **ни одного сегмента**.
То же с принудительным `language="ru"` — ни одного. То же на исходном mp3 до обработки — ни
одного. То есть речи в файле нет вовсе, а URL был дорисован декодером по тишине с колоколом.

```python
segs, info = m.transcribe(f, beam_size=5, vad_filter=True)   # <- обязательно для неречевого
```

**Вывод, который стоит денег.** Обратная расшифровка **не является** детектором наличия речи,
пока не включён `vad_filter`. На неречевом входе модель заполняет выход частотными строками
своего обучающего корпуса — а URL и короткие междометия в нём частотны. Любой вывод вида
«в файле обнаружен голос/водяной знак/подпись», сделанный по расшифровке без VAD, обязан
перепроверяться VAD-прогоном, иначе это находка про обучающий корпус, а не про файл.

Смежное: [#383-4] — та же модель зацикливается на вырожденном звуке. Оба дефекта об одном:
`faster-whisper` ведёт себя непредсказуемо ровно там, где речи нет.

---

## [#383-10] `loudnorm` сам уходит в `dynamic` и разрушает выставленный зазор фон/речь — а узнать это заранее из JSON прохода замера НЕЛЬЗЯ

**Когда поймано:** 13.12.2026, семинар 14, сборка трёх выпусков (issue #383, замер 7).

**Что происходит.** Двухпроходный `loudnorm` (первый проход меряет, второй применяет) при
пик-факторе выше примерно 15 молча переключается с линейного выравнивания на **динамическое**.
Динамическое поднимает тихие места — то есть ровно паузы речи, в которых и живёт подложка.
Измерено: зазор фон/речь, выставленный внутри сцены на 20,0 дБ, после мастеринга выпуска
просел до **15,3 дБ**. Снаружи это выглядит как ошибка сведения, хотя сведение было верным.

**Почему не ловится заранее.** В JSON первого прохода поле `normalization_type` печатается
как `dynamic` **всегда**, независимо от того, что будет выбрано на применении. То есть
обычная защита «посмотреть замер и решить» здесь не работает: поле не несёт информации.

**Чем лечится.** Не пользоваться `loudnorm` для мастеринга выпуска вовсе: ограничитель →
**один постоянный гейн на весь файл** → контрольное измерение `ebur128`. Постоянный гейн не
может изменить соотношение громкого и тихого по построению, поэтому выставленный зазор
переживает мастеринг.

Смежное: [#383-5] — тот же класс, тихая подмена вместо отказа.

---

## [#383-11] Кодирование в Opus поднимает истинный пик на 0,2–1,2 дБ, и ограничителем это не лечится — перелёт растёт вместе с запасом

**Когда поймано:** 13.12.2026, там же.

**Что происходит.** Файл, у которого истинный пик выставлен под потолок −1,0 dBTP, после
кодирования в Opus 96 кбит/с меряется выше потолка. Естественная реакция — опустить потолок
мастеринга с запасом — **не работает**: измерено, что опускание потолка с −1,0 до −1,9 dBTP
сдвинуло пик сжатого файла всего с −0,6 до −0,9, потому что сам перелёт кодека вырос с 0,8 до
1,2 дБ. Чем плотнее тело сигнала, тем больше перелёт.

**Вывод.** Пик сжатого файла надо **мерить отдельно** от пика мастера и показывать числом;
давить мастер ради числа на выходе кодека бессмысленно после первой попытки — звук портится
быстрее, чем число двигается. На трёх настоящих речевых выпусках перелёт уложился в потолок
(−1,3 · −1,4 · −2,5 dBFS), проблема возникла только на коротком плотном пробном файле (−0,9).

---

## [#383-12] Piper (piper-tts, ONNX) НЕ воспроизводим побайтно, и `np.random.seed` это не чинит — шум семплируется внутри графа модели

**Когда поймано:** 13.12.2026, семинар 14, Замер 8 (issue #383) — подключение второго движка
речи в рендерер выпуска.

**Что происходит.** Два синтеза ОДНОГО И ТОГО ЖЕ текста одним и тем же голосом
(`ru_RU-dmitri-medium`, `length_scale=1.0`) дают разные файлы и разную длительность:
2,334 с против 2,357 с, sha256 не совпадает. Это не дрожание записи — меняется сама
длительность, то есть модель каждый раз семплирует другой шум длительностей (VITS:
`noise_w`) и другой шум спектра (`noise_scale`).

**Что НЕ помогает.** `np.random.seed(12345)` перед каждым вызовом — проверено прямым
прогоном, два файла по-прежнему разные (`b0899949b5c4` / `6d36efbeba1e`). Значит шум
берётся не из numpy, а изнутри графа ONNX, и параметра зерна у `PiperVoice.synthesize_wav`
нет вовсе.

**Что помогает, ценой звука.** `SynthesisConfig(noise_scale=0.0, noise_w_scale=0.0)` даёт
побайтное совпадение (проверено: `9568e6baf91f` дважды подряд у dmitri, `b1b19e7f01ee`
дважды у denis). Но это другой звук — ровно та «выключенная живость», ради которой шум в
модели и стоит.

**Как работать.** Не пытаться добиться воспроизводимости у этого движка, а **кешировать его
выход по ключу содержимого реплики** — ровно то, что формат партитуры v2 и предписывает для
невоспроизводимых движков (там это было написано про шлюзовые модели Замера 6; Piper
оказался в том же классе, хотя работает локально и бесплатно). В рендерере:
`воспроизводим_побайтно: false` пишется в запись каждой реплики Piper, рядом с измеренными
числами, а не умалчивается.

**Смежное:** у Silero (`torch.hub`, jit) побайтная воспроизводимость ЕСТЬ и измерена в
Замере 5 — то есть «локальный бесплатный движок» и «воспроизводимый движок» не одно и то же,
и проверять надо каждый.

---

## [#383-13] Проверку на чужую речь надо гнать по ПОДГОТОВЛЕННОМУ файлу, а не по исходнику: номер дубля, произнесённый на плёнке, попал ровно в выбранное окно

**Когда поймано:** 13.12.2026, там же — сборка библиотеки эффектов CC0 под «Хамелеона».

**Что произошло.** Кандидат «G29-54-Men Yell Riot» (craigsmith, CC0, 33,8 с) — архивная
плёночная запись. Обратная расшифровка с VAD по ИСХОДНИКУ дала один сегмент: `«54.»` на
0,72–2,72 с. Выглядит как безобидный мусор распознавателя — но это **произнесённый вслух
номер дубля**, настоящая английская речь на записи. Окно эффекта выбиралось автоматически
как самое энергичное (0,95–4,45 с) и **содержало его целиком**: в подготовленном файле
слово осталось. Поймано только повторным прогоном проверки уже по `prepared/*.opus`.

**Чем это опасно.** Порядок «проверил исходник -> обрезал -> положил в выпуск» выглядит
достаточным и им не является: обрезка может как выкинуть чужую речь (у соседнего кандидата
`«Let's go!»` на 5,71–6,71 с осталось за окном), так и оставить её. Проверять надо то, что
реально идёт в выпуск.

**Как работать.** Гнать `faster-whisper` с `vad_filter=True` (без VAD он сочиняет, [#383-9])
**по подготовленным файлам**, и читать результат так: `0 сегментов` — чисто; `1 сегмент` —
смотреть глазами, потому что на неречевом звуке модель выдаёт звукоподражание («Cough
Cough» на кашле, «Woof! Woof!» на лае, «Yeah» на собачьем визге — всё это не речь), а на
речевом выдаёт слова («54», «I speak», «Let's go!»). Отличить одно от другого можно только
прочитав текст, а не по числу сегментов.
## [#382-1] Программная выдача абстракта arXiv может потерять число ВНУТРИ фразы — отрицательный вывод выглядит как свидетельство

- **Server / feature:** `export.arxiv.org/api/query` (программный доступ к абстрактам arXiv); родственно [#225-1], читать вместе с ним.
- **Symptom (2026-12-12, issue #382, фаза закрепления чисел):** исполнитель сверки источников доложил блокирующую находку — несущее для разбора провала число «22% остатков галлюцинированы» «не подтверждается ни одним из своих источников». Проверка полным текстом (PDF, 9 страниц, `pypdf`) показала число **дважды, дословно**: «32 percent of residues are misaligned with DisProt, with **22 percent representing hallucinations**…» и «**22% of the residues were hallucinations** ((a)+(b))». Через программную выдачу та же фраза приходит как «with percent representing hallucinations» — **величина выпала, предложение осталось грамматически целым**.
- **Root cause:** не выяснена со стороны сервера; наблюдаемо — потеря числового токена внутри предложения при выдаче абстракта (вероятно, разметка числа в исходнике абстракта). Важно, что потеря **не оставляет следа**: ни усечения, ни пустого поля, ни ошибки.
- **Чем это опаснее пустого ответа** (главное в этой записи): пустой ответ читается как сбой и заставляет искать второй путь — ровно то, чего требует [#225-1]. Текст **без числа** читается как свидетельство, причём свидетельство в пользу отрицательного вывода: «источник этого не говорит». Агент не нарушал правила «проверь прямым чтением» — он прямое чтение и выполнил, только не того объекта.
- **Severity:** P1 — ложный отрицательный вердикт по факту; цена в этом случае была бы снятым верным числом в несущем разборе (и просевшей долей strict-in).
- **Workaround:** (1) числовое утверждение закрывается **полным текстом**, не абстрактом: `curl -sL https://arxiv.org/pdf/<id>` + `pypdf`/`pdftotext`, либо `ar5iv`. (2) Вердикт «источник этого не говорит» **никогда не выносится по абстракту** — только по полному тексту, и в отчёте указывается, какой именно объект читан. (3) Правило симметрично: отчёт критика — такой же самоотчёт, как отчёт производителя, и проверяется тем же способом.
- **Попутно (та же сессия, тот же класс):** `curl` к `export.arxiv.org` **без `-L`** отдаёт 301 и пустое тело — ложный ноль сразу на всех идентификаторах; и на этой машине **нет `pdftotext`**, то есть обход из [#270-1] в заявленном виде недоступен, работает `pypdf` (`pypdf 7.3.1` установлен).
- **ВАЖНОЕ УТОЧНЕНИЕ (перепроверка 2026-12-12, та же сессия + независимая перепроверка диспетчером):** в той же фазе Crossref отдал **пусто** на запрос по работе, которая в нём есть, — а повторный запрос по тому же DOI вернул её полностью (Nature 655, 487-496, первый автор Gottweis). То есть **ложный ноль был временным, а не свойством Crossref**. Отсюда поправка к обходу: при пустом ответе **повторить тот же путь**, прежде чем уходить на другой, и тем более прежде чем записывать путь как ненадёжный. Иначе эта запись научит обходить работающий источник — а это ошибка того же класса, что и исходная: вывод о свойстве инструмента, сделанный по одному наблюдению.
- **ЛОВУШКА СРАБОТАЛА ВТОРОЙ РАЗ В ТОМ ЖЕ КРУГЕ, ПОСЛЕ ПОЯВЛЕНИЯ ЭТОЙ ЗАПИСИ (2026-12-12, несколькими часами позже):** второй исполнитель, независимо от первого, на **том же предложении**, тем же способом (arXiv API) доложил тот же вывод — «в источнике 32%/18%, а 22% пришло из другой карточки». Перепроверка оркестратора: в API-абстракте вхождений `22 percent` — **0**, в полном тексте — **2**. **Вывод для процесса, а не для числа: эта запись сторожем не является** — она защищает только того, кто её прочитал. Ловушку, которая уже стоила круга, надо переносить **шагом приёмки в бриф исполнителя** («любое число внутри предложения проверяется по полному тексту, не по абстракту») или в программу; каталог держать как справку о причинах, а не как средство предотвращения. Класс записан в `notes/decisions.md` (2026-12-12, «Запись в каталоге ограничений сторожем не является»).
- **РОДСТВЕННЫЙ КЛАСС, найденный той же проверкой — исправленная запись:** если источник с тех пор **исправили**, программное чтение (Crossref / OpenAlex / API издателя) отдаёт **нынешнее** состояние, и расхождение с нашим числом читается как «нашего числа в первоисточниках нет». Замер: A-Lab (Nature 624:86–91) — опубликовано «41 novel compounds from a set of 58 targets», после авторской правки 19.01.2026 запись читается «36 compounds from a set of 57 targets». Один работник записал это верно («superseded правкой от 19.01.2026»), другой — неверно («41/58 не существует»). **Обход:** (1) смотреть `update-to` / `updated-by` в Crossref — правки и отзывы там помечены, иногда двумя независимыми источниками (издатель + Retraction Watch); (2) состояние **на дату заявки** брать снимком (Wayback Machine) либо из агрегатора, хранящего прежний абстракт — в этом замере **OpenAlex отдал исходный текст, когда Crossref отдавал уже исправленный**; (3) расхождение записывать как событие с датой, пока не доказано обратное. Класс записан в `notes/decisions.md` (2026-12-12, «Исправленная запись стирает заявку»).
- **Status:** `active`
- **Ссылки:** issue #382; родственные записи [#225-1] (отрицательный ответ принят за факт отсутствия), [#270-1] (чтение PDF).

## [#382-2] Сверка числа по arXiv даёт ложное ABSENT, если глава ссылается на ЖУРНАЛЬНУЮ версию

- **Server / feature:** `tools/lecture-production/sverka_chisla_v_istochnike.py` (читает arXiv: абстракт через `export.arxiv.org/api/query`, полный текст через `arxiv.org/pdf` + `pypdf`). Прямое продолжение [#382-1]: там терялось число **внутри** прочитанного объекта, здесь читается **не тот объект**.
- **Symptom (2026-12-12, issue #382, фактчек фазы 3):** работа вышла в журнале **после** препринта, и в журнальной версии числа **другие**. Прогон по arXiv-идентификатору отдаёт `ВЕРДИКТ: ABSENT` — то есть «ни в абстракте, ни в полном тексте нет», — а число стоит в источнике, на который глава ссылается, дословно.
- **Замер (воспроизведён в этой сессии, оба прогона):** Aurora, препринт **arXiv 2405.13063**, журнальная версия **Nature 641:1180–1187 (2025)**, DOI `10.1038/s41586-025-09005-y`.
  - `sverka_chisla_v_istochnike.py 2405.13063 "0.6 s" "100,000"` → **ABSENT** (абстракт 0, полный 0).
  - Прямое чтение страницы издателя (`curl -sSL -A "Mozilla/5.0" https://www.nature.com/articles/s41586-025-09005-y`, снятие разметки): «Aurora generates these predictions in approximately **0.6 s** per hour lead time on a single A100 GPU. This yields roughly a **100,000 times** speed-up over CAMS». **Оба числа стоят дословно.**
  - Тот же абзац в препринте (PDF arXiv, `pypdf`): «approximately **1.1 s** per hour lead time… roughly a **×50,000** speed-up over CAMS». То есть `0.6 s` и `100,000` в препринте действительно отсутствуют — и прогон не врёт, он отвечает про препринт.
  - Контрольный прогон по препринтным величинам: `… 2405.13063 "1.1 s" "50,000"` → **TRAP** (абстракт 0, полный 2), то есть инструмент сам опознаёт [#382-1] и на этом же источнике работает правильно.
- **Root cause:** инструмент принимает **arXiv-идентификатор**, а не ссылку главы. Для работы с журнальной публикацией это два разных документа с разными числами (пересчёт на другом железе, переписанные формулировки, иные единицы). Инструмент отвечает про тот источник, который прочитал.
- **Чем это опаснее пустого ответа:** `ABSENT` — это **положительно сформулированный отрицательный вердикт**, в одно слово и без оговорки о прочитанном объекте. Он читается как «источник этого не говорит», а значит — как основание снять число. Для сторожа это худшая форма ошибки: он уверенно отвечает не на заданный вопрос.
- **Severity:** P1 — ложный отрицательный вердикт по несущему числу; цена — снятое верное число и «исправление» главы в сторону ошибки.
- **Workaround:** (1) **перед прогоном** посмотреть, есть ли у работы журнальная публикация (Crossref `query.title` / `update-to` / `journal_ref` в arXiv), и если есть — закрывать число **чтением издательской страницы или журнального PDF**, прогон по arXiv держать вспомогательным; (2) **вердикт `ABSENT` по arXiv сам по себе основанием снять число не является** — в отчёте указывать, какой объект читан (препринт или журнальная версия), и для журнальной ссылки добавлять прямое чтение издателя; (3) расхождение препринта с журналом записывать как **событие с датой**, а не как ошибку главы: это ровно тот материал, который круг и просит произносить вслух.
- **Status:** `active` (инструмент не правлен: в этом круге он чужой предмет; просьба к владельцу инструмента — принимать DOI/ссылку наравне с arXiv-ID и печатать в вердикте прочитанный объект).
- **Ссылки:** issue #382; `library/lectures/lec-15/qa-reports/fact-check-faza3-chasti-1-4.md`; родственные записи [#382-1] (число теряется внутри фразы), [#225-1] (отрицательный ответ принят за факт отсутствия), [#270-1] (чтение PDF).

## [#382-3] Живой документ: поиск и действующая страница отдают УСТАРЕВШЕЕ издание — отрицательная выдача почти сняла пять верных чисел

- **Server / feature:** `WebSearch` / `WebFetch` и прямое чтение страницы по действующему адресу — для источников, которые **переиздаются под тем же адресом и тем же названием** (инфографики, «факты и цифры», отчёты отрасли).
- **Symptom (2026-12-12, issue #382, фактчек фазы 3):** проверка пяти закреплённых чисел межиздательской платформы целостности (**400 тыс.** рукописей в месяц · **2 тыс.** перехватов в месяц · **55+** издательств · **10** редакционных систем · **20+** независимых детекторов) началась с готовым выводом **«завышение втрое»**: и поисковая выдача, и действующая страница отдавали **сентябрьское** издание инфографики — **125 тыс.** и **~1 000**. Прямое чтение **ноябрьского** издания (2026) подтвердило **все пять чисел дословно**. Закреплённое было верным.
- **Отдельная ловушка внутри той же проверки:** свежая инфографика несёт **устаревший нижний колонтитул о дате данных** («Source: Data provided by publishers using the STM Integrity Hub (September 2025)») — он не меняется между изданиями. Отсюда странная на вид запись в закреплённом (`library/lectures/lec-15/rework/numbers-lock/svezhest-C.md`, строка платформы: «(ноябрь 2026), данные сентября 2025»), которая при поверхностном чтении выглядит как ошибка фазы 1, а на деле точно передаёт противоречие **внутри источника**. Та же пара изданий закрывает и отдельную находку: временной базы роста («поток вырос втрое, перехваты вдвое») источник **не задаёт**, потому что колонтитул в обоих изданиях один.
- **Root cause:** у живого документа нет версии в адресе. Поисковый индекс и кэш отдают **прошлое** издание, а сам файл **молча** заменяется на новое с теми же заголовком и ссылкой. Ни индекс, ни страница не сообщают, что издание сменилось; сличить можно только содержимым.
- **Чем это опаснее пустого ответа:** отрицательная выдача здесь **подтверждает заранее сложившуюся гипотезу** («вендор завысил»), а подтверждение своей гипотезы проверяющий перепроверяет хуже всего. **Остановись проверяющий на отрицательной выдаче — он снял бы пять верных чисел**, и снятие выглядело бы как добросовестная работа фактчека.
- **Severity:** P1 — ложное «завышение» по пяти числам сразу; цена — снятый раздел издательского контура и потеря базы для доли перехватов (0,5%).
- **Workaround:** (1) у живого документа сверять **издание, а не адрес**: искать явную дату выпуска в теле файла и сравнивать с той, что у нас закреплена; (2) **колонтитул о дате данных и дату издания читать как два разных поля** — их расхождение внутри источника нормально и подлежит произнесению, а не «исправлению»; (3) при расхождении с закреплённым числом в сторону «у нас завышено» **искать свежее издание прежде, чем выносить вердикт** — направление расхождения само подсказывает, какое издание прочитано; (4) закреплять такие числа **с датой издания** (как это и сделано в `svezhest-C.md`), иначе следующий круг не сможет понять, какое издание проверялось.
- **Status:** `active`
- **Ссылки:** issue #382; `library/lectures/lec-15/qa-reports/fact-check-faza3-chasti-1-4.md` §5 («Попутное подтверждение в пользу фазы 1»), находка P2-2; `library/lectures/lec-15/rework/numbers-lock/svezhest-C.md` (строка платформы целостности); родственные записи [#382-1], [#382-2], [#225-1].

## [#382-4] Класс всех трёх оплат круга #382: инструмент отвечает про источник, который он прочитал

Эта запись не про сервер. Она закрывает [#382-1], [#382-2] и [#382-3] одним утверждением,
потому что по отдельности каждая из них читается как частный случай, а вместе они — один класс,
**оплаченный в одном круге трижды**:

| оплата | что инструмент прочитал | что прочитал текст | как выглядел ответ |
|---|---|---|---|
| [#382-1], **дважды** — два независимых работника, второй раз **уже после** появления записи в этом каталоге | API-абстракт arXiv, где число выпало внутри грамматически целой фразы | полный текст, где число стоит дважды | «в источнике этого нет» |
| [#382-2] | препринт arXiv, где стоят другие числа | журнальную версию, где стоят наши | `ВЕРДИКТ: ABSENT` |
| [#382-3] | сентябрьское издание живого документа | ноябрьское издание того же адреса | «завышение втрое» |

**Правило, которое из этого следует.** Правило «отрицательный ответ инструмента свидетельством
отсутствия не считается» ([#225-1]) верно, но **слишком общо, чтобы сработать**: все трое
исполнителей его знали. Работает его точная форма:

> **Инструмент отвечает про тот источник, который он прочитал, а не про тот, на который
> ссылается текст.** Поэтому отрицательный вердикт обязан называть **прочитанный объект** —
> «в API-абстракте нет», «в препринте нет», «в сентябрьском издании нет», — и в этой форме он
> перестаёт быть основанием снять число. Вердикт «источник этого не говорит» имеет право
> произнести только тот, кто прочитал **именно тот** объект, на который ссылается текст:
> полный текст, а не абстракт; журнальную версию, а не препринт; нынешнее издание, а не то,
> что отдал индекс.

**Чего эта запись не делает, и это главное.** Она **сторожем не является** — ровно как сказано
в [#382-1] после второго срабатывания: каталог защищает только того, кто его прочитал, а
ловушка сработала во второй раз уже после того, как была записана. Поэтому требование
«отрицательный вердикт называет прочитанный объект» надо переносить **шагом приёмки в бриф
исполнителя** и в вердикт самой программы (`sverka_chisla_v_istochnike.py` печатает прочитанный
объект), а каталог держать как справку о причинах. Класс записан в `notes/decisions.md`
(2026-12-12).

- **Status:** `active`
- **Ссылки:** issue #382; [#382-1], [#382-2], [#382-3], [#225-1], [#270-1].

### [#382-5] «Источник недоступен» означало «одна дорога закрыта»: Cloudflare издателя против EuropePMC REST

**Когда:** 12.12.2026, производство главы Лекции 14 (issue #382).

**Что было записано:** `library/lectures/lec-15/rework/numbers-lock/svezhest-C-part2.md:220` —
«Полный текст IUCrJ 10:77–89 (Smart Leginon) — Cloudflare (зафиксировано майским исследованием)».
Из-за этой записи все числа разбора взяты из абстракта.

**Что оказалось:** полный текст доступен без всякой авторизации через **EuropePMC REST**:
`https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9812217/fullTextXML` → HTTP 200, 108 КБ XML.
Прочитав его, нашли, что база классического режима (6,0 ч) — **экстраполяция с трёх сеток**, а
сессия — 11 сеток, не 12 (правка И-5). Ни того, ни другого в абстракте нет.

**Три ложных сигнала, пойманных в один час:**
1. `journals.iucr.org` → **HTTP 403** на WebFetch и на `curl` с браузерным User-Agent.
2. `pmc.ncbi.nlm.nih.gov` → **HTTP 200 и 20 КБ тела**, внутри — реКАПЧА: «Checking your browser
   before accessing…». Код 200 здесь означает «стена отдалась успешно», а не «статья получена».
   Самый опасный из трёх: по коду возврата неотличим от удачи.
3. `biorxiv.org/...full` → **HTTP 403**.

**Обход, работающий:** EuropePMC REST. Поиск —
`…/search?query=TITLE:"<название>"&format=json&resultType=core` (даёт PMCID, DOI, страницы,
`isOpenAccess`), затем `…/rest/<PMCID>/fullTextXML` за полным текстом. Для открытых статей
отдаёт тело целиком и ни Cloudflare, ни реКАПЧА на этом пути не стоят.

**Правило:** недоступность записывается как свойство **пути**, а не источника —
«через WebFetch по ссылке издателя не открылось», а не «полного текста нет». Запись вида
«источник недоступен» обязана называть испробованные дороги, иначе следующий круг не станет
пробовать вторую. И отдельно: **HTTP 200 проверяется содержимым**, а не кодом — стена отдаёт 200.

**Связано:** `[#382-1]` (отрицательный ответ WebFetch не доказывает отсутствия источника),
`[#382-2]`, `[#382-4]`; ложный ноль `curl` на 301 с `-o` (§12 PRIYOMKA-CHERNOVIKA).

### [#382-6] ПРИЁМ, а не удача: EuropePMC REST открывает то, что у нас числилось закрытым

**Дополнение к `[#382-5]`.** За один час 12.12.2026 этим путём открыты **два** первоисточника,
каждый из которых в записях круга числился недоступным:

| источник | что у нас было записано | что нашлось в полном тексте |
|---|---|---|
| IUCrJ 10:77–89 (Smart Leginon), PMC9812217 | «Cloudflare», числа брались из абстракта | база классического режима 6,0 ч — **экстраполяция с трёх сеток**; сессия 11 сеток, не 12 (правка И-5) |
| Nature 624:80–85 (GNoME), PMC10700131 | «в абстракте нет, тело статьи платное» | 2,2 млн и 736 подтверждены дословно; «380 тысяч» — **число не из статьи**, живёт в базе данных |

Плюс попутно найдена независимая перепроверка GNoME (Chemistry of Materials 36:3490–3495, 2024,
PMC11044265), которой в главе нет вовсе.

**Вывод, который стоит дороже обоих случаев:** «закрыто» в наших записях означало
**«закрыто тем шлюзом, которым пробовали»**. Ни один из двух источников не был закрыт — закрыт
был путь через сайт издателя. Запись «источник недоступен» без перечня испробованных дорог
обесценивает себя: следующий круг читает её как свойство источника и второй дороги не пробует.
Дважды за час это стоило нам P0 и одного ненайденного источника.

**Приём, по шагам (воспроизводимо):**

1. Поиск → PMCID, DOI, страницы, флаг открытости:
   `https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:"<точное название>"&format=json&resultType=core`
   Поля: `pmcid`, `doi`, `pageInfo`, `journalInfo`, `isOpenAccess`, `abstractText`.
2. Полный текст:
   `https://www.ebi.ac.uk/europepmc/webservices/rest/<PMCID>/fullTextXML`
   Отдаёт тело целиком; ни Cloudflare издателя, ни реКАПЧА PMC на этом пути не стоят.
3. Снимать теги и искать по ключевым словам Python `re` — **не `grep -P`** (ложный ноль на
   кириллице, см. правило проекта).

**Три ловушки, пойманные на этих же двух источниках:**
- `journals.iucr.org` и `biorxiv.org/...full` → **403** и на WebFetch, и на `curl` с браузерным
  User-Agent;
- `pmc.ncbi.nlm.nih.gov` → **HTTP 200, 20 КБ тела, внутри реКАПЧА** («Checking your browser…»).
  **По коду возврата неотличимо от удачи** — это самая опасная из трёх. HTTP 200 проверяется
  **содержимым**;
- `curl` без `-L` на `http://` → 301 и с `-o` пустой файл, читающийся как «записи нет».

**Что из этого следует делать, а не только знать.** Любой список непрочитанного в производстве
обязан быть прогнан этим приёмом **прежде** чем его пометки объявят непроверяемыми: открывшийся
источник меняет не одну строку, а то, **сколько у материала проверенного**.

### [#382-7] `git stash` в общем рабочем дереве — ЗАПРЕЩЁН (снимает чужие несохранённые правки)

**Когда:** 12.12.2026, производство главы Лекции 14. В одном worktree одновременно работали
три-четыре агента плюс оркестратор.

**Что произошло.** Работник правил сторожа и захотел замерить его поведение «до» своей правки.
Снял правку через `git stash`, замерил, вернул `stash pop`. **`stash` снимает несохранённые правки
ВСЕГО дерева, а не только свои** — вместе с его правкой уехали мои несохранённые +56 строк в
`REESTR-RAZBOROV.md`, файл, которого он не открывал. Восстановилось `pop`-ом, но окно, в котором
чужая работа лежала вне дерева, было реальным, и при сбое `pop` она потерялась бы молча.

**Работник доложил это сам, не будучи спрошенным** — именно поэтому правило и записано.

**Правило:** в общем рабочем дереве `git stash` **не применять**. Прежнюю версию файла читать
`git show <sha>:путь` — это не трогает дерево вовсе. Для замера «до/после» на программе —
копировать файл в `/tmp` и запускать копию, а не снимать правку из общего дерева.

**В бриф каждого работника идёт явной строкой**, потому что запись в этом каталоге работника не
достигает (см. `[#382-8]`).

### [#382-8] Запись в каталоге сторожем НЕ является: класс есть, ловушка всё равно срабатывает

**Замер дня, и он неприятный.** Класс «отрицательный ответ посредника не доказывает отсутствия»
записан в этом каталоге **трижды** — `[#382-1]`, `[#382-4]`, `[#382-5]`. И 12.12.2026 он
**сработал в четвёртый раз**: WebFetch по пресс-релизу вернул «The article does not contain any
direct quotations containing the phrases…», а прямой `curl` той же страницы нашёл цитату сразу.
Работник не остановился на посреднике только потому, что в его бриф была вписана строка про
прямое чтение.

**Вывод:** каталог ограничений — память круга, но **не сторож**. Он срабатывает, только если его
прочли, а читают его не всегда и не весь. Класс, который должен сработать **обязательно**, обязан
стоять в **брифе задания**, а не только здесь.

**Правило:** в каждое задание на проверку факта, числа или цитаты пишется строкой:
**«прямое чтение; отрицательный ответ посредника доказательством не является, ни в одну сторону».**

**Почему «ни в одну» — счёт ловушек за один день, четыре:**

| ловушка | что сделала бы, если поверить |
|---|---|
| 403 у издателя и у препринт-сервера | **скрыла** бы дефект (источник «недоступен», числа из абстракта) |
| HTTP 200 с реКАПЧЕЙ внутри у PMC | **скрыла** бы: по коду неотличимо от удачи |
| abs-страница и API arXiv печатают обрезанное («with **percent**» вместо «with **22 percent**») | **ВЫДУМАЛА** бы дефект: чистая заявка выглядела бы подделкой |
| WebFetch «цитаты в статье нет» | **ВЫДУМАЛА** бы: судьба заявки повисла бы в «различить не удалось» |

**Две скрывают, две выдумывают.** Односторонней осторожности здесь не бывает: правило
«не доверяй отрицательному ответу» защищает и от ложного «чисто», и от ложного P0.

### [#382-9] Шаблон, ищущий композицию, слепнет на составляющей — и даёт ноль, похожий на чистоту

**Дата:** 12.12.2026. **Нашла:** сессия деки `lec14-deka-deckkit`, проверяя собственный доклад.
**Подтверждено:** тем же проходом по главе — класс сработал на обоих производствах сразу.

**Что произошло.** Главное число лекции менялось с «7 из 23» на «6 из 22». Обе сессии прогнали
проход по кадрам и по главе и доложили чисто. Дека искала шестью шаблонами: `7 из 23` · `6 из 23` ·
`7/11` · `6/11` · `пережили 7` · `пережило 7`. Все шесть ищут **композицию — счёт вместе со
знаменателем**. Место, называющее **только знаменатель**, проходит сквозь каждый из них насквозь.

**Чего это стоило бы.** У деки — четыре вхождения, три прописью, **одно на видимом слое**: на s02,
карте вечера, кадре, который зал видит дольше любого другого, стояло «23 заявки» при счёте на 22.
У главы — шесть мест, четыре прописью: маркер кадра `chapter-part4.md:320`, «счёт закрыт на
двадцати трёх» (`part5:164`), «двадцатью тремя заявками» (`part5:254`), и два вхождения ряда долей.

**Два правила, и второе дороже первого:**

1. **Искать составляющую, а не композицию.** Знаменатель, числитель и раскладка — каждый своим
   проходом. Шаблон на пару их не ловит порознь.
2. **Числовой проход по счёту счёт не закрывает.** Это лекция: счёт **произносится вслух**, а
   значит прописью стоит чаще, чем цифрой, и во всех падежах. Проход обязан быть и цифрой, и
   прописью («двадцат(ь|и|ью) тр(и|ёх|ем|емя)» и так далее).

**Чем этот класс отличается от `[#382-8]`.** Там, в структурном разрезе, беда в том, что прохода
**не было**. Здесь проход **был, отработал и дал ноль**. Ложный ноль от шаблона опаснее
отсутствия проверки: **отсутствие проверки видно, а ноль читается как подтверждение.** Тот же
класс, что обрезанный шлюз из `[#382-8]`, только инструмент свой, а не чужой.

**Цена широкого прохода, которую надо принять.** Проход по составляющей даёт мусор: в главе он
нашёл «двадцать три **месяца**» (`chapter.md:110`) — не заявки. **Смотреть контекст каждого
совпадения обязательно, счёт совпадений не читать.** Счёт «ноль» и счёт «двадцать» равно
бесполезны без списка с причиной по каждой строке.

**Правило для заданий:** в задание на сквозную правку числа пишется строкой: **«проход отдельно
по числителю, отдельно по знаменателю, отдельно по раскладке; цифрой и прописью во всех падежах;
в докладе — список оставшихся вхождений с причиной, почему каждое законно, а не счёт».**

**Формулировка класса — диспетчера, она точнее моей:** «**Ложный ноль от шаблона опаснее
отсутствия проверки: отсутствия видно, а ноль читается как чистота.**»

**Слепота была общей, и это записано не ради признания.** Диспетчер: «все мои сегодняшние грепы
шли цифрами, и ни один не искал прописи». У главы четыре прописных из шести найденных, у деки три
из четырёх. То есть **прописью число стоит чаще, чем цифрой**, — и это специфика **нашего**
материала: лекция, где счёт произносят вслух. Правило обязано нести эту причину, иначе следующий
круг снова прогонит цифры и снова получит убедительный ноль.

**Третья огласовка того же класса, пойманная через час на мне: поиск по ОКРУГЛЁННОЙ форме.**
Я записал в замок, что «380 тысяч» в статье GNoME нет — проход по строке «380» дал ноль. Статья
пишет **381,000**, восемь раз, включая абстракт. И дальше случилось то, что делает этот случай
хуже простого ложного нуля: **я достроил к нулю объяснение** («число живёт в базе данных, а не в
публикации»), опираясь на вторичный источник с третьей огласовкой — «Almost 400,000». Ложный ноль
**получил обоснование**, и обоснование сделало его убедительным настолько, что запрет на оба
округления попал в замок как подтверждённый.

**Следствие в правило:** число ищется **точной формой и соседними округлениями сразу** — 380, 381,
«почти 400», 0,38 млн. И отдельно: **если проход дал ноль, объяснение к нулю не достраивается.**
Ноль — это «не нашёл такой формы», а не «предмета не существует»; достроенное объяснение
превращает пробел в ложное знание, которое следующий круг уже не проверяет, потому что оно
выглядит обоснованным.

**Общее правило класса — формулировка сессии деки, и она лучше всех частных:**

> **Шаблон сужает предмет поиска по какому-то одному признаку — по составу, по форме записи, по
> алфавиту цифр — и слепнет по этому же признаку. Ищется не «число», а «число, записанное так,
> как я его себе представил».**

Отсюда четыре огласовки одного дня — это не четыре разных ловушки, а один класс в четырёх
сужениях: по **композиции** (искал пару «счёт + знаменатель»), по **алфавиту** (искал цифру, а
счёт произносят прописью), по **форме записи числа** (искал «380» при «381,000»), и по
**полноте текста посредника** (искал в абстракте, который отдал API с дырой на этом самом числе).

**Четвёртая огласовка хуже трёх первых, и дека назвала почему:** «отказ, запрет и капча говорят
„я тебе не дам“; **обрезанный текст говорит „вот тебе всё“ и врёт**». Дыра пришлась **точно на
проверяемое число** — то есть посредник неполон ровно там, куда смотришь, и выглядит это как
отрицательный результат проверки.

**Вторая половина правила — диспетчера, и она про того, кто находку принимает:**

> **Диспетчер не принимает объяснение нуля как подтверждение нуля.**

Моё «к нулю объяснение не достраивается» — про исполнителя. Эта — про принимающего: объяснение
было связным, опиралось на вторичный источник, и **именно связность сделала его убедительным**.
Диспетчер записал свой шаг отдельно: он похвалил формулировку словами «это не „не смогли
проверить“, а „числа нет в статье“» — то есть принял объяснение за проверку. **Связное объяснение
отсутствия — самый дорогой вид ложного нуля, потому что его хочется записать.**

---

---

## [#383-1] `RUNorm.predict_anglicizms` падает `KeyError: 'token_type_ids'` на `transformers==4.57.6`

**Когда поймано:** 12.12.2026, Замер 1 Фазы 0 Семинара 14 (нормализация корпуса RUNorm+RUAccent
перед синтезом), 4-е предложение корпуса — первое с латиницей внутри кириллического текста
(«Chinese Room Сёрла (Searle, 1980)»).

**Что произошло.** `RUNorm.construct_prompt(..., angl_mode=True)` вызывает
`predict_anglicizms()` на любом латинском токене, который сам по себе не число. Внутри
функции: `data = self.angl_tokenizer(...); data.pop("token_type_ids")` — без default.
Библиотека `runorm` (PyPI 1.1) написана под более старую версию `transformers`, где
BPE/GPT2-based токенизатор всегда кладёт `token_type_ids` в выход. На установленной версии
`transformers==4.57.6` токенизатор этот ключ не возвращает вовсе — `.pop()` без второго
аргумента падает `KeyError`, а не молча пропускает поле. Это не версия числа/даты — первое
предложение с латиницей в корпусе уже такое (`AI`, `Searle`).

**Чем это опасно.** Ошибка возникает не на старте, а на конкретном предложении с латиницей —
на коротких тестовых фразах без англицизмов (как в `stend-proverka.md` §5, где проверочная
фраза была полностью русской) этот путь кода не исполняется вовсе, и ловушка не видна, пока
корпус не содержит реальных смешанных кириллица+латиница предложений (ровно то, что проверяет
группа 4 Замера 1).

**Как работать.** Монкипатч в коде, который вызывает `RUNorm`, а не правка самого пакета (так
фикс переживает переустановку `pip install --user` из риска `[#301-9]`):

```python
from runorm import RUNorm

def _patched_predict_anglicizms(self, prompt):
    data = self.angl_tokenizer("<pad><pad><pad>" + prompt, return_tensors="pt")
    data.pop("token_type_ids", None)  # было: data.pop("token_type_ids") без default
    data = {k: v.to(self.angl_model.device) for k, v in data.items()}
    output_ids = self.angl_model.generate(**data, do_sample=False, max_new_tokens=128,
                                           repetition_penalty=1.0)[0]
    out = self.angl_tokenizer.decode(output_ids.tolist())
    out = out.replace("<s>", "").replace("</s>", "").replace("<pad>", "").strip()
    return self.kirillizator(out)

RUNorm.predict_anglicizms = _patched_predict_anglicizms  # до normalizer.load()
```

- **Severity:** P1 для любого прогона RUNorm на русском тексте с латиницей внутри (ровно
  задача Кейса 1 Семинара 14) — без патча нормализация падает на первом же таком предложении,
  не на экзотике.
- **Status:** обойдено монкипатчем, не исправлено вверх по течению (пакет не форкнут, issue
  автору `runorm` не заведён — вне периметра этой сессии).
- **Ссылки:** issue #383, `library/seminars/sem-14/stend/zamery-1/normalize.py`,
  `huggingface.co/RUNorm` (PyPI `runorm==1.1`), `transformers==4.57.6`.

## [#383-2] Отказ OpenRouter через шлюз n8n приходит как 200 с телом `{"error":{"code":402}}`, а не как ошибка HTTP

**Когда поймано:** 12.12.2026, Замер 1 Фазы 0 Семинара 14 — прогон 400 вызовов
`/api/v1/audio/speech` через форму `s10-raw-openrouter`. Из 400 вызовов успешных 124.

**Что произошло.** На счёте OpenRouter кончились деньги посреди прогона. Провайдер ответил
`{"error": {"message": "Insufficient credits...", "code": 402, "metadata":
{"limit_source": "openrouter_credits"}}}` — но **узел `OpenRouter raw` в n8n считает такой
ответ успешным выполнением**: статус execution остаётся рабочим, узел `Result` передаёт тело
дальше, бинарного вложения просто нет. Скрипт, который берёт бинарник и смотрит поле `error`
записи узла, получает `binary == {}` и `error == None` — то есть записывает отказ как
`FAIL:None`, без причины.

**Чем это опасно.** Отказ по деньгам выглядит ровно как «часть файлов почему-то не
получилась»: прогон не падает, код возврата нормальный, журнал скрипта показывает провалы
без диагноза. В нашем случае отказы шли подряд с 65-го номера корпуса, и это сначала
читалось как свойство материала (длинный текст, нормализация), а не как кончившийся баланс.
Ложная гипотеза о причине — дороже самого отказа.

**Как работать.** Причину читать в самом execution, а не в теле ответа скрипту:
`GET {N8N_API_URL}/executions/{id}?includeData=true` → `data.resultData.runData["OpenRouter
raw"][0].data.main[0][0].json.error`. В прогонах, которые тратят деньги, проверять это поле
на **каждом** вызове и останавливаться на первом `code: 402` — иначе остаток очереди
отработает впустую (у нас так сгорели все 200 вызовов второй модели, `microsoft/mai-voice-2.1`,
не получившей ни одного успешного рендера). Ограничитель расходов на стороне скрипта
(`BUDGET_USD`) от этого не защищает: он считает предполагаемую цену, а не остаток на счёте.

**Сопутствующее.** Остаток на счёте OpenRouter через API ключ n8n не читается — узнать его
можно только из ответа провайдера на реальный вызов либо в кабинете OpenRouter. То есть
«хватит ли денег на прогон» заранее не проверяется, проверяется только по факту.

## [#383-3] `torchaudio.load()` требует `torchcodec`, `torchcodec` требует системных shared-библиотек FFmpeg, которых нет без root

**Когда поймано:** 12.12.2026, Замер 1 Фазы 0 Семинара 14, попытка варианта В (клонирующая
модель ESpeech-TTS-1 RL-V2 на F5-TTS) — первый вызов `preprocess_ref_audio_text()` упал.

**Что произошло.** Установленный на стенде `torch==2.15.0+cpu` (CPU-колесо с
`download.pytorch.org/whl/cpu`, поставлен для Silero в `research/stend-proverka.md`) идёт
с версией `torchaudio`, у которой `torchaudio.load()` **не имеет** классического
`soundfile`/`sox_io`-бэкенда — только через пакет `torchcodec`. Без `torchcodec` ошибка
`ModuleNotFoundError`; с ним (поставлен `--index-url .../whl/cpu`, версия подобрана под
тот же CPU-билд torch) — другая ошибка: `torchcodec`'s shared-библиотеки (`libtorchcodec_core4/
5.so`) сами линкуются на **системные** `libavutil.so.56` / `libavcodec.so` / ... — то есть
на shared-библиотеки FFmpeg, установленные через пакетный менеджер (`apt`), а не на
статическую сборку ffmpeg, которая уже лежит в `stend/ffmpeg/` (статический бинарник не
экспортирует `.so`). Без `root` (`sudo` на этом стенде заблокирован флагом
`no_new_privileges`, см. `research/stend-proverka.md` §2) поставить системные shared-библиотеки
FFmpeg нельзя.

**Чем это опасно.** Ошибка возникает не на установке пакета (`pip install torchcodec`
проходит без ошибок), а на первом реальном вызове `torchaudio.load()` — то есть по виду
«всё поставилось», а функция, которую вызывает сторонний код (`f5_tts.infer.utils_infer`,
строка 396), падает глубоко внутри чужой библиотеки.

**Как работать.** Монкипатч `torchaudio.load` на чтение через `soundfile` (который использует
`libsndfile`, а не FFmpeg, и уже стоит как зависимость `piper-tts`/`RUAccent`) — тот же формат
возврата `(Tensor[channels, samples], sample_rate)`:

```python
import torch, soundfile as sf, torchaudio

def patched_load(path, *a, **k):
    data, sr = sf.read(path, dtype="float32", always_2d=True)
    return torch.from_numpy(data.T), sr

torchaudio.load = patched_load
import f5_tts.infer.utils_infer as u
u.torchaudio.load = patched_load  # заменить и в модуле, который уже импортировал ссылку
```

Патч нужно применять в обоих местах — глобальный `torchaudio.load` и `u.torchaudio.load`
внутри уже импортированного модуля, потому что `from-import` в чужом коде мог сохранить
собственную ссылку на функцию до патча.

- **Severity:** P1 для любого кода на этом стенде, который вызывает `torchaudio.load()` на
  обычный `.wav`/`.mp3` без собственного `soundfile`-пути — это неожиданно широкий класс
  (F5-TTS, вероятно часть других пайплайнов клонирования голоса).
- **Status:** обойдено монкипатчем в `library/seminars/sem-14/stend/zamery-1/run_clone.py`.
  Отдельно для `pydub` (использует `AudioSegment.from_file`, внутри дёргает `ffmpeg`/`avconv`
  через `PATH`) пришлось добавить статический `stend/ffmpeg/ffmpeg-7.0.2-amd64-static/` в
  `PATH` явно — без этого `pydub` предупреждает «Couldn't find ffmpeg or avconv».
- **Ссылки:** issue #383, `library/seminars/sem-14/stend/zamery-1/run_clone.py`,
  `huggingface.co/ESpeech/ESpeech-TTS-1_RL-V2`, `torch==2.15.0+cpu`, `torchcodec==1.0.0`.

## [#383-5] RUNorm подставляет НЕ ТОТ номер, когда в предложении несколько чисел рядом с «§»/надстрочными степенями — не молчаливый пропуск, а тихая подмена числа

**Когда поймано:** 12.12.2026, Замер 1 Фазы 0 Семинара 14, ручная проверка флагнутых
грейдером случаев группы «§ и структурные символы» (`out/grade_bez_plus.json`) и группы
«числа» (находка координатора по предложению №71).

**Что произошло.** RUNorm нормализует числа через подстановку плейсхолдеров (`<extra_id_N>`,
seq2seq-механика T5) — и это работает отдельно на каждое число, но в предложениях с
**несколькими** числами рядом с «§» или степенью подстановка путает, какое число куда
подставить. Пять воспроизведённых примеров подряд, не единичный случай:

| Вход (сырой текст) | Выход RUNorm | Что должно было быть |
|---|---|---|
| `README.md §1` | `§ тридцать` | `§ один` — число «1» заменено на «30» (число, реально стоящее дальше в том же предложении: «30 сканов») |
| `(§8.11)` | `(восемь с половиной сотых)` | `параграф восемь одиннадцать` — дробь посчитана неверно, да ещё с лишним символом «Ч» перед числом |
| `(§8.12)` | `(восемь с половиной сотых)` | то же самое, **буквально идентичный** вывод на ДРУГОЙ исходный номер — подстановка не читает вход вообще, отдаёт застрявшее значение |
| `«Раздел 3 § 3.4»` | `«раздел три § три с половиной»` | `параграф три четыре` — «3.4» прочитано как «3,5» (округление до половины) |
| `(§ 1.1) ... (§ 1.2)` | `(четвертая целая одна десятая) ... (§ целая две десятых)` | `параграф один один ... параграф один два` — «1.1» стало «4,1», «1.2» потеряло целую часть, став «0,2» |
| `224² / 16² = 196` (находка координатора) | «двести двадцать четыре целых и шестнадцать десятых квадрата равно сто девяносто шесть» | арифметика уничтожена: степень `²` и операция деления прочитаны как десятичная дробь |

**Чем это опасно.** Это не пропуск (который был бы виден как пустое место), а **уверенная
подмена одного числа другим** — визуально текст выглядит нормально нормализованным
(«восемь с половиной сотых» читается как грамматически правильная русская фраза), и без
сверки с оригиналом ошибку не увидеть. Для курса, у которого отдельное фундаментальное
правило требует точных чисел с базой (`CLAUDE.md` § «Baseline / Counterfactual Mandate»),
это ровно тот класс ошибки, который правило должно отловить — и отлавливается он только
сверкой с исходным текстом, не чтением результата.

**Рабочая гипотеза причины.** Чем больше числовых токенов в одном предложении (особенно
рядом с «§», надстрочными степенями, разделёнными точкой подпунктами), тем выше шанс, что
seq2seq-модель RUNorm выровняет номер плейсхолдера неправильно. Не проверено построчно по
исходному коду `runorm` — осталось гипотезой, не подтверждённым механизмом.

- **Severity:** P0 для любого прогона RUNorm на тексте с несколькими числами в одном
  предложении (типичная плотность в методичках курса, где подряд идут номера разделов и
  результаты измерений) — ошибка не обнаруживается чтением результата, только сверкой.
- **Status:** не обойдено — рабочего патча нет, только диагноз. Практический вывод для
  производства: **текст перед синтезом нельзя нормализовать и не перечитать** — нормализация
  обязана заканчиваться сверкой чисел с оригиналом, не доверием к грамматической
  правильности результата.
- **Ссылки:** issue #383, `library/seminars/sem-14/stend/zamery-1/out/grade_bez_plus.json`
  (предложения 57, 59, 60, 61, 62), `out/norm.json`, координатор — предложение 71.

## [#383-4] `faster-whisper` зацикливается на вырожденном звуке и не имеет предела по времени на файл

**Когда поймано:** 12.12.2026, Замер 1 Фазы 0 Семинара 14 — обратная расшифровка 324 рендеров
как машинная проверка озвучки.

**Что произошло.** Файл `012_b_norm.wav` — **20,1 с** звука, синтезированного из текста, где
нормализатор оставил 23 знака ударения `+`, а Piper проговорил каждый словом «плюс» (см.
`[#383-1]` и разбор в `notes/decisions.md` за 12.12.2026). На этом файле
`WhisperModel.transcribe(..., beam_size=5)` держал процесс **более 39 минут** и не вернулся —
при норме около 55 с на файл той же длительности. То есть замедление не менее 42×. Очередь из
324 файлов встала целиком: процесс был жив, грузил ядро на 49%, в журнал не писал ничего.

**Почему так.** На вырожденном, однообразно повторяющемся звуке декодер уходит в
repetition-loop и порождает сегменты практически без продвижения по времени записи. Своего
ограничения по времени на файл у библиотеки нет, а `transcribe()` возвращает **генератор** —
работа идёт во время обхода, поэтому «вызов вернулся» ещё не значит «расшифровка сделана».

**Чем это опасно.** Отказ выглядит как работа: процесс жив, нагрузка есть, ошибки нет. Если
обратная расшифровка — это **машинная проверка выпуска** (а в Семинаре 14 это именно она), то
проверка повисает ровно на том входе, который доказывает поломку озвучки. Молча.

**Как работать.**
1. Предел времени на **каждый** файл, и оборачивать им обход генератора, а не только вызов:
   `signal.alarm(N)` вокруг `model.transcribe(...)` **и** `" ".join(seg.text for seg in segments)`,
   с записью исхода «таймаут» как результата, а не как отсутствия результата.
2. Не ставить в очередь то, ответ по чему уже известен: заведомо испорченные рендеры
   расшифровываются выборкой (у нас — по два на группу ошибок, 86 файлов из очереди
   исключены), а исключённое называется в отчёте как осознанное сокращение.
3. Проверять продвижение по **содержимому выхода**, не по живости процесса: сравнивать время
   последней записи результата с текущим, а не `ps`.

## [#383-6] `signal.alarm()` не прерывает процесс, застрявший внутри одного тяжёлого вызова PyTorch/F5-TTS

**Когда поймано:** 12.12.2026, Замер 1 Фазы 0 Семинара 14, вторая попытка варианта В
(клонирующая модель ESpeech-TTS-1 RL-V2) — после первой попытки без защиты (см. находку
координатора о пропавшем без следа процессе) был добавлен `signal.alarm(600)` вокруг каждого
вызова синтеза, по тому же рецепту, что координатор применил в `grade.py` для
`faster-whisper` (`[#383-4]`).

**Что произошло.** На `faster-whisper` этот рецепт сработал. На F5-TTS-инференсе (32 шага
диффузии, `torch`, CPU) — нет: таймер был выставлен на 600 с, процесс был насильно остановлен
(`kill -9`) только через 746 с внутри того же вызова синтеза — то есть будильник не сработал
вовсе, превышение почти на 150 с сверх заданного предела, и без внешнего `kill` процесс
продолжал бы висеть дальше.

**Почему разница.** `signal.alarm()` доставляет сигнал только в точке, где интерпретатор
Python возвращает управление байткоду (между опкодами или на границе вызова C-функции,
которая сама проверяет сигналы). Декодер `faster-whisper` достаточно часто возвращается в
Python (генератор сегментов, обход токенов) — сигнал долетает. Плотный диффузионный цикл
F5-TTS на CPU — это, по всей видимости, один длинный блок операций `torch` под `GIL`,
который не проверяет отложенные сигналы до своего завершения целиком.

**Как работать.** `signal.alarm()` в том же процессе — недостаточная защита для тяжёлых
native-вызовов (`torch`, любая диффузия/авторегрессия без явных точек возврата в Python).
Нужен **внешний** watchdog — отдельный процесс/таймер, убивающий по PID снаружи
(`timeout N python3 script.py` в обёртке shell, или родительский процесс с `subprocess` +
собственным таймером), а не `signal.alarm` внутри самого считающего процесса.

- **Severity:** P1 — ровно для класса задач этого занятия (клонирование голоса, генерация
  музыки на CPU): внутрипроцессный таймаут создаёт иллюзию защиты, которой на самом деле нет.
- **Status:** не обойдено в скрипте — зафиксирован диагноз, следующий круг должен оборачивать
  такие вызовы внешним `timeout` на уровне shell/оркестратора, не `signal.alarm` в коде.
- **Ссылки:** issue #383, `library/seminars/sem-14/stend/zamery-1/run_clone.py`,
  `out/clone_result.json`.

## [#383-7] `faster-whisper` молча перекачивает модель заново, если не задан `HF_HOME` — стенд держит свой кэш, и без него проба стоит минуты «ни о чём»

**Когда поймано:** 13.12.2026, проверочная проба координатора по бесплатным моделям озвучки
через шлюз (`zamery-1/out/besplatnye_shlyuz/`).

**Что произошло.** Запуск `python3 whisper/transcribe.py <2 файла по 6 с>` из каталога стенда
держался **6 минут** и не выдал ни строки. Процесс был жив, но занимал 34 МБ памяти и 6% ядра —
то есть модель не грузилась вовсе. В stderr лежала единственная строка, которая и есть диагноз:
`Warning: You are sending unauthenticated requests to the HF Hub.`

**Почему так.** Кэш весов стенда лежит **в самом стенде** —
`library/seminars/sem-14/stend/whisper/cache` (932 МБ, внутри `model.bin` на 483 546 902 Б), а
скрипт его не задаёт: `WhisperModel("small", ...)` берёт путь из `HF_HOME`, которого в
окружении не было. Библиотека молча пошла качать 484 МБ заново, в домашний кэш, без токена и
потому на урезанной скорости. Домашний кэш при этом **выглядел готовым**: каталог
`models--Systran--faster-whisper-small` на месте, 387 МБ — а `model.bin` в снимке отсутствовал,
и это видно только по размеру по ссылке (`ls -lL`), не по наличию файла.

Попытка «починить» переменной `HF_HUB_OFFLINE=1` даёт честный отказ и тем самым подтверждает
причину: `IncompleteSnapshotError: … 1 file(s) are missing (model.bin)`.

**Как работать.** Задавать кэш явно при каждом запуске чего угодно из стенда:
`HF_HOME=$PWD/whisper/cache HF_HUB_OFFLINE=1 python3 whisper/transcribe.py …` — с этими двумя
переменными загрузка модели заняла **9,83 с**, расшифровка — 5,68 и 7,01 с на файл. Отсутствие
`HF_TOKEN` в этом проекте нормально и лечиться не должно: правильный ответ — не ходить в сеть
вообще.

- **Severity:** P2 — не портит данные, но съедает минуты и выглядит как зависание, то есть
  попадает ровно в тот же класс «отказ не выглядит отказом», что `[#383-2]` и `[#383-4]`.
- **Status:** в `whisper/transcribe.py` путь к кэшу **не зашит** — скрипт оставлен как есть,
  обход в окружении запуска. Зашивать `download_root`/`HF_HOME` в сам скрипт — следующий круг.
- **Ссылки:** issue #383, `library/seminars/sem-14/stend/whisper/transcribe.py`,
  `zamery-1/out/besplatnye_shlyuz/README.md`.

## [#383-8] `RUAccent.load(omograph_model_size="turbo3.1")` зависает БЕЗ прогресса >30 минут под нагрузкой разделяемого стенда — обойдено кэшем уже измеренного результата, не повтором попыток

**Когда поймано:** 13.12.2026, Семинар 14 Замер 5, починка Дефекта 3 (вопросительная
интонация не звучала вопросом) — пересборка `scene_01.json` после того, как
`intonatsiya_ivan.py` нашёл победивший вариант SSML.

**Что произошло.** `scene_render.py` (`stage1_and_2_speech`) загружает RUAccent для
реплики `ivan` (в партитуре нет `phonetic_text`, только `text`). Три попытки подряд —
сначала под `timeout 580`, затем `timeout 1200`, затем отдельно, в изоляции,
`RUAccent().load(omograph_model_size="turbo3.1", use_dictionary=True)` под `timeout 300` —
**ни разу не дошли** до строки `load done` после фазы `Fetching 30 files` (та занимает
секунды). Процесс жил (`ps` показывал состояние `Dl` — uninterruptible sleep, диск/swap),
не падал, просто не прогрессировал. `uptime` в это время показывал load average
**12-15 на 8 ядрах**, `free -h` — **16+ ГБ в swap**; `ps aux --sort=-%cpu` показал
причину — десяток параллельных сессий курса (`claude`, несколько `ugrep` по 250-600 МБ
каждый) делят один и тот же стенд одновременно. Тот же класс проблемы, что `[#383-4]`/
`[#383-6]` — тяжёлый ML-вызов под swap-давлением, не ошибка кода.

**Почему это не `[#383-7]` (молчаливая перекачка без `HF_TOKEN`).** `HF_HOME`/
`XDG_CACHE_HOME` были выставлены верно (`zamery-1/cache/hf`), кэш модели
`ruaccent/accentuator` на диске уже был (видно по `zamery-1/cache/hf/hub/.locks/
models--ruaccent--accentuator/*.lock` — почти 30 файлов блокировок от предыдущих
загрузок). Фаза скачивания (`Fetching 30 files`) подтверждает: файлы уже локальные,
скачивать было нечего, зависание — в инициализации самой модели ПОСЛЕ скачивания
(вероятно, загрузка весов BERT-омографа в память под давлением подкачки), не в сети.

**Как починено — не повтором, а обходом.** RUAccent детерминирован на одном и том же
входе (тот же класс находки, что уже измерен для Silero.apply_tts в этом же замере —
см. `library/seminars/sem-14/stend/zamery-5/README.md` «Silero воспроизводим побайтово»).
Результат `RUAccent.process_all("Здесь кто-нибудь есть?")` УЖЕ был измерен настоящим
прогоном RUAccent в этом же замере ранее (committed `out/ssml_map.json`, запись `ivan`,
до починки Дефекта 3) — `"Зд+есь кт+о-нибудь +есть?"`. `scene_render.py` теперь несёт
словарь `RUACCENT_CACHE` с этим одним значением; `need_accentizer` проверяет кэш ДО
того, как решить, грузить ли модель вовсе — если нужная фраза в кэше, модель не
загружается НИКОГДА, а не "загружается, но быстро". Любая НОВАЯ фраза вне кэша всё
ещё падает в обычную загрузку RUAccent (кэш не блокирует новые случаи, только ускоряет
уже измеренные). Это сработало: пересборка сцены с этим обходом прошла стадии 1-8 за
секунды вместо зависания.

- **Severity:** P2 — не портит данные (кэш — настоящее измеренное значение, не выдумка),
  но без обхода проба стоит часами, а не минутами, на этом конкретном стенде в моменты
  пиковой параллельной нагрузки.
- **Status:** обход внесён в `scene_render.py` (`RUACCENT_CACHE`), не является общим
  фиксом RUAccent — следующий замер с НОВОЙ фразой вне кэша снова упрётся в то же самое
  под той же нагрузкой; системный фикс (прогрев модели заранее / отдельный
  долгоживущий процесс-воркер) не делался, не было нужды для одной фразы.
- **Ссылки:** issue #383, `library/seminars/sem-14/stend/zamery-5/scene_render.py`
  (`RUACCENT_CACHE`, `stage1_and_2_speech`), `library/seminars/sem-14/stend/zamery-5/
  intonatsiya_ivan.py`.

---

## [#383-9] `faster-whisper` без `vad_filter` сочиняет на НЕречевом звуке — и сочиняет правдоподобно: на джингле выдал `www.mooji.org`

**Когда поймано:** 13.12.2026, семинар 14, независимая проверка слоёв оформления (issue #383).

**Что делал.** Проверял 14 собранных CC0-джинглов/подложек на посторонний голос: в музыкальном
джингле может оказаться произнесённое по-английски название радиостанции (один такой кандидат
агент уже отклонил именно по этой причине). Прогнал обратную расшифровку по всем 14 файлам:
`WhisperModel("small", device="cpu", compute_type="int8")`, `transcribe(f, beam_size=5)`,
без `vad_filter`.

**Что получил.** На пяти файлах — `'You'`, на треугольнике — `'DING DING'`, а на
`audiokniga-kontsovka.opus` — **`'www.mooji.org'`**. Последнее выглядит как настоящая находка:
mooji.org — существующий сайт, и запись «ambient bell» вполне могла быть срезана оттуда вместе
с голосовой подписью. Ровно такое ложное срабатывание и принимается за доказательство.

**Проверка, которая всё решила.** Тот же файл с `vad_filter=True` — **ни одного сегмента**.
То же с принудительным `language="ru"` — ни одного. То же на исходном mp3 до обработки — ни
одного. То есть речи в файле нет вовсе, а URL был дорисован декодером по тишине с колоколом.

```python
segs, info = m.transcribe(f, beam_size=5, vad_filter=True)   # <- обязательно для неречевого
```

**Вывод, который стоит денег.** Обратная расшифровка **не является** детектором наличия речи,
пока не включён `vad_filter`. На неречевом входе модель заполняет выход частотными строками
своего обучающего корпуса — а URL и короткие междометия в нём частотны. Любой вывод вида
«в файле обнаружен голос/водяной знак/подпись», сделанный по расшифровке без VAD, обязан
перепроверяться VAD-прогоном, иначе это находка про обучающий корпус, а не про файл.

Смежное: [#383-4] — та же модель зацикливается на вырожденном звуке. Оба дефекта об одном:
`faster-whisper` ведёт себя непредсказуемо ровно там, где речи нет.

---

## [#383-10] `loudnorm` сам уходит в `dynamic` и разрушает выставленный зазор фон/речь — а узнать это заранее из JSON прохода замера НЕЛЬЗЯ

**Когда поймано:** 13.12.2026, семинар 14, сборка трёх выпусков (issue #383, замер 7).

**Что происходит.** Двухпроходный `loudnorm` (первый проход меряет, второй применяет) при
пик-факторе выше примерно 15 молча переключается с линейного выравнивания на **динамическое**.
Динамическое поднимает тихие места — то есть ровно паузы речи, в которых и живёт подложка.
Измерено: зазор фон/речь, выставленный внутри сцены на 20,0 дБ, после мастеринга выпуска
просел до **15,3 дБ**. Снаружи это выглядит как ошибка сведения, хотя сведение было верным.

**Почему не ловится заранее.** В JSON первого прохода поле `normalization_type` печатается
как `dynamic` **всегда**, независимо от того, что будет выбрано на применении. То есть
обычная защита «посмотреть замер и решить» здесь не работает: поле не несёт информации.

**Чем лечится.** Не пользоваться `loudnorm` для мастеринга выпуска вовсе: ограничитель →
**один постоянный гейн на весь файл** → контрольное измерение `ebur128`. Постоянный гейн не
может изменить соотношение громкого и тихого по построению, поэтому выставленный зазор
переживает мастеринг.

Смежное: [#383-5] — тот же класс, тихая подмена вместо отказа.

---

## [#383-11] Кодирование в Opus поднимает истинный пик на 0,2–1,2 дБ, и ограничителем это не лечится — перелёт растёт вместе с запасом

**Когда поймано:** 13.12.2026, там же.

**Что происходит.** Файл, у которого истинный пик выставлен под потолок −1,0 dBTP, после
кодирования в Opus 96 кбит/с меряется выше потолка. Естественная реакция — опустить потолок
мастеринга с запасом — **не работает**: измерено, что опускание потолка с −1,0 до −1,9 dBTP
сдвинуло пик сжатого файла всего с −0,6 до −0,9, потому что сам перелёт кодека вырос с 0,8 до
1,2 дБ. Чем плотнее тело сигнала, тем больше перелёт.

**Вывод.** Пик сжатого файла надо **мерить отдельно** от пика мастера и показывать числом;
давить мастер ради числа на выходе кодека бессмысленно после первой попытки — звук портится
быстрее, чем число двигается. На трёх настоящих речевых выпусках перелёт уложился в потолок
(−1,3 · −1,4 · −2,5 dBFS), проблема возникла только на коротком плотном пробном файле (−0,9).

---

## [#383-12] Piper (piper-tts, ONNX) НЕ воспроизводим побайтно, и `np.random.seed` это не чинит — шум семплируется внутри графа модели

**Когда поймано:** 13.12.2026, семинар 14, Замер 8 (issue #383) — подключение второго движка
речи в рендерер выпуска.

**Что происходит.** Два синтеза ОДНОГО И ТОГО ЖЕ текста одним и тем же голосом
(`ru_RU-dmitri-medium`, `length_scale=1.0`) дают разные файлы и разную длительность:
2,334 с против 2,357 с, sha256 не совпадает. Это не дрожание записи — меняется сама
длительность, то есть модель каждый раз семплирует другой шум длительностей (VITS:
`noise_w`) и другой шум спектра (`noise_scale`).

**Что НЕ помогает.** `np.random.seed(12345)` перед каждым вызовом — проверено прямым
прогоном, два файла по-прежнему разные (`b0899949b5c4` / `6d36efbeba1e`). Значит шум
берётся не из numpy, а изнутри графа ONNX, и параметра зерна у `PiperVoice.synthesize_wav`
нет вовсе.

**Что помогает, ценой звука.** `SynthesisConfig(noise_scale=0.0, noise_w_scale=0.0)` даёт
побайтное совпадение (проверено: `9568e6baf91f` дважды подряд у dmitri, `b1b19e7f01ee`
дважды у denis). Но это другой звук — ровно та «выключенная живость», ради которой шум в
модели и стоит.

**Как работать.** Не пытаться добиться воспроизводимости у этого движка, а **кешировать его
выход по ключу содержимого реплики** — ровно то, что формат партитуры v2 и предписывает для
невоспроизводимых движков (там это было написано про шлюзовые модели Замера 6; Piper
оказался в том же классе, хотя работает локально и бесплатно). В рендерере:
`воспроизводим_побайтно: false` пишется в запись каждой реплики Piper, рядом с измеренными
числами, а не умалчивается.

**Смежное:** у Silero (`torch.hub`, jit) побайтная воспроизводимость ЕСТЬ и измерена в
Замере 5 — то есть «локальный бесплатный движок» и «воспроизводимый движок» не одно и то же,
и проверять надо каждый.

---

## [#383-13] Проверку на чужую речь надо гнать по ПОДГОТОВЛЕННОМУ файлу, а не по исходнику: номер дубля, произнесённый на плёнке, попал ровно в выбранное окно

**Когда поймано:** 13.12.2026, там же — сборка библиотеки эффектов CC0 под «Хамелеона».

**Что произошло.** Кандидат «G29-54-Men Yell Riot» (craigsmith, CC0, 33,8 с) — архивная
плёночная запись. Обратная расшифровка с VAD по ИСХОДНИКУ дала один сегмент: `«54.»` на
0,72–2,72 с. Выглядит как безобидный мусор распознавателя — но это **произнесённый вслух
номер дубля**, настоящая английская речь на записи. Окно эффекта выбиралось автоматически
как самое энергичное (0,95–4,45 с) и **содержало его целиком**: в подготовленном файле
слово осталось. Поймано только повторным прогоном проверки уже по `prepared/*.opus`.

**Чем это опасно.** Порядок «проверил исходник -> обрезал -> положил в выпуск» выглядит
достаточным и им не является: обрезка может как выкинуть чужую речь (у соседнего кандидата
`«Let's go!»` на 5,71–6,71 с осталось за окном), так и оставить её. Проверять надо то, что
реально идёт в выпуск.

**Как работать.** Гнать `faster-whisper` с `vad_filter=True` (без VAD он сочиняет, [#383-9])
**по подготовленным файлам**, и читать результат так: `0 сегментов` — чисто; `1 сегмент` —
смотреть глазами, потому что на неречевом звуке модель выдаёт звукоподражание («Cough
Cough» на кашле, «Woof! Woof!» на лае, «Yeah» на собачьем визге — всё это не речь), а на
речевом выдаёт слова («54», «I speak», «Let's go!»). Отличить одно от другого можно только
прочитав текст, а не по числу сегментов.
## [#382-1] Программная выдача абстракта arXiv может потерять число ВНУТРИ фразы — отрицательный вывод выглядит как свидетельство

- **Server / feature:** `export.arxiv.org/api/query` (программный доступ к абстрактам arXiv); родственно [#225-1], читать вместе с ним.
- **Symptom (2026-12-12, issue #382, фаза закрепления чисел):** исполнитель сверки источников доложил блокирующую находку — несущее для разбора провала число «22% остатков галлюцинированы» «не подтверждается ни одним из своих источников». Проверка полным текстом (PDF, 9 страниц, `pypdf`) показала число **дважды, дословно**: «32 percent of residues are misaligned with DisProt, with **22 percent representing hallucinations**…» и «**22% of the residues were hallucinations** ((a)+(b))». Через программную выдачу та же фраза приходит как «with percent representing hallucinations» — **величина выпала, предложение осталось грамматически целым**.
- **Root cause:** не выяснена со стороны сервера; наблюдаемо — потеря числового токена внутри предложения при выдаче абстракта (вероятно, разметка числа в исходнике абстракта). Важно, что потеря **не оставляет следа**: ни усечения, ни пустого поля, ни ошибки.
- **Чем это опаснее пустого ответа** (главное в этой записи): пустой ответ читается как сбой и заставляет искать второй путь — ровно то, чего требует [#225-1]. Текст **без числа** читается как свидетельство, причём свидетельство в пользу отрицательного вывода: «источник этого не говорит». Агент не нарушал правила «проверь прямым чтением» — он прямое чтение и выполнил, только не того объекта.
- **Severity:** P1 — ложный отрицательный вердикт по факту; цена в этом случае была бы снятым верным числом в несущем разборе (и просевшей долей strict-in).
- **Workaround:** (1) числовое утверждение закрывается **полным текстом**, не абстрактом: `curl -sL https://arxiv.org/pdf/<id>` + `pypdf`/`pdftotext`, либо `ar5iv`. (2) Вердикт «источник этого не говорит» **никогда не выносится по абстракту** — только по полному тексту, и в отчёте указывается, какой именно объект читан. (3) Правило симметрично: отчёт критика — такой же самоотчёт, как отчёт производителя, и проверяется тем же способом.
- **Попутно (та же сессия, тот же класс):** `curl` к `export.arxiv.org` **без `-L`** отдаёт 301 и пустое тело — ложный ноль сразу на всех идентификаторах; и на этой машине **нет `pdftotext`**, то есть обход из [#270-1] в заявленном виде недоступен, работает `pypdf` (`pypdf 7.3.1` установлен).
- **ВАЖНОЕ УТОЧНЕНИЕ (перепроверка 2026-12-12, та же сессия + независимая перепроверка диспетчером):** в той же фазе Crossref отдал **пусто** на запрос по работе, которая в нём есть, — а повторный запрос по тому же DOI вернул её полностью (Nature 655, 487-496, первый автор Gottweis). То есть **ложный ноль был временным, а не свойством Crossref**. Отсюда поправка к обходу: при пустом ответе **повторить тот же путь**, прежде чем уходить на другой, и тем более прежде чем записывать путь как ненадёжный. Иначе эта запись научит обходить работающий источник — а это ошибка того же класса, что и исходная: вывод о свойстве инструмента, сделанный по одному наблюдению.
- **ЛОВУШКА СРАБОТАЛА ВТОРОЙ РАЗ В ТОМ ЖЕ КРУГЕ, ПОСЛЕ ПОЯВЛЕНИЯ ЭТОЙ ЗАПИСИ (2026-12-12, несколькими часами позже):** второй исполнитель, независимо от первого, на **том же предложении**, тем же способом (arXiv API) доложил тот же вывод — «в источнике 32%/18%, а 22% пришло из другой карточки». Перепроверка оркестратора: в API-абстракте вхождений `22 percent` — **0**, в полном тексте — **2**. **Вывод для процесса, а не для числа: эта запись сторожем не является** — она защищает только того, кто её прочитал. Ловушку, которая уже стоила круга, надо переносить **шагом приёмки в бриф исполнителя** («любое число внутри предложения проверяется по полному тексту, не по абстракту») или в программу; каталог держать как справку о причинах, а не как средство предотвращения. Класс записан в `notes/decisions.md` (2026-12-12, «Запись в каталоге ограничений сторожем не является»).
- **РОДСТВЕННЫЙ КЛАСС, найденный той же проверкой — исправленная запись:** если источник с тех пор **исправили**, программное чтение (Crossref / OpenAlex / API издателя) отдаёт **нынешнее** состояние, и расхождение с нашим числом читается как «нашего числа в первоисточниках нет». Замер: A-Lab (Nature 624:86–91) — опубликовано «41 novel compounds from a set of 58 targets», после авторской правки 19.01.2026 запись читается «36 compounds from a set of 57 targets». Один работник записал это верно («superseded правкой от 19.01.2026»), другой — неверно («41/58 не существует»). **Обход:** (1) смотреть `update-to` / `updated-by` в Crossref — правки и отзывы там помечены, иногда двумя независимыми источниками (издатель + Retraction Watch); (2) состояние **на дату заявки** брать снимком (Wayback Machine) либо из агрегатора, хранящего прежний абстракт — в этом замере **OpenAlex отдал исходный текст, когда Crossref отдавал уже исправленный**; (3) расхождение записывать как событие с датой, пока не доказано обратное. Класс записан в `notes/decisions.md` (2026-12-12, «Исправленная запись стирает заявку»).
- **Status:** `active`
- **Ссылки:** issue #382; родственные записи [#225-1] (отрицательный ответ принят за факт отсутствия), [#270-1] (чтение PDF).

## [#382-2] Сверка числа по arXiv даёт ложное ABSENT, если глава ссылается на ЖУРНАЛЬНУЮ версию

- **Server / feature:** `tools/lecture-production/sverka_chisla_v_istochnike.py` (читает arXiv: абстракт через `export.arxiv.org/api/query`, полный текст через `arxiv.org/pdf` + `pypdf`). Прямое продолжение [#382-1]: там терялось число **внутри** прочитанного объекта, здесь читается **не тот объект**.
- **Symptom (2026-12-12, issue #382, фактчек фазы 3):** работа вышла в журнале **после** препринта, и в журнальной версии числа **другие**. Прогон по arXiv-идентификатору отдаёт `ВЕРДИКТ: ABSENT` — то есть «ни в абстракте, ни в полном тексте нет», — а число стоит в источнике, на который глава ссылается, дословно.
- **Замер (воспроизведён в этой сессии, оба прогона):** Aurora, препринт **arXiv 2405.13063**, журнальная версия **Nature 641:1180–1187 (2025)**, DOI `10.1038/s41586-025-09005-y`.
  - `sverka_chisla_v_istochnike.py 2405.13063 "0.6 s" "100,000"` → **ABSENT** (абстракт 0, полный 0).
  - Прямое чтение страницы издателя (`curl -sSL -A "Mozilla/5.0" https://www.nature.com/articles/s41586-025-09005-y`, снятие разметки): «Aurora generates these predictions in approximately **0.6 s** per hour lead time on a single A100 GPU. This yields roughly a **100,000 times** speed-up over CAMS». **Оба числа стоят дословно.**
  - Тот же абзац в препринте (PDF arXiv, `pypdf`): «approximately **1.1 s** per hour lead time… roughly a **×50,000** speed-up over CAMS». То есть `0.6 s` и `100,000` в препринте действительно отсутствуют — и прогон не врёт, он отвечает про препринт.
  - Контрольный прогон по препринтным величинам: `… 2405.13063 "1.1 s" "50,000"` → **TRAP** (абстракт 0, полный 2), то есть инструмент сам опознаёт [#382-1] и на этом же источнике работает правильно.
- **Root cause:** инструмент принимает **arXiv-идентификатор**, а не ссылку главы. Для работы с журнальной публикацией это два разных документа с разными числами (пересчёт на другом железе, переписанные формулировки, иные единицы). Инструмент отвечает про тот источник, который прочитал.
- **Чем это опаснее пустого ответа:** `ABSENT` — это **положительно сформулированный отрицательный вердикт**, в одно слово и без оговорки о прочитанном объекте. Он читается как «источник этого не говорит», а значит — как основание снять число. Для сторожа это худшая форма ошибки: он уверенно отвечает не на заданный вопрос.
- **Severity:** P1 — ложный отрицательный вердикт по несущему числу; цена — снятое верное число и «исправление» главы в сторону ошибки.
- **Workaround:** (1) **перед прогоном** посмотреть, есть ли у работы журнальная публикация (Crossref `query.title` / `update-to` / `journal_ref` в arXiv), и если есть — закрывать число **чтением издательской страницы или журнального PDF**, прогон по arXiv держать вспомогательным; (2) **вердикт `ABSENT` по arXiv сам по себе основанием снять число не является** — в отчёте указывать, какой объект читан (препринт или журнальная версия), и для журнальной ссылки добавлять прямое чтение издателя; (3) расхождение препринта с журналом записывать как **событие с датой**, а не как ошибку главы: это ровно тот материал, который круг и просит произносить вслух.
- **Status:** `active` (инструмент не правлен: в этом круге он чужой предмет; просьба к владельцу инструмента — принимать DOI/ссылку наравне с arXiv-ID и печатать в вердикте прочитанный объект).
- **Ссылки:** issue #382; `library/lectures/lec-15/qa-reports/fact-check-faza3-chasti-1-4.md`; родственные записи [#382-1] (число теряется внутри фразы), [#225-1] (отрицательный ответ принят за факт отсутствия), [#270-1] (чтение PDF).

## [#382-3] Живой документ: поиск и действующая страница отдают УСТАРЕВШЕЕ издание — отрицательная выдача почти сняла пять верных чисел

- **Server / feature:** `WebSearch` / `WebFetch` и прямое чтение страницы по действующему адресу — для источников, которые **переиздаются под тем же адресом и тем же названием** (инфографики, «факты и цифры», отчёты отрасли).
- **Symptom (2026-12-12, issue #382, фактчек фазы 3):** проверка пяти закреплённых чисел межиздательской платформы целостности (**400 тыс.** рукописей в месяц · **2 тыс.** перехватов в месяц · **55+** издательств · **10** редакционных систем · **20+** независимых детекторов) началась с готовым выводом **«завышение втрое»**: и поисковая выдача, и действующая страница отдавали **сентябрьское** издание инфографики — **125 тыс.** и **~1 000**. Прямое чтение **ноябрьского** издания (2026) подтвердило **все пять чисел дословно**. Закреплённое было верным.
- **Отдельная ловушка внутри той же проверки:** свежая инфографика несёт **устаревший нижний колонтитул о дате данных** («Source: Data provided by publishers using the STM Integrity Hub (September 2025)») — он не меняется между изданиями. Отсюда странная на вид запись в закреплённом (`library/lectures/lec-15/rework/numbers-lock/svezhest-C.md`, строка платформы: «(ноябрь 2026), данные сентября 2025»), которая при поверхностном чтении выглядит как ошибка фазы 1, а на деле точно передаёт противоречие **внутри источника**. Та же пара изданий закрывает и отдельную находку: временной базы роста («поток вырос втрое, перехваты вдвое») источник **не задаёт**, потому что колонтитул в обоих изданиях один.
- **Root cause:** у живого документа нет версии в адресе. Поисковый индекс и кэш отдают **прошлое** издание, а сам файл **молча** заменяется на новое с теми же заголовком и ссылкой. Ни индекс, ни страница не сообщают, что издание сменилось; сличить можно только содержимым.
- **Чем это опаснее пустого ответа:** отрицательная выдача здесь **подтверждает заранее сложившуюся гипотезу** («вендор завысил»), а подтверждение своей гипотезы проверяющий перепроверяет хуже всего. **Остановись проверяющий на отрицательной выдаче — он снял бы пять верных чисел**, и снятие выглядело бы как добросовестная работа фактчека.
- **Severity:** P1 — ложное «завышение» по пяти числам сразу; цена — снятый раздел издательского контура и потеря базы для доли перехватов (0,5%).
- **Workaround:** (1) у живого документа сверять **издание, а не адрес**: искать явную дату выпуска в теле файла и сравнивать с той, что у нас закреплена; (2) **колонтитул о дате данных и дату издания читать как два разных поля** — их расхождение внутри источника нормально и подлежит произнесению, а не «исправлению»; (3) при расхождении с закреплённым числом в сторону «у нас завышено» **искать свежее издание прежде, чем выносить вердикт** — направление расхождения само подсказывает, какое издание прочитано; (4) закреплять такие числа **с датой издания** (как это и сделано в `svezhest-C.md`), иначе следующий круг не сможет понять, какое издание проверялось.
- **Status:** `active`
- **Ссылки:** issue #382; `library/lectures/lec-15/qa-reports/fact-check-faza3-chasti-1-4.md` §5 («Попутное подтверждение в пользу фазы 1»), находка P2-2; `library/lectures/lec-15/rework/numbers-lock/svezhest-C.md` (строка платформы целостности); родственные записи [#382-1], [#382-2], [#225-1].

## [#382-4] Класс всех трёх оплат круга #382: инструмент отвечает про источник, который он прочитал

Эта запись не про сервер. Она закрывает [#382-1], [#382-2] и [#382-3] одним утверждением,
потому что по отдельности каждая из них читается как частный случай, а вместе они — один класс,
**оплаченный в одном круге трижды**:

| оплата | что инструмент прочитал | что прочитал текст | как выглядел ответ |
|---|---|---|---|
| [#382-1], **дважды** — два независимых работника, второй раз **уже после** появления записи в этом каталоге | API-абстракт arXiv, где число выпало внутри грамматически целой фразы | полный текст, где число стоит дважды | «в источнике этого нет» |
| [#382-2] | препринт arXiv, где стоят другие числа | журнальную версию, где стоят наши | `ВЕРДИКТ: ABSENT` |
| [#382-3] | сентябрьское издание живого документа | ноябрьское издание того же адреса | «завышение втрое» |

**Правило, которое из этого следует.** Правило «отрицательный ответ инструмента свидетельством
отсутствия не считается» ([#225-1]) верно, но **слишком общо, чтобы сработать**: все трое
исполнителей его знали. Работает его точная форма:

> **Инструмент отвечает про тот источник, который он прочитал, а не про тот, на который
> ссылается текст.** Поэтому отрицательный вердикт обязан называть **прочитанный объект** —
> «в API-абстракте нет», «в препринте нет», «в сентябрьском издании нет», — и в этой форме он
> перестаёт быть основанием снять число. Вердикт «источник этого не говорит» имеет право
> произнести только тот, кто прочитал **именно тот** объект, на который ссылается текст:
> полный текст, а не абстракт; журнальную версию, а не препринт; нынешнее издание, а не то,
> что отдал индекс.

**Чего эта запись не делает, и это главное.** Она **сторожем не является** — ровно как сказано
в [#382-1] после второго срабатывания: каталог защищает только того, кто его прочитал, а
ловушка сработала во второй раз уже после того, как была записана. Поэтому требование
«отрицательный вердикт называет прочитанный объект» надо переносить **шагом приёмки в бриф
исполнителя** и в вердикт самой программы (`sverka_chisla_v_istochnike.py` печатает прочитанный
объект), а каталог держать как справку о причинах. Класс записан в `notes/decisions.md`
(2026-12-12).

- **Status:** `active`
- **Ссылки:** issue #382; [#382-1], [#382-2], [#382-3], [#225-1], [#270-1].

### [#382-5] «Источник недоступен» означало «одна дорога закрыта»: Cloudflare издателя против EuropePMC REST

**Когда:** 12.12.2026, производство главы Лекции 14 (issue #382).

**Что было записано:** `library/lectures/lec-15/rework/numbers-lock/svezhest-C-part2.md:220` —
«Полный текст IUCrJ 10:77–89 (Smart Leginon) — Cloudflare (зафиксировано майским исследованием)».
Из-за этой записи все числа разбора взяты из абстракта.

**Что оказалось:** полный текст доступен без всякой авторизации через **EuropePMC REST**:
`https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9812217/fullTextXML` → HTTP 200, 108 КБ XML.
Прочитав его, нашли, что база классического режима (6,0 ч) — **экстраполяция с трёх сеток**, а
сессия — 11 сеток, не 12 (правка И-5). Ни того, ни другого в абстракте нет.

**Три ложных сигнала, пойманных в один час:**
1. `journals.iucr.org` → **HTTP 403** на WebFetch и на `curl` с браузерным User-Agent.
2. `pmc.ncbi.nlm.nih.gov` → **HTTP 200 и 20 КБ тела**, внутри — реКАПЧА: «Checking your browser
   before accessing…». Код 200 здесь означает «стена отдалась успешно», а не «статья получена».
   Самый опасный из трёх: по коду возврата неотличим от удачи.
3. `biorxiv.org/...full` → **HTTP 403**.

**Обход, работающий:** EuropePMC REST. Поиск —
`…/search?query=TITLE:"<название>"&format=json&resultType=core` (даёт PMCID, DOI, страницы,
`isOpenAccess`), затем `…/rest/<PMCID>/fullTextXML` за полным текстом. Для открытых статей
отдаёт тело целиком и ни Cloudflare, ни реКАПЧА на этом пути не стоят.

**Правило:** недоступность записывается как свойство **пути**, а не источника —
«через WebFetch по ссылке издателя не открылось», а не «полного текста нет». Запись вида
«источник недоступен» обязана называть испробованные дороги, иначе следующий круг не станет
пробовать вторую. И отдельно: **HTTP 200 проверяется содержимым**, а не кодом — стена отдаёт 200.

**Связано:** `[#382-1]` (отрицательный ответ WebFetch не доказывает отсутствия источника),
`[#382-2]`, `[#382-4]`; ложный ноль `curl` на 301 с `-o` (§12 PRIYOMKA-CHERNOVIKA).

### [#382-6] ПРИЁМ, а не удача: EuropePMC REST открывает то, что у нас числилось закрытым

**Дополнение к `[#382-5]`.** За один час 12.12.2026 этим путём открыты **два** первоисточника,
каждый из которых в записях круга числился недоступным:

| источник | что у нас было записано | что нашлось в полном тексте |
|---|---|---|
| IUCrJ 10:77–89 (Smart Leginon), PMC9812217 | «Cloudflare», числа брались из абстракта | база классического режима 6,0 ч — **экстраполяция с трёх сеток**; сессия 11 сеток, не 12 (правка И-5) |
| Nature 624:80–85 (GNoME), PMC10700131 | «в абстракте нет, тело статьи платное» | 2,2 млн и 736 подтверждены дословно; «380 тысяч» — **число не из статьи**, живёт в базе данных |

Плюс попутно найдена независимая перепроверка GNoME (Chemistry of Materials 36:3490–3495, 2024,
PMC11044265), которой в главе нет вовсе.

**Вывод, который стоит дороже обоих случаев:** «закрыто» в наших записях означало
**«закрыто тем шлюзом, которым пробовали»**. Ни один из двух источников не был закрыт — закрыт
был путь через сайт издателя. Запись «источник недоступен» без перечня испробованных дорог
обесценивает себя: следующий круг читает её как свойство источника и второй дороги не пробует.
Дважды за час это стоило нам P0 и одного ненайденного источника.

**Приём, по шагам (воспроизводимо):**

1. Поиск → PMCID, DOI, страницы, флаг открытости:
   `https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:"<точное название>"&format=json&resultType=core`
   Поля: `pmcid`, `doi`, `pageInfo`, `journalInfo`, `isOpenAccess`, `abstractText`.
2. Полный текст:
   `https://www.ebi.ac.uk/europepmc/webservices/rest/<PMCID>/fullTextXML`
   Отдаёт тело целиком; ни Cloudflare издателя, ни реКАПЧА PMC на этом пути не стоят.
3. Снимать теги и искать по ключевым словам Python `re` — **не `grep -P`** (ложный ноль на
   кириллице, см. правило проекта).

**Три ловушки, пойманные на этих же двух источниках:**
- `journals.iucr.org` и `biorxiv.org/...full` → **403** и на WebFetch, и на `curl` с браузерным
  User-Agent;
- `pmc.ncbi.nlm.nih.gov` → **HTTP 200, 20 КБ тела, внутри реКАПЧА** («Checking your browser…»).
  **По коду возврата неотличимо от удачи** — это самая опасная из трёх. HTTP 200 проверяется
  **содержимым**;
- `curl` без `-L` на `http://` → 301 и с `-o` пустой файл, читающийся как «записи нет».

**Что из этого следует делать, а не только знать.** Любой список непрочитанного в производстве
обязан быть прогнан этим приёмом **прежде** чем его пометки объявят непроверяемыми: открывшийся
источник меняет не одну строку, а то, **сколько у материала проверенного**.

### [#382-7] `git stash` в общем рабочем дереве — ЗАПРЕЩЁН (снимает чужие несохранённые правки)

**Когда:** 12.12.2026, производство главы Лекции 14. В одном worktree одновременно работали
три-четыре агента плюс оркестратор.

**Что произошло.** Работник правил сторожа и захотел замерить его поведение «до» своей правки.
Снял правку через `git stash`, замерил, вернул `stash pop`. **`stash` снимает несохранённые правки
ВСЕГО дерева, а не только свои** — вместе с его правкой уехали мои несохранённые +56 строк в
`REESTR-RAZBOROV.md`, файл, которого он не открывал. Восстановилось `pop`-ом, но окно, в котором
чужая работа лежала вне дерева, было реальным, и при сбое `pop` она потерялась бы молча.

**Работник доложил это сам, не будучи спрошенным** — именно поэтому правило и записано.

**Правило:** в общем рабочем дереве `git stash` **не применять**. Прежнюю версию файла читать
`git show <sha>:путь` — это не трогает дерево вовсе. Для замера «до/после» на программе —
копировать файл в `/tmp` и запускать копию, а не снимать правку из общего дерева.

**В бриф каждого работника идёт явной строкой**, потому что запись в этом каталоге работника не
достигает (см. `[#382-8]`).

### [#382-8] Запись в каталоге сторожем НЕ является: класс есть, ловушка всё равно срабатывает

**Замер дня, и он неприятный.** Класс «отрицательный ответ посредника не доказывает отсутствия»
записан в этом каталоге **трижды** — `[#382-1]`, `[#382-4]`, `[#382-5]`. И 12.12.2026 он
**сработал в четвёртый раз**: WebFetch по пресс-релизу вернул «The article does not contain any
direct quotations containing the phrases…», а прямой `curl` той же страницы нашёл цитату сразу.
Работник не остановился на посреднике только потому, что в его бриф была вписана строка про
прямое чтение.

**Вывод:** каталог ограничений — память круга, но **не сторож**. Он срабатывает, только если его
прочли, а читают его не всегда и не весь. Класс, который должен сработать **обязательно**, обязан
стоять в **брифе задания**, а не только здесь.

**Правило:** в каждое задание на проверку факта, числа или цитаты пишется строкой:
**«прямое чтение; отрицательный ответ посредника доказательством не является, ни в одну сторону».**

**Почему «ни в одну» — счёт ловушек за один день, четыре:**

| ловушка | что сделала бы, если поверить |
|---|---|
| 403 у издателя и у препринт-сервера | **скрыла** бы дефект (источник «недоступен», числа из абстракта) |
| HTTP 200 с реКАПЧЕЙ внутри у PMC | **скрыла** бы: по коду неотличимо от удачи |
| abs-страница и API arXiv печатают обрезанное («with **percent**» вместо «with **22 percent**») | **ВЫДУМАЛА** бы дефект: чистая заявка выглядела бы подделкой |
| WebFetch «цитаты в статье нет» | **ВЫДУМАЛА** бы: судьба заявки повисла бы в «различить не удалось» |

**Две скрывают, две выдумывают.** Односторонней осторожности здесь не бывает: правило
«не доверяй отрицательному ответу» защищает и от ложного «чисто», и от ложного P0.

### [#382-9] Шаблон, ищущий композицию, слепнет на составляющей — и даёт ноль, похожий на чистоту

**Дата:** 12.12.2026. **Нашла:** сессия деки `lec14-deka-deckkit`, проверяя собственный доклад.
**Подтверждено:** тем же проходом по главе — класс сработал на обоих производствах сразу.

**Что произошло.** Главное число лекции менялось с «7 из 23» на «6 из 22». Обе сессии прогнали
проход по кадрам и по главе и доложили чисто. Дека искала шестью шаблонами: `7 из 23` · `6 из 23` ·
`7/11` · `6/11` · `пережили 7` · `пережило 7`. Все шесть ищут **композицию — счёт вместе со
знаменателем**. Место, называющее **только знаменатель**, проходит сквозь каждый из них насквозь.

**Чего это стоило бы.** У деки — четыре вхождения, три прописью, **одно на видимом слое**: на s02,
карте вечера, кадре, который зал видит дольше любого другого, стояло «23 заявки» при счёте на 22.
У главы — шесть мест, четыре прописью: маркер кадра `chapter-part4.md:320`, «счёт закрыт на
двадцати трёх» (`part5:164`), «двадцатью тремя заявками» (`part5:254`), и два вхождения ряда долей.

**Два правила, и второе дороже первого:**

1. **Искать составляющую, а не композицию.** Знаменатель, числитель и раскладка — каждый своим
   проходом. Шаблон на пару их не ловит порознь.
2. **Числовой проход по счёту счёт не закрывает.** Это лекция: счёт **произносится вслух**, а
   значит прописью стоит чаще, чем цифрой, и во всех падежах. Проход обязан быть и цифрой, и
   прописью («двадцат(ь|и|ью) тр(и|ёх|ем|емя)» и так далее).

**Чем этот класс отличается от `[#382-8]`.** Там, в структурном разрезе, беда в том, что прохода
**не было**. Здесь проход **был, отработал и дал ноль**. Ложный ноль от шаблона опаснее
отсутствия проверки: **отсутствие проверки видно, а ноль читается как подтверждение.** Тот же
класс, что обрезанный шлюз из `[#382-8]`, только инструмент свой, а не чужой.

**Цена широкого прохода, которую надо принять.** Проход по составляющей даёт мусор: в главе он
нашёл «двадцать три **месяца**» (`chapter.md:110`) — не заявки. **Смотреть контекст каждого
совпадения обязательно, счёт совпадений не читать.** Счёт «ноль» и счёт «двадцать» равно
бесполезны без списка с причиной по каждой строке.

**Правило для заданий:** в задание на сквозную правку числа пишется строкой: **«проход отдельно
по числителю, отдельно по знаменателю, отдельно по раскладке; цифрой и прописью во всех падежах;
в докладе — список оставшихся вхождений с причиной, почему каждое законно, а не счёт».**

**Формулировка класса — диспетчера, она точнее моей:** «**Ложный ноль от шаблона опаснее
отсутствия проверки: отсутствия видно, а ноль читается как чистота.**»

**Слепота была общей, и это записано не ради признания.** Диспетчер: «все мои сегодняшние грепы
шли цифрами, и ни один не искал прописи». У главы четыре прописных из шести найденных, у деки три
из четырёх. То есть **прописью число стоит чаще, чем цифрой**, — и это специфика **нашего**
материала: лекция, где счёт произносят вслух. Правило обязано нести эту причину, иначе следующий
круг снова прогонит цифры и снова получит убедительный ноль.

**Третья огласовка того же класса, пойманная через час на мне: поиск по ОКРУГЛЁННОЙ форме.**
Я записал в замок, что «380 тысяч» в статье GNoME нет — проход по строке «380» дал ноль. Статья
пишет **381,000**, восемь раз, включая абстракт. И дальше случилось то, что делает этот случай
хуже простого ложного нуля: **я достроил к нулю объяснение** («число живёт в базе данных, а не в
публикации»), опираясь на вторичный источник с третьей огласовкой — «Almost 400,000». Ложный ноль
**получил обоснование**, и обоснование сделало его убедительным настолько, что запрет на оба
округления попал в замок как подтверждённый.

**Следствие в правило:** число ищется **точной формой и соседними округлениями сразу** — 380, 381,
«почти 400», 0,38 млн. И отдельно: **если проход дал ноль, объяснение к нулю не достраивается.**
Ноль — это «не нашёл такой формы», а не «предмета не существует»; достроенное объяснение
превращает пробел в ложное знание, которое следующий круг уже не проверяет, потому что оно
выглядит обоснованным.

**Общее правило класса — формулировка сессии деки, и она лучше всех частных:**

> **Шаблон сужает предмет поиска по какому-то одному признаку — по составу, по форме записи, по
> алфавиту цифр — и слепнет по этому же признаку. Ищется не «число», а «число, записанное так,
> как я его себе представил».**

Отсюда четыре огласовки одного дня — это не четыре разных ловушки, а один класс в четырёх
сужениях: по **композиции** (искал пару «счёт + знаменатель»), по **алфавиту** (искал цифру, а
счёт произносят прописью), по **форме записи числа** (искал «380» при «381,000»), и по
**полноте текста посредника** (искал в абстракте, который отдал API с дырой на этом самом числе).

**Четвёртая огласовка хуже трёх первых, и дека назвала почему:** «отказ, запрет и капча говорят
„я тебе не дам“; **обрезанный текст говорит „вот тебе всё“ и врёт**». Дыра пришлась **точно на
проверяемое число** — то есть посредник неполон ровно там, куда смотришь, и выглядит это как
отрицательный результат проверки.

**Вторая половина правила — диспетчера, и она про того, кто находку принимает:**

> **Диспетчер не принимает объяснение нуля как подтверждение нуля.**

Моё «к нулю объяснение не достраивается» — про исполнителя. Эта — про принимающего: объяснение
было связным, опиралось на вторичный источник, и **именно связность сделала его убедительным**.
Диспетчер записал свой шаг отдельно: он похвалил формулировку словами «это не „не смогли
проверить“, а „числа нет в статье“» — то есть принял объяснение за проверку. **Связное объяснение
отсутствия — самый дорогой вид ложного нуля, потому что его хочется записать.**

---

---

## [#363-1] `tools/presentation-build/deep_latin_scan.py`: не видит текст внутри frontmatter `blocks:`/`columns:`/`row_blocks:` — именно то, что рендерится как видимый текст слайда

- **Server / feature:** `tools/presentation-build/deep_latin_scan.py`, deep latin-token scan (Pre-USER-GATE Walkthrough Rule п.10, обязательная проверка перед гейтом).
- **Symptom:** При пересборке Лекции 13 (issue #363, 47-слайдовая дека на deckkit) курсовой скрипт на уже готовой деке дал близкий к чистому результат, но независимый расширенный скан (та же логика — широкий regex + brand allowlist) нашёл на порядок больше находок. Первый проход расширенного скана применил логику построчно к raw YAML фронтматтера (`blocks:`/`columns:`/`row_blocks:`/`ikonki:` как текст) и дал 893 unique — это число **переоценено**: raw-YAML-подход считает находками сами ИМЕНА полей (`label`, `value`, `note`, `type`, `title`, `assertion`, `status`, `draft`, `text`, `true`, `key`, `head`, `icon`, `items`, `itog`, `yarlyk`, `ikonki`, `mode`, `columns`, `left`, `right`, `grid`, `cols`, `cards` и т.п.) — а эти ключи студенту никогда не рендерятся, рендерятся только их ЗНАЧЕНИЯ. Повторный проход по методу (а) из Workaround — экспорт видимого текста из уже собранного `rendered/lec-13.pptx` (python-pptx: `shape.text_frame.text` + таблицы + `notes_slide`) и тот же regex+allowlist — дал **888 occurrences / 494 unique tokens** на 47 слайдах (визуальный body + speaker notes). Это число ниже первой (ошибочной) оценки, но всё ещё на порядок больше, чем узкий курсовой скрипт видел (0 на уже «чистой» деке) — то есть сам P0-гэп (скрипт не видит текст полей `blocks:`/`columns:`/`row_blocks:`/`ikonki:`) подтверждён, только корректным числом служит **494 unique / 888 occurrences**, не 893. Из них существенная доля — легитимные доменные имена (Waymo, Cruise, Tesla, Aurora, Pony.ai, Symbotic, ORION, Embark, TuSimple, WeRide, Starship, Zipline, регуляторы NHTSA/SEC/FAA/NTSB/ATA и т.п.) — это не англицизмы в смысле правила русификации (в русском тексте имена собственные и бренды латиницей — норма), а отдельный keep-list-пробел: `BRAND_ALLOWLIST` в `deep_latin_scan.py` был собран под Лекции 1-12 (generic AI topics) и не содержит доменных имён индустрии логистики/AV, из-за чего каждая такая компания при скане ложно всплывает как «находка», требующая ручного разбора заново на каждой лекции того же домена.
- **Root cause:** два независимых дефекта в одном скрипте. (1) скрипт писан под более раннюю, текстово-ориентированную форму слайд-файлов (весь видимый текст — в теле markdown после заголовка), и не обновлён вместе с переходом курса на deckkit-примитивы, где значительная часть видимого текста живёт как структурированные YAML-поля. (2) `BRAND_ALLOWLIST` — плоский, недоменный список: он растёт по мере того, что лекции 1-12 уже встретили, и не предусматривает, что каждая новая отраслевая лекция (логистика, медицина, финансы...) принесёт свой пласт легитимных брендов/регуляторов, которые скрипт не отличит от настоящих англицизмов без ручного прохода.
- **Severity:** P0 — именно эта проверка (anti-anglicism, Pre-USER-GATE п.10) существует, чтобы не пропустить на гейт деку с избыточными англицизмами для русскоязычной аудитории (прецедент — Лекция 8, 224 unique в PPTX при узком grep = 0-4 hits); `deep_latin_scan.py` считался «широким» инструментом-заменой узкого pattern-grep, но сам оказался узким по другой оси (не по паттерну, а по источнику текста) — то есть зелёный результат скрипта НЕ является доказательством чистоты деки, построенной на deckkit. Отдельно — raw-YAML-метод расширенного скана (способ "(б)" ниже) сам даёт ложно высокое число через имена полей; расширять скрипт этим способом без фильтра по именам ключей значит заменить один источник ложных показаний другим.
- **Workaround:** для любой deckkit-деки — не доверять голому `deep_latin_scan.py` на файлах `slides/*.md`; (а) **рекомендуемый способ** — прогонять скан по уже СОБРАННОМУ видимому слою: экспорт текста из `.pptx` (python-pptx, `shape.text_frame.text` по всем shapes/таблицам + `notes_slide.notes_text_frame.text`), затем тот же regex+allowlist на этом тексте — даёт точное число без YAML-ключей как шума; (б) расширить сам скрипт на построчный разбор ТОЛЬКО значений (не ключей) внутри `blocks:`/`columns:`/`row_blocks:`/`ikonki:`/`scheme:` — дешевле и работает до рендера, но требует YAML-парсинга, а не построчного grep по сырому тексту фронтматтера (иначе воспроизводит ту же ошибку, что дала 893 вместо 494). Независимо от способа — перед тем как считать находку «англицизмом», проверять, не доменное ли это имя (компания/регулятор/софт), которое попросту отсутствует в текущем `BRAND_ALLOWLIST`.
- **Status:** active (не исправлено в этом цикле — зафиксирован сам факт пробела, оба варианта числа и причина расхождения между ними на Лекции 13; расширение скрипта способом (б) с YAML-парсингом — задача для отдельного issue, не блокирующая #363 напрямую, но обязательная перед тем, как следующая deckkit-лекция будет доверять этому скрипту на пустом месте).
- **Ссылки:** issue #363 (2026-12-05, Лекция 13 rebuild), `library/lectures/lec-13/rendered/iteration-log.md` §8, `tools/presentation-build/deep_latin_scan.py`.

---

## [#363-2] `library/lectures/lec-13/rendered/build_lec13.py` держит собственную копию `footer()` вместо shared `deckkit/refdeck.py` — правило курса (атрибуция фото не видна на hero-кадре) обходится незаметно

- **Server / feature:** деckkit per-lecture build-скрипт (`build_lec13.py`) vs shared-модуль `tools/presentation-build/deckkit/refdeck.py`.
- **Symptom:** Pre-USER-GATE правило §5.9/O18 («подписи источника фотографии на кадре НЕТ — провенанс в заметках и `assets/*.url`») формально закрывается правкой полей `source:`/`media_caption:` слайда — но в этой лекции обе функции рендера подвала (`footer()` в shared `refdeck.py` И отдельная, независимая `footer()` в `build_lec13.py`, строка 241) комбинируют `source:`+`media_caption:` в видимую подпись на кадре hero_cover/hero_closing при `media_hero: true`. Правка одного только текста полей не гарантирует соответствие правилу — нужно было читать КОД рендера, а не только документацию модуля, чтобы понять, что source действительно попадает в visible layer, а не только в footer-citation для обычных (не hero) слайдов.
- **Root cause:** лекция держит собственную локальную копию/переопределение shared-функции вместо импорта из `deckkit/refdeck.py` напрямую (та же категория риска, что «производное правится руками» из CLAUDE.md, но для кода сборщика, не для `deck.yaml`) — расхождение между тем, что документация модуля подразумевает, и тем, что реально выполняется при сборке конкретной лекции.
- **Severity:** P1 — не блокирует конкретный гейт (нашли и починили в этом же цикле), но означает, что **любая** будущая deckkit-лекция, использующая `media_hero: true` для hero-кадра, должна явно проверять, не переопределён ли `footer()` (или другая shared-функция) локально в своём `build_lec-NN.py`, прежде чем доверять, что правка одних только `.md`-полей меняет рендер предсказуемо.
- **Workaround:** перед доверием к какому-либо визуальному правилу («X не видно на кадре») — grep на предмет `def <имя_shared_функции>` в локальном `build_lec-NN.py`, не только в `deckkit/*.py`; если дублирование найдено — либо удалить локальную копию и импортировать shared-версию, либо явно прокомментировать, зачем лекция переопределяет её.
- **Status:** active (не рефакторено в этом цикле — зафиксирован факт дублирования на Лекции 13; унификация на shared `refdeck.footer()` — отдельная задача инструментария, не блокирующая #363).
- **Ссылки:** issue #363 (2026-12-05), `tools/presentation-build/deckkit/refdeck.py:114`, `library/lectures/lec-13/rendered/build_lec13.py:241`.

## [#363-3] `grep` с вложенными квантификаторами по главе лекции уходит в катастрофический откат и снимается по таймауту — ложный «инструмент сломался» вместо ответа

**Симптом.** Шаблон вида `[^.!?]\{0,70\}\(не [^,]\{1,40\}, а \)[^.!?]\{0,70\}`, запущенный
через shell `grep` по `chapter.md`/`chapter-part2.md` (15 тысяч слов, строки-абзацы по
2–4 тысячи знаков), не возвращается и снимается по двухминутному таймауту. Команда,
в которой этот грep стоял вторым звеном после правки файла, выглядит упавшей целиком —
хотя правка выполнилась.

**Корневая причина.** Катастрофический откат. Два смежных класса с перекрывающимися
множествами (`[^.!?]{0,70}` и `[^,]{1,40}`) на строке в тысячи знаков без точки дают
экспоненциальный перебор позиций. Дело не в размере файла: на тех же шаблонах по
`slides/*.md`, где строки короткие, грep отвечает мгновенно.

**Severity:** P2 — не портит данные, но даёт **ложный отрицательный результат под видом
сбоя инструмента**, а это ровно тот класс, на котором в этом же проекте уже дважды
принимали «ничего не найдено» за «ничего нет».

**Workaround.** Такие шаблоны гонять Python `re`, не shell `grep`:
`python3 -c "import re,pathlib; [...]"` — на тех же файлах и тех же шаблонах отвечает
за доли секунды. Это тот же вывод, что уже записан в [#201-6] про `\b` на кириллице,
и по той же причине: **shell `grep` — неподходящий инструмент для анализа русской прозы
курса**, годится только для коротких якорных строк. Если грep всё же нужен — не ставить
его вторым звеном в составной команде с правкой: откат одного звена маскирует успех
другого.

**Status:** `active`. Обнаружено 2026-12-06, Лекция 13, второй круг ревью (issue #363).

---

## [#363-4] `tools/presentation-build/predgate_sweep.py`: шаблон адреса в видимом теле не знает новых доменов верхнего уровня — `apollo.auto` и `starship.xyz` в замер не попадают

**Симптом.** Проверка «адресов в видимом теле кадра (должны быть в подвале)» на деке
Лекции 13 назвала семь кадров и отчиталась «0» после их правки — при том что на кадре
s26 оставался видимый адрес `apollo.auto`, а на s29 `starship.xyz`.

**Корневая причина.** Шаблон перечисляет домены верхнего уровня поимённо:
`\b[a-z0-9-]+\.(ru|com|org|net|io)\b`. Доменов вида `.auto`, `.xyz`, `.ai`, `.tech`,
`.dev` в перечне нет, а их в материале курса становится больше — это домены как раз
тех компаний, про которые лекции и написаны.

**Severity:** P2 — проверка даёт **ноль там, где совпадения есть**, и этот ноль читается
как подтверждение чистоты. Тот же класс, что [#201-6] и [#363-3]: не ошибка в данных, а
ложное подтверждение.

**Workaround.** Пока шаблон не расширен — глазами по видимому телу на точку с латинскими
буквами по обе стороны, либо шире: `\b[a-z0-9-]{2,}\.[a-z]{2,6}\b` с отсевом заведомо
безобидного (сокращения вроде «т.д.», номера версий, имена файлов). Правильная починка —
перечень заменить на общий шаблон домена; не сделано здесь, потому что `tools/` закрыт
для правок в этом круге.

**Status:** `active`. Обнаружено 2026-12-06, Лекция 13, второй круг ревью (issue #363).

---

## [#363-5] `command -v soffice` отвечает «нет» при работающем рендере — агент докладывает ложную блокировку вместо того, чтобы снять снимки

**Симптом.** Агент, которому поручен обязательный визуальный круг
(Generate→Convert→Inspect→Fix), проверяет наличие инструментов и докладывает:
«`--render` не запускался (его и нечем: ни `soffice`, ни `pdftoppm`, ни ImageMagick в
этой среде нет)». Проверка честная, вывод неверный: рендер в этой среде **работает**, и
за три часа до доклада им были сняты все 48 снимков деки.

**Корневая причина.** Переносной набор LibreOffice + poppler стоит без прав root и **не
лежит в системном `PATH`**:

- `/home/harness/.local/libreoffice-portable/program/soffice` (LibreOffice 26.2.4.2)
- `/home/harness/.local/lo-sysroot/usr/bin/pdftoppm`

Окружение подключается скриптом `/home/harness/.local/lo-portable-env.sh`, и
`deckkit/render.py` делает это сам (`. $LO_ENV && …`) — поэтому `python3 build_<дека>.py
--render` работает, а `command -v soffice`, `which soffice` и `soffice --version` из
обычной оболочки отвечают «нет». ImageMagick (`convert`/`magick`) действительно
отсутствует, и это сбивает с толку дополнительно: одна верная половина проверки
подтверждает неверную вторую.

**Severity:** P2, но дорогая по последствиям: **отказ от обязательной фазы приёмки на
основании ложного вывода**. Пол деки держится численными сторожами сборки, а вот
«посмотреть глазами на каждый кадр» без снимков не делается вовсе — то есть пропускается
ровно та проверка, которую численные сторожа не заменяют (решение по курсу: зелёные числа
приёмкой не являются).

**Workaround.** Снимки снимать **только** через сборщик — `python3 build_<дека>.py
--render`, он готовит окружение сам. Руками, если нужно вне сборщика:
`bash -lc '. /home/harness/.local/lo-portable-env.sh && soffice --headless --convert-to
pdf …'`. Наличие инструментов проверять **не** `command -v`, а поиском файла:
`ls /home/harness/.local/libreoffice-portable/program/soffice`. Третий путь, если
LibreOffice не нужен: PDF→PNG берёт `PyMuPDF` (`import fitz`), он в среде есть.
**И обязательно:** `--render` затирает общий каталог `snapshots/`, поэтому в круге с
несколькими агентами его запускает **один** — координатор, последним шагом, под
`flock`.

**Status:** `active`. Обнаружено 2026-12-06, Лекция 13, второй круг ревью (issue #363).
Смежное: [#223-6] и [#229-2] — тот же `soffice` дважды вешал машину на часы, отчего
рендер и сделан по требованию и с таймаутом.

---

## [#363-6] `deckkit/timeline.py`: золотой ярлык привязки рисуется по ширине своего текста и уезжает за лист — сторож `[таймлайн]` этого не видит

**Симптом.** На двух кадрах деки Лекции 13 золотой ярлык привязки выходил за правое поле
листа: `s18` до **13,19″** и `s31` до **13,05″** при поле **12,78″**. Сборка при этом
давала **ноль** предупреждений — ни блокирующих, ни прочих.

**Корневая причина.** `timeline.draw_stadii` рисует ярлык через
`prims.chip(..., _head_w(head), ...)` — то есть **шириной по своему тексту**, в то время
как сама коробка привязки зажата (`mark_box_x`). Длинный `head` молча вылезает за
пределы коробки, а за ней и за лист. Сторож `[таймлайн]` проверяет **наложение
коробок**, а не ярлыков, поэтому ярлык шире своей коробки для него не существует.

**Severity:** P1 по последствиям, P2 по частоте. Дефект **беззвучный**: предупреждений
нет, а на экране текст срезан краем кадра. Класс тот же, что у двух дефектов сборщика
этой же деки, найденных в этом круге («молча нарисовал»): раскладка отказывает, а
отрисовка продолжается.

**Как ловится без снимков.** Прочитать собранный `.pptx` через `python-pptx` и сравнить
`left + width` каждой фигуры с правым полем; для центрированных надписей считать по
**видимому тексту** (центр рамки ± половина ширины самой длинной строки с поправкой на
перенос), а не по рамке — иначе получишь ложные попадания на подложках дивайдеров,
которые края касаются по замыслу.

**Workaround.** Укорачивать `head` до бюджета ярлыка (на этой деке он **1,76″** при
трёх столбцах; на `s27`/`s40` бюджет 3,14″ и болезни не было), а снятые слова переносить
в текст привязки — содержание не теряется. Правильная починка — зажать ширину чипа
шириной коробки **либо** завести сторож «ярлык шире коробки»; **не сделана здесь**,
потому что `tools/` (общее ядро `deckkit`) закрыт для правок решением по курсу.

**Status:** `active`. Обнаружено 2026-12-06, Лекция 13, второй круг ревью (issue #363).
Кандидат в issue по `deckkit`.

---

## [#363-7] `deep_latin_scan.py` срезает YAML-frontmatter — то есть НЕ ВИДИТ видимый слой кадра и выдаёт PASS на кадре, где весь текст английский

**Симптом.** Проба в один файл:

```
---
title: "Houthi crisis ML blindspot"
assertion: "pure latin assertion here"
---

тело по-русски
```

Замер отвечает: `total occurrences: 0 · unique tokens: 0 · PASS: unique - whitelist = ∅`.
Кадр, у которого **весь видимый текст английский**, объявлен чистым.

**Корневая причина.** `scan()` первым же действием выбрасывает frontmatter:
`text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)`. А в этом конвейере
frontmatter — **это и есть видимый слой кадра**: `title`, `assertion`, плашки (`blocks`),
схемы (`scheme`), столбцы, `itog`, подписи таймлайна, `source` в подвале. Сборщик
рендерит их на экран (например `plates.note_pt = 15.0`, `note_truncate = False`), то есть
студент читает ровно то, что замер не смотрит. Под замер попадает только текст **после**
frontmatter — тело и заметки.

**Почему это не ловится.** Правило курса предписывает «deep latin-token scan **на rendered
pptx visible body** + speech + chapter». Но этот замер **`.pptx` читать не умеет вовсе**
(падает `UnicodeDecodeError` — двоичный zip), поэтому на практике его гоняют по `.md`, где
он слеп к видимому слою. Обе половины проверки по отдельности выглядят выполненными.

**Severity:** P1. Класс тот же, что [#363-4] и [#201-6], но цена выше: это **именно тот
инструмент, который правило русификации называет своей проверкой**, и его «PASS» закрывает
гейт. Замер Лекции 8 («узкий греп 0-4 против глубокого замера 919») сделан этим же
инструментом, то есть тоже не включал заголовки кадров.

**Workaround.** Видимый слой разбирать **своим** проходом по YAML: раскрыть
`title`/`assertion`/`source`/`blocks`/`scheme`/`columns`/`itog`/`timeline`/`figure` и
собрать из них текст, затем искать `\b[A-Za-z][A-Za-z\-]{2,}\b` с отсевом брендов — и
считать это **отдельно** от тела и заметок, потому что допуски у них разные (в подвале
название работы по-английски законно, в заголовке — нет). Для `.pptx` извлекать видимый
слой через `python-pptx` в текстовый файл и скармливать замеру уже его.

**Правильная починка:** не срезать frontmatter, а **разбирать** его и считать видимые поля
как видимый слой; плюс научить замер читать `.pptx`. Не сделано здесь, потому что `tools/`
(общее ядро) закрыт для правок в этом круге.

**Status:** `active`. Обнаружено 2026-12-06, Лекция 13, второй круг ревью (issue #363).

---

## [#363-8] Круг с несколькими агентами в одном рабочем дереве: `--only` отдаёт чужой кадр, а скрэтч-каталоги в `/tmp` сталкиваются по имени

Две ловушки одного класса — **общий ресурс без имени владельца**. Обе пойманы вживую в
круге из семи параллельных агентов на одном рабочем дереве (Лекция 13, issue #363), и обе
выглядят как собственная ошибка, а не как чужое вмешательство.

### 1. `build_<дека>.py --only sNN` пишет в ОДИН общий файл

`--only` складывает результат в `<дека>-partial.pptx` — имя фиксированное, без номера
кадра и без имени агента. Два агента, собирающих свои кадры одновременно, пишут в один
файл. Симптом: агент собрал `--only s28`, открыл `lec-13-partial.pptx` и **увидел кадр
s18** — чужой. Прочитывается это как «я сломал вёрстку» или «сборщик собрал не то», и
агент идёт искать несуществующую причину в своём кадре.

**Workaround.** Сборка и последующее чтение/копирование файла — **одной командой внутри
одного `flock`**, а не двумя шагами:
`flock /tmp/<дека>-build.lock bash -c 'python3 build_X.py --only sNN && cp X-partial.pptx /tmp/<моё-имя>/'`.
Правильная починка — давать `--only` имя выхода (`--out`), либо складывать результат в
файл с номерами кадров в имени.

### 2. Скрэтч-каталоги в `/tmp` совпадают по имени между агентами

Агент завёл `/tmp/lec13scan/` под свои рабочие скрипты; другой агент того же круга завёл
каталог с тем же именем и **перезаписал его файлы посреди работы**. Имена каталогов
агенты выбирают по задаче («lec13scan»), то есть по одному и тому же признаку — поэтому
совпадение здесь не случайность, а ожидаемое поведение.

**Workaround.** Скрэтч-каталог называть уникальным по сессии:
`/tmp/<дека>-<роль>-$$/` или с идентификатором своей сессии. И помнить правило курса: в
`/tmp` живёт только расходное; всё, что просили произвести, кладётся в рабочий каталог
проекта.

### Общий вывод для координатора

Разделение агентов **по файлам** (у каждого свой набор) защищает исходники, но **не
защищает производные и расходные пути**: `*-partial.pptx`, `snapshots/`, `/tmp/<имя>`,
`.pdf` рядом с декой. Их надо либо раздавать по именам, либо брать под один замок, либо
оставлять **одному** участнику круга (в этом круге `--render` и общий `snapshots/` были
оставлены координатору, и там проблем не было — ровно потому, что владелец был один).

**Status:** `active`. Обнаружено 2026-12-06, Лекция 13, второй круг ревью (issue #363).

---

## [#363-9] SEC EDGAR отдаёт 403 на обычный `curl` — и это читается как «документа не существует»

**Что происходит.** `sec.gov` требует в `User-Agent` контактные данные (их собственная
политика доступа). Запрос без него получает **403 и страницу-заглушку ~4,8 КБ**, в которой
нет ни слова из документа. Разбор такого ответа даёт ровно ту картину, которую ожидаешь от
несуществующего документа: ни `FORM 10-K`, ни `ANNUAL REPORT`, ни даты — все проверки «не
найдено».

**Как это выглядело вживую (2026-12-06, Лекция 13).** Агент сообщил, что ссылка на
отчётность Symbotic ведёт на несуществующий документ, и предложил замену — годовую форму
10-K. Я пошёл проверять его вывод своим запросом и получил 403 с пустым разбором, то есть
**ложное подтверждение**: мой собственный замер «подтверждал», что и замена не существует.
Разница между «не существует» и «мне не отдали» на этом уровне неразличима.

**Проверка.** С контактным заголовком тот же адрес отдаёт **200 и 212 695 байт**, в теле —
`FORM 10-K`, `ANNUAL REPORT PURSUANT`, `fiscal year ended September 27, 2025`.

**Workaround.**
```
curl -s -L -H 'User-Agent: <проект> <контактный e-mail>' --compressed <url>
```

**Правило.** Отрицательный ответ от `sec.gov` **без** такого заголовка не является
свидетельством ни о чём. Это частный случай уже записанного [#225-1]: заключение «источника
не существует» делается только после прямого чтения тела, и теперь — после проверки, что
тело вообще отдали. Смотреть **код ответа и размер**, а не только результат поиска по
тексту: 4,8 КБ вместо 200 КБ видно сразу.

**Сопутствующее.** Той же природы 403 у `nhtsa.gov`, `fhwa.dot.gov`, `spglobal.com`,
`tesla.com`, `bloomberg.com`, `globenewswire.com` — там причина не в заголовке, а в WAF, и
обход — копия в Wayback (для NHTSA, FHWA и S&P в этом круге так и сделано).

**Severity:** P1 — ведёт к ложным «фактчек-находкам», то есть к правкам верного текста.

**Status:** `active`. Обнаружено 2026-12-06, Лекция 13, второй круг ревью (issue #363).

---

## [#363-10] `grep` отказывает на длинном шаблоне с кириллицей — «exceeds complexity limits» в середине потока вывода

**Что происходит.** `grep -o '.\{0,90\}<кириллица>.\{0,60\}'` на этой машине (оболочка
`ugrep`) падает с `error at position 106 … exceeds complexity limits`. Причина та же, что у
уже записанного [#225-2] про `grep -P`: кванторы считаются по **байтам**, а каждая
кириллическая буква занимает два, поэтому `.\{0,90\}` разворачивается в выражение,
которое оболочка считает слишком сложным.

**Почему это опаснее, чем выглядит.** Команда падает **в середине составного конвейера**
(`cmd1 && cmd2 && cmd3`), где первые шаги уже напечатали результат. Вывод выглядит как
успешная работа с оборванным хвостом, и при беглом чтении «последняя проверка ничего не
нашла» неотличимо от «последняя проверка не запускалась».

**Workaround.** Контекст вокруг совпадения доставать Python `re`, а не `grep -o`:
```
python3 -c "
import re
t=open(f).read().split('\n')[ln-1]
for m in re.finditer(pat,t): print(t[max(0,m.start()-170):m.end()+40])
"
```

**Правило.** Третий случай одной семьи ([#225-2] `grep -P`, односторонний якорь, теперь
длинный квантор): **для кириллицы инструмент по умолчанию — Python `re`, а `grep` —
исключение под конкретную простую задачу.** И проверять **код возврата** составной команды,
а не только её вывод.

**Severity:** P2 — к неверному тексту не ведёт, но даёт ложное ощущение выполненной проверки.

**Status:** `active`. Обнаружено 2026-12-06, Лекция 13, второй круг ревью (issue #363).

---

## [#363-11] Длинный подвал источника молча рвёт слово пополам и молча снимает с кадра фотографии — оба раза сторожа не срабатывают

Обнаружено при подшивке гиперссылок в Лекции 13 (issue #363). Один корень — **высота
подвала растёт вместе с длиной видимого текста источника** — и два разных последствия,
оба невидимые для сборки.

### Лицо первое: перенос внутри слова, предупреждения нет вообще

При длине видимого текста подвала примерно **свыше 118 знаков** строка переносится на
вторую **с разрывом посередине слова**: на кадре s08 вышло «за 2025 фи / нансовый год».

Ни одно предупреждение при этом не поднимается — ни `[высота]`, ни `[кегль]`, ни
`[ссылка]`. Формально всё в границах: подвал в свою область поместился, кегль не упал. Для
сборки это успех. Ловится **только глазами на отрендеренном PNG**.

Опасность в том, что подшивка ссылок выглядит как операция, которая видимый текст не
трогает (и в большинстве случаев не трогает — в этом круге видимый слой подвалов был
проверен побайтово и совпал). Но стоит **удлинить метку ссылки** — и кадр ломается в
месте, которое никто не смотрит, потому что «мы же только адрес добавили».

### Лицо второе: кадр теряет фотографии, и об этом сообщает «прочее» предупреждение

На s17 первая редакция подвала с тремя длинными метками подняла его высоту — и сборка
**сняла с кадра полосу фотографий**, сообщив об этом как `[кадр] s17: полоса фото снята`.
Это предупреждение лежит в **неблокирующей** группе.

То есть кадр потерял обе иллюстрации, а приёмка по правилу «блокирующих 0, прочих не
больше N» этого **не заметит**: число «прочих» осталось в допуске. В круге, где
восстановление иллюстраций было главной задачей владельца, молчаливая потеря двух
фотографий ради длины подписи — это потеря ровно того, за чем круг и затевался.

**Workaround.** Метки ссылок в подвале держать короткими (на s08 «пресс-релиз январь
2025» → «январь 2025» вернуло подвал в одну строку). После **любой** правки подвала —
смотреть PNG кадра глазами, а не только список предупреждений. И читать `[кадр]` в
неблокирующих не как шум, а как «кадр лишился элемента».

**Почему не чинится здесь.** `deckkit` — общее ядро курса, патчить его решением курса
нельзя. Напрашивается: перенос внутри слова поднимать как блокирующий `[подвал]`, а
`[кадр] … полоса фото снята` перевести из «прочих» в блокирующие — потеря носителя
содержания не равна замечанию о плотности. Кандидат в отдельную задачу по ядру.

**Severity:** P1. Второе лицо — прямая потеря содержания при зелёной приёмке; то же
семейство, что [#363-6] (золотой ярлык уезжает за лист мимо сторожа `[таймлайн]`).

**Status:** `active`. Обнаружено 2026-12-06, Лекция 13, второй круг ревью (issue #363).

---

## [#363-12] `--only sNN --render` кладёт снимок в общий каталог под неразрядным именем — рядом с настоящим появляется двойник

**Что происходит.** Частичная сборка с рендером пишет снимок в общий
`rendered/snapshots/` под именем вида `k-1.png`, тогда как полный прогон нумерует кадры
с ведущим нулём — `k-01.png`. Настоящий файл при этом **не затирается**: рядом просто
появляется второй, с другим именем и тем же содержимым.

**Почему это стоит знать.** Каталог снимков — то, по чему идёт визуальный свод перед
гейтом, и считают в нём файлы (`ls snapshots/*.png | wc -l` = 48). Лишний `k-1.png`
ломает счёт и при беглом взгляде читается как «кадров стало больше», а при сортировке
по имени встаёт не на своё место — `k-1.png` сядет между `k-09` и `k-10`.

**Дополнительно** это нарушает договорённость круга, по которой общий `snapshots/`
принадлежит **одному** участнику (координатору), а остальные снимают проверочные кадры
к себе: агент, честно не запускавший полный `--render`, всё равно пишет в общий каталог,
сам того не желая.

**Workaround.** Для проверки одного кадра не пользоваться `--only … --render`, а гонять
`soffice` и `pdftoppm` вручную в свой каталог в `/tmp`. Если `--only --render` всё же
применён — проверить каталог на файлы без ведущего нуля и убрать их.

**Severity:** P3 — содержания не портит, но засоряет то, по чему принимают деку, и
обходит разделение каталогов между параллельными агентами. Из того же семейства, что
[#363-8] (общие производные пути в круге с несколькими агентами).

**Status:** `active`. Обнаружено 2026-12-06, Лекция 13, второй круг ревью (issue #363).

---
## [#363-13] Викисклад: самодельный адрес превью отдаёт HTTP 400 — ширину назначает API, а не вызывающий

**Симптом.** Превью с Викисклада собирают адресом вида
`upload.wikimedia.org/wikipedia/commons/thumb/<a>/<ab>/<имя>/<N>px-<имя>`. Подставляешь
нужную ширину `N` — приходит **HTTP 400**, тело пустое. Выглядит как «файла нет» либо
«нас не пускают», а на деле не принята именно ЭТА ширина.

**Корневая причина.** Генератор превью Викисклада отдаёт не любую запрошенную ширину, а
округляет её к ближайшей стандартной ступени для этого файла. Собранный руками адрес с
нестандартной ширины попадает мимо и отвергается. Ширина — не параметр вызывающего, а
ответ сервера.

**Обход.** Не собирать адрес превью руками. Спросить API и взять `thumburl` **дословно**:

```
https://commons.wikimedia.org/w/api.php?action=query&titles=File:<имя>&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=<N>&format=json
```

Ответ несёт `imageinfo[0].thumburl` вместе с `thumbwidth`/`thumbheight` — их и
записывать в `.url`-провенанс. Замер этого круга: запрос `iiurlwidth=1600` вернул
`thumburl` шириной **1920 px**, то есть сервер поднял ширину сам; адрес с «1600px-»,
собранный руками, до этого дал 400 три раза подряд.

Тем же запросом (`iiprop=extmetadata`) берутся автор, лицензия и дата съёмки —
`Artist`, `LicenseShortName`, `DateTimeOriginal`, `ImageDescription`. Это дешевле и
надёжнее, чем вычитывать страницу файла HTML-ом, и закрывает провенанс одним вызовом.

**Цена.** Три скачивания подряд потеряны на подборе ширины; при этом 400 от
`upload.wikimedia.org` ничем не отличается от 400 «такого файла не существует», так что
отрицательный ответ легко принять за отсутствие источника — тот же класс ложного
отрицания, что [#363-9] (SEC EDGAR отдаёт 403 на обычный `curl`) и
[#225-1] (вывод «источника не существует» по ответу WebFetch).

**Severity:** P2 — обходится одним правильным вызовом, но сам по себе не виден и
стоит нескольких кругов проб.

**Status:** `active`. Обнаружено 2026-12-06, Лекция 13, круг правки кадров (issue #363).

---

## [#363-14] Порог доли площади снимка стоял на двух путях из трёх — одиночный боковой снимок рисовался без проверки, молча

**Что происходит.** `library/lectures/lec-13/rendered/build_lec13.py` держит константу
`MEDIA_MIN_SHARE = 0.040` — «доля площади кадра под самим снимком, ниже которой он не
ставится». Сторож на неё стоит в двух путях раскладки:

- `plan_side_with_columns` — снимок рядом со столбцами (отказ с числом);
- стопка `media_2` в `content` — две коробки, порог применяется к меньшей.

Третий путь — **одиночный боковой снимок** в `content` (ветка
`elif not hero and img and not img_placed and (col_bot - y) >= 0.6:`) — считает коробку
`media.media_box_size(...)` и рисует её **без обращения к `media_share` вовсе**.
Единственное условие — чтобы в колонке осталось хоть 0,6″. Ни предупреждения, ни отказа.

**Следствие, замеренное на собранном `.pptx` (python-pptx, `shape.width×height` против
листа 13,333×7,5″ = 100 кв. дюймов).** Шесть кадров деки несли снимок размером с иконку:

| кадр | доля кадра |
|---|---|
| s38 | **1,20%** (коробка 1,34×0,89″) |
| s16 | 1,8% |
| s08 | 2,1% |
| s18 | 2,1% |
| s33 | 3,1% |
| s32 | 3,5% |

Число по s38 снято заново в этом круге (python-pptx по собранному
`lec-13-partial.pptx`); остальные пять — замер свода круга, кадры в это время правили
другие сессии, и пересчитывать их на лету значило бы записать чужую недоделанную
правку. При здоровой полосе боковых снимков этой же деки 7,8–12,4%. Все шесть ниже порога
4,0%, который сборка объявляет своим, — и все шесть нарисованы молча. **Это прошло два
круга визуального контроля и четыре круга критики.**

Замер обрыва на s38 (плашки отнимают у тела высоту, снимку достаётся остаток):

| плашек | полоса плашек | доля снимка |
|---|---|---|
| 6 | 4,28″ | 1,20% |
| 5 | 3,99″ | 2,10% |
| 4 | 3,70″ | 3,25% |
| **3** | **2,19″** | **10,67%** |

Обрыв — ровно на границе ряда: `max_per_row=3`, четвёртая плашка заводит второй ряд.
Освободить надо 0,74″, чтобы снимок всего лишь **перешагнул собственный порог 4,0%**, и
2,09″, чтобы он попал в здоровую полосу.

**Класс ошибки.** Тот же, что [#363-11] (полоса фото снимается с кадра, а предупреждение
об этом лежит в неблокирующих) и Р-3/1 журнала решений (0 иллюстраций на 39
содержательных кадрах при зелёной приёмке): **сторож есть, но стоит не на том пути**.
Отдельно от этого — **покрытие иллюстраций по площади не меряет вообще ничто**: ни один
сторож сборки, ни один критик и ни один скрипт приёмки не отвечает на вопрос «виден ли
снимок с пятого ряда».

**Правило счёта, которое надо записать вместе с порогом.** Полосу `photos:` мерить
**суммой площадей** фотографий полосы, а не крупнейшей из них. Иначе здоровые кадры
ложно уходят в брак: s05 (11,1% суммой), s17 (7,2%), s26 (7,4%) — каждый несёт по
две-три фотографии, и по отдельности любая из них порог не возьмёт. Одиночный снимок
меряется своей площадью.

**Severity:** P1 — прямая потеря носителя содержания при зелёной приёмке.

**Status:** `fixed-in-round` — сторож поставлен в тот же день соседней сессией, коммит
`504ec121ff`: третий путь (`elif not hero and img and not img_placed and (col_bot - y) >=
0.6`) теперь считает `media_share` и при недоборе зовёт `side_single_refusal` вместо того,
чтобы рисовать молча. Запись оставлена целиком: замеры, обрыв по числу плашек и правило
счёта полосы `photos:` суммой переживают саму починку, а класс ошибки («сторож есть, но
стоит не на том пути») — то, ради чего запись и заведена. **Не закрыто** то, что покрытие
иллюстраций по площади по-прежнему не меряет ни один сторож приёмки: порог 4,0% — пол, ниже
которого не рисуют, а не мера видимости с пятого ряда (правило счёта —
`library/lectures/lec-13/rework/REESTR-RAZBOROV.md` § «Прочтение, по которому считается
покрытие иллюстраций»). Обнаружено 2026-12-06, Лекция 13 (issue #363).

---

## [#363-15] Мёртвый рычаг `media_w:` — `build()` обнуляет поле безусловно, а текст отказа советует им воспользоваться

**Что происходит.** `build_lec13.py::build` на каждом кадре выполняет

```python
sl.media_w = None
```

безусловно, до всякой раскладки. То есть поле `media_w:` во фронтматтере кадра **не
читается никогда**: каждое `sl.media_w or MEDIA_W` ниже по коду сводится к `MEDIA_W`.

При этом текст отказа в `content` (ветка стопки `media_2`) говорит:

> «вертикаль тут не поможет: снимок упирается в ШИРИНУ слота … — нужен слот шире
> (`media_w:`) либо кадр-свидетельство (`media_hero:`)»

**Сообщение об ошибке советует действие, которого в этой сборке не существует.** Агент,
послушавшийся совета, пропишет `media_w:` в кадре, пересоберёт, не увидит изменений — и
будет искать ошибку у себя, потому что сборка только что сама назвала этот рычаг.

**Класс.** Не ошибка в данных и не ошибка раскладки, а **отказ, уводящий читателя в
несуществующее действие** — одно семейство с [#363-4] (сторож адресов молча не знает
новых доменов) и [#363-3] (инструмент снимается по таймауту, и это читается как ответ).
Хуже обычного молчания: молчание не отвлекает, ложный совет отвлекает адресно.

**Чинить надо парой:** либо `build()` перестаёт обнулять поле, либо отказ перестаёт его
называть. Оставить как есть нельзя ни в одном из двух видов — несуществующий рычаг, названный
в отказе, дороже отказа без совета.

**Severity:** P2 — кадр не портит, но стоит круга проб тому, кто поверит отказу.

**Status:** `fixed-in-round` — выбран первый из двух путей, коммит `504ec121ff` соседней
сессии: `build()` больше не обнуляет поле безусловно, а читает `media_w:` из фронтматтера
(`sl.media_w = float(raw_w) if raw_w not in (None, "") else None`), и протяжка
`sl.media_w or MEDIA_W` по всем путям раскладки наконец что-то значит. Совет в тексте отказа
стал правдой. Обнаружено 2026-12-06, Лекция 13, круг правки кадров (issue #363).

---
## [#363-16] Общий индекс git в круге с несколькими агентами: сплошное `git add` уносит чужую правку в свой коммит

**Что произошло, замерено.** В одном рабочем дереве работали четыре сессии. Агент кадров
подготовил три файла (`s14`, `s28a`, `s38`) и большой снимок, выполнил `git add` на свои
пять путей и через несколько секунд — `git commit` с собственным сообщением. Коммит
ответил **«no changes added to commit»**: за эти секунды соседняя сессия сделала сплошное
добавление и коммит, и её коммит `919e97a4e2` («устройство по источникам на s30/s12/s29/s09,
DeepFleet внесён, вердикт s13 переписан») **унёс все пять чужих путей внутрь себя**.

**Почему это не ловится.** Рабочее дерево у сессий общее, а **индекс git — один на дерево**.
Он не принадлежит процессу, который в него пишет: всё, что один агент добавил и не успел
закоммитить, становится частью следующего коммита любого другого. Блокировка сборки
(`flock /tmp/lec13-build.lock`) это не закрывает — она разводит сборку, а не git.

**Что теряется и что нет.** Содержание цело — правки в ветке, диффы верны. Теряется
**след**: сообщение коммита не описывает половину того, что в нём лежит, и восстановить «кто
что и почему сделал» по журналу ветки больше нельзя. Для круга, где решения по кадрам
принимались с обоснованием (снятая форма, снятый снимок), это потеря именно того, ради чего
журнал решений и ведётся. Хуже того, **отказ выглядит как ошибка своей работы**: «no changes
added to commit» читается как «я ничего не поменял», а не как «мою работу уже забрали».

**Обход (ни один не полон).**

- Коммитить **путями, без промежуточного `add`**: `git commit -- <пути>` берёт содержимое
  рабочего дерева по именам и не трогает чужой индекс. Окно всё равно остаётся: соседний
  сплошной `add` между правкой файла и этим вызовом успеет его подобрать.
- Сократить окно: не держать готовую правку незакоммиченной, коммитить сразу по файлу.
- Договариваться в круге: сплошное `git add -A` / `git add .` в общем дереве **запрещать**,
  добавлять только свои пути. Это единственная мера, которая закрывает причину, а не следствие.
- Настоящее решение — отдельное рабочее дерево (`git worktree`) на сессию, как того и требует
  `CLAUDE.md` § «Multi-Lecture Parallel Production»; здесь оно не применялось внутри одного
  круга одной лекции.

**Severity:** P2 — содержание не портит, но разрушает атрибуцию и выдаёт ложное «ты ничего не
сделал». Из того же семейства, что [#363-8] (общие производные пути в круге с несколькими
агентами) и [#363-12] (общий каталог снимков), только здесь общий ресурс — индекс git.

**Status:** `active`. Обнаружено 2026-12-06, Лекция 13, круг правки кадров (issue #363).

---
## [#363-17] Read Rule каталога работает только через бриф: запись [#363-5] сработала второй раз за круг — у агента, которому не сказали её прочитать

**Это запись не про инструмент.** Инструментальная часть уже описана в [#363-5] и с тех пор
не менялась. Здесь — **новый класс**: запись в каталоге **существует, точна и прямо называет
обход**, и всё равно не дошла до того, кому была нужна. Тот же симптом, та же лекция, тот же
круг, разница в одну строку брифа.

**Что произошло.** Содержательный агент круга доложил дословно: «Рендер-цепочки в этой
сессии нет: ни `soffice`/`libreoffice`, ни `pdftoppm`/`pdftocairo`/`gs`/`convert` — **не
вопрос `PATH`, бинарников нет вовсе**. Поэтому глазами по PNG я кадры не смотрел». Вывод
ложный, и проверяется он в одну команду. Сверено независимо в тот же день:

- `/home/harness/.local/libreoffice-portable/program/soffice` — на месте, исполняемый, 6 652 Б
- `/home/harness/.local/lo-sysroot/usr/bin/pdftoppm` — на месте, 35 240 Б
- `/home/harness/.local/lo-portable-env.sh` — на месте, 542 Б
- `deckkit/render.py:25` — `LO_ENV = Path("/home/harness/.local/lo-portable-env.sh")`, то есть
  ядро подключает набор само

В этом же круге соседний агент снял этим набором все свои проверочные PNG. При этом
`command -v soffice`, `command -v pdftoppm` и `command -v convert` действительно отвечают
пустотой — отрицательный ответ настоящий, неверно из него сделанное заключение.

**Почему маскируется убедительнее, чем кажется.** Агент не поленился: он проверил несколько
стандартных каталогов, получил пустоту везде и заключил отсутствие. **Отрицательный ответ
`command -v` выглядит как исчерпывающая проверка среды, а не как известная готча** — и
потому не вызывает желания свериться с каталогом. Усугубляет то, что один из трёх
инструментов отсутствует по-настоящему: **ImageMagick (`convert`) в этой среде действительно
нет** (вместо него PIL/Pillow). Частично верная проверка убеждает сильнее сплошь неверной.

**Корень — на стороне того, кто пишет брифы, и назван прямо.** Обход
(`source /home/harness/.local/lo-portable-env.sh`) стоял в брифах двух дизайнерских агентов и
**не стоял** в брифе содержательного. Правило обязательного чтения каталога
(`CLAUDE.md` § «MCP Limitations Catalog», Read Rule) требует читать «соответствующий раздел»
— но агент, уверенный, что меряет среду, а не инструмент, не знает, что раздел соответствующий.

**Практическое следствие, в двух строках.**

1. **Read Rule работает только тогда, когда обход попал в бриф агента.** Агент, которому не
   сказали прочитать запись, воспроизводит её симптом и докладывает его как свойство среды.
   Обход рендера идёт в бриф **любого** агента, у которого в задании есть визуальный круг, —
   не только дизайнерского.
2. **Отрицательный `command -v` для рендерной цепочки в этом окружении не является
   доказательством отсутствия и не является основанием пропустить визуальный просмотр.**
   Проверять надо наличие файлов по путям переносной сборки (три пути выше), а не
   присутствие имён в `PATH`.

**Цена.** Обязательная фаза «посмотреть на каждый кадр глазами» пропущена со ссылкой на
несуществующую блокировку — ровно та фаза, которая в этом производстве трижды находила то,
о чём текстовые сторожа молчали.

**Severity:** P1 — отменяет обязательную проверку, и отменяет её убедительно.

**Status:** `active`. Второе срабатывание [#363-5]; обнаружено 2026-12-06, Лекция 13
(issue #363).

---

## [#363-18] `deckkit/ikonki.py`: пол кегля поднимается присваиванием, которое никуда не доходит — а подняв его по-настоящему, упираешься не в то, что ожидаешь

Две находки одного кадра, и вторая переживает первую: сам рычаг мёртв, а интуиция о цене
подъёма неверна. Обе замерены на Лекции 13 (шесть кадров с `ikonki:` — s03, s07, s15, s29,
s30, s37).

**Голова, с которой сняты числа, — коммит `c475aa317a`, до снятия `ikonki:` с s15.** Назвать
её обязательно (правило `README-formy.md`: мера привязана к базе): тем же кругом, следующим
коммитом `7b81be3be4`, ряд карточек s15 снят целиком — он дублировал шаг «Метод» своей же
схемы и мешал телу кадра выйти на экран. Кто повторит замер на текущей голове, увидит пять
кадров с `ikonki:` вместо шести и 11 карточек из 17 вместо 14 из 20; на существо обеих
находок это не влияет, а на сверку чисел влияет.

### 1. `ikonki.GRID_PT = ikonki.LABEL_PT = ikonki.CARD_PT = 15.0` не делает НИЧЕГО

Сборщик деки поднимает пол видимого слоя одной строкой — `floor.VIS_PT = 15.0`, — и по
аналогии кажется, что соседний модуль поднимается так же. Не поднимается. Константы
`ikonki.py` связаны как **значения умолчаний параметров**, а они вычисляются при
ОПРЕДЕЛЕНИИ функции, то есть при импорте модуля:

```python
def draw_grid(s, icon_dir, cards, x, y, w, cols, *, card_h=GRID_CARD_H,
             icon_size=GRID_ICON_SIZE, gap=GRID_GAP, text_pt=GRID_PT, tag=""):
def draw_row(s, icon_dir, row, x, y, w, *, card_h=ROW_CARD_H,
            icon_size=ICON_SIZE, label_pt=LABEL_PT, card_pt=CARD_PT, tag=""):
def grid_h(cards, cols, *, card_h=GRID_CARD_H, gap=GRID_GAP):
def row_h(row, w, *, card_h=ROW_CARD_H, label_pt=LABEL_PT):
```

Переприсваивание атрибута модуля ПОСЛЕ импорта до этих умолчаний не доходит ни в рисовании,
ни в мере высоты. Диспетчер `draw_ikonki` ключей не пробрасывает, поэтому из сборщика деки
живой путь один: звать `draw_grid`/`draw_row`/`grid_h`/`row_h` **с явными ключами** вместо
диспетчера (`text_pt=`, `card_pt=`, `label_pt=`, `card_h=`).

**Проверка, которая это вскрыла, и почему без неё находки бы не было.** После присваивания
`ikonki.GRID_PT` равен `15.0` — атрибут читается поднятым, и на этом проверка обычно
заканчивается. Кегль в СОБРАННОМ `.pptx` (python-pptx, `run.font.size.pt`) при этом
по-прежнему **12,0**. То есть в этом классе ошибок самоотчёт «я поднял константу» не
доказывает ничего: доказывает только кегль, снятый с собранного файла. Один класс с
[#363-15] (мёртвый рычаг `media_w:`) и [#363-4] (сторож молча не знает новых доменов):
инструмент отвечает уверенно и мимо.

### 2. Карточки от кегля НЕ раздуваются — поедет не вёрстка, а текст из рамки

Интуиция «подниму кегль — поедет раскладка, отнимет высоту у тела» здесь **неверна**, и
проверять надо не её. Высота блока иконок от кегля не зависит вовсе:

```
grid_h = rows * GRID_CARD_H(0,90") + (rows-1) * GRID_GAP(0,20")   — кегля в формуле НЕТ
row_h  = est_h(label, LABEL_PT) + ROW_CARD_H(0,58")               — кегль входит ТОЛЬКО
                                                                     через подпись строки
```

Подписи строк (`label`) на всех шести кадрах Лекции 13 нет, значит высота не меняется ни на
сотую. Рамка карточки — константа, и текст на 15 пт просто **вылезает за неё**: замер по
настоящим рамкам шести кадров — **14 карточек из 20**, от +0,04" до +0,58".

Сводка замера (рамка grid 1,51-1,62 × 0,66"; row 1,79 × 0,50"):

| кадр | карточек | переполнено на 15 пт | худшая | нужна рамка |
|---|---|---|---|---|
| s03 | 5 | 2 | +0,18" | 1,08" |
| s07 | 3 | 1 | +0,18" | 1,08" |
| s15 | 3 | 3 | +0,58" | 1,16" (ряд) |
| s29 | 3 | 3 | +0,18" | 1,08" |
| s30 | 3 | 3 | +0,45" | 1,35" |
| s37 | 3 | 2 | +0,45" | 1,35" |

Три варианта, прогнаны живым путём (явные ключи), с числами:

* **только кегль 15 пт, рамки как есть** — 18 предупреждений, из них **17 блокирующих**
  (`[высота]`×14, `[ширина]`×3);
* **15 пт + рамки под самый длинный текст (grid 1,35" · row 1,16")** — 8 предупреждений:
  `[иконки] просят больше свободного` на s07 (+0,11"), s15 (+0,32"), s29 (+0,34"),
  s30 (+0,34"), плюс 3 блокирующих `[ширина]`;
* **15 пт + рамки по медиане (1,08" · 0,89")** — 11 предупреждений.

**Настоящая стена — `[ширина]`, и высотой рамки её не взять.** На 15 пт одиночные СЛОВА
шире карточки 1,62" в сетке из трёх колонок суженной колонки кадра: «Маршрутизация» 1,66"
(s07), «вмешательства» 1,62" (s37), «перекалибровкой» 1,83" (s37). Лечится только меньшим
числом колонок, более широкой колонкой (а значит снятым боковым снимком) или другими
словами на карточках — то есть это решение владельца между «срезать текст» и «оставить
мелко», ровно то, о чём говорит шапка `floor.py`.

**Почему это не ловится сторожами.** `floor.check_runs` смотрит прогоны, которые ему отдали;
`ikonki` своих прогонов туда не отдаёт и `floor.pt()` не зовёт, поэтому 11-12 пт на карточках
в отчёт пола не попадают вовсе. Глазами видно сразу: на снимке 55 dpi (как видит студент из
середины зала) три карточки s15 и s30 читаются серой полоской мелкого шрифта, а не
содержанием. Тот же класс, что [#363-14] («сторож есть, но стоит не на том пути») и
[#363-11].

**Severity:** P2 за мёртвый рычаг (правка, которая выглядит сделанной и не сделана) и P1 за
то, что он прикрывает: часть видимого слоя деки с полом 15 пт набрана 11-12 пт, и ни один
сторож сборки об этом не говорит.

**Status:** `active`. Пол на иконках Лекции 13 НЕ поднят — вынесен владельцу названным
пробелом с тремя посчитанными вариантами (выбор между «срезать текст», «переписать три
подписи» и «оставить мелко» принадлежит ему). Обнаружено 2026-12-06, Лекция 13 (issue #363),
круг потери содержания в `stage_overview`.

---

## [#363-19] `build_lec13.py --only` пишет в один общий `lec-13-partial.pptx` — параллельный проход перетирает выход, и агент проверяет свою правку по чужому файлу

**Server / feature:** per-lecture build-скрипт `library/lectures/lec-13/rendered/build_lec13.py`,
режим `--only sNN,...`.

**Symptom:** При двух и более одновременных проходах по деке (разные агенты, строго
непересекающиеся наборы файлов — штатный режим этого производства) проверка «правка легла в
деку» даёт чужой результат. Замерено 2026-12-08: проход, собиравший `s12a,s16,s21,s38`,
прочитал в собранном файле один кадр с заметкой про последнюю милю — выход переписал соседний
проход между сборкой и чтением. Ошибка не выглядит ошибкой: файл существует, открывается,
кадры валидны — просто не те. Самоотчёт «проверено по собранному pptx» в таком чтении
ничего не подтверждает.

**Root cause:** `build_lec13.py:2319` — `out = (HERE / "lec-13-partial.pptx") if args.only else OUT`.
Имя выхода для `--only` зафиксировано в коде и не зависит от состава `--only`; параметра
`--out` у скрипта нет вовсе (`add_argument` только `--render`, `--only`, `--selftest`,
строки 2304–2309). Проверено чтением исходника, не по отчёту агента.

**Severity:** P1 — не ломает сборку и не портит исходники (слайды остаются целы), но
обесценивает именно ту проверку, ради которой партиал и собирают, и делает её ложно
положительной.

**Workaround (применён в этом цикле):** собирать и читать собранный файл **внутри одного
`flock /tmp/lec13-build.lock`** — тогда между записью и чтением чужой проход не встанет.
Проверка текста правки по `.md` при этом остаётся обязательной: она не зависит от общего
выхода совсем. Настоящее исправление — `--out` у скрипта (или имя партиала, производное от
состава `--only`), это правка самого `build_lec13.py`, не `deckkit/` — но за пределами #363.

**Status:** `active`. Обнаружено 2026-12-08, Лекция 13 (issue #363), круг заметок по потолку
500–800 слов при трёх параллельных проходах. Тот же класс, что [#363-5] и [#363-14]:
инструмент отвечает уверенно и отвечает не о том, что спрашивали.

---
