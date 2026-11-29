"""Вырезки-находки варианта B на кириллических исходниках (issue #358, rework2). Боксы —
НЕ те же самые, что в make_crops_b.py (старый прогон): композиции hard-01/02/05
изменились при перегенерации, артефакты теперь другие по характеру и месту (см.
tasks.json._rework2_note + README):
  - hard-01: виден стилевой/цветовой шов патча (НЕ фантомный бейдж, как в старом прогоне)
  - hard-02: модель дорисовала ПОЛНОСТЬЮ ВЫДУМАННУЮ мини-карточку с текстом
    «Q3 Project Goals / User Onboarding / Feature X Launch / Bug Fixes / Timeline / Team
    Retro» — текста, которого в природе не было (ни в исходнике, ни в промте)
  - hard-03: геометрический шов на шарфе (регион не захватывает шарф целиком)
  - hard-04: чисто, без артефактов — вырезка не нужна
  - hard-05: модель дорисовала выдуманную вывеску «OPEN Daily 7AM-5PM» с миниатюрным
    лицом мальчика рядом с чашкой — тоже полностью выдуманный контент
"""
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
RES = HERE / "raw" / "results-v2"
CROPS = HERE / "raw" / "crops-v2"
CROPS.mkdir(parents=True, exist_ok=True)

CROPS_SPEC = {
    "b-gemini31flash-hard-01-seam.jpg": ("b-gemini31flash-hard-01.jpg", (350, 260, 1050, 480)),
    "b-gemini31flash-hard-02-artifact.jpg": ("b-gemini31flash-hard-02.jpg", (250, 250, 650, 600)),
    "b-gemini31flash-hard-03-seam.jpg": ("b-gemini31flash-hard-03.jpg", (420, 350, 950, 660)),
    "b-gemini31flash-hard-05-artifact.jpg": ("b-gemini31flash-hard-05.jpg", (580, 480, 820, 660)),
}

written = []
for out_name, (src_name, box) in CROPS_SPEC.items():
    p = RES / src_name
    if not p.exists():
        print(f"  пропуск {out_name} — {src_name} не найден")
        continue
    im = Image.open(p).convert("RGB")
    im.crop(box).save(CROPS / out_name, "JPEG", quality=92)
    written.append(out_name)

print(f"Готово: {len(written)} вырезок-находок записано в raw/crops-v2/.")
