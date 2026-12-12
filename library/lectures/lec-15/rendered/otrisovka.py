#!/usr/bin/env python3
"""Отрисовка деки в PDF и снимки кадров — без libreoffice и pdftoppm в PATH.

ЗАЧЕМ ЭТО ОТДЕЛЬНОЙ ПРОГРАММОЙ. Круг 12.12.2026: исполнитель доложил
«в этом окружении нет ни libreoffice, ни pdftoppm» и собрал деку, НЕ ПОСМОТРЕВ
кадры глазами. Доклад был честен по следствию и неверен по причине: libreoffice
есть — portable, вне PATH, и ему не хватает одной библиотеки, которая лежит в
кэше того же аккаунта. Оба пути ниже найдены поиском по файловой системе, а не
по PATH; закреплены здесь, чтобы следующий круг не повторил вывод «отрисовать
нечем» и не пропустил визуальную половину приёмки.

pdftoppm/pdftocairo в окружении действительно нет — PDF растеризуется pymupdf.
"""
import pathlib
import subprocess
import sys
import os

HERE = pathlib.Path(__file__).resolve().parent
# ВНИМАНИЕ: HOME здесь — каталог аккаунта, а не /home/harness. Путь абсолютный намеренно:
# первая редакция собрала его от Path.home() и честно отказала — отказ верный, константа нет.
SOFFICE = pathlib.Path("/home/harness/.local/libreoffice-portable/program/soffice")
# libXinerama.so.1, которой не хватает portable-сборке
LIBS = pathlib.Path.home() / ".cache/page-shot-libs/x/usr/lib/x86_64-linux-gnu"


def otrisovat(pptx: pathlib.Path, snaps: pathlib.Path, dpi: int = 110) -> int:
    if not pptx.exists():
        print(f"ОТКАЗ: не нашёлся {pptx}", file=sys.stderr)
        return 2
    if not SOFFICE.exists():
        print(f"ОТКАЗ: не нашёлся {SOFFICE}", file=sys.stderr)
        return 2
    env = dict(os.environ)
    if LIBS.exists():
        env["LD_LIBRARY_PATH"] = f'{LIBS}:{env.get("LD_LIBRARY_PATH", "")}'
    else:
        print(f"ПРЕДУПРЕЖДЕНИЕ: не нашёлся {LIBS} — сборка может упасть на libXinerama",
              file=sys.stderr)
    out = HERE / "_pdf"
    out.mkdir(exist_ok=True)
    r = subprocess.run([str(SOFFICE), "--headless", "--norestore",
                        "--convert-to", "pdf", "--outdir", str(out), str(pptx)],
                       env=env, capture_output=True, text=True, timeout=600)
    pdf = out / (pptx.stem + ".pdf")
    if r.returncode or not pdf.exists():
        print("ОТКАЗ сборки PDF:", (r.stderr or r.stdout)[-400:], file=sys.stderr)
        return 2
    import pymupdf
    snaps.mkdir(exist_ok=True)
    doc = pymupdf.open(pdf)
    for i, pg in enumerate(doc, start=1):
        pg.get_pixmap(dpi=dpi).save(snaps / f"k-{i:02d}.png")
    (HERE / pdf.name).write_bytes(pdf.read_bytes())
    print(f"кадров отрисовано: {doc.page_count} → {snaps}")
    print(f"PDF: {HERE / pdf.name}")
    print("СНИМКИ СМОТРЯТ ГЛАЗАМИ. Нулевые предупреждения сборки визуальной "
          "приёмкой не являются: сторожа меряют высоту и кегль, а не читаемость.")
    return 0


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "lec-14-partial.pptx"
    sys.exit(otrisovat(HERE / name, HERE / "snapshots"))
