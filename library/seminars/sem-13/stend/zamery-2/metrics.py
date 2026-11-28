"""
Метрики замера Кейса 2 (PLAN-RABOT-PO-KEYSAM.md §2.2):

1. Доля точек, изменившихся ВНЕ заданного прямоугольника правки — главная метрика.
   Порог зафиксирован: |Δ| > 8 (по максимуму из трёх каналов RGB, 0-255), как в брифе.
2. Мера похожести ко всему исходнику — SSIM (`scikit-image`, поставлен `pip install --user`
   2026-11-28, установка зафиксирована в README) на серых версиях кадра. Одна мера для всех
   таблиц отчёта (С6).
3. Проверка размеров ДО метрик — если модель вернула другой размер, кадр приводится к
   размеру исходника (resize) и расхождение размеров фиксируется отдельно (это само по себе
   довод «пересборка, не точечная правка»).
"""
from dataclasses import dataclass

import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity as ssim_fn

THRESH = 8  # порог «точка изменилась», максимум по каналам RGB, 0-255


@dataclass
class CompareResult:
    size_mismatch: bool
    original_size: tuple
    other_size: tuple
    resized: bool
    frac_changed_total: float
    frac_changed_outside: float
    frac_changed_inside: float
    ssim_value: float
    n_pixels_outside: int
    n_pixels_inside: int


def _to_rgb_array(img_bytes_or_path):
    if isinstance(img_bytes_or_path, (bytes, bytearray)):
        import io

        im = Image.open(io.BytesIO(img_bytes_or_path)).convert("RGB")
    else:
        im = Image.open(img_bytes_or_path).convert("RGB")
    return im


def compare(original_bytes, other_bytes, region):
    """region = (x, y, w, h) в координатах ОРИГИНАЛА — прямоугольник правки, задан
    заранее, до прогона, одинаково для всех вариантов на этом изображении.

    Возвращает CompareResult. Если other имеет другой размер — приводит к размеру
    оригинала (resize, LANCZOS) и помечает resized=True, size_mismatch=True.
    """
    orig = _to_rgb_array(original_bytes)
    other = _to_rgb_array(other_bytes)
    other_size_orig = other.size

    size_mismatch = orig.size != other.size
    resized = False
    if size_mismatch:
        other = other.resize(orig.size, Image.LANCZOS)
        resized = True

    a = np.array(orig).astype(np.int16)
    b = np.array(other).astype(np.int16)

    diff = np.abs(a - b).max(axis=2)  # (H, W), max over RGB channels
    changed = diff > THRESH

    H, W = changed.shape
    x, y, w, h = region
    x2, y2 = min(x + w, W), min(y + h, H)
    x, y = max(x, 0), max(y, 0)

    mask_inside = np.zeros_like(changed, dtype=bool)
    mask_inside[y:y2, x:x2] = True
    mask_outside = ~mask_inside

    n_inside = mask_inside.sum()
    n_outside = mask_outside.sum()

    frac_changed_total = changed.mean()
    frac_changed_inside = (changed & mask_inside).sum() / max(n_inside, 1)
    frac_changed_outside = (changed & mask_outside).sum() / max(n_outside, 1)

    # SSIM по серому, data_range=255 (сравнение всего кадра целиком, не только вне региона)
    gray_a = np.array(orig.convert("L"))
    gray_b = np.array(Image.fromarray(b.astype(np.uint8)).convert("L"))
    ssim_value = float(ssim_fn(gray_a, gray_b, data_range=255))

    return CompareResult(
        size_mismatch=size_mismatch,
        original_size=orig.size,
        other_size=other_size_orig,
        resized=resized,
        frac_changed_total=float(frac_changed_total),
        frac_changed_outside=float(frac_changed_outside),
        frac_changed_inside=float(frac_changed_inside),
        ssim_value=ssim_value,
        n_pixels_outside=int(n_outside),
        n_pixels_inside=int(n_inside),
    )
