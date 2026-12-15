"""
Пересчёт без перезагрузки RUNorm: находим нормализованный фрагмент выравниванием слов
(difflib) между сырым предложением и его RUNorm-формой (уже лежит в out/norm.json),
привязываясь к позиции целевого фрагмента в сыром тексте. Чисто текстовая операция,
модель не грузится — быстро даже под нагрузкой стенда.
"""
import difflib, json, re, sys
import grade as g

BIAS_GROUPS = {"сокращения и аббревиатуры", "числа", "даты", "«§» и структурные символы",
               "латиница внутри русского текста"}

def words(s):
    return re.findall(r"\S+", s)

def find_norm_span(raw_sent, norm_sent, fragment):
    rw = words(raw_sent)
    nw = words(norm_sent)
    # найти индекс слова(слов), содержащего фрагмент, в сыром предложении
    frag_first = fragment.split()[0]
    idx = None
    for i, w in enumerate(rw):
        if frag_first.lower() in w.lower() or w.lower() in frag_first.lower():
            idx = i
            break
    if idx is None:
        return None
    frag_len = max(1, len(fragment.split()))
    raw_span = (idx, idx + frag_len)
    sm = difflib.SequenceMatcher(a=[w.lower() for w in rw], b=[w.lower() for w in nw], autojunk=False)
    # находим соответствующий диапазон в nw через opcodes
    norm_start, norm_end = None, None
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if i1 <= raw_span[0] < i2 or i1 < raw_span[1] <= i2 or (raw_span[0] <= i1 and raw_span[1] >= i2):
            if norm_start is None:
                norm_start = j1
            norm_end = j2
    if norm_start is None:
        return None
    return " ".join(nw[norm_start:norm_end])


def main():
    korpus = {e["номер"]: e for e in json.load(open("korpus.json", encoding="utf-8"))}
    norm = {r["номер"]: r for r in json.load(open("out/norm.json", encoding="utf-8"))}
    bez = json.load(open("out/grade_bez_plus.json", encoding="utf-8"))

    out = []
    for r in bez:
        n = r["номер"]
        e = korpus[n]
        if e["группа"] not in BIAS_GROUPS:
            continue
        frag = e["целевой_фрагмент"]
        raw_sent = e["предложение"]
        norm_sent = norm[n]["runorm"]
        norm_frag = find_norm_span(raw_sent, norm_sent, frag)
        if not norm_frag:
            norm_frag = frag  # не нашли выравнивание — оставляем как есть
        transcript_norm = g.normalize_for_compare(r["расшифровка"])
        new_match = g.fragment_present(transcript_norm, g.normalize_for_compare(norm_frag))
        old_match = bool(r["совпадение_фрагмента"])
        out.append({
            "номер": n, "группа": e["группа"], "фрагмент_сырой": frag,
            "фрагмент_нормализованный_оценка": norm_frag,
            "match_старое": old_match, "match_новое": bool(new_match),
        })
    json.dump(out, open("out/grade_bez_plus_recompute2.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for rec in out:
        print(rec["номер"], rec["группа"], "|", rec["фрагмент_сырой"], "->", rec["фрагмент_нормализованный_оценка"],
              "| старое=", rec["match_старое"], "новое=", rec["match_новое"])
    from collections import defaultdict
    byg = defaultdict(lambda: [0, 0, 0])
    for rec in out:
        byg[rec["группа"]][0] += 1
        byg[rec["группа"]][1] += rec["match_старое"]
        byg[rec["группа"]][2] += rec["match_новое"]
    print("=== СВОД ===")
    for gname, (cnt, old, newm) in byg.items():
        print(gname, "n=", cnt, "старое=", old, "новое=", newm)


if __name__ == "__main__":
    main()
