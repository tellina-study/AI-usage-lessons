#!/usr/bin/env python3
"""ЭТО НЕ СТОРОЖ. Его никто не вызывает, он ничего не гейтит.

Замер одного вопроса: НА СКОЛЬКО ДЮЙМОВ каждая плашка деки ниже своего ряда.

§9.2 круга записал находку диспетчера как «золотая плашка-ключ недолита» и
закрыл её словами «механизма выравнивания в ядре нет». Предмет назван неверно:
золото тут ни при чём. Ряд берёт высоту САМОЙ ВЫСОКОЙ плашки (`_plate_rows`:
`max(plate_h(...))`), рисуется каждая от своего верха (`_draw_plate`: `cy = y +
st.pad`), и пустеет ЛЮБАЯ, которая ниже соседки, — хоть золотая, хоть синяя.

Прогон печатает провис по каждой плашке и считает две его причины отдельно:
смешанная полоса (у части плашек есть оговорка, у части нет) и разная длина
самих значений. Лечится это содержанием — дописать оговорку короткой плашке, —
а не новым механизмом в общем ядре курса.

Запускать из `library/lectures/lec-15/rework/`."""
import os, re, sys, glob
sys.path.insert(0, os.path.abspath('../../../../tools/presentation-build'))
sys.path.insert(0, os.path.abspath('../rendered'))
from deckkit import plates
from build_lec14_raskladki import PLATES, MX, FULL_W          # стиль и поля ЭТОЙ деки

SL = '../slides'
def kluch(p):
    m = re.match(r's(\d+)([a-z]*)', os.path.basename(p)); return (int(m.group(1)), m.group(2))

class Kadr:
    """Ровно тот минимум, который читает `plates_of`: имя и разобранный заголовок."""
    def __init__(self, sid, meta):
        self.sid, self.meta = sid, meta

porog = 0.25            # провис мельче четверти дюйма глазом не ловится
vsego = provisshie = 0
stroki = []
for p in sorted(glob.glob(f'{SL}/s*.md'), key=kluch):
    sid = os.path.basename(p).split('-')[0]
    t = open(p, encoding='utf-8').read()
    import yaml
    k = Kadr(sid, yaml.safe_load(t.split('---')[1]))
    pl = plates.plates_of(k, PLATES)
    if not pl:
        continue
    for row, pw, row_h in plates._plate_rows(pl, FULL_W, PLATES):
        for pt in row:
            vsego += 1
            provis = row_h - plates.plate_h(pt, pw, PLATES)
            if provis < porog:
                continue
            provisshie += 1
            s_note = sum(1 for q in row if q['note'])
            prichina = ('смешанная полоса: оговорка у %d из %d' % (s_note, len(row))
                        if 0 < s_note < len(row) else 'разная длина значений')
            stroki.append((provis, sid, pt['label'][:26],
                           'золотая' if pt['key'] else 'синяя', prichina))

stroki.sort(reverse=True)
print(f"{'провис':>7}  {'кадр':5s} {'плашка':26s} {'цвет':8s} причина")
for provis, sid, lab, cvet, prich in stroki:
    print(f"{provis:6.2f}\"  {sid:5s} {lab:26s} {cvet:8s} {prich}")
zol = sum(1 for r in stroki if r[3] == 'золотая')
print(f"\nплашек в деке: {vsego} · провисших глубже {porog}\": {provisshie}"
      f" ({100*provisshie/vsego:.0f}%) · из них золотых: {zol}")
po_prich = {}
for r in stroki:
    po_prich[r[4].split(':')[0]] = po_prich.get(r[4].split(':')[0], 0) + 1
for k2, v in sorted(po_prich.items(), key=lambda x: -x[1]):
    print(f"   {k2}: {v}")
