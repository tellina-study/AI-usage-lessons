"""Вырезки лица/текста — продолжение `make_crops.py` после пополнения баланса (issue #358):
hard-02..05 × все 3 модели варианта A (ранее был только hard-01 × 2 модели) + добавочно
hard-01 × `gpt-5.4-image-2` (единственный недостающий из первого прохода). Переиспользует
те же вручную размеченные `FACE_TEXT_BOXES`, что `make_crops.py` (координаты не меняются).

**Важный нюанс, найденный при первом прогоне этого скрипта и исправленный здесь:**
`openai/gpt-5.4-image-2` возвращает кадр 1698×926, а не 1408×768 (подтверждённая техническая
ловушка варианта A, см. README) — те же координаты боксов, применённые БЕЗ масштабирования
к файлу этого размера, вырезали бы НЕ лицо/текст, а смещённый произвольный кусок кадра
(масштаб 1698/1408 ≈ 1698/926 ≈ 1,206, тот же для обеих осей — пропорции сохранены, значит
масштаб один и тот же по x и y). Боксы здесь масштабируются по фактическому размеру каждого
результата относительно эталона 1408×768 ПЕРЕД вырезанием."""
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from load_source import load_source_png_bytes  # noqa: F401 (доступно для источника при необходимости)

HERE = Path(__file__).parent
RES = HERE / "raw" / "results"
CROPS = HERE / "raw" / "crops"
CROPS.mkdir(parents=True, exist_ok=True)

REF_SIZE = (1408, 768)

# те же боксы, что make_crops.py — не переразмечаем (координаты в системе REF_SIZE)
FACE_TEXT_BOXES = {
    "hard-01": {"face": (560, 60, 900, 360), "text": (560, 440, 900, 680)},
    "hard-02": {"face": (230, 60, 560, 380), "text": (690, 60, 1280, 540)},
    "hard-03": {"face": (470, 10, 920, 400), "text": (640, 650, 790, 768)},
    "hard-04": {"face": (390, 30, 700, 420), "text": (800, 50, 1250, 630)},
    "hard-05": {"face": (700, 40, 1000, 360), "text": (430, 420, 590, 610)},
}

MODEL_SHORTS = ["gemini3pro", "gemini31flash", "gpt54img2"]
HARD_TAGS = ["hard-02", "hard-03", "hard-04", "hard-05"]  # hard-01/gemini* уже сделаны в первом проходе
EXTRA = [("hard-01", "gpt54img2")]  # недостающий из первого прохода


def scaled_box(box, actual_size):
    sx = actual_size[0] / REF_SIZE[0]
    sy = actual_size[1] / REF_SIZE[1]
    x0, y0, x1, y1 = box
    return (round(x0 * sx), round(y0 * sy), round(x1 * sx), round(y1 * sy))


written = []
pairs = [(tag, short) for tag in HARD_TAGS for short in MODEL_SHORTS] + EXTRA
for tag, short in pairs:
    boxes = FACE_TEXT_BOXES[tag]
    result_name = f"a-{short}-{tag}"
    p = RES / f"{result_name}.jpg"
    if not p.exists():
        print(f"  пропуск {result_name} — файла нет (вызов не прошёл)")
        continue
    im = Image.open(p)
    for part, box in boxes.items():
        b = scaled_box(box, im.size) if im.size != REF_SIZE else box
        out = CROPS / f"{result_name}-{part}.jpg"
        im.crop(b).convert("RGB").save(out, "JPEG", quality=90)
        written.append(out)

print(f"Готово: {len(written)} вырезок записано в raw/crops/.")
