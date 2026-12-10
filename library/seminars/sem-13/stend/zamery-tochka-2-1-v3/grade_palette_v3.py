"""Грейдер палитры версии 3 — НЕ своя копия метода: импортирует
`../zamery-tochka-2-1/grade_palette.py` и вызывает его `grade_image` как есть.
Пороги (PALETTE_THRESH=50, DRIFT_CUTOFF=15%) приходят оттуда же — подкрутить их здесь
физически нечем, менять нечего. Единственное своё — префикс файлов (`v3-`) и сводка.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
BASE = HERE.parent / "zamery-tochka-2-1"
sys.path.insert(0, str(BASE))
import grade_palette as gp  # noqa: E402  — файл версий 1/2, импорт, не копия

out = {}
for png in sorted((HERE / "final").glob("v3-*.png")):
    out[png.stem] = gp.grade_image(png)
with open(HERE / "palette-graded.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

held = sum(1 for r in out.values() if r["held_palette"])
avg = sum(r["frac_drift"] for r in out.values()) / max(len(out), 1)
print(f"Грейдер: {gp.__file__}")
print(f"Порог: дистанция <= {gp.PALETTE_THRESH}, дрейф допустим <= {gp.DRIFT_CUTOFF:.0%}")
print(f"версия 3 (гибрид): {held}/{len(out)} карточек держат палитру, ср. дрейф {avg:.1%}")
for k, v in out.items():
    print(f"  {k:30s} дрейф={v['frac_drift']:.1%} {'OK' if v['held_palette'] else 'НЕТ'}")
