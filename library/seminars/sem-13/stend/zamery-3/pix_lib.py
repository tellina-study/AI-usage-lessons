"""Общий код пикселизации/блюра — используется и способом A (затирание), и атакой
(attack_pixelation.py), чтобы алгоритм восстановления работал ПРОТИВ ТОГО ЖЕ самого
фильтра, которым затирали (не против своей отдельной переизобретённой версии)."""
from PIL import Image, ImageFilter


def snap_box(box, block_size, pad=6, canvas_size=None):
    """Расширяет box на pad и округляет наружу до кратного block_size — так строится
    прямоугольник, который реально уйдёт под пикселизацию (ровно кратен сетке)."""
    x0, y0, x1, y1 = box
    x0 -= pad
    y0 -= pad
    x1 += pad
    y1 += pad
    x0 = int(x0 // block_size) * block_size
    y0 = int(y0 // block_size) * block_size
    x1 = -(-int(x1) // block_size) * block_size
    y1 = -(-int(y1) // block_size) * block_size
    if canvas_size:
        x1 = min(x1, canvas_size[0])
        y1 = min(y1, canvas_size[1])
    return (x0, y0, x1, y1)


def pixelate_region(im, box, block_size):
    """Линейный box-фильтр: усредняет каждый block_size×block_size блок (Image.BOX
    при уменьшении — это и есть усреднение), затем растягивает обратно NEAREST —
    получается классическая пикселизация, та самая, на которую рассчитан Depix
    («works on pixelized images that were created with a linear box filter»,
    kejs-3-obzor.md §2)."""
    x0, y0, x1, y1 = box
    region = im.crop((x0, y0, x1, y1))
    w, h = region.size
    small = region.resize((max(1, w // block_size), max(1, h // block_size)), Image.BOX)
    pix = small.resize((w, h), Image.NEAREST)
    out = im.copy()
    out.paste(pix, (x0, y0))
    return out


def blur_region(im, box, radius):
    x0, y0, x1, y1 = box
    region = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(radius))
    out = im.copy()
    out.paste(region, (x0, y0))
    return out


def mse(a, b):
    """Среднеквадратичная ошибка по пикселям двух RGB-изображений одного размера."""
    pa = list(a.getdata())
    pb = list(b.getdata())
    n = len(pa)
    total = 0.0
    for (r1, g1, b1), (r2, g2, b2) in zip(pa, pb):
        total += (r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2
    return total / (n * 3)
