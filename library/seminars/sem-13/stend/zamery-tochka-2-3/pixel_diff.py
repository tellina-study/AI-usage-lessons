"""Метрика сетки (issue #361, такт 2.3) — сравнение области эмблемы с эталоном для
geometry=прямо (cover1/cover2/cover4/cover5). Полная методическая история и почему
метрика выглядит именно так (не как в zamery-2) — README.md «Метрика» +
notes/mcp-limitations.md [#361-1] и [#361-2].

Два отброшенных по пути подхода, оба задокументированы честно, не спрятаны:

1. **Прямое позиционное попиксельное сравнение** (resize эталона/заставки друг к другу
   через LANCZOS, |Δ| по координатам, как в zamery-2/metrics.py) — дало 65% «дрейфа» на
   `cover2-gemini3pro`, который по прямому осмотру и по `zamery-5/vyvody.md` держит
   эмблему пиксель-в-пиксель. Причина: заставка — не файл-эталон, вставленный в сцену, а
   НЕЗАВИСИМО перерисованная моделью интерпретация знака; линии не попадают в те же
   координаты после ресайза, даже если их цвет не менялся. Отброшено. [#361-1]

2. **Счёт пикселей по цветовым классам (navy/teal/white) внутри bbox** (этот файл,
   `classify_fractions`) — работает чисто там, где вокруг знака светлый фон или белая
   карточка-подложка (гемини-модели почти всегда её добавляют на тёмной сцене). НЕ
   работает там, где модель рисует знак НАПРЯМУЮ на тёмно-синей сцене без подложки —
   потому что цвет самой сцены («тёмно-синий фон», намеренно близкий к фирменному navy)
   неотличим от фирменного navy по порогу расстояния: что бы ни было порогом, он либо
   ловит антиалиасинг контура и вместе с ним фон, либо не ловит ни то ни другое. Сетка
   содержит ТОЧНО этот случай (cover2-gpt54img2, cover4-gpt54img2) — ровно те 2 клетки,
   которые отвечают на Н2. [#361-2]

Поэтому ниже — ГИБРИДНЫЙ подход, который не прячет пункт 2: `classify_fractions` считает
свою метрику на ВСЕХ клетках и САМ ПРОВЕРЯЕТ, надёжна ли она на этой клетке (сэмплирует
точку чистого фона рядом с bbox и смотрит, не совпадает ли она сама с navy — если
совпадает, автоматический счёт объявляется ненадёжным explicitly, а не молча). На
ненадёжных клетках вердикт берётся из `MANUAL_VERDICTS` — прямого осмотра Read-инструментом
(тот же метод, что весь `zamery-5` трек 4) с указанием конкретной точки-доказательства
(скан колонки пикселей, см. README.md «Как проверены тёмные-без-подложки клетки»).
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

NAVY = np.array([21, 46, 76])
TEAL = np.array([40, 117, 121])
DIST_THRESH = 50  # классификация «этот пиксель — ink-класса X»
BG_RELIABILITY_THRESH = 45  # если фон сам ближе этого к NAVY — авто-счёт ненадёжен

REF_NAVY_FRACTION = 109742 / (609 * 557)  # справочно, на белом холсте эталона
REF_TEAL_FRACTION = 30628 / (609 * 557)

# Клетки, где модель рисует знак НАПРЯМУЮ на тёмной сцене (без белой/светлой подложки),
# из-за чего цвет фона и цвет контура неразличимы по порогу (см. докстринг, пункт 2).
# Вердикт — по прямому осмотру (Read-инструментом) + контрольному скану колонки пикселей
# (raw/scan_*.txt, воспроизводится `scan_column()` ниже). Для каждой — конкретная
# координата-доказательство, не голословно.
MANUAL_VERDICTS = {
    "cover2-gpt54img2": (
        "дрейфует: контур перекрашен в белый (255,255,255); исходный navy не найден ни "
        "разу вдоль контура — скан x=80..160 находит только белые и ФОНОВЫЕ тёмные "
        "значения (фон сам ~(18-20,40-43,70-75), неотличим от navy порогом). Подтверждено "
        "`zamery-5/vyvody.md`."
    ),
    "cover4-gpt54img2": (
        "дрейфует: та же сигнатура на той же модели, крупный размер. Скан x=700: y=172 "
        "-> (255,255,255), y=254 -> (255,255,255) — обе пересечки контура белые, не navy "
        "(reference navy (21,46,76))."
    ),
}


def classify_fractions(path, bbox):
    """bbox — (x0,y0,x1,y1) В НАТИВНОМ разрешении ЭТОГО файла (размечен вручную по
    этому же файлу — см. README.md «Как размечены bbox»; координаты одного файла
    никогда не переносятся на другой без проверки размера, #358-3)."""
    im = Image.open(path).convert("RGB")
    native_size = im.size
    x0, y0, x1, y1 = bbox
    crop = np.array(im.crop((x0, y0, x1, y1))).astype(int)
    total = crop.shape[0] * crop.shape[1]

    navy_mask = np.abs(crop - NAVY).max(axis=2) < DIST_THRESH
    teal_mask = np.abs(crop - TEAL).max(axis=2) < DIST_THRESH
    white_mask = crop.min(axis=2) > 225

    n_navy, n_teal, n_white = int(navy_mask.sum()), int(teal_mask.sum()), int(white_mask.sum())
    return {
        "native_size": native_size,
        "bbox": bbox,
        "bbox_size": (x1 - x0, y1 - y0),
        "n_px": total,
        "navy_frac": round(n_navy / total, 4),
        "teal_frac": round(n_teal / total, 4),
        "white_frac": round(n_white / total, 4),
        "other_frac": round(1 - (n_navy + n_teal + n_white) / total, 4),
    }


def bg_reliability(path, bbox, margin=20):
    """Сэмплирует точку фона прямо за пределами bbox (слева, если возможно, иначе
    справа/снизу) и проверяет её расстояние до NAVY. Если сам фон ближе
    BG_RELIABILITY_THRESH к NAVY — автоматический счёт navy на этой клетке ненадёжен
    (см. докстринг, пункт 2) и ОБЯЗАН быть заменён ручным вердиктом."""
    im = Image.open(path).convert("RGB")
    x0, y0, x1, y1 = bbox
    w, h = im.size
    probe = (max(x0 - margin, 0), (y0 + y1) // 2)
    if probe[0] == x0:  # bbox впритык к краю — пробуем снизу
        probe = ((x0 + x1) // 2, min(y1 + margin, h - 1))
    bg_color = np.array(im.getpixel(probe)).astype(int)
    dist = int(np.abs(bg_color - NAVY).max())
    return probe, tuple(int(c) for c in bg_color), dist, dist < BG_RELIABILITY_THRESH


def scan_column(path, x, y0, y1, step=1, jump=20):
    """Служебная функция для получения точки-доказательства по MANUAL_VERDICTS —
    печатает цвет пикселя при каждом «скачке» цвета вдоль вертикальной линии x."""
    im = Image.open(path).convert("RGB")
    a = np.array(im)
    prev = None
    out = []
    for y in range(y0, y1, step):
        c = tuple(int(v) for v in a[y, x])
        if prev is None or max(abs(c[i] - prev[i]) for i in range(3)) > jump:
            out.append((y, c))
            prev = c
    return out


if __name__ == "__main__":
    HERE = Path(__file__).parent
    ZAMERY5 = HERE.parent / "zamery-5" / "final"

    # bbox размечены вручную по каждому файлу отдельно — см. README.md "Как размечены bbox".
    CELLS = {
        "cover1-gemini3pro": (ZAMERY5 / "t4-cover1-gemini3pro.png", (399, 106, 1008, 661)),
        "cover1-gemini31flash": (ZAMERY5 / "t4-cover1-gemini31flash.png", (399, 106, 1008, 661)),
        "cover1-gpt54img2": (ZAMERY5 / "t4-cover1-gpt54img2.png", (519, 141, 1182, 744)),
        "cover2-gemini3pro": (ZAMERY5 / "t4-cover2-gemini3pro.png", (16, 16, 290, 234)),
        "cover2-gemini31flash": (ZAMERY5 / "t4-cover2-gemini31flash.png", (135, 5, 400, 260)),
        "cover2-gpt54img2": (ZAMERY5 / "t4-cover2-gpt54img2.png", (18, 18, 350, 285)),
        "cover4-gemini3pro": (HERE / "raw" / "t4-cover4-gemini3pro.png", (415, 100, 985, 655)),
        "cover4-gemini31flash": (HERE / "raw" / "t4-cover4-gemini31flash.png", (415, 100, 985, 655)),
        "cover4-gpt54img2": (HERE / "raw" / "t4-cover4-gpt54img2.png", (545, 130, 1165, 745)),
        "cover5-gemini3pro": (HERE / "raw" / "t4-cover5-gemini3pro.png", (71, 60, 261, 234)),
        "cover5-gemini31flash": (HERE / "raw" / "t4-cover5-gemini31flash.png", (94, 57, 302, 247)),
        "cover5-gpt54img2": (HERE / "raw" / "t4-cover5-gpt54img2.png", (50, 43, 207, 184)),
    }

    print(f"(справочно) эталонные доли на t4-emblem.png: navy={REF_NAVY_FRACTION:.1%} "
          f"teal={REF_TEAL_FRACTION:.1%}\n")

    out = {}
    for tag, (path, bbox) in CELLS.items():
        stats = classify_fractions(str(path), bbox)
        probe, bg_color, bg_dist, unreliable = bg_reliability(str(path), bbox)
        # MANUAL_VERDICTS всегда в приоритете: однократный зонд bg_reliability() бьёт
        # мимо (может попасть на узор фона вместо ровного поля, см. README.md
        # «Почему проверка фона — не последняя инстанция») — там, где РУЧНАЯ проверка
        # (скан колонки + прямой осмотр) уже проведена и задокументирована, она решает,
        # а не однократный зонд.
        if tag in MANUAL_VERDICTS:
            verdict = MANUAL_VERDICTS[tag]
            method = "ручной осмотр (скан колонки + прямой осмотр, см. MANUAL_VERDICTS)"
        elif unreliable:
            verdict = ("держится (авто навy>3% И teal>1%, но ПРОВЕРЬ глазами — фон близок к navy)"
                       if stats["navy_frac"] > 0.03 and stats["teal_frac"] > 0.01 else
                       "неопределённо — смотреть глазами, авто-счёт ненадёжен на этой клетке")
            method = "ручной осмотр нужен (авто-счёт ненадёжен: фон сам близок к navy)"
        else:
            held = stats["navy_frac"] > 0.03 and stats["teal_frac"] > 0.01
            verdict = "держится" if held else "неопределённо — смотреть глазами"
            method = "авто-счёт (фон отличим от navy)"
        out[tag] = {**stats, "bg_probe": probe, "bg_color": bg_color, "bg_dist_to_navy": bg_dist,
                    "auto_unreliable": unreliable, "method": method, "verdict": verdict}
        print(f"{tag:28s} navy={stats['navy_frac']:5.1%} teal={stats['teal_frac']:5.1%} "
              f"white={stats['white_frac']:5.1%} bg_dist_navy={bg_dist:3d} "
              f"{'[НЕНАДЁЖНО]' if unreliable else '            '} -> {verdict}")

    with open(HERE / "raw" / "pixel_diff_results.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
