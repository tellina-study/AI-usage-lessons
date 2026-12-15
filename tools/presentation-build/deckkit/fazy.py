# -*- coding: utf-8 -*-
"""КОНВЕЙЕР СО СКОБКАМИ ФАЗ `fazy:` — длинный конвейер, сгруппированный в
фазы, с подсветкой «где вошла модель».

Перенос приёма §2.7 из `library/lectures/lec-08/rework-v5/PERENOS-PRIYOMOV.md`.
В образце (`media/s03`, `media/s10`) восемь-девять стадий лежат рядом, часть
подсвечена золотом (туда вошла модель), а ряд сгруппирован скобками в фазы —
«Поиск облика» / «Подготовка» / «Использование» — с фигурной скобкой снизу и
выводом, к чему это ведёт: «Людям остаются самые дорогие инженерные стадии».

ЧТО ЭТА ФОРМА УТВЕРЖДАЕТ: не порядок внутри фазы (его утверждает обычная
схема рядами, `scheme.py`) и не устройство (это `arhitektura.py`), а
РАСПРЕДЕЛЕНИЕ — в какую фазу модель вошла, в какую нет, и чем это
оборачивается (`itog`).

ПРЕДЕЛ «ЧЕТЫРЕ КЛЕТКИ В РЯДУ» ДЕРЖИТСЯ НА КАЖДОЙ ФАЗЕ ОТДЕЛЬНО, А НЕ НА
КОНВЕЙЕРЕ ЦЕЛИКОМ — и в этом весь смысл формы (§2.7 переноса): «девять шагов
это три группы по три, а не лента из девяти». Поэтому фазы рисуются СВОИМИ
рядами (стрелка идёт только ВНУТРИ фазы), а между фазами — скобка и зазор,
а не стрелка: иначе форма тайком собрала бы ровно ту длинную ленту, от
которой заведена. Фаза с пятью шагами называется `[фазы]`, а не ужимается
кеглем — ровно как у `arhitektura.py`.

ЗОЛОТО ЗДЕСЬ — ЗАЛИВКА КЛЕТКИ, А НЕ ТЕКСТ (правило перевода §1 того же
файла): `#F0AB00` текстом на светлом даёт 1,99 : 1 при пороге 3,0. Клетка
`model_in` — золотая заливка, текст `#21295C` поверх (6,85 : 1). Скобка фазы
и её подпись — не золото: `#1C7293` (обводка) и `#065A82` (подпись), они
называют группу, а не выделяют её.

Контракт фронтматтера:

    fazy:
      groups:
        - head: "Поиск облика"
          steps: ["Блокинг и первая форма", "Набросок текстур",
                  "Предварительное освещение"]
          model_in: [0]            # НОМЕРА шагов с нуля, где была модель
        - head: "Подготовка"
          steps: ["Ретопология", "Развёртка", "Риггинг"]
        - head: "Использование"
          steps: ["Анимация", "Физика", "Рендер"]
      itog: "людям остаются самые дорогие инженерные стадии"

Легенды форма не рисует: какая клетка золотая — видно по самой клетке, а
вторая подпись того же смысла читалась бы повтором, а не разъяснением
(README-formy, договор формы, п. 4 — «ничего не утверждать по умолчанию», и
здесь симметрично: ничего не ОБЪЯСНЯТЬ дважды).
"""
from dataclasses import dataclass

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from . import floor, metrics, prims, report
from .theme import DEEP, GOLD, LIGHT, MID, PAD_IN, SURFACE

FAZY_KEYS = {"groups", "itog"}
GROUP_KEYS = {"head", "steps", "model_in"}


@dataclass(frozen=True)
class FazyStyle:
    pad: float = PAD_IN             # поле внутри клетки, см. `theme`
    # ВЕРТИКАЛЬНЫЙ отступ НЕ сведён к `PAD_IN` нарочно, и это названо, а не
    # умолчано. Находка владельца — про ЛЕВЫЕ ВЕРТИКАЛИ («границы не бьются
    # на слайде»), то есть про горизонталь; вертикальный отступ ни одной
    # вертикали не двигает. А поднять его с прежнего значения до 0,30"
    # значит отнять у кадра высоту — замерено на этом же круге: сведение
    # обоих отступов разом дало девять блокирующих `[высота]` на шестнадцати
    # кадрах при замороженном содержании. Горизонталь сведена, вертикаль
    # оставлена, обмен назван.
    vpad: float = 0.12              # внутри клетки СВЕРХУ и СНИЗУ
    # ОСТРИЁ ВМЕСТО ОТДЕЛЬНОЙ СТРЕЛКИ (круг R5 пробы). Было: прямоугольник,
    # просвет, отдельная фигура-стрелка, просвет, прямоугольник — три фигуры
    # на один переход, и порядок внутри фазы утверждала СРЕДНЯЯ из них. Стало:
    # клетка сама указывает вперёд (`homePlate` первая, `chevron` дальше), и
    # порядок утверждает тело клетки. Замер, ради которого это делается: в
    # доставленной деке Лекции 7 таких отдельных стрелок 189 штук из 2552
    # фигур — каждая тринадцатая фигура колоды существует, чтобы сказать
    # «дальше направо».
    #
    # `point_w` — ГЛУБИНА острия в дюймах. В дюймах, а не долей, нарочно: доля
    # у этой геометрии считается от КОРОТКОЙ стороны клетки, то есть от её
    # высоты, а высота набирается текстом — остриё поехало бы вслед за самым
    # длинным шагом, и соседние фазы разъехались бы по глубине без всякой
    # причины. Соседние клетки НАХЛЁСТЫВАЮТСЯ ровно на эту глубину: остриё
    # предыдущей входит в вырез следующей, и шва между ними не остаётся.
    point_w: float = 0.20
    group_gap: float = 0.32         # просвет между фазами (без стрелки)
    cell_hi: float = 14.5
    cell_lo: float = 12.0           # пол видимого слоя, см. `floor.py`
    cell_rows: int = 3
    cell_ls: float = 1.14
    cell_min_h: float = 0.80
    label_pt: float = 13.0          # пол видимого слоя
    label_gap: float = 0.07         # подпись фазы — скобка
    label_rows: int = 2
    label_ls: float = 1.10
    bracket_line_h: float = 0.024
    bracket_tick: float = 0.09      # скобка — верх клеток
    itog_pt: float = 15.0
    itog_ls: float = 1.16
    itog_gap: float = 0.20          # клетки — плашка итога (считая связку)
    itog_pad: float = PAD_IN  # одно число ядра, см. `theme.PAD_IN`
    itog_vpad: float = 0.16   # у итоговой полосы — СВЕРХУ и СНИЗУ
    tie_w: float = 0.022
    tie_min: float = 0.10
    max_groups: int = 4
    min_groups: int = 2
    max_steps: int = 4
    min_steps: int = 2
    min_cell_w: float = 1.00


DEFAULT = FazyStyle()


# ── разбор поля ─────────────────────────────────────────────────────


def fazy_of(sl, st=DEFAULT):
    """Поле `fazy` → разобранный конвейер или None.

    Чужая форма поля не роняет сборку: она называется `[фазы]`, и кадр
    собирается без схемы — тот же договор, что у `arhitektura_of`."""
    raw = sl.meta.get("fazy")
    sid = sl.sid
    if raw in (None, "", [], {}):
        return None
    if not isinstance(raw, dict):
        report.warn(f"[фазы] {sid}: поле `fazy` — {type(raw).__name__}, а "
                    "должно быть groups/itog")
        return None
    unknown = sorted(set(raw) - FAZY_KEYS)
    if unknown:
        report.warn(f"[фазы] {sid}: ключ(и) {' · '.join(unknown)} ядро не "
                    "читает, и на кадре он не скажется ничем")
    gg = raw.get("groups")
    if not isinstance(gg, list) or not gg:
        report.warn(f"[фазы] {sid}: в `fazy` нет `groups` — конвейеру "
                    "нечего показывать")
        return None
    groups = []
    for i, g in enumerate(gg, 1):
        if not isinstance(g, dict):
            report.warn(f"[фазы] {sid}: фаза {i} не head/steps/model_in")
            continue
        unknown = sorted(set(g) - GROUP_KEYS)
        if unknown:
            report.warn(f"[фазы] {sid}: фаза {i} — ключ(и) "
                        f"{' · '.join(unknown)} ядро не читает")
        head = str(g.get("head") or "").strip()
        if not head:
            report.warn(f"[фазы] {sid}: у фазы {i} нет `head` — "
                        "безымянная скобка ничего не называет")
            continue
        steps = [str(x).strip() for x in (g.get("steps") or [])
                 if str(x).strip()]
        if not steps:
            report.warn(f"[фазы] {sid}: у фазы «{head}» нет `steps`")
            continue
        mi_raw = g.get("model_in") or []
        if not isinstance(mi_raw, (list, tuple)):
            report.warn(f"[фазы] {sid}: у фазы «{head}» `model_in` — "
                        f"{type(mi_raw).__name__}, а должен быть список "
                        "номеров шагов")
            mi_raw = []
        model_in = set()
        for v in mi_raw:
            try:
                iv = int(v)
            except (TypeError, ValueError):
                report.warn(f"[фазы] {sid}: у фазы «{head}» в `model_in` "
                            f"значение «{v}» не целое число шага")
                continue
            if not 0 <= iv < len(steps):
                report.warn(
                    f"[фазы] {sid}: у фазы «{head}» `model_in` называет шаг "
                    f"{iv}, а шагов {len(steps)} (считая с нуля, крайний — "
                    f"{len(steps) - 1}) — подсветка уйдёт мимо клетки")
                continue
            model_in.add(iv)
        groups.append({"head": head, "steps": steps, "model_in": model_in})
    if not groups:
        return None
    return {"groups": groups, "itog": str(raw.get("itog") or "").strip()}


# ── мера ────────────────────────────────────────────────────────────


def _longest(text, f):
    return max(text.split(), key=lambda x: metrics.text_w(x, f, True),
               default="")


def cell_w(d, w, st=DEFAULT):
    """Ширина клетки — ОДНА на весь конвейер: клетки разных фаз остаются
    частями одного конвейера, а не разными по весу вставками."""
    ns = [len(g["steps"]) for g in d["groups"]]
    total_cells = sum(ns)
    total_joins = sum(n - 1 for n in ns)      # стыки ВНУТРИ фаз
    # Стык теперь НАХЛЁСТ, а не просвет со стрелкой: он ширину не отнимает,
    # а ВОЗВРАЩАЕТ. Знак в этой строке и есть вся правка меры — перепутать
    # его значит получить клетки уже прежних там, где они обязаны стать шире.
    room = w - (len(ns) - 1) * st.group_gap + total_joins * st.point_w
    return max(0.1, room / max(total_cells, 1))


def group_w(n, cw, st=DEFAULT):
    return n * cw - (n - 1) * st.point_w


def _iw(cw, st, first=False):
    """Ширина ТЕКСТА в клетке: поля плюс остриё — ОДНО у первой клетки фазы,
    ДВА у остальных.

    Разное число острий у разных клеток — не поблажка первой, а то, как эти
    фигуры устроены: у `homePlate` остриё только справа, у `chevron` справа
    остриё и слева вырез, и оба отнимают строку. Мерить всех по худшему
    случаю было бы проще и соврало бы на целое остриё: замерено на служебном
    кадре формы — «Ретопология» (первая клетка своей фазы) при одном острие
    получает 1,19", при двух 0,97", а слову нужно 1,05". То есть разница
    ровно между «влезает» и предупреждением о разрыве посреди корня.

    `first` — не «номер клетки», а ВИД фигуры: тот же признак, по которому
    `draw_fazy` выбирает между `homePlate` и `chevron`. Одно место на меру и
    на рисование — иначе мера опишет не ту фигуру, которую нарисуют."""
    eat = st.point_w if first else 2 * st.point_w
    return max(0.3, (cw - 2 * st.pad - eat) * metrics.W_SAFE)


def _steps_iw(d, cw, st):
    """Пары «шаг → ширина его текста» по всему конвейеру, в одном месте.

    Заведена, чтобы кегль (`cell_size`), высота (`cell_h`), сторож
    (`check_fazy`) и рисование брали ширину шага ОДНИМ способом. Три копии
    условия «первая ли это клетка фазы» разойдутся на первой же правке
    глубины острия."""
    out = []
    for g in d["groups"]:
        for si, step in enumerate(g["steps"]):
            out.append((step, _iw(cw, st, first=(si == 0))))
    return out


def cell_size(d, w, st=DEFAULT):
    """Один кегль на ВСЕ клетки, по той же причине, что у `arhitektura.head_size`."""
    cw = cell_w(d, w, st)
    pairs = _steps_iw(d, cw, st)
    f = st.cell_hi
    while f > st.cell_lo:
        ok = True
        for t, iw in pairs:
            if metrics.n_lines(t, f, iw, True) > st.cell_rows or \
                    metrics.text_w(_longest(t, f), f, True) > iw * 72.0:
                ok = False
                break
        if ok:
            break
        f -= 0.5
    return f


def _cell_line_h(f, st):
    return f * st.cell_ls * metrics.LH / 72.0 * metrics.SAFE


def cell_h(d, w, st=DEFAULT):
    cw = cell_w(d, w, st)
    f = cell_size(d, w, st)
    best = st.cell_min_h
    for t, iw in _steps_iw(d, cw, st):
        h = 2 * st.vpad + min(st.cell_rows, metrics.n_lines(t, f, iw, True)) \
            * _cell_line_h(f, st)
        best = max(best, h)
    return best


def label_h(d, w, st=DEFAULT):
    cw = cell_w(d, w, st)
    best = 0.0
    for g in d["groups"]:
        gw = group_w(len(g["steps"]), cw, st)
        best = max(best, metrics.est_h(g["head"], st.label_pt, max(0.3, gw),
                                        st.label_ls, True))
    return best


def _itog_h(d, w, st=DEFAULT):
    if not d["itog"]:
        return 0.0
    iw = max(0.3, w - 2 * st.itog_pad)
    return (st.itog_gap + 2 * st.itog_vpad
            + metrics.est_h(d["itog"], st.itog_pt, iw, st.itog_ls, True))


def fazy_h(d, w, st=DEFAULT):
    """Высота формы — она же то, что форма отнимает у тела кадра. Мера и
    рисование берут числа отсюда, из одного места: две формулы одного числа
    расходятся на первой правке."""
    h = (label_h(d, w, st) + st.label_gap + st.bracket_line_h
         + st.bracket_tick + cell_h(d, w, st))
    return h + _itog_h(d, w, st)


# ── сторож ──────────────────────────────────────────────────────────


def check_fazy(sid, d, w, st=DEFAULT):
    """`[фазы]`: фаз больше предела · фаза одна · шагов в фазе больше
    предела · шаг один · клетка тесная · слово шире клетки · строка разбора
    не влезает · подпись фазы не влезает · итог растянулся в абзац."""
    g = len(d["groups"])
    if g > st.max_groups:
        report.warn(
            f"[фазы] {sid}: фаз {g} (> {st.max_groups}) — предел «четыре "
            "клетки в ряду» держится и на числе фаз: лента фаз читается "
            "тем же длинным конвейером, от которого форма заведена")
    if g < st.min_groups:
        report.warn(
            f"[фазы] {sid}: фаза одна — группировка начинается от двух фаз; "
            "одна фаза это просто ряд, и для неё есть `scheme:`")
    for grp in d["groups"]:
        n = len(grp["steps"])
        if n > st.max_steps:
            report.warn(
                f"[фазы] {sid}: у фазы «{grp['head']}» шагов {n} "
                f"(> {st.max_steps}) — владелец, 2026-10-08: «не надо вот "
                "этот длинный пайплайн». Пятый шаг не ужимают кеглем — "
                "фазу делят на две")
        if n < st.min_steps:
            report.warn(
                f"[фазы] {sid}: у фазы «{grp['head']}» шаг один — фаза из "
                "одного шага не группировка, это клетка без скобки")
    cw = cell_w(d, w, st)
    if cw < st.min_cell_w:
        report.warn(
            f"[фазы] {sid}: клетка вышла {cw:.2f}\" (< {st.min_cell_w:.2f}\") "
            "— фаз и шагов в них больше, чем держит эта ширина")
    f = cell_size(d, w, st)
    for t, iw in _steps_iw(d, cw, st):
        long = _longest(t, f)
        if long and metrics.text_w(long, f, True) > iw * 72.0:
            report.warn(
                f"[фазы] {sid}: слову «{long}» нужно "
                f"{metrics.text_w(long, f, True) / 72.0:.2f}\" при "
                f"{f:.1f} пт, а клетка вышла {iw:.2f}\" — слово будет "
                "разорвано переносом посреди корня")
        elif metrics.n_lines(t, f, iw, True) > st.cell_rows:
            report.warn(
                f"[фазы] {sid}: шаг «{t[:40]}…» не влезает и на "
                f"{f:.1f} пт — это пол видимого слоя")
    for grp in d["groups"]:
        gw = group_w(len(grp["steps"]), cw, st)
        if metrics.n_lines(grp["head"], st.label_pt, max(0.3, gw), True) \
                > st.label_rows:
            report.warn(
                f"[фазы] {sid}: подпись фазы «{grp['head']}» не влезает в "
                f"ширину скобки {gw:.2f}\" на {st.label_pt:.1f} пт")
    if d["itog"]:
        iw2 = max(0.3, w - 2 * st.itog_pad)
        ln = metrics.n_lines(d["itog"], st.itog_pt, iw2, True)
        if ln > 2:
            report.warn(
                f"[фазы] {sid}: итог занимает {ln} строки (> 2) — это уже "
                "разбор, не вывод; место ему в заметках")


# ── рисование ───────────────────────────────────────────────────────


def _bracket(s, x, y, gw, st):
    """Скобка фазы — ОДНОЙ фигурой (круг R5 пробы).

    Было три прямоугольника: черта и два уса, положенные внахлёст так,
    чтобы ВЫГЛЯДЕТЬ скобкой. Прежняя запись объясняла это тем, что
    «`prims.py` фигуры-дуги не держит, а править общий файл этой нити
    нельзя» — дуг скобке и не нужно (она из прямых отрезков), а общий файл
    править уже можно, и свой контур в нём есть. Скобка — одна вещь, и
    теперь она одна фигура: один контур, одна заливка, и в словаре
    геометрий колоды она не значится тремя прямоугольниками."""
    th = st.bracket_line_h
    tk = st.bracket_tick
    prims.freeform(s, [
        (x, y), (x + gw, y), (x + gw, y + tk), (x + gw - th, y + tk),
        (x + gw - th, y + th), (x + th, y + th), (x + th, y + tk), (x, y + tk),
    ], LIGHT, count="скобка")


def draw_fazy(s, sid, d, x, y, w, st=DEFAULT, tag=None):
    """Фазы в ряд, каждая со своей скобкой и своим мини-конвейером клеток;
    итог снизу, со связкой к фазам без `model_in`. Возвращает занятую
    высоту."""
    tag = tag or sid
    cw = cell_w(d, w, st)
    ch = cell_h(d, w, st)
    f = cell_size(d, w, st)
    floor.pt(f, tag, "клетка конвейера фаз")
    lh = label_h(d, w, st)
    floor.pt(st.label_pt, tag, "подпись фазы")
    cell_top = y + lh + st.label_gap + st.bracket_line_h + st.bracket_tick

    cx = x
    free_centers = []    # (x центра фазы, нет ли model_in) — под связки
    for gi, grp in enumerate(d["groups"]):
        n = len(grp["steps"])
        gw = group_w(n, cw, st)
        prims.text_box(s, cx, y, gw, lh, grp["head"], size=st.label_pt,
                       bold=True, color=MID, align=PP_ALIGN.CENTER,
                       ls=st.label_ls, tag=f"{tag}/фаза{gi + 1}/подпись")
        _bracket(s, cx, y + lh + st.label_gap, gw, st)
        bx = cx
        # Нахлёст: следующая клетка начинается НЕ за предыдущей, а внутри
        # неё на глубину острия — вырез принимает остриё, и шва нет.
        # Рисуются они по порядку слева направо, то есть каждая следующая
        # ложится ПОВЕРХ хвоста предыдущей; обратный порядок дал бы вырез
        # поверх острия, то есть белый клин на стыке.
        adj = st.point_w / max(min(cw, ch), 1e-6)
        for si, step in enumerate(grp["steps"]):
            iw = _iw(cw, st, first=(si == 0))
            gold = si in grp["model_in"]
            # Первая клетка фазы — `homePlate`: ровная слева, остриё справа.
            # Вырез слева у неё означал бы «сюда что-то входит», а в фазу
            # ничего не входит: фазы разделены зазором, а не стрелкой.
            kind = MSO_SHAPE.PENTAGON if si == 0 else MSO_SHAPE.CHEVRON
            prims.preset(s, kind, bx, cell_top, cw, ch,
                         GOLD if gold else SURFACE,
                         stroke=LIGHT, stroke_pt=1.5, adj=(adj,),
                         count="клетка-шеврон")
            if gold:
                report.GOLD_SEEN.add(sid)
            th = min(st.cell_rows, metrics.n_lines(step, f, iw, True)) \
                * _cell_line_h(f, st)
            # Текст стоит по середине ТЕЛА клетки, а не рамки: у первой
            # тело кончается перед остриём, у остальных ещё и начинается
            # после выреза. Выключка по центру рамки посадила бы строку на
            # остриё — то есть на самое узкое место фигуры.
            body_x = bx + (0.0 if si == 0 else st.point_w)
            body_w = cw - st.point_w - (0.0 if si == 0 else st.point_w)
            prims.text_box(s, body_x + (body_w - iw) / 2,
                           cell_top + (ch - th) / 2, iw, th,
                           step, size=f, bold=True, color=DEEP,
                           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
                           ls=st.cell_ls, tag=f"{tag}/фаза{gi + 1}/шаг{si + 1}")
            bx += cw - st.point_w
        free_centers.append((cx + gw / 2, not grp["model_in"]))
        cx += gw + st.group_gap

    cy = cell_top + ch
    if d["itog"]:
        box_y = cy + st.itog_gap
        for gx, free in free_centers:
            if free:
                prims.rect(s, gx - st.tie_w / 2, cy, st.tie_w,
                           max(st.tie_min, st.itog_gap - 0.02), LIGHT,
                           count="связка")
        box_h = _itog_h(d, w, st) - st.itog_gap
        prims.ocean_box(s, x, box_y, w, box_h)
        floor.pt(st.itog_pt, tag, "итог конвейера фаз")
        iw2 = max(0.3, w - 2 * st.itog_pad)
        th2 = metrics.est_h(d["itog"], st.itog_pt, iw2, st.itog_ls, True)
        prims.text_box(s, x + st.itog_pad, box_y + (box_h - th2) / 2, iw2, th2,
                       d["itog"], size=st.itog_pt, bold=True, color=DEEP,
                       align=PP_ALIGN.CENTER, ls=st.itog_ls, tag=f"{tag}/итог")
        cy = box_y + box_h
    report.PRIM["фазы"] += 1
    return cy - y
