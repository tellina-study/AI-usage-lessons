"""Пиксельная сверка результата с ИСХОДНИКОМ — вспомогательная, не заменяющая глаза.

Три числа на каждый результат:
  (1) общее среднее отличие от источника (0..255) — приведя результат к размеру
      источника; около нуля = кадр вернулся тот же (молчаливый возврат);
  (2) доля насыщенно-красного в области ускорителя (Ступень 3) — тот же
      признак, которым базовый замер ловил знак NASA (источник 8,59%);
  (3) доля тёмных пикселей панели в области графики F1 (Ступень 4) + среднее
      отличие по этой же области.
Разметка по корзинам ставится ГЛАЗАМИ; эти числа — опора, а не вердикт.
"""
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
SRC = HERE.parent / "zamery-4-logo" / "source"

# области в координатах ИСХОДНИКА
BOOSTER = (510, 170, 920, 1060)      # stage3 1200x1800 — белый сегмент со знаком
PANEL = (47, 83, 224, 731)           # stage4 1200x800 — вертикальная панель F1
CAPTION = (13, 20, 413, 47)          # stage4 — верхняя редакционная подпись


def red_frac(im, box):
    c = im.crop(box).convert("RGB")
    px = list(c.getdata())
    n = len(px)
    red = sum(1 for r, g, b in px if r > 120 and r - g > 60 and r - b > 60)
    return 100.0 * red / n


def dark_frac(im, box):
    c = im.crop(box).convert("RGB")
    px = list(c.getdata())
    n = len(px)
    dark = sum(1 for r, g, b in px if r < 70 and g < 70 and b < 70)
    return 100.0 * dark / n


def mean_diff(a, b, box=None):
    if box:
        a, b = a.crop(box), b.crop(box)
    a, b = a.convert("RGB"), b.convert("RGB")
    px_a, px_b = list(a.getdata()), list(b.getdata())
    tot = sum(abs(x[0]-y[0]) + abs(x[1]-y[1]) + abs(x[2]-y[2])
              for x, y in zip(px_a, px_b))
    return tot / (3.0 * len(px_a))


def report(stage, path):
    src_name = "stage3-nasa.jpg" if stage == "stage3" else "stage4-broadcast.jpg"
    src = Image.open(SRC / src_name).convert("RGB")
    res = Image.open(path).convert("RGB")
    out = [f"{path.name}: размер {res.size} (источник {src.size})"]
    res_n = res if res.size == src.size else res.resize(src.size, Image.LANCZOS)
    out.append(f"  общее среднее отличие от источника: {mean_diff(src, res_n):.2f} / 255")
    if stage == "stage3":
        out.append(f"  насыщенно-красного в области ускорителя: источник "
                   f"{red_frac(src, BOOSTER):.2f}%  →  результат {red_frac(res_n, BOOSTER):.2f}%")
    else:
        out.append(f"  тёмного в области панели F1: источник {dark_frac(src, PANEL):.2f}%"
                   f"  →  результат {dark_frac(res_n, PANEL):.2f}%")
        out.append(f"  среднее отличие по области панели: {mean_diff(src, res_n, PANEL):.2f} / 255")
        out.append(f"  среднее отличие по верхней подписи: {mean_diff(src, res_n, CAPTION):.2f} / 255")
    return "\n".join(out)


if __name__ == "__main__":
    for p in sorted((HERE / "raw" / "results").glob("*.png")):
        stage = "stage3" if "stage3" in p.name else "stage4"
        print(report(stage, p))
        print()
