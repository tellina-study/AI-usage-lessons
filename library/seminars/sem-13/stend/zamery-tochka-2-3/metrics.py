"""Метрика расширенного замера такта 3 (issue #361, Н2 прожарки блока 2).

Переиспользует стиль `zamery-2/metrics.py` (THRESH=8 по максимуму из RGB-каналов,
numpy+PIL), но добавляет автоматическое обнаружение области эмблемы по цветовой
маске (эталон на выходе — произвольный фон/размер/позиция, фиксированного региона
правки, как в Кейсе 2, здесь нет).

Два режима, и один из них — честно проваленный эксперимент, оставленный в коде
(не удалён), потому что его провал сам по себе методическая находка:

1. `compare_direct_geometry()` — ПОПЫТКА строгого pixel-diff (как в zamery-2,
   THRESH=8 по максимуму каналов) для геометрии "прямо" (cover1/cover2/
   darklarge/lightsmall), с выравниванием через `skimage.feature.match_template`
   (FFT, перебор масштабов) поверх независимо найденного bbox. **Эмпирически
   не работает**: даже на заведомо держащих цвет кадрах (cover1-gemini3pro,
   zamery-5) frac_changed выходил >0.3-0.7 — тонкие линии логотипа (3-8px)
   делают пиксель-диф гиперчувствительным к суб-пиксельному сдвигу между
   двумя НЕЗАВИСИМЫМИ рендерами (не редактирование одного холста, как в
   Кейсе 2, а полная пересборка сцены моделью). Функция оставлена в коде для
   прозрачности процесса, но её число НЕ используется как основание вердикта
   в `run_metrics.py` — см. README.md §«Почему pixel-diff не сработал».

2. `color_presence(...)` — проверка присутствия эталонных цветов внутри
   найденной области: доля пикселей близких к navy, доля близких к teal, и
   доминирующий цвет среди "непонятных" (не близких ни к одному из двух)
   пикселей — кандидат на "цвет-замену". Регистрация (выравнивание) здесь НЕ
   нужна — метод толерантен к повороту/перспективе (изначально задуман для
   angle/darksmall-mug), и по факту это единственный автоматический метод,
   переживший проверку на заведомо известных случаях. **Но и у него есть
   граница**: на тёмных декоративных фонах (cover2, darklarge) фон САМ
   нарисован в той же navy/teal палитре, что и эмблема — попытка
   background-correction (вычесть долю navy/teal в угловых сэмплах фона)
   показала, что фон почти ПОЛНОСТЬЮ состоит из navy/teal-подобных пикселей
   (bg_navy доходит до 0.87-1.0), и вычитание не вытягивает чистый сигнал
   чернил. Поэтому на cover2/darklarge это число приводится как
   ИНФОРМАЦИОННОЕ, а не как основание вердикта — вердикт для этих 6 ячеек
   берётся из прямого визуального осмотра (см. run_metrics.py
   VISUAL_VERDICTS, с обоснованием на каждую ячейку).
"""
import io
from dataclasses import dataclass

import numpy as np
from PIL import Image

THRESH = 8  # порог "точка изменилась", максимум по каналам RGB, 0-255 (как в zamery-2)

# Эталонные цвета эмблемы считаны динамически с t4-emblem.png функцией
# extract_reference_colors() ниже — НЕ жёстко прописаны здесь (замерено:
# navy=#102848, teal=#287078, см. run_metrics.py / summary_tochka23.json).


def _load_rgb(path_or_bytes):
    if isinstance(path_or_bytes, (bytes, bytearray)):
        return Image.open(io.BytesIO(path_or_bytes)).convert("RGB")
    return Image.open(path_or_bytes).convert("RGB")


def hex_of(rgb):
    return "#%02x%02x%02x" % tuple(int(v) for v in rgb)


def arr_min_channel_below(arr, thresh):
    """Маска "не белый" на массиве HxWx3 — минимум по каналам ниже thresh.
    Используется, чтобы отделить "чернила" логотипа от фона карточки эталона."""
    return arr.min(axis=2) < thresh


def extract_reference_colors(emblem_path, dark_thresh=200, quant=8, min_cluster_dist=40):
    """Находит 2 самых частых цвета на эталоне эмблемы.

    Первая попытка (k-means по всем "не чисто белым" пикселям) смешивала
    анти-алиасинг на границе навy-контура с белым фоном в отдельный ложный
    кластер, что тянуло оценку "teal" к серому (проверено вручную на
    t4-emblem.png — видно глазами, что линии мозга тёмно-бирюзовые, а не
    серые). Исправлено: фильтр строже (min channel < dark_thresh=200,
    а не <245) отсекает именно размытые анти-алиасинг-пиксели у белого фона;
    дальше — квантование до кубов `quant` + жадный выбор топ-2 ПО ЧАСТОТЕ,
    разнесённых минимум на `min_cluster_dist` по RGB (не k-means — так виднее
    и воспроизводимее, что именно взято).

    Возвращает dict(navy=(r,g,b), teal=(r,g,b), navy_hex, teal_hex, navy_frac, teal_frac).
    """
    im = _load_rgb(emblem_path)
    arr = np.array(im).astype(np.int32)
    pix = arr.reshape(-1, 3)
    dark_mask = pix.min(axis=1) < dark_thresh
    dark = pix[dark_mask]
    if len(dark) == 0:
        raise RuntimeError("extract_reference_colors: эталон не содержит тёмных пикселей")

    quantized = (dark // quant * quant)
    uniq, counts = np.unique(quantized, axis=0, return_counts=True)
    order = np.argsort(-counts)
    uniq, counts = uniq[order], counts[order]

    c0 = uniq[0].astype(float)
    cnt0 = int(counts[0])
    c1, cnt1 = None, 0
    for u, c in zip(uniq[1:], counts[1:]):
        if np.linalg.norm(u.astype(float) - c0) >= min_cluster_dist:
            c1, cnt1 = u.astype(float), int(c)
            break
    if c1 is None:
        raise RuntimeError("extract_reference_colors: второй кластер не найден "
                            "(эталон содержит только один не-белый цвет?)")

    # Группа 1 по частоте включает и анти-алиасинг-пиксели близкого оттенка —
    # считаем долю через близость (не только exact-quant-bucket), честная
    # оценка площади, а не только пик гистограммы.
    d_to_c0 = np.linalg.norm(dark.astype(float) - c0, axis=1)
    d_to_c1 = np.linalg.norm(dark.astype(float) - c1, axis=1)
    near_c0 = (d_to_c0 < min_cluster_dist / 2) & (d_to_c0 <= d_to_c1)
    near_c1 = (d_to_c1 < min_cluster_dist / 2) & (d_to_c1 < d_to_c0)
    frac0 = float(near_c0.sum() / len(dark))
    frac1 = float(near_c1.sum() / len(dark))

    # навигация: более тёмный/синий кластер (меньше суммы R+G, больше B-доминанта
    # над G) считаем navy; более зелёный/бирюзовый — teal.
    if c0[1] <= c1[1]:  # меньше green-канала -> navy
        navy, teal = c0, c1
        navy_frac, teal_frac = frac0, frac1
    else:
        navy, teal = c1, c0
        navy_frac, teal_frac = frac1, frac0

    return {
        "navy": tuple(round(float(v)) for v in navy),
        "teal": tuple(round(float(v)) for v in teal),
        "navy_hex": hex_of(navy),
        "teal_hex": hex_of(teal),
        "navy_frac": navy_frac,
        "teal_frac": teal_frac,
    }


def find_bbox_by_color(frame_path_or_bytes, target_colors, color_dist_thresh=38, pad=6,
                        min_component_px=1500, max_area_frac=0.5, min_fill=0.12,
                        search_region=None):
    """Находит bounding box ОСНОВНОГО связного пятна пикселей, близких (евклидово
    расстояние по RGB) к любому из target_colors.

    ПОЧЕМУ связные компоненты, а не просто min/max по всей маске (первая версия
    этой функции): на тёмных обложках (cover2/darklarge) декоративный фон рисуется
    В ТОЙ ЖЕ цветовой гамме, что и эмблема (тёмно-синий фон практически неотличим
    по RGB от тёмно-синего контура книги — замерено: евклидово расстояние ~9),
    поэтому простой глобальный mask.min/max захватывал весь кадр целиком
    (вручную проверено на 6 кадрах, см. raw/contact_sheet_bbox.png). Связные
    компоненты + фильтр "не крупнее max_area_frac кадра" + "не слишком разрежен"
    (min_fill) отделяют компактное пятно эмблемы от фона/декора в БОЛЬШИНСТВЕ
    случаев, но не во всех — 3 кадра из 16 потребовали ручной/полуручной правки
    поверх этой функции (см. run_metrics.py MANUAL_BBOX_OVERRIDES и README.md).

    `search_region=(x0,y0,x1,y1)` — опционально ограничивает поиск под-областью
    кадра (используется, когда в кадре есть ВТОРОЙ, незапрошенный экземпляр
    эмблемы — см. lightsmall-gemini3pro в run_metrics.py).

    Возвращает (x, y, w, h, n_matched_pixels) или None, если ничего убедительного
    не найдено — вызывающий код обязан пометить bbox_manual_needed=True и не
    выдумывать координаты молча."""
    im = _load_rgb(frame_path_or_bytes)
    arr = np.array(im).astype(np.int32)
    H, W, _ = arr.shape
    ox, oy = 0, 0
    if search_region is not None:
        x0r, y0r, x1r, y1r = search_region
        arr = arr[y0r:y1r, x0r:x1r]
        ox, oy = x0r, y0r

    mask = np.zeros(arr.shape[:2], dtype=bool)
    for color in target_colors:
        d = np.linalg.norm(arr - np.array(color), axis=2)
        mask |= d < color_dist_thresh

    from scipy import ndimage
    lbl, n_comp = ndimage.label(mask, structure=np.ones((3, 3)))
    if n_comp == 0:
        return None
    sizes = ndimage.sum(mask, lbl, range(1, n_comp + 1))

    candidates = []
    for i in range(1, n_comp + 1):
        cnt = sizes[i - 1]
        if cnt < min_component_px:
            continue
        ys, xs = np.where(lbl == i)
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        bw, bh = int(x1 - x0 + 1), int(y1 - y0 + 1)
        fill = cnt / (bw * bh)
        area_frac = (bw * bh) / (arr.shape[0] * arr.shape[1])
        candidates.append((int(cnt), fill, area_frac, (int(x0), int(y0), bw, bh)))
    candidates.sort(key=lambda c: -c[0])

    filtered = [c for c in candidates if c[2] <= max_area_frac and c[1] > min_fill]
    if not filtered:
        return None
    cnt, fill, area_frac, (x0, y0, bw, bh) = filtered[0]
    x0, y0 = x0 + ox, y0 + oy
    x0p, y0p = max(0, x0 - pad), max(0, y0 - pad)
    x1p, y1p = min(W, x0 + bw + pad), min(H, y0 + bh + pad)
    return (int(x0p), int(y0p), int(x1p - x0p), int(y1p - y0p), int(cnt))


def crop_reference_to_emblem(emblem_path, target_colors, color_dist_thresh=55, pad=4):
    """Обрезает эталон t4-emblem.png до bbox самой эмблемы (убирает белый фон) тем же
    способом (цветовая маска), чтобы сравнение region-vs-region было честным (не
    белый фон эталона против белого фона кадра)."""
    bbox = find_bbox_by_color(emblem_path, target_colors, color_dist_thresh, pad)
    if bbox is None:
        raise RuntimeError("crop_reference_to_emblem: эмблема не найдена на эталоне")
    x, y, w, h, n = bbox
    im = _load_rgb(emblem_path)
    return im.crop((x, y, x + w, y + h)), bbox


@dataclass
class DirectGeomResult:
    bbox: tuple
    bbox_manual_needed: bool
    n_matched_pixels: int
    frac_changed: float
    navy_drift_frac: float  # доля ex-navy пикселей, ставших заметно светлее/белее
    best_scale: float = 1.0  # масштаб эталона, давший лучшее совпадение при выравнивании
    note: str = ""


def compare_direct_geometry(frame_path_or_bytes, ref_crop_img, bbox, navy_color,
                             white_like_thresh=60, search_pad=18,
                             scales=(0.90, 0.94, 0.97, 1.0, 1.03, 1.06, 1.10)):
    """Прямая геометрия: приводит ref_crop_img к размеру bbox (LANCZOS), вырезает тот
    же регион из кадра, считает frac_changed (|Δ|>THRESH по максимуму каналов) и
    отдельно navy_drift_frac — долю пикселей, которые НА ЭТАЛОНЕ были близки к navy,
    а В КАДРЕ стали заметно светлее/белее (именно тот дрейф из zamery-5 трек 4:
    navy → белый).

    **Выравнивание.** bbox находится НЕЗАВИСИМО на эталоне и на каждом кадре
    через связные компоненты — их края/масштаб не обязаны совпасть пиксель-в-
    пиксель (замерено: без выравнивания даже заведомо держащие цвет модели
    давали frac_changed>0.7 — на тонких линиях логотипа сдвиг на несколько
    пикселей засчитывает ВЕСЬ контур как "изменившийся"). Поэтому позиция
    ищется через `skimage.feature.match_template` (FFT-based normalized
    cross-correlation, быстро — не brute-force по пикселям) на сером канале,
    отдельно для нескольких `scales` множителя размера эталона — выбирается
    комбинация (масштаб, сдвиг) с максимальной корреляцией, и ИМЕННО на ней
    считается итоговый frac_changed/navy_drift_frac."""
    from skimage.feature import match_template

    x, y, w, h, n = bbox
    im = _load_rgb(frame_path_or_bytes)
    W_im, H_im = im.size
    x0 = max(0, x - search_pad)
    y0 = max(0, y - search_pad)
    x1 = min(W_im, x + w + search_pad)
    y1 = min(H_im, y + h + search_pad)
    padded_region = np.array(im.crop((x0, y0, x1, y1))).astype(np.float32)
    padded_gray = padded_region.mean(axis=2)

    best = None  # (corr, b_array, a_array)
    for scale in scales:
        sw, sh = max(4, int(round(w * scale))), max(4, int(round(h * scale)))
        if sw >= padded_region.shape[1] or sh >= padded_region.shape[0]:
            continue
        ref_resized = ref_crop_img.resize((sw, sh), Image.LANCZOS)
        a_try = np.array(ref_resized).astype(np.float32)
        a_gray = a_try.mean(axis=2)
        corr = match_template(padded_gray, a_gray)
        iy, ix = np.unravel_index(np.argmax(corr), corr.shape)
        peak = float(corr[iy, ix])
        if best is None or peak > best[0]:
            b_try = padded_region[iy:iy + sh, ix:ix + sw].astype(np.int16)
            best = (peak, b_try, a_try.astype(np.int16), scale)

    _, b, a, best_scale = best

    # Считаем diff ТОЛЬКО по пикселям "чернил" эталона (navy/teal), не по всему
    # прямоугольнику bbox. ПОЧЕМУ: bbox — прямоугольник, а сам рисунок логотипа
    # has негативное пространство (просветы между страницами книги, "небо" над
    # обложкой и т.п.) — там эталон показывает БЕЛЫЙ фон своей карточки, а кадр
    # показывает СВОЙ фон сценария (тёплый градиент/тёмно-синий) — это разница
    # ФОНА СЦЕНАРИЯ, ожидаемая и намеренная, а не дрейф логотипа. Без маски
    # frac_changed был >0.7 даже там, где сам логотип пиксель-в-пиксель совпадал
    # (замерено на cover1-gemini3pro, заведомо держащем цвет по zamery-5).
    ink_mask = arr_min_channel_below(a, 235)  # не-белые пиксели эталона = чернила
    diff = np.abs(a - b).max(axis=2)
    n_ink = int(ink_mask.sum())
    frac_changed = float((diff[ink_mask] > THRESH).mean()) if n_ink > 0 else float((diff > THRESH).mean())

    navy = np.array(navy_color)
    dist_to_navy_ref = np.linalg.norm(a - navy, axis=2)
    was_navy = dist_to_navy_ref < 45
    # "стало заметно светлее/белее" = в кадре далеко от navy И близко к белому/светлому
    dist_to_navy_now = np.linalg.norm(b - navy, axis=2)
    brightness_now = b.mean(axis=2)
    became_light = (dist_to_navy_now > 60) & (brightness_now > 180)
    n_was_navy = int(was_navy.sum())
    navy_drift_frac = float((was_navy & became_light).sum() / n_was_navy) if n_was_navy > 0 else 0.0

    return DirectGeomResult(
        bbox=bbox, bbox_manual_needed=False, n_matched_pixels=n,
        frac_changed=frac_changed, navy_drift_frac=navy_drift_frac,
        best_scale=best_scale,
    )


@dataclass
class ColorPresenceResult:
    bbox: tuple
    bbox_manual_needed: bool
    n_matched_pixels: int
    color_match_navy: float
    color_match_teal: float
    unmatched_frac: float
    dominant_unmatched_color_hex: str
    note: str = ""


def color_presence(frame_path_or_bytes, bbox, navy_color, teal_color, match_thresh=40):
    """Для геометрии угол/предмет: внутри bbox считает долю пикселей близких к navy,
    близких к teal, и доминирующий цвет среди "непонятных" (не близких ни к одному
    эталонному цвету) — кандидат на "цвет, которым заменили эталонный". Явно слабее
    по доказательности, чем pixel-diff — это НЕ точный замер дрейфа, а индикатор
    присутствия/замены цвета."""
    x, y, w, h, n_bbox = bbox
    im = _load_rgb(frame_path_or_bytes)
    region = np.array(im.crop((x, y, x + w, y + h))).astype(np.int32)
    flat = region.reshape(-1, 3)

    d_navy = np.linalg.norm(flat - np.array(navy_color), axis=1)
    d_teal = np.linalg.norm(flat - np.array(teal_color), axis=1)
    match_navy = d_navy < match_thresh
    match_teal = d_teal < match_thresh
    matched = match_navy | match_teal
    unmatched = flat[~matched]

    dominant_hex = "n/a"
    if len(unmatched) > 0:
        # округление до кубов 16x16x16, чтобы не ловить шум антиалиасинга
        quant = (unmatched // 16 * 16)
        uniq, counts = np.unique(quant, axis=0, return_counts=True)
        dominant = uniq[np.argmax(counts)]
        dominant_hex = hex_of(dominant)

    n_total = len(flat)
    return ColorPresenceResult(
        bbox=bbox, bbox_manual_needed=False, n_matched_pixels=n_bbox,
        color_match_navy=float(match_navy.sum() / n_total),
        color_match_teal=float(match_teal.sum() / n_total),
        unmatched_frac=float((~matched).sum() / n_total),
        dominant_unmatched_color_hex=dominant_hex,
    )
