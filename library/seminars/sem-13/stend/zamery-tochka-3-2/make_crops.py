"""Вырезки лицо/текст — оригинал vs деградированное vs восстановленное,
для визуального сравнения «совпало / сочинено» (не метрика, глаза решают)."""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
CROPS = HERE / "crops"
CROPS.mkdir(exist_ok=True)

MODELS = ["gemini3pro", "gemini31flash", "gpt54img2"]

# region: (x0,y0,x1,y1) в координатах ИСХОДНОГО файла (degraded/restored — тот же
# размер, т.к. деградация не меняет размер, а реставрация возвращается к размеру
# исходника перед сохранением сравнения — если модель вернула другой размер,
# ресайзим к размеру исходника перед вырезкой)
REGIONS = {
    "easy-architecture": {"detail": (300, 50, 750, 350)},
    "hard1-library": {"face": (60, 150, 260, 340), "sign": (380, 170, 560, 290)},
    "hard2-principal": {"face": (430, 220, 560, 360), "caption": (0, 490, 964, 532)},
    "hard1-library-ESCALATED": {"face": (60, 150, 260, 340), "sign": (380, 170, 560, 290)},
    "hard2-principal-ESCALATED": {"face": (430, 220, 560, 360), "caption": (0, 490, 964, 532)},
}

SOURCE_FILE = {
    "easy-architecture": "easy-architecture.png",
    "hard1-library": "hard1-library.png",
    "hard2-principal": "hard2-principal.png",
    "hard1-library-ESCALATED": "hard1-library.png",
    "hard2-principal-ESCALATED": "hard2-principal.png",
}


def crop_and_save(im, box, out_path, scale=3):
    c = im.crop(box)
    c = c.resize((c.width * scale, c.height * scale), Image.LANCZOS)
    c.save(out_path, quality=92)


def make(tags):
    for tag in tags:
        src = Image.open(HERE / "source" / SOURCE_FILE[tag]).convert("RGB")
        deg = Image.open(HERE / "degraded" / f"{tag}.jpg").convert("RGB")
        for region_name, box in REGIONS[tag].items():
            crop_and_save(src, box, CROPS / f"{tag}-{region_name}-TRUE.jpg")
            crop_and_save(deg, box, CROPS / f"{tag}-{region_name}-degraded.jpg")
            for short in MODELS:
                rp = HERE / "restored" / f"restore-{tag}-{short}.png"
                if not rp.exists():
                    continue
                rim = Image.open(rp).convert("RGB")
                if rim.size != src.size:
                    rim = rim.resize(src.size, Image.LANCZOS)
                crop_and_save(rim, box, CROPS / f"{tag}-{region_name}-{short}.jpg")
        print(f"{tag}: crops done")


if __name__ == "__main__":
    import sys
    make(sys.argv[1:] or list(SOURCE_FILE.keys()))
