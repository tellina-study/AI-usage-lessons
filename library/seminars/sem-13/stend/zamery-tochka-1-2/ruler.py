"""Пиксельная линейка — детерминированный замер высот объектов на кадре, без модели-судьи.

Метод (честно про неудачную первую попытку): простой RGB-диф от цвета угла кадра НЕ
сработал — студийный фон этих кадров имеет плавный световой градиент (светлее сверху,
темнее к полу), и порог по абсолютному отличию цвета ловил этот градиент как "предмет" по
всей ширине кадра. Рабочий критерий — HSV: предмет = пиксель с насыщенностью выше порога
ИЛИ яркостью (V) ниже порога фона — ловит и цветные предметы (рюкзак, кружка), и тёмные
бессатурационные (чёрная ручка, тёмный корешок блокнота), и не ловит светлый
малонасыщенный студийный фон независимо от локального градиента освещения.

Шаги:
1. HSV-маска переднего плана (`_fg_mask`);
2. горизонтальный профиль (доля занятых строк на колонку) → непрерывные занятые участки,
   разделённые разрывом >= gap_px колонок фона, это x-диапазон каждого предмета;
3. внутри x-диапазона сегмента — первая/последняя строка маски → top/bottom/height_px.

Если число найденных сегментов не совпадает с числом предметов в брифе (слипание по
горизонтали, лишняя тень, обрезанный край) — автоматика НЕ подгоняется молча: кадр
помечается `segments_mismatch` в measurements.py и меряется запасным путём (вручную, по
видимому кадру, см. README §«Запасной путь»), как и предписывает дизайн (§5 протокола).
"""
from PIL import Image
import numpy as np


def _fg_mask(hsv_arr, sat_thresh=20, val_thresh=150):
    sat = hsv_arr[:, :, 1]
    val = hsv_arr[:, :, 2]
    return (sat > sat_thresh) | (val < val_thresh)


def _calibrate_bg(arr, patch=25, sat_margin=15, val_margin=35):
    """Сэмплирует фон по четырём углам (а не одному) — ловит и то, что фон не серый, а
    кремовый/бежевый (увиденная находка: `hard_..._rep3.png`, фон #F4EEDD-ish, насыщенность
    ~22-28 — фиксированный sat_thresh=20 ловил такой фон целиком как "предмет")."""
    h, w, _ = arr.shape
    corners = [
        arr[0:patch, 0:patch], arr[0:patch, w - patch:w],
        arr[h - patch:h, 0:patch], arr[h - patch:h, w - patch:w],
    ]
    sats = [c[:, :, 1].mean() for c in corners]
    vals = [c[:, :, 2].mean() for c in corners]
    sat_thresh = max(sats) + sat_margin
    val_thresh = min(vals) - val_margin
    return sat_thresh, val_thresh


def column_segments(img_path, column_thresh=0.02, gap_px=15, min_width=15,
                     sat_thresh=None, val_thresh=None):
    im = Image.open(img_path).convert("HSV")
    arr = np.array(im).astype(int)
    h, w, _ = arr.shape
    if sat_thresh is None or val_thresh is None:
        auto_sat, auto_val = _calibrate_bg(arr)
        sat_thresh = sat_thresh if sat_thresh is not None else auto_sat
        val_thresh = val_thresh if val_thresh is not None else auto_val
    fg = _fg_mask(arr, sat_thresh, val_thresh)
    col_frac = fg.mean(axis=0)
    occupied = col_frac > column_thresh

    segments = []
    start = None
    gap = 0
    for x in range(w):
        if occupied[x]:
            if start is None:
                start = x
            gap = 0
        else:
            if start is not None:
                gap += 1
                if gap > gap_px:
                    end = x - gap
                    if end - start >= min_width:
                        segments.append((start, end))
                    start = None
                    gap = 0
    if start is not None:
        end = w - 1
        if end - start >= min_width:
            segments.append((start, end))
    return segments, fg


def bbox_height(fg_mask, x0, x1, row_frac_thresh=0.02):
    strip = fg_mask[:, x0:x1]
    row_frac = strip.mean(axis=1)
    rows = np.where(row_frac > row_frac_thresh)[0]
    if len(rows) == 0:
        return None, None, None
    top, bottom = int(rows.min()), int(rows.max())
    return top, bottom, bottom - top + 1


def measure(img_path, **kw):
    """Список {x0,x1,top,bottom,height_px} по всем найденным сегментам слева направо."""
    seg_kw = {k: v for k, v in kw.items()
              if k in ("column_thresh", "gap_px", "min_width", "sat_thresh", "val_thresh")}
    segs, fg = column_segments(img_path, **seg_kw)
    out = []
    for (x0, x1) in segs:
        top, bottom, height = bbox_height(fg, x0, x1)
        out.append({"x0": x0, "x1": x1, "top": top, "bottom": bottom, "height_px": height})
    return out


if __name__ == "__main__":
    import sys
    import json
    path = sys.argv[1]
    print(json.dumps(measure(path), indent=2))
