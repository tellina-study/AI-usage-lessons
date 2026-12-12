#!/usr/bin/env python3
"""Проверяет, где в источнике стоит число: в абстракте, в полном тексте, или нигде.

Заведено по указанию диспетчера (issue #382, 2026-12-12) вместо пункта в чек-листе.
Основание — замер: ловушка [#382-1] сработала ДВАЖДЫ в одном производственном круге, на
одном и том же предложении, у двух независимых работников, ПОСЛЕ того как запись о ней
появилась в `notes/mcp-limitations.md`. Вывод, записанный классом в `notes/decisions.md`:
**запись в каталоге ограничений сторожем не является** — она защищает только того, кто её
прочитал. Сторожем является программа.

Ловушка, которую эта программа ловит: программная выдача абстракта arXiv может потерять
числовой токен ВНУТРИ грамматически целого предложения («with percent representing
hallucinations» вместо «with 22 percent representing hallucinations»). Отсутствие числа
читается как свидетельство в пользу отрицательного вывода — «источник этого не говорит», —
и верное число снимают из материала.

Выход:
  TRAP   — числа нет в абстракте, но оно ЕСТЬ в полном тексте. Это ровно [#382-1].
           Вердикт «источник этого не говорит» выносить НЕЛЬЗЯ.
  OK     — число есть в абстракте (и, если читался, в полном тексте).
  FULLTEXT-ONLY — числа нет в абстракте, полный текст недоступен: вердикт не выносится,
           нужен ручной проход по полному тексту.
  ABSENT — числа нет ни в абстракте, ни в полном тексте. Только здесь вердикт
           «источник этого не говорит» имеет основание.

Использование:
  python3 sverka_chisla_v_istochnike.py 2510.15939 "22 percent" "22%"
  python3 sverka_chisla_v_istochnike.py --selftest

Коды возврата: 0 — OK; 2 — TRAP; 3 — ABSENT; 4 — FULLTEXT-ONLY; 5 — ошибка сети/аргументов.
"""
import re
import subprocess
import sys
import unicodedata


def _norm(s: str) -> str:
    """Схлопывает пробелы и приводит типографику к простой — число не должно
    теряться из-за неразрывного пробела или другого тире."""
    s = unicodedata.normalize("NFKC", s)
    s = s.replace(" ", " ").replace(" ", " ").replace(" ", " ")
    s = re.sub(r"[‐-―]", "-", s)
    return re.sub(r"\s+", " ", s)


def fetch_abstract(arxiv_id: str) -> str | None:
    """Абстракт через arXiv API. `-L` обязателен: без него 301 и пустое тело,
    то есть ложный ноль сразу на всех идентификаторах (замер того же круга)."""
    url = f"http://export.arxiv.org/api/query?id_list={arxiv_id}&max_results=1"
    try:
        out = subprocess.run(["curl", "-sL", url], capture_output=True, timeout=60).stdout
    except (subprocess.SubprocessError, OSError):
        return None
    m = re.search(rb"<summary>(.*?)</summary>", out, re.S)
    if not m:
        return None
    import html
    return _norm(html.unescape(m.group(1).decode("utf-8", "replace")))


def fetch_fulltext(arxiv_id: str) -> str | None:
    """Полный текст из PDF. На этой машине нет `pdftotext` (замер [#382-1]),
    поэтому основной путь — pypdf; отсутствие обоих не выдаётся за отсутствие числа."""
    url = f"https://arxiv.org/pdf/{arxiv_id}"
    try:
        pdf = subprocess.run(["curl", "-sL", url], capture_output=True, timeout=180).stdout
    except (subprocess.SubprocessError, OSError):
        return None
    if not pdf.startswith(b"%PDF"):
        return None
    try:
        import io
        from pypdf import PdfReader
        pages = PdfReader(io.BytesIO(pdf)).pages
        return _norm(" ".join((pg.extract_text() or "") for pg in pages))
    except Exception:
        return None


def classify(needles, abstract, fulltext):
    """Вердикт по одному источнику. `needles` — варианты записи одного и того же
    числа («22 percent», «22%»): совпадение любого считается совпадением числа."""
    def hits(text):
        if text is None:
            return None
        # Нормализуем И текст, И иглу здесь, а не только у вызывающего:
        # иначе неразрывный пробел в тексте (их полно в выдаче PDF) даёт
        # ЛОЖНОЕ «числа нет» — ровно тот отрицательный вердикт, ради
        # предотвращения которого программа и заведена. Поймано самопроверкой.
        hay = _norm(text)
        return sum(hay.count(_norm(n)) for n in needles)

    a, f = hits(abstract), hits(fulltext)
    if a:
        return "OK", a, f
    if f:
        return "TRAP", a, f
    if fulltext is None:
        return "FULLTEXT-ONLY", a, f
    return "ABSENT", a, f


def selftest() -> bool:
    """Гоняется перед каждой проверкой. Сверяет сам классификатор на искусственных
    текстах — не сеть, а логику вердикта, включая ровно тот случай, ради которого
    программа заведена."""
    cases = [
        # (needles, abstract, fulltext, ожидаемый вердикт)
        (["22 percent"], "with 22 percent representing hallucinations", "x 22 percent y", "OK"),
        # сам замер [#382-1]: число выпало из абстракта, в полном тексте стоит
        (["22 percent", "22%"], "with percent representing hallucinations",
         "with 22 percent representing hallucinations ... 22% of the residues", "TRAP"),
        (["22 percent"], "nothing here", "nothing here either", "ABSENT"),
        (["22 percent"], "nothing here", None, "FULLTEXT-ONLY"),
        # типографика не должна ломать совпадение
        (["22 percent"], "with 22 percent representing", None, "OK"),
        # число есть только как часть другого числа — считаем совпадением подстроки
        # намеренно: задача программы — не пропустить, а не быть точной до токена
        (["2.371177"], "bound of 2.371177 improving", None, "OK"),
    ]
    ok = True
    for needles, ab, ft, want in cases:
        got = classify(needles, ab, ft)[0]
        if got != want:
            print(f"  SELFTEST FAIL: {needles} → {got}, ждали {want}", file=sys.stderr)
            ok = False
    return ok


def main(argv):
    if "--selftest" in argv:
        passed = selftest()
        print("selftest:", "OK" if passed else "FAIL")
        return 0 if passed else 5
    if len(argv) < 3:
        print(__doc__)
        return 5
    if not selftest():
        print("СТОП: самопроверка не прошла, вердикт не выносится.", file=sys.stderr)
        return 5

    arxiv_id, needles = argv[1], argv[2:]
    abstract = fetch_abstract(arxiv_id)
    fulltext = fetch_fulltext(arxiv_id)
    verdict, a, f = classify(needles, abstract, fulltext)

    print(f"источник: arXiv {arxiv_id}")
    print(f"искали:   {', '.join(repr(n) for n in needles)}")
    print(f"абстракт: {'недоступен' if abstract is None else f'{a} вхождений'}")
    print(f"полный:   {'недоступен' if fulltext is None else f'{f} вхождений'}")
    print(f"ВЕРДИКТ:  {verdict}")
    if verdict == "TRAP":
        print()
        print("  Это ловушка [#382-1]: числа нет в абстракте, но в полном тексте оно есть.")
        print("  Вердикт «источник этого не говорит» выносить НЕЛЬЗЯ.")
    elif verdict == "FULLTEXT-ONLY":
        print()
        print("  Полный текст не прочитан. Отрицательный вердикт по абстракту не выносится")
        print("  ([#225-1]: отрицательный ответ инструмента не доказывает отсутствия).")
    return {"OK": 0, "TRAP": 2, "ABSENT": 3, "FULLTEXT-ONLY": 4}[verdict]


if __name__ == "__main__":
    sys.exit(main(sys.argv))
