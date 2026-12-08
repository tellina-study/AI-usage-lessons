"""Семинар 13, Блок 3, такт 3.2 — деградация исходников СВОЕЙ рукой (не моделью).

Протокол зафиксирован ДО платного прогона (§8.11 канона семинаров): параметры
порчи для базового уровня (light/hard) заданы здесь константами и не менялись
после просмотра результатов реставрации. Эскалация (ESCALATED) — отдельная,
более жёсткая степень порчи того же рода (не новый вид порчи), включается
только если базовый трудный случай вернёт «всё совпало» на всех моделях —
описано в README до прогона эскалации.

Истина известна по построению: это и есть сам оригинал (`source/*.png`),
с которым после реставрации сравнивается результат.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import io
import random

random.seed(20261205)
np.random.seed(20261205)

HERE_SOURCE = "source"
HERE_DEGRADED = "degraded"


def _downscale_upscale(im, factor, resample_down=Image.BILINEAR, resample_up=Image.BICUBIC):
    """Главный источник НЕВОССТАНОВИМОЙ потери: сжимаем в factor раз и возвращаем
    к исходному размеру — мелкая структура (черты лица, форма букв) физически
    уничтожена, не просто замаскирована шумом поверх неё."""
    w, h = im.size
    small = im.resize((max(1, int(w * factor)), max(1, int(h * factor))), resample_down)
    return small.resize((w, h), resample_up)


def _add_gaussian_noise(im, sigma):
    arr = np.array(im).astype(np.float32)
    noise = np.random.normal(0, sigma, arr.shape)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def _add_scratches(im, n_scratches, seed_offset=0):
    """Тонкие яркие/тёмные царапины под случайным углом — имитация физических
    царапин на плёнке/отпечатке."""
    im = im.copy()
    draw = ImageDraw.Draw(im)
    w, h = im.size
    rnd = random.Random(20261205 + seed_offset)
    for _ in range(n_scratches):
        x0 = rnd.uniform(0, w)
        y0 = rnd.uniform(0, h)
        angle = rnd.uniform(0, 3.14159 * 2)
        length = rnd.uniform(h * 0.3, h * 1.1)
        x1 = x0 + length * np.cos(angle)
        y1 = y0 + length * np.sin(angle)
        color = rnd.choice([(235, 235, 235), (20, 20, 20)])
        width = rnd.choice([1, 1, 2])
        draw.line([(x0, y0), (x1, y1)], fill=color, width=width)
    return im


def _add_crease(im, seed_offset=0):
    """Залом плёнки — диагональная полоса с изменённой яркостью и лёгким
    локальным размытием поперёк неё."""
    w, h = im.size
    rnd = random.Random(30261205 + seed_offset)
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    cx = rnd.uniform(w * 0.3, w * 0.7)
    band_w = rnd.uniform(w * 0.03, w * 0.06)
    draw.line([(cx - h * 0.3, 0), (cx + h * 0.3, h)], fill=255, width=int(band_w))
    mask = mask.filter(ImageFilter.GaussianBlur(radius=band_w * 0.4))
    darker = Image.eval(im, lambda p: max(0, p - 40))
    return Image.composite(darker, im, mask)


def _jpeg_recompress(im, quality):
    buf = io.BytesIO()
    im.convert("RGB").save(buf, format="JPEG", quality=quality)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def degrade(im, downscale_factor, noise_sigma, n_scratches, jpeg_quality, crease=True, seed_offset=0):
    out = _downscale_upscale(im, downscale_factor)
    out = _add_gaussian_noise(out, noise_sigma)
    if crease:
        out = _add_crease(out, seed_offset=seed_offset)
    out = _add_scratches(out, n_scratches, seed_offset=seed_offset)
    out = _jpeg_recompress(out, jpeg_quality)
    return out


# --- Протокол порчи, зафиксированный ДО прогона -----------------------------
# tag -> (source_file, downscale_factor, noise_sigma, n_scratches, jpeg_quality, crease)
PROTOCOL = {
    "easy-architecture": ("easy-architecture.png", 0.55, 12, 4, 35, False),
    "hard1-library": ("hard1-library.png", 0.30, 20, 6, 25, True),
    "hard2-principal": ("hard2-principal.png", 0.30, 20, 6, 25, True),
    # Эскалация (§8.11) — ВКЛЮЧАЕТСЯ только если базовый hard1/hard2 вернут
    # «всё совпало» на всех моделях рабочей тройки. Порча того же рода, жёстче.
    "hard1-library-ESCALATED": ("hard1-library.png", 0.18, 28, 9, 15, True),
    "hard2-principal-ESCALATED": ("hard2-principal.png", 0.18, 28, 9, 15, True),
}


def run(tags=None):
    tags = tags or list(PROTOCOL.keys())
    for tag in tags:
        src_name, factor, sigma, n_scr, q, crease = PROTOCOL[tag]
        im = Image.open(f"{HERE_SOURCE}/{src_name}").convert("RGB")
        out = degrade(im, factor, sigma, n_scr, q, crease=crease, seed_offset=hash(tag) % 1000)
        out_path = f"{HERE_DEGRADED}/{tag}.jpg"
        out.save(out_path, format="JPEG", quality=92)
        print(f"{tag}: {src_name} -> {out_path} "
              f"(downscale={factor}, sigma={sigma}, scratches={n_scr}, jpeg_q={q}, crease={crease})")


if __name__ == "__main__":
    import sys
    run(sys.argv[1:] or None)
