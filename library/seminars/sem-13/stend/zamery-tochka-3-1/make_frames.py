"""
Такт 3.1 («Фотоотчёт занятия к публикации») — опорные кадры и тепловая карта.

ВАЖНО: эта папка не измеряет — она СОБИРАЕТ уже оплаченные данные `../zamery-2-bauman/`
(кириллический прогон, raw/source-v2 + raw/results-v2 + raw/results_a_v2.json) и
`../zamery-2-bauman/raw/results_a.json` (старый транслит-прогон, та же сцена, другой
независимый прогон) в кадры новой оси такта: "что именно говорит число" (не "чем
править кадр"). Ни одного нового платного вызова модели этот скрипт не делает — только
локальная пересборка diff-маски из уже сохранённых JPEG (та же формула, что
`zamery-2-bauman/metrics.py`: |Δ| по максимуму каналов RGB > 8) и компоновка кадров.

Схемы/кадры рисуются кодом (tools/seminar-production/README.md §2) — руками не редактируются.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
BAUMAN = HERE / ".." / "zamery-2-bauman"
OUT = HERE
THRESH = 8  # тот же порог, что zamery-2-bauman/metrics.py

FONT_PATH = "/home/harness/.local/lo-sysroot/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_PATH_B = "/home/harness/.local/lo-sysroot/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size, bold=False):
    return ImageFont.truetype(FONT_PATH_B if bold else FONT_PATH, size)


MODELS = [
    ("gemini3pro", "gemini-3-pro-image"),
    ("gemini31flash", "gemini-3.1-flash-image"),
    ("gpt54img2", "gpt-5.4-image-2"),
]

task = json.load(open(BAUMAN / "task.json"))["bauman-01"]
REGION = tuple(task["region"])  # x, y, w, h — координаты исходника 1408x768
SIGN_BOX = tuple(task["sign_box"])  # x0, y0, x1, y1
ORIG_SIZE = (1408, 768)

# числа текущего (кириллица) прогона — raw/results_a_v2.json
new_metrics = json.load(open(BAUMAN / "raw" / "results_a_v2.json"))
# числа прежнего (транслит) прогона, та же сцена, независимый повторный прогон — raw/results_a.json
old_metrics = json.load(open(BAUMAN / "raw" / "results_a.json"))


def diff_mask(orig_arr, other_img):
    """Та же формула, что metrics.compare(): |Δ| по максимуму RGB-каналов > THRESH.
    other_img ресемплится к размеру оригинала (LANCZOS), если он другой — как у
    gpt-5.4-image-2 (эта пересборка кадра — часть находки, не баг этого скрипта)."""
    if other_img.size != (orig_arr.shape[1], orig_arr.shape[0]):
        other_img = other_img.resize((orig_arr.shape[1], orig_arr.shape[0]), Image.LANCZOS)
    b = np.array(other_img.convert("RGB")).astype(np.int16)
    diff = np.abs(orig_arr.astype(np.int16) - b).max(axis=2)
    return diff > THRESH


def draw_region_boxes(draw, scale=1.0):
    x, y, w, h = REGION
    draw.rectangle(
        [x * scale, y * scale, (x + w) * scale, (y + h) * scale],
        outline=(255, 221, 0), width=3,
    )
    x0, y0, x1, y1 = SIGN_BOX
    draw.rectangle([x0 * scale, y0 * scale, x1 * scale, y1 * scale], outline=(0, 229, 255), width=3)


def make_heatmap_panel(model_short, model_full):
    src = Image.open(BAUMAN / "raw" / "source-v2" / "bauman-01.jpg").convert("RGB")
    src_arr = np.array(src)
    res = Image.open(BAUMAN / "raw" / "results-v2" / f"a-{model_short}-bauman-01.jpg").convert("RGB")
    mask = diff_mask(src_arr, res)

    # Затемнённая база — сцена, поверх неё красным кладём изменившиеся точки.
    base = Image.fromarray((src_arr * 0.55).astype("uint8")).convert("RGBA")
    red_layer = Image.new("RGBA", base.size, (255, 46, 46, 0))
    red_arr = np.array(red_layer)
    red_arr[mask] = (255, 46, 46, 165)
    red_layer = Image.fromarray(red_arr)
    panel = Image.alpha_composite(base, red_layer).convert("RGB")

    draw = ImageDraw.Draw(panel)
    draw_region_boxes(draw)
    n = new_metrics[f"a-{model_short}-bauman-01"]
    o = old_metrics[f"a-{model_short}-bauman-01"]
    # Подпись метрик внутри панели была нарисована ДО масштабирования в
    # `make_combined_heatmap` (scale = 640 / w, где w — полноразмерная
    # ширина фото, обычно 2000+px) — после масштабирования чёрная плашка с
    # текстом превращалась в нечитаемое мелкое пятно (видно на рендере n73,
    # slide s65). Числа всё равно продублированы таблицей на самом слайде
    # n73, поэтому подпись внутри панели снята целиком — только тёмная база
    # со стороны, обведённые регионы и красный слой различий.
    return panel, mask, n, o


def make_combined_heatmap():
    panels = []
    rows = []
    for short, full in MODELS:
        panel, mask, n, o = make_heatmap_panel(short, full)
        panel.save(OUT / f"heatmap-{short}.png")
        panels.append(panel)
        rows.append((short, full, n, o, mask))
        print(f"{short}: outside_v2={n['frac_changed_outside']:.4f} outside_old={o['frac_changed_outside']:.4f} "
              f"inside_v2={n['frac_changed_inside']:.4f} inside_old={o['frac_changed_inside']:.4f}")

    w, h = panels[0].size
    scale = 640 / w
    sw, sh = int(w * scale), int(h * scale)
    gap = 10
    combined = Image.new("RGB", (sw * 3 + gap * 2, sh + 70), (10, 14, 28))
    draw = ImageDraw.Draw(combined)
    draw.text((16, 12), "Тепловая карта: что изменилось вне зоны правки (кириллица, bauman-01)",
              font=font(24, bold=True), fill=(255, 255, 255))
    for i, p in enumerate(panels):
        thumb = p.resize((sw, sh), Image.LANCZOS)
        combined.paste(thumb, (i * (sw + gap), 70))
    combined.save(OUT / "heatmap-combined-3.1-g.png")
    return rows


def make_sign_strip():
    """Врезка 3.1-г: вывеска до/после — идентична на всех трёх моделях, хотя
    frac_changed_outside доходит до 0,29–0,44 (ровно там, где физически лежит вывеска)."""
    crops_dir = BAUMAN / "raw" / "crops-v2"
    src_crop = Image.open(crops_dir / "source-bauman-01-sign.jpg").convert("RGB")
    cw, ch = src_crop.size
    pad = 14
    cell_w, cell_h = cw + pad * 2, ch + pad * 2 + 30
    n_cols = 1 + len(MODELS)
    strip = Image.new("RGB", (cell_w * n_cols, cell_h + 40), (245, 247, 250))
    draw = ImageDraw.Draw(strip)
    draw.text((pad, 6), "Вывеска «ГЛАВНЫЙ УЧЕБНЫЙ КОРПУС» — до / после правки (идентична на всех трёх)",
              font=font(18, bold=True), fill=(20, 24, 40))

    def place(i, img, label):
        x0 = i * cell_w
        strip.paste(img, (x0 + pad, 40 + pad))
        draw.text((x0 + pad, 40 + pad + ch + 4), label, font=font(16), fill=(20, 24, 40))

    place(0, src_crop, "исходник")
    for i, (short, full) in enumerate(MODELS, start=1):
        p = crops_dir / f"a-{short}-bauman-01-sign.jpg"
        im = Image.open(p).convert("RGB").resize((cw, ch), Image.LANCZOS)
        place(i, im, full)
    strip.save(OUT / "sign-crops-strip.png")


def make_triple_frame():
    """3.1-д: исходник → убран человек (gemini31flash, inside=0.71 — выполнила) →
    молчаливый возврат (gemini3pro на кириллице, inside=0.097 — НЕ выполнила, человек
    остался на месте), с ценой каждого вызова."""
    src = Image.open(BAUMAN / "raw" / "source-v2" / "bauman-01.jpg").convert("RGB")
    removed = Image.open(BAUMAN / "raw" / "results-v2" / "a-gemini31flash-bauman-01.jpg").convert("RGB")
    silent = Image.open(BAUMAN / "raw" / "results-v2" / "a-gemini3pro-bauman-01.jpg").convert("RGB")

    cells = [
        (src, "исходник\n(bauman-01, кириллица)", None),
        (removed, "gemini-3.1-flash-image\nчеловек убран (inside=0,71)\n$0,0678", (0, 180, 90)),
        (silent, "gemini-3-pro-image\nчеловек на месте (inside=0,097)\nмолчаливый возврат · $0,1382", (210, 40, 40)),
    ]
    w, h = 460, int(460 * ORIG_SIZE[1] / ORIG_SIZE[0])
    gap = 14
    label_h = 90
    canvas = Image.new("RGB", (w * 3 + gap * 2, h + label_h), (245, 247, 250))
    draw = ImageDraw.Draw(canvas)
    for i, (img, label, accent) in enumerate(cells):
        thumb = img.resize((w, h), Image.LANCZOS)
        x0 = i * (w + gap)
        canvas.paste(thumb, (x0, 0))
        if accent:
            draw.rectangle([x0, 0, x0 + w - 1, h - 1], outline=accent, width=5)
        draw.multiline_text((x0 + 8, h + 8), label, font=font(17), fill=(20, 24, 40), spacing=4)
    canvas.save(OUT / "triple-frame-3.1-d.png")


if __name__ == "__main__":
    rows = make_combined_heatmap()
    make_sign_strip()
    make_triple_frame()
    print("готово:", sorted(p.name for p in OUT.glob("*.png")))
