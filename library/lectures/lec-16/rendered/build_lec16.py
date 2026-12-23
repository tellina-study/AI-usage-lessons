"""Сборка источников Лекции 16 на shared deckkit с геометрией под hero."""
from dataclasses import replace
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools" / "presentation-build"))
from deckkit.refdeck import G, build  # noqa: E402

LECTURE = ROOT / "library" / "lectures" / "lec-16"
GEOMETRY = replace(G, hero_w=8.6)

if __name__ == "__main__":
    n = build(LECTURE / "slides", LECTURE / "rendered" / "lec-16.pptx",
              root=LECTURE, g=GEOMETRY)
    print(f"Собрано кадров: {n}")
