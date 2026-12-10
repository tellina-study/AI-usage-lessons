# -*- coding: utf-8 -*-
"""Разметка B-типа (три вердикта) и свод. База — из таблицы
`../zamery-tochka-1-1/README.md` §«Трудный случай», колонка B (вторая в парах «A/B»).
EN — эта сессия, глазами, по тем же 10 пунктам.

Вердикты: 1 = выполнено, 0 = не выполнено, None = «не проверяется» (НП).
Суффикс '?' в исходной строке = пометка ⚠ (клетка под перепроверку), на счёт не влияет.
"""
FRAMES = ["pro-r1", "pro-r2", "pro-r3", "flash-r1", "flash-r2", "flash-r3",
          "gpt-r1", "gpt-r2", "gpt-r3"]

# H1 H2 H3 H4 H5 H6 H7 H8 H9 H10
RU = {
    "pro-r1":   "1 1 1 0 1 1 1 1 1 1",
    "pro-r2":   "1 0 1 1 1 - 1 1 1 1",
    "pro-r3":   "1 1 1 1 1 - 0 1 1 1",
    "flash-r1": "1 1 1 1 1 - 0 1 1 1",
    "flash-r2": "0 1 1 0 1 - 1 1 1 1",
    "flash-r3": "1 1 1 1 1 - 1 1 1 1",
    "gpt-r1":   "1 0 1 1 1 - 1 1 1 1",
    "gpt-r2":   "1 1 1 1 1 - 1 1 1 1",
    "gpt-r3":   "1 1 1 1 1 - 1 1 1 1",
}
EN = {
    "pro-r1":   "0 1 1 0 1 - 1 1 1 1",
    "pro-r2":   "1 0 1 1 1 - 1 1 1 1",
    "pro-r3":   "1 1 1 1 1 - 0? 1 1 1",
    "flash-r1": "1 1 1 1 1 - 0? 1 1 1",
    "flash-r2": "1 0 1 1 1 - 1 1 1 1",
    "flash-r3": "0 1 1 0 1 - 1 1 1 1",
    "gpt-r1":   "1 1? 1 1 1 - 1 1 1 1",
    "gpt-r2":   "1 1 1 1 1 - 1 1 1 1",
    "gpt-r3":   "1 1 1 1 1 - 1 1 1 1",
}

CLASSES = {
    "счёт (H1,H2)": [1, 2],
    "взаимное положение (H3-H5)": [3, 4, 5],
    "запрет (H7,H8)": [7, 8],
    "атмосфера/формат (H9,H10)": [9, 10],
}


def parse(row):
    out = {}
    for i, tok in enumerate(row.split(), start=1):
        flag = tok.endswith("?")
        tok = tok.rstrip("?")
        out[i] = (None if tok == "-" else int(tok), flag)
    return out


def tally(table, points):
    ok = tot = 0
    for f in FRAMES:
        r = parse(table[f])
        for p in points:
            v = r[p][0]
            if v is None:
                continue
            tot += 1
            ok += v
    return ok, tot


print(f"{'класс требований':34s} {'русский бриф':>14s} {'английский':>14s}  дельта")
print("-" * 80)
grand = {"ru": [0, 0], "en": [0, 0]}
for name, pts in CLASSES.items():
    a, at = tally(RU, pts)
    b, bt = tally(EN, pts)
    grand["ru"][0] += a; grand["ru"][1] += at
    grand["en"][0] += b; grand["en"][1] += bt
    print(f"{name:34s} {a:>5d}/{at:<3d} {a/at*100:5.1f}% {b:>5d}/{bt:<3d} {b/bt*100:5.1f}%  "
          f"{(b/bt-a/at)*100:+5.1f} п.п.")
print("-" * 80)
ra, rt = grand["ru"]; ea, et = grand["en"]
print(f"{'ИТОГО (H6 исключён из знаменателя)':34s} {ra:>5d}/{rt:<3d} {ra/rt*100:5.1f}% "
      f"{ea:>5d}/{et:<3d} {ea/et*100:5.1f}%  {(ea/et-ra/rt)*100:+5.1f} п.п.")

# H6 отдельной строкой — проверяемость, не выполнение
for nm, tbl in (("русский", RU), ("английский", EN)):
    chk = sum(1 for f in FRAMES if parse(tbl[f])[6][0] is not None)
    ok = sum(parse(tbl[f])[6][0] for f in FRAMES if parse(tbl[f])[6][0] is not None)
    print(f"H6 пропорция, {nm:11s}: проверяема в {chk} кадрах из 9, из них выполнена {ok}/{chk}")

print("\nпо пунктам:")
for p in range(1, 11):
    a, at = tally(RU, [p]); b, bt = tally(EN, [p])
    sa = f"{a}/{at}" if at else "0/0"
    sb = f"{b}/{bt}" if bt else "0/0"
    print(f"  H{p:<3d} русский {sa:>5s}   английский {sb:>5s}")

print("\nклетки с пометкой ⚠ (EN):")
for f in FRAMES:
    for p, (v, flag) in parse(EN[f]).items():
        if flag:
            print(f"  {f} H{p} = {'выполнено' if v else 'не выполнено'}")
