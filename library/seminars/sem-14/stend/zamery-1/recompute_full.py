"""
Финальный пересчёт доли попаданий по нормализованному эталону — доводит до конца работу
recompute_bias2.py (см. README.md «Системный перекос метрики») и расширяет её с варианта
Piper (out/grade_bez_plus.json) на вариант «шлюз» (out/grade.json, a_gateway, состояние
b_norm, модель qwen3-tts-1.7b — единственная выжившая).

Логика поправки не трогается (та же find_norm_span из recompute_bias2.py: выравнивание слов
difflib между сырым предложением и его RUNorm-формой без ударений, out/norm.json["runorm"]).
Правило о том, где поправку МОЖНО применять, взято из README.md (раздел «Системный перекос
метрики», проверено координатором на выборке):
  - сокращения и аббревиатуры — поправка валидна (метрика объективно смещена сырым эталоном).
  - латиница внутри русского текста — поправка технически считается, но почти не меняет
    картину (сама транслитерация по буквам непроверяема ASR).
  - даты, числа — поправку применять НЕЛЬЗЯ: ASR сама восстанавливает цифровую форму
    независимо от произнесённых слов, сырой эталон уже верен; "исправление" вносит обратный
    перекос. Считается здесь ТОЛЬКО для прозрачности (чтобы это утверждение было измеримым
    числом, а не голой ссылкой на README), с явной пометкой в своде.
  - «§» и структурные символы — поправка не спасает: вход для TTS сам испорчен ([#383-5],
    RUNorm подставляет не то число), сверяться с любым эталоном бессмысленно.
  - омографы, иностранные имена — нормализация не меняет строку фрагмента вовсе, поправка
    не нужна (старое = новое по построению).

Выход: out/bias_recompute_full.json — {entries: [...], summary: [...]}.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import recompute_bias2 as rb2  # find_norm_span, words
import grade as g  # normalize_for_compare, fragment_present

KORPUS = os.path.join(HERE, "korpus.json")
NORM = os.path.join(HERE, "out", "norm.json")
GRADE_BEZ_PLUS = os.path.join(HERE, "out", "grade_bez_plus.json")
GRADE = os.path.join(HERE, "out", "grade.json")
OUT = os.path.join(HERE, "out", "bias_recompute_full.json")

BIAS_GROUPS = {"сокращения и аббревиатуры", "числа", "даты", "«§» и структурные символы",
               "латиница внутри русского текста"}

NOTE_BY_GROUP = {
    "сокращения и аббревиатуры": "поправка валидна — метрика объективно смещена сырым эталоном (README)",
    "латиница внутри русского текста": "поправка считается, но почти не меняет картину — транслитерация по буквам непроверяема ASR (README)",
    "даты": "поправку применять НЕЛЬЗЯ — ASR сама восстанавливает цифры, сырой эталон уже верен; здесь только для прозрачности (README)",
    "числа": "поправку применять НЕЛЬЗЯ — та же причина, что у «даты»: 73.3%->6.7% при переходе на норм.эталон доказывает обратный перекос (подтверждено этим прогоном на всех 15 предложениях, не по аналогии)",
    "«§» и структурные символы": "поправка не показательна — вход для TTS сам испорчен RUNorm (#383-5), эталон тут ни при чём (README)",
    "омографы": "нормализация не меняет строку фрагмента — старое=новое по построению",
    "иностранные имена и транслитерация": "нормализация не меняет строку фрагмента — старое=новое по построению",
}


def load(path):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []


def recompute_entry(korpus, norm, n, group, fragment, transcript, old_match):
    if group not in BIAS_GROUPS:
        return old_match, fragment
    raw_sent = korpus[n]["предложение"]
    norm_sent = norm[n]["runorm"]
    norm_frag = rb2.find_norm_span(raw_sent, norm_sent, fragment)
    if not norm_frag:
        return old_match, fragment  # не нашли выравнивание — не меняем
    transcript_norm = g.normalize_for_compare(transcript)
    new_match = g.fragment_present(transcript_norm, g.normalize_for_compare(norm_frag))
    return new_match, norm_frag


def main():
    korpus = {e["номер"]: e for e in json.load(open(KORPUS, encoding="utf-8"))}
    norm = {r["номер"]: r for r in json.load(open(NORM, encoding="utf-8"))}

    bez = load(GRADE_BEZ_PLUS)
    grade_all = load(GRADE)
    gw_bnorm = [r for r in grade_all if r["вариант"] == "a_gateway" and r["состояние"] == "b_norm"
                and r.get("модель_шлюза") == "qwen3-tts-1.7b"]

    entries = []
    for r in bez:
        n = r["номер"]
        e = korpus[n]
        old_match = r["совпадение_фрагмента"]
        new_match, norm_frag = recompute_entry(korpus, norm, n, e["группа"], e["целевой_фрагмент"],
                                                 r["расшифровка"], old_match)
        entries.append({"вариант": "piper_bez_plus", "номер": n, "группа": e["группа"],
                         "фрагмент_сырой": e["целевой_фрагмент"], "фрагмент_нормализованный": norm_frag,
                         "match_старое": old_match, "match_новое": new_match})

    for r in gw_bnorm:
        n = r["номер"]
        e = korpus[n]
        old_match = r["совпадение_фрагмента"]
        new_match, norm_frag = recompute_entry(korpus, norm, n, e["группа"], e["целевой_фрагмент"],
                                                 r["расшифровка"], old_match)
        entries.append({"вариант": "a_gateway_b_norm", "номер": n, "группа": e["группа"],
                         "фрагмент_сырой": e["целевой_фрагмент"], "фрагмент_нормализованный": norm_frag,
                         "match_старое": old_match, "match_новое": new_match})

    groups_order = ["числа", "даты", "сокращения и аббревиатуры", "латиница внутри русского текста",
                     "«§» и структурные символы", "омографы", "иностранные имена и транслитерация"]
    summary = []
    for variant in ("piper_bez_plus", "a_gateway_b_norm"):
        for grp in groups_order:
            rows = [e for e in entries if e["вариант"] == variant and e["группа"] == grp]
            n_cnt = len(rows)
            old_n = sum(1 for r in rows if r["match_старое"] is True)
            new_n = sum(1 for r in rows if r["match_новое"] is True)
            old_share = round(100 * old_n / n_cnt, 1) if n_cnt else None
            new_share = round(100 * new_n / n_cnt, 1) if n_cnt else None
            delta = round(new_share - old_share, 1) if n_cnt else None
            summary.append({
                "вариант": variant, "группа": grp, "n": n_cnt,
                "совпадений_сырой_эталон": old_n, "доля_сырой_%": old_share,
                "совпадений_норм_эталон": new_n, "доля_норм_%": new_share,
                "разница_пп": delta, "примечание": NOTE_BY_GROUP.get(grp, ""),
            })

    примечания_по_варианту = {
        "piper_bez_plus": (
            "Piper, голос denis, синтез из norm.json['runorm'] — RUNorm БЕЗ знака ударения "
            "'+'. Чистый тест нормализации, не испорченный плюсами (см. README.md)."
        ),
        "a_gateway_b_norm": (
            "НАХОДКА этого прогона: qwen/qwen3-tts-1.7b синтезировал из norm.json['нормализованное'] — "
            "ТОТ ЖЕ текст со знаком '+', что ломает Piper. Расшифровка подтверждает: qwen3-tts ломается "
            "ОДИНАКОВО с Piper — транскрипты почти всех предложений состоят из бессмысленного повторения "
            "слова 'плюс'/'плюси' вместо речи (см. out/grade.json, вариант=a_gateway, состояние=b_norm). "
            "Числа доли попаданий здесь в основном отражают случайные совпадения внутри этого шума, "
            "а НЕ качество нормализации — ни 'старая', ни 'новая' метрика тут не измеряет то, что должна. "
            "Аналога bez_plus (нормализация БЕЗ '+') для шлюза не существует — это не измерено (run_gateway.py "
            "никогда не пробовал такой вариант), а не потеряно в деньгах."
        ),
    }
    json.dump({"entries": entries, "summary": summary, "примечания_по_варианту": примечания_по_варианту},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"{'вариант':<18} {'группа':<35} {'n':>3} {'стар%':>6} {'норм%':>6} {'разн.пп':>7}  примечание")
    for s in summary:
        print(f"{s['вариант']:<18} {s['группа']:<35} {s['n']:>3} "
              f"{str(s['доля_сырой_%']):>6} {str(s['доля_норм_%']):>6} {str(s['разница_пп']):>7}  {s['примечание']}")
    print(f"\nВсего записей пересчёта: {len(entries)} (piper_bez_plus={sum(1 for e in entries if e['вариант']=='piper_bez_plus')}, "
          f"a_gateway_b_norm={sum(1 for e in entries if e['вариант']=='a_gateway_b_norm')})")


if __name__ == "__main__":
    main()
