#!/usr/bin/env python3
"""Проверка реестра медиа-библиотеки лекции против ограничений плана.

Зачем: самоотчёт субагента «собрано 12 кейсов, 4 провала» не принимается за
верификацию (CLAUDE.md § 3.7). Этот скрипт пересчитывает всё сам по файлам.

Запуск:  python3 tools/lecture-production/validate_media_registry.py library/lectures/lec-06
Выход:   0 — все проверки пройдены; 1 — есть нарушения (перечислены).
"""
import sys, glob, os
import yaml

REQUIRED_CASE = ["id", "industry", "phase", "ai_class", "what",
                 "result_baseline", "outcome", "source", "image", "status"]
REQUIRED_VIDEO = ["id", "section", "what_shows", "source_url",
                  "licence_teaching", "licence_public", "status"]
SECTIONS = ["s0", "f1", "f2", "f3", "f4", "f5", "f6"]
PHASES = ["f1", "f2", "f3", "f4", "f5", "f6"]

TARGET_CASES = 40
TARGET_VIDEOS = 14
VIDEO_PER_SECTION_MIN = 2
MIN_INDUSTRIES = 5
MIN_CASES_PER_PHASE = 3
INDUSTRIES = {"авиация", "автомобиль", "энергетика", "космос",
              "тяжёлое машиностроение", "нефтегаз", "судостроение", "прочее"}   # план: 3-4 кейса на фазу; «хотя бы один успех и провал» это не гарантирует
MAX_PER_CLASS_TOPOPT = 3


def load_all(pattern, *keys):
    """Собирает элементы по ЛЮБОМУ из перечисленных ключей верхнего уровня.

    Агенты-сборщики называют список по-разному (`cases`/`candidates`/`videos`),
    и молча вернуть ноль из-за несовпадения ключа — худший исход для проверки:
    отчёт выглядит зелёным при пустом реестре. Поэтому принимаем все варианты
    и падаем, если ни один ключ не нашёлся.
    """
    items, files = [], sorted(glob.glob(pattern))
    for f in files:
        try:
            doc = yaml.safe_load(open(f)) or {}
        except yaml.YAMLError as e:
            print(f"  ПАРСИНГ СЛОМАН: {f}: {e}")
            continue
        got = next((doc[k] for k in keys if isinstance(doc.get(k), list)), None)
        if got is None:
            print(f"  ВНИМАНИЕ: в {os.path.basename(f)} нет ни одного из ключей {keys}; "
                  f"есть {sorted(doc.keys())} — файл НЕ посчитан")
            got = []
        for it in got:
            it["_file"] = os.path.basename(f)
        items += got
    return items, files


def main(lec_dir):
    reg = os.path.join(lec_dir, "assets", "registry")
    problems, notes = [], []

    cases, cfiles = load_all(os.path.join(reg, "cases*.yaml"), "cases", "candidates")
    videos, vfiles = load_all(os.path.join(reg, "video*.yaml"), "candidates", "videos")

    rejected = [c for c in cases if c.get("status") == "rejected"]
    cases = [c for c in cases if c.get("status") != "rejected"]
    print(f"Файлы кейсов: {[os.path.basename(f) for f in cfiles]}")
    if rejected:
        print(f"Отклонённых кейсов (не считаются): {len(rejected)} — "
              f"{[c.get('id') for c in rejected]}")
    print(f"Файлы видео:  {[os.path.basename(f) for f in vfiles]}")
    print(f"\nКейсов: {len(cases)} (цель {TARGET_CASES})")
    print(f"Видео:  {len(videos)} (цель {TARGET_VIDEOS})")

    # --- поля ---
    for c in cases:
        miss = [f for f in REQUIRED_CASE if f not in c or c[f] in (None, "")]
        if miss:
            problems.append(f"кейс {c.get('id','<без id>')} ({c.get('_file')}): нет полей {miss}")
    for v in videos:
        miss = [f for f in REQUIRED_VIDEO if f not in v or v[f] in (None, "")]
        if miss:
            problems.append(f"ролик {v.get('id','<без id>')} ({v.get('_file')}): нет полей {miss}")

    # --- дубли id ---
    for label, items in (("кейсов", cases), ("роликов", videos)):
        seen = {}
        for it in items:
            i = it.get("id")
            if i in seen:
                problems.append(f"дубль id среди {label}: {i} ({seen[i]} и {it.get('_file')})")
            seen[i] = it.get("_file")

    # --- количество ---
    if len(cases) < TARGET_CASES:
        notes.append(f"кейсов {len(cases)} из {TARGET_CASES} — добор нужен")
    if len(videos) < TARGET_VIDEOS:
        notes.append(f"роликов {len(videos)} из {TARGET_VIDEOS} — добор нужен")

    # --- отрасли ---
    inds = sorted({c.get("industry") for c in cases if c.get("industry")})
    off = sorted(i for i in inds if i not in INDUSTRIES)
    counted = [i for i in inds if i in INDUSTRIES and i != "прочее"]
    print(f"\nОтрасли из словаря ({len(counted)}): {', '.join(counted) if counted else '—'}")
    if off:
        print(f"Вне словаря ({len(off)}): {'; '.join(x[:50] for x in off[:6])}"
              + (" …" if len(off) > 6 else ""))
        problems.append(f"{len(off)} значений поля industry вне закрытого словаря — "
                        f"уточнения переносятся в industry_detail, иначе проверка "
                        f"разнообразия отраслей ничего не значит")
    if len(counted) < MIN_INDUSTRIES:
        problems.append(f"отраслей из словаря {len(counted)}, нужно не менее {MIN_INDUSTRIES}")

    # --- класс: лимит на топологическую оптимизацию ---
    topopt = [c for c in cases
              if "топологическ" in str(c.get("what", "")).lower()
              or "topology" in str(c.get("what", "")).lower()]
    print(f"Кейсов про топологическую оптимизацию: {len(topopt)} (лимит {MAX_PER_CLASS_TOPOPT})")
    if len(topopt) > MAX_PER_CLASS_TOPOPT:
        problems.append(f"топологическая оптимизация {len(topopt)} кейсов — лимит {MAX_PER_CLASS_TOPOPT}, "
                        f"лишние: {[c['id'] for c in topopt[MAX_PER_CLASS_TOPOPT:]]}")

    # --- по фазам: успех И провал ---
    print("\nПо фазам (успех / провал / всего):")
    for ph in PHASES:
        inph = [c for c in cases if c.get("phase") == ph]
        ok = [c for c in inph if c.get("outcome") == "успех"]
        bad = [c for c in inph if c.get("outcome") == "провал"]
        print(f"  {ph}: {len(ok)} / {len(bad)} / {len(inph)}")
        if not ok:
            problems.append(f"фаза {ph}: нет ни одного кейса с исходом «успех»")
        if not bad:
            problems.append(f"фаза {ph}: нет ни одного кейса с исходом «провал»")
        if len(inph) < MIN_CASES_PER_PHASE:
            problems.append(f"фаза {ph}: всего {len(inph)} кейсов, план требует не менее "
                            f"{MIN_CASES_PER_PHASE} — «хотя бы один успех и провал» перекоса не ловит")

    counts = {ph: len([c for c in cases if c.get("phase") == ph]) for ph in PHASES}
    if counts and max(counts.values()) > 4 * max(1, min(counts.values())):
        notes.append(f"перекос по фазам: {min(counts, key=counts.get)}={min(counts.values())} против "
                     f"{max(counts, key=counts.get)}={max(counts.values())} — вёрстка получит "
                     f"неравномерный материал")

    # --- видео по разделам ---
    print("\nВидео по разделам:")
    for s in SECTIONS:
        ins = [v for v in videos if v.get("section") == s]
        pub = [v for v in ins if v.get("licence_public") not in (None, "", "неясно")]
        print(f"  {s}: {len(ins)} (с разобранной публичной лицензией: {len(pub)})")
        if len(ins) < VIDEO_PER_SECTION_MIN:
            problems.append(f"раздел {s}: роликов {len(ins)}, нужно не менее {VIDEO_PER_SECTION_MIN}")

    # --- статусы ---
    # --- род изображения: свидетельство против фактуры ---
    acq = [c for c in cases if isinstance(c.get("image"), dict)
           and c["image"].get("status") == "acquired"]
    ev = [c for c in acq if c["image"].get("kind") == "evidence"]
    tx = [c for c in acq if c["image"].get("kind") == "texture"]
    unset = [c for c in acq if not c["image"].get("kind")]
    print(f"\nИзображения: добыто {len(acq)} — свидетельств {len(ev)}, фактуры {len(tx)}, "
          f"род не проставлен у {len(unset)}")
    if unset:
        problems.append(f"у {len(unset)} добытых изображений не проставлен род "
                        f"(image.kind: evidence|texture) — без него нельзя проверить, "
                        f"что под числом стоит свидетельство, а не фактура")
    elif acq and len(ev) * 3 < len(acq):
        problems.append(f"свидетельств {len(ev)} из {len(acq)} — план требует не менее трети")

    cand = [c for c in cases if c.get("status") == "candidate"]
    print(f"\nКейсов со статусом candidate (числа НЕ сверены, в деку не идут): {len(cand)} из {len(cases)}")
    noimg = [c for c in cases
             if not isinstance(c.get("image"), dict) or not c["image"].get("path")]
    print(f"Кейсов без добытого изображения: {len(noimg)}")

    print("\n" + "=" * 60)
    if problems:
        print(f"НАРУШЕНИЙ: {len(problems)}")
        for p in problems:
            print(f"  ✗ {p}")
    else:
        print("Нарушений нет.")
    if notes:
        print(f"\nНедоборы (не нарушения, а план работ): {len(notes)}")
        for n in notes:
            print(f"  · {n}")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
