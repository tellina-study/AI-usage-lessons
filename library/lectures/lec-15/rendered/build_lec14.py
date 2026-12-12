#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Дека Лекции 14 («ИИ в научных исследованиях», issue #382) на общем ядре
`deckkit`. Собирает кадры s01–s11 — Вход и раздел «Управление лабораторией».

ЧЕМ ЭТОТ ФАЙЛ НЕ ЯВЛЯЕТСЯ. Он не наследник майских `build_lec15*.py`
(пять файлов, 233 КБ самодельных примитивов) — те ушли в архив целиком и
ни одной строкой сюда не перенесены. Образец устройства — `build_lec13.py`
Лекции 13 (2 349 строк на том же ядре); геометрия здесь своя, под материал
этой лекции и под её словесный бюджет.

СЛОВЕСНЫЙ БЮДЖЕТ — ГЛАВНОЕ ОТЛИЧИЕ ОТ ЛЕКЦИИ 13. План деки держит 40
видимых слов на кадр при потолке 49 (`rework/slayd-plan-deki.md` §2),
против 87 замеренных у Лекции 13. Поэтому кадр здесь несёт меньше форм
разом, а раскладка рассчитана на то, что тело кадра короткое: заголовок
встаёт в одну-две строки, полоса плашек почти всегда одна, и высоты
хватает без ужимания кегля.

ЗАПЛАТА ЯДРА R5 НАЛОЖЕНА НЕ ЦЕЛИКОМ. 17 файлов из 18; `plates.py` остался
в редакции основной ветки (решение диспетчера, `slayd-plan-deki-part2.md` §7.2).
Цена пропуска названа там же: полоса плашек не перешла на единый
внутренний отступ `theme.PAD_IN`, и левые вертикали блоков на кадрах с
плашками держатся прежней геометрией. Проверяется тремя замерами —
`promah_polya.py` (порог 1,14), `slovar_geometriy.py`, `asimmetriya_kadra.py`.

Запуск:
  python3 build_lec14.py                  — собрать PPTX
  python3 build_lec14.py --render         — ещё PDF и PNG (soffice+pdftoppm)
  python3 build_lec14.py --only s01,s09   — собрать только эти кадры
  python3 build_lec14.py --selftest       — самопроверка ядра
"""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
sys.path.insert(0, str(REPO_ROOT / "tools" / "presentation-build"))
sys.path.insert(0, str(HERE))

from build_lec14_obshchee import (BODY_SEEN, MEDIA_SEEN, OUT,  # noqa: E402
                                  OUT_PARTIAL, SLIDES_DIR, SNAPS, LEC_ROOT)
from build_lec14_raskladki import BUILDERS, content  # noqa: E402
from deckkit import markup, media, metrics, prims, report, slidefile  # noqa: E402
from deckkit import render as rnd                   # noqa: E402


# ════════════════════════════════════════════════════════════════════
# сборка
# ════════════════════════════════════════════════════════════════════


def build(slides_dir, out, *, root=None, only=None):
    root = root or slides_dir
    p = prims.new_deck()
    MEDIA_SEEN.clear()
    BODY_SEEN.clear()
    n = 0
    for f in slidefile.slide_files(slides_dir, only):
        sl = slidefile.read_slide(f)
        if sl is None:
            continue
        for need in ("razdel", "timing_min"):
            if sl.meta.get(need) in (None, ""):
                report.warn(f"[фронтматтер] {sl.sid}: нет поля `{need}` — "
                            f"счётчик темпа такой кадр не разберёт")
        kind = str(sl.meta.get("type") or "content").strip()
        if kind not in BUILDERS:
            report.warn(f"[кадр] {sl.sid}: тип «{kind}» раскладке неизвестен "
                        f"— собран как содержательный кадр")
        s = BUILDERS.get(kind, content)(p, sl, root)
        markup.notes_with_links(s, sl.notes)
        if sl.sid not in report.GOLD_SEEN:
            report.warn(f"[золото] {sl.sid}: золотого акцента на кадре нет")
        m = str(sl.meta.get("media") or "").strip()
        if m and m not in ("none", "None") and sl.sid not in MEDIA_SEEN:
            report.warn(f"[кадр] {sl.sid}: `media` объявлен, а раскладка "
                        f"`{kind}` его не берёт — снимок не нарисован и не "
                        f"отказан по месту")
        said = BODY_SEEN.get(sl.sid, set())
        lost = [(i, k, t) for i, (k, t)
                in enumerate(slidefile.body_blocks(sl)) if i not in said]
        if lost and kind != "comparison":
            what = "; ".join(f"блок {i} вида `{k}`: «{t[:50].strip()}…»"
                             for i, k, t in lost)
            report.warn(f"[тело] {sl.sid}: раскладка `{kind}` не нарисовала "
                        f"{len(lost)} из {len(slidefile.body_blocks(sl))} "
                        f"блоков видимого тела — {what}")
        n += 1
    metrics.font_gaps()
    p.save(str(out))
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", action="store_true",
                    help="ещё PDF и PNG (soffice+pdftoppm, с таймаутом)")
    ap.add_argument("--only", default=None,
                    help="собрать только эти sNN через запятую")
    ap.add_argument("--selftest", action="store_true",
                    help="прогнать самопроверку ядра и выйти")
    ap.add_argument("--full", action="store_true",
                    help="писать в lec-14.pptx вместо частичного файла")
    args = ap.parse_args()

    if args.selftest:
        import subprocess
        return subprocess.call(
            [sys.executable, "-m", "deckkit.selftest"],
            cwd=str(REPO_ROOT / "tools" / "presentation-build"))

    # Имя файла говорит о ПОЛНОТЕ ДЕКИ, и 12.12.2026 оно устарело на 45 кадров:
    # оговорка «пока в деке только s01–s11» стояла здесь, когда кадров стало 56,
    # а `lec-14-partial.pptx` нёс все 56 страниц. То есть имя врало В СТОРОНУ
    # ЗАНИЖЕНИЯ — и это не безобидно: проверяющий увидел «partial» и не открыл
    # гейт, имея на руках полный файл.
    out = OUT if args.full else OUT_PARTIAL

    report.reset()
    n = build(SLIDES_DIR, out, root=LEC_ROOT, only=args.only)
    blocking = report.report(n, out_name=out.name)

    from pptx import Presentation
    prs = Presentation(str(out))
    # ФЛАГ `--full` ДОЛЖЕН УСИЛИВАТЬ ПРОВЕРКУ, А НЕ ТОЛЬКО МЕНЯТЬ ИМЯ ФАЙЛА.
    # До 12.12.2026 здесь стояло `partial=True` жёстко, при любом флаге: то есть
    # `--full` писал «окончательное» имя, а проверка порядка hero оставалась в
    # ослабленной форме. Флаг, обещающий больше, чем делает, хуже отсутствующего
    # флага: он выдаёт непроверенное за проверенное, и ровно под тем именем,
    # которое читают как окончательное.
    media.check_hero_order(prs, partial=not args.full)
    from deckkit import contrast
    rows = contrast.check(prs, tag=out.name)
    bad = [r for r in rows if r["ok"] is False]
    print(f"\nконтраст видимого слоя: прогонов {len(rows)}, ниже порога "
          f"{len(bad)} на {len({r['page'] for r in bad})} кадрах")

    if args.render:
        rc = rnd.render(out, SNAPS)
        if rc:
            return rc
    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main())

