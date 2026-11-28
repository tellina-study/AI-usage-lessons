"""
Детерминированные вычисления над пикселями для варианта C («операция без модели») —
никакого обращения к модели, чистый Pillow/numpy. У узла n8n Edit Image нет операции
«перекрасить по оттенку» (её нет в списке 12 операций узла — см. kejs-2-obzor упоминание
счёта операций), поэтому само вычисление нового цвета/заливки региона делает локальный
Python; вырезание региона и вклейка результата назад в кадр — узлом n8n (`n8n_ops.py`),
как для вариантов B/C одинаково (см. README «Где исполнялись операции»).
"""
import colorsys
import io

import numpy as np
from PIL import Image


def recolor_hue(patch_bytes, target_hue_deg=None, target_gray=False, value_scale=1.0):
    """Перекрасить патч сдвигом оттенка (HSV) без модели.

    target_hue_deg: целевой оттенок 0-360 (например 0=красный, 220=синий).
    target_gray: True — обнулить насыщенность (оттенки серого/чёрный/белый).
    value_scale: множитель яркости (V), применяется после смены H/S.
    """
    im = Image.open(io.BytesIO(patch_bytes)).convert("RGB")
    arr = np.asarray(im).astype(np.float64) / 255.0
    h, w, _ = arr.shape
    hsv = np.zeros_like(arr)
    # векторизованный rgb->hsv через colorsys было бы медленно построчно — используем
    # формулы вручную (stdlib colorsys работает поэлементно, но массив маленький —
    # патчи региона порядка десятков тысяч пикселей, колебание времени не критично)
    flat = arr.reshape(-1, 3)
    out = np.empty_like(flat)
    for i in range(flat.shape[0]):
        r, g, b = flat[i]
        hh, s, v = colorsys.rgb_to_hsv(r, g, b)
        if target_gray:
            s = 0.0
        elif target_hue_deg is not None:
            hh = target_hue_deg / 360.0
        v = min(1.0, v * value_scale)
        nr, ng, nb = colorsys.hsv_to_rgb(hh, s, v)
        out[i] = (nr, ng, nb)
    out_img = (out.reshape(h, w, 3) * 255).clip(0, 255).astype(np.uint8)
    result = Image.fromarray(out_img, "RGB")
    buf = io.BytesIO()
    result.save(buf, format="PNG")
    return buf.getvalue()


def fill_sampled(patch_bytes):
    """Залить ВЕСЬ патч одним цветом, взятым сэмплом из его собственного угла (2x2 px
    верхний левый) — грубый «ластик» без модели: имитирует «убрать предмет», заменяя
    область плоским цветом фона рядом. Разрыв на границе предмета/фона ожидаем и
    честно показывается как цена чисто-операционного пути."""
    im = Image.open(io.BytesIO(patch_bytes)).convert("RGB")
    arr = np.asarray(im)
    sample = arr[0:3, 0:3].reshape(-1, 3).mean(axis=0).astype(np.uint8)
    filled = np.tile(sample, (arr.shape[0], arr.shape[1], 1)).astype(np.uint8)
    result = Image.fromarray(filled, "RGB")
    buf = io.BytesIO()
    result.save(buf, format="PNG")
    return buf.getvalue()
