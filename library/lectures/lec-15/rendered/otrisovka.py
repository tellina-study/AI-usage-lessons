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
import re
import subprocess
import sys
import os

HERE = pathlib.Path(__file__).resolve().parent
# ВНИМАНИЕ: HOME здесь — каталог аккаунта, а не /home/harness. Путь абсолютный намеренно:
# первая редакция собрала его от Path.home() и честно отказала — отказ верный, константа нет.
SOFFICE = pathlib.Path("/home/harness/.local/libreoffice-portable/program/soffice")
# libXinerama.so.1, которой не хватает portable-сборке
LIBS = pathlib.Path.home() / ".cache/page-shot-libs/x/usr/lib/x86_64-linux-gnu"


SLAJDY = HERE.parent / "slides"


def skolko_kadrov() -> int:
    """Сколько кадров в деке ПО ФАЙЛАМ, а не по имени артефакта."""
    return len(list(SLAJDY.glob("s*.md"))) if SLAJDY.exists() else 0


def imya_lzhyot(imya: str, stranic: int, kadrov: int):
    """Имя артефакта против его состава. Возвращает причину или None.

    ОБЕ СТОРОНЫ ОШИБКИ СТОЯТ ДЕНЕГ, И ЭТО ЗАМЕРЕНО, А НЕ ПРЕДПОЛОЖЕНО.
    12.12.2026 файл `lec-14-partial.pptx` содержал ВСЕ 56 кадров из 56 —
    имя занижало состав, диспетчер прочитал имя и НЕ ОТКРЫЛ гейт, пока не
    спросил, что это за файл. Занижение остановило приёмку ровно так же,
    как завышение пропускает дефект: читают имя, а не счёт страниц.
    Поэтому проверяются обе стороны, а не только «не хватает кадров».
    """
    chastichno = "partial" in imya.lower() or "chast" in imya.lower()
    if kadrov == 0:
        return ("кадров на диске не найдено — сверить имя со счётом нечем, "
                "и это НЕ значит «имя верно»")
    if stranic > kadrov:
        return f"страниц {stranic}, а кадров в деке {kadrov} — страниц БОЛЬШЕ"
    if chastichno and stranic == kadrov:
        return (f"имя говорит «partial», а страниц {stranic} из {kadrov} — "
                f"полный состав. Имя ЗАНИЖАЕТ: читающий имя не откроет приёмку")
    if not chastichno and stranic < kadrov:
        return (f"имя не говорит «partial», а страниц {stranic} из {kadrov} — "
                f"состав НЕПОЛНЫЙ. Имя ЗАВЫШАЕТ: читающий имя примет часть за целое")
    return None


def tablica_stranic(teksty):
    """Печатает «страница ↔ кадр» и возвращает список НЕПОДТВЕРЖДЁННЫХ строк.

    ЗАЧЕМ ТАБЛИЦА, А НЕ СЧЁТ В УМЕ. Кадр `s20a` сдвигает нумерацию страниц
    после s20 на единицу, и сегодня диспетчер на этом сдвиге назвал кадр s27
    «кадром s28»: взял `ppt/slides/slide28.xml` и прочитал порядковый номер
    как опознаватель. **Порядковый номер страницы не есть опознаватель
    кадра.** Помнить про `s20a` не должен никто — ни я, ни следующий, ни тот,
    кто пришлёт замечание; таблица дешевле любой дисциплины.

    Соответствие не ПРЕДПОЛАГАЕТСЯ по порядку файлов, а ПОДТВЕРЖДАЕТСЯ: на
    странице ищется заголовок её кадра. Не нашёлся — строка помечена и
    возвращена, таблица объявляется негодной. Иначе таблица, собранная
    сортировкой имён, была бы тем же счётом в уме, только напечатанным.
    """
    fajly = sorted(SLAJDY.glob("s*.md"))
    plohie = []
    for n, (f, tekst) in enumerate(zip(fajly, teksty), start=1):
        m = re.search(r'^title:\s*"(.+?)"', f.read_text(encoding="utf-8"), re.M)
        zagolovok = (m.group(1) if m else "").strip()
        opoznavatel = f.name.split("-")[0]
        # Сверка по первым словам: в PDF заголовок переносится и набирается
        # капителью, целиком он не совпадёт никогда.
        nachalo = " ".join(zagolovok.split()[:3]).lower()
        est = bool(nachalo) and nachalo in " ".join(tekst.split()).lower()
        print(f"  k-{n:02d}.png  страница {n:2d}  →  {opoznavatel:5s} "
              f"{'подтверждено' if est else 'НЕ ПОДТВЕРЖДЕНО'}  {f.name}")
        if not est:
            plohie.append(f"страница {n} ↔ {f.name}: заголовок «{nachalo}» "
                          f"на странице не найден")
    if len(fajly) != len(teksty):
        plohie.append(f"файлов кадров {len(fajly)}, страниц {len(teksty)} — "
                      f"соответствие один-к-одному не выполняется")
    return plohie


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
    teksty = []
    for i, pg in enumerate(doc, start=1):
        pg.get_pixmap(dpi=dpi).save(snaps / f"k-{i:02d}.png")
        teksty.append(pg.get_text())
    (HERE / pdf.name).write_bytes(pdf.read_bytes())
    print(f"кадров отрисовано: {doc.page_count} → {snaps}")
    print(f"PDF: {HERE / pdf.name}")
    kadrov = skolko_kadrov()
    print(f"кадров в деке по файлам slides/: {kadrov}")
    print("\nСТРАНИЦА ↔ ОПОЗНАВАТЕЛЬ КАДРА, подтверждённая заголовком:")
    rashozhdeniya = tablica_stranic(teksty)
    if rashozhdeniya:
        print(f"\nОТКАЗ: соответствие не подтвердилось на {len(rashozhdeniya)} "
              f"строках — адрес из этой таблицы брать НЕЛЬЗЯ:", file=sys.stderr)
        for r in rashozhdeniya:
            print("  · " + r, file=sys.stderr)
        return 2
    prichina = imya_lzhyot(pptx.name, doc.page_count, kadrov)
    if prichina:
        print(f"\nОТКАЗ: ИМЯ АРТЕФАКТА ПРОТИВОРЕЧИТ ЕГО СОСТАВУ — {prichina}.",
              file=sys.stderr)
        print("Файлы записаны, но под этим именем в приёмку не идут: "
              "переименовать и отрисовать заново.", file=sys.stderr)
        return 2
    print("СНИМКИ СМОТРЯТ ГЛАЗАМИ. Нулевые предупреждения сборки визуальной "
          "приёмкой не являются: сторожа меряют высоту и кегль, а не читаемость.")
    return 0


def samoproverka() -> int:
    proby, upali = [], []

    def proba(imya, uslovie):
        proby.append(imya)
        if not uslovie:
            upali.append(imya)

    # Сердце: имя против состава, обе стороны ошибки.
    proba("ЗАНИЖЕНИЕ: partial при полном составе — ОТКАЗ",
          imya_lzhyot("lec-14-partial.pptx", 56, 56) is not None)
    proba("причина занижения НАЗЫВАЕТ оба числа",
          "56 из 56" in (imya_lzhyot("lec-14-partial.pptx", 56, 56) or ""))
    proba("ЗАВЫШЕНИЕ: полное имя при неполном составе — ОТКАЗ",
          imya_lzhyot("lec-14.pptx", 11, 56) is not None)
    proba("честное partial при неполном составе — ПРОХОДИТ",
          imya_lzhyot("lec-14-partial.pptx", 11, 56) is None)
    proba("честное полное имя при полном составе — ПРОХОДИТ",
          imya_lzhyot("lec-14.pptx", 56, 56) is None)
    proba("страниц больше кадров — ОТКАЗ",
          imya_lzhyot("lec-14.pptx", 57, 56) is not None)
    # Разностная: ноль кадров — это «сверить нечем», а НЕ «имя верно».
    proba("кадров ноль — ОТКАЗ, а не молчаливое согласие",
          imya_lzhyot("lec-14.pptx", 56, 0) is not None)
    proba("при нуле кадров сказано, что это НЕ подтверждение имени",
          "НЕ значит" in (imya_lzhyot("lec-14.pptx", 56, 0) or ""))
    # Разностная: «chast» ловится так же, как «partial» — имя может быть русским.
    proba("русское «chast» в имени читается как частичное",
          imya_lzhyot("lec-14-chast.pptx", 56, 56) is not None)
    # Счёт кадров берётся с диска, а не из константы.
    proba("счёт кадров читается с диска", skolko_kadrov() > 0)

    imena = sorted(proby)
    if len(set(imena)) != len(imena):
        print("ОТКАЗ: одноимённые пробы — счёт проб врёт.", file=sys.stderr)
        return 2
    print(f"проб: {len(proby)} — имена, а не только счёт:")
    for i in imena:
        print(f"  {'УПАЛА  ' if i in upali else 'прошла '} {i}")
    if upali:
        print(f"\nОТКАЗ: упало {len(upali)}", file=sys.stderr)
        return 2
    print(f"\nвсе пробы прошли. Кадров в деке сейчас: {skolko_kadrov()}.")
    return 0


if __name__ == "__main__":
    if {"--samoproverka", "--selftest"} & set(sys.argv):
        sys.exit(samoproverka())
    # Умолчание — ПОЛНОЕ имя. Прежнее «lec-14-partial.pptx» указывало на файл,
    # который мы же и переименовали за то, что он занижал состав; умолчание,
    # пережившее причину своего существования, — приглашение повторить её.
    name = sys.argv[1] if len(sys.argv) > 1 else "lec-14.pptx"
    sys.exit(otrisovat(HERE / name, HERE / "snapshots"))
