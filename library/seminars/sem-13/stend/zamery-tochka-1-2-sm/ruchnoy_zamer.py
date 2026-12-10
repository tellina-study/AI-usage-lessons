"""Запасной путь линейки — для кадров, где автосегментатор дал НЕ 4 сегмента.

Предусмотрен дизайном базы (`../zamery-tochka-1-2/ruler.py` docstring: «кадр помечается
segments_mismatch ... и меряется запасным путём (вручную, по видимому кадру)»). Здесь он
понадобился: добавленная строка с сантиметрами заставила часть моделей ДОРИСОВАТЬ на кадре
выносные линии и подписи «10 cm / 14.5 cm / 21 cm / 45 cm», и эти подписи автосегментатор
считает отдельными предметами.

МЕТРИКА НЕ МЕНЯЕТСЯ: тот же HSV-критерий переднего плана и та же функция высоты bbox, что в
`ruler.py`. Меняется ТОЛЬКО источник x-границ предмета — не автопрофиль, а глаза (границы
названы в `identity_sm.py::RUCHNYE_GRANITSY`, по каждому кадру отдельно).

Печатает высоту в пикселях по каждому названному x-диапазону.
"""
import sys

import numpy as np
from PIL import Image

from ruler import _fg_mask, _calibrate_bg, bbox_height


def zamer_po_granitsam(img_path, granitsy):
    """granitsy: dict {предмет: (x0, x1)} — x-границы, снятые ГЛАЗАМИ."""
    im = Image.open(img_path).convert("HSV")
    arr = np.array(im).astype(int)
    sat_thresh, val_thresh = _calibrate_bg(arr)
    fg = _fg_mask(arr, sat_thresh, val_thresh)
    out = {}
    for predmet, (x0, x1) in granitsy.items():
        top, bottom, height = bbox_height(fg, x0, x1)
        out[predmet] = {"x0": x0, "x1": x1, "top": top, "bottom": bottom, "height_px": height}
    return out


if __name__ == "__main__":
    import json
    from identity_sm import RUCHNYE_GRANITSY
    fname = sys.argv[1]
    print(json.dumps(zamer_po_granitsam(f"raw/{fname}", RUCHNYE_GRANITSY[fname]),
                     ensure_ascii=False, indent=2))
