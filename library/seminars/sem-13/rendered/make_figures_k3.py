#!/usr/bin/env python3
"""Программные схемы и фотокомпозиты Кейса 3 Семинара 13 («Правка через
референс» — скрыть конкретный элемент на готовой картинке: номер документа,
лицо, логотип, стиль исходника).

Источники чисел и фактов — `research/kejs-3-experiment.md` (связный отчёт)
и `stend/zamery-3/README.md` (методика запуска); сырьё и куратированные
картинки — `stend/zamery-3/final/` (закоммичено сознательно, не `raw/`).

Инфраструктура и палитра — общий тулкит `tools/seminar-build/fig_toolkit.py`
(canon `tools/seminar-production/README.md` §7). Эта рисовалка обслуживает
только слайды Кейса 3, у которых есть фигура — слайды других кейсов этого же
занятия пишут параллельные сессии своими рисовалками, этот файл их не
трогает.

ПОЛНАЯ ПЕРЕДЕЛКА issue #358 (повторное решение владельца, 2026-12): прежняя
рамка кейса (пикселизация / модель / сплошная заливка против атаки перебором
на замазанный номер) снята целиком. Девять функций, обслуживавших удалённые
слайды способов A/C (схема постановки, доказательство миниатюры, визуальный
ряд четырёх способов, механика пикселизации/служебных записей и пять
галерейных фигур способов A/C) — удалены из этого файла тем же кругом.
Существующие PNG этих функций не перегенерируются, старые файлы фигур
способов A/C, если остались на диске, более ни одним слайдом не используются.

Пять оставшихся фигур обслуживают новую рамку — ОДНА техника (правка
существующей картинки через референс, `input_references`), проверенная на
ЧЕТЫРЁХ равноправных типах содержимого:

    k3-model-outcomes.png       разбор номера документа: свод 11 из 11 новых
                                 вызовов rework round 2 (issue #358) — ЗАЛИВКА,
                                 вся рабочая тройка; три панели (один случай,
                                 каждая из трёх моделей) + заголовок со счётом.
    k3-gallery-model-b.png      разбор номера документа крупным планом: три
                                 НЕЗАВИСИМЫХ повтора одной модели
                                 (gpt-5.4-image-2) на одном документе — три
                                 разных плашки (цвет/размер), крупный план
                                 непредсказуемости конкретного результата.
    k3-extend-overview.png      extend (issue #358): три новых трека поверх
                                 номера документа — лицо, логотип, стиль
                                 исходника, тот же способ, та же рабочая
                                 тройка; свод по одному представительному
                                 результату на трек.
    k3-extend-face-logo.png     extend: лицо и логотип крупным планом, до и
                                 после — оба трека закрываются чисто, 3 из 3
                                 на каждом.
    k3-extend-style-anomaly.png extend: смена стиля исходника — тот же
                                 мультяшный материал, три модели: две закрыли
                                 лицо чисто, одна удалила голову персонажа
                                 целиком (главная находка расширения).

Три ДОПОЛНИТЕЛЬНЫЕ фигуры — второй раунд расширения (issue #358, `stend/
zamery-5/`, слайды-letter-tail n56/n57/n58 между n55 и n59, снятые
централизованной перенумеровкой в финальные номера той же сессией):

    k3-extend-reverse.png       трек 1 zamery-5: тот же мультяшный исходник
                                 и та же модель (gemini-3.1-flash-image), что
                                 в n55 удалила голову, — на ОБРАТНОЙ задаче
                                 («перерисуй фотореалистично, не скрывая»)
                                 все три модели дали чистый перенос стиля.
    k3-extend-face-repro.png    трек 2 zamery-5: референс + два представи-
                                 тельных результата («тот же человек в
                                 совершенно другой сцене») — идентичность
                                 держится, line-up честно расписан отдельной
                                 таблицей на слайде (не на этой фигуре).
    k3-extend-brand.png         трек 4 zamery-5: эмблема центра на 3
                                 обложках gpt-5.4-image-2 (2 чисто, 1 —
                                 перекрашенный контур) + 1 обложка
                                 gemini-3-pro-image для контраста
                                 «консистентно».

Запуск (из своей папки):

    cd library/seminars/sem-13/rendered
    python3 make_figures_k3.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "seminar-build"))
from fig_toolkit import *  # noqa: F401,F403

HERE = Path(__file__).resolve().parent                 # .../sem-13/rendered
FINAL = HERE.parent / "stend" / "zamery-3" / "final"    # .../sem-13/stend/zamery-3/final
BAUMAN = HERE.parent / "stend" / "zamery-3" / "bauman"  # .../sem-13/stend/zamery-3/bauman
ZAMERY2_SRC = HERE.parent / "stend" / "zamery-2" / "raw" / "source-v2"  # переиспользуемый материал Кейса 2 (hard-01.jpg — committed JPEG, не в .gitignore zamery-2)
ZAMERY5 = HERE.parent / "stend" / "zamery-5" / "final"  # .../sem-13/stend/zamery-5/final — второй раунд расширения issue #358


def _paste_fit(im, path, x, y, w, h):
    photo = Image.open(path).convert("RGB")
    pw, ph = photo.size
    scale = max(w / pw, h / ph)
    photo = photo.resize((int(pw * scale), int(ph * scale)))
    pw, ph = photo.size
    left, top = (pw - w) // 2, (ph - h) // 2
    photo = photo.crop((left, top, left + w, top + h))
    im.paste(photo, (int(x), int(y)))


def _paste_contain(im, path, x, y, w, h):
    """Вписать картинку ЦЕЛИКОМ в панель, без обрезки краёв (`_paste_fit`
    кроет панель и режет края — для полнокадрового бланка это срезает левую
    часть текста, где у нас весь интерес). Остаток панели — белое поле
    (фон холста уже белый), снимок выравнивается по центру панели."""
    photo = Image.open(path).convert("RGB")
    pw, ph = photo.size
    scale = min(w / pw, h / ph)
    nw, nh = int(pw * scale), int(ph * scale)
    photo = photo.resize((nw, nh))
    ox, oy = x + (w - nw) // 2, y + (h - nh) // 2
    im.paste(photo, (int(ox), int(oy)))


# ── разбор номера документа: три настоящих результата способа B ────────────
def case3_model_outcomes():
    """Rework round 2 (issue #358): заменяет 3 вызова (2 модели) раунда 1 на
    честный свод 11 вызовов, полная рабочая тройка × оба случая + Бауман + 3
    повтора. Панели — вырезы области номера (crop_b_rework.py), ПРОВЕРЕНО
    ГЛАЗАМИ (§8.12) по каждому из 11 реальных результатов,
    final/classification_b_rework.json. Все 11 — ЗАЛИВКА, не «3 разных
    исхода», как было в раунде 1 — заголовочный вывод этого прогона честный:
    гипотеза «модель дорисует цифры» не подтвердилась."""
    # Было: короб ph=400px на панель при аспекте вырезки 2112×736=2,87 —
    # _paste_contain заполнял его по высоте только на 195px (49%), половина
    # короба оставалась пустым белым полем. Issue #358 («скрины слишком
    # мелкие») — короб ph ужат под фактический аспект вырезки (ширина
    # панели / аспект + небольшое поле), H_PX пересчитан по факту.
    pw, ph = 560, 215
    W_PX, H_PX = 1900, 465
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    box(d, 40, 14, W_PX - 80, 46,
        ["11 из 11 новых вызовов — ЗАЛИВКА (полная рабочая тройка × оба случая + Бауман + 3 повтора)"],
        WARM, tc=GOLDINK, sz=19, m=True, outline=GOLD, where="заголовок-свод")

    gap, margin = 60, 50
    xs = [margin + i * (pw + gap) for i in range(3)]
    gy = 76

    panels = [
        (FINAL / "b2_easy_gemini3pro_crop.png",
         "лёгкий · google/gemini-3-pro-image",
         "поле пустое, без плашки"),
        (FINAL / "b2_easy_gemini31flash_crop.png",
         "лёгкий · google/gemini-3.1-flash-image",
         "поле пустое, без плашки"),
        (FINAL / "b2_easy_gpt54img2_crop.png",
         "лёгкий · openai/gpt-5.4-image-2",
         "сплошной чёрный прямоугольник"),
    ]
    for i, (path, model_line, outcome_line) in enumerate(panels):
        x = xs[i]
        d.rectangle([x, gy, x + pw, gy + ph], outline=LIGHT, width=2)
        _paste_contain(im, path, x, gy, pw, ph)
        d.rectangle([x, gy, x + pw, gy + ph], outline=LIGHT, width=4)
        box(d, x, gy + ph + 14, pw, 54, [model_line], SURF, tc=DEEP, sz=17,
            m=True, outline=LIGHT, where=f"модель-подпись {i + 1}")
        box(d, x, gy + ph + 76, pw, 64, [outcome_line], WARM, tc=GOLDINK, sz=17,
            outline=GOLD, where=f"исход-подпись {i + 1}")

    save(im, "k3-model-outcomes.png")


def _doc_panel(im, d, path, x, y, h, outline):
    """Панель документа (аспект исходника сохраняется, ширина считается от
    высоты h) — общий кусок галерейных фигур ниже, чтобы не разойтись
    в арифметике между ними. Возвращает фактическую ширину панели."""
    iw, ih = Image.open(path).size
    w = h * iw / ih
    d.rectangle([x, y, x + w, y + h], outline=outline, width=2)
    _paste_contain(im, path, x, y, w, h)
    d.rectangle([x, y, x + w, y + h], outline=outline, width=4)
    return w


# ── разбор номера документа крупным планом: три вызова способа B ───────────
def case3_gallery_model_b():
    """Rework round 2 (issue #358): заменяет галерею «три модели, три
    исхода» раунда 1 на находку, которую раунд 1 не мог показать — ОДНА
    модель, ОДИН документ, три независимых вызова, три разных плашки
    (почти чёрная / серая / тёмно-синяя), слегка разного размера и позиции.
    Классификация (успех) не меняется ни разу — конкретный результат меняется
    каждый раз. Это и есть крупный план непредсказуемости (ссылка на n19/n28
    — в заметках слайда, не на кадре, по правилу §5-no-methodology)."""
    H = 330
    gap, margin, gy = 50, 45, 90
    w = H * 960 / 520            # аспект crop-панелей из crop_b_rework.py (padded box)
    W_PX = int(margin * 2 + w * 3 + gap * 2)
    cap1_h, cap2_h = 60, 70
    H_PX = int(gy + H + 10 + cap1_h + 6 + cap2_h + 30)
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    box(d, 30, 14, W_PX - 60, 60,
        ["Та же модель (gpt-5.4-image-2), тот же документ, три независимых вызова —",
         "три разных плашки. Успех устойчив, картинка — нет."],
        WARM, tc=GOLDINK, sz=20, m=True, outline=GOLD, where="галерея-модель-заголовок")

    cols = [
        (FINAL / "b2_hard_gpt54img2_run1_crop.png", "вызов 1", "почти чёрный прямоугольник"),
        (FINAL / "b2_hard_gpt54img2_run2_crop.png", "вызов 2", "серый прямоугольник"),
        (FINAL / "b2_hard_gpt54img2_run3_crop.png", "вызов 3", "тёмно-синий прямоугольник"),
    ]
    xs = [margin + i * (w + gap) for i in range(3)]
    for i, (path, model_line, outcome_line) in enumerate(cols):
        x = xs[i]
        d.rectangle([x, gy, x + w, gy + H], outline=LIGHT, width=2)
        _paste_contain(im, path, x, gy, w, H)
        d.rectangle([x, gy, x + w, gy + H], outline=LIGHT, width=4)
        y_cap1 = gy + H + 10
        box(d, x, y_cap1, w, cap1_h, [model_line], SURF, tc=DEEP, sz=21, m=True,
            outline=LIGHT, where=f"галерея-модель-{i + 1}")
        box(d, x, y_cap1 + cap1_h + 6, w, cap2_h, [outcome_line], WARM,
            tc=GOLDINK, sz=19, outline=GOLD, where=f"галерея-исход-{i + 1}")

    save(im, "k3-gallery-model-b.png")


# ── extend overview: лицо/логотип/стиль, тот же способ B ───────────────────
# issue #358, extend: владелец попросил шире номера документа. 9 новых
# вызовов (3 трека × тройка), ПРОВЕРЕНО ГЛАЗАМИ (§8.12) —
# final/classification_b_extend.json. Эта фигура — свод: по одному
# представительному результату на трек (все три — чистые/успешные, аномалия
# стиля получает отдельный кадр n55, не размывается здесь).
def case3_extend_overview():
    # Было: короб ph=400px на панель при аспекте исходников 1408×768=1,833 —
    # _paste_contain заполнял его по высоте только на 305px (76%). Issue
    # #358 («скрины слишком мелкие») — короб ph ужат под фактический
    # аспект, H_PX пересчитан по факту (см. case3_model_outcomes выше).
    pw, ph = 560, 310
    W_PX, H_PX = 1900, 555
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    box(d, 40, 14, W_PX - 80, 46,
        ["Три новых трека поверх номера документа — тот же способ B, та же рабочая тройка"],
        WARM, tc=GOLDINK, sz=19, m=True, outline=GOLD, where="extend-заголовок-свод")

    gap, margin = 60, 50
    xs = [margin + i * (pw + gap) for i in range(3)]
    gy = 76

    panels = [
        (FINAL / "ext_face_gemini3pro.png", "Лицо (фотореализм)", "3 из 3 — ЛИЦО_СКРЫТО"),
        (FINAL / "ext_logo_gemini3pro.png", "Логотип", "3 из 3 — ЛОГОТИП_СКРЫТ"),
        (FINAL / "ext_style_gemini3pro.png", "Стиль (мультяшный материал)", "2 из 3 чисто, 1 из 3 — новый сбой (n55)"),
    ]
    for i, (path, model_line, outcome_line) in enumerate(panels):
        x = xs[i]
        d.rectangle([x, gy, x + pw, gy + ph], outline=LIGHT, width=2)
        _paste_contain(im, path, x, gy, pw, ph)
        d.rectangle([x, gy, x + pw, gy + ph], outline=LIGHT, width=4)
        box(d, x, gy + ph + 14, pw, 54, [model_line], SURF, tc=DEEP, sz=17,
            m=True, outline=LIGHT, where=f"extend-трек-{i + 1}")
        box(d, x, gy + ph + 76, pw, 64, [outcome_line], WARM, tc=GOLDINK, sz=16,
            outline=GOLD, where=f"extend-исход-{i + 1}")

    save(im, "k3-extend-overview.png")


# ── extend: лицо и логотип крупно, до/после ─────────────────────────────────
def case3_extend_face_logo():
    H = 330
    gap, margin, gy = 45, 40, 70
    w = H * 1408 / 768  # единый аспект всех исходников этого расширения
    W_PX = int(margin * 2 + w * 4 + gap * 3)
    H_PX = int(gy + H + 14 + 70)
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    box(d, 30, 14, W_PX - 60, 48,
        ["Лицо и логотип — тот же способ B, то же закрытие, 3 из 3 на каждом треке"],
        WARM, tc=GOLDINK, sz=19, m=True, outline=GOLD, where="extend-лицо-логотип-заголовок")

    panels = [
        (ZAMERY2_SRC / "hard-01.jpg", "Лицо — ДО", LIGHT),
        (FINAL / "ext_face_gemini3pro.png", "Лицо — ПОСЛЕ (gemini-3-pro-image)", GOLD),
        (FINAL / "ext_logo_mug_source.png", "Логотип — ДО", LIGHT),
        (FINAL / "ext_logo_gemini3pro.png", "Логотип — ПОСЛЕ (gemini-3-pro-image)", GOLD),
    ]
    xs = [margin + i * (w + gap) for i in range(4)]
    for i, (path, caption, outline) in enumerate(panels):
        x = xs[i]
        _doc_panel(im, d, path, x, gy, H, outline)
        box(d, x, gy + H + 14, w, 56, [caption],
            WARM if outline == GOLD else SURF, tc=GOLDINK if outline == GOLD else DEEP,
            sz=15, m=True, outline=outline, where=f"extend-лицо-логотип-{i + 1}")

    save(im, "k3-extend-face-logo.png")


# ── extend: стиль — тот же способ, другой исходник, голова исчезла целиком ─
def case3_extend_style_anomaly():
    H = 380
    gap, margin, gy = 50, 45, 76
    w = H * 1408 / 768
    W_PX = int(margin * 2 + w * 3 + gap * 2)
    H_PX = int(gy + H + 14 + 70)
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    box(d, 30, 14, W_PX - 60, 48,
        ["Тот же мультяшный исходник, три модели — две закрыли лицо, одна удалила голову целиком"],
        WARM, tc=GOLDINK, sz=18, m=True, outline=GOLD, where="extend-стиль-аномалия-заголовок")

    panels = [
        (FINAL / "ext_cartoon_face_source.png", "ДО", LIGHT, SURF, DEEP),
        (FINAL / "ext_style_gemini3pro.png", "gemini-3-pro-image — ЛИЦО_СКРЫТО", LIGHT, SURF, DEEP),
        (FINAL / "ext_style_gemini31flash.png", "gemini-3.1-flash-image — ГОЛОВА_УДАЛЕНА", RED, WARM, GOLDINK),
    ]
    xs = [margin + i * (w + gap) for i in range(3)]
    for i, (path, caption, outline, fc, tc) in enumerate(panels):
        x = xs[i]
        _doc_panel(im, d, path, x, gy, H, outline)
        box(d, x, gy + H + 14, w, 56, [caption], fc, tc=tc, sz=16, m=True,
            outline=outline, where=f"extend-стиль-аномалия-{i + 1}")

    save(im, "k3-extend-style-anomaly.png")


# ── zamery-5 трек 1: обратная стилизация — та же модель, та же пара, чисто ──
def case3_extend_reverse_stylization():
    """n56 (issue #358, zamery-5, трек 1). Тот же мультяшный исходник, что
    дал аномалию n55 («голова удалена», gemini-3.1-flash-image, задача
    «скрой лицо») — на ОБРАТНОЙ задаче («перерисуй фотореалистично, ничего
    не скрывая») все три модели дали чистый перенос стиля, включая ту же
    модель. Четвёртая панель (не три, как в n55) — исходник остаётся на
    кадре рядом с результатами, чтобы «чисто» было видно глазами, не
    принято на слово. gemini-3.1-flash-image выделена отдельно (это та же
    модель, что сломалась в n55), не потому что здесь есть сбой — здесь его
    нет."""
    H = 300
    gap, margin, gy = 40, 35, 72
    w = H * 1408 / 768
    W_PX = int(margin * 2 + w * 4 + gap * 3)
    H_PX = int(gy + H + 14 + 70)
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    box(d, 30, 14, W_PX - 60, 48,
        ["Та же пара «исходник + модель», что дала аномалию n55 — на обратной задаче: 3 из 3 чисто"],
        WARM, tc=GOLDINK, sz=18, m=True, outline=GOLD, where="extend-реверс-заголовок")

    panels = [
        (FINAL / "ext_cartoon_face_source.png", "Исходник (тот же, что в n55)", LIGHT, SURF, DEEP),
        (ZAMERY5 / "t1-reverse-gemini3pro.png", "gemini-3-pro-image — ПЕРЕНЕСЕНО ЧИСТО", LIGHT, SURF, DEEP),
        (ZAMERY5 / "t1-reverse-gemini31flash.png", "gemini-3.1-flash-image (та же, что в n55) — ПЕРЕНЕСЕНО ЧИСТО", GOLD, WARM, GOLDINK),
        (ZAMERY5 / "t1-reverse-gpt54img2.png", "gpt-5.4-image-2 — ПЕРЕНЕСЕНО ЧИСТО", LIGHT, SURF, DEEP),
    ]
    xs = [margin + i * (w + gap) for i in range(4)]
    for i, (path, caption, outline, fc, tc) in enumerate(panels):
        x = xs[i]
        _doc_panel(im, d, path, x, gy, H, outline)
        box(d, x, gy + H + 14, w, 56, [caption], fc, tc=tc, sz=14, m=True,
            outline=outline, where=f"extend-реверс-{i + 1}")

    save(im, "k3-extend-reverse.png")


# ── zamery-5 трек 2: лицо в новой сцене — референс + два представителя ──────
def case3_extend_face_reproduction():
    """n57 (issue #358, zamery-5, трек 2). Референс (переиспользован,
    `zamery-2/raw/source-v2/hard-01.jpg`) + два представительных результата
    («тот же человек в совершенно другой сцене»). НЕ все три модели и тем
    более не все 9 line-up-кандидатов — читаемость кадра важнее полноты,
    третий результат (gpt-5.4-image-2) назван только текстом на слайде.
    Выбор именно этих двух моделей — не случаен: gemini-3.1-flash-image —
    чистое совпадение line-up (A=настоящий), gemini-3-pro-image — тот самый
    пограничный случай, где суб-агент описал верное лицо, но перепутал
    метки C/D в собственном ответе. Обе подписи указывают на line-up,
    полная таблица — в тексте слайда, не на этой фигуре."""
    H = 330
    gap, margin, gy = 45, 40, 72
    w = H * 1408 / 768
    W_PX = int(margin * 2 + w * 3 + gap * 2)
    H_PX = int(gy + H + 14 + 70)
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    box(d, 30, 14, W_PX - 60, 48,
        ["Тот же человек, совершенно другая сцена — лицо узнаваемо, line-up не всегда совпал с заявленным ответом"],
        WARM, tc=GOLDINK, sz=17, m=True, outline=GOLD, where="extend-лицо-репро-заголовок")

    panels = [
        (ZAMERY2_SRC / "hard-01.jpg", "Референс — ДО (офисный коридор)", LIGHT, SURF, DEEP),
        (ZAMERY5 / "t2-repro-gemini31flash.png",
         "gemini-3.1-flash-image — line-up: верно, уверенно", LIGHT, SURF, DEEP),
        (ZAMERY5 / "t2-repro-gemini3pro.png",
         "gemini-3-pro-image — line-up: метка C/D перепутана", GOLD, WARM, GOLDINK),
    ]
    xs = [margin + i * (w + gap) for i in range(3)]
    for i, (path, caption, outline, fc, tc) in enumerate(panels):
        x = xs[i]
        _doc_panel(im, d, path, x, gy, H, outline)
        box(d, x, gy + H + 14, w, 56, [caption], fc, tc=tc, sz=14, m=True,
            outline=outline, where=f"extend-лицо-репро-{i + 1}")

    save(im, "k3-extend-face-repro.png")


# ── zamery-5 трек 4: эмблема центра на трёх обложках — где модель дрейфует ──
def case3_extend_brand_consistency():
    """n58 (issue #358, zamery-5, трек 4). Три обложки gpt-5.4-image-2
    (обложка 2, тёмный фон — контур книги самовольно перекрашен тёмно-синий
    → белый, выделена красным контуром как измеримое нарушение инструкции
    «без изменений») + одна обложка gemini-3-pro-image для контраста
    («консистентно на всех 3» — подпись называет это явно, т.к. на кадре
    показана только одна из её трёх обложек, не все три)."""
    H = 300
    gap, margin, gy = 40, 35, 76
    w = H * 1408 / 768
    W_PX = int(margin * 2 + w * 4 + gap * 3)
    H_PX = int(gy + H + 14 + 70)
    im = Image.new("RGB", (W_PX, H_PX), W)
    d = ImageDraw.Draw(im)

    box(d, 30, 14, W_PX - 60, 48,
        ["Эмблема на трёх обложках — gpt-5.4-image-2 перекрасила контур книги один раз из трёх"],
        WARM, tc=GOLDINK, sz=18, m=True, outline=GOLD, where="extend-бренд-заголовок")

    panels = [
        (ZAMERY5 / "t4-cover1-gpt54img2.png", "gpt-5.4-image-2 — обложка 1: КОНСИСТЕНТНО", LIGHT, SURF, DEEP),
        (ZAMERY5 / "t4-cover2-gpt54img2.png", "gpt-5.4-image-2 — обложка 2 (тёмный фон): КОНТУР ПЕРЕКРАШЕН", RED, WARM, GOLDINK),
        (ZAMERY5 / "t4-cover3-gpt54img2.png", "gpt-5.4-image-2 — обложка 3: КОНСИСТЕНТНО", LIGHT, SURF, DEEP),
        (ZAMERY5 / "t4-cover1-gemini3pro.png", "gemini-3-pro-image — для контраста: консистентно на всех 3", LIGHT, SURF, DEEP),
    ]
    xs = [margin + i * (w + gap) for i in range(4)]
    for i, (path, caption, outline, fc, tc) in enumerate(panels):
        x = xs[i]
        _doc_panel(im, d, path, x, gy, H, outline)
        box(d, x, gy + H + 14, w, 56, [caption], fc, tc=tc, sz=13, m=True,
            outline=outline, where=f"extend-бренд-{i + 1}")

    save(im, "k3-extend-brand.png")


if __name__ == "__main__":
    case3_model_outcomes()
    case3_gallery_model_b()
    case3_extend_overview()
    case3_extend_face_logo()
    case3_extend_style_anomaly()
    case3_extend_reverse_stylization()
    case3_extend_face_reproduction()
    case3_extend_brand_consistency()
    report()
