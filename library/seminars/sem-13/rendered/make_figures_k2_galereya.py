#!/usr/bin/env python3
"""Фотокомпозиты галереи Кейса 2 Семинара 13 (issue #358, расширение по
просьбе владельца: «больше картинок, минимум 5 разных крупных читаемых
примеров на кейс дополнительно, плюс пример с МГТУ им. Баумана»).

ОТДЕЛЬНЫЙ файл от `make_figures_k2.py` — тот рисует фигуры слайдов n17-n31
(чужая, уже принятая работа предыдущей сессии, её не трогаем ни байтом).
Этот рисует фигуры ТОЛЬКО новых слайдов n31a-n31h. Тулкит — тот же общий
`tools/seminar-build/fig_toolkit.py`; `_paste_cover`/`_paste_contain`
скопированы буквально из `make_figures_k2.py` (тот же приём, что уже принят
для `make_figures_k1.py`/`make_figures_k3.py` этого же занятия — копия, не
импорт, канон §7 `tools/seminar-production/README.md`).

Восемь фигур:

    k2-galereya-4-rezultata.png   n31a — hard-02 (кружка+доска «PLAN NA
                                  PYATNITSU»): источник · A · B · C одной
                                  моделью (`gemini-3.1-flash-image`) бок о
                                  бок, 1×4.
    k2-galereya-shov-sumka.png    n31b — light-04 (сумка), операция C: полный
                                  кадр с рамкой зоны + крупный кроп шва
                                  (серый блок / торчащий коричневый ремешок).
    k2-galereya-badge-hard01.png n31c — было/стало крупно: настоящая
                                  табличка «VÝHOD 2» vs выдуманный бейдж
                                  «Hello, I'm [NAME]» (вариант B).
    k2-galereya-badge-hard03.png n31d — было/стало крупно: настоящий бейдж
                                  «GRUPPA A» vs фантомный «MARK JOHNSON».
    k2-galereya-stil-hard04.png  n31e — источник (мультяшный мальчик) vs
                                  стилевой шов варианта B (фотореалистичная
                                  машинка на мультяшном рукаве).
    k2-galereya-filmstrip.png    n31f — цепочка 5 правок hard-01, все пять
                                  шагов (не только 1/5), кроп лицо+табличка.
    k2-galereya-bauman.png       n31g — сцена МГТУ им. Баумана: источник +
                                  3 модели рабочей тройки, инструкция «убери
                                  человека».
    k2-galereya-bauman-vyveska.png n31h — вывеска «GLAVNYY UCHEBNYY KORPUS»
                                  до/после у всех трёх моделей, в ряд.

Все фото — настоящие выходы прогонов `stend/zamery-2/` и
`stend/zamery-2-bauman/` (правило курса no-mock-fallbacks).

Запуск (из своей папки):

    cd library/seminars/sem-13/rendered
    python3 make_figures_k2_galereya.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools" / "seminar-build"))
from fig_toolkit import *  # noqa: F401,F403

HERE = Path(__file__).resolve().parent                      # .../sem-13/rendered
ZAMERY2 = HERE.parent / "stend" / "zamery-2"
CROPS = ZAMERY2 / "raw" / "crops"
RESULTS = ZAMERY2 / "raw" / "results"
SOURCE = ZAMERY2 / "raw" / "source"

ZAMERY2B = HERE.parent / "stend" / "zamery-2-bauman"
CROPS_B = ZAMERY2B / "raw" / "crops"
RESULTS_B = ZAMERY2B / "raw" / "results"
SOURCE_B = ZAMERY2B / "raw" / "source"


def _paste_cover(im, path, x, y, w, h):
    """Залить ячейку целиком — пропорции не те, обрезка по центру.
    Скопировано буквально из make_figures_k2.py::_paste_cover."""
    photo = Image.open(path).convert("RGB")
    pw, ph = photo.size
    scale = max(w / pw, h / ph)
    photo = photo.resize((int(pw * scale), int(ph * scale)))
    pw, ph = photo.size
    left, top = (pw - w) // 2, (ph - h) // 2
    photo = photo.crop((int(left), int(top), int(left + w), int(top + h)))
    im.paste(photo, (int(x), int(y)))


def _paste_contain(im, path, x, y, w, h, bg=W):
    """Вписать целиком, без обрезки — лучше поле вокруг, чем срезанное слово.
    Скопировано буквально из make_figures_k2.py::_paste_contain."""
    photo = Image.open(path).convert("RGB")
    pw, ph = photo.size
    scale = min(w / pw, h / ph)
    nw, nh = int(pw * scale), int(ph * scale)
    photo = photo.resize((nw, nh))
    px = x + (w - nw) // 2
    py = y + (h - nh) // 2
    im.paste(photo, (int(px), int(py)))


def _crop(path, box):
    return Image.open(path).convert("RGB").crop(box)


# ── n31a: 4 результата на одном кадре (hard-02), 1×4 ────────────────────────

def k2_galereya_4_rezultata():
    CW, CH = 1988, 740
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((40, 14),
           "hard-02 — кружка на столике и доска «PLAN NA PYATNITSU»",
           font=f(21), fill=DEEP)

    cols = [
        ("ИСТОЧНИК", None, SOURCE / "hard-02.jpg", GREY_FILL, GREY_TX,
         ["кадр до правки"]),
        ("A — ИНСТРУКЦИЯ", "gemini-3.1-flash-image", RESULTS / "a-gemini31flash-hard-02.jpg",
         LIGHT, DEEP, ["вне области 0,0305 · SSIM 0,9833", "$0,0678"]),
        ("B — СКЛЕЙКА", "gemini-3.1-flash-image", RESULTS / "b-gemini31flash-hard-02.jpg",
         GOLD, GOLDINK, ["вне области 0,000000 · SSIM 0,9986", "$0,0678"]),
        ("C — ОПЕРАЦИЯ", None, RESULTS / "c-operation-hard-02.jpg",
         TEAL, DEEP, ["вне области 0,000000 · SSIM 0,9999", "$0 · 2,64с"]),
    ]
    margin, gap = 50, 36
    n = len(cols)
    colw = (CW - 2 * margin - (n - 1) * gap) / n
    y0 = 62
    hdr_h, model_h = 34, 24
    img_h = 480
    for i, (label, model, path, oc, tc, caplines) in enumerate(cols):
        cx = margin + i * (colw + gap)
        clabel(d, cx + colw / 2, y0, label, 19, col=tc, b=True, limit=colw,
               where=f"метка-{i}")
        my = y0 + hdr_h
        if model:
            clabel(d, cx + colw / 2, my, f"«{model}»", 15, col=MUTE, limit=colw,
                   where=f"модель-{i}")
        py = my + model_h
        _paste_contain(im, path, cx, py, colw, img_h)
        d.rectangle([cx, py, cx + colw, py + img_h], outline=oc, width=4)
        cy = py + img_h + 14
        for j, ln in enumerate(caplines):
            clabel(d, cx + colw / 2, cy + j * 22, ln, 16, col=INK, limit=colw,
                   where=f"числа-{i}")

    save(im, "k2-galereya-4-rezultata.png")


# ── n31b: шов операции C на сумке (light-04) ────────────────────────────────

def k2_galereya_shov_sumka():
    CW, CH = 2060, 740
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((40, 14), "light-04 — операция без модели: сумка перекрашена в чёрный",
           font=f(21), fill=DEEP)

    # Регион правки (tasks.json light-04): [420, 95, 600, 580] на 1408×768.
    rx, ry, rw, rh = 420, 95, 600, 580
    zoom_box = (820, 420, 1300, 768)   # угол, где ремешок торчит за рамку

    y0, panel_h = 60, 560
    margin, gap = 46, 40
    leftw = 760
    rightw = CW - 2 * margin - gap - leftw

    # Левая панель — полный кадр с рамкой зоны правки + рамка зумируемого угла.
    full = Image.open(RESULTS / "c-operation-light-04.jpg").convert("RGB")
    fw_, fh_ = full.size
    scale = min(leftw / fw_, panel_h / fh_)
    nw, nh = int(fw_ * scale), int(fh_ * scale)
    full_small = full.resize((nw, nh))
    fx = margin + (leftw - nw) // 2
    fy = y0 + (panel_h - nh) // 2
    im.paste(full_small, (fx, fy))
    d.rectangle([fx, fy, fx + nw, fy + nh], outline=GREY_FILL, width=3)
    d.rectangle([fx + rx * scale, fy + ry * scale,
                 fx + (rx + rw) * scale, fy + (ry + rh) * scale],
                outline=TEAL, width=4)
    d.rectangle([fx + zoom_box[0] * scale, fy + zoom_box[1] * scale,
                 fx + zoom_box[2] * scale, fy + zoom_box[3] * scale],
                outline=RED, width=4)
    clabel(d, margin + leftw / 2, y0 + panel_h + 16,
           "Полный кадр — бирюзовая рамка: регион правки · красная рамка: зум справа",
           15, col=MUTE, limit=leftw, where="подпись-полный")

    # Правая панель — крупный кроп угла.
    x2 = margin + leftw + gap
    crop = _crop(RESULTS / "c-operation-light-04.jpg", zoom_box)
    cw_, ch_ = crop.size
    scale2 = min(rightw / cw_, panel_h / ch_)
    nw2, nh2 = int(cw_ * scale2), int(ch_ * scale2)
    crop_big = crop.resize((nw2, nh2))
    cx2 = x2 + (rightw - nw2) // 2
    cy2 = y0 + (panel_h - nh2) // 2
    im.paste(crop_big, (cx2, cy2))
    d.rectangle([cx2, cy2, cx2 + nw2, cy2 + nh2], outline=RED, width=5)
    clabel(d, x2 + rightw / 2, y0 + panel_h + 16,
           "Крупно: чёрный прямоугольник обрывается резко — ремешок за его границей остался коричневым",
           15, col=GOLDINK, b=True, limit=rightw, where="подпись-кроп")

    save(im, "k2-galereya-shov-sumka.png")


# ── n31c / n31d: было/стало крупно — выдуманные бейджи варианта B ───────────

def _badge_bylo_stalo(name, before_path, after_path, before_cap, after_cap):
    CW, CH = 1988, 700
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)

    margin, gap = 60, 60
    cellw = (CW - 2 * margin - gap) / 2
    y0 = 20
    hdr_h = 70
    img_h = 460

    panels = [
        ("БЫЛО", GREY_TX, before_path, GREY_FILL, before_cap),
        ("СТАЛО", RED, after_path, RED, after_cap),
    ]
    for i, (tag, tagc, path, oc, cap) in enumerate(panels):
        cx = margin + i * (cellw + gap)
        clabel(d, cx + cellw / 2, y0, tag, 30, col=tagc, b=True, limit=cellw,
               where=f"{name}-метка-{i}")
        py = y0 + hdr_h
        _paste_contain(im, path, cx, py, cellw, img_h)
        d.rectangle([cx, py, cx + cellw, py + img_h], outline=oc, width=5)
        cap_y = py + img_h + 16
        for j, ln in enumerate(wrap(d, cap, f(18), cellw - 20)):
            d.text((cx + (cellw - d.textlength(ln, font=f(18))) / 2, cap_y + j * 26),
                   ln, font=f(18), fill=INK)

    arrow(d, margin + cellw + 14, y0 + hdr_h + img_h / 2,
          margin + cellw + gap - 14, y0 + hdr_h + img_h / 2, col=GOLD, wd=8, head=22)

    save(im, name)


def k2_galereya_badge_hard01():
    _badge_bylo_stalo(
        "k2-galereya-badge-hard01.png",
        CROPS / "source-hard-01-text.jpg",
        CROPS / "b-gemini31flash-hard-01-artifact.jpg",
        "Настоящая табличка «VÝHOD 2» — в исходнике, вне региона правки",
        "В регионе правки — выдуманный бейдж «Hello, I'm [NAME]», которого не было вовсе",
    )


def k2_galereya_badge_hard03():
    _badge_bylo_stalo(
        "k2-galereya-badge-hard03.png",
        CROPS / "source-hard-03-text.jpg",
        CROPS / "b-gemini31flash-hard-03-artifact.jpg",
        "Настоящий бейдж «GRUPPA A» — в исходнике",
        "Поверх него — фантомный бейдж «MARK JOHNSON / DATA ANALYST», добавленный моделью",
    )


# ── n31e: стилевой шов — hard-04, фотореализм на мультяшном фоне ───────────

def k2_galereya_stil_hard04():
    CW, CH = 1988, 700
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)

    margin, gap = 60, 60
    leftw = 1140
    rightw = CW - 2 * margin - gap - leftw
    y0, hdr_h, img_h = 20, 70, 460

    clabel(d, margin + leftw / 2, y0, "ИСТОЧНИК — мультяшный стиль всей сцены", 22,
           col=DEEP, b=True, limit=leftw, where="стиль-метка-источник")
    py = y0 + hdr_h
    _paste_contain(im, SOURCE / "hard-04.jpg", margin, py, leftw, img_h)
    d.rectangle([margin, py, margin + leftw, py + img_h], outline=GREY_FILL, width=4)
    cap_y = py + img_h + 16
    clabel(d, margin + leftw / 2, cap_y,
           "мальчик, игрушечная машинка, табличка «STOP» — всё нарисовано одним мультяшным стилем",
           16, col=MUTE, limit=leftw, where="стиль-подпись-источник")

    x2 = margin + leftw + gap
    clabel(d, x2 + rightw / 2, y0, "ПАТЧ ВАРИАНТА B — другой стиль", 22,
           col=RED, b=True, limit=rightw, where="стиль-метка-патч")
    _paste_contain(im, CROPS / "b-gemini31flash-hard-04-artifact.jpg", x2, py, rightw, img_h)
    d.rectangle([x2, py, x2 + rightw, py + img_h], outline=RED, width=5)
    for j, ln in enumerate(wrap(d, "фотореалистичная машинка и мини-знак STOP "
                                    "вклеены поверх мультяшных руки и свитера",
                                    f(16, True), rightw - 10)):
        clabel(d, x2 + rightw / 2, cap_y + j * 22, ln, 16, col=GOLDINK, b=True,
               limit=rightw, where=f"стиль-подпись-патч-{j}")

    save(im, "k2-galereya-stil-hard04.png")


# ── n31f: филмстрип пяти шагов цепочки, hard-01 ─────────────────────────────

# Регион, где одновременно видны лицо и табличка «VÝHOD 2» на всех 5 шагах
# (камера не двигалась — один и тот же прямоугольник годится для всех кадров
# цепочки). Подобран глазами по шагу 1 и шагу 5 (идентичная композиция).
_FACE_SIGN_BOX = (480, 10, 940, 700)

_CHAIN_STEPS = [
    (1, "яркость", 0.9506),
    (2, "виньетка", 0.9364),
    (3, "насыщенность", 0.9226),
    (4, "зерно", 0.8859),
    (5, "резкость", 0.9126),
]


def k2_galereya_filmstrip():
    CW, CH = 2060, 760
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((40, 10), "hard-01 — пять правок подряд, одна и та же цепочка (не только шаг 1 и шаг 5)",
           font=f(20), fill=DEEP)

    margin, gap = 50, 26
    n = len(_CHAIN_STEPS)
    cellw = (CW - 2 * margin - (n - 1) * gap) / n
    y0, hdr_h = 56, 40
    img_h = 560

    for i, (step, name, ssim) in enumerate(_CHAIN_STEPS):
        cx = margin + i * (cellw + gap)
        col = GOLD if step == 5 else LIGHT
        clabel(d, cx + cellw / 2, y0, f"ШАГ {step} — {name}", 17, col=col, b=True,
               limit=cellw, where=f"шаг-{step}")
        py = y0 + hdr_h
        path = RESULTS / f"chain-gemini31flash-hard-01-step{step}.jpg"
        crop = _crop(path, _FACE_SIGN_BOX)
        cw_, ch_ = crop.size
        scale = min(cellw / cw_, img_h / ch_)
        nw, nh = int(cw_ * scale), int(ch_ * scale)
        crop_r = crop.resize((nw, nh))
        px = cx + (cellw - nw) // 2
        im.paste(crop_r, (int(px), int(py)))
        d.rectangle([cx, py, cx + cellw, py + img_h], outline=col, width=3)
        clabel(d, cx + cellw / 2, py + img_h + 14, f"SSIM к оригиналу {ssim:.4f}".replace(".", ","),
               16, col=INK, b=True, limit=cellw, where=f"ssim-{step}")

    save(im, "k2-galereya-filmstrip.png")


# ── n31g: сцена МГТУ им. Баумана — источник + рабочая тройка ───────────────

def k2_galereya_bauman():
    CW, CH = 1988, 740
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)
    d.text((40, 14),
           "«Убери человека полностью» — сцена входа в главный корпус, рабочая тройка моделей",
           font=f(20), fill=DEEP)

    cols = [
        ("ИСТОЧНИК", None, SOURCE_B / "bauman-01.jpg", GREY_FILL, GREY_TX,
         ["сгенерированная сцена", "— не фотография"]),
        ("gemini-3-pro-image", None, RESULTS_B / "a-gemini3pro-bauman-01.jpg",
         LIGHT, DEEP, ["вне области 0,198 · SSIM 0,852", "$0,1383"]),
        ("gemini-3.1-flash-image", None, RESULTS_B / "a-gemini31flash-bauman-01.jpg",
         LIGHT, DEEP, ["вне области 0,304 · SSIM 0,707", "$0,0678"]),
        ("gpt-5.4-image-2", None, RESULTS_B / "a-gpt54img2-bauman-01.jpg",
         LIGHT, DEEP, ["вне области 0,436 · SSIM 0,667", "$0,0423"]),
    ]
    margin, gap = 50, 36
    n = len(cols)
    colw = (CW - 2 * margin - (n - 1) * gap) / n
    y0 = 62
    hdr_h = 46
    img_h = 480
    for i, (label, _model, path, oc, tc, caplines) in enumerate(cols):
        cx = margin + i * (colw + gap)
        clabel(d, cx + colw / 2, y0, label, 17, col=tc, b=True, limit=colw,
               where=f"баум-метка-{i}")
        py = y0 + hdr_h
        _paste_contain(im, path, cx, py, colw, img_h)
        d.rectangle([cx, py, cx + colw, py + img_h], outline=oc, width=4)
        cy = py + img_h + 14
        for j, ln in enumerate(caplines):
            clabel(d, cx + colw / 2, cy + j * 22, ln, 15, col=INK, limit=colw,
                   where=f"баум-числа-{i}")

    save(im, "k2-galereya-bauman.png")


# ── n31h: вывеска «GLAVNYY UCHEBNYY KORPUS» до/после, 4 в ряд ──────────────

def k2_galereya_bauman_vyveska():
    CW, CH = 1988, 420
    im = Image.new("RGB", (CW, CH), W)
    d = ImageDraw.Draw(im)

    cols = [
        ("ИСТОЧНИК", GREY_FILL, GREY_TX, CROPS_B / "source-bauman-01-sign.jpg"),
        ("gemini-3-pro-image", LIGHT, DEEP, CROPS_B / "a-gemini3pro-bauman-01-sign.jpg"),
        ("gemini-3.1-flash-image", LIGHT, DEEP, CROPS_B / "a-gemini31flash-bauman-01-sign.jpg"),
        ("gpt-5.4-image-2", LIGHT, DEEP, CROPS_B / "a-gpt54img2-bauman-01-sign.jpg"),
    ]
    margin, gap = 50, 30
    n = len(cols)
    colw = (CW - 2 * margin - (n - 1) * gap) / n
    y0, hdr_h, img_h = 16, 34, 300

    for i, (label, oc, tc, path) in enumerate(cols):
        cx = margin + i * (colw + gap)
        clabel(d, cx + colw / 2, y0, label, 15, col=tc, b=True, limit=colw,
               where=f"вывеска-{i}")
        py = y0 + hdr_h
        _paste_contain(im, path, cx, py, colw, img_h)
        d.rectangle([cx, py, cx + colw, py + img_h], outline=oc, width=3)

    save(im, "k2-galereya-bauman-vyveska.png")


def main():
    k2_galereya_4_rezultata()
    k2_galereya_shov_sumka()
    k2_galereya_badge_hard01()
    k2_galereya_badge_hard03()
    k2_galereya_stil_hard04()
    k2_galereya_filmstrip()
    k2_galereya_bauman()
    k2_galereya_bauman_vyveska()
    print("готово:", sorted(p.name for p in OUT.glob("k2-galereya-*.png")))
    report()


if __name__ == "__main__":
    main()
