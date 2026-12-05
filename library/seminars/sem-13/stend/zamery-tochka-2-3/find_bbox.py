"""Рабочий скрипт поиска bbox эмблемы (не входит в финальный deliverable, служебный —
используется для получения кандидатных координат, которые затем проверяются глазами
Read-инструментом перед тем, как попасть в pixel_diff.py).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

NAVY = np.array([21, 46, 76])
TEAL = np.array([40, 117, 121])
WHITE_OUTLINE = np.array([255, 255, 255])


def mask_close(arr, ref, thresh):
    d = np.abs(arr.astype(int) - ref.astype(int)).max(axis=2)
    return d < thresh


def bbox_for(path, thresh=40, include_white_outline=False):
    im = Image.open(path).convert("RGB")
    a = np.array(im)
    mask = mask_close(a, NAVY, thresh) | mask_close(a, TEAL, thresh)
    if include_white_outline:
        mask = mask | mask_close(a, WHITE_OUTLINE, thresh=6)
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return None, im.size, mask.sum()
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())), im.size, int(mask.sum())


if __name__ == "__main__":
    for p in sys.argv[1:]:
        bb, size, npix = bbox_for(p)
        print(p, "size=", size, "bbox=", bb, "npix=", npix)
