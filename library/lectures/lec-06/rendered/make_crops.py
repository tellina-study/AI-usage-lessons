#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Обрезка нечитаемых изображений Лекции 6 — issue #223, разбор читаемости
`notes/lecture-6-review/2026-10-05/deck-readability.md`.

Доли взяты из отчёта (слева направо и сверху вниз, от исходного файла).
Исходники не трогаются: каждый результат ложится РЯДОМ, с суффиксом `-crop`
(у перерисованного s31 — `-ru`). Поля `media` в файлах слайдов переведены на
эти файлы.

Там, где отчёт требует переписать подписи по-русски, подпись не
«дорисовывается поверх английской», а английская закрашивается фоном кадра
и на её место ставится русская — иначе с задних рядов видны обе.

Запуск:  python3 make_crops.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

LEC = Path(__file__).resolve().parent.parent
SHOTS = LEC / "assets/screenshots"
VIDEO = LEC / "assets/video"

FONTS = Path("/home/harness/.local/libreoffice-portable/share/fonts/truetype")
REG = FONTS / "LiberationSans-Regular.ttf"
BOLD = FONTS / "LiberationSans-Bold.ttf"

DEEP = (0x21, 0x29, 0x5C)
MID = (0x06, 0x5A, 0x82)


def font(size, bold=False):
    return ImageFont.truetype(str(BOLD if bold else REG), size)


def crop(src, dst, *, x0=0.0, x1=1.0, y0=0.0, y1=1.0):
    im = Image.open(src)
    w, h = im.size
    box = (round(x0 * w), round(y0 * h), round(x1 * w), round(y1 * h))
    out = im.crop(box)
    if dst.suffix.lower() in (".jpg", ".jpeg"):
        out.convert("RGB").save(dst, "JPEG", quality=92, optimize=True)
    else:
        out.save(dst, optimize=True)
    print(f"{dst.name:52s} {im.size} -> {out.size}")
    return out


def band(d, box, fill):
    d.rectangle(box, fill=fill)


def label(d, xy, text, size, color=DEEP, bold=True, anchor="la"):
    d.text(xy, text, font=font(size, bold), fill=color, anchor=anchor)


def main():
    # ── s10 · снимок системы управления требованиями ──────────────────────
    # Отчёт: ширина 0,000–0,890, высота 0,125–0,300. Нижняя доля подрезала
    # вторую строку таблицы пополам — опущена до 0,330, чтобы обе строки
    # «Сравнение» (зелёная вставка и красное зачёркивание) были целыми.
    crop(SHOTS / "f1-ru-oak-tflex-rm-labse.png",
         SHOTS / "f1-ru-oak-tflex-rm-labse-crop.png",
         x0=0.000, x1=0.815, y0=0.105, y1=0.330)

    # ── s20 · правое окно трёхмерной модели ───────────────────────────────
    crop(SHOTS / "f2-ru-tflex-llm-agent-hallucination.png",
         SHOTS / "f2-ru-tflex-llm-agent-hallucination-crop.png",
         x0=0.505, x1=1.000, y0=0.000, y1=0.975)

    # ── s21 · петля навески без столбца легенды и служебных строк ─────────
    crop(SHOTS / "f2-aero-a320-hinge.png",
         SHOTS / "f2-aero-a320-hinge-crop.png",
         x0=0.220, x1=1.000, y0=0.120, y1=1.000)

    # ── s36 · пара снимков слоя «норма / с дефектами» ─────────────────────
    im = crop(SHOTS / "f4-am-cnn-powder-bed.jpg",
              SHOTS / "f4-am-cnn-powder-bed-crop.jpg",
              x0=0.006, x1=0.577, y0=0.055, y1=0.434)
    w, h = im.size
    d = ImageDraw.Draw(im)
    # английские подписи Normal / Defects закрашиваются фоном врезки
    bg = im.getpixel((round(w * 0.5), h - 6))
    band(d, (0, round(h * 0.845), w, h), bg)
    label(d, (round(w * 0.265), round(h * 0.925)), "норма",
          round(h * 0.085), color=(0x1B, 0x7A, 0x3C), anchor="mm")
    label(d, (round(w * 0.755), round(h * 0.925)), "с дефектами",
          round(h * 0.085), color=(0xB4, 0x1C, 0x1C), anchor="mm")
    im.convert("RGB").save(SHOTS / "f4-am-cnn-powder-bed-crop.jpg",
                           "JPEG", quality=92, optimize=True)

    # ── s39 · панель (a) кривых обнаружения ───────────────────────────────
    im = crop(SHOTS / "f4-fail-coeck-meltpool-porosity-tpr-tnr-evidence.png",
              SHOTS / "f4-fail-coeck-meltpool-porosity-tpr-tnr-evidence-crop.png",
              x0=0.171, x1=0.686, y0=0.066, y1=0.516)
    w, h = im.size
    d = ImageDraw.Draw(im)
    W = (255, 255, 255)
    # английская строка над верхней осью
    band(d, (0, 0, w, round(h * 0.135)), W)
    label(d, (round(w * 0.60), round(h * 0.060)), "рабочая точка, %",
          round(h * 0.072), color=DEEP, anchor="mm")
    # легенда и выносная надпись — обе внутри поля графика, обе по-английски
    band(d, (round(w * 0.470), round(h * 0.330), round(w * 0.985),
             round(h * 0.780)), W)
    band(d, (round(w * 0.315), round(h * 0.235), round(w * 0.470),
             round(h * 0.325)), W)
    lx, ls = round(w * 0.500), round(h * 0.068)
    for i, (txt, col) in enumerate((("доля верных находок", (0x20, 0x3C, 0xC8)),
                                    ("доля ложных тревог", (0xC8, 0x28, 0x28)))):
        yy = round(h * 0.400) + i * round(h * 0.115)
        d.line((lx, yy + ls // 2, lx + round(w * 0.070), yy + ls // 2),
               fill=col, width=max(2, round(h * 0.014)))
        label(d, (lx + round(w * 0.085), yy), txt, ls, color=DEEP, bold=False)
    # повёрнутая английская подпись оси ординат
    band(d, (round(w * 0.178), round(h * 0.470), round(w * 0.232),
             round(h * 0.715)), W)
    tag = Image.new("RGB", (round(h * 0.230), round(h * 0.078)), W)
    ImageDraw.Draw(tag).text((0, 0), "доля", font=font(round(h * 0.070)),
                             fill=DEEP)
    tag = tag.rotate(90, expand=True)
    im.paste(tag, (round(w * 0.180), round(h * 0.480)))
    im.save(SHOTS / "f4-fail-coeck-meltpool-porosity-tpr-tnr-evidence-crop.png",
            optimize=True)

    # ── s43 · кадр-постер ролика без впечатанной английской подписи ───────
    # Полоса текста начинается с 0,801 (замерено по яркости), а не с 0,860,
    # как в отчёте: по 0,860 первая строка резалась пополам.
    crop(VIDEO / "f5-vibration-test-poster.png",
         SHOTS / "f5-vibration-test-poster-crop.png",
         y0=0.000, y1=0.795)

    # ── s42 · кадр-постер ролика без остатка тайм-кода ────────────────────
    crop(VIDEO / "f5-tank-rupture-poster.png",
         SHOTS / "f5-tank-rupture-poster-crop.png",
         y0=0.030, y1=1.000)

    # ── s46 · панель (a): один выброс и гладкая кривая мимо него ──────────
    im = crop(SHOTS / "f5-aero-missile-sensor-imputation-kaist-evidence.png",
              SHOTS / "f5-aero-missile-sensor-imputation-kaist-evidence-crop.png",
              x0=0.008, x1=0.492, y0=0.004, y1=0.934)
    w, h = im.size
    d = ImageDraw.Draw(im)
    band(d, (round(w * 0.055), round(h * 0.030), round(w * 0.560),
             round(h * 0.260)), (255, 255, 255))
    lx, ly, ls = round(w * 0.075), round(h * 0.055), round(h * 0.055)
    for i, (txt, col) in enumerate((("эталон", (0x00, 0x72, 0xBD)),
                                    ("предложенная схема", (0xC0, 0x45, 0x18)),
                                    ("сравниваемый метод", (0xE8, 0xA8, 0x1C)))):
        yy = ly + i * round(h * 0.070)
        d.line((lx, yy + ls // 2, lx + round(w * 0.065), yy + ls // 2),
               fill=col, width=max(3, round(h * 0.012)))
        label(d, (lx + round(w * 0.080), yy), txt, ls, color=DEEP, bold=False)
    band(d, (round(w * 0.262), round(h * 0.742), round(w * 0.521),
             round(h * 0.845)), (255, 255, 255))
    label(d, (round(w * 0.388), round(h * 0.765)), "одиночный",
          round(h * 0.048), color=DEEP, bold=False, anchor="ma")
    label(d, (round(w * 0.388), round(h * 0.800)), "выброс",
          round(h * 0.048), color=DEEP, bold=False, anchor="ma")
    im.save(SHOTS / "f5-aero-missile-sensor-imputation-kaist-evidence-crop.png",
            optimize=True)

    # ── s49 · левая верхняя панель из двенадцати ──────────────────────────
    # Доли отчёта (0,250 x 0,345) прихватывали левый край соседней панели и
    # верхнюю ось нижнего ряда — замерено по осям самого кадра: рамка панели
    # кончается на 0,246 по ширине и на 0,325 по высоте.
    im = crop(SHOTS / "f5-auto-dae-adaptive-threshold-hil-evidence.png",
              SHOTS / "f5-auto-dae-adaptive-threshold-hil-evidence-crop.png",
              x0=0.000, x1=0.246, y0=0.000, y1=0.325)
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    w, h = im.size
    d = ImageDraw.Draw(im)
    band(d, (round(w * 0.500), round(h * 0.035), round(w * 0.962),
             round(h * 0.235)), (255, 255, 255))
    lx, ls = round(w * 0.520), round(h * 0.062)
    for i, (txt, col) in enumerate((("измерено", (0x20, 0x3C, 0xC8)),
                                    ("восстановлено", (0xC8, 0x28, 0x28)))):
        yy = round(h * 0.065) + i * round(h * 0.080)
        d.line((lx, yy + ls // 2, lx + round(w * 0.075), yy + ls // 2),
               fill=col, width=max(2, round(h * 0.012)))
        label(d, (lx + round(w * 0.090), yy), txt, ls, color=DEEP, bold=False)
    im.save(SHOTS / "f5-auto-dae-adaptive-threshold-hil-evidence-crop.png",
            optimize=True)

    # ── s56 · столбиковая часть чужого слайда ─────────────────────────────
    crop(SHOTS / "e-f6-ge-predix-failure-evidence.png",
         SHOTS / "e-f6-ge-predix-failure-evidence-crop.png",
         x0=0.000, x1=0.500, y0=0.102, y1=0.930)

    # ── s40 · обещанная фактура: головка блока цилиндров ──────────────────
    crop(SHOTS / "f5-auto-ct-casting-net-aluminium.jpg",
         SHOTS / "f5-auto-ct-casting-net-aluminium-crop.jpg",
         x0=0.000, x1=1.000, y0=0.165, y1=0.545)

    # ── s31 · тот же график, подписи по-русски и прямо у линий ────────────
    # Отчёт (§2, s31): «перерисовать своими средствами: две кривые, подписи
    # «решатель» и «сеть» прямо у линий, без легенды, без английского».
    # Данные — те же, из публикации: не перерисовываем кривые (это было бы
    # выдумыванием чисел), а снимаем английские подписи и ставим русские.
    im = Image.open(SHOTS / "f3-fail-pinn-cfd-barba-chuang.png").convert("RGB")
    w, h = im.size                                   # 1015 x 683
    d = ImageDraw.Draw(im)
    W = (255, 255, 255)
    DARK = (0x33, 0x33, 0x33)
    RED = (0xC8, 0x3A, 0x33)
    band(d, (0, 0, w, round(h * 0.075)), W)          # английский заголовок
    label(d, (round(w * 0.52), round(h * 0.036)),
          "Коэффициенты сопротивления и подъёмной силы, Re = 200",
          round(h * 0.036), color=DEEP, anchor="mm")
    band(d, (round(w * 0.115), round(h * 0.628), round(w * 0.350),
             round(h * 0.860)), W)                   # коробка легенды
    band(d, (0, round(h * 0.330), round(w * 0.040), round(h * 0.620)), W)
    band(d, (round(w * 0.440), round(h * 0.930), round(w * 0.600), h), W)
    label(d, (round(w * 0.520), round(h * 0.955)), "время расчёта",
          round(h * 0.032), color=DEEP, bold=False, anchor="ma")
    tag = Image.new("RGB", (round(h * 0.260), round(h * 0.042)), W)
    ImageDraw.Draw(tag).text((0, 0), "C_D и C_L", font=font(round(h * 0.034)),
                             fill=DEEP)
    im.paste(tag.rotate(90, expand=True), (round(w * 0.004), round(h * 0.350)))
    label(d, (round(w * 0.700), round(h * 0.140)), "решатель",
          round(h * 0.042), color=DARK, anchor="ma")
    label(d, (round(w * 0.700), round(h * 0.300)), "сеть",
          round(h * 0.042), color=RED, anchor="ma")
    im.save(SHOTS / "f3-fail-pinn-cfd-barba-chuang-ru.png", optimize=True)
    print(f"{'f3-fail-pinn-cfd-barba-chuang-ru.png':52s} подписи по-русски")


if __name__ == "__main__":
    main()
